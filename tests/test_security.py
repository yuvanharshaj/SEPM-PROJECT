"""Security regression suite covering SQLi, XSS, CSV formula injection, workspace isolation, quotas, and validation."""

import sqlite3
from datetime import datetime, timedelta, timezone
from copy import deepcopy
import pytest

from db.database import DatabaseManager, TEMPLATE_OWNER
from security.limits import (
    check_rate_limit,
    reset_rate_limiter,
    RateLimitExceededError,
    QuotaExceededError,
    MAX_PROJECTS_PER_WORKSPACE,
    MAX_RISKS_PER_PROJECT,
)
from security.validation import (
    ValidationError,
    validate_project_payload,
    validate_workspace_token,
    ensure_workspace_token,
    sanitize_csv_cell,
    slugify_filename,
)
from core.report import generate_consolidated_csv, generate_consolidated_pdf
from core.advisor import evaluate_models
from core.cocomo import calculate_cocomo
from core.function_points import calculate_function_points
from core.risk import analyze_risk_register
from core.business_case import evaluate_business_case, evaluate_scenario_risk, evaluate_radr
from core.quality import evaluate_quality_scorecard
from core.agile import calculate_sprint_plan
from core.cosmic import calculate_cosmic_ffp
from core.pert import calculate_pert
from sample_data.samples import SAMPLE_PROJECTS


@pytest.fixture(autouse=True)
def _clean_limiter():
    reset_rate_limiter()
    yield
    reset_rate_limiter()


def _build_bundle(proj: dict) -> dict:
    advisor_res = evaluate_models(proj)
    agile_res = calculate_sprint_plan(100.0, 25.0, 2)
    cocomo_res = calculate_cocomo(proj.get("kloc", 20.0), proj.get("cocomo_mode", "organic"))
    fp_res = calculate_function_points(
        proj.get("fp_components") or SAMPLE_PROJECTS[0]["fp_components"],
        proj.get("gsc_ratings") or [3] * 14,
    )
    cosmic_res = calculate_cosmic_ffp([
        {"process_id": "P-01", "name": "Auth", "entries": 2, "exits": 2, "reads": 1, "writes": 1}
    ])
    pert_res = calculate_pert([
        {"task_id": "T-01", "name": "Task 1", "category": "Dev", "optimistic": 10.0, "most_likely": 20.0, "pessimistic": 30.0}
    ])
    risk_summary = analyze_risk_register(proj.get("risks", []))
    bc = proj.get("business_case") or SAMPLE_PROJECTS[0]["business_case"]
    biz_res = evaluate_business_case(**bc)
    scenario_res = evaluate_scenario_risk(
        base_investment=bc["initial_investment"],
        base_benefits=bc["annual_benefits"],
        base_costs=bc["annual_costs"],
        discount_rate_pct=bc["discount_rate_pct"],
    )
    radr_res = evaluate_radr(
        initial_investment=bc["initial_investment"],
        annual_benefits=bc["annual_benefits"],
        annual_costs=bc["annual_costs"],
    )
    qual_res = evaluate_quality_scorecard(proj.get("quality_scores") or SAMPLE_PROJECTS[0]["quality_scores"])
    return {
        "project": proj,
        "advisor": {
            "top_model": advisor_res.top_model.model_name,
            "ranked_models": [
                {
                    "rank": m.rank,
                    "model_name": m.model_name,
                    "score": m.score,
                    "percentage": m.percentage,
                    "justification": m.justification,
                }
                for m in advisor_res.ranked_models
            ],
            "executive_summary": advisor_res.executive_summary,
        },
        "agile": agile_res.to_dict(),
        "cocomo": cocomo_res.to_dict(),
        "fp": fp_res.to_dict(),
        "cosmic": cosmic_res.to_dict(),
        "pert": pert_res.to_dict(),
        "risks": {
            "total_risks": risk_summary.total_risks,
            "total_exposure": risk_summary.total_exposure,
            "ranked_risks": [r.to_dict() for r in risk_summary.ranked_risks],
        },
        "business_case": biz_res.to_dict(),
        "scenario": scenario_res.to_dict(),
        "radr": radr_res.to_dict(),
        "quality": qual_res.to_dict(),
    }


def test_sqli_payloads_stored_safely_as_literals(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "sqli.db"), workspace_id=ensure_workspace_token())
    sqli_name = "ERP'; DROP TABLE projects; --"
    sqli_desc = "x' OR '1'='1 UNION SELECT workspace_id FROM workspaces --"

    pid = db.save_complete_project({
        "name": sqli_name,
        "description": sqli_desc,
        "team_size": 8,
        "duration": 6,
        "budget": 250000.0,
        "risks": [
            {
                "id": "R'; DROP--",
                "category": "Technical",
                "description": "1); DELETE FROM risks; --",
                "probability": 0.5,
                "impact_cost": 10000.0,
                "mitigation": "Monitor'; --",
            }
        ],
    })

    fetched = db.get_project_by_id(pid)
    assert fetched is not None
    assert fetched["name"] == sqli_name
    assert fetched["description"] == sqli_desc
    assert fetched["risks"][0]["description"] == "1); DELETE FROM risks; --"

    # Malicious ORDER BY clause falls back safely to whitelist
    listed = db.list_projects(order_by="name; DROP TABLE projects;--")
    assert len(listed) >= 4
    assert db.get_project_by_name(sqli_name)["id"] == pid


def test_xss_escaped_in_ui_components_and_pdf(monkeypatch):
    import ui.components as comps

    captured = []
    monkeypatch.setattr(comps.st, "markdown", lambda body, **kwargs: captured.append(body))

    xss_script = "<script>alert(1)</script>"
    xss_img = '<img src=x onerror="alert(2)">'

    comps.render_score_ring(4.0, 5.0, title=xss_script, subtitle=xss_img)
    comps.render_ranking_bars([{"name": xss_script, "percentage": 85.0}])
    comps.render_wrapped_table(
        ["ID", "Risk"],
        [[{"text": xss_script}, {"text": xss_img, "badge": "Critical"}]],
    )

    combined_html = "\n".join(captured)
    assert "<script" not in combined_html.lower()
    assert "<img" not in combined_html.lower()
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in combined_html
    assert "&lt;img src=x" in combined_html

    proj = deepcopy(SAMPLE_PROJECTS[0])
    proj["name"] = f"Project {xss_script} & <b>"
    proj["description"] = xss_img
    proj["risks"][0]["description"] = f"{xss_script} & {xss_img}"
    pdf_bytes = generate_consolidated_pdf(_build_bundle(proj), currency="INR")
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 2000


def test_csv_formula_injection_and_filename_slugification():
    for payload in ["=CMD|' /C calc'!A0", "+1+1", "-2+3", "@SUM(1,2)", "\t=1", "\r+2"]:
        neutralized = sanitize_csv_cell(payload)
        assert neutralized.startswith("'"), f"Failed to neutralize {payload!r}"

    assert sanitize_csv_cell(12345.0) == 12345.0
    assert sanitize_csv_cell(-4500.0) == -4500.0
    assert sanitize_csv_cell("Safe text") == "Safe text"
    for literal_neg in ["-50000", "-12.50", "-₹50,000", "-$1,234.50", "-€900", "-15.5%"]:
        assert sanitize_csv_cell(literal_neg) == literal_neg, f"Corrupted literal negative value {literal_neg!r}"

    # Verify generated CSV preserves negative NPV cleanly without formula corruption
    neg_proj = deepcopy(SAMPLE_PROJECTS[0])
    neg_proj["business_case"]["initial_investment"] = 90000000.0
    neg_proj["business_case"]["annual_benefits"] = [100000.0] * 5
    neg_csv = generate_consolidated_csv(_build_bundle(neg_proj), currency="INR")
    assert "'-₹" not in neg_csv
    assert "-₹" in neg_csv

    proj = deepcopy(SAMPLE_PROJECTS[0])
    proj["name"] = "=HYPERLINK(\"http://evil.example\",\"Click\")"
    proj["risks"][0]["description"] = "+1+cmd|'/C calc'!A0"
    proj["risks"][0]["mitigation"] = "@SUM(A1:A2)"

    csv_out = generate_consolidated_csv(_build_bundle(proj), currency="INR")
    assert "'=HYPERLINK" in csv_out
    assert "'+1+cmd" in csv_out
    assert "'@SUM(A1:A2)" in csv_out

    assert slugify_filename("../../etc/passwd") == "etc_passwd"
    assert slugify_filename("..\\..\\secret.exe") == "secret_exe"
    assert slugify_filename("!!!") == "project"


def test_workspace_isolation_ownership_and_copy_on_edit(tmp_path):
    db_file = str(tmp_path / "isolated.db")
    ws_a = ensure_workspace_token()
    ws_b = ensure_workspace_token()
    assert ws_a != ws_b

    db_a = DatabaseManager(db_path=db_file, workspace_id=ws_a)
    db_b = DatabaseManager(db_path=db_file, workspace_id=ws_b)

    # Workspace A customizes a shared template -> copy-on-edit into new private ID
    tmpl = db_a.get_project_by_name("College ERP System")
    assert tmpl["is_template"] is True
    tmpl_id = tmpl["id"]
    orig_budget = tmpl["budget"]

    edited = deepcopy(tmpl)
    edited["budget"] = 9900000.0
    copied_id = db_a.save_complete_project(edited)
    assert copied_id != tmpl_id

    # Shared template remains unchanged for Workspace B
    tmpl_for_b = db_b.get_project_by_id(tmpl_id)
    assert tmpl_for_b is not None
    assert tmpl_for_b["budget"] == orig_budget
    assert tmpl_for_b["is_template"] is True

    # Workspace B cannot read, edit, or delete Workspace A's project
    assert db_b.get_project_by_id(copied_id) is None
    with pytest.raises(PermissionError):
        db_b.save_complete_project({
            "id": copied_id,
            "name": "Hijacked",
            "team_size": 5,
            "duration": 5,
            "budget": 500000.0,
        })
    assert db_b.delete_project(copied_id) is False
    assert db_b.delete_project(tmpl_id) is False

    # Resetting Workspace A does not touch Workspace B projects or templates
    ws_b_pid = db_b.save_complete_project({
        "name": "Workspace B Private Project",
        "team_size": 6,
        "duration": 6,
        "budget": 1000000.0,
    })
    db_a.reset_to_defaults()
    assert db_a.get_project_by_id(copied_id) is None
    assert db_b.get_project_by_id(ws_b_pid) is not None
    assert db_b.get_project_by_id(tmpl_id) is not None


def test_workspace_30_day_idle_cleanup(tmp_path):
    db_file = str(tmp_path / "ttl.db")
    stale_ws = ensure_workspace_token()
    fresh_ws = ensure_workspace_token()

    db_stale = DatabaseManager(db_path=db_file, workspace_id=stale_ws)
    stale_pid = db_stale.save_complete_project({
        "name": "Old Abandoned Project",
        "team_size": 4,
        "duration": 4,
        "budget": 200000.0,
    })

    old_ts = (datetime.now(timezone.utc) - timedelta(days=31)).isoformat()
    with sqlite3.connect(db_file) as conn:
        conn.execute("UPDATE workspaces SET last_seen_at = ? WHERE workspace_id = ?;", (old_ts, stale_ws))
        conn.commit()

    # Opening fresh workspace triggers cleanup of stale workspace + its project, keeping templates intact
    db_fresh = DatabaseManager(db_path=db_file, workspace_id=fresh_ws)
    assert db_fresh.get_project_by_id(stale_pid) is None
    assert len(db_fresh.list_projects()) == 3
    with sqlite3.connect(db_file) as conn:
        cnt = conn.execute("SELECT COUNT(*) FROM projects WHERE owner = ?;", (TEMPLATE_OWNER,)).fetchone()[0]
        assert cnt == 3


def test_idempotent_legacy_schema_migration(tmp_path):
    db_file = str(tmp_path / "legacy.db")
    with sqlite3.connect(db_file) as conn:
        conn.executescript("""
        CREATE TABLE projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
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
            updated_at TEXT
        );
        CREATE TABLE fp_configs (
            project_id INTEGER PRIMARY KEY,
            components_json TEXT,
            gsc_ratings_json TEXT,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );
        CREATE TABLE risks (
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
        CREATE TABLE business_cases (
            project_id INTEGER PRIMARY KEY,
            initial_investment REAL NOT NULL,
            annual_benefits_json TEXT NOT NULL,
            annual_costs_json TEXT NOT NULL,
            discount_rate_pct REAL NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );
        CREATE TABLE quality_scores (
            project_id INTEGER PRIMARY KEY,
            scores_json TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );
        INSERT INTO projects (id, name, description, team_size, duration, budget)
        VALUES (1, 'Legacy Project', 'Created before multi-workspace', 9, 8, 900000.0);
        INSERT INTO risks (project_id, risk_code, category, description, probability, impact_cost, mitigation)
        VALUES (1, 'R-01', 'Technical', 'Legacy risk', 0.5, 50000.0, 'Keep safe');
        """)

    ws = ensure_workspace_token()
    db1 = DatabaseManager(db_path=db_file, workspace_id=ws)
    # Second init is a safe no-op
    db2 = DatabaseManager(db_path=db_file, workspace_id=ws)
    migrated = db2.get_project_by_id(1)
    assert migrated is not None
    assert migrated["name"] == "Legacy Project"
    assert migrated["owner"] == TEMPLATE_OWNER
    assert len(migrated["risks"]) == 1
    assert db1.list_projects()[0]["id"] == 1


def test_rate_limits_and_quotas(tmp_path):
    ws = ensure_workspace_token()
    other_ws = ensure_workspace_token()

    for _ in range(30):
        check_rate_limit(ws, "write")
    with pytest.raises(RateLimitExceededError):
        check_rate_limit(ws, "write")
    # Independent workspace bucket unaffected
    check_rate_limit(other_ws, "write")

    for _ in range(10):
        check_rate_limit(ws, "export")
    with pytest.raises(RateLimitExceededError):
        check_rate_limit(ws, "export")

    reset_rate_limiter()
    db = DatabaseManager(db_path=str(tmp_path / "quota.db"), workspace_id=ws)
    for i in range(MAX_PROJECTS_PER_WORKSPACE):
        db.save_complete_project({
            "name": f"Quota Proj {i}",
            "team_size": 5,
            "duration": 6,
            "budget": 100000.0,
        })
    with pytest.raises(QuotaExceededError):
        db.save_complete_project({
            "name": "Overflow Project",
            "team_size": 5,
            "duration": 6,
            "budget": 100000.0,
        })

    too_many_risks = [
        {"id": f"R-{i}", "category": "Technical", "description": "Overflow", "probability": 0.2, "impact_cost": 1000.0}
        for i in range(MAX_RISKS_PER_PROJECT + 1)
    ]
    with pytest.raises(ValidationError):
        validate_project_payload({
            "name": "Risk Flood",
            "team_size": 5,
            "duration": 6,
            "budget": 100000.0,
            "risks": too_many_risks,
        })


def test_input_validation_bounds_and_tokens():
    base = {"name": "Valid Name", "team_size": 5, "duration": 6, "budget": 50000.0}
    validate_project_payload(base)

    for bad in [
        {**base, "name": "   "},
        {**base, "name": "A" * 121},
        {**base, "budget": float("nan")},
        {**base, "budget": float("inf")},
        {**base, "kloc": float("-inf")},
        {**base, "cocomo_mode": "waterfall"},
        {**base, "req_stability": "Extreme"},
        {**base, "risks": [{"id": "R-1", "category": "Technical", "description": "Bad prob", "probability": 1.2, "impact_cost": 100.0}]},
        {**base, "risks": [{"id": "R-1", "category": "UnknownCat", "description": "Bad cat", "probability": 0.2, "impact_cost": 100.0}]},
        {**base, "quality_scores": {"Correctness": 5.5}},
    ]:
        with pytest.raises(ValidationError):
            validate_project_payload(bad)

    # Control chars stripped cleanly
    cleaned = validate_project_payload({**base, "name": "Clean\x00Name\x07"})
    assert cleaned["name"] == "CleanName"

    assert validate_workspace_token("../bad_path") is None
    assert validate_workspace_token("too_short") is None
    assert validate_workspace_token("bad space token 123456") is None
    token = ensure_workspace_token(None)
    assert validate_workspace_token(token) == token
