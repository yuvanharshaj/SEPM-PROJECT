"""ProcessCompass: Decision-support tool for software engineering management."""

import inspect
import streamlit as st

st.set_page_config(
    page_title="ProcessCompass",
    page_icon=":material/explore:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from ui.components import init_app_state
from ui.project_setup import render_project_setup_page
from ui.model_advisor import render_model_advisor_page
from ui.agile_lab import render_agile_lab_page
from ui.effort_estimator import render_effort_estimator_page
from ui.risk_register import render_risk_register_page
from ui.business_case import render_business_case_page
from ui.quality_scorecard import render_quality_scorecard_page
from ui.report_view import render_report_page


def main():
    init_app_state()

    page_specs = [
        ("Setup", ":material/settings:", "setup", True, render_project_setup_page),
        ("Process", ":material/account_tree:", "process", False, render_model_advisor_page),
        ("Agile", ":material/bolt:", "agile", False, render_agile_lab_page),
        ("Estimate", ":material/calculate:", "estimate", False, render_effort_estimator_page),
        ("Risk", ":material/warning:", "risk", False, render_risk_register_page),
        ("Business", ":material/trending_up:", "business", False, render_business_case_page),
        ("Quality", ":material/verified:", "quality", False, render_quality_scorecard_page),
        ("Report", ":material/description:", "report", False, render_report_page),
    ]

    nav_sig = inspect.signature(st.navigation)
    if "position" in nav_sig.parameters:
        pages = [
            st.Page(fn, title=title, icon=icon, url_path=None if is_default else url_path, default=is_default)
            for title, icon, url_path, is_default, fn in page_specs
        ]
        nav = st.navigation(pages, position="top")
        nav.run()
    else:
        titles = [title for title, _, _, _, _ in page_specs]
        selected = st.segmented_control(
            "Navigation",
            options=titles,
            default=titles[0],
            label_visibility="collapsed",
            key="top_nav_fallback",
        ) or titles[0]
        render_map = {title: fn for title, _, _, _, fn in page_specs}
        render_map[selected]()


if __name__ == "__main__":
    main()
