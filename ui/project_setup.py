"""Step 1: About your project (Project setup and scope drivers)."""

import streamlit as st
import pandas as pd

from db.database import DatabaseManager
from security.limits import RateLimitExceededError
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_help_popover,
    render_empty_state,
    render_step_footer,
    save_active_project,
    seed_widget_value,
)
from ui.flow import (
    STABILITY_PLAIN_LABELS,
    LEVEL_PLAIN_LABELS,
    summarize_project_answer,
)
from ui.format import format_currency, get_currency_symbol


def render_project_setup_page() -> None:
    render_step_shell_top("about-project")

    db: DatabaseManager = st.session_state.db
    all_projects = db.list_projects()
    active = st.session_state.get("current_project")
    curr = st.session_state.get("currency", "INR")
    sym = get_currency_symbol(curr)

    if not active and not st.session_state.get("_blank_draft") and all_projects:
        active = db.get_project_by_id(all_projects[0]["id"])
        st.session_state.current_project = active
        st.session_state.current_project_id = active["id"]

    is_blank = bool(st.session_state.get("_blank_draft", False))

    if not active and not is_blank:
        render_empty_state(
            title="No project open yet",
            message="Create your first project below to begin your 7-step plan.",
        )
        with st.form("first_project_form"):
            new_name = st.text_input("Project name", value="", placeholder="Enter project name, e.g. Campus Library App")
            c1, c2, c3 = st.columns(3)
            with c1:
                new_team = st.number_input("People on your team", min_value=1, max_value=500, value=None, placeholder="Enter team size, e.g. 6")
            with c2:
                new_dur = st.number_input("Planned length (months)", min_value=1, max_value=120, value=None, placeholder="Enter months, e.g. 6")
            with c3:
                new_budget = st.number_input(f"Total budget ({sym})", min_value=100.0, value=None, step=50000.0, placeholder="Enter total budget, e.g. 1500000")
            if st.form_submit_button("Create project", icon=":material/add:", type="secondary"):
                if not new_name.strip() or new_team is None or new_dur is None or new_budget is None:
                    st.error("Please fill in your project name, team size, duration, and budget before creating it.")
                elif save_active_project(
                    {
                        "name": new_name.strip(),
                        "description": "",
                        "team_size": int(new_team),
                        "duration": int(new_dur),
                        "budget": float(new_budget),
                        "req_stability": "Medium",
                        "customer_involvement": "Medium",
                        "risk_level": "Medium",
                        "early_delivery": "Medium",
                        "team_experience": "Medium",
                        "cocomo_mode": "organic",
                        "kloc": 15.0,
                        "risks": [],
                    },
                    message="Created your project.",
                ):
                    st.rerun()
        render_step_footer("about-project")
        return

    pid = "draft" if is_blank else active.get("id", "default")
    levels = ["High", "Medium", "Low"]

    # Maximum 5 visible main inputs
    p_name = st.text_input(
        "Project name",
        value="" if is_blank else str(active.get("name", "")),
        placeholder="Enter project name",
        key=f"setup_name_{pid}",
        help="Give your software project a clear, memorable title.",
    )
    if not is_blank:
        seed_widget_value(f"setup_team_{pid}", int(active.get("team_size", 6)), (pid, active.get("team_size")))
        seed_widget_value(f"setup_dur_{pid}", int(active.get("duration", 8)), (pid, active.get("duration")))
        seed_widget_value(
            f"setup_budget_{pid}",
            max(100.0, float(active.get("budget", 5000000.0))),
            (pid, active.get("budget")),
        )
    c1, c2, c3 = st.columns(3)
    with c1:
        p_team = st.number_input(
            "People on your team",
            min_value=1,
            max_value=500,
            value=None,
            step=1,
            placeholder="Enter team size, e.g. 6",
            key=f"setup_team_{pid}",
        )
    with c2:
        p_dur = st.number_input(
            "Planned length (months)",
            min_value=1,
            max_value=120,
            value=None,
            step=1,
            placeholder="Enter months, e.g. 6",
            key=f"setup_dur_{pid}",
        )
    with c3:
        p_budget = st.number_input(
            f"Total budget ({sym})",
            min_value=100.0,
            max_value=1_000_000_000_000.0,
            value=None,
            step=100000.0,
            placeholder="Enter total budget, e.g. 1500000",
            key=f"setup_budget_{pid}",
        )

    curr_stab = active.get("req_stability", "Medium") if active else "Medium"
    p_stability = st.selectbox(
        "How often might plans change?",
        options=levels,
        index=None if is_blank else (levels.index(curr_stab) if curr_stab in levels else 1),
        format_func=lambda x: STABILITY_PLAIN_LABELS.get(x, x),
        placeholder="Choose how often plans change",
        key=f"setup_stab_{pid}",
    )

    # Everything else cleanly inside "More options"
    with st.expander("More options"):
        p_desc = st.text_area(
            "Short summary of your project",
            value="" if is_blank else str(active.get("description", "")),
            placeholder="Enter a short summary of what the software will do",
            height=96,
            key=f"setup_desc_{pid}",
        )

        d1, d2 = st.columns(2)
        with d1:
            curr_inv = active.get("customer_involvement", "Medium") if active else "Medium"
            p_involvement = st.selectbox(
                "How involved is the user or client?",
                options=levels,
                index=None if is_blank else (levels.index(curr_inv) if curr_inv in levels else 1),
                format_func=lambda x: LEVEL_PLAIN_LABELS.get(x, x),
                placeholder="Choose user involvement",
                key=f"setup_inv_{pid}",
            )
            curr_early = active.get("early_delivery", "Medium") if active else "Medium"
            p_early = st.selectbox(
                "How soon do you need a working version?",
                options=levels,
                index=None if is_blank else (levels.index(curr_early) if curr_early in levels else 1),
                format_func=lambda x: LEVEL_PLAIN_LABELS.get(x, x),
                placeholder="Choose early delivery need",
                key=f"setup_early_{pid}",
            )
        with d2:
            curr_risk = active.get("risk_level", "Medium") if active else "Medium"
            p_risk = st.selectbox(
                "How uncertain or risky is this work?",
                options=levels,
                index=None if is_blank else (levels.index(curr_risk) if curr_risk in levels else 1),
                format_func=lambda x: LEVEL_PLAIN_LABELS.get(x, x),
                placeholder="Choose risk level",
                key=f"setup_risk_{pid}",
            )
            curr_exp = active.get("team_experience", "Medium") if active else "Medium"
            p_exp = st.selectbox(
                "How experienced is the team?",
                options=levels,
                index=None if is_blank else (levels.index(curr_exp) if curr_exp in levels else 1),
                format_func=lambda x: LEVEL_PLAIN_LABELS.get(x, x),
                placeholder="Choose team experience",
                key=f"setup_exp_{pid}",
            )

        def _is_complete() -> bool:
            return (
                bool(p_name.strip())
                and p_team is not None
                and p_dur is not None
                and p_budget is not None
                and p_stability is not None
            )

        def _collect_updates() -> dict:
            b_val = float(p_budget)
            base = (
                {
                    "cocomo_mode": "organic",
                    "kloc": 15.0,
                    "risks": [],
                    "business_case": {
                        "initial_investment": b_val,
                        "annual_benefits": [b_val * 0.45] * 5,
                        "annual_costs": [b_val * 0.12] * 5,
                        "discount_rate_pct": 10.0,
                    },
                    "quality_scores": {
                        "Correctness": 4.0, "Reliability": 4.0, "Efficiency": 3.5,
                        "Integrity": 4.0, "Usability": 4.0, "Maintainability": 4.0,
                        "Flexibility": 3.5, "Testability": 4.0, "Portability": 3.5,
                        "Reusability": 3.5, "Interoperability": 3.5,
                    },
                }
                if is_blank or not active
                else dict(active)
            )
            base["name"] = p_name.strip()
            base["description"] = p_desc.strip()
            base["team_size"] = int(p_team)
            base["duration"] = int(p_dur)
            base["budget"] = b_val
            base["req_stability"] = p_stability or "Medium"
            base["customer_involvement"] = p_involvement or "Medium"
            base["risk_level"] = p_risk or "Medium"
            base["early_delivery"] = p_early or "Medium"
            base["team_experience"] = p_exp or "Medium"
            return base

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Save changes now", icon=":material/save:", type="secondary", width="stretch", key=f"save_btn_{pid}"):
                if not _is_complete():
                    st.error("Please fill in your project name, team size, length, budget, and how often plans change before saving.")
                elif save_active_project(_collect_updates(), message="Saved your project details."):
                    st.session_state._blank_draft = False
                    st.rerun()
        with b2:
            if st.button("Delete this project", icon=":material/delete:", type="secondary", width="stretch", key=f"del_btn_{pid}"):
                if is_blank or not active:
                    st.info("This blank draft has not been saved yet.")
                elif active.get("is_template"):
                    st.info("Built-in sample projects stay saved for everyone. Change any box above and click Save changes now to make your own editable copy.")
                elif len(all_projects) <= 1:
                    st.warning("You need at least one project left in your workspace.")
                else:
                    try:
                        if db.delete_project(active["id"]):
                            rem = db.list_projects()
                            st.session_state.current_project_id = rem[0]["id"]
                            st.session_state.current_project = db.get_project_by_id(rem[0]["id"])
                            st.session_state._save_feedback = "Removed project from your workspace."
                            st.rerun()
                    except RateLimitExceededError as exc:
                        st.error(str(exc))

        st.divider()
        st.markdown("**Start a brand-new project from scratch**")
        with st.form("create_custom_project_form"):
            new_name = st.text_input("New project name", value="", placeholder="e.g. School Library App")
            new_desc = st.text_area("Short description (optional)", value="", placeholder="Enter a short summary of what you want to build", height=72)
            nc1, nc2, nc3 = st.columns(3)
            with nc1:
                new_team = st.number_input("People", min_value=1, max_value=500, value=None, placeholder="e.g. 6", key="new_team_input")
            with nc2:
                new_dur = st.number_input("Months", min_value=1, max_value=120, value=None, placeholder="e.g. 6", key="new_dur_input")
            with nc3:
                new_budget = st.number_input(f"Budget ({sym})", min_value=100.0, value=None, step=50000.0, placeholder="e.g. 1500000", key="new_budget_input")

            if st.form_submit_button("Create custom project", icon=":material/add:", type="secondary", width="stretch"):
                if not new_name.strip() or new_team is None or new_dur is None or new_budget is None:
                    st.error("Please enter a project name, team size, months, and budget before creating it.")
                else:
                    new_data = {
                        "name": new_name.strip(),
                        "description": new_desc.strip(),
                        "team_size": int(new_team),
                        "duration": int(new_dur),
                        "budget": float(new_budget),
                        "req_stability": "Medium",
                        "customer_involvement": "Medium",
                        "risk_level": "Medium",
                        "early_delivery": "Medium",
                        "team_experience": "Medium",
                        "cocomo_mode": "organic",
                        "kloc": 15.0,
                        "risks": [],
                        "business_case": {
                            "initial_investment": float(new_budget),
                            "annual_benefits": [float(new_budget) * 0.45] * 5,
                            "annual_costs": [float(new_budget) * 0.12] * 5,
                            "discount_rate_pct": 10.0,
                        },
                        "quality_scores": {
                            "Correctness": 4.0, "Reliability": 4.0, "Efficiency": 3.5,
                            "Integrity": 4.0, "Usability": 4.0, "Maintainability": 4.0,
                            "Flexibility": 3.5, "Testability": 4.0, "Portability": 3.5,
                            "Reusability": 3.5, "Interoperability": 3.5,
                        },
                    }
                    if save_active_project(new_data, message=f"Created {new_name.strip()}."):
                        st.session_state._blank_draft = False
                        st.rerun()

        st.divider()
        st.markdown("**All projects in this workspace**")
        df_samples = pd.DataFrame([
            {
                "Project": p["name"],
                "People": f"{p.get('team_size', 0)}",
                "Months": f"{p.get('duration', 0)}",
                "Budget": format_currency(p.get("budget", 0), currency=curr, compact=True),
                "Plan changes": p.get("req_stability", "Medium"),
            }
            for p in all_projects
        ])
        st.dataframe(df_samples, width="stretch", hide_index=True)

        if st.button("Reset workspace to the 3 sample projects", icon=":material/refresh:", type="secondary", key="reset_ws_btn"):
            try:
                db.reset_to_defaults()
                rem = db.list_projects()
                st.session_state._blank_draft = False
                st.session_state.current_project_id = rem[0]["id"]
                st.session_state.current_project = db.get_project_by_id(rem[0]["id"])
                st.session_state._save_feedback = "Restored default sample projects."
                st.rerun()
            except RateLimitExceededError as exc:
                st.error(str(exc))

    if not _is_complete():
        st.info("Fill in your project name, team size, planned length, budget, and plan stability above to preview your summary and continue.")
        def _on_next_incomplete() -> bool:
            st.warning("Please complete your project details above before moving to Step 2.")
            return False
        render_step_footer("about-project", on_before_next=_on_next_incomplete)
        return

    # Build live preview state for instant feedback
    live_preview = _collect_updates()
    headline, detail, tone = summarize_project_answer(live_preview, currency=curr)
    render_answer_card(
        slug="about-project",
        icon="folder",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Profile ready",
        kpi_int=int(p_team),
        kpi_suffix=" people on the team",
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("People on team", f"{int(p_team)} people", icon="folder")
    with m2:
        render_metric_card("Target timeline", f"{int(p_dur)} months", icon="clock")
    with m3:
        render_metric_card("Planned budget", format_currency(p_budget, currency=curr, compact=True), icon="trending-up")
    with m4:
        render_metric_card("Plan stability", str(p_stability), icon="git-branch")

    render_help_popover(
        explanation="These basics set the stage for every calculation in steps 2 through 8.",
        bullets=[
            "Changing a sample project creates a private copy linked only to your workspace.",
            "Team size and plan changes help decide whether Agile or phased methods fit better.",
            "Budget feeds automatically into the return-on-investment check in Step 6.",
        ],
    )

    def _on_next() -> bool:
        if not _is_complete():
            st.error("Please fill in your project details in Step 1 before moving on.")
            return False
        if is_blank:
            if save_active_project(live_preview, message="Saved your new project."):
                st.session_state._blank_draft = False
                return True
            return False
        changed = any([
            live_preview[k] != active.get(k)
            for k in (
                "name", "description", "team_size", "duration", "budget",
                "req_stability", "customer_involvement", "risk_level",
                "early_delivery", "team_experience",
            )
        ])
        if changed:
            return save_active_project(live_preview, message="Saved your project details.")
        return True

    render_step_footer("about-project", on_before_next=_on_next)
