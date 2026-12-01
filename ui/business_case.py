"""Business case, capital budgeting, and economic feasibility."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from core.business_case import (
    evaluate_business_case,
    evaluate_scenario_risk,
    evaluate_radr,
)
from ui.components import render_page_header, render_metric_card
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode
from ui.format import format_currency, get_currency_symbol
from db.database import DatabaseManager


def render_business_case_page():
    render_page_header(
        title="Business case",
        caption="Discounted cash flows, NPV, ROI, payback horizon, and scenario risk evaluation.",
    )

    active = st.session_state.get("current_project")
    if not active:
        st.info("No active project loaded. Configure a project in Setup.")
        return

    db: DatabaseManager = st.session_state.db
    pid = active.get("id", "default")
    sym = get_currency_symbol()
    is_dark = get_theme_mode() == "dark"

    saved_biz = active.get("business_case") or {
        "initial_investment": float(active.get("budget", 7900000.0)),
        "annual_benefits": [2800000.0, 3800000.0, 4600000.0, 5200000.0, 5600000.0],
        "annual_costs": [650000.0, 750000.0, 850000.0, 900000.0, 950000.0],
        "discount_rate_pct": 10.0,
    }

    tab_base, tab_scenarios, tab_radr = st.tabs([
        "Capital budgeting",
        "Scenario evaluation",
        "Risk-adjusted discount rate",
    ])

    # -------------------------------------------------------------
    # TAB 1: CAPITAL BUDGETING
    # -------------------------------------------------------------
    with tab_base:
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            initial_inv = st.number_input(
                f"Initial investment ({sym})",
                min_value=1000.0,
                value=float(saved_biz.get("initial_investment", 7900000.0)),
                step=100000.0,
                key=f"bc_inv_{pid}",
            )
        with col_p2:
            discount_rate = st.slider(
                "Discount rate (%)",
                min_value=1.0,
                max_value=25.0,
                value=float(saved_biz.get("discount_rate_pct", 10.0)),
                step=0.5,
                key=f"bc_disc_{pid}",
            )

        with st.expander("5-year cash flow projections"):
            default_benefits = saved_biz.get("annual_benefits", [2800000.0] * 5)
            default_costs = saved_biz.get("annual_costs", [650000.0] * 5)

            year_cols = st.columns(5)
            user_benefits = []
            user_costs = []
            for yr in range(1, 6):
                with year_cols[yr - 1]:
                    st.markdown(f"**Year {yr}**")
                    b_val = default_benefits[yr - 1] if yr - 1 < len(default_benefits) else 2800000.0
                    c_val = default_costs[yr - 1] if yr - 1 < len(default_costs) else 650000.0
                    b_input = st.number_input(f"Benefit Y{yr}", min_value=0.0, value=float(b_val), step=100000.0, key=f"bc_b_{pid}_{yr}")
                    c_input = st.number_input(f"Cost Y{yr}", min_value=0.0, value=float(c_val), step=50000.0, key=f"bc_c_{pid}_{yr}")
                    user_benefits.append(b_input)
                    user_costs.append(c_input)

        biz_result = evaluate_business_case(
            initial_investment=initial_inv,
            annual_benefits=user_benefits,
            annual_costs=user_costs,
            discount_rate_pct=discount_rate,
        )

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            render_metric_card(
                "Net Present Value",
                format_currency(biz_result.npv, compact=True),
                icon="wallet",
                delta=f"{biz_result.discounted_roi_pct:.1f}% disc ROI",
            )
        with m2:
            render_metric_card("Simple ROI", f"{biz_result.roi_pct:.1f}%", icon="percent")
        with m3:
            pb_str = f"{biz_result.payback_period_years:.2f} yrs" if biz_result.payback_period_years else "Unrecovered"
            render_metric_card("Payback period", pb_str, icon="clock")
        with m4:
            render_metric_card("Total net profit", format_currency(biz_result.net_profit, compact=True), icon="trending")

        pb_text = f"{biz_result.payback_period_years:.2f} years" if biz_result.payback_period_years else "exceeds horizon"
        verdict_prefix = "Viable investment" if biz_result.is_financially_viable else "High-risk / unviable"
        st.caption(
            f"{verdict_prefix}: NPV of {format_currency(biz_result.npv, compact=False, precision=0)} at "
            f"{discount_rate:.1f}% discount rate (ROI {biz_result.roi_pct:.1f}%, payback {pb_text})."
        )

        st.markdown("## Cumulative cash flow")
        df_flows = pd.DataFrame([yf.to_dict() for yf in biz_result.yearly_flows])
        line_primary = PALETTE["green_400"] if is_dark else PALETTE["green_800"]

        fig_cf = go.Figure()
        fig_cf.add_trace(go.Bar(
            x=[f"Year {y}" for y in df_flows["year"]],
            y=df_flows["net_cash_flow"],
            name="Annual net flow",
            marker_color=[PALETTE["green_600"] if val < 0 else PALETTE["green_200"] for val in df_flows["net_cash_flow"]],
        ))
        fig_cf.add_trace(go.Scatter(
            x=[f"Year {y}" for y in df_flows["year"]],
            y=df_flows["cumulative_cash_flow"],
            mode="lines+markers",
            name="Cumulative cash flow",
            line=dict(color=line_primary, width=2.5),
            marker=dict(size=6),
        ))
        fig_cf.add_trace(go.Scatter(
            x=[f"Year {y}" for y in df_flows["year"]],
            y=df_flows["cumulative_discounted"],
            mode="lines+markers",
            name="Cumulative discounted",
            line=dict(color=PALETTE["green_600"], width=2, dash="dash"),
            marker=dict(size=6),
        ))
        fig_cf.add_hline(y=0, line_dash="dot", line_color=PALETTE["green_600"], annotation_text="Break-even threshold")

        if biz_result.payback_period_years:
            pb_label = f"Year {min(5, int(biz_result.payback_period_years) + 1)}"
            fig_cf.add_annotation(
                x=pb_label,
                y=0,
                text=f"Break-even: {biz_result.payback_period_years:.2f} yrs",
                showarrow=True,
                arrowhead=2,
                arrowcolor=line_primary,
                font=dict(color=line_primary, size=11),
            )

        fig_cf.update_yaxes(title_text=f"Amount ({sym})")
        render_plotly_chart(fig_cf, height=350)

        with st.expander("Cash flow accounting table"):
            st.dataframe(df_flows, width="stretch", hide_index=True)

        if st.button("Save business case to project", type="primary"):
            active["business_case"] = {
                "initial_investment": float(initial_inv),
                "annual_benefits": [float(b) for b in user_benefits],
                "annual_costs": [float(c) for c in user_costs],
                "discount_rate_pct": float(discount_rate),
            }
            db.save_complete_project(active)
            st.success("Financial parameters saved.")

    # -------------------------------------------------------------
    # TAB 2: SCENARIOS (EXPECTED NPV / EMV)
    # -------------------------------------------------------------
    with tab_scenarios:
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            p_opt = st.slider("Optimistic probability (p1)", min_value=0.05, max_value=0.50, value=0.25, step=0.05, key=f"sc_p1_{pid}")
        with sc2:
            p_likely = st.slider("Likely probability (p2)", min_value=0.20, max_value=0.80, value=0.50, step=0.05, key=f"sc_p2_{pid}")
        with sc3:
            p_pess = round(max(0.05, 1.0 - (p_opt + p_likely)), 2)
            st.metric("Pessimistic probability (p3)", f"{p_pess:.2f}")

        scenario_res = evaluate_scenario_risk(
            base_investment=initial_inv,
            base_benefits=user_benefits,
            base_costs=user_costs,
            discount_rate_pct=discount_rate,
            probabilities=(p_opt, p_likely, p_pess),
        )

        sm1, sm2, sm3 = st.columns(3)
        with sm1:
            render_metric_card("Expected NPV (EMV)", format_currency(scenario_res.expected_npv, compact=True), icon="wallet")
        with sm2:
            render_metric_card("Expected ROI", f"{scenario_res.expected_roi_pct:.1f}%", icon="percent")
        with sm3:
            render_metric_card("NPV std deviation", f"±{format_currency(scenario_res.npv_standard_deviation, compact=True)}", icon="activity")

        pess_npv = scenario_res.scenarios[2].npv
        st.caption(
            f"Expected NPV across scenarios is {format_currency(scenario_res.expected_npv, compact=False, precision=0)} "
            f"(pessimistic floor: {format_currency(pess_npv, compact=False, precision=0)})."
        )

        df_sc = pd.DataFrame([
            {
                "Scenario": s.name,
                "Probability": f"{s.probability:.2f}",
                f"Initial capex ({sym})": format_currency(s.initial_investment, compact=False, precision=0),
                f"Scenario NPV ({sym})": format_currency(s.npv, compact=False, precision=0),
                "ROI (%)": f"{s.roi_pct:.1f}%",
                "Payback (yrs)": f"{s.payback_years:.2f}" if s.payback_years else "Unrecovered",
            }
            for s in scenario_res.scenarios
        ])
        st.dataframe(df_sc, width="stretch", hide_index=True)

        df_plot = pd.DataFrame([s.to_dict() for s in scenario_res.scenarios])
        fig_sc_bar = px.bar(
            df_plot,
            x="name",
            y="npv",
            color="name",
            color_discrete_sequence=[
                PALETTE["green_400"] if is_dark else PALETTE["green_800"],
                PALETTE["green_600"],
                PALETTE["green_200"] if is_dark else PALETTE["green_400"],
            ],
        )
        fig_sc_bar.add_hline(
            y=scenario_res.expected_npv,
            line_dash="dash",
            line_color=PALETTE["green_400"] if is_dark else PALETTE["green_800"],
            annotation_text=f"Expected NPV: {format_currency(scenario_res.expected_npv, compact=True)}",
        )
        fig_sc_bar.update_xaxes(title_text="Scenario")
        fig_sc_bar.update_yaxes(title_text=f"NPV ({sym})")
        render_plotly_chart(fig_sc_bar, height=330)

    # -------------------------------------------------------------
    # TAB 3: RADR
    # -------------------------------------------------------------
    with tab_radr:
        r_col1, r_col2 = st.columns(2)
        with r_col1:
            st.write(f"Base discount rate: **{discount_rate:.1f}%**")
        with r_col2:
            risk_prem = st.slider("Risk premium (%)", min_value=0.5, max_value=10.0, value=3.0, step=0.5, key=f"radr_{pid}")

        radr_res = evaluate_radr(
            initial_investment=initial_inv,
            annual_benefits=user_benefits,
            annual_costs=user_costs,
            base_discount_rate_pct=discount_rate,
            risk_premium_pct=risk_prem,
        )

        rm1, rm2, rm3 = st.columns(3)
        with rm1:
            render_metric_card("Adjusted hurdle rate", f"{radr_res.adjusted_discount_rate_pct:.1f}%", icon="sliders", delta=f"+{risk_prem:.1f}% premium")
        with rm2:
            render_metric_card("Base NPV", format_currency(radr_res.base_npv, compact=True), icon="wallet")
        with rm3:
            render_metric_card("Risk-adjusted NPV", format_currency(radr_res.adjusted_npv, compact=True), icon="shield")

        radr_status = "Resilient" if radr_res.is_viable_at_radr else "Vulnerable"
        st.caption(
            f"{radr_status} at {radr_res.adjusted_discount_rate_pct:.1f}% hurdle rate: "
            f"Risk-adjusted NPV is {format_currency(radr_res.adjusted_npv, compact=False, precision=0)}."
        )
