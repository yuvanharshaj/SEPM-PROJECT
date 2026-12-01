"""SQLite Database Management Layer for ProcessCompass.

Provides persistent multi-workspace storage with server-side ownership checks,
shared read-only sample templates (copy-on-edit), safe idempotent schema migration,
strict parameterized SQL queries, input validation, and 30-day idle cleanup.
"""

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional

from security.limits import (
    MAX_PROJECTS_PER_WORKSPACE,
    WORKSPACE_TTL_DAYS,
    QuotaExceededError,
    check_rate_limit,
)
from security.validation import (
    validate_project_payload,
    validate_workspace_token,
)

DEFAULT_DB_PATH = "process_compass.db"
TEMPLATE_OWNER = "__template__"
DEFAULT_LOCAL_WORKSPACE = "local_default_workspace"

ALLOWED_ORDER_BY = {
    "id": "id ASC",
    "name": "name ASC",
    "updated_at": "updated_at DESC",
}


class DatabaseManager:
    def __init__(self, db_path: str = DEFAULT_DB_PATH, workspace_id: Optional[str] = None):
        self.db_path = db_path
        valid_ws = validate_workspace_token(workspace_id) if workspace_id else None
        self.workspace_id = valid_ws or DEFAULT_LOCAL_WORKSPACE
        self.init_db()
        self.touch_workspace()
        self.cleanup_idle_workspaces(days=WORKSPACE_TTL_DAYS)

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self) -> None:
        """Create and safely migrate database tables cleanly and idempotently."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS workspaces (
                workspace_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                last_seen_at TEXT NOT NULL
            );
            """)

            cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name='projects';")
            proj_meta = cursor.fetchone()

            if not proj_meta:
                cursor.execute("""
                CREATE TABLE projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    owner TEXT NOT NULL DEFAULT '__template__',
                    template_source_id INTEGER,
                    name TEXT NOT NULL,
                    description TEXT,
                    team_size INTEGER DEFAULT 5,
                    duration INTEGER DEFAULT 6,
                    budget REAL DEFAULT 50000.0,
                    req_stability TEXT DEFAULT 'Medium',
                    customer_involvement TEXT DEFAULT 'Medium',
                    risk_level TEXT DEFAULT 'Medium',
                    early_delivery TEXT DEFAULT 'Medium',
                    team_experience TEXT DEFAULT 'Medium',
                    cocomo_mode TEXT DEFAULT 'organic',
                    kloc REAL DEFAULT 20.0,
                    created_at TEXT,
                    updated_at TEXT,
                    UNIQUE(owner, name)
                );
                """)
            else:
                cursor.execute("PRAGMA table_info(projects);")
                cols = {row["name"] for row in cursor.fetchall()}
                ddl_sql = proj_meta["sql"] or ""
                needs_migration = ("owner" not in cols) or ("UNIQUE(owner, name)" not in ddl_sql and "UNIQUE (owner, name)" not in ddl_sql)
                if needs_migration:
                    self._migrate_projects_table(conn, cols)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS fp_configs (
                project_id INTEGER PRIMARY KEY,
                components_json TEXT,
                gsc_ratings_json TEXT,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS risks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                risk_code TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                probability REAL NOT NULL,
                impact_cost REAL NOT NULL,
                mitigation TEXT,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS business_cases (
                project_id INTEGER PRIMARY KEY,
                initial_investment REAL NOT NULL,
                annual_benefits_json TEXT NOT NULL,
                annual_costs_json TEXT NOT NULL,
                discount_rate_pct REAL NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS quality_scores (
                project_id INTEGER PRIMARY KEY,
                scores_json TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );
            """)

            conn.commit()

        self.preload_samples_if_empty()

    def _migrate_projects_table(self, conn: sqlite3.Connection, existing_cols: set) -> None:
        """Idempotently migrate legacy projects table to owner-scoped schema."""
        conn.execute("PRAGMA foreign_keys = OFF;")
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE projects_migrated (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT NOT NULL DEFAULT '__template__',
            template_source_id INTEGER,
            name TEXT NOT NULL,
            description TEXT,
            team_size INTEGER DEFAULT 5,
            duration INTEGER DEFAULT 6,
            budget REAL DEFAULT 50000.0,
            req_stability TEXT DEFAULT 'Medium',
            customer_involvement TEXT DEFAULT 'Medium',
            risk_level TEXT DEFAULT 'Medium',
            early_delivery TEXT DEFAULT 'Medium',
            team_experience TEXT DEFAULT 'Medium',
            cocomo_mode TEXT DEFAULT 'organic',
            kloc REAL DEFAULT 20.0,
            created_at TEXT,
            updated_at TEXT,
            UNIQUE(owner, name)
        );
        """)
        owner_expr = "COALESCE(owner, '__template__')" if "owner" in existing_cols else "'__template__'"
        src_expr = "template_source_id" if "template_source_id" in existing_cols else "NULL"
        # SQL expressions above come solely from internal column presence checks (no user input)
        cursor.execute(f"""
        INSERT INTO projects_migrated (
            id, owner, template_source_id, name, description, team_size, duration, budget,
            req_stability, customer_involvement, risk_level, early_delivery, team_experience,
            cocomo_mode, kloc, created_at, updated_at
        )
        SELECT
            id, {owner_expr}, {src_expr}, name, description, team_size, duration, budget,
            req_stability, customer_involvement, risk_level, early_delivery, team_experience,
            cocomo_mode, kloc, created_at, updated_at
        FROM projects;
        """)  # nosec B608
        cursor.execute("DROP TABLE projects;")
        cursor.execute("ALTER TABLE projects_migrated RENAME TO projects;")
        conn.commit()
        conn.execute("PRAGMA foreign_keys = ON;")

    def touch_workspace(self) -> None:
        """Record activity timestamp for active workspace."""
        now_iso = datetime.now(timezone.utc).isoformat()
        with self.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO workspaces (workspace_id, created_at, last_seen_at)
                VALUES (?, ?, ?)
                ON CONFLICT(workspace_id) DO UPDATE SET last_seen_at = excluded.last_seen_at;
                """,
                (self.workspace_id, now_iso, now_iso),
            )
            conn.commit()

    def cleanup_idle_workspaces(self, days: int = WORKSPACE_TTL_DAYS) -> int:
        """Purge workspaces and owned projects idle longer than TTL days."""
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT workspace_id FROM workspaces WHERE last_seen_at < ? AND workspace_id != ?;",
                (cutoff, TEMPLATE_OWNER),
            )
            stale = [row["workspace_id"] for row in cursor.fetchall()]
            if not stale:
                return 0
            placeholders = ",".join(["?"] * len(stale))
            cursor.execute(f"DELETE FROM projects WHERE owner IN ({placeholders});", stale)  # nosec B608
            cursor.execute(f"DELETE FROM workspaces WHERE workspace_id IN ({placeholders});", stale)  # nosec B608
            conn.commit()
            return len(stale)

    def preload_samples_if_empty(self) -> None:
        """Seed shared read-only benchmark templates if no template rows exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS cnt FROM projects WHERE owner = ?;", (TEMPLATE_OWNER,))
            count = cursor.fetchone()["cnt"]
            if count == 0:
                from sample_data.samples import SAMPLE_PROJECTS
                for sample in SAMPLE_PROJECTS:
                    self._upsert_project_row(conn, sample, owner=TEMPLATE_OWNER)
                conn.commit()

    def _upsert_project_row(
        self,
        conn: sqlite3.Connection,
        data: Dict[str, Any],
        owner: str,
        template_source_id: Optional[int] = None,
    ) -> int:
        """Internal parameterized upsert for validated payloads."""
        cleaned = validate_project_payload(data)
        now_str = datetime.now(timezone.utc).isoformat()
        cursor = conn.cursor()

        p_id = cleaned.get("id")
        if p_id is not None:
            cursor.execute(
                """
                UPDATE projects SET
                    name = ?, description = ?, team_size = ?, duration = ?, budget = ?,
                    req_stability = ?, customer_involvement = ?, risk_level = ?,
                    early_delivery = ?, team_experience = ?, cocomo_mode = ?, kloc = ?,
                    updated_at = ?
                WHERE id = ? AND owner = ?;
                """,
                (
                    cleaned["name"],
                    cleaned["description"],
                    cleaned["team_size"],
                    cleaned["duration"],
                    cleaned["budget"],
                    cleaned["req_stability"],
                    cleaned["customer_involvement"],
                    cleaned["risk_level"],
                    cleaned["early_delivery"],
                    cleaned["team_experience"],
                    cleaned["cocomo_mode"],
                    cleaned["kloc"],
                    now_str,
                    p_id,
                    owner,
                ),
            )
            if cursor.rowcount == 0:
                raise PermissionError("Cannot modify project outside active workspace.")
        else:
            cursor.execute(
                "SELECT id FROM projects WHERE owner = ? AND name = ?;",
                (owner, cleaned["name"]),
            )
            existing = cursor.fetchone()
            if existing:
                p_id = existing["id"]
                cursor.execute(
                    """
                    UPDATE projects SET
                        description = ?, team_size = ?, duration = ?, budget = ?,
                        req_stability = ?, customer_involvement = ?, risk_level = ?,
                        early_delivery = ?, team_experience = ?, cocomo_mode = ?, kloc = ?,
                        updated_at = ?
                    WHERE id = ? AND owner = ?;
                    """,
                    (
                        cleaned["description"],
                        cleaned["team_size"],
                        cleaned["duration"],
                        cleaned["budget"],
                        cleaned["req_stability"],
                        cleaned["customer_involvement"],
                        cleaned["risk_level"],
                        cleaned["early_delivery"],
                        cleaned["team_experience"],
                        cleaned["cocomo_mode"],
                        cleaned["kloc"],
                        now_str,
                        p_id,
                        owner,
                    ),
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO projects (
                        owner, template_source_id, name, description, team_size, duration, budget,
                        req_stability, customer_involvement, risk_level,
                        early_delivery, team_experience, cocomo_mode, kloc,
                        created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        owner,
                        template_source_id,
                        cleaned["name"],
                        cleaned["description"],
                        cleaned["team_size"],
                        cleaned["duration"],
                        cleaned["budget"],
                        cleaned["req_stability"],
                        cleaned["customer_involvement"],
                        cleaned["risk_level"],
                        cleaned["early_delivery"],
                        cleaned["team_experience"],
                        cleaned["cocomo_mode"],
                        cleaned["kloc"],
                        now_str,
                        now_str,
                    ),
                )
                p_id = cursor.lastrowid

        if cleaned.get("fp_components"):
            cursor.execute(
                """
                INSERT INTO fp_configs (project_id, components_json, gsc_ratings_json)
                VALUES (?, ?, ?)
                ON CONFLICT(project_id) DO UPDATE SET
                    components_json = excluded.components_json,
                    gsc_ratings_json = excluded.gsc_ratings_json;
                """,
                (
                    p_id,
                    json.dumps(cleaned["fp_components"]),
                    json.dumps(cleaned.get("gsc_ratings", [3] * 14)),
                ),
            )

        if "risks" in cleaned and isinstance(cleaned["risks"], list):
            cursor.execute("DELETE FROM risks WHERE project_id = ?;", (p_id,))
            for idx, r in enumerate(cleaned["risks"], start=1):
                cursor.execute(
                    """
                    INSERT INTO risks (project_id, risk_code, category, description, probability, impact_cost, mitigation)
                    VALUES (?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        p_id,
                        r.get("id") or f"R-{idx:02d}",
                        r["category"],
                        r["description"],
                        r["probability"],
                        r["impact_cost"],
                        r["mitigation"],
                    ),
                )

        if cleaned.get("business_case"):
            bc = cleaned["business_case"]
            cursor.execute(
                """
                INSERT INTO business_cases (project_id, initial_investment, annual_benefits_json, annual_costs_json, discount_rate_pct)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(project_id) DO UPDATE SET
                    initial_investment = excluded.initial_investment,
                    annual_benefits_json = excluded.annual_benefits_json,
                    annual_costs_json = excluded.annual_costs_json,
                    discount_rate_pct = excluded.discount_rate_pct;
                """,
                (
                    p_id,
                    bc["initial_investment"],
                    json.dumps(bc["annual_benefits"]),
                    json.dumps(bc["annual_costs"]),
                    bc["discount_rate_pct"],
                ),
            )

        if cleaned.get("quality_scores"):
            cursor.execute(
                """
                INSERT INTO quality_scores (project_id, scores_json)
                VALUES (?, ?)
                ON CONFLICT(project_id) DO UPDATE SET
                    scores_json = excluded.scores_json;
                """,
                (p_id, json.dumps(cleaned["quality_scores"])),
            )

        return p_id

    def list_projects(self, order_by: str = "id") -> List[Dict[str, Any]]:
        """Return workspace projects plus unshadowed shared sample templates."""
        order_clause = ALLOWED_ORDER_BY.get(order_by, "id ASC")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                f"""
                SELECT id, owner, template_source_id, name, description, team_size, duration, budget,
                       req_stability, risk_level, updated_at,
                       (owner = ?) AS is_template
                FROM projects
                WHERE owner = ?
                   OR (
                        owner = ?
                        AND id NOT IN (
                            SELECT COALESCE(template_source_id, -1)
                            FROM projects
                            WHERE owner = ?
                        )
                        AND name NOT IN (
                            SELECT name FROM projects WHERE owner = ?
                        )
                   )
                ORDER BY {order_clause};
                """,  # nosec B608
                (TEMPLATE_OWNER, self.workspace_id, TEMPLATE_OWNER, self.workspace_id, self.workspace_id),
            )
            return [dict(r) for r in cursor.fetchall()]

    def _hydrate_project(self, conn: sqlite3.Connection, proj_row: sqlite3.Row) -> Dict[str, Any]:
        proj = dict(proj_row)
        proj["is_template"] = proj.get("owner") == TEMPLATE_OWNER
        project_id = proj["id"]
        cursor = conn.cursor()

        cursor.execute(
            "SELECT components_json, gsc_ratings_json FROM fp_configs WHERE project_id = ?;",
            (project_id,),
        )
        fp_row = cursor.fetchone()
        if fp_row:
            proj["fp_components"] = json.loads(fp_row["components_json"])
            proj["gsc_ratings"] = json.loads(fp_row["gsc_ratings_json"])
        else:
            proj["fp_components"] = None
            proj["gsc_ratings"] = None

        cursor.execute(
            "SELECT risk_code AS id, category, description, probability, impact_cost, mitigation FROM risks WHERE project_id = ? ORDER BY id ASC;",
            (project_id,),
        )
        proj["risks"] = [dict(r) for r in cursor.fetchall()]

        cursor.execute(
            "SELECT initial_investment, annual_benefits_json, annual_costs_json, discount_rate_pct FROM business_cases WHERE project_id = ?;",
            (project_id,),
        )
        biz_row = cursor.fetchone()
        if biz_row:
            proj["business_case"] = {
                "initial_investment": biz_row["initial_investment"],
                "annual_benefits": json.loads(biz_row["annual_benefits_json"]),
                "annual_costs": json.loads(biz_row["annual_costs_json"]),
                "discount_rate_pct": biz_row["discount_rate_pct"],
            }
        else:
            proj["business_case"] = None

        cursor.execute("SELECT scores_json FROM quality_scores WHERE project_id = ?;", (project_id,))
        q_row = cursor.fetchone()
        proj["quality_scores"] = json.loads(q_row["scores_json"]) if q_row else None
        return proj

    def get_project_by_id(self, project_id: int) -> Optional[Dict[str, Any]]:
        """Fetch full project details only if owned by active workspace or shared template."""
        try:
            pid = int(project_id)
        except (TypeError, ValueError):
            return None
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM projects WHERE id = ? AND (owner = ? OR owner = ?);",
                (pid, self.workspace_id, TEMPLATE_OWNER),
            )
            proj_row = cursor.fetchone()
            if not proj_row:
                return None
            return self._hydrate_project(conn, proj_row)

    def get_project_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Fetch project by name scoped strictly to active workspace or shared templates."""
        if not isinstance(name, str) or not name.strip():
            return None
        clean_name = name.strip()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM projects
                WHERE name = ? AND (owner = ? OR owner = ?)
                ORDER BY CASE WHEN owner = ? THEN 0 ELSE 1 END
                LIMIT 1;
                """,
                (clean_name, self.workspace_id, TEMPLATE_OWNER, self.workspace_id),
            )
            row = cursor.fetchone()
            if row:
                return self._hydrate_project(conn, row)
            return None

    def save_complete_project(self, data: Dict[str, Any]) -> int:
        """Save or copy-on-edit a project strictly scoped to the active workspace."""
        check_rate_limit(self.workspace_id, "write")
        cleaned = validate_project_payload(data)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            p_id = cleaned.get("id")

            if p_id is not None:
                cursor.execute("SELECT owner FROM projects WHERE id = ?;", (p_id,))
                owner_row = cursor.fetchone()
                if not owner_row:
                    raise PermissionError("Project not found in active workspace.")
                row_owner = owner_row["owner"]
                if row_owner == TEMPLATE_OWNER:
                    # Copy-on-edit shared read-only template into visitor's private workspace
                    self._enforce_project_quota(conn)
                    copy_data = dict(cleaned)
                    copy_data.pop("id", None)
                    new_id = self._upsert_project_row(
                        conn, copy_data, owner=self.workspace_id, template_source_id=p_id
                    )
                    conn.commit()
                    return new_id
                if row_owner != self.workspace_id:
                    raise PermissionError("Access denied: cannot modify another workspace's project.")

                updated_id = self._upsert_project_row(conn, cleaned, owner=self.workspace_id)
                conn.commit()
                return updated_id

            # Creating or saving by name without id
            cursor.execute(
                "SELECT id FROM projects WHERE owner = ? AND name = ?;",
                (self.workspace_id, cleaned["name"]),
            )
            existing_owned = cursor.fetchone()
            if not existing_owned:
                self._enforce_project_quota(conn)
            new_id = self._upsert_project_row(conn, cleaned, owner=self.workspace_id)
            conn.commit()
            return new_id

    def _enforce_project_quota(self, conn: sqlite3.Connection) -> None:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS cnt FROM projects WHERE owner = ?;", (self.workspace_id,))
        count = cursor.fetchone()["cnt"]
        if count >= MAX_PROJECTS_PER_WORKSPACE:
            raise QuotaExceededError(
                f"Workspace project limit reached ({MAX_PROJECTS_PER_WORKSPACE} projects max)."
            )

    def delete_project(self, project_id: int) -> bool:
        """Delete a project ONLY if owned by active workspace (never templates or other workspaces)."""
        check_rate_limit(self.workspace_id, "write")
        try:
            pid = int(project_id)
        except (TypeError, ValueError):
            return False
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM projects WHERE id = ? AND owner = ?;",
                (pid, self.workspace_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def reset_to_defaults(self) -> None:
        """Remove all custom/edited projects in active workspace, restoring default template view."""
        check_rate_limit(self.workspace_id, "write")
        with self.get_connection() as conn:
            conn.execute("DELETE FROM projects WHERE owner = ?;", (self.workspace_id,))
            conn.commit()
        self.preload_samples_if_empty()
