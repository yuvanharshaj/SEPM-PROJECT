"""Shared UI components, Lucide-style inline SVG icons, state management, and page headers."""

import html
from typing import Optional, List, Dict, Any
import streamlit as st
from db.database import DatabaseManager
from security.limits import RateLimitExceededError, QuotaExceededError
from security.validation import ensure_workspace_token, validate_workspace_token, ValidationError
from ui.theme import inject_theme


LUCIDE_SVGS = {
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "sliders": '<line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="2" x2="6" y1="14" y2="14"/><line x1="10" x2="14" y1="8" y2="8"/><line x1="18" x2="22" y1="16" y2="16"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
    "percent": '<line x1="19" x2="5" y1="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "calendar": '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
    "cpu": '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "trending": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
}


def get_icon_tile_html(icon: str = "activity") -> str:
    """Return a decorative Lucide-style inline SVG wrapped inside a round green tile."""
    paths = LUCIDE_SVGS.get(icon, LUCIDE_SVGS["activity"])
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )
    return f'<div class="pc-icon-tile" aria-hidden="true">{svg}</div>'


def render_metric_card(
    label: str,
    value: str,
    icon: str = "activity",
    delta: Optional[str] = None,
    delta_color: str = "normal",
    help: Optional[str] = None,
) -> None:
    """Render a frosted glass metric card with a left round icon tile and tabular number."""
    with st.container(border=True):
        st.markdown(get_icon_tile_html(icon), unsafe_allow_html=True)
        st.metric(label=label, value=value, delta=delta, delta_color=delta_color, help=help)


def render_score_ring(
    score: float,
    max_score: float = 5.0,
    title: str = "Overall McCall Quality Index",
    subtitle: str = "",
) -> None:
    """Render an inline SVG circular progress gauge animating from 0 to score."""
    pct = max(0.0, min(100.0, (score / max_score) * 100.0 if max_score > 0 else 0.0))
    radius = 50.0
    circumference = 2.0 * 3.14159265 * radius  # ~314.16
    dash_offset = circumference * (1.0 - (pct / 100.0))

    if pct < 60.0:
        ring_stroke = "#B7791F"
    else:
        ring_stroke = "var(--pc-ring-color)"

    html_block = (
        '<div class="pc-ring-wrap">'
        '<svg width="116" height="116" viewBox="0 0 120 120" role="img" '
        f'aria-label="{html.escape(title)}: {score:.2f} out of {max_score:.1f} ({pct:.0f}%)">'
        '<circle cx="60" cy="60" r="50" fill="none" stroke="var(--pc-bar-track)" stroke-width="10"/>'
        f'<circle class="pc-ring-progress" cx="60" cy="60" r="50" fill="none" stroke="{ring_stroke}" '
        'stroke-width="10" stroke-linecap="round" '
        f'stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{dash_offset:.2f}" '
        'transform="rotate(-90 60 60)"/>'
        f'<text x="60" y="58" text-anchor="middle" fill="var(--pc-text)" '
        'font-family="Inter, sans-serif" font-size="20" font-weight="600">'
        f'{pct:.0f}%</text>'
        f'<text x="60" y="76" text-anchor="middle" fill="var(--pc-muted)" '
        'font-family="Inter, sans-serif" font-size="11" font-weight="500">'
        f'{score:.2f} / {max_score:.1f}</text>'
        '</svg>'
        '<div class="pc-ring-meta">'
        f'<div class="pc-ring-title">{html.escape(title)}</div>'
        f'<div class="pc-ring-score pc-tabular">{score:.2f} / {max_score:.1f} ({pct:.1f}%)</div>'
        f'<div class="pc-ring-sub">{html.escape(subtitle)}</div>'
        '</div>'
        '</div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)


def render_ranking_bars(items: List[Dict[str, Any]], max_items: int = 3) -> None:
    """Render concise animated horizontal green ranking bars inside a container."""
    rows_html = []
    for item in items[:max_items]:
        name = html.escape(str(item.get("name", "")))
        pct = max(0.0, min(100.0, float(item.get("percentage", 0.0))))
        rows_html.append(
            '<div class="pc-rank-row">'
            f'<div class="pc-rank-meta"><span>{name}</span><span class="pc-tabular">{pct:.1f}%</span></div>'
            '<div class="pc-bar-track">'
            f'<div class="pc-bar-fill" style="width: {pct:.1f}%;"></div>'
            '</div>'
            '</div>'
        )
    st.markdown("".join(rows_html), unsafe_allow_html=True)


def render_wrapped_table(
    headers: List[str],
    rows: List[List[Dict[str, Any]]],
) -> None:
    """Render an accessible, responsive HTML-escaped table with wrapped prose and right-aligned numbers."""
    th_cells = []
    for idx, h in enumerate(headers):
        cls = ' class="num"' if any(r[idx].get("numeric") for r in rows[:1]) else ""
        th_cells.append(f"<th{cls}>{html.escape(h)}</th>")

    body_rows = []
    for row in rows:
        tds = []
        for cell in row:
            val = html.escape(str(cell.get("text", "")))
            badge = cell.get("badge")
            classes = []
            if cell.get("numeric"):
                classes.append("num")
            if cell.get("nowrap"):
                classes.append("nowrap")
            cls = f' class="{" ".join(classes)}"' if classes else ""
            if badge:
                b_cls = {
                    "Critical": "pc-badge pc-badge-critical",
                    "High": "pc-badge pc-badge-medium",
                    "Medium": "pc-badge pc-badge-medium",
                    "Low": "pc-badge pc-badge-low",
                }.get(badge, "pc-badge pc-badge-low")
                content = f'<span class="{b_cls}">{val}</span>'
            else:
                content = val
            tds.append(f"<td{cls}>{content}</td>")
        body_rows.append("<tr>" + "".join(tds) + "</tr>")

    table_html = (
        '<div class="pc-table-wrap">'
        '<table class="pc-table">'
        f'<thead><tr>{"".join(th_cells)}</tr></thead>'
        f'<tbody>{"".join(body_rows)}</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)


def get_active_workspace_token() -> str:
    """Retrieve or generate and persist the visitor's URL capability workspace token."""
    raw_ws = None
    try:
        qp_val = st.query_params.get("ws")
        if isinstance(qp_val, list):
            qp_val = qp_val[0] if qp_val else None
        raw_ws = validate_workspace_token(qp_val)
    except (RuntimeError, AttributeError, KeyError):
        raw_ws = None

    if raw_ws is None:
        raw_ws = validate_workspace_token(st.session_state.get("_workspace_token"))
    if raw_ws is None:
        raw_ws = ensure_workspace_token(None)

    st.session_state._workspace_token = raw_ws
    try:
        if st.query_params.get("ws") != raw_ws:
            st.query_params["ws"] = raw_ws
    except (RuntimeError, AttributeError):
        pass
    return raw_ws


def init_app_state():
    """Initialize workspace-scoped database and default session state variables."""
    if "currency" not in st.session_state:
        st.session_state.currency = "INR"

    ws_token = get_active_workspace_token()
    db: Optional[DatabaseManager] = st.session_state.get("db")
    if db is None or getattr(db, "workspace_id", None) != ws_token:
        db = DatabaseManager(workspace_id=ws_token)
        st.session_state.db = db

    projects = db.list_projects()

    if "current_project_id" not in st.session_state or not st.session_state.current_project_id:
        st.session_state.current_project_id = projects[0]["id"] if projects else None

    active_id = st.session_state.get("current_project_id")
    active = db.get_project_by_id(active_id) if active_id else None
    if active is None and projects:
        active_id = projects[0]["id"]
        st.session_state.current_project_id = active_id
        active = db.get_project_by_id(active_id)
    st.session_state.current_project = active


def save_active_project(data: Dict[str, Any]) -> bool:
    """Validate, persist (or copy-on-edit) active project cleanly with friendly error reporting."""
    db: DatabaseManager = st.session_state.db
    try:
        saved_id = db.save_complete_project(data)
        st.session_state.current_project_id = saved_id
        st.session_state.current_project = db.get_project_by_id(saved_id)
        return True
    except (ValidationError, RateLimitExceededError, QuotaExceededError, PermissionError) as exc:
        st.error(str(exc))
        return False
    except Exception:
        st.error("Unable to save changes. Please verify your inputs and try again.")
        return False


def reload_current_project():
    """Refresh active project data from database."""
    db: DatabaseManager = st.session_state.db
    if st.session_state.get("current_project_id"):
        st.session_state.current_project = db.get_project_by_id(st.session_state.current_project_id)


def render_page_header(title: str, caption: str):
    """Render sentence-case page header with compact right-aligned glass popover controls."""
    init_app_state()

    prev_page = st.session_state.get("_active_page_name")
    animate_enter = prev_page != title
    if animate_enter:
        st.session_state._active_page_name = title
        st.session_state._nav_seq = int(st.session_state.get("_nav_seq", 0)) + 1
    nav_seq = int(st.session_state.get("_nav_seq", 1))

    inject_theme(animate_enter=animate_enter, nav_seq=nav_seq)

    db: DatabaseManager = st.session_state.db
    projects = db.list_projects()
    active = st.session_state.get("current_project") or (projects[0] if projects else {})
    active_name = str(active.get("name", "Project"))
    short_name = active_name if len(active_name) <= 20 else f"{active_name[:18]}..."
    curr = st.session_state.get("currency", "INR")
    pop_label = f"{short_name} · {curr}"

    col_title, col_ctrl = st.columns([3.5, 1.3], vertical_alignment="center")
    with col_title:
        st.title(title, anchor=False)
        st.caption(caption)

    with col_ctrl:
        with st.popover(pop_label, width="stretch"):
            st.markdown("**Active project**")
            proj_dict = {p["id"]: p["name"] for p in projects}
            curr_id = st.session_state.get("current_project_id")
            if curr_id not in proj_dict and projects:
                curr_id = projects[0]["id"]
            if proj_dict:
                selected_id = st.selectbox(
                    "Active project",
                    options=list(proj_dict.keys()),
                    format_func=lambda x: proj_dict.get(x, str(x)),
                    index=list(proj_dict.keys()).index(curr_id) if curr_id in proj_dict else 0,
                    key=f"header_proj_{title}",
                    label_visibility="collapsed",
                )
                if selected_id != st.session_state.get("current_project_id"):
                    st.session_state.current_project_id = selected_id
                    st.session_state.current_project = db.get_project_by_id(selected_id)
                    st.rerun()

            st.markdown("**Currency**")
            currencies = ["INR", "USD", "EUR"]
            curr_labels = {"INR": "INR (₹)", "USD": "USD ($)", "EUR": "EUR (€)"}
            selected_curr = st.selectbox(
                "Currency",
                options=currencies,
                format_func=lambda c: curr_labels.get(c, c),
                index=currencies.index(curr) if curr in currencies else 0,
                key=f"header_curr_{title}",
                label_visibility="collapsed",
            )
            if selected_curr != st.session_state.get("currency"):
                st.session_state.currency = selected_curr
                st.rerun()
