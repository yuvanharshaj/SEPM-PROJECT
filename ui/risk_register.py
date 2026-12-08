"""Step 5: What could go wrong? (Risk register and impact analysis)."""

import html
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from core.risk import analyze_risk_register, RISK_CATEGORIES
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_wrapped_table,
    render_help_popover,
    render_empty_state,
    render_step_footer,
    save_active_project,
    seed_widget_value,
)
from ui.flow import summarize_risk_answer
from ui.format import format_currency, get_currency_symbol
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


def render_risk_register_page() -> None:
    render_step_shell_top("what-could-go-wrong")

    active = st.session_state.get("current_project")
    if not active:
        render_empty_state(
            title="No project selected yet",
            message="Pick a sample or start a project in Step 1 before tracking risks.",
            button_label="Go to Step 1: About your project",
            target_slug="about-project",
            key="empty_step5",
        )
        render_step_footer("what-could-go-wrong")
        return

    current_risks = list(active.get("risks", []))
    curr = st.session_state.get("currency", "INR")
    sym = get_currency_symbol(curr)
    pid = active.get("id", "default")
    is_dark = get_theme_mode() == "dark"

    # Quick-add form with <= 4 visible inputs; category/ID & delete live inside More options
    with st.container(border=True):
        st.markdown("### Add something that could go wrong")
        c_desc, c_mit = st.columns(2)
        with c_desc:
            r_desc = st.text_input(
                "What could go wrong?",
                placeholder="e.g. Payment gateway outage on launch day",
                key=f"risk_new_desc_{pid}",
            )
        with c_mit:
            r_mit = st.text_input(
                "How would you prevent or fix it?",
                placeholder="e.g. Keep a backup gateway ready",
                key=f"risk_new_mit_{pid}",
            )

        c_prob, c_imp = st.columns(2)
        with c_prob:
            r_prob = st.slider(
                "How likely is it? (0.05 = rare, 0.95 = almost certain)",
                min_value=0.05,
                max_value=0.95,
                value=0.35,
                step=0.05,
                help="Slide from 0.05 (unlikely) to 0.95 (almost certain) to set likelihood.",
                key=f"risk_new_prob_{pid}",
            )
        with c_imp:
            seed_widget_value(f"risk_new_imp_{pid}", 500000.0, pid)
            r_imp = st.number_input(
                f"Estimated cost if it happens ({sym})",
                min_value=100.0,
                max_value=1_000_000_000_000.0,
                value=None,
                step=50000.0,
                placeholder="Enter estimated cost, e.g. 500000",
                key=f"risk_new_imp_{pid}",
            )

        r_code = f"R-{len(current_risks) + 1:02d}"
        r_cat = RISK_CATEGORIES[0]
        if st.button("Add to risk list", icon=":material/add:", type="secondary", key=f"risk_add_btn_{pid}"):
            if not r_desc.strip() or r_imp is None:
                st.error("Please describe what could go wrong and enter its cost before adding it.")
            else:
                new_risk_entry = {
                    "id": (st.session_state.get(f"risk_opt_code_{pid}") or r_code).strip() or r_code,
                    "category": st.session_state.get(f"risk_opt_cat_{pid}") or r_cat,
                    "description": r_desc.strip(),
                    "probability": float(r_prob),
                    "impact_cost": float(r_imp),
                    "mitigation": r_mit.strip() or "Watch closely and prepare a backup plan",
                }
                current_risks.append(new_risk_entry)
                active["risks"] = current_risks
                if save_active_project(active, message="Added risk to your plan."):
                    st.rerun()

    with st.expander("More options"):
        m1, m2 = st.columns(2)
        with m1:
            st.text_input(
                "Risk ID for next entry",
                value=f"R-{len(current_risks)+1:02d}",
                placeholder="e.g. R-01",
                key=f"risk_opt_code_{pid}",
            )
        with m2:
            st.selectbox(
                "Risk area",
                options=RISK_CATEGORIES,
                placeholder="Choose risk area",
                key=f"risk_opt_cat_{pid}",
            )

        if current_risks:
            st.divider()
            st.markdown("**Remove an item from your risk list**")
            risk_id_map = {r.get("id", ""): f"{r.get('id', '')}: {r.get('description', '')}" for r in current_risks}
            del_col1, del_col2 = st.columns([3, 1])
            with del_col1:
                risk_to_remove = st.selectbox(
                    "Choose risk to remove",
                    options=list(risk_id_map.keys()),
                    format_func=lambda x: risk_id_map.get(x, x),
                    placeholder="Choose risk to remove",
                    key=f"risk_del_sel_{pid}",
                )
            with del_col2:
                st.write("")
                if st.button("Remove risk", icon=":material/delete:", type="secondary", width="stretch", key=f"risk_del_btn_{pid}"):
                    if not risk_to_remove:
                        st.warning("Choose a risk to remove first.")
                    else:
                        active["risks"] = [r for r in current_risks if r.get("id") != risk_to_remove]
                        if save_active_project(active, message="Removed risk from your plan."):
                            st.rerun()

    summary = analyze_risk_register(current_risks)
    crit_count = sum(1 for r in summary.ranked_risks if r.severity_level == "Critical")

    headline, detail, tone = summarize_risk_answer(summary, currency=curr)
    render_answer_card(
        slug="what-could-go-wrong",
        icon="shield-alert",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Needs backup plan" if crit_count > 0 else ("Under control" if summary.ranked_risks else "Nothing listed"),
        kpi_int=int(summary.total_risks),
        kpi_suffix=" risks watched" if summary.total_risks != 1 else " risk watched",
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_metric_card("Things to watch", f"{summary.total_risks}", icon="shield-alert")
    with k2:
        render_metric_card("Expected total risk cost", format_currency(summary.total_exposure, currency=curr, compact=True), icon="trending-up")
    with k3:
        render_metric_card("Biggest single risk", format_currency(summary.max_single_exposure, currency=curr, compact=True), icon="clock")
    with k4:
        render_metric_card("Urgent alerts", f"{crit_count} urgent", icon="award")

    if not summary.ranked_risks:
        render_empty_state(
            title="No project risks listed yet",
            message="Add at least one possible problem above so your report shows how prepared your team is.",
        )
    else:
        headers = [
            "Priority", "Code", "Area", "What could go wrong",
            "Chance", f"Cost ({sym})", f"Expected cost ({sym})", "Urgency", "Backup plan",
        ]
        rows = []
        for r in summary.ranked_risks:
            rows.append([
                {"text": f"#{r.rank}", "nowrap": True},
                {"text": r.id, "nowrap": True},
                {"text": r.category},
                {"text": r.description},
                {"text": f"{r.probability:.2f}", "numeric": True},
                {"text": format_currency(r.impact_cost, currency=curr, compact=False, precision=0), "numeric": True},
                {"text": format_currency(r.exposure, currency=curr, compact=False, precision=0), "numeric": True},
                {"text": r.severity_level, "badge": r.severity_level, "nowrap": True},
                {"text": r.mitigation},
            ])
        render_wrapped_table(headers, rows)

        df_scatter = pd.DataFrame([
            {
                "Code": html.escape(str(r.id)),
                "Description": html.escape(str(r.description)),
                "Probability": r.probability,
                "Impact": r.impact_cost,
                "Exposure": r.exposure,
                "Urgency": r.severity_level,
            }
            for r in summary.ranked_risks
        ])

        fig_scatter = px.scatter(
            df_scatter,
            x="Probability",
            y="Impact",
            size="Exposure",
            color="Urgency",
            text="Code",
            hover_data=["Description", "Exposure"],
            title="Which risks are most likely and costliest",
            color_discrete_map={
                "Low": PALETTE["dark_primary"] if is_dark else PALETTE["teal_600"],
                "Medium": PALETTE["dark_primary_hover"] if is_dark else PALETTE["teal_800"],
                "High": PALETTE["amber_dark"] if is_dark else PALETTE["amber"],
                "Critical": PALETTE["red_dark"] if is_dark else PALETTE["red"],
            },
        )
        fig_scatter.update_traces(textposition="top center")
        fig_scatter.update_xaxes(range=[0, 1.05], title_text="How likely (0 = impossible, 1 = certain)")
        fig_scatter.update_yaxes(title_text=f"Estimated cost ({sym})")
        render_plotly_chart(fig_scatter, height=350)

        with st.expander("See risk likelihood and cost grid"):
            grid_data = summary.matrix_grid
            z_matrix = [
                [grid_data["High"]["Low"], grid_data["High"]["Medium"], grid_data["High"]["High"]],
                [grid_data["Medium"]["Low"], grid_data["Medium"]["Medium"], grid_data["Medium"]["High"]],
                [grid_data["Low"]["Low"], grid_data["Low"]["Medium"], grid_data["Low"]["High"]],
            ]
            heat_scale = (
                [
                    [0.0, "#132326"],
                    [0.35, "#163034"],
                    [0.7, "#78350F"],
                    [1.0, "#7F1D1D"],
                ]
                if is_dark
                else [
                    [0.0, "#F6F8F7"],
                    [0.35, "#99F6E4"],
                    [0.7, "#FDE68A"],
                    [1.0, "#FCA5A5"],
                ]
            )
            fig_heat = go.Figure(data=go.Heatmap(
                z=z_matrix,
                x=["Low cost", "Medium cost", "High cost"],
                y=["High chance", "Medium chance", "Low chance"],
                colorscale=heat_scale,
                text=[[f"{val} item{'s' if val != 1 else ''}" for val in row] for row in z_matrix],
                texttemplate="%{text}",
                textfont={"size": 14, "color": PALETTE["dark_text"] if is_dark else PALETTE["teal_950"]},
                showscale=False,
            ))
            fig_heat.update_layout(title="Count of risks by chance and cost")
            fig_heat.update_xaxes(title_text="Cost impact")
            fig_heat.update_yaxes(title_text="Likelihood")
            render_plotly_chart(fig_heat, height=320)

    render_help_popover(
        explanation="Multiplying chance by possible cost helps you focus on the surprises that matter most.",
        bullets=[
            "A 50% chance of a ₹1,00,000 setback has an expected cost of ₹50,000.",
            "Every warning or urgent badge pairs a label ([!]) with colour so status is never colour alone.",
        ],
    )

    render_step_footer("what-could-go-wrong")
