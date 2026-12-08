"""Start here home page for the 7-step ProcessCompass planning workflow."""

import html
import streamlit as st

from db.database import DatabaseManager
from ui.components import (
    render_step_shell_top,
    render_help_popover,
    switch_to_step,
)
from ui.format import format_currency
from ui.icons import get_icon_tile_html
from ui.flow import SAMPLE_EXAMPLE_CARDS, STEP_BY_NUM


def render_home_page() -> None:
    render_step_shell_top("home")

    db: DatabaseManager = st.session_state.db
    projects = db.list_projects()
    curr = st.session_state.get("currency", "INR")
    active = st.session_state.get("current_project")

    with st.container(border=True):
        st.markdown('<span class="pc-answer-marker" aria-hidden="true"></span>', unsafe_allow_html=True)
        head_title = "Start planning your project"
        if active:
            sub = (
                f"Currently selected: {active.get('name', 'Project')} "
                f"({active.get('team_size', 0)} people, {active.get('duration', 0)} months). "
                "You can keep using it or pick any example below."
            )
        else:
            sub = "Create your project profile in Step 1 or pick a ready-made example below."

        tile = get_icon_tile_html("compass", tile_size=52, icon_size=26, alt="ProcessCompass guide")
        st.markdown(
            '<div class="pc-answer-head">'
            f'{tile}'
            '<div>'
            f'<div class="pc-answer-title">{html.escape(head_title)}</div>'
            f'<p class="pc-answer-body">{html.escape(sub)}</p>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

        col_go, col_new = st.columns([1.3, 1])
        with col_go:
            if st.button(
                "Start planning",
                icon=":material/play_arrow:",
                type="primary",
                width="stretch",
                key="home_start_planning",
            ):
                st.session_state._blank_draft = False
                st.session_state.completed_steps = set()
                switch_to_step(STEP_BY_NUM[1].slug)
        with col_new:
            if st.button(
                "Start a new blank project",
                icon=":material/add:",
                type="secondary",
                width="stretch",
                key="home_start_blank",
            ):
                st.session_state._blank_draft = True
                st.session_state.completed_steps = set()
                switch_to_step(STEP_BY_NUM[1].slug)

    st.markdown("## Try an example")
    st.caption("Pick a sample project to prefill every step with realistic numbers. Your edits stay private to your workspace link.")

    # Match the 3 curated examples by name cleanly
    by_name = {p["name"]: p for p in projects}
    example_names = list(SAMPLE_EXAMPLE_CARDS.keys())
    cols = st.columns(3)

    for idx, (col, ex_name) in enumerate(zip(cols, example_names)):
        meta = SAMPLE_EXAMPLE_CARDS[ex_name]
        proj_row = by_name.get(ex_name)
        with col:
            with st.container(border=True):
                st.markdown('<span class="pc-clickable-marker" aria-hidden="true"></span>', unsafe_allow_html=True)
                tile_html = get_icon_tile_html(meta["icon"], tile_size=46, icon_size=23, alt=ex_name)
                budget_txt = (
                    format_currency(proj_row.get("budget", 0), currency=curr, compact=True)
                    if proj_row
                    else ""
                )
                stats_line = (
                    f"{proj_row.get('team_size', 0)} people · {proj_row.get('duration', 0)} months · {budget_txt}"
                    if proj_row
                    else ""
                )
                st.markdown(
                    '<div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.5rem;">'
                    f'{tile_html}'
                    f'<div style="font-weight:700;font-size:1.1rem;color:var(--pc-text);">{html.escape(ex_name)}</div>'
                    '</div>'
                    f'<p style="margin:0 0 0.5rem 0;color:var(--pc-text);font-size:1rem;">{html.escape(meta["blurb"])}</p>'
                    f'<div class="pc-caption" style="margin-bottom:0.75rem;">{html.escape(stats_line)}</div>',
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Use this example",
                    icon=":material/arrow_forward:",
                    type="secondary",
                    width="stretch",
                    key=f"home_example_{idx}",
                ):
                    st.session_state._blank_draft = False
                    if proj_row:
                        st.session_state.current_project_id = proj_row["id"]
                        st.session_state.current_project = db.get_project_by_id(proj_row["id"])
                    st.session_state.completed_steps = set()
                    switch_to_step(STEP_BY_NUM[1].slug)

    st.write("")
    render_help_popover(
        explanation="ProcessCompass walks you through seven short decisions and builds one complete summary report at the end.",
        bullets=[
            "Every example pre-fills realistic project numbers, or choose Start a new blank project for empty fields.",
            "Editing a sample creates your own private copy without changing the shared template.",
            "Open Settings (the gear icon in the top right) anytime to switch currency or turn on 24CS51 academic details.",
        ],
    )
