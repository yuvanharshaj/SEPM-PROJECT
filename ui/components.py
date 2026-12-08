"""Shared UI components, step bar, header popover, answer cards, and workspace state."""

import html
import hashlib
from typing import Optional, List, Dict, Any, Callable
import streamlit as st

from db.database import DatabaseManager
from security.limits import RateLimitExceededError, QuotaExceededError
from security.validation import ensure_workspace_token, validate_workspace_token, ValidationError
from ui.theme import inject_theme
from ui.icons import get_icon_tile_html, render_check_svg
from ui.flow import (
    HOME_STEP,
    STEPS,
    StepInfo,
    get_step_by_slug,
    get_prev_next,
)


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


def init_app_state() -> None:
    """Initialize workspace-scoped database and default session state variables."""
    if "currency" not in st.session_state:
        st.session_state.currency = "INR"
    if "show_academic_details" not in st.session_state:
        st.session_state.show_academic_details = False
    if "completed_steps" not in st.session_state:
        st.session_state.completed_steps = set()

    ws_token = get_active_workspace_token()
    db: Optional[DatabaseManager] = st.session_state.get("db")
    if db is None or getattr(db, "workspace_id", None) != ws_token:
        db = DatabaseManager(workspace_id=ws_token)
        st.session_state.db = db

    projects = db.list_projects()
    if "current_project_id" not in st.session_state or not st.session_state.current_project_id:
        owned = [p for p in projects if not p.get("is_template")]
        if owned:
            newest = max(owned, key=lambda p: (str(p.get("updated_at") or ""), int(p.get("id", 0))))
            st.session_state.current_project_id = newest["id"]
        else:
            st.session_state.current_project_id = projects[0]["id"] if projects else None

    active_id = st.session_state.get("current_project_id")
    active = db.get_project_by_id(active_id) if active_id else None
    if active is None and projects:
        active_id = projects[0]["id"]
        st.session_state.current_project_id = active_id
        active = db.get_project_by_id(active_id)
    st.session_state.current_project = active


def save_active_project(data: Dict[str, Any], message: Optional[str] = None) -> bool:
    """Validate and save (or copy-on-edit) the active project with friendly error reporting."""
    db: DatabaseManager = st.session_state.db
    try:
        saved_id = db.save_complete_project(data)
        st.session_state.current_project_id = saved_id
        st.session_state.current_project = db.get_project_by_id(saved_id)
        if message:
            st.session_state._save_feedback = message
        return True
    except (ValidationError, RateLimitExceededError, QuotaExceededError, PermissionError) as exc:
        st.error(f"Could not save changes: {exc} Check the highlighted values and try again.")
        return False
    except Exception:
        st.error("Unable to save changes right now. Please review your entries and try again.")
        return False


def reload_current_project() -> None:
    """Refresh active project data from database."""
    db: DatabaseManager = st.session_state.db
    if st.session_state.get("current_project_id"):
        st.session_state.current_project = db.get_project_by_id(st.session_state.current_project_id)


def is_academic_mode() -> bool:
    """Return True when 'Show academic details' is toggled ON."""
    return bool(st.session_state.get("show_academic_details", False))


def seed_widget_value(key: str, default_value: Any, version_tag: Any = None) -> None:
    """Seed session state for a clearable widget once per version_tag without resetting user clears."""
    marker_key = f"_seed_{key}"
    if key not in st.session_state or (version_tag is not None and st.session_state.get(marker_key) != version_tag):
        st.session_state[key] = default_value
        st.session_state[marker_key] = version_tag


def mark_step_completed(step_num: int) -> None:
    """Record step completion and mark it for checkmark draw animation on next view."""
    if step_num < 1:
        return
    completed = set(st.session_state.get("completed_steps", set()))
    if step_num not in completed:
        st.session_state._newly_completed_step = step_num
    completed.add(step_num)
    st.session_state.completed_steps = completed


def switch_to_step(target_slug: str) -> None:
    """Navigate cleanly to target page via st.switch_page when app router is active."""
    page_map = st.session_state.get("_page_map", {})
    target_page = page_map.get(target_slug)
    if target_page is not None:
        st.switch_page(target_page)
    else:
        st.session_state._pending_slug = target_slug
        st.rerun()


def render_inline_confirmation(text: str) -> None:
    """Render calm inline confirmation banner with an animated check SVG."""
    check_svg = render_check_svg(size=18, animated=True, seq=int(st.session_state.get("_nav_seq", 1)))
    st.markdown(
        f'<div class="pc-confirm-inline" role="status">{check_svg}'
        f'<span>{html.escape(text)}</span></div>',
        unsafe_allow_html=True,
    )


def render_empty_state(
    title: str,
    message: str,
    button_label: Optional[str] = None,
    target_slug: Optional[str] = None,
    key: str = "empty_action",
) -> None:
    """Render friendly empty-state card with custom SVG illustration and clear action."""
    with st.container(border=True):
        tile = get_icon_tile_html("empty", tile_size=60, icon_size=30, alt=title)
        st.markdown(
            f'<div class="pc-empty-state">{tile}'
            f'<div class="pc-answer-title">{html.escape(title)}</div>'
            f'<p class="pc-answer-body">{html.escape(message)}</p></div>',
            unsafe_allow_html=True,
        )
        if button_label and target_slug:
            if st.button(button_label, type="secondary", icon=":material/arrow_forward:", width="stretch", key=key):
                switch_to_step(target_slug)


def render_metric_card(
    label: str,
    value: str,
    icon: str = "compass",
    delta: Optional[str] = None,
    delta_color: str = "normal",
    help: Optional[str] = None,
) -> None:
    """Render a solid card metric with duotone SVG tile and tabular value."""
    with st.container(border=True):
        svg = get_icon_tile_html(icon, tile_size=44, icon_size=22)
        st.markdown(svg.replace('pc-svg-tile"', 'pc-svg-tile pc-metric-tile"'), unsafe_allow_html=True)
        st.metric(label=label, value=value, delta=delta, delta_color=delta_color, help=help)


def render_answer_card(
    slug: str,
    icon: str,
    headline: str,
    detail: str,
    tone: str = "ok",
    status_label: Optional[str] = None,
    kpi_int: Optional[int] = None,
    kpi_prefix: str = "",
    kpi_suffix: str = "",
    celebrate: bool = False,
) -> None:
    """Render prominent plain-language answer card with pop-in & CSS @property counter on result change."""
    sig_raw = f"{slug}|{headline}|{detail}|{kpi_int}|{kpi_prefix}|{kpi_suffix}|{tone}"
    sig_hash = hashlib.sha256(sig_raw.encode("utf-8")).hexdigest()[:12]
    hash_key = f"_ans_hash_{slug}"
    seq_key = f"_ans_seq_{slug}"
    prev_hash = st.session_state.get(hash_key)
    result_changed = prev_hash != sig_hash
    if result_changed:
        st.session_state[hash_key] = sig_hash
        st.session_state[seq_key] = int(st.session_state.get(seq_key, 0)) + 1
    ans_seq = int(st.session_state.get(seq_key, 1))

    # Emit answer pop-in and @property count-up scoped cleanly only when answer changes
    css_parts = []
    if result_changed:
        css_parts.append(
            f"@keyframes pcAnsPop_{ans_seq} {{ from {{ opacity: 0; transform: scale(0.98); }} to {{ opacity: 1; transform: scale(1); }} }} "
            f"[data-testid=\"stLayoutWrapper\"] > [data-testid=\"stVerticalBlock\"]:has(.pc-ans-id-{ans_seq}), "
            f"[data-testid=\"stVerticalBlockBorderWrapper\"]:has(.pc-ans-id-{ans_seq}) {{ "
            f"animation: pcAnsPop_{ans_seq} 250ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }}"
        )
    if kpi_int is not None:
        t_int = max(0, int(kpi_int))
        css_parts.append(
            f"@property --pc-cnt-{ans_seq} {{ syntax: \"<integer>\"; initial-value: {t_int}; inherits: false; }} "
            f"@keyframes pcCntUp_{ans_seq} {{ from {{ --pc-cnt-{ans_seq}: 0; }} to {{ --pc-cnt-{ans_seq}: {t_int}; }} }} "
            f".pc-cnt-{ans_seq} {{ --pc-cnt-{ans_seq}: {t_int}; counter-reset: pcVal var(--pc-cnt-{ans_seq}); "
            f"animation: pcCntUp_{ans_seq} 550ms ease-out both; }} "
            f".pc-cnt-{ans_seq}::before {{ content: counter(pcVal); }} "
            f".pc-cnt-fallback-{ans_seq} {{ display: none; }} "
            f"@media (prefers-reduced-motion: reduce) {{ .pc-cnt-{ans_seq} {{ display: none; }} .pc-cnt-fallback-{ans_seq} {{ display: inline; }} }}"
        )

    if css_parts:
        style_tag = f"<style>{' '.join(css_parts)}</style>"
        if hasattr(st, "html"):
            st.html(style_tag)
        else:
            st.markdown(style_tag, unsafe_allow_html=True)

    tone_cls = {"ok": "pc-status-ok", "warn": "pc-status-warn", "danger": "pc-status-danger"}.get(tone, "pc-status-ok")
    default_badge = {"ok": "On track", "warn": "Worth a look", "danger": "Needs action"}.get(tone, "On track")
    badge_text = status_label or default_badge
    badge_icon = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">'
        + (
            '<path d="M5 12.5l4.5 4.5L19 7"/>'
            if tone == "ok"
            else '<circle cx="12" cy="12" r="9"/><line x1="12" y1="8" x2="12" y2="12"/><circle cx="12" cy="16" r="0.8"/>'
        )
        + "</svg>"
    )

    tile_html = get_icon_tile_html(icon, tile_size=52, icon_size=26, alt=headline)
    kpi_html = ""
    if kpi_int is not None:
        full_text = f"{html.escape(kpi_prefix)}{kpi_int}{html.escape(kpi_suffix)}"
        kpi_html = (
            f'<div class="pc-answer-kpi" aria-label="{full_text}">'
            f'{html.escape(kpi_prefix)}'
            f'<span class="pc-cnt-{ans_seq}" aria-hidden="true"></span>'
            f'<span class="pc-cnt-fallback-{ans_seq}">{kpi_int}</span>'
            f'{html.escape(kpi_suffix)}'
            f'</div>'
        )

    celebrate_html = ""
    if celebrate:
        celebrate_html = (
            '<div class="pc-celebrate-badge" role="status">'
            f'{render_check_svg(size=18, animated=True, seq=ans_seq)}'
            '<span>All 7 planning steps complete</span>'
            '</div>'
        )

    with st.container(border=True):
        body_html = (
            f'<span class="pc-answer-marker pc-ans-id-{ans_seq}" aria-hidden="true"></span>'
            '<div class="pc-answer-head">'
            f'{tile_html}'
            '<div>'
            f'<span class="pc-status-pill {tone_cls}">{badge_icon}<span>{html.escape(badge_text)}</span></span>'
            f'<div class="pc-answer-title">{html.escape(headline)}</div>'
            f'{kpi_html}'
            '</div>'
            '</div>'
            f'<p class="pc-answer-body">{html.escape(detail)}</p>'
            f'{celebrate_html}'
        )
        st.markdown(body_html, unsafe_allow_html=True)


def render_help_popover(
    explanation: str,
    bullets: Optional[List[str]] = None,
    label: str = "What does this mean?",
) -> None:
    """Render an accessible plain-language help popover near the bottom of a step."""
    with st.popover(label, icon=":material/help:"):
        st.markdown(explanation)
        if bullets:
            for item in bullets:
                st.markdown(f"- {item}")


def render_score_ring(
    score: float,
    max_score: float = 5.0,
    title: str = "Overall Quality Score",
    subtitle: str = "",
) -> None:
    """Render an inline SVG circular progress gauge with accessible labels."""
    pct = max(0.0, min(100.0, (score / max_score) * 100.0 if max_score > 0 else 0.0))
    radius = 50.0
    circumference = 2.0 * 3.14159265 * radius
    dash_offset = circumference * (1.0 - (pct / 100.0))
    ring_stroke = "#B7791F" if pct < 60.0 else "var(--pc-ring-color)"

    html_block = (
        '<div class="pc-ring-wrap">'
        '<svg width="116" height="116" viewBox="0 0 120 120" role="img" '
        f'aria-label="{html.escape(title)}: {score:.2f} out of {max_score:.1f} ({pct:.0f}%)">'
        '<circle cx="60" cy="60" r="50" fill="none" stroke="var(--pc-track-bg)" stroke-width="10"/>'
        f'<circle class="pc-ring-progress" cx="60" cy="60" r="50" fill="none" stroke="{ring_stroke}" '
        'stroke-width="10" stroke-linecap="round" '
        f'stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{dash_offset:.2f}" '
        'transform="rotate(-90 60 60)"/>'
        f'<text x="60" y="57" text-anchor="middle" fill="var(--pc-text)" '
        'font-family="Inter, sans-serif" font-size="20" font-weight="700">'
        f'{pct:.0f}%</text>'
        f'<text x="60" y="76" text-anchor="middle" fill="var(--pc-muted)" '
        'font-family="Inter, sans-serif" font-size="14" font-weight="600">'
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
    """Render concise animated horizontal green ranking bars."""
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
    """Render an accessible, responsive HTML-escaped solid table with wrapped text."""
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
                icon_sym = "!" if badge in ("Critical", "High", "Medium") else "OK"
                content = f'<span class="{b_cls}"><span aria-hidden="true">[{icon_sym}]</span> {val}</span>'
            else:
                content = val
            tds.append(f"<td{cls}>{content}</td>")
        body_rows.append("<tr>" + "".join(tds) + "</tr>")

    table_html = (
        '<div class="pc-table-wrap" tabindex="0" role="region" aria-label="Scrollable data table">'
        '<table class="pc-table">'
        f'<thead><tr>{"".join(th_cells)}</tr></thead>'
        f'<tbody>{"".join(body_rows)}</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)


def render_header_row(current_slug: str) -> StepInfo:
    """Render the brand left wordmark + compact top-right Settings gear popover."""
    init_app_state()
    step = get_step_by_slug(current_slug)

    prev_slug = st.session_state.get("_active_slug")
    prev_step = int(st.session_state.get("_active_step_num", 0))
    animate_enter = prev_slug != current_slug
    if animate_enter:
        st.session_state._active_slug = current_slug
        st.session_state._active_step_num = step.step_num
        st.session_state._nav_seq = int(st.session_state.get("_nav_seq", 0)) + 1
    nav_seq = int(st.session_state.get("_nav_seq", 1))

    inject_theme(
        animate_enter=animate_enter,
        nav_seq=nav_seq,
        prev_step=prev_step,
        curr_step=step.step_num,
    )

    db: DatabaseManager = st.session_state.db
    projects = db.list_projects()
    if st.session_state.get("_blank_draft") and current_slug == "about-project":
        active_name = "New project draft"
    else:
        active = st.session_state.get("current_project") or (projects[0] if projects else {})
        active_name = str(active.get("name", "New project"))
    curr = st.session_state.get("currency", "INR")
    ws_token = get_active_workspace_token()

    col_brand, col_ctrl = st.columns([5.0, 1.0], vertical_alignment="center")
    with col_brand:
        logo_tile = get_icon_tile_html("compass", tile_size=40, icon_size=22, alt="ProcessCompass")
        st.markdown(
            '<div class="pc-brand-row">'
            f'{logo_tile}'
            '<div>'
            '<div class="pc-brand-title">ProcessCompass</div>'
            f'<div class="pc-brand-sub">{html.escape(active_name)} · {html.escape(curr)}</div>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    with col_ctrl:
        st.markdown('<span class="pc-settings-pop-marker" aria-hidden="true"></span>', unsafe_allow_html=True)
        with st.popover("Settings", icon=":material/settings:", help="Settings"):
            st.markdown("**Project you are planning**")
            proj_dict = {p["id"]: p["name"] for p in projects}
            curr_id = st.session_state.get("current_project_id")
            if curr_id not in proj_dict and projects:
                curr_id = projects[0]["id"]
            if proj_dict:
                proj_key = f"header_proj_{current_slug}"
                sync_proj_key = f"_synced_proj_{current_slug}"
                if curr_id != st.session_state.get(sync_proj_key):
                    st.session_state[proj_key] = curr_id
                    st.session_state[sync_proj_key] = curr_id
                selected_id = st.selectbox(
                    "Active project",
                    options=list(proj_dict.keys()),
                    format_func=lambda x: proj_dict.get(x, str(x)),
                    placeholder="Choose an active project",
                    key=proj_key,
                )
                if selected_id is not None and selected_id != st.session_state.get("current_project_id"):
                    st.session_state[sync_proj_key] = selected_id
                    st.session_state._blank_draft = False
                    st.session_state.current_project_id = selected_id
                    st.session_state.current_project = db.get_project_by_id(selected_id)
                    st.rerun()

            st.markdown("**Currency**")
            currencies = ["INR", "USD", "EUR"]
            curr_labels = {"INR": "INR (₹)", "USD": "USD ($)", "EUR": "EUR (€)"}
            curr_key = f"header_curr_{current_slug}"
            sync_curr_key = f"_synced_curr_{current_slug}"
            if curr != st.session_state.get(sync_curr_key):
                st.session_state[curr_key] = curr
                st.session_state[sync_curr_key] = curr
            selected_curr = st.selectbox(
                "Currency display",
                options=currencies,
                format_func=lambda c: curr_labels.get(c, c),
                placeholder="Choose a currency",
                key=curr_key,
            )
            if selected_curr is not None and selected_curr != st.session_state.get("currency"):
                st.session_state[sync_curr_key] = selected_curr
                st.session_state.currency = selected_curr
                st.rerun()

            st.divider()
            acad_state = bool(st.session_state.get("show_academic_details", False))
            acad_key = f"header_acad_{current_slug}"
            sync_acad_key = f"_synced_acad_{current_slug}"
            if acad_state != st.session_state.get(sync_acad_key):
                st.session_state[acad_key] = acad_state
                st.session_state[sync_acad_key] = acad_state
            acad_val = st.toggle(
                "Show academic details",
                key=acad_key,
                help="Turn on to see 24CS51 syllabus modules, CO tags, and technical formulas.",
            )
            if acad_val != acad_state:
                st.session_state[sync_acad_key] = acad_val
                st.session_state.show_academic_details = acad_val
                st.rerun()

            st.divider()
            st.markdown("**Save your workspace**")
            st.caption("Copy or bookmark this private link so you can keep coming back to your saved work.")
            st.code(f"?ws={ws_token}", language=None)
            if st.button("Copy my workspace link", icon=":material/link:", width="stretch", key=f"copy_ws_{current_slug}"):
                st.session_state[f"_show_ws_copied_{current_slug}"] = True
            if st.session_state.get(f"_show_ws_copied_{current_slug}"):
                st.info(f"Workspace key ready above (?ws={ws_token}). Use the copy icon on the box above or bookmark this tab.")

    return step


def render_step_bar(current_step_num: int) -> None:
    """Render connected 8-step bar with animated track, checkmarks, and accessible buttons."""
    completed = set(st.session_state.get("completed_steps", set()))
    newly_done = st.session_state.pop("_newly_completed_step", None)
    nav_seq = int(st.session_state.get("_nav_seq", 1))
    pct = max(0.0, min(100.0, ((current_step_num - 1) / 7.0) * 100.0))

    nodes_html = []
    for s in STEPS:
        if s.step_num == current_step_num:
            cls = "pc-step-node pc-step-node-current"
            inner = str(s.step_num)
        elif s.step_num in completed:
            cls = "pc-step-node pc-step-node-done"
            inner = render_check_svg(size=16, animated=(newly_done == s.step_num), seq=nav_seq)
        else:
            cls = "pc-step-node pc-step-node-upcoming"
            inner = str(s.step_num)
        nodes_html.append(f'<div class="{cls}" aria-hidden="true">{inner}</div>')

    rail_html = (
        '<div class="pc-stepper-wrap" role="navigation" aria-label="Project planning steps">'
        '<div class="pc-stepper-rail" aria-hidden="true">'
        f'<div class="pc-stepper-track"><div class="pc-stepper-fill" style="width: {pct:.2f}%;"></div></div>'
        f'{"".join(nodes_html)}'
        '</div>'
        '</div>'
    )
    st.markdown(rail_html, unsafe_allow_html=True)

    cols = st.columns(8)
    for col, s in zip(cols, STEPS):
        with col:
            state = "current" if s.step_num == current_step_num else ("done" if s.step_num in completed else "upcoming")
            st.markdown(
                f'<span class="pc-step-btn-marker pc-step-state-{state}" aria-hidden="true"></span>',
                unsafe_allow_html=True,
            )
            icon_str = ":material/check:" if state == "done" else s.material_icon
            label = f"{s.step_num}. {s.short_label}"
            if st.button(
                label,
                icon=icon_str,
                key=f"stepbar_{current_step_num}_{s.step_num}",
                width="stretch",
                help=f"Step {s.step_num}: {s.plain_title}",
            ):
                if s.step_num != current_step_num:
                    switch_to_step(s.slug)


def render_step_shell_top(slug: str) -> StepInfo:
    """Render top brand row, step bar (for steps 1-8), H1, plain subtitle, and academic banner."""
    step = render_header_row(slug)
    if step.step_num >= 1:
        render_step_bar(step.step_num)

    st.title(step.plain_title, anchor=False)
    st.write(step.what_it_does)

    if is_academic_mode():
        st.markdown(
            '<div class="pc-academic-banner">'
            f'<span class="pc-academic-chip">{html.escape(step.module_chip)}</span>'
            f'<span class="pc-academic-tech">Technical module: {html.escape(step.tech_title)}</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.caption(f"Formula reference: {step.formula_note}")

    feedback = st.session_state.pop("_save_feedback", None)
    if feedback:
        render_inline_confirmation(feedback)

    return step


def render_page_header(title: str, caption: str) -> None:
    """Compatibility helper if called directly without guided slug."""
    render_header_row("home")
    st.title(title, anchor=False)
    st.write(caption)


def render_step_footer(
    slug: str,
    on_before_next: Optional[Callable[[], bool]] = None,
) -> None:
    """Render accessible bottom Back and single primary Next buttons."""
    step = get_step_by_slug(slug)
    prev_step, next_step = get_prev_next(slug)
    st.divider()

    col_back, col_next = st.columns([1, 1.35])
    with col_back:
        if prev_step is not None:
            back_label = f"Back: {prev_step.short_label if prev_step.step_num == 0 else prev_step.plain_title}"
            if st.button(
                back_label,
                icon=":material/arrow_back:",
                type="secondary",
                width="stretch",
                key=f"footer_back_{slug}",
            ):
                switch_to_step(prev_step.slug)

    with col_next:
        if next_step is not None:
            if st.button(
                f"Next: {next_step.plain_title}",
                icon=":material/arrow_forward:",
                type="primary",
                width="stretch",
                key=f"footer_next_{slug}",
            ):
                ok = True if on_before_next is None else bool(on_before_next())
                if ok:
                    if step.step_num >= 1:
                        mark_step_completed(step.step_num)
                    switch_to_step(next_step.slug)
        elif step.step_num == 8:
            if st.button(
                "Plan another project",
                icon=":material/explore:",
                type="secondary",
                width="stretch",
                key=f"footer_home_{slug}",
            ):
                switch_to_step(HOME_STEP.slug)
