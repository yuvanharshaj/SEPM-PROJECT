"""Software effort and sizing estimation workbench."""

import streamlit as st
import pandas as pd
import plotly.express as px

from core.cocomo import calculate_cocomo, COCOMO_COEFFICIENTS
from core.function_points import (
    calculate_function_points,
    FP_COMPLEXITY_WEIGHTS,
    GENERAL_SYSTEM_CHARACTERISTICS,
    LANGUAGE_LOC_FACTORS,
)
from core.cosmic import calculate_cosmic_ffp
from core.pert import calculate_pert
from sample_data.samples import get_default_cosmic_processes, get_default_pert_tasks
from ui.components import render_page_header, render_metric_card, save_active_project
from ui.theme import render_plotly_chart, PALETTE, get_theme_mode
from db.database import DatabaseManager


def render_effort_estimator_page():
    render_page_header(
        title="Effort estimator",
        caption="Empirical and decomposition models: Basic COCOMO, Albrecht FPA, COSMIC FFP, and PERT.",
    )

    active = st.session_state.get("current_project")
    if not active:
        st.info("No active project loaded. Configure a project in Setup.")
        return

    db: DatabaseManager = st.session_state.db
    pid = active.get("id", "default")
    is_dark = get_theme_mode() == "dark"

    tab_cocomo, tab_fp, tab_cosmic, tab_pert = st.tabs([
        "COCOMO",
        "Function points",
        "COSMIC FFP",
        "PERT",
    ])

    # -------------------------------------------------------------
    # TAB 1: BASIC COCOMO
    # -------------------------------------------------------------
    with tab_cocomo:
        curr_mode = active.get("cocomo_mode", "organic")
        curr_kloc = float(active.get("kloc", 25.0))

        col_in1, col_in2 = st.columns(2)
        with col_in1:
            modes = ["organic", "semi-detached", "embedded"]
            selected_mode = st.selectbox(
                "Development mode",
                options=modes,
                index=modes.index(curr_mode) if curr_mode in modes else 0,
                format_func=lambda x: f"{x.capitalize()} mode: {COCOMO_COEFFICIENTS[x]['description']}",
                key=f"cocomo_mode_{pid}",
            )
        with col_in2:
            input_kloc = st.number_input(
                "Estimated size (KLOC)",
                min_value=0.5,
                max_value=2000.0,
                value=curr_kloc,
                step=1.0,
                key=f"cocomo_kloc_{pid}",
            )

        cocomo_res = calculate_cocomo(input_kloc, selected_mode)

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            render_metric_card("Estimated effort", f"{cocomo_res.effort_pm:.1f} PM ({cocomo_res.effort_pm * 160:,.0f} hrs)", icon="clock")
        with m2:
            render_metric_card("Schedule", f"{cocomo_res.duration_months:.1f} months", icon="calendar")
        with m3:
            render_metric_card("Average staff", f"{cocomo_res.avg_staff:.1f} staff", icon="users")
        with m4:
            render_metric_card("Productivity", f"{cocomo_res.productivity_loc_pm:.0f} LOC/PM", icon="cpu")

        st.markdown("## Sensitivity analysis")
        kloc_range = [max(1.0, input_kloc * f) for f in [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]]
        comparison_records = []
        for m in modes:
            for k in kloc_range:
                res = calculate_cocomo(k, m)
                comparison_records.append({
                    "KLOC": round(k, 1),
                    "Mode": m.capitalize(),
                    "Effort (PM)": round(res.effort_pm, 1),
                })
        df_comp = pd.DataFrame(comparison_records)

        fig_cocomo = px.line(
            df_comp,
            x="KLOC",
            y="Effort (PM)",
            color="Mode",
            markers=True,
            color_discrete_sequence=[
                PALETTE["green_400"] if is_dark else PALETTE["green_800"],
                PALETTE["green_600"],
                PALETTE["green_200"] if is_dark else PALETTE["green_400"],
            ],
        )
        render_plotly_chart(fig_cocomo, height=330)

        if st.button("Save COCOMO sizing to project", type="primary"):
            active["cocomo_mode"] = selected_mode
            active["kloc"] = float(input_kloc)
            if save_active_project(active):
                st.success("COCOMO parameters saved.")

    # -------------------------------------------------------------
    # TAB 2: FUNCTION POINTS (Albrecht FPA)
    # -------------------------------------------------------------
    with tab_fp:
        saved_fp = active.get("fp_components") or {
            "EI": {"low": 10, "average": 15, "high": 5},
            "EO": {"low": 8, "average": 12, "high": 4},
            "EQ": {"low": 10, "average": 15, "high": 4},
            "ILF": {"low": 4, "average": 8, "high": 3},
            "EIF": {"low": 2, "average": 4, "high": 2},
        }
        saved_gsc = active.get("gsc_ratings") or [3] * 14

        with st.expander("Information domain counts", expanded=True):
            comp_inputs = {}
            for comp_key, weights in FP_COMPLEXITY_WEIGHTS.items():
                st.markdown(f"**{weights['name']}** (Low={weights['low']}, Avg={weights['average']}, High={weights['high']})")
                c_low, c_avg, c_high = st.columns(3)
                with c_low:
                    cnt_low = st.number_input(f"{comp_key} low", min_value=0, value=int(saved_fp.get(comp_key, {}).get("low", 0)), key=f"fp_{pid}_{comp_key}_low")
                with c_avg:
                    cnt_avg = st.number_input(f"{comp_key} avg", min_value=0, value=int(saved_fp.get(comp_key, {}).get("average", 0)), key=f"fp_{pid}_{comp_key}_avg")
                with c_high:
                    cnt_high = st.number_input(f"{comp_key} high", min_value=0, value=int(saved_fp.get(comp_key, {}).get("high", 0)), key=f"fp_{pid}_{comp_key}_high")
                comp_inputs[comp_key] = {"low": cnt_low, "average": cnt_avg, "high": cnt_high}

        with st.expander("General system characteristics (14 factors)"):
            gsc_cols = st.columns(2)
            gsc_ratings = []
            for idx, gsc_name in enumerate(GENERAL_SYSTEM_CHARACTERISTICS):
                col = gsc_cols[idx % 2]
                default_score = saved_gsc[idx] if idx < len(saved_gsc) else 3
                val = col.slider(f"{idx+1}. {gsc_name}", min_value=0, max_value=5, value=int(default_score), key=f"gsc_{pid}_{idx}")
                gsc_ratings.append(val)

        fp_result = calculate_function_points(comp_inputs, gsc_ratings)
        langs = list(LANGUAGE_LOC_FACTORS.keys())
        pref_lang = active.get("preferred_language", "Python")
        if pref_lang not in langs:
            pref_lang = "Python"
        target_lang = st.selectbox("Target language for effort translation", options=langs, index=langs.index(pref_lang), key=f"fp_lang_{pid}")
        target_kloc = fp_result.kloc_by_language.get(target_lang, 20.0)
        fp_effort_pm = calculate_cocomo(max(0.5, target_kloc), active.get("cocomo_mode", "semi-detached")).effort_pm

        f1, f2, f3, f4 = st.columns(4)
        with f1:
            render_metric_card("Estimated effort", f"{fp_effort_pm:.1f} PM ({fp_result.afp:.0f} AFP)", icon="clock")
        with f2:
            render_metric_card("Unadjusted FP", f"{fp_result.ufp:.0f} UFP", icon="layers")
        with f3:
            render_metric_card("Total influence", f"{fp_result.tdi} / 70", icon="sliders")
        with f4:
            render_metric_card("VAF multiplier", f"{fp_result.vaf:.2f}", icon="percent")

        st.markdown("## Language conversion factors")
        df_lang = pd.DataFrame([
            {
                "Language": lang,
                "LOC / FP": factor,
                "Equivalent KLOC": round(kloc_val, 2),
                "Source lines": f"{kloc_val * 1000:,.0f}",
            }
            for lang, kloc_val in fp_result.kloc_by_language.items()
            for factor in [LANGUAGE_LOC_FACTORS[lang]]
        ])
        st.dataframe(df_lang, width="stretch", hide_index=True)

        if st.button("Apply FP sizing to project"):
            active["kloc"] = round(target_kloc, 2)
            active["fp_components"] = comp_inputs
            active["gsc_ratings"] = gsc_ratings
            if save_active_project(active):
                st.success(f"Updated project size to {target_kloc:.2f} KLOC.")
                st.rerun()

    # -------------------------------------------------------------
    # TAB 3: COSMIC FULL FUNCTION POINTS
    # -------------------------------------------------------------
    with tab_cosmic:
        st.caption("COSMIC FFP (ISO/IEC 19761) sizes functional processes across Entries (E), Exits (X), Reads (R), and Writes (W).")
        cosmic_key = f"cosmic_processes_{pid}"
        if cosmic_key not in st.session_state:
            st.session_state[cosmic_key] = get_default_cosmic_processes(active)

        col_c_cfg1, col_c_cfg2 = st.columns(2)
        with col_c_cfg1:
            prod_hours = st.slider("Productivity (hours / CFP)", min_value=4.0, max_value=30.0, value=12.0, step=1.0, key=f"cosmic_prod_{pid}")
        with col_c_cfg2:
            team_sz = int(active.get("team_size", 5))
            st.write(f"Active team size: **{team_sz} staff**")

        cosmic_res = calculate_cosmic_ffp(
            st.session_state[cosmic_key],
            productivity_hours_per_cfp=prod_hours,
            team_size=team_sz,
        )

        cm1, cm2, cm3, cm4 = st.columns(4)
        with cm1:
            render_metric_card("Estimated effort", f"{cosmic_res.total_effort_pm:.1f} PM ({cosmic_res.total_effort_hours:,.0f} hrs)", icon="clock")
        with cm2:
            render_metric_card("Total size", f"{cosmic_res.total_cfp} CFP", icon="layers")
        with cm3:
            render_metric_card("Schedule", f"{cosmic_res.estimated_duration_months:.1f} months", icon="calendar")
        with cm4:
            render_metric_card("Functional processes", f"{len(cosmic_res.processes)}", icon="cpu")

        st.markdown("## Functional processes")
        df_cosmic = pd.DataFrame([p.to_dict() for p in cosmic_res.processes]).rename(columns={
            "process_id": "ID",
            "name": "Process name",
            "entries": "Entries (E)",
            "exits": "Exits (X)",
            "reads": "Reads (R)",
            "writes": "Writes (W)",
            "cfp": "Total CFP",
        })
        st.dataframe(df_cosmic, width="stretch", hide_index=True)

        with st.expander("Add functional process"):
            with st.form(f"add_cosmic_form_{pid}"):
                cp_id = st.text_input("Process ID", value=f"P-{len(st.session_state[cosmic_key])+1:02d}")
                cp_name = st.text_input("Process name")
                ce1, ce2, ce3, ce4 = st.columns(4)
                with ce1:
                    val_e = st.number_input("Entries", min_value=0, value=12)
                with ce2:
                    val_x = st.number_input("Exits", min_value=0, value=10)
                with ce3:
                    val_r = st.number_input("Reads", min_value=0, value=8)
                with ce4:
                    val_w = st.number_input("Writes", min_value=0, value=6)

                if st.form_submit_button("Add process"):
                    if cp_name.strip():
                        st.session_state[cosmic_key].append({
                            "process_id": cp_id.strip(),
                            "name": cp_name.strip(),
                            "entries": int(val_e),
                            "exits": int(val_x),
                            "reads": int(val_r),
                            "writes": int(val_w),
                        })
                        st.rerun()

    # -------------------------------------------------------------
    # TAB 4: BOTTOM-UP / THREE-POINT (PERT)
    # -------------------------------------------------------------
    with tab_pert:
        st.caption("PERT computes expected effort E = (O + 4M + P) / 6 and combined variance across decomposed WBS tasks.")
        pert_key = f"pert_tasks_{pid}"
        if pert_key not in st.session_state:
            st.session_state[pert_key] = get_default_pert_tasks(active)

        pert_res = calculate_pert(st.session_state[pert_key])
        pert_pm = pert_res.total_expected / 160.0

        p1, p2, p3, p4 = st.columns(4)
        with p1:
            render_metric_card("Expected effort", f"{pert_pm:.1f} PM ({pert_res.total_expected:,.0f} hrs)", icon="clock")
        with p2:
            render_metric_card("Standard deviation", f"±{pert_res.combined_sd:,.0f} hrs", icon="activity")
        with p3:
            render_metric_card("90% confidence", f"{pert_res.confidence_90_range[0]:,.0f}–{pert_res.confidence_90_range[1]:,.0f} hrs", icon="shield")
        with p4:
            render_metric_card("WBS tasks", f"{pert_res.total_tasks} tasks", icon="layers")

        st.markdown("## Decomposed WBS tasks")
        df_pert = pd.DataFrame([t.to_dict() for t in pert_res.tasks]).rename(columns={
            "task_id": "WBS ID",
            "name": "Task name",
            "category": "Category",
            "optimistic": "Optimistic (O)",
            "most_likely": "Likely (M)",
            "pessimistic": "Pessimistic (P)",
            "expected": "Expected (E)",
            "standard_deviation": "SD",
        })
        st.dataframe(df_pert[["WBS ID", "Task name", "Category", "Optimistic (O)", "Likely (M)", "Pessimistic (P)", "Expected (E)", "SD"]], width="stretch", hide_index=True)

        with st.expander("Confidence intervals"):
            df_conf = pd.DataFrame([
                {"Level": "68% (±1.00σ)", "Lower (hours)": f"{pert_res.confidence_68_range[0]:,.1f}", "Upper (hours)": f"{pert_res.confidence_68_range[1]:,.1f}"},
                {"Level": "90% (±1.645σ)", "Lower (hours)": f"{pert_res.confidence_90_range[0]:,.1f}", "Upper (hours)": f"{pert_res.confidence_90_range[1]:,.1f}"},
                {"Level": "95% (±1.96σ)", "Lower (hours)": f"{pert_res.confidence_95_range[0]:,.1f}", "Upper (hours)": f"{pert_res.confidence_95_range[1]:,.1f}"},
            ])
            st.dataframe(df_conf, width="stretch", hide_index=True)

        with st.expander("Add WBS task"):
            with st.form(f"add_pert_form_{pid}"):
                pt_id = st.text_input("Task ID", value=f"WBS-{len(st.session_state[pert_key])+1:02d}")
                pt_name = st.text_input("Task name")
                pt_cat = st.selectbox("Category", ["Architecture", "Backend", "Frontend", "Security", "QA", "DevOps"])
                co1, co2, co3 = st.columns(3)
                with co1:
                    po = st.number_input("Optimistic hours", min_value=1.0, value=200.0, step=50.0)
                with co2:
                    pm = st.number_input("Likely hours", min_value=1.0, value=320.0, step=50.0)
                with co3:
                    pp = st.number_input("Pessimistic hours", min_value=1.0, value=500.0, step=50.0)

                if st.form_submit_button("Add task"):
                    if po > pm or pm > pp:
                        st.error("Estimates must satisfy: Optimistic <= Likely <= Pessimistic")
                    elif pt_name.strip():
                        st.session_state[pert_key].append({
                            "task_id": pt_id.strip(),
                            "name": pt_name.strip(),
                            "category": pt_cat,
                            "optimistic": float(po),
                            "most_likely": float(pm),
                            "pessimistic": float(pp),
                        })
                        st.rerun()
