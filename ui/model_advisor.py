"""Process model advisor and lifecycle evaluation."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.advisor import evaluate_models, DEFAULT_CRITERIA_WEIGHTS, CRITERIA_KEYS
from ui.components import render_page_header, render_metric_card, render_ranking_bars
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


def render_model_advisor_page():
    render_page_header(
        title="Process model advisor",
        caption="Multi-criteria weighted evaluation across predictive, iterative, and agile lifecycles.",
    )

    active = st.session_state.get("current_project")
    if not active:
        st.info("No active project loaded. Configure a project in Setup.")
        return

    with st.expander("Evaluation criteria weights"):
        st.caption("Adjust relative weights from 0.5 (low influence) to 4.0 (critical factor).")
        w_cols = st.columns(4)
        custom_weights = {}
        for idx, crit in enumerate(CRITERIA_KEYS):
            col = w_cols[idx % 4]
            name = crit.replace("_", " ").capitalize()
            default_val = float(DEFAULT_CRITERIA_WEIGHTS.get(crit, 2.0))
            custom_weights[crit] = col.slider(
                name,
                min_value=0.5,
                max_value=4.0,
                value=default_val,
                step=0.5,
                key=f"weight_{crit}",
            )

    result = evaluate_models(active, custom_weights=custom_weights)
    top_model = result.top_model

    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        render_metric_card("Top recommendation", top_model.model_name, icon="award")
    with m_col2:
        render_metric_card("Compatibility match", f"{top_model.percentage:.1f}%", icon="percent")
    with m_col3:
        render_metric_card("Models evaluated", f"{len(result.ranked_models)}", icon="layers")

    with st.container(border=True):
        st.markdown(f"### Recommended lifecycle: {top_model.model_name}")
        st.write(top_model.justification.replace("**", ""))
        render_ranking_bars(
            [{"name": m.model_name, "percentage": m.percentage} for m in result.ranked_models],
            max_items=3,
        )

    st.markdown("## Suitability ranking")
    df_models = pd.DataFrame([
        {
            "Rank": f"#{m.rank}",
            "Model": m.model_name,
            "Match (%)": m.percentage,
            "Raw score": m.score,
            "Suitability": "Recommended" if m.rank == 1 else "Alternative",
        }
        for m in result.ranked_models
    ])

    is_dark = get_theme_mode() == "dark"
    bar_colors = [
        (PALETTE["green_400"] if is_dark else PALETTE["green_800"]) if m.rank == 1 else PALETTE["green_600"]
        if m.rank <= 3
        else "rgba(91, 143, 67, 0.45)"
        for m in result.ranked_models
    ]

    col_chart, col_tbl = st.columns([1.2, 1.0])
    with col_chart:
        fig = go.Figure(go.Bar(
            x=df_models["Match (%)"],
            y=df_models["Model"],
            orientation="h",
            marker=dict(color=bar_colors, line=dict(width=0)),
            text=[f"{v:.1f}%" for v in df_models["Match (%)"]],
            textposition="outside",
            showlegend=False,
        ))
        fig.update_layout(
            yaxis={"autorange": "reversed", "title": ""},
            xaxis={"range": [0, 110], "title": "Match percentage"},
            showlegend=False,
        )
        render_plotly_chart(fig, height=340)

    with col_tbl:
        st.dataframe(
            df_models[["Rank", "Model", "Match (%)", "Raw score", "Suitability"]],
            width="stretch",
            hide_index=True,
        )
        st.caption(result.executive_summary.replace("**", ""))

    with st.expander("Why other models scored lower"):
        for m in result.ranked_models[1:]:
            st.markdown(f"**Rank #{m.rank} — {m.model_name} ({m.percentage:.1f}%)**")
            st.write(m.justification.replace("**", ""))
            if m.drawbacks:
                for d in m.drawbacks:
                    st.markdown(f"- {d}")
            st.divider()
