"""Step 2: Pick a method (Process model advisor)."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.advisor import evaluate_models, DEFAULT_CRITERIA_WEIGHTS, CRITERIA_KEYS
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_ranking_bars,
    render_help_popover,
    render_empty_state,
    render_step_footer,
)
from ui.flow import summarize_method_answer
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


FOCUS_PRESETS = {
    "Balanced across everything (recommended)": {},
    "Deliver early updates quickly": {"early_delivery": 4.0, "customer_involvement": 3.5},
    "Keep schedule and scope predictable": {"req_stability": 4.0, "duration": 3.5},
    "Guard against high technical risk": {"risk_level": 4.0, "team_experience": 3.5},
}


def render_model_advisor_page() -> None:
    render_step_shell_top("pick-method")

    active = st.session_state.get("current_project")
    if not active:
        render_empty_state(
            title="No project selected yet",
            message="Pick a sample or enter your project basics in Step 1 first.",
            button_label="Go to Step 1: About your project",
            target_slug="about-project",
            key="empty_step2",
        )
        render_step_footer("pick-method")
        return

    pid = active.get("id", "default")
    focus_choice = st.selectbox(
        "What matters most to your team right now?",
        options=list(FOCUS_PRESETS.keys()),
        index=0,
        placeholder="Choose what matters most",
        key=f"method_focus_{pid}",
    )

    if focus_choice is None:
        st.info("Choose what matters most to your team above to see matching methods.")
        render_step_footer("pick-method")
        return

    preset_overrides = FOCUS_PRESETS[focus_choice]
    custom_weights = {}
    with st.expander("More options"):
        st.caption("Adjust how strongly each project factor counts (0.5 = minor factor, 4.0 = critical factor).")
        w_cols = st.columns(4)
        for idx, crit in enumerate(CRITERIA_KEYS):
            col = w_cols[idx % 4]
            name = crit.replace("_", " ").capitalize()
            default_val = float(preset_overrides.get(crit, DEFAULT_CRITERIA_WEIGHTS.get(crit, 2.0)))
            custom_weights[crit] = col.slider(
                name,
                min_value=0.5,
                max_value=4.0,
                value=default_val,
                step=0.5,
                help=f"Set importance weighting (0.5 = minor factor, 4.0 = critical factor) for {name.lower()}.",
                key=f"weight_{pid}_{crit}_{focus_choice[:8]}",
            )

    result = evaluate_models(active, custom_weights=custom_weights)
    top_model = result.top_model

    headline, detail, tone = summarize_method_answer(result)
    render_answer_card(
        slug="pick-method",
        icon="git-branch",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Recommended fit",
        kpi_int=int(round(top_model.percentage)),
        kpi_suffix="% fit score",
    )

    render_ranking_bars(
        [{"name": m.model_name, "percentage": m.percentage} for m in result.ranked_models],
        max_items=3,
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        render_metric_card("Top method", top_model.model_name, icon="award")
    with m2:
        render_metric_card("Match score", f"{top_model.percentage:.1f}%", icon="trending-up")
    with m3:
        render_metric_card("Methods compared", f"{len(result.ranked_models)} ways", icon="git-branch")

    df_models = pd.DataFrame([
        {
            "Rank": f"#{m.rank}",
            "Method": m.model_name,
            "Match (%)": round(m.percentage, 1),
            "Raw score": round(m.score, 2),
            "Status": "Best choice" if m.rank == 1 else "Alternative",
        }
        for m in result.ranked_models
    ])

    is_dark = get_theme_mode() == "dark"
    bar_colors = [
        (PALETTE["dark_primary"] if is_dark else PALETTE["teal_800"]) if m.rank == 1
        else (
            PALETTE["dark_primary_hover"] if is_dark else PALETTE["teal_600"]
        ) if m.rank <= 3
        else (PALETTE["teal_200"] if not is_dark else PALETTE["teal_400"])
        for m in result.ranked_models
    ]

    fig = go.Figure(go.Bar(
        x=df_models["Match (%)"],
        y=df_models["Method"],
        orientation="h",
        marker=dict(color=bar_colors, line=dict(width=0)),
        text=[f"{v:.1f}%" for v in df_models["Match (%)"]],
        textposition="outside",
        hovertemplate="%{y}: %{x:.1f}% fit<extra></extra>",
        showlegend=False,
    ))
    fig.update_layout(
        title="How well each method fits your project",
        yaxis={"autorange": "reversed", "title": ""},
        xaxis={"range": [0, 115], "title": "Fit percentage (%)"},
        showlegend=False,
    )
    render_plotly_chart(fig, height=340)

    with st.expander("See all 6 methods and trade-offs"):
        st.dataframe(df_models, width="stretch", hide_index=True)
        for m in result.ranked_models:
            st.markdown(f"**#{m.rank} {m.model_name} ({m.percentage:.1f}% match)**")
            st.write(m.justification.replace("**", ""))
            if m.drawbacks:
                for d in m.drawbacks:
                    st.markdown(f"- Trade-off: {d}")

    render_help_popover(
        explanation="Different teams work best with different rhythms. This score compares six proven ways of organizing software work.",
        bullets=[
            "Scrum and XP shine when goals change often and feedback arrives every few weeks.",
            "Incremental and Unified Process split large projects into safe working milestones.",
            "Waterfall fits projects whose rules are fixed upfront, while Spiral adds extra risk checks.",
        ],
    )

    render_step_footer("pick-method")
