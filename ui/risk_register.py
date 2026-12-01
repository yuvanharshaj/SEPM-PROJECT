"""Risk register and quantitative exposure analysis."""

import html
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from core.risk import analyze_risk_register, RISK_CATEGORIES
from ui.components import (
    render_page_header,
    render_metric_card,
    render_wrapped_table,
    save_active_project,
)
from ui.theme import render_plotly_chart, PALETTE
from ui.format import format_currency, get_currency_symbol


def render_risk_register_page():
    render_page_header(
        title="Risk register",
        caption="Identify, quantify, and prioritize risks using Risk Exposure (RE = P x I).",
    )

    active = st.session_state.get("current_project")
    if not active:
        st.info("No active project loaded. Configure a project in Setup.")
        return

    current_risks = active.get("risks", [])
    sym = get_currency_symbol()
    summary = analyze_risk_register(current_risks)

    crit_count = sum(1 for r in summary.ranked_risks if r.severity_level == "Critical")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_metric_card("Total risks", f"{summary.total_risks}", icon="shield")
    with k2:
        render_metric_card("Total exposure", format_currency(summary.total_exposure, compact=True), icon="alert")
    with k3:
        render_metric_card("Max exposure", format_currency(summary.max_single_exposure, compact=True), icon="trending")
    with k4:
        render_metric_card("Critical risks", f"{crit_count}", icon="activity")

    tab_table, tab_matrix = st.tabs(["Prioritized register", "Risk matrix"])

    with tab_table:
        if not summary.ranked_risks:
            st.info("No risks currently logged for this project.")
        else:
            headers = [
                "Rank", "ID", "Category", "Description",
                "Prob", f"Impact ({sym})", f"Exposure ({sym})", "Severity", "Mitigation",
            ]
            rows = []
            for r in summary.ranked_risks:
                rows.append([
                    {"text": f"#{r.rank}", "nowrap": True},
                    {"text": r.id, "nowrap": True},
                    {"text": r.category},
                    {"text": r.description},
                    {"text": f"{r.probability:.2f}", "numeric": True},
                    {"text": format_currency(r.impact_cost, compact=False, precision=0), "numeric": True},
                    {"text": format_currency(r.exposure, compact=False, precision=0), "numeric": True},
                    {"text": r.severity_level, "badge": r.severity_level, "nowrap": True},
                    {"text": r.mitigation},
                ])
            render_wrapped_table(headers, rows)

            st.write("")
            del_col1, del_col2 = st.columns([3, 1])
            with del_col1:
                risk_id_map = {r.id: f"{r.id}: {r.description}" for r in summary.ranked_risks}
                risk_to_remove = st.selectbox(
                    "Remove risk",
                    options=list(risk_id_map.keys()),
                    format_func=lambda x: risk_id_map.get(x, x),
                    label_visibility="collapsed",
                )
            with del_col2:
                if st.button("Delete risk", width="stretch"):
                    active["risks"] = [r for r in current_risks if r.get("id") != risk_to_remove]
                    if save_active_project(active):
                        st.rerun()

    with tab_matrix:
        if summary.ranked_risks:
            df_scatter = pd.DataFrame([
                {
                    "ID": html.escape(str(r.id)),
                    "Description": html.escape(str(r.description)),
                    "Probability": r.probability,
                    "Impact": r.impact_cost,
                    "Exposure": r.exposure,
                    "Severity": r.severity_level,
                }
                for r in summary.ranked_risks
            ])

            fig_scatter = px.scatter(
                df_scatter,
                x="Probability",
                y="Impact",
                size="Exposure",
                color="Severity",
                text="ID",
                hover_data=["Description", "Exposure"],
                color_discrete_map={
                    "Low": PALETTE["green_600"],
                    "Medium": PALETTE["green_400"],
                    "High": PALETTE["amber"],
                    "Critical": PALETTE["red"],
                },
            )
            fig_scatter.update_traces(textposition="top center")
            fig_scatter.update_xaxes(range=[0, 1.05], title_text="Probability (0.0 to 1.0)")
            fig_scatter.update_yaxes(title_text=f"Impact cost ({sym})")
            render_plotly_chart(fig_scatter, height=340)

        st.markdown("## Likelihood and consequence grid")
        grid_data = summary.matrix_grid
        z_matrix = [
            [grid_data["High"]["Low"], grid_data["High"]["Medium"], grid_data["High"]["High"]],
            [grid_data["Medium"]["Low"], grid_data["Medium"]["Medium"], grid_data["Medium"]["High"]],
            [grid_data["Low"]["Low"], grid_data["Low"]["Medium"], grid_data["Low"]["High"]],
        ]
        fig_heat = go.Figure(data=go.Heatmap(
            z=z_matrix,
            x=["Low", "Medium", "High"],
            y=["High", "Medium", "Low"],
            colorscale=[
                [0.0, "#F3FBE6"],
                [0.35, "#8FCF6A"],
                [0.7, "#B7791F"],
                [1.0, "#B3392F"],
            ],
            text=[[f"{val} risk{'s' if val != 1 else ''}" for val in row] for row in z_matrix],
            texttemplate="%{text}",
            textfont={"size": 12, "color": "#1B3B1A"},
            showscale=False,
        ))
        fig_heat.update_xaxes(title_text="Consequence")
        fig_heat.update_yaxes(title_text="Likelihood")
        render_plotly_chart(fig_heat, height=320)

    with st.expander("Register new risk"):
        with st.form("add_risk_form"):
            c1, c2 = st.columns([1, 2])
            with c1:
                r_code = st.text_input("Risk ID", value=f"R-{len(current_risks)+1:02d}")
                r_cat = st.selectbox("Category", options=RISK_CATEGORIES)
            with c2:
                r_desc = st.text_input("Description *")

            c3, c4, c5 = st.columns([1, 1, 2])
            with c3:
                r_prob = st.slider("Probability", min_value=0.05, max_value=0.95, value=0.35, step=0.05)
            with c4:
                r_imp = st.number_input(f"Impact ({sym})", min_value=100.0, value=500000.0, step=50000.0)
            with c5:
                r_mit = st.text_input("Mitigation plan")

            if st.form_submit_button("Add risk", type="primary"):
                if r_desc.strip():
                    new_risk_entry = {
                        "id": r_code.strip(),
                        "category": r_cat,
                        "description": r_desc.strip(),
                        "probability": float(r_prob),
                        "impact_cost": float(r_imp),
                        "mitigation": r_mit.strip() or "Standard monitoring",
                    }
                    current_risks.append(new_risk_entry)
                    active["risks"] = current_risks
                    if save_active_project(active):
                        st.rerun()
                else:
                    st.error("Description is required.")
