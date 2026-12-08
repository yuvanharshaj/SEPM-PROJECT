"""Step 6: Is it worth it? (Business case, cash flow, and scenarios)."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from core.business_case import (
    evaluate_business_case,
    evaluate_scenario_risk,
    evaluate_radr,
)
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_help_popover,
    render_empty_state,
    render_step_footer,
    save_active_project,
)
from ui.flow import summarize_business_answer
from ui.format import format_currency, get_currency_symbol
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


def render_business_case_page() -> None:
    render_step_shell_top("is-it-worth-it")

    active = st.session_state.get("current_project")
    if not active:
        render_empty_state(
            title="No project selected yet",
            message="Configure a project in Step 1 first so we can check its value.",
            button_label="Go to Step 1: About your project",
            target_slug="about-project",
            key="empty_step6",
        )
        render_step_footer("is-it-worth-it")
        return

    pid = active.get("id", "default")
    curr = st.session_state.get("currency", "INR")
    sym = get_currency_symbol(curr)
    is_dark = get_theme_mode() == "dark"

    saved_biz = active.get("business_case") or {
        "initial_investment": float(active.get("budget", 7900000.0)),
        "annual_benefits": [2800000.0, 3800000.0, 4600000.0, 5200000.0, 5600000.0],
        "annual_costs": [650000.0, 750000.0, 850000.0, 900000.0, 950000.0],
        "discount_rate_pct": 10.0,
    }

    # 2 clean visible inputs (<= 5 cap)
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        initial_inv = st.number_input(
            f"Upfront cost to build ({sym})",
            min_value=100.0,
            max_value=1_000_000_000_000.0,
            value=max(100.0, float(saved_biz.get("initial_investment", 7900000.0))),
            step=100000.0,
            key=f"bc_inv_{pid}",
        )
    with col_p2:
        discount_rate = st.slider(
            "Yearly interest or hurdle rate (%)",
            min_value=1.0,
            max_value=25.0,
            value=float(saved_biz.get("discount_rate_pct", 10.0)),
            step=0.5,
            key=f"bc_disc_{pid}",
            help="Accounts for the fact that money earned today is worth more than the same amount years later.",
        )

    default_benefits = saved_biz.get("annual_benefits", [2800000.0] * 5)
    default_costs = saved_biz.get("annual_costs", [650000.0] * 5)
    user_benefits = []
    user_costs = []
    p_opt = 0.25
    p_likely = 0.50
    risk_prem = 3.0

    with st.expander("More options"):
        st.markdown("**5-year money coming in vs. yearly running costs**")
        year_cols = st.columns(5)
        for yr in range(1, 6):
            with year_cols[yr - 1]:
                st.markdown(f"**Year {yr}**")
                b_val = default_benefits[yr - 1] if yr - 1 < len(default_benefits) else 2800000.0
                c_val = default_costs[yr - 1] if yr - 1 < len(default_costs) else 650000.0
                user_benefits.append(st.number_input(f"Value Y{yr} ({sym})", min_value=0.0, value=float(b_val), step=100000.0, key=f"bc_b_{pid}_{yr}"))
                user_costs.append(st.number_input(f"Cost Y{yr} ({sym})", min_value=0.0, value=float(c_val), step=50000.0, key=f"bc_c_{pid}_{yr}"))

        st.divider()
        st.markdown("**Best-case, usual, and worst-case scenario chances**")
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            p_opt = st.slider("Best-case chance", min_value=0.05, max_value=0.50, value=0.25, step=0.05, key=f"sc_p1_{pid}")
        with sc2:
            p_likely = st.slider("Usual-case chance", min_value=0.20, max_value=0.80, value=0.50, step=0.05, key=f"sc_p2_{pid}")
        with sc3:
            p_pess = round(max(0.05, 1.0 - (p_opt + p_likely)), 2)
            st.metric("Worst-case chance", f"{p_pess:.2f}")

        risk_prem = st.slider("Extra caution margin for risky tech (%)", min_value=0.5, max_value=10.0, value=3.0, step=0.5, key=f"radr_{pid}")

        if st.button("Save business numbers", icon=":material/save:", type="secondary", key=f"save_bc_{pid}"):
            active["business_case"] = {
                "initial_investment": float(initial_inv),
                "annual_benefits": [float(b) for b in user_benefits],
                "annual_costs": [float(c) for c in user_costs],
                "discount_rate_pct": float(discount_rate),
            }
            if save_active_project(active, message="Saved business case numbers."):
                st.rerun()

    biz_result = evaluate_business_case(
        initial_investment=initial_inv,
        annual_benefits=user_benefits,
        annual_costs=user_costs,
        discount_rate_pct=discount_rate,
    )
    scenario_res = evaluate_scenario_risk(
        base_investment=initial_inv,
        base_benefits=user_benefits,
        base_costs=user_costs,
        discount_rate_pct=discount_rate,
        probabilities=(p_opt, p_likely, p_pess),
    )
    radr_res = evaluate_radr(
        initial_investment=initial_inv,
        annual_benefits=user_benefits,
        annual_costs=user_costs,
        base_discount_rate_pct=discount_rate,
        risk_premium_pct=risk_prem,
    )

    headline, detail, tone = summarize_business_answer(biz_result, discount_rate, curr)
    roi_positive_int = int(round(biz_result.roi_pct)) if biz_result.roi_pct >= 0 else None
    render_answer_card(
        slug="is-it-worth-it",
        icon="trending-up",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Pays off" if biz_result.is_financially_viable else "Needs review",
        kpi_int=roi_positive_int,
        kpi_suffix="% simple return" if roi_positive_int is not None else "",
    )

    pb_str = f"{biz_result.payback_period_years:.2f} years" if biz_result.payback_period_years else "After 5 years"
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Net value today (NPV)", format_currency(biz_result.npv, currency=curr, compact=True), icon="trending-up", delta=f"{biz_result.discounted_roi_pct:.1f}% adjusted return")
    with m2:
        render_metric_card("Simple return (ROI)", f"{biz_result.roi_pct:.1f}%", icon="award")
    with m3:
        render_metric_card("Pays back in", pb_str, icon="clock")
    with m4:
        render_metric_card("Scenario expected value", format_currency(scenario_res.expected_npv, currency=curr, compact=True), icon="shield-alert")

    df_flows = pd.DataFrame([yf.to_dict() for yf in biz_result.yearly_flows])
    line_primary = PALETTE["green_400"] if is_dark else PALETTE["green_800"]

    fig_cf = go.Figure()
    fig_cf.add_trace(go.Bar(
        x=[f"Year {y}" for y in df_flows["year"]],
        y=df_flows["net_cash_flow"],
        name="Net yearly gain",
        marker_color=[PALETTE["green_600"] if val < 0 else PALETTE["green_200"] for val in df_flows["net_cash_flow"]],
    ))
    fig_cf.add_trace(go.Scatter(
        x=[f"Year {y}" for y in df_flows["year"]],
        y=df_flows["cumulative_cash_flow"],
        mode="lines+markers",
        name="Running total",
        line=dict(color=line_primary, width=3),
        marker=dict(size=7),
    ))
    fig_cf.add_trace(go.Scatter(
        x=[f"Year {y}" for y in df_flows["year"]],
        y=df_flows["cumulative_discounted"],
        mode="lines+markers",
        name="Adjusted running total",
        line=dict(color=PALETTE["green_600"], width=2.5, dash="dash"),
        marker=dict(size=6),
    ))
    fig_cf.add_hline(y=0, line_dash="dot", line_color=PALETTE["green_600"], annotation_text="Break-even line")
    fig_cf.update_layout(title="Money spent vs. money earned over 5 years")
    fig_cf.update_yaxes(title_text=f"Amount ({sym})")
    fig_cf.update_xaxes(title_text="Year")
    render_plotly_chart(fig_cf, height=360)

    with st.expander("See yearly breakdown and scenarios"):
        st.dataframe(df_flows, width="stretch", hide_index=True)
        df_plot = pd.DataFrame([s.to_dict() for s in scenario_res.scenarios])
        fig_sc = px.bar(
            df_plot,
            x="name",
            y="npv",
            color="name",
            title="Best-case vs. usual vs. worst-case net value",
            color_discrete_sequence=[
                PALETTE["green_400"] if is_dark else PALETTE["green_800"],
                PALETTE["green_600"],
                PALETTE["green_200"] if is_dark else PALETTE["green_400"],
            ],
        )
        fig_sc.update_xaxes(title_text="Scenario")
        fig_sc.update_yaxes(title_text=f"Net value today ({sym})")
        render_plotly_chart(fig_sc, height=320)
        st.write(
            f"With a +{risk_prem:.1f}% safety margin ({radr_res.adjusted_discount_rate_pct:.1f}% total hurdle rate), "
            f"adjusted net value is {format_currency(radr_res.adjusted_npv, currency=curr, compact=False, precision=0)}."
        )

    render_help_popover(
        explanation="Positive net value means expected gains beat your upfront cost and yearly upkeep even after adjusting for time.",
        bullets=[
            "Payback period tells you how many years until earnings catch up with the upfront cost.",
            "Open More options above to adjust Year 1 through Year 5 numbers.",
        ],
    )

    def _on_next() -> bool:
        changed = (
            float(initial_inv) != float(saved_biz.get("initial_investment", 0.0))
            or float(discount_rate) != float(saved_biz.get("discount_rate_pct", 10.0))
            or [float(x) for x in user_benefits] != [float(x) for x in default_benefits]
            or [float(x) for x in user_costs] != [float(x) for x in default_costs]
        )
        if changed:
            active["business_case"] = {
                "initial_investment": float(initial_inv),
                "annual_benefits": [float(b) for b in user_benefits],
                "annual_costs": [float(c) for c in user_costs],
                "discount_rate_pct": float(discount_rate),
            }
            return save_active_project(active, message="Saved business case numbers.")
        return True

    render_step_footer("is-it-worth-it", on_before_next=_on_next)
