"""UI smoke tests executing Home and every step page across all 3 samples and empty workspace."""

import html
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


def _run_page(p_name, project_id, academic_on=False, blank_draft=False):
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
    st.session_state._blank_draft = blank_draft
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


@pytest.mark.parametrize("page_name", ALL_PAGES)
def test_all_inputs_have_placeholders_and_no_vtu(page_name, sample_project_ids):
    """Ensure every text/number/select input has a placeholder and UI avoids 'VTU'."""
    pid = sample_project_ids[0]
    at = AppTest.from_function(_run_page, args=(page_name, pid, True))
    at.run(timeout=15)
    assert not at.exception

    for w in at.text_input:
        assert str(w.proto.placeholder).strip(), f"{page_name} text_input '{w.label}' missing placeholder"
    for w in at.text_area:
        assert str(w.proto.placeholder).strip(), f"{page_name} text_area '{w.label}' missing placeholder"
    for w in at.number_input:
        assert str(w.proto.placeholder).strip(), f"{page_name} number_input '{w.label}' missing placeholder"
    for w in at.selectbox:
        assert str(w.proto.placeholder).strip(), f"{page_name} selectbox '{w.label}' missing placeholder"
    for w in at.multiselect:
        assert str(w.proto.placeholder).strip(), f"{page_name} multiselect '{w.label}' missing placeholder"

    visible_text = " ".join(
        str(getattr(el, "value", "") or getattr(el, "body", "") or "")
        for seq in (at.title, at.header, at.subheader, at.markdown, at.caption, at.info, at.warning, at.error)
        for el in seq
    )
    assert "vtu" not in visible_text.lower(), f"Found disallowed 'VTU' text on {page_name}"


def test_blank_new_project_and_cleared_fields_show_calm_messages(sample_project_ids):
    """Blank drafts and cleared numeric inputs show placeholders and friendly guidance without crashing."""
    pid = sample_project_ids[0]

    # Blank draft on Step 1
    at_blank = AppTest.from_function(_run_page, args=("setup", pid, False, True))
    at_blank.run(timeout=15)
    assert not at_blank.exception
    assert at_blank.text_input(key="setup_name_draft").value == ""
    assert at_blank.number_input(key="setup_team_draft").value is None
    assert at_blank.number_input(key="setup_dur_draft").value is None
    assert at_blank.number_input(key="setup_budget_draft").value is None
    assert at_blank.selectbox(key="setup_stab_draft").value is None
    assert len(at_blank.info) >= 1

    # Clearing required numbers on Step 1 (Setup), Step 3 (Agile), Step 4 (Effort), Step 6 (Business)
    for page_name, widget_key in [
        ("setup", f"setup_team_{pid}"),
        ("agile", f"sp_backlog_{pid}"),
        ("estimator", f"cocomo_kloc_{pid}"),
        ("business", f"bc_inv_{pid}"),
    ]:
        at = AppTest.from_function(_run_page, args=(page_name, pid, False))
        at.run(timeout=15)
        assert not at.exception
        at.number_input(key=widget_key).set_value(None).run(timeout=15)
        assert not at.exception, f"Clearing {widget_key} on {page_name} crashed: {at.exception}"
        assert len(at.info) >= 1, f"Clearing {widget_key} on {page_name} did not show friendly info message"


def test_business_and_report_consistent_npv_labels(sample_project_ids):
    """Step 6 and Step 8 use consistent 'Net value in today's money' and 'Expected net value after risk' labels."""
    pid = sample_project_ids[0]

    at_biz = AppTest.from_function(_run_page, args=("business", pid, False))
    at_biz.run(timeout=15)
    biz_metrics = {m.label for m in at_biz.metric}
    assert "Net value in today's money" in biz_metrics
    assert "Expected net value after risk" in biz_metrics

    at_rep = AppTest.from_function(_run_page, args=("report", pid, False))
    at_rep.run(timeout=15)
    rep_metrics = {m.label for m in at_rep.metric}
    rep_md = html.unescape(" ".join(m.value for m in at_rep.markdown))
    assert "Net value in today's money" in rep_metrics
    assert "Expected net value after risk" in rep_metrics
    assert "Net value in today's money" in rep_md
    assert "Expected net value after risk" in rep_md
