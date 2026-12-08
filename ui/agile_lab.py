"""Step 3: Work in sprints (Agile sprint planning and cost of late changes)."""

from datetime import date
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.agile import (
    calculate_sprint_plan,
    generate_cost_of_change_data,
    AGILE_FRAMEWORKS,
)
from sample_data.samples import get_default_sprint_params
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_help_popover,
    render_empty_state,
    render_step_footer,
    seed_widget_value,
)
from ui.flow import summarize_sprint_answer
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


def render_agile_lab_page() -> None:
    render_step_shell_top("work-in-sprints")

    active = st.session_state.get("current_project")
    if not active:
        render_empty_state(
            title="No project selected yet",
            message="Go to Step 1 first so we can plan sprint timing for your team.",
            button_label="Go to Step 1: About your project",
            target_slug="about-project",
            key="empty_step3",
        )
        render_step_footer("work-in-sprints")
        return

    pid = active.get("id", "default")
    sp_defaults = get_default_sprint_params(active)
    seed_widget_value(f"sp_backlog_{pid}", float(sp_defaults["backlog_points"]), pid)
    seed_widget_value(f"sp_vel_{pid}", float(sp_defaults["velocity"]), pid)

    # 3 visible inputs (<= 5 cap)
    col_in1, col_in2, col_in3 = st.columns(3)
    with col_in1:
        backlog_pts = st.number_input(
            "Total work size (story points)",
            min_value=10.0,
            max_value=5000.0,
            value=None,
            step=20.0,
            placeholder="Enter story points, e.g. 120",
            key=f"sp_backlog_{pid}",
        )
    with col_in2:
        velocity = st.number_input(
            "Work done per sprint (points)",
            min_value=5.0,
            max_value=250.0,
            value=None,
            step=5.0,
            placeholder="Enter points per sprint, e.g. 20",
            key=f"sp_vel_{pid}",
        )
    with col_in3:
        sprint_len = st.selectbox(
            "Length of each sprint",
            options=[1, 2, 3, 4],
            index=[1, 2, 3, 4].index(int(sp_defaults["sprint_weeks"])),
            format_func=lambda w: f"{w} week{'s' if w > 1 else ''}",
            placeholder="Choose sprint length",
            key=f"sp_len_{pid}",
        )

    kickoff_date = date.today()
    with st.expander("More options"):
        kickoff_date = st.date_input(
            "Planned start date",
            value=date.today(),
            help="Choose the date when your first sprint starts.",
            key=f"sp_start_{pid}",
        )
        st.divider()
        st.markdown("**Compare 7 agile team styles**")
        df_frameworks = pd.DataFrame(AGILE_FRAMEWORKS).rename(columns={
            "name": "Method",
            "focus": "Main idea",
            "team_size": "Team size",
            "iteration_style": "Cycle length",
            "key_practices": "Daily habits",
            "best_fit": "Best fit",
        })
        st.dataframe(df_frameworks, width="stretch", hide_index=True)
        sel_method = st.selectbox(
            "Inspect an agile team style",
            options=[f["name"] for f in AGILE_FRAMEWORKS],
            index=0,
            placeholder="Choose an agile method",
            key=f"ag_sel_{pid}",
        )
        if sel_method:
            sel_info = next(f for f in AGILE_FRAMEWORKS if f["name"] == sel_method)
            st.write(f"**{sel_info['name']}** — {sel_info['focus']}. {sel_info['best_fit']}.")

    if backlog_pts is None or velocity is None or sprint_len is None:
        st.info("Enter your work size, sprint speed, and sprint length above to calculate your release timeline.")
        render_step_footer("work-in-sprints")
        return

    sprint_plan = calculate_sprint_plan(
        backlog_points=float(backlog_pts),
        velocity_per_sprint=float(velocity),
        sprint_length_weeks=int(sprint_len),
        start_date=kickoff_date or date.today(),
    )

    headline, detail, tone = summarize_sprint_answer(sprint_plan, velocity)
    render_answer_card(
        slug="work-in-sprints",
        icon="zap",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Schedule mapped",
        kpi_int=int(sprint_plan.sprints_needed),
        kpi_suffix=" sprints total",
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Number of sprints", f"{sprint_plan.sprints_needed} sprints", icon="zap")
    with m2:
        render_metric_card("Total calendar time", f"{sprint_plan.total_weeks} weeks", icon="clock")
    with m3:
        render_metric_card("Estimated finish", sprint_plan.finish_date, icon="award")
    with m4:
        render_metric_card("Sprint pace", f"{velocity:.0f} points / sprint", icon="trending-up")

    df_burn = pd.DataFrame(sprint_plan.burndown_schedule)
    is_dark = get_theme_mode() == "dark"
    primary_line = PALETTE["dark_primary"] if is_dark else PALETTE["teal_800"]
    secondary_line = PALETTE["dark_primary_hover"] if is_dark else PALETTE["teal_600"]
    bar_fill = PALETTE["dark_answer"] if is_dark else PALETTE["teal_400"]

    fig_burn = go.Figure()
    fig_burn.add_trace(go.Scatter(
        x=df_burn["sprint"],
        y=df_burn["ideal_remaining_points"],
        mode="lines+markers",
        name="Steady target path",
        line=dict(color=secondary_line, width=2.5, dash="dash"),
        marker=dict(size=6),
        hovertemplate="Sprint %{x}: %{y:.0f} points ideal remaining<extra></extra>",
    ))
    fig_burn.add_trace(go.Scatter(
        x=df_burn["sprint"],
        y=df_burn["projected_remaining_points"],
        mode="lines+markers",
        name="Expected work left",
        line=dict(color=primary_line, width=3),
        marker=dict(size=7),
        hovertemplate="Sprint %{x}: %{y:.0f} points remaining<extra></extra>",
    ))
    fig_burn.add_trace(go.Bar(
        x=df_burn["sprint"],
        y=df_burn["points_burned"],
        name="Finished this sprint",
        marker_color=bar_fill,
        opacity=0.65,
        hovertemplate="Sprint %{x}: %{y:.0f} points finished<extra></extra>",
    ))
    fig_burn.update_layout(title="Work left after each sprint (burndown chart)")
    fig_burn.update_xaxes(title_text="Sprint number")
    fig_burn.update_yaxes(title_text="Work remaining (story points)")
    render_plotly_chart(fig_burn, height=360)

    with st.expander("See sprint table and cost of late changes"):
        st.dataframe(df_burn, width="stretch", hide_index=True)
        cost_data = generate_cost_of_change_data()
        df_cost = pd.DataFrame(cost_data)
        fig_cost = go.Figure()
        fig_cost.add_trace(go.Scatter(
            x=df_cost["Lifecycle Phase"],
            y=df_cost["Traditional (Exponential)"],
            mode="lines+markers",
            name="Traditional late change cost",
            line=dict(color=PALETTE["red_dark"] if is_dark else PALETTE["red"], width=2.5),
            marker=dict(size=6),
        ))
        fig_cost.add_trace(go.Scatter(
            x=df_cost["Lifecycle Phase"],
            y=df_cost["Agile (Flattened Curve)"],
            mode="lines+markers",
            name="Agile with quick feedback",
            line=dict(color=primary_line, width=2.5),
            marker=dict(size=6),
        ))
        fig_cost.update_layout(title="Why finding mistakes early costs far less")
        fig_cost.update_yaxes(type="log", title_text="Relative cost to fix (log scale)")
        fig_cost.update_xaxes(title_text="Project phase")
        render_plotly_chart(fig_cost, height=340)

    render_help_popover(
        explanation="Story points measure how tricky tasks feel compared to each other, not exact hours.",
        bullets=[
            "Dividing total story points by team speed gives your sprint count.",
            "Checking work every 1 to 4 weeks lets you catch problems while changes are still cheap.",
        ],
    )

    render_step_footer("work-in-sprints")
