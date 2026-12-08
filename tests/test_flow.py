"""Unit tests for guided step flow helpers, duotone icons, and plain-language answer generators."""

from core.advisor import evaluate_models
from core.agile import calculate_sprint_plan
from core.cocomo import calculate_cocomo
from core.cosmic import calculate_cosmic_ffp
from core.pert import calculate_pert
from core.risk import analyze_risk_register
from core.business_case import evaluate_business_case
from core.quality import evaluate_quality_scorecard
from sample_data.samples import SAMPLE_PROJECTS, get_default_cosmic_processes, get_default_pert_tasks
from ui.flow import (
    HOME_STEP,
    STEPS,
    get_step_by_slug,
    get_prev_next,
    summarize_project_answer,
    summarize_method_answer,
    summarize_sprint_answer,
    summarize_effort_answer,
    summarize_risk_answer,
    summarize_business_answer,
    summarize_quality_answer,
    summarize_report_answer,
)
from ui.icons import DUOTONE_ICONS, render_svg_icon, get_icon_tile_html


def test_step_order_and_plain_names():
    assert len(STEPS) == 8
    assert [s.step_num for s in STEPS] == list(range(1, 9))
    assert [s.plain_title for s in STEPS] == [
        "About your project",
        "Pick a method",
        "Work in sprints",
        "How big and how long?",
        "What could go wrong?",
        "Is it worth it?",
        "How good will it be?",
        "Get your report",
    ]
    assert HOME_STEP.plain_title == "Plan a software project in 7 easy steps"
    assert get_step_by_slug("unknown-slug") == HOME_STEP


def test_prev_next_navigation_targets():
    p_home, n_home = get_prev_next("home")
    assert p_home is None
    assert n_home.slug == "about-project"

    p1, n1 = get_prev_next("about-project")
    assert p1.slug == "home"
    assert n1.slug == "pick-method"

    for idx in range(1, len(STEPS) - 1):
        prev_s, next_s = get_prev_next(STEPS[idx].slug)
        assert prev_s.slug == STEPS[idx - 1].slug
        assert next_s.slug == STEPS[idx + 1].slug

    p8, n8 = get_prev_next("get-report")
    assert p8.slug == "how-good"
    assert n8 is None


def test_duotone_icon_set_and_aria():
    assert len(DUOTONE_ICONS) == 10
    decorative = render_svg_icon("compass")
    assert 'viewBox="0 0 24 24"' in decorative
    assert 'stroke-width="1.75"' in decorative
    assert 'aria-hidden="true"' in decorative

    meaningful = render_svg_icon("award", alt="Quality award")
    assert 'role="img"' in meaningful
    assert 'aria-label="Quality award"' in meaningful

    tile = get_icon_tile_html("folder", tile_size=44, icon_size=22)
    assert "pc-svg-tile" in tile


def test_plain_language_answer_generators():
    proj = SAMPLE_PROJECTS[0]

    h1, d1, t1 = summarize_project_answer(proj, currency="INR")
    assert "College ERP System" in h1 and "10 people" in d1 and t1 == "ok"

    adv = evaluate_models(proj)
    h2, d2, t2 = summarize_method_answer(adv)
    assert adv.top_model.model_name in h2 and "**" not in h2 and "**" not in d2 and t2 == "ok"

    sp = calculate_sprint_plan(600.0, 25.0, 2)
    h3, d3, t3 = summarize_sprint_answer(sp, 25.0)
    assert "24 sprints" in h3 and "48 weeks" in h3 and t3 == "ok"

    coc = calculate_cocomo(proj["kloc"], proj["cocomo_mode"])
    cos = calculate_cosmic_ffp(get_default_cosmic_processes(proj))
    pert = calculate_pert(get_default_pert_tasks(proj))
    h4, d4, t4 = summarize_effort_answer(coc, 114.0, cos, pert.total_expected / 160.0)
    assert "person-months" in h4 and "months" in d4 and t4 == "ok"

    risk_sum = analyze_risk_register(proj["risks"])
    h5, d5, _ = summarize_risk_answer(risk_sum, currency="INR")
    assert "Biggest worry" in h5 and "₹" in d5

    empty_risk = analyze_risk_register([])
    h5_e, _, t5_e = summarize_risk_answer(empty_risk, currency="INR")
    assert "No project risks" in h5_e and t5_e == "warn"

    bc_pos = evaluate_business_case(**proj["business_case"])
    h6, d6, t6 = summarize_business_case_str = summarize_business_answer(bc_pos, 10.0, currency="INR")
    assert "Yes, this project pays off" in h6 and "years" in d6 and t6 == "ok"

    bc_neg = evaluate_business_case(90000000.0, [100000.0] * 5, [50000.0] * 5, 10.0)
    h6_neg, _, t6_neg = summarize_business_answer(bc_neg, 10.0, currency="INR")
    assert "Careful" in h6_neg and t6_neg == "danger"

    qual = evaluate_quality_scorecard(proj["quality_scores"])
    h7, d7, _ = summarize_quality_answer(qual)
    assert "out of 5" in h7 and d7

    h8, d8, t8 = summarize_report_answer(proj, adv, coc, bc_pos, qual, currency="INR")
    assert "ready" in h8 and "person-months" in d8 and t8 == "ok"
