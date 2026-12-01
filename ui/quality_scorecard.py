"""McCall software quality scorecard, SVG gauge, and polar radar analysis."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.quality import (
    evaluate_quality_scorecard,
    MCCALL_TAXONOMY,
    ALL_FACTORS,
)
from ui.components import render_page_header, render_metric_card, render_score_ring
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode
from db.database import DatabaseManager


def render_quality_scorecard_page():
    render_page_header(
        title="Quality scorecard",
        caption="McCall software quality model evaluation across operation, revision, and transition.",
    )

    active = st.session_state.get("current_project")
    if not active:
        st.info("No active project loaded. Configure a project in Setup.")
        return

    db: DatabaseManager = st.session_state.db
    pid = active.get("id", "default")
    saved_scores = active.get("quality_scores") or {f: 3.8 for f in ALL_FACTORS}
    is_dark = get_theme_mode() == "dark"

    col_inputs, col_chart = st.columns([1.05, 1.05])
    user_ratings = {}

    with col_inputs:
        st.markdown("## Factor compliance checklist")
        st.caption("Rating scale: 1 (deficient), 3 (baseline compliance), 5 (exemplary).")

        for cat_name, factors in MCCALL_TAXONOMY.items():
            with st.expander(cat_name, expanded=(cat_name == "Product Operation")):
                for factor, desc in factors.items():
                    curr_val = float(saved_scores.get(factor, 3.8))
                    user_ratings[factor] = st.slider(
                        factor,
                        min_value=1.0,
                        max_value=5.0,
                        value=curr_val,
                        step=0.1,
                        help=desc,
                        key=f"q_{pid}_{factor}",
                    )

    res = evaluate_quality_scorecard(user_ratings)

    with col_chart:
        with st.container(border=True):
            render_score_ring(
                score=res.overall_index,
                max_score=5.0,
                title="McCall Quality Index",
                subtitle=res.sqa_verdict,
            )

        st.markdown("## Quality profile")
        categories = list(res.factor_scores.keys())
        values = list(res.factor_scores.values())
        categories_closed = categories + [categories[0]]
        values_closed = values + [values[0]]

        line_color = PALETTE["green_400"] if is_dark else PALETTE["green_800"]
        fill_rgba = "rgba(143, 207, 106, 0.22)" if is_dark else "rgba(46, 93, 44, 0.16)"
        grid_rgba = "rgba(199, 233, 165, 0.22)" if is_dark else "rgba(27, 59, 26, 0.16)"

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=values_closed,
            theta=categories_closed,
            fill="toself",
            fillcolor=fill_rgba,
            line=dict(color=line_color, width=2.2),
            name="Achieved score",
        ))
        baseline_closed = [4.0] * len(categories_closed)
        fig_radar.add_trace(go.Scatterpolar(
            r=baseline_closed,
            theta=categories_closed,
            line=dict(color=PALETTE["green_600"], width=1.6, dash="dot"),
            name="Target (4.0)",
        ))

        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 5.0], tickvals=[1, 2, 3, 4, 5], gridcolor=grid_rgba),
                angularaxis=dict(gridcolor=grid_rgba),
                bgcolor="rgba(0,0,0,0)",
            ),
            margin=dict(l=44, r=44, t=24, b=48),
        )
        render_plotly_chart(fig_radar, height=360)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("McCall Index", f"{res.overall_index:.2f} / 5.0", icon="award")
    with m2:
        op_avg = res.categories["Product Operation"].average_score
        render_metric_card("Operation", f"{op_avg:.2f} / 5.0", icon="check")
    with m3:
        rev_avg = res.categories["Product Revision"].average_score
        render_metric_card("Revision", f"{rev_avg:.2f} / 5.0", icon="sliders")
    with m4:
        tra_avg = res.categories["Product Transition"].average_score
        render_metric_card("Transition", f"{tra_avg:.2f} / 5.0", icon="layers")

    st.markdown("## Quality pillars")
    pillar_records = []
    for c_name, c_info in res.categories.items():
        score = c_info.average_score
        verdict = "Strong" if score >= 4.0 else ("Adequate" if score >= 3.0 else "Needs improvement")
        pillar_records.append({
            "Pillar": c_name,
            "Average score": f"{score:.2f} / 5.0",
            "Compliance (%)": f"{c_info.percentage:.1f}%",
            "Status": verdict,
            "Factors included": ", ".join(c_info.factor_scores.keys()),
        })
    st.dataframe(pd.DataFrame(pillar_records), width="stretch", hide_index=True)

    with st.expander("Strengths and remediation areas"):
        col_s, col_w = st.columns(2)
        with col_s:
            st.markdown("**Demonstrated strengths:**")
            if res.strengths:
                for s in res.strengths:
                    st.markdown(f"- {s}")
            else:
                st.write("No factors rated above 4.5.")
        with col_w:
            st.markdown("**Remediation areas:**")
            if res.areas_for_improvement:
                for w in res.areas_for_improvement:
                    st.markdown(f"- {w}")
            else:
                st.write("All factors meet the acceptable baseline.")

    if st.button("Save quality scorecard to project", type="primary"):
        active["quality_scores"] = user_ratings
        db.save_complete_project(active)
        st.success("Quality scores saved.")
