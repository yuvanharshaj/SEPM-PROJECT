"""ProcessCompass: Decision-support tool for software engineering management."""

import inspect
import logging
from typing import Callable
import streamlit as st

st.set_page_config(
    page_title="ProcessCompass",
    page_icon=":material/explore:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from security.limits import RateLimitExceededError, QuotaExceededError
from security.validation import ValidationError
from ui.components import init_app_state
from ui.project_setup import render_project_setup_page
from ui.model_advisor import render_model_advisor_page
from ui.agile_lab import render_agile_lab_page
from ui.effort_estimator import render_effort_estimator_page
from ui.risk_register import render_risk_register_page
from ui.business_case import render_business_case_page
from ui.quality_scorecard import render_quality_scorecard_page
from ui.report_view import render_report_page

logger = logging.getLogger("process_compass")


def _with_error_boundary(fn: Callable[[], None]) -> Callable[[], None]:
    """Wrap page renderer to ensure internal errors never expose stack traces or tokens."""
    def _wrapped() -> None:
        try:
            fn()
        except (ValidationError, RateLimitExceededError, QuotaExceededError, PermissionError) as exc:
            st.error(str(exc))
        except Exception as exc:
            # Log only exception class name cleanly; never log user text or workspace tokens
            logger.warning("Unhandled view exception: %s", type(exc).__name__)
            st.error("An unexpected error occurred while rendering this view. Please refresh or return to Setup.")
    _wrapped.__name__ = fn.__name__
    return _wrapped


def main():
    init_app_state()

    page_specs = [
        ("Setup", ":material/settings:", "setup", True, _with_error_boundary(render_project_setup_page)),
        ("Process", ":material/account_tree:", "process", False, _with_error_boundary(render_model_advisor_page)),
        ("Agile", ":material/bolt:", "agile", False, _with_error_boundary(render_agile_lab_page)),
        ("Estimate", ":material/calculate:", "estimate", False, _with_error_boundary(render_effort_estimator_page)),
        ("Risk", ":material/warning:", "risk", False, _with_error_boundary(render_risk_register_page)),
        ("Business", ":material/trending_up:", "business", False, _with_error_boundary(render_business_case_page)),
        ("Quality", ":material/verified:", "quality", False, _with_error_boundary(render_quality_scorecard_page)),
        ("Report", ":material/description:", "report", False, _with_error_boundary(render_report_page)),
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
