"""Step 8: Get your report (Consolidated executive summary, PDF and CSV export)."""

import streamlit as st
import pandas as pd

from core.advisor import evaluate_models
from core.cocomo import calculate_cocomo
from core.function_points import calculate_function_points
from core.risk import analyze_risk_register
from core.business_case import evaluate_business_case, evaluate_scenario_risk, evaluate_radr
from core.quality import evaluate_quality_scorecard, ALL_FACTORS
from core.agile import calculate_sprint_plan
from core.cosmic import calculate_cosmic_ffp
from core.pert import calculate_pert
from core.report import generate_consolidated_csv, generate_consolidated_pdf
from sample_data.samples import (
    get_default_cosmic_processes,
    get_default_pert_tasks,
    get_default_sprint_params,
)
from security.limits import check_rate_limit, RateLimitExceededError
from security.validation import slugify_filename
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_wrapped_table,
    render_help_popover,
    render_empty_state,
    render_step_footer,
    get_active_workspace_token,
)
from ui.flow import summarize_report_answer
from ui.format import format_currency, get_currency_symbol, get_active_currency


def render_report_page() -> None:
    render_step_shell_top("get-report")

    active = st.session_state.get("current_project")
    if not active:
        render_empty_state(
            title="No project selected yet",
            message="Complete Step 1 first so we can assemble your project report.",
            button_label="Go to Step 1: About your project",
            target_slug="about-project",
            key="empty_step8",
        )
        render_step_footer("get-report")
        return

    pid = active.get("id", "default")
    curr = get_active_currency()
    sym = get_currency_symbol(curr)

    with st.spinner("Working on it... building your report"):
        advisor_res = evaluate_models(active)
        sp_defaults = get_default_sprint_params(active)
        backlog_pts = float(st.session_state.get(f"sp_backlog_{pid}") or sp_defaults["backlog_points"])
        velocity = float(st.session_state.get(f"sp_vel_{pid}") or sp_defaults["velocity"])
        sprint_weeks = int(st.session_state.get(f"sp_len_{pid}") or sp_defaults["sprint_weeks"])
        agile_plan = calculate_sprint_plan(
            backlog_points=backlog_pts,
            velocity_per_sprint=velocity,
            sprint_length_weeks=sprint_weeks,
        )

        kloc_val = max(0.5, float(active.get("kloc") or 24.0))
        mode_val = active.get("cocomo_mode") or "semi-detached"
        cocomo_res = calculate_cocomo(kloc_val, mode_val)

        fp_comps = active.get("fp_components") or {
            "EI": {"low": 8, "average": 14, "high": 4},
            "EO": {"low": 6, "average": 10, "high": 4},
            "EQ": {"low": 10, "average": 12, "high": 4},
            "ILF": {"low": 3, "average": 5, "high": 2},
            "EIF": {"low": 2, "average": 3, "high": 1},
        }
        gsc_rats = active.get("gsc_ratings") or [3] * 14
        fp_res = calculate_function_points(fp_comps, gsc_rats)
        pref_lang = active.get("preferred_language", "Java")
        fp_kloc = fp_res.kloc_by_language.get(pref_lang, kloc_val)
        fp_effort_pm = calculate_cocomo(max(0.5, fp_kloc), mode_val).effort_pm
        fp_dict = fp_res.to_dict()
        fp_dict["effort_pm"] = round(fp_effort_pm, 2)

        cosmic_data = st.session_state.get(f"cosmic_processes_{pid}", get_default_cosmic_processes(active))
        prod_hrs = float(st.session_state.get(f"cosmic_prod_{pid}", 12.0))
        team_cnt = max(1, int(active.get("team_size") or 10))
        cosmic_res = calculate_cosmic_ffp(
            cosmic_data,
            productivity_hours_per_cfp=prod_hrs,
            team_size=team_cnt,
        )

        pert_tasks = st.session_state.get(f"pert_tasks_{pid}", get_default_pert_tasks(active))
        pert_res = calculate_pert(pert_tasks)
        pert_pm = pert_res.total_expected / 160.0

        risk_summary = analyze_risk_register(active.get("risks", []))

        bc_data = active.get("business_case") or {
            "initial_investment": float(active.get("budget", 7900000.0)),
            "annual_benefits": [2800000.0, 3800000.0, 4600000.0, 5200000.0, 5600000.0],
            "annual_costs": [650000.0, 750000.0, 850000.0, 900000.0, 950000.0],
            "discount_rate_pct": 10.0,
        }
        init_inv = float(bc_data.get("initial_investment", 7900000.0))
        ann_bens = bc_data.get("annual_benefits", [2800000.0] * 5)
        ann_costs = bc_data.get("annual_costs", [650000.0] * 5)
        disc_rate = float(bc_data.get("discount_rate_pct", 10.0))

        biz_res = evaluate_business_case(init_inv, ann_bens, ann_costs, disc_rate)
        scenario_res = evaluate_scenario_risk(init_inv, ann_bens, ann_costs, disc_rate)
        radr_res = evaluate_radr(init_inv, ann_bens, ann_costs, disc_rate, risk_premium_pct=3.0)

        q_scores = active.get("quality_scores") or {f: 3.8 for f in ALL_FACTORS}
        qual_res = evaluate_quality_scorecard(q_scores)

        report_bundle = {
            "project": active,
            "advisor": {
                "top_model": advisor_res.top_model.model_name,
                "ranked_models": [
                    {
                        "rank": m.rank,
                        "model_name": m.model_name,
                        "score": m.score,
                        "percentage": m.percentage,
                        "justification": m.justification,
                    }
                    for m in advisor_res.ranked_models
                ],
                "executive_summary": advisor_res.executive_summary,
            },
            "agile": agile_plan.to_dict(),
            "cocomo": cocomo_res.to_dict(),
            "fp": fp_dict,
            "cosmic": cosmic_res.to_dict(),
            "pert": pert_res.to_dict(),
            "risks": {
                "total_risks": risk_summary.total_risks,
                "total_exposure": risk_summary.total_exposure,
                "ranked_risks": [r.to_dict() for r in risk_summary.ranked_risks],
            },
            "business_case": biz_res.to_dict(),
            "scenario": scenario_res.to_dict(),
            "radr": radr_res.to_dict(),
            "quality": qual_res.to_dict(),
        }

        try:
            check_rate_limit(get_active_workspace_token(), "export")
        except RateLimitExceededError as exc:
            st.error(f"Too many downloads right now: {exc}")
            render_step_footer("get-report")
            return

        pdf_bytes = generate_consolidated_pdf(report_bundle, currency=curr)
        csv_text = generate_consolidated_csv(report_bundle, currency=curr)
        proj_slug = slugify_filename(active.get("name", "project"))
        pdf_kb = len(pdf_bytes) / 1024.0
        csv_kb = len(csv_text.encode("utf-8")) / 1024.0

    headline, detail, tone = summarize_report_answer(
        active,
        advisor_res,
        cocomo_res,
        biz_res,
        qual_res,
        curr,
        scenario_res=scenario_res,
    )
    render_answer_card(
        slug="get-report",
        icon="file-check",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Report ready",
        kpi_int=7,
        kpi_suffix=" planning steps combined",
        celebrate=True,
    )

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            label=f"Download PDF report ({pdf_kb:.1f} KB)",
            data=pdf_bytes,
            file_name=f"ProcessCompass_{proj_slug}_report.pdf",
            mime="application/pdf",
            icon=":material/download:",
            type="primary",
            width="stretch",
        )
    with col_dl2:
        st.download_button(
            label=f"Download spreadsheet CSV ({csv_kb:.1f} KB)",
            data=csv_text,
            file_name=f"ProcessCompass_{proj_slug}_data.csv",
            mime="text/csv",
            icon=":material/table_view:",
            type="secondary",
            width="stretch",
        )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Suggested method", advisor_res.top_model.model_name, icon="git-branch", delta=f"{advisor_res.top_model.percentage:.0f}% match")
    with m2:
        render_metric_card("Work needed", f"{cocomo_res.effort_pm:.1f} person-months", icon="clock", delta=f"{cocomo_res.duration_months:.1f} months")
    with m3:
        render_metric_card("Net value in today's money", format_currency(biz_res.npv, currency=curr, compact=True), icon="trending-up", delta=f"{biz_res.roi_pct:.1f}% simple return")
    with m4:
        render_metric_card(
            "Expected net value after risk",
            format_currency(scenario_res.expected_npv, currency=curr, compact=True),
            icon="shield-alert",
            delta=f"Risk exposure: {format_currency(risk_summary.total_exposure, currency=curr, compact=True)}",
        )

    st.markdown("## Summary tables")
    c_sec1, c_sec2 = st.columns(2)
    with c_sec1:
        st.markdown("**Way of working comparison**")
        df_models = pd.DataFrame([
            {"Rank": f"#{m.rank}", "Method": m.model_name, "Fit (%)": f"{m.percentage:.1f}%"}
            for m in advisor_res.ranked_models
        ])
        st.dataframe(df_models, width="stretch", hide_index=True)

    with c_sec2:
        st.markdown("**Work and schedule estimates**")
        df_est = pd.DataFrame([
            {"Approach": "Main size formula", "Effort": f"{cocomo_res.effort_pm:.1f} person-months ({cocomo_res.duration_months:.1f} months)"},
            {"Approach": "Feature points", "Effort": f"{fp_effort_pm:.1f} person-months ({fp_res.afp:.0f} adjusted FP)"},
            {"Approach": "Data workflows", "Effort": f"{cosmic_res.total_effort_pm:.1f} person-months ({cosmic_res.total_cfp} CFP)"},
            {"Approach": "Task breakdown", "Effort": f"{pert_pm:.1f} person-months ({pert_res.total_expected:,.0f} hours)"},
            {"Approach": "Sprint plan", "Effort": f"{agile_plan.sprints_needed} sprints ({agile_plan.total_weeks} weeks)"},
        ])
        st.dataframe(df_est, width="stretch", hide_index=True)

    if risk_summary.ranked_risks:
        st.markdown("**Top project risks**")
        headers = ["Code", "What could happen", "Chance", f"Expected cost ({sym})", "Backup plan"]
        rows = [
            [
                {"text": r.id, "nowrap": True},
                {"text": r.description},
                {"text": f"{r.probability:.2f}", "numeric": True},
                {"text": format_currency(r.exposure, currency=curr, compact=False, precision=0), "numeric": True},
                {"text": r.mitigation},
            ]
            for r in risk_summary.ranked_risks[:4]
        ]
        render_wrapped_table(headers, rows)

    render_help_popover(
        explanation="The PDF file gives you a print-ready document with Indian currency symbols (₹), while the CSV opens in Excel or Google Sheets.",
        bullets=[
            "Both exports use everything you adjusted across Steps 1 to 7.",
            "CSV cells are guarded against spreadsheet formula injection without altering normal or negative numbers.",
        ],
    )

    render_step_footer("get-report")
