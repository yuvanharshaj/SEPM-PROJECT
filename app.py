"""ProcessCompass: Guided 7-step software project planning assistant."""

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
from ui.flow import HOME_STEP, STEPS
from ui.home import render_home_page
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
    """Wrap page renderer so internal errors never expose stack traces or workspace tokens."""
    def _wrapped() -> None:
        try:
            fn()
        except (ValidationError, RateLimitExceededError, QuotaExceededError, PermissionError) as exc:
            st.error(f"Could not complete that step: {exc} Please adjust the inputs and try again.")
        except Exception as exc:
            logger.warning("Unhandled view exception: %s", type(exc).__name__)
            st.error(
                "Something unexpected happened while loading this screen. "
                "Please refresh the page or return to Start here."
            )
    _wrapped.__name__ = fn.__name__
    return _wrapped


def main() -> None:
    init_app_state()

    renderers = {
        "home": render_home_page,
        "about-project": render_project_setup_page,
        "pick-method": render_model_advisor_page,
        "work-in-sprints": render_agile_lab_page,
        "how-big-how-long": render_effort_estimator_page,
        "what-could-go-wrong": render_risk_register_page,
        "is-it-worth-it": render_business_case_page,
        "how-good": render_quality_scorecard_page,
        "get-report": render_report_page,
    }

    all_steps = [HOME_STEP, *STEPS]
    nav_sig = inspect.signature(st.navigation)

    if "position" in nav_sig.parameters:
        pages = []
        page_map = {}
        for step in all_steps:
            fn = _with_error_boundary(renderers[step.slug])
            p_obj = st.Page(
                fn,
                title=step.plain_title,
                icon=step.material_icon,
                url_path=step.url_path,
                default=(step.slug == "home"),
            )
            pages.append(p_obj)
            page_map[step.slug] = p_obj

        st.session_state._page_map = page_map
        nav = st.navigation(pages, position="hidden")
        nav.run()
    else:
        target = st.session_state.get("_pending_slug", "home")
        _with_error_boundary(renderers.get(target, render_home_page))()


if __name__ == "__main__":
    main()
