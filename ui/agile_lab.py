"""Agile frameworks comparison, sprint planner, and cost of change."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import date

from core.agile import (
    calculate_sprint_plan,
    generate_cost_of_change_data,
    AGILE_FRAMEWORKS,
)
from sample_data.samples import get_default_sprint_params
from ui.components import render_page_header, render_metric_card
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


def render_agile_lab_page():
    render_page_header(
        title="Agile lab",
        caption="Methodology taxonomy, sprint capacity planning, and cost-of-change curve analysis.",
    )

    active = st.session_state.get("current_project")
    if not active:
        st.info("No active project loaded. Configure a project in Setup.")
        return

    tab_compare, tab_sprint, tab_cost = st.tabs([
        "Frameworks",
        "Sprint planner",
        "Cost of change",
    ])

    with tab_compare:
        st.markdown("## Methodology comparison")
        df_frameworks = pd.DataFrame(AGILE_FRAMEWORKS).rename(columns={
            "name": "Methodology",
            "focus": "Core focus",
            "team_size": "Team size",
            "iteration_style": "Iteration cadence",
            "key_practices": "Signature practices",
            "best_fit": "Optimal profile",
        })
        st.dataframe(df_frameworks, width="stretch", hide_index=True)

        sel_method = st.selectbox(
            "Inspect methodology profile",
            options=[f["name"] for f in AGILE_FRAMEWORKS],
            index=0,
        )
        selected_info = next(f for f in AGILE_FRAMEWORKS if f["name"] == sel_method)
        with st.container(border=True):
            st.markdown(f"### {selected_info['name']}")
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                st.markdown(f"**Focus:** {selected_info['focus']}")
                st.markdown(f"**Team size:** {selected_info['team_size']}")
                st.markdown(f"**Cadence:** {selected_info['iteration_style']}")
            with col_d2:
                st.markdown(f"**Signature practices:** {selected_info['key_practices']}")
                st.markdown(f"**Best fit:** {selected_info['best_fit']}")

    with tab_sprint:
        pid = active.get("id", "default")
        sp_defaults = get_default_sprint_params(active)
        col_in1, col_in2, col_in3, col_in4 = st.columns(4)
        with col_in1:
            backlog_pts = st.number_input(
                "Backlog story points",
                min_value=10.0,
                max_value=5000.0,
                value=float(sp_defaults["backlog_points"]),
                step=20.0,
                key=f"sp_backlog_{pid}",
            )
        with col_in2:
            velocity = st.number_input(
                "Velocity (pts / sprint)",
                min_value=5.0,
                max_value=250.0,
                value=float(sp_defaults["velocity"]),
                step=5.0,
                key=f"sp_vel_{pid}",
            )
        with col_in3:
            sprint_len = st.selectbox(
                "Sprint length",
                options=[1, 2, 3, 4],
                index=[1, 2, 3, 4].index(int(sp_defaults["sprint_weeks"])),
                format_func=lambda w: f"{w} week{'s' if w > 1 else ''}",
                key=f"sp_len_{pid}",
            )
        with col_in4:
            kickoff_date = st.date_input("Start date", value=date.today(), key=f"sp_start_{pid}")

        sprint_plan = calculate_sprint_plan(
            backlog_points=backlog_pts,
            velocity_per_sprint=velocity,
            sprint_length_weeks=sprint_len,
            start_date=kickoff_date,
        )

        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        with m_col1:
            render_metric_card("Sprints required", f"{sprint_plan.sprints_needed}", icon="layers")
        with m_col2:
            render_metric_card("Planned duration", f"{sprint_plan.total_weeks} weeks", icon="clock")
        with m_col3:
            render_metric_card("Target release", sprint_plan.finish_date, icon="calendar")
        with m_col4:
            render_metric_card("Burn velocity", f"{velocity:.0f} pts / sprint", icon="activity")

        st.markdown("## Release burndown")
        df_burn = pd.DataFrame(sprint_plan.burndown_schedule)
        is_dark = get_theme_mode() == "dark"
        primary_line = PALETTE["green_400"] if is_dark else PALETTE["green_800"]

        fig_burn = go.Figure()
        fig_burn.add_trace(go.Scatter(
            x=df_burn["sprint"],
            y=df_burn["ideal_remaining_points"],
            mode="lines+markers",
            name="Ideal trajectory",
            line=dict(color=PALETTE["green_600"], width=2, dash="dash"),
            marker=dict(size=5),
        ))
        fig_burn.add_trace(go.Scatter(
            x=df_burn["sprint"],
            y=df_burn["projected_remaining_points"],
            mode="lines+markers",
            name="Projected remaining",
            line=dict(color=primary_line, width=2.5),
            marker=dict(size=6),
        ))
        fig_burn.add_trace(go.Bar(
            x=df_burn["sprint"],
            y=df_burn["points_burned"],
            name="Points completed",
            marker_color=PALETTE["green_200"],
            opacity=0.55,
        ))
        fig_burn.update_xaxes(title_text="Sprint")
        fig_burn.update_yaxes(title_text="Story points")
        render_plotly_chart(fig_burn, height=340)

        with st.expander("Milestone schedule"):
            st.dataframe(df_burn, width="stretch", hide_index=True)

    with tab_cost:
        st.caption(
            "Boehm's empirical data shows defect correction cost grows exponentially in traditional phased models. "
            "Agile practices (TDD, CI, automated regression) flatten late-stage rework costs."
        )

        cost_data = generate_cost_of_change_data()
        df_cost = pd.DataFrame(cost_data)
        is_dark = get_theme_mode() == "dark"
        agile_line = PALETTE["green_400"] if is_dark else PALETTE["green_800"]

        col_c_chart, col_c_table = st.columns([1.25, 1.0])
        with col_c_chart:
            fig_cost = go.Figure()
            fig_cost.add_trace(go.Scatter(
                x=df_cost["Lifecycle Phase"],
                y=df_cost["Traditional (Exponential)"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip",
            ))
            fig_cost.add_trace(go.Scatter(
                x=df_cost["Lifecycle Phase"],
                y=df_cost["Agile (Flattened Curve)"],
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(183, 121, 31, 0.14)",
                name="Escalation risk delta",
            ))
            fig_cost.add_trace(go.Scatter(
                x=df_cost["Lifecycle Phase"],
                y=df_cost["Traditional (Exponential)"],
                mode="lines+markers",
                name="Traditional (Boehm)",
                line=dict(color=PALETTE["red"], width=2.5),
                marker=dict(size=6),
            ))
            fig_cost.add_trace(go.Scatter(
                x=df_cost["Lifecycle Phase"],
                y=df_cost["Agile (Flattened Curve)"],
                mode="lines+markers",
                name="Agile (Beck)",
                line=dict(color=agile_line, width=2.5),
                marker=dict(size=6),
            ))
            fig_cost.update_yaxes(type="log", title_text="Relative cost multiplier (log)")
            fig_cost.update_xaxes(title_text="Phase")
            render_plotly_chart(fig_cost, height=340)

        with col_c_table:
            st.markdown("### Phase multipliers")
            st.dataframe(
                df_cost[["Lifecycle Phase", "Traditional (Exponential)", "Agile (Flattened Curve)", "Ratio (Traditional / Agile)"]],
                width="stretch",
                hide_index=True,
            )
