"""Guided workflow metadata, step ordering, plain-language labels, and answer summaries."""

from dataclasses import dataclass
from typing import Optional, Tuple, List, Dict, Any

from ui.format import format_currency


@dataclass(frozen=True)
class StepInfo:
    step_num: int
    slug: str
    url_path: Optional[str]
    plain_title: str
    short_label: str
    tech_title: str
    what_it_does: str
    module_chip: str
    formula_note: str
    icon: str
    material_icon: str


HOME_STEP = StepInfo(
    step_num=0,
    slug="home",
    url_path=None,
    plain_title="Plan a software project in 7 easy steps",
    short_label="Start here",
    tech_title="ProcessCompass Home",
    what_it_does=(
        "Answer a few simple questions about your idea to choose how to build it, "
        "estimate time and money, check risks, and download a clear report."
    ),
    module_chip="24CS51 · Modules 1–5 (CO1–CO5)",
    formula_note="Integrated software engineering decision-support workflow.",
    icon="compass",
    material_icon=":material/explore:",
)

STEPS: List[StepInfo] = [
    StepInfo(
        step_num=1,
        slug="about-project",
        url_path="about-project",
        plain_title="About your project",
        short_label="Project",
        tech_title="Setup",
        what_it_does="Tell us who is building the software, how long you have, and your budget.",
        module_chip="Module 3 · CO3",
        formula_note="Captures scope drivers: team size, schedule horizon, budget, requirement stability, and risk tolerance.",
        icon="folder",
        material_icon=":material/folder:",
    ),
    StepInfo(
        step_num=2,
        slug="pick-method",
        url_path="pick-method",
        plain_title="Pick a method",
        short_label="Method",
        tech_title="Process model advisor",
        what_it_does="See which way of building your project fits your team and how often plans might change.",
        module_chip="Module 1 · CO1",
        formula_note="Weighted multi-criteria match score (%) across Waterfall, Incremental, Spiral, Scrum, XP, and Unified Process.",
        icon="git-branch",
        material_icon=":material/account_tree:",
    ),
    StepInfo(
        step_num=3,
        slug="work-in-sprints",
        url_path="work-in-sprints",
        plain_title="Work in sprints",
        short_label="Sprints",
        tech_title="Agile lab",
        what_it_does="Break the work into short repeating cycles and see when you can finish.",
        module_chip="Module 2 · CO2",
        formula_note="Sprints Needed = ceil(Backlog Points / Velocity); Boehm vs. Beck Cost-of-Change progression.",
        icon="zap",
        material_icon=":material/bolt:",
    ),
    StepInfo(
        step_num=4,
        slug="how-big-how-long",
        url_path="how-big-how-long",
        plain_title="How big and how long?",
        short_label="Effort",
        tech_title="Effort estimate",
        what_it_does="Check how much work and time the whole project needs from start to launch.",
        module_chip="Modules 4 & 5 · CO4",
        formula_note="COCOMO: Effort = a·(KLOC)^b, T = c·(Effort)^d | FPA: AFP = UFP·(0.65 + 0.01·TDI) | COSMIC | PERT: E = (O + 4M + P)/6",
        icon="clock",
        material_icon=":material/schedule:",
    ),
    StepInfo(
        step_num=5,
        slug="what-could-go-wrong",
        url_path="what-could-go-wrong",
        plain_title="What could go wrong?",
        short_label="Risks",
        tech_title="Risk register",
        what_it_does="List possible surprises ahead of time, how likely they are, and how to handle them.",
        module_chip="Module 4 · CO4",
        formula_note="Risk Exposure RE = Probability (P) × Impact Cost (I), summed across ranked RMMM items.",
        icon="shield-alert",
        material_icon=":material/shield:",
    ),
    StepInfo(
        step_num=6,
        slug="is-it-worth-it",
        url_path="is-it-worth-it",
        plain_title="Is it worth it?",
        short_label="Value",
        tech_title="Business case",
        what_it_does="Compare what the project costs upfront with the money or value it brings back over five years.",
        module_chip="Module 3 · CO3",
        formula_note="NPV = -C0 + Sum((Bt - Ct) / (1 + r)^t); Expected NPV (EMV) = Sum(ps · NPVs); RADR = r + risk premium.",
        icon="trending-up",
        material_icon=":material/trending_up:",
    ),
    StepInfo(
        step_num=7,
        slug="how-good",
        url_path="how-good",
        plain_title="How good will it be?",
        short_label="Quality",
        tech_title="Quality scorecard",
        what_it_does="Rate how reliable, easy to use, and easy to maintain your finished software needs to be.",
        module_chip="Module 5 · CO5",
        formula_note="McCall Quality Index (MQI) = Mean(11 factors across Operation, Revision, Transition) in [1.0, 5.0].",
        icon="award",
        material_icon=":material/verified:",
    ),
    StepInfo(
        step_num=8,
        slug="get-report",
        url_path="get-report",
        plain_title="Get your report",
        short_label="Report",
        tech_title="Report",
        what_it_does="Review your full project plan in one place and download a PDF or spreadsheet copy.",
        module_chip="Modules 1–5 · CO1–CO5",
        formula_note="Consolidated decision-support synthesis exported to A4 PDF and sanitized CSV.",
        icon="file-check",
        material_icon=":material/description:",
    ),
]

STEP_BY_SLUG: Dict[str, StepInfo] = {"home": HOME_STEP, **{s.slug: s for s in STEPS}}
STEP_BY_NUM: Dict[int, StepInfo] = {s.step_num: s for s in STEPS}

SAMPLE_EXAMPLE_CARDS: Dict[str, Dict[str, str]] = {
    "College ERP System": {
        "icon": "folder",
        "blurb": "Campus portal for 15,000 students with fees, attendance, and grades.",
    },
    "Mobile Banking App": {
        "icon": "trending-up",
        "blurb": "Phone banking app with fast transfers, biometric login, and fraud checks.",
    },
    "Embedded IoT Medical Device": {
        "icon": "shield-alert",
        "blurb": "Safety-critical heart and vitals monitor with strict hardware timing.",
    },
}

STABILITY_PLAIN_LABELS = {
    "High": "Low changes — the plan is mostly fixed",
    "Medium": "Some changes — a few updates along the way",
    "Low": "Frequent changes — plans may shift often",
}

LEVEL_PLAIN_LABELS = {
    "High": "High (strong / frequent)",
    "Medium": "Medium (balanced)",
    "Low": "Low (minimal / rare)",
}

COCOMO_PLAIN_LABELS = {
    "organic": "Simple team software (small familiar project)",
    "semi-detached": "Medium business software (mixed team and rules)",
    "embedded": "Strict critical system (tight hardware or safety rules)",
}


def get_step_by_slug(slug: str) -> StepInfo:
    """Return StepInfo matching slug cleanly, defaulting to Home."""
    return STEP_BY_SLUG.get(slug, HOME_STEP)


def get_prev_next(slug: str) -> Tuple[Optional[StepInfo], Optional[StepInfo]]:
    """Return (previous_step, next_step) for bottom navigation buttons."""
    step = get_step_by_slug(slug)
    if step.step_num == 0:
        return None, STEP_BY_NUM[1]
    prev_step = HOME_STEP if step.step_num == 1 else STEP_BY_NUM.get(step.step_num - 1)
    next_step = STEP_BY_NUM.get(step.step_num + 1)
    return prev_step, next_step


def summarize_project_answer(project: Dict[str, Any], currency: str = "INR") -> Tuple[str, str, str]:
    """Generate plain-language headline, detail, and status tone for Step 1."""
    name = str(project.get("name", "Your project"))
    team = int(project.get("team_size", 0) or 0)
    dur = int(project.get("duration", 0) or 0)
    budget_str = format_currency(project.get("budget", 0.0), currency=currency, compact=True)
    stability = str(project.get("req_stability", "Medium"))
    change_phrase = {
        "High": "mostly fixed plans",
        "Medium": "moderate changes along the way",
        "Low": "frequent plan updates",
    }.get(stability, "balanced plans")
    headline = f"Ready to plan: {name}"
    detail = (
        f"You are planning for {team} people over {dur} months with a {budget_str} budget and {change_phrase}."
    )
    return headline, detail, "ok"


def summarize_method_answer(advisor_res: Any) -> Tuple[str, str, str]:
    """Generate plain-language recommendation answer for Step 2."""
    top = advisor_res.top_model
    reason_raw = top.justification.replace("**", "")
    # Short, approachable phrasing ahead of technical breakdown
    headline = f"Best method for your project: {top.model_name}"
    detail = (
        f"{top.model_name} is a {top.percentage:.0f}% match for your team and timeline. "
        f"{reason_raw}"
    )
    return headline, detail, "ok"


def summarize_sprint_answer(sprint_plan: Any, velocity: float) -> Tuple[str, str, str]:
    """Generate plain-language sprint timeline summary for Step 3."""
    sprints = sprint_plan.sprints_needed
    weeks = sprint_plan.total_weeks
    finish = sprint_plan.finish_date
    headline = f"Your plan fits into {sprints} sprints ({weeks} weeks)"
    detail = (
        f"Finishing about {velocity:.0f} points per sprint puts your release target around {finish}."
    )
    return headline, detail, "ok"


def summarize_effort_answer(
    cocomo_res: Any,
    fp_pm: float,
    cosmic_res: Any,
    pert_pm: float,
) -> Tuple[str, str, str]:
    """Generate plain-language effort & schedule answer for Step 4."""
    avg_pm = (cocomo_res.effort_pm + fp_pm + cosmic_res.total_effort_pm + pert_pm) / 4.0
    headline = f"Estimated work: about {cocomo_res.effort_pm:.1f} person-months"
    detail = (
        f"That is roughly {cocomo_res.duration_months:.1f} months with {cocomo_res.avg_staff:.1f} people working together. "
        f"Across all four counting methods, estimates average around {avg_pm:.1f} person-months."
    )
    return headline, detail, "ok"


def summarize_risk_answer(summary: Any, currency: str = "INR") -> Tuple[str, str, str]:
    """Generate plain-language risk headline, detail, and status tone for Step 5."""
    if not summary.ranked_risks:
        return (
            "No project risks listed yet",
            "Add any potential delays, technical hurdles, or cost surprises above so you can plan backups early.",
            "warn",
        )
    top = summary.ranked_risks[0]
    exp_str = format_currency(summary.total_exposure, currency=currency, compact=True)
    top_str = format_currency(top.exposure, currency=currency, compact=True)
    crit_count = sum(1 for r in summary.ranked_risks if r.severity_level == "Critical")
    tone = "danger" if crit_count > 0 else "warn"
    headline = f"Biggest worry: {top.description}"
    detail = (
        f"This item alone carries an expected risk cost of {top_str}. "
        f"Across all {summary.total_risks} listed items, total expected risk cost is {exp_str}."
    )
    return headline, detail, tone


def summarize_business_answer(biz_res: Any, discount_rate: float, currency: str = "INR") -> Tuple[str, str, str]:
    """Generate plain-language business case verdict for Step 6."""
    npv_str = format_currency(biz_res.npv, currency=currency, compact=True)
    pb_str = (
        f"in {biz_res.payback_period_years:.2f} years"
        if biz_res.payback_period_years is not None
        else "after the 5-year window"
    )
    if biz_res.is_financially_viable:
        headline = f"Yes, this project pays off ({npv_str} net value in today's money)"
        detail = (
            f"Using a {discount_rate:.1f}% yearly discount rate, the project earns back its upfront cost "
            f"{pb_str} with a {biz_res.roi_pct:.1f}% simple return."
        )
        return headline, detail, "ok"
    headline = f"Careful: costs outweigh returns right now ({npv_str} net value in today's money)"
    detail = (
        f"At a {discount_rate:.1f}% discount rate, expected five-year earnings fall short of costs "
        f"(payback {pb_str}). Check expenses or expected benefits under More options."
    )
    return headline, detail, "danger"


def summarize_quality_answer(qual_res: Any) -> Tuple[str, str, str]:
    """Generate plain-language quality verdict for Step 7."""
    idx = qual_res.overall_index
    pct = qual_res.overall_percentage
    if idx >= 4.0:
        headline = f"Strong quality target: {idx:.2f} out of 5 ({pct:.0f}%)"
        tone = "ok"
    elif idx >= 3.0:
        headline = f"Good baseline quality: {idx:.2f} out of 5 ({pct:.0f}%)"
        tone = "warn"
    else:
        headline = f"Quality needs attention: {idx:.2f} out of 5 ({pct:.0f}%)"
        tone = "danger"

    weak = getattr(qual_res, "areas_for_improvement", [])
    if weak:
        detail = f"Watch out for {', '.join(weak[:2])}, which scored lowest across your 11 quality checks."
    else:
        detail = "All 11 software quality areas meet or beat a healthy target baseline."
    return headline, detail, tone


def summarize_report_answer(
    project: Dict[str, Any],
    advisor_res: Any,
    cocomo_res: Any,
    biz_res: Any,
    qual_res: Any,
    currency: str = "INR",
    scenario_res: Any = None,
) -> Tuple[str, str, str]:
    """Generate plain-language final report executive synthesis for Step 8."""
    name = str(project.get("name", "Your project"))
    npv_str = format_currency(biz_res.npv, currency=currency, compact=True)
    headline = f"Your project plan for {name} is ready"
    value_part = f"Net value in today's money: {npv_str}. "
    if scenario_res is not None:
        exp_str = format_currency(scenario_res.expected_npv, currency=currency, compact=True)
        value_part += f"Expected net value after risk: {exp_str}. "
    detail = (
        f"Suggested way of working: {advisor_res.top_model.model_name}. "
        f"Estimated effort: {cocomo_res.effort_pm:.1f} person-months. "
        f"{value_part}"
        f"Quality target: {qual_res.overall_index:.2f} out of 5."
    )
    return headline, detail, "ok"
