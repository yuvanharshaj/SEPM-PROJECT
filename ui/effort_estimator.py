"""Step 4: How big and how long? (Effort estimation across COCOMO, FPA, COSMIC, PERT)."""

import streamlit as st
import pandas as pd
import plotly.express as px

from core.cocomo import calculate_cocomo
from core.function_points import (
    calculate_function_points,
    FP_COMPLEXITY_WEIGHTS,
    GENERAL_SYSTEM_CHARACTERISTICS,
    LANGUAGE_LOC_FACTORS,
)
from core.cosmic import calculate_cosmic_ffp
from core.pert import calculate_pert
from sample_data.samples import get_default_cosmic_processes, get_default_pert_tasks
from ui.components import (
    render_step_shell_top,
    render_answer_card,
    render_metric_card,
    render_help_popover,
    render_empty_state,
    render_step_footer,
    save_active_project,
    seed_widget_value,
)
from ui.flow import COCOMO_PLAIN_LABELS, summarize_effort_answer
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode


def render_effort_estimator_page() -> None:
    render_step_shell_top("how-big-how-long")

    active = st.session_state.get("current_project")
    if not active:
        render_empty_state(
            title="No project selected yet",
            message="Start in Step 1 with a project profile before estimating effort.",
            button_label="Go to Step 1: About your project",
            target_slug="about-project",
            key="empty_step4",
        )
        render_step_footer("how-big-how-long")
        return

    pid = active.get("id", "default")
    is_dark = get_theme_mode() == "dark"
    curr_mode = active.get("cocomo_mode", "organic")
    curr_kloc = float(active.get("kloc", 25.0))
    modes = ["organic", "semi-detached", "embedded"]
    seed_widget_value(f"cocomo_kloc_{pid}", curr_kloc, (pid, curr_kloc))

    # 2 visible inputs (<= 5 cap)
    c1, c2 = st.columns(2)
    with c1:
        input_kloc = st.number_input(
            "Estimated code size (thousand lines of code)",
            min_value=0.5,
            max_value=2000.0,
            value=None,
            step=1.0,
            placeholder="Enter code size, e.g. 24",
            key=f"cocomo_kloc_{pid}",
            help="Rough total size in thousands of source lines (for example, 24 means 24,000 lines).",
        )
    with c2:
        selected_mode = st.selectbox(
            "System complexity level",
            options=modes,
            index=modes.index(curr_mode) if curr_mode in modes else 0,
            format_func=lambda x: COCOMO_PLAIN_LABELS.get(x, x.capitalize()),
            placeholder="Choose system complexity",
            key=f"cocomo_mode_{pid}",
        )

    saved_fp = active.get("fp_components") or {
        "EI": {"low": 10, "average": 15, "high": 5},
        "EO": {"low": 8, "average": 12, "high": 4},
        "EQ": {"low": 10, "average": 15, "high": 4},
        "ILF": {"low": 4, "average": 8, "high": 3},
        "EIF": {"low": 2, "average": 4, "high": 2},
    }
    saved_gsc = active.get("gsc_ratings") or [3] * 14
    langs = list(LANGUAGE_LOC_FACTORS.keys())
    pref_lang = active.get("preferred_language", "Python")
    if pref_lang not in langs:
        pref_lang = "Python"

    cosmic_key = f"cosmic_processes_{pid}"
    if cosmic_key not in st.session_state:
        st.session_state[cosmic_key] = get_default_cosmic_processes(active)

    pert_key = f"pert_tasks_{pid}"
    if pert_key not in st.session_state:
        st.session_state[pert_key] = get_default_pert_tasks(active)

    comp_inputs = dict(saved_fp)
    gsc_ratings = list(saved_gsc)
    target_lang = pref_lang
    prod_hours = float(st.session_state.get(f"cosmic_prod_{pid}", 12.0))

    with st.expander("More options"):
        if st.button("Save size and complexity", icon=":material/save:", type="secondary", key=f"save_cocomo_{pid}"):
            if input_kloc is None or selected_mode is None:
                st.error("Please enter your code size and system complexity before saving.")
            else:
                active["cocomo_mode"] = selected_mode
                active["kloc"] = float(input_kloc)
                if save_active_project(active, message="Saved sizing inputs."):
                    st.rerun()

        tab_fp, tab_cosmic, tab_pert = st.tabs([
            "Count features (Function Points)",
            "Count data moves (COSMIC)",
            "Break down tasks (PERT)",
        ])

        with tab_fp:
            st.caption("Count screens, reports, lookups, and stored data tables to estimate size before coding starts.")
            comp_inputs = {}
            for comp_key, weights in FP_COMPLEXITY_WEIGHTS.items():
                st.markdown(f"**{weights['name']}** (Weights: Low {weights['low']}, Average {weights['average']}, High {weights['high']})")
                cl, ca, ch = st.columns(3)
                with cl:
                    cnt_l = st.number_input(
                        f"{comp_key} low",
                        min_value=0,
                        value=int(saved_fp.get(comp_key, {}).get("low", 0)),
                        placeholder="e.g. 0",
                        key=f"fp_{pid}_{comp_key}_low",
                    )
                with ca:
                    cnt_a = st.number_input(
                        f"{comp_key} average",
                        min_value=0,
                        value=int(saved_fp.get(comp_key, {}).get("average", 0)),
                        placeholder="e.g. 0",
                        key=f"fp_{pid}_{comp_key}_avg",
                    )
                with ch:
                    cnt_h = st.number_input(
                        f"{comp_key} high",
                        min_value=0,
                        value=int(saved_fp.get(comp_key, {}).get("high", 0)),
                        placeholder="e.g. 0",
                        key=f"fp_{pid}_{comp_key}_high",
                    )
                comp_inputs[comp_key] = {
                    "low": int(cnt_l or 0),
                    "average": int(cnt_a or 0),
                    "high": int(cnt_h or 0),
                }

            st.markdown("**System technical adjustments (14 checks, 0 = none to 5 = heavy)**")
            gsc_cols = st.columns(2)
            gsc_ratings = []
            for idx, gsc_name in enumerate(GENERAL_SYSTEM_CHARACTERISTICS):
                col = gsc_cols[idx % 2]
                default_score = saved_gsc[idx] if idx < len(saved_gsc) else 3
                val = col.slider(
                    f"{idx+1}. {gsc_name}",
                    min_value=0,
                    max_value=5,
                    value=int(default_score),
                    help=f"Rate influence of {gsc_name.lower()} from 0 (none) to 5 (essential).",
                    key=f"gsc_{pid}_{idx}",
                )
                gsc_ratings.append(val)

            target_lang = st.selectbox(
                "Main programming language",
                options=langs,
                index=langs.index(pref_lang),
                placeholder="Choose main language",
                key=f"fp_lang_{pid}",
            )
            eff_lang = target_lang or pref_lang
            fp_preview = calculate_function_points(comp_inputs, gsc_ratings)
            fp_kloc_preview = fp_preview.kloc_by_language.get(eff_lang, 20.0)

            df_lang = pd.DataFrame([
                {
                    "Language": lang,
                    "Lines per FP": LANGUAGE_LOC_FACTORS[lang],
                    "Estimated thousand lines": round(kloc_val, 2),
                }
                for lang, kloc_val in fp_preview.kloc_by_language.items()
            ])
            st.dataframe(df_lang, width="stretch", hide_index=True)

            if st.button("Use feature-based size for project", icon=":material/check:", type="secondary", key=f"apply_fp_{pid}"):
                active["kloc"] = round(fp_kloc_preview, 2)
                active["fp_components"] = comp_inputs
                active["gsc_ratings"] = gsc_ratings
                if save_active_project(active, message=f"Updated size from feature points ({fp_kloc_preview:.2f} thousand lines)."):
                    st.rerun()

        with tab_cosmic:
            st.caption("Measures data entries, exits, reads, and writes across each user workflow.")
            prod_hours = st.slider(
                "Hours needed per data movement (CFP)",
                min_value=4.0,
                max_value=30.0,
                value=12.0,
                step=1.0,
                help="Typical hours to design, code, and test one COSMIC data movement.",
                key=f"cosmic_prod_{pid}",
            )
            cosmic_preview = calculate_cosmic_ffp(
                st.session_state[cosmic_key],
                productivity_hours_per_cfp=prod_hours,
                team_size=int(active.get("team_size", 5)),
            )
            df_cosmic = pd.DataFrame([p.to_dict() for p in cosmic_preview.processes]).rename(columns={
                "process_id": "ID",
                "name": "Workflow",
                "entries": "Inputs (E)",
                "exits": "Outputs (X)",
                "reads": "Reads (R)",
                "writes": "Saves (W)",
                "cfp": "Total points",
            })
            st.dataframe(df_cosmic, width="stretch", hide_index=True)
            with st.form(f"add_cosmic_form_{pid}"):
                cp_id = st.text_input("Workflow ID", value=f"P-{len(st.session_state[cosmic_key])+1:02d}", placeholder="e.g. P-01")
                cp_name = st.text_input("Workflow name", placeholder="e.g. Submit user order")
                ce1, ce2, ce3, ce4 = st.columns(4)
                with ce1:
                    val_e = st.number_input("Inputs", min_value=0, value=12, placeholder="e.g. 4")
                with ce2:
                    val_x = st.number_input("Outputs", min_value=0, value=10, placeholder="e.g. 3")
                with ce3:
                    val_r = st.number_input("Reads", min_value=0, value=8, placeholder="e.g. 2")
                with ce4:
                    val_w = st.number_input("Saves", min_value=0, value=6, placeholder="e.g. 1")
                if st.form_submit_button("Add workflow", icon=":material/add:", type="secondary"):
                    if not cp_name.strip() or val_e is None or val_x is None or val_r is None or val_w is None:
                        st.error("Please enter a workflow name and counts before adding it.")
                    else:
                        st.session_state[cosmic_key].append({
                            "process_id": cp_id.strip() or f"P-{len(st.session_state[cosmic_key])+1:02d}",
                            "name": cp_name.strip(),
                            "entries": int(val_e),
                            "exits": int(val_x),
                            "reads": int(val_r),
                            "writes": int(val_w),
                        })
                        st.rerun()

        with tab_pert:
            st.caption("Three-point task timing averages Best-case (O), Usual (M), and Worst-case (P) hours.")
            pert_preview = calculate_pert(st.session_state[pert_key])
            df_pert = pd.DataFrame([t.to_dict() for t in pert_preview.tasks]).rename(columns={
                "task_id": "Task ID",
                "name": "Task",
                "category": "Area",
                "optimistic": "Best (hrs)",
                "most_likely": "Usual (hrs)",
                "pessimistic": "Worst (hrs)",
                "expected": "Expected (hrs)",
                "standard_deviation": "Spread (SD)",
            })
            st.dataframe(
                df_pert[["Task ID", "Task", "Area", "Best (hrs)", "Usual (hrs)", "Worst (hrs)", "Expected (hrs)", "Spread (SD)"]],
                width="stretch",
                hide_index=True,
            )
            df_conf = pd.DataFrame([
                {"Confidence": "68%", "Low estimate (hours)": f"{pert_preview.confidence_68_range[0]:,.0f}", "High estimate (hours)": f"{pert_preview.confidence_68_range[1]:,.0f}"},
                {"Confidence": "90%", "Low estimate (hours)": f"{pert_preview.confidence_90_range[0]:,.0f}", "High estimate (hours)": f"{pert_preview.confidence_90_range[1]:,.0f}"},
                {"Confidence": "95%", "Low estimate (hours)": f"{pert_preview.confidence_95_range[0]:,.0f}", "High estimate (hours)": f"{pert_preview.confidence_95_range[1]:,.0f}"},
            ])
            st.dataframe(df_conf, width="stretch", hide_index=True)

            with st.form(f"add_pert_form_{pid}"):
                pt_id = st.text_input("Task ID", value=f"WBS-{len(st.session_state[pert_key])+1:02d}", placeholder="e.g. WBS-01")
                pt_name = st.text_input("Task description", placeholder="e.g. Design database and API routes")
                pt_cat = st.selectbox("Team area", ["Architecture", "Backend", "Frontend", "Security", "QA", "DevOps"], placeholder="Choose team area")
                co1, co2, co3 = st.columns(3)
                with co1:
                    po = st.number_input("Best-case hours", min_value=1.0, value=200.0, step=50.0, placeholder="e.g. 120")
                with co2:
                    pm = st.number_input("Usual hours", min_value=1.0, value=320.0, step=50.0, placeholder="e.g. 200")
                with co3:
                    pp = st.number_input("Worst-case hours", min_value=1.0, value=500.0, step=50.0, placeholder="e.g. 340")
                if st.form_submit_button("Add task", icon=":material/add:", type="secondary"):
                    if po is None or pm is None or pp is None:
                        st.error("Please enter best-case, usual, and worst-case hours before adding.")
                    elif po > pm or pm > pp:
                        st.error("Check the order of hours: Best-case <= Usual <= Worst-case.")
                    elif pt_name.strip() and pt_cat:
                        st.session_state[pert_key].append({
                            "task_id": pt_id.strip() or f"WBS-{len(st.session_state[pert_key])+1:02d}",
                            "name": pt_name.strip(),
                            "category": pt_cat,
                            "optimistic": float(po),
                            "most_likely": float(pm),
                            "pessimistic": float(pp),
                        })
                        st.rerun()
                    else:
                        st.error("Please type a task description and choose a team area before adding it.")

    if input_kloc is None or selected_mode is None:
        st.info("Enter your estimated code size and system complexity above to compute work and schedule estimates.")
        def _on_next_missing() -> bool:
            st.warning("Enter an estimated code size and system complexity before moving to Step 5.")
            return False
        render_step_footer("how-big-how-long", on_before_next=_on_next_missing)
        return

    cocomo_res = calculate_cocomo(float(input_kloc), selected_mode)

    # Final synchronized metrics
    eff_lang_final = target_lang or pref_lang
    fp_result = calculate_function_points(comp_inputs, gsc_ratings)
    target_kloc = fp_result.kloc_by_language.get(eff_lang_final, 20.0)
    fp_effort_pm = calculate_cocomo(max(0.5, target_kloc), selected_mode).effort_pm
    cosmic_res = calculate_cosmic_ffp(
        st.session_state[cosmic_key],
        productivity_hours_per_cfp=prod_hours,
        team_size=int(active.get("team_size", 5)),
    )
    pert_res = calculate_pert(st.session_state[pert_key])
    pert_pm = pert_res.total_expected / 160.0

    headline, detail, tone = summarize_effort_answer(cocomo_res, fp_effort_pm, cosmic_res, pert_pm)
    render_answer_card(
        slug="how-big-how-long",
        icon="clock",
        headline=headline,
        detail=detail,
        tone=tone,
        status_label="Effort estimated",
        kpi_int=int(round(cocomo_res.effort_pm)),
        kpi_suffix=" person-months",
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_card("Calendar schedule", f"{cocomo_res.duration_months:.1f} months", icon="clock")
    with m2:
        render_metric_card("Recommended team", f"{cocomo_res.avg_staff:.1f} people", icon="folder")
    with m3:
        render_metric_card("Feature count estimate", f"{fp_effort_pm:.1f} person-months", icon="award", delta=f"{fp_result.afp:.0f} adjusted FP")
    with m4:
        render_metric_card("Task breakdown estimate", f"{pert_pm:.1f} person-months", icon="file-check", delta=f"{pert_res.total_expected:,.0f} hours")

    kloc_range = [max(1.0, input_kloc * f) for f in [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]]
    comparison_records = []
    label_map = {"organic": "Simple", "semi-detached": "Medium", "embedded": "Strict"}
    for m in modes:
        for k in kloc_range:
            res = calculate_cocomo(k, m)
            comparison_records.append({
                "Size (thousand lines)": round(k, 1),
                "Complexity": label_map[m],
                "Work (person-months)": round(res.effort_pm, 1),
            })
    df_comp = pd.DataFrame(comparison_records)

    fig_cocomo = px.line(
        df_comp,
        x="Size (thousand lines)",
        y="Work (person-months)",
        color="Complexity",
        markers=True,
        title="How work grows as software gets bigger",
        color_discrete_sequence=[
            PALETTE["dark_primary"] if is_dark else PALETTE["teal_800"],
            PALETTE["dark_primary_hover"] if is_dark else PALETTE["teal_600"],
            PALETTE["teal_400"] if is_dark else PALETTE["teal_hover"],
        ],
    )
    render_plotly_chart(fig_cocomo, height=350)

    render_help_popover(
        explanation="Person-months combine team size and months into one total effort number.",
        bullets=[
            "20 person-months means 5 people working for 4 months, or 4 people working for 5 months.",
            "Comparing four independent formulas keeps your estimate grounded and realistic.",
            "Open More options above to inspect or adjust Feature Points, COSMIC flows, and PERT task hours.",
        ],
    )

    def _on_next() -> bool:
        if float(input_kloc) != float(curr_kloc) or selected_mode != curr_mode:
            active["cocomo_mode"] = selected_mode
            active["kloc"] = float(input_kloc)
            return save_active_project(active, message="Saved sizing inputs.")
        return True

    render_step_footer("how-big-how-long", on_before_next=_on_next)
