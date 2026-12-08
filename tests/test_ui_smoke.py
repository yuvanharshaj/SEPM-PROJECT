"""UI smoke tests executing Home and every step page across all 3 samples and empty workspace."""

import pytest
from streamlit.testing.v1 import AppTest
from db.database import DatabaseManager
from security.limits import reset_rate_limiter


@pytest.fixture(scope="module")
def sample_project_ids():
    reset_rate_limiter()
    db = DatabaseManager()
    projects = db.list_projects()
    return [p["id"] for p in projects]


ALL_PAGES = [
    "home",
    "setup",
    "advisor",
    "agile",
    "estimator",
    "risk",
    "business",
    "quality",
    "report",
]


def _run_page(p_name, project_id, academic_on=False):
    import streamlit as st
    from db.database import DatabaseManager
    from ui.home import render_home_page
    from ui.project_setup import render_project_setup_page
    from ui.model_advisor import render_model_advisor_page
    from ui.agile_lab import render_agile_lab_page
    from ui.effort_estimator import render_effort_estimator_page
    from ui.risk_register import render_risk_register_page
    from ui.business_case import render_business_case_page
    from ui.quality_scorecard import render_quality_scorecard_page
    from ui.report_view import render_report_page

    funcs = {
        "home": render_home_page,
        "setup": render_project_setup_page,
        "advisor": render_model_advisor_page,
        "agile": render_agile_lab_page,
        "estimator": render_effort_estimator_page,
        "risk": render_risk_register_page,
        "business": render_business_case_page,
        "quality": render_quality_scorecard_page,
        "report": render_report_page,
    }
    st.session_state.currency = "INR"
    st.session_state.show_academic_details = academic_on
    db = DatabaseManager()
    st.session_state._workspace_token = db.workspace_id
    st.session_state.db = db
    if project_id is None:
        # Simulate an empty workspace cleanly before render
        st.session_state.current_project_id = None
        st.session_state.current_project = None
        orig_list = db.list_projects
        db.list_projects = lambda *a, **kw: []  # type: ignore[assignment]
        funcs[p_name]()
        db.list_projects = orig_list  # type: ignore[assignment]
    else:
        st.session_state.current_project_id = project_id
        st.session_state.current_project = db.get_project_by_id(project_id)
        funcs[p_name]()


@pytest.mark.parametrize("page_name", ALL_PAGES)
def test_all_pages_smoke_with_samples(page_name, sample_project_ids):
    """Run every page with all 3 sample projects without exceptions."""
    for pid in sample_project_ids:
        at = AppTest.from_function(_run_page, args=(page_name, pid, False))
        at.run(timeout=15)
        assert not at.exception, f"Exception in {page_name} with project ID {pid}: {at.exception}"


@pytest.mark.parametrize("page_name", ALL_PAGES)
def test_all_pages_smoke_empty_workspace(page_name):
    """Run every page cleanly when no active project exists (empty state)."""
    at = AppTest.from_function(_run_page, args=(page_name, None, True))
    at.run(timeout=15)
    assert not at.exception, f"Exception in {page_name} with empty workspace: {at.exception}"
