"""Consolidated project report and document export."""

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
    render_page_header,
    render_metric_card,
    get_active_workspace_token,
)
from ui.format import format_currency, get_currency_symbol, get_active_currency


def render_report_page():
    render_page_header(
        title="Consolidated report",
        caption="Integrated decision-support synthesis uniting all software engineering models.",
    )

    active = st.session_state.get("current_project")
    if not active:
        st.info("No active project loaded. Configure a project in Setup.")
        return

    pid = active.get("id", "default")
    curr = get_active_currency()
    sym = get_currency_symbol(curr)

    # Gather synchronized calculations across all modules
    advisor_res = evaluate_models(active)
    sp_defaults = get_default_sprint_params(active)
    backlog_pts = float(st.session_state.get(f"sp_backlog_{pid}", sp_defaults["backlog_points"]))
    velocity = float(st.session_state.get(f"sp_vel_{pid}", sp_defaults["velocity"]))
    sprint_weeks = int(st.session_state.get(f"sp_len_{pid}", sp_defaults["sprint_weeks"]))
    agile_plan = calculate_sprint_plan(
        backlog_points=backlog_pts,
        velocity_per_sprint=velocity,
        sprint_length_weeks=sprint_weeks,
    )

    kloc_val = float(active.get("kloc", 24.0))
    mode_val = active.get("cocomo_mode", "semi-detached")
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
    cosmic_res = calculate_cosmic_ffp(
        cosmic_data,
        productivity_hours_per_cfp=prod_hrs,
        team_size=int(active.get("team_size", 10)),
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
        st.error(str(exc))
        return

    pdf_bytes = generate_consolidated_pdf(report_bundle, currency=curr)
    csv_text = generate_consolidated_csv(report_bundle, currency=curr)
    proj_slug = slugify_filename(active.get("name", "project"))
    pdf_kb = len(pdf_bytes) / 1024.0
    csv_kb = len(csv_text.encode("utf-8")) / 1024.0

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Recommended model", advisor_res.top_model.model_name, icon="award", delta=f"{advisor_res.top_model.percentage:.1f}% match")
    with m2:
        render_metric_card("COCOMO effort", f"{cocomo_res.effort_pm:.1f} PM", icon="clock", delta=f"{cocomo_res.duration_months:.1f} mos")
    with m3:
        render_metric_card("Risk exposure", format_currency(risk_summary.total_exposure, compact=True), icon="alert", delta=f"{risk_summary.total_risks} risks")
    with m4:
        render_metric_card("Expected NPV", format_currency(scenario_res.expected_npv, compact=True), icon="wallet")

    st.markdown("## Document export")
    col_dl1, col_dl2 = st.columns([1, 1])
    with col_dl1:
        st.download_button(
            label=f"Download PDF report ({pdf_kb:.1f} KB)",
            data=pdf_bytes,
            file_name=f"ProcessCompass_{proj_slug}_report.pdf",
            mime="application/pdf",
            type="primary",
            width="stretch",
        )
    with col_dl2:
        st.download_button(
            label=f"Download CSV data ({csv_kb:.1f} KB)",
            data=csv_text,
            file_name=f"ProcessCompass_{proj_slug}_data.csv",
            mime="text/csv",
            width="stretch",
        )

    st.markdown("## Synthesis preview")
    c_sec1, c_sec2 = st.columns(2)
    with c_sec1:
        st.markdown("**1. Process lifecycle scores**")
        df_models = pd.DataFrame([
            {"Rank": f"#{m.rank}", "Model": m.model_name, "Fit (%)": f"{m.percentage:.1f}%", "Score": m.score}
            for m in advisor_res.ranked_models
        ])
        st.dataframe(df_models, width="stretch", hide_index=True)

    with c_sec2:
        st.markdown("**2. Sizing and effort comparison**")
        df_est = pd.DataFrame([
            {"Technique": "Basic COCOMO", "Input": f"{cocomo_res.kloc:.1f} KLOC", "Effort": f"{cocomo_res.effort_pm:.1f} PM ({cocomo_res.effort_pm * 160:,.0f} hrs)"},
            {"Technique": "Function Points", "Input": f"{fp_res.afp:.0f} AFP", "Effort": f"{fp_effort_pm:.1f} PM ({fp_res.afp:.0f} AFP)"},
            {"Technique": "COSMIC FFP", "Input": f"{cosmic_res.total_cfp} CFP", "Effort": f"{cosmic_res.total_effort_pm:.1f} PM ({cosmic_res.total_effort_hours:,.0f} hrs)"},
            {"Technique": "PERT Three-point", "Input": f"{pert_res.total_tasks} tasks", "Effort": f"{pert_pm:.1f} PM ({pert_res.total_expected:,.0f} hrs)"},
            {"Technique": "Agile Sprint Plan", "Input": f"{agile_plan.total_story_points:.0f} pts", "Effort": f"{agile_plan.sprints_needed} sprints ({agile_plan.total_weeks} wks)"},
        ])
        st.dataframe(df_est, width="stretch", hide_index=True)

    st.markdown("**3. Monitored risks**")
    if risk_summary.ranked_risks:
        df_r = pd.DataFrame([
            {
                "ID": r.id,
                "Category": r.category,
                "Probability": f"{r.probability:.2f}",
                f"Impact ({sym})": format_currency(r.impact_cost, compact=False, precision=0),
                f"Exposure ({sym})": format_currency(r.exposure, compact=False, precision=0),
                "Mitigation": r.mitigation,
            }
            for r in risk_summary.ranked_risks[:4]
        ])
        st.dataframe(df_r, width="stretch", hide_index=True)
    else:
        st.write("No active risks recorded.")

    st.markdown("**4. McCall quality compliance**")
    q_data = [
        {"Pillar": cat, "Score": f"{c_res.average_score:.2f} / 5.0", "Compliance": f"{c_res.percentage:.1f}%"}
        for cat, c_res in qual_res.categories.items()
    ]
    st.dataframe(pd.DataFrame(q_data), width="stretch", hide_index=True)
