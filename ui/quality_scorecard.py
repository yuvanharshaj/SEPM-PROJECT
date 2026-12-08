"""Step 7: How good will it be? (McCall quality scorecard)."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.quality import (
    evaluate_quality_scorecard,
    MCCALL_TAXONOMY,
    ALL_FACTORS,
)
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_score_ring,
    render_help_popover,
    render_empty_state,
    render_step_footer,
    save_active_project,
    is_academic_mode,
)
from ui.flow import summarize_quality_answer
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


PLAIN_FACTOR_LABELS = {
    "Correctness": "Works accurately without bugs",
    "Reliability": "Stays online without crashing",
    "Efficiency": "Runs fast and saves battery or memory",
    "Integrity": "Protects user privacy and data",
    "Usability": "Easy to understand and use",
    "Maintainability": "Easy for developers to fix bugs",
    "Flexibility": "Easy to add new features later",
    "Testability": "Easy to test automatically",
    "Portability": "Works on different devices or servers",
    "Reusability": "Parts can be reused in future projects",
    "Interoperability": "Connects smoothly with other tools",
}


def render_quality_scorecard_page() -> None:
    render_step_shell_top("how-good")

    active = st.session_state.get("current_project")
    if not active:
        render_empty_state(
            title="No project selected yet",
            message="Pick or create a project in Step 1 first.",
            button_label="Go to Step 1: About your project",
            target_slug="about-project",
            key="empty_step7",
        )
        render_step_footer("how-good")
        return

    pid = active.get("id", "default")
    saved_scores = active.get("quality_scores") or {f: 3.8 for f in ALL_FACTORS}
    is_dark = get_theme_mode() == "dark"
    academic = is_academic_mode()

    user_ratings = {}
    st.caption("Rate from 1 (basic) to 5 (top notch). Start with the 5 everyday checks below.")

    # Exactly 5 visible sliders on page (Product Operation)
    op_factors = MCCALL_TAXONOMY["Product Operation"]
    for factor, desc in op_factors.items():
        curr_val = float(saved_scores.get(factor, 3.8))
        label = f"{PLAIN_FACTOR_LABELS[factor]} ({factor})" if academic else PLAIN_FACTOR_LABELS[factor]
        user_ratings[factor] = st.slider(
            label,
            min_value=1.0,
            max_value=5.0,
            value=curr_val,
            step=0.1,
            help=desc,
            key=f"q_{pid}_{factor}",
        )

    # Remaining 6 factors (Revision & Transition) cleanly inside More options
    with st.expander("More options"):
        st.caption("Longer-term engineering quality: updates, testing, portability, and connections.")
        for cat_name in ("Product Revision", "Product Transition"):
            st.markdown(f"**{cat_name}**")
            for factor, desc in MCCALL_TAXONOMY[cat_name].items():
                curr_val = float(saved_scores.get(factor, 3.8))
                label = f"{PLAIN_FACTOR_LABELS[factor]} ({factor})" if academic else PLAIN_FACTOR_LABELS[factor]
                user_ratings[factor] = st.slider(
                    label,
                    min_value=1.0,
                    max_value=5.0,
                    value=curr_val,
                    step=0.1,
                    help=desc,
                    key=f"q_{pid}_{factor}",
                )

        if st.button("Save quality targets", icon=":material/save:", type="secondary", key=f"save_qual_{pid}"):
            active["quality_scores"] = user_ratings
            if save_active_project(active, message="Saved quality targets."):
                st.rerun()

    res = evaluate_quality_scorecard(user_ratings)

    headline, detail, tone = summarize_quality_answer(res)
    render_answer_card(
        slug="how-good",
        icon="award",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Strong quality" if res.overall_index >= 4.0 else ("Acceptable" if res.overall_index >= 3.0 else "Needs boost"),
        kpi_int=int(round(res.overall_percentage)),
        kpi_suffix="% overall quality score",
    )

    with st.container(border=True):
        render_score_ring(
            score=res.overall_index,
            max_score=5.0,
            title="Overall quality target",
            subtitle=res.sqa_verdict,
        )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Overall score", f"{res.overall_index:.2f} / 5.0", icon="award")
    with m2:
        op_avg = res.categories["Product Operation"].average_score
        render_metric_card("Everyday use", f"{op_avg:.2f} / 5.0", icon="zap")
    with m3:
        rev_avg = res.categories["Product Revision"].average_score
        render_metric_card("Easy to update", f"{rev_avg:.2f} / 5.0", icon="git-branch")
    with m4:
        tra_avg = res.categories["Product Transition"].average_score
        render_metric_card("Easy to adapt", f"{tra_avg:.2f} / 5.0", icon="folder")

    categories = list(res.factor_scores.keys())
    values = list(res.factor_scores.values())
    categories_closed = categories + [categories[0]]
    values_closed = values + [values[0]]

    line_color = PALETTE["dark_primary"] if is_dark else PALETTE["teal_800"]
    fill_rgba = "rgba(45, 212, 191, 0.22)" if is_dark else "rgba(15, 118, 110, 0.16)"
    grid_rgba = "rgba(230, 242, 240, 0.22)" if is_dark else "rgba(18, 39, 43, 0.18)"

    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=categories_closed,
        fill="toself",
        fillcolor=fill_rgba,
        line=dict(color=line_color, width=2.5),
        name="Your project",
    ))
    baseline_closed = [4.0] * len(categories_closed)
    fig_radar.add_trace(go.Scatterpolar(
        r=baseline_closed,
        theta=categories_closed,
        line=dict(color=PALETTE["dark_primary_hover"] if is_dark else PALETTE["teal_600"], width=1.8, dash="dot"),
        name="Recommended target (4.0)",
    ))
    fig_radar.update_layout(
        title="Quality balance across all 11 checks",
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 5.0], tickvals=[1, 2, 3, 4, 5], tickfont=dict(size=14), gridcolor=grid_rgba),
            angularaxis=dict(tickfont=dict(size=14), gridcolor=grid_rgba),
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=52, r=52, t=48, b=64),
    )
    render_plotly_chart(fig_radar, height=390)

    with st.expander("See quality breakdown and suggestions"):
        pillar_records = []
        for c_name, c_info in res.categories.items():
            score = c_info.average_score
            verdict = "Strong" if score >= 4.0 else ("Acceptable" if score >= 3.0 else "Needs boost")
            pillar_records.append({
                "Group": c_name,
                "Average": f"{score:.2f} / 5.0",
                "Score (%)": f"{c_info.percentage:.1f}%",
                "Status": verdict,
            })
        st.dataframe(pd.DataFrame(pillar_records), width="stretch", hide_index=True)

    render_help_popover(
        explanation="Higher scores tell your team where to invest extra testing, speed tuning, or security checks.",
        bullets=[
            "Aim for at least 4.0 on safety, reliability, and ease of use.",
            "Open More options above to fine-tune how easy the app is to maintain and move to new devices.",
        ],
    )

    def _on_next() -> bool:
        changed = any(abs(float(user_ratings[k]) - float(saved_scores.get(k, 3.8))) > 1e-6 for k in ALL_FACTORS)
        if changed:
            active["quality_scores"] = user_ratings
            return save_active_project(active, message="Saved quality targets.")
        return True

    render_step_footer("how-good", on_before_next=_on_next)
