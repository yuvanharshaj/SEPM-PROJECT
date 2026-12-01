"""Consolidated Project Report Generator (PDF & CSV).

Syllabus Reference:
    VTU 24CS51 Software Engineering & Project Management - Modules 1-5:
    Consolidated decision-support synthesis uniting Process Selection (M1),
    Agile Sprint Planning (M2), Project Evaluation & Business Case (M3),
    Effort Estimation (COCOMO, FPA, COSMIC, PERT) & Risk Management (M4),
    and McCall Software Quality Assurance (M5).
"""

import io
import csv
import html
import re
import pathlib
from datetime import datetime
from typing import Dict, Any, List

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from security.validation import sanitize_csv_cell

# Register Unicode TrueType fonts (DejaVu Sans) from Matplotlib if available
FONT_NAME = "Helvetica"
FONT_NAME_BOLD = "Helvetica-Bold"
RUPEE_CHAR = "Rs."

try:
    font_dir = pathlib.Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    reg_font_file = font_dir / "DejaVuSans.ttf"
    bold_font_file = font_dir / "DejaVuSans-Bold.ttf"
    if reg_font_file.exists() and bold_font_file.exists():
        pdfmetrics.registerFont(TTFont("DejaVuSans", str(reg_font_file)))
        pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(bold_font_file)))
        FONT_NAME = "DejaVuSans"
        FONT_NAME_BOLD = "DejaVuSans-Bold"
        RUPEE_CHAR = "₹"
except Exception:
    FONT_NAME = "Helvetica"
    FONT_NAME_BOLD = "Helvetica-Bold"
    RUPEE_CHAR = "Rs."


class _NumberedCanvas(canvas.Canvas):
    """Canvas tracking total page count for 'Page X of Y' footers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states: List[Dict[str, Any]] = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total_pages)
            super().showPage()
        super().save()

    def _draw_footer(self, page_count: int):
        self.saveState()
        self.setStrokeColor(colors.HexColor("#C7E9A5"))
        self.setLineWidth(0.6)
        self.line(20 * mm, 15 * mm, A4[0] - 20 * mm, 15 * mm)
        self.setFont(FONT_NAME, 8)
        self.setFillColor(colors.HexColor("#2E5D2C"))
        self.drawString(20 * mm, 10.5 * mm, "ProcessCompass - VTU 24CS51 Decision-Support Report")
        self.drawRightString(
            A4[0] - 20 * mm,
            10.5 * mm,
            f"Page {self._pageNumber} of {page_count}",
        )
        self.restoreState()


def _format_pdf_currency(val: float, currency: str = "INR", precision: int = 0) -> str:
    """Format currency values safely for PDF/CSV output using active font capabilities."""
    if val is None:
        return "N/A"
    try:
        fval = float(val)
    except (ValueError, TypeError):
        return str(val)

    is_neg = fval < 0
    an = abs(fval)

    if currency == "INR":
        sym = RUPEE_CHAR
        s = str(int(round(an)))
        if len(s) <= 3:
            grouped = s
        else:
            last3 = s[-3:]
            rest = s[:-3]
            groups = []
            while len(rest) > 2:
                groups.insert(0, rest[-2:])
                rest = rest[:-2]
            if rest:
                groups.insert(0, rest)
            grouped = ",".join(groups) + "," + last3
        formatted = f"{sym}{grouped}"
    elif currency == "EUR":
        formatted = f"€{an:,.{precision}f}"
    else:
        formatted = f"${an:,.{precision}f}"

    return f"-{formatted}" if is_neg else formatted


def _clean_markup(text: Any) -> str:
    """Escape XML entities and translate system Markdown bold spans into ReportLab <b> tags cleanly."""
    raw = str(text if text is not None else "")
    escaped = html.escape(raw, quote=False)
    converted = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    return converted.replace("**", "")


def _escape_user_text(text: Any) -> str:
    """Strictly escape user-controlled text for ReportLab without any markup interpretation."""
    return html.escape(str(text if text is not None else ""), quote=False)


def _p(text: Any, style: ParagraphStyle, user_input: bool = False) -> Paragraph:
    payload = _escape_user_text(text) if user_input else _clean_markup(text)
    return Paragraph(payload, style)


def _safe_csv_row(row: List[Any]) -> List[Any]:
    return [sanitize_csv_cell(cell) for cell in row]


def generate_consolidated_csv(report_data: Dict[str, Any], currency: str = "INR") -> str:
    """Generate a clean consolidated CSV representation with formula-injection neutralization."""
    output = io.StringIO()
    writer = csv.writer(output)

    def write_row(r: List[Any]) -> None:
        writer.writerow(_safe_csv_row(r))

    sym = "₹" if currency == "INR" else ("€" if currency == "EUR" else "$")

    # 1. Project Overview
    proj = report_data.get("project", {})
    write_row(["# ProcessCompass Project Evaluation Summary"])
    write_row(["Generated At", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    write_row(["Syllabus Mapping", "VTU 24CS51 Software Engineering & Project Management"])
    write_row(["Currency", f"{currency} ({sym})"])
    write_row([])
    write_row(["[1. PROJECT SETUP & CONSTRAINTS (VTU MODULE 3)]"])
    write_row(["Project Name", proj.get("name", "N/A")])
    write_row(["Description", proj.get("description", "N/A")])
    write_row(["Team Size (Persons)", proj.get("team_size", 0)])
    write_row(["Duration (Months)", proj.get("duration", 0)])
    write_row([f"Budget ({currency})", _format_pdf_currency(proj.get("budget", 0), currency=currency)])
    write_row(["Requirement Stability", proj.get("req_stability", "Medium")])
    write_row(["Customer Involvement", proj.get("customer_involvement", "Medium")])
    write_row(["Risk Level", proj.get("risk_level", "Medium")])
    write_row(["Need for Early Delivery", proj.get("early_delivery", "Medium")])
    write_row(["Team Experience", proj.get("team_experience", "Medium")])
    write_row([])

    # 2. Process Model Advisor
    advisor = report_data.get("advisor", {})
    write_row(["[2. PROCESS MODEL ADVISOR (VTU MODULE 1)]"])
    write_row(["Rank", "Model Name", "Score", "Percentage (%)", "Suitability"])
    for m in advisor.get("ranked_models", []):
        write_row([
            m.get("rank"),
            m.get("model_name"),
            m.get("score"),
            f"{m.get('percentage')}%",
            "Top Recommendation" if m.get("rank") == 1 else "Alternative",
        ])
    write_row([])

    # 3. Agile Lab
    agile = report_data.get("agile", {})
    write_row(["[3. AGILE LAB & SPRINT RELEASE PLAN (VTU MODULE 2)]"])
    write_row(["Backlog Story Points", agile.get("total_story_points", "N/A")])
    write_row(["Team Velocity (Points/Sprint)", agile.get("team_velocity", "N/A")])
    write_row(["Sprint Length (Weeks)", agile.get("sprint_length_weeks", "N/A")])
    write_row(["Sprints Needed", agile.get("sprints_needed", "N/A")])
    write_row(["Total Calendar Days", agile.get("total_calendar_days", "N/A")])
    write_row(["Projected Release Date", agile.get("finish_date", "N/A")])
    write_row([])

    # 4. Effort Estimation
    cocomo = report_data.get("cocomo", {})
    fp = report_data.get("fp", {})
    cosmic = report_data.get("cosmic", {})
    pert = report_data.get("pert", {})
    write_row(["[4. EFFORT ESTIMATION & SIZING (VTU MODULE 4 & 5)]"])
    write_row(["Metric", "Value"])
    write_row(["COCOMO Mode", cocomo.get("mode", "N/A")])
    write_row(["Estimated KLOC", cocomo.get("kloc", "N/A")])
    write_row(["COCOMO Effort (Person-Months)", cocomo.get("effort_pm", "N/A")])
    write_row(["Nominal Duration (Months)", cocomo.get("duration_months", "N/A")])
    write_row(["Average Staffing (Persons)", cocomo.get("avg_staff", "N/A")])
    write_row(["Unadjusted Function Points (UFP)", fp.get("ufp", "N/A")])
    write_row(["Adjusted Function Points (AFP)", fp.get("afp", "N/A")])
    if cosmic:
        write_row(["COSMIC Function Points (CFP)", cosmic.get("total_cfp", "N/A")])
        write_row(["COSMIC Effort (Hours)", cosmic.get("total_effort_hours", "N/A")])
        write_row(["COSMIC Effort (Person-Months)", cosmic.get("total_effort_pm", "N/A")])
    if pert:
        write_row(["PERT Expected Effort (Hours)", pert.get("total_expected", "N/A")])
        write_row(["PERT Combined Std Dev (Hours)", pert.get("combined_sd", "N/A")])
        write_row(["PERT 90% Range (Hours)", f"{pert.get('confidence_90_range', ('N/A', 'N/A'))}"])
    write_row([])

    # 5. Risk Register
    risks = report_data.get("risks", {})
    write_row(["[5. RISK REGISTER & RMMM PLAN (VTU MODULE 4)]"])
    write_row(["Total Risks", risks.get("total_risks", 0)])
    write_row([f"Total Risk Exposure ({sym})", _format_pdf_currency(risks.get("total_exposure", 0.0), currency=currency)])
    write_row(["Risk ID", "Category", "Description", "Probability", f"Impact Cost ({sym})", f"Exposure ({sym})", "Severity", "Mitigation"])
    for r in risks.get("ranked_risks", []):
        write_row([
            r.get("id"),
            r.get("category"),
            r.get("description"),
            r.get("probability"),
            _format_pdf_currency(r.get("impact_cost", 0), currency=currency),
            _format_pdf_currency(r.get("exposure", 0), currency=currency),
            r.get("severity_level"),
            r.get("mitigation"),
        ])
    write_row([])

    # 6. Business Case
    biz = report_data.get("business_case", {})
    scenario = report_data.get("scenario", {})
    radr = report_data.get("radr", {})
    write_row(["[6. BUSINESS CASE & ECONOMIC FEASIBILITY (VTU MODULE 3)]"])
    write_row(["Metric", "Value"])
    write_row([f"Initial Investment ({sym})", _format_pdf_currency(biz.get("initial_investment", 0), currency=currency)])
    write_row(["Discount Rate (%)", biz.get("discount_rate_pct", 0)])
    write_row([f"Net Present Value (NPV) ({sym})", _format_pdf_currency(biz.get("npv", 0), currency=currency)])
    write_row(["Simple ROI (%)", biz.get("roi_pct", 0)])
    write_row(["Payback Period (Years)", biz.get("payback_period_years", "N/A")])
    write_row(["Financial Viability", "VIABLE" if biz.get("is_financially_viable") else "UNVIABLE"])
    if scenario:
        write_row([f"Expected NPV (EMV) ({sym})", _format_pdf_currency(scenario.get("expected_npv", 0), currency=currency)])
        write_row(["Expected ROI (%)", scenario.get("expected_roi_pct", "N/A")])
        write_row([f"NPV Standard Deviation ({sym})", _format_pdf_currency(scenario.get("npv_standard_deviation", 0), currency=currency)])
    if radr:
        write_row(["RADR Adjusted Rate (%)", radr.get("adjusted_discount_rate_pct", "N/A")])
        write_row([f"Risk-Adjusted NPV ({sym})", _format_pdf_currency(radr.get("adjusted_npv", 0), currency=currency)])
    write_row([])

    # 7. Quality Scorecard
    quality = report_data.get("quality", {})
    write_row(["[7. MCCALL QUALITY SCORECARD (VTU MODULE 5)]"])
    write_row(["Overall McCall Quality Index", f"{quality.get('overall_index', 0)} / 5.0"])
    write_row(["Overall Compliance (%)", f"{quality.get('overall_percentage', 0)}%"])
    write_row(["Factor", "Category", "Rating (1-5)"])
    for cat_name, c_data in quality.get("categories", {}).items():
        factors_dict = c_data.get("factors", c_data.get("factor_scores", {}))
        for factor, score in factors_dict.items():
            write_row([factor, cat_name, score])

    return output.getvalue()


def generate_consolidated_pdf(report_data: Dict[str, Any], currency: str = "INR") -> bytes:
    """Generate a publication-grade A4 PDF planning report using ReportLab."""
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName=FONT_NAME_BOLD,
        fontSize=15.5,
        leading=20,
        textColor=colors.HexColor("#1B3B1A"),
        spaceAfter=2,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName=FONT_NAME,
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#2E5D2C"),
        spaceAfter=8,
    )
    h2_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName=FONT_NAME_BOLD,
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#2E5D2C"),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )
    cell_left = ParagraphStyle(
        "CellLeft",
        parent=styles["Normal"],
        fontName=FONT_NAME,
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#1B3B1A"),
        alignment=TA_LEFT,
    )
    cell_right = ParagraphStyle(
        "CellRight",
        parent=cell_left,
        alignment=TA_RIGHT,
    )
    cell_center = ParagraphStyle(
        "CellCenter",
        parent=cell_left,
        alignment=TA_CENTER,
    )
    cell_bold_left = ParagraphStyle(
        "CellBoldLeft",
        parent=cell_left,
        fontName=FONT_NAME_BOLD,
    )
    hdr_left = ParagraphStyle(
        "HdrLeft",
        parent=cell_left,
        fontName=FONT_NAME_BOLD,
        textColor=colors.HexColor("#F3FBE6"),
    )
    hdr_right = ParagraphStyle(
        "HdrRight",
        parent=hdr_left,
        alignment=TA_RIGHT,
    )
    hdr_center = ParagraphStyle(
        "HdrCenter",
        parent=hdr_left,
        alignment=TA_CENTER,
    )

    def _table_style(numeric_cols: List[int] | None = None) -> TableStyle:
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B3B1A")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3FBE6")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7E9A5")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]
        if numeric_cols:
            for col in numeric_cols:
                cmds.append(("ALIGN", (col, 0), (col, -1), "RIGHT"))
        return TableStyle(cmds)

    sym = RUPEE_CHAR if currency == "INR" else ("€" if currency == "EUR" else "$")
    elements = []

    # Single-line Document Title & Header
    elements.append(_p("ProcessCompass: Project Planning Report", title_style))
    elements.append(
        _p(
            f"VTU 24CS51 Software Engineering & Project Management  |  Author: YUVAN HARSHAJ  |  {datetime.now().strftime('%d %b %Y, %H:%M')}",
            subtitle_style,
        )
    )
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2E5D2C"), spaceAfter=8))

    proj = report_data.get("project", {})

    # 1. Project Specification (Usable A4 width = 480 pt)
    elements.append(_p("1. Project Specification & Scope Constraints (Module 3)", h2_style))
    proj_table_data = [
        [
            _p("Project Name", cell_bold_left),
            _p(proj.get("name", "N/A"), cell_left, user_input=True),
            _p("Allocated Budget", cell_bold_left),
            _p(_format_pdf_currency(proj.get("budget", 0), currency=currency), cell_right),
        ],
        [
            _p("Team Size", cell_bold_left),
            _p(f"{proj.get('team_size', 0)} Engineers", cell_right),
            _p("Target Duration", cell_bold_left),
            _p(f"{proj.get('duration', 0)} Months", cell_right),
        ],
        [
            _p("Requirement Stability", cell_bold_left),
            _p(proj.get("req_stability", "Medium"), cell_left, user_input=True),
            _p("Customer Involvement", cell_bold_left),
            _p(proj.get("customer_involvement", "Medium"), cell_left, user_input=True),
        ],
        [
            _p("Scope Summary", cell_bold_left),
            _p(proj.get("description", "N/A"), cell_left, user_input=True),
            _p("Risk / Delivery Need", cell_bold_left),
            _p(f"{proj.get('risk_level', 'Medium')} Risk / {proj.get('early_delivery', 'Medium')} Early", cell_left, user_input=True),
        ],
    ]
    t_proj = Table(proj_table_data, colWidths=[105, 135, 105, 135])
    t_proj.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F3FBE6")),
        ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#F3FBE6")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7E9A5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_proj)

    # 2. Process Model Advisor
    elements.append(_p("2. Process Model Recommendation (Module 1)", h2_style))
    advisor = report_data.get("advisor", {})
    ranked = advisor.get("ranked_models", [])
    model_rows = [[
        _p("Rank", hdr_center),
        _p("Lifecycle Model", hdr_left),
        _p("Match %", hdr_right),
        _p("Suitability Rationale", hdr_left),
    ]]
    for m in ranked[:4]:
        model_rows.append([
            _p(f"#{m.get('rank')}", cell_center),
            _p(m.get("model_name", ""), cell_bold_left),
            _p(f"{m.get('percentage', 0):.1f}%", cell_right),
            _p(m.get("justification", ""), cell_left),
        ])
    t_models = Table(model_rows, colWidths=[38, 102, 54, 286], repeatRows=1)
    t_models.setStyle(_table_style(numeric_cols=[2]))
    elements.append(t_models)

    # 3. Agile Lab & Sprint Schedule
    agile = report_data.get("agile", {})
    elements.append(_p("3. Agile Sprint Schedule (Module 2)", h2_style))
    agile_rows = [
        [_p("Metric", hdr_left), _p("Value", hdr_right), _p("Metric", hdr_left), _p("Value", hdr_right)],
        [
            _p("Backlog Story Points", cell_bold_left),
            _p(f"{agile.get('total_story_points', 0):.0f} pts", cell_right),
            _p("Sprints Required", cell_bold_left),
            _p(f"{agile.get('sprints_needed', 0)} sprints", cell_right),
        ],
        [
            _p("Team Velocity", cell_bold_left),
            _p(f"{agile.get('team_velocity', 0):.0f} pts/sprint", cell_right),
            _p("Planned Duration", cell_bold_left),
            _p(f"{agile.get('total_weeks', 0)} wks ({agile.get('finish_date', 'N/A')})", cell_right),
        ],
    ]
    t_agile = Table(agile_rows, colWidths=[125, 115, 125, 115], repeatRows=1)
    t_agile.setStyle(_table_style(numeric_cols=[1, 3]))
    elements.append(t_agile)

    # 4. Effort Estimation & Sizing
    elements.append(_p("4. Effort Estimation & Sizing Comparison (Module 4 & 5)", h2_style))
    cocomo = report_data.get("cocomo", {})
    fp = report_data.get("fp", {})
    cosmic = report_data.get("cosmic", {})
    pert = report_data.get("pert", {})
    fp_pm = cocomo.get("effort_pm", 0)  # fallback if precalculated fp_pm missing
    if "effort_pm" in fp:
        fp_pm = fp["effort_pm"]
    pert_hours = float(pert.get("total_expected", 0) or 0)
    pert_pm = pert_hours / 160.0

    est_rows = [
        [
            _p("Estimation Method", hdr_left),
            _p("Sizing Input", hdr_left),
            _p("Effort (Person-Months)", hdr_right),
            _p("Native Effort / Schedule", hdr_right),
        ],
        [
            _p("Basic COCOMO", cell_bold_left),
            _p(f"{str(cocomo.get('mode', 'N/A')).title()} ({cocomo.get('kloc', 0):.1f} KLOC)", cell_left),
            _p(f"{cocomo.get('effort_pm', 0):.1f} PM", cell_right),
            _p(f"{cocomo.get('duration_months', 0):.1f} mos / {cocomo.get('avg_staff', 0):.1f} staff", cell_right),
        ],
        [
            _p("Albrecht Function Points", cell_bold_left),
            _p(f"{fp.get('ufp', 0):.0f} UFP / {fp.get('afp', 0):.1f} AFP", cell_left),
            _p(f"{fp_pm:.1f} PM", cell_right),
            _p(f"{fp.get('afp', 0):.1f} AFP (VAF {fp.get('vaf', 1.0):.2f})", cell_right),
        ],
        [
            _p("COSMIC FFP (ISO 19761)", cell_bold_left),
            _p(f"{cosmic.get('total_cfp', 0)} CFP", cell_left),
            _p(f"{cosmic.get('total_effort_pm', 0):.1f} PM", cell_right),
            _p(f"{cosmic.get('total_effort_hours', 0):,.0f} hrs", cell_right),
        ],
        [
            _p("Bottom-Up PERT", cell_bold_left),
            _p(f"{pert.get('total_tasks', 0)} WBS tasks", cell_left),
            _p(f"{pert_pm:.1f} PM", cell_right),
            _p(f"{pert_hours:,.0f} hrs (90% CI)", cell_right),
        ],
    ]
    t_est = Table(est_rows, colWidths=[120, 130, 100, 130], repeatRows=1)
    t_est.setStyle(_table_style(numeric_cols=[2, 3]))
    elements.append(t_est)

    # 5. Risk Register
    elements.append(_p("5. Risk Register & RMMM Plan (Module 4)", h2_style))
    risks = report_data.get("risks", {})
    ranked_risks = risks.get("ranked_risks", [])
    risk_rows = [[
        _p("ID", hdr_center),
        _p("Category", hdr_left),
        _p("P", hdr_right),
        _p(f"Impact ({sym})", hdr_right),
        _p(f"Exposure ({sym})", hdr_right),
        _p("Mitigation Action", hdr_left),
    ]]
    for r in ranked_risks:
        risk_rows.append([
            _p(r.get("id", ""), cell_center, user_input=True),
            _p(r.get("category", ""), cell_left, user_input=True),
            _p(f"{r.get('probability', 0):.2f}", cell_right),
            _p(_format_pdf_currency(r.get("impact_cost", 0), currency=currency), cell_right),
            _p(_format_pdf_currency(r.get("exposure", 0), currency=currency), cell_right),
            _p(r.get("mitigation", ""), cell_left, user_input=True),
        ])
    if not ranked_risks:
        risk_rows.append([
            _p("-", cell_center),
            _p("No risks logged", cell_left),
            _p("-", cell_right),
            _p("-", cell_right),
            _p("-", cell_right),
            _p("None required", cell_left),
        ])
    t_risks = Table(risk_rows, colWidths=[34, 92, 32, 68, 68, 186], repeatRows=1)
    t_risks.setStyle(_table_style(numeric_cols=[2, 3, 4]))
    elements.append(t_risks)

    # 6. Business Case & Scenario Evaluation
    elements.append(_p("6. Business Case & Scenario Risk Evaluation (Module 3)", h2_style))
    biz = report_data.get("business_case", {})
    scenario = report_data.get("scenario", {})
    radr = report_data.get("radr", {})
    pb = biz.get("payback_period_years")
    pb_str = f"{pb:.2f} yrs" if pb is not None else "Unrecovered"
    biz_rows = [
        [_p("Metric", hdr_left), _p("Base Case", hdr_right), _p("Metric", hdr_left), _p("Risk-Adjusted", hdr_right)],
        [
            _p("Net Present Value (NPV)", cell_bold_left),
            _p(_format_pdf_currency(biz.get("npv", 0), currency=currency), cell_right),
            _p("Expected NPV (EMV)", cell_bold_left),
            _p(_format_pdf_currency(scenario.get("expected_npv", 0), currency=currency), cell_right),
        ],
        [
            _p("Simple ROI", cell_bold_left),
            _p(f"{biz.get('roi_pct', 0):.1f}%", cell_right),
            _p("NPV Std Deviation", cell_bold_left),
            _p(_format_pdf_currency(scenario.get("npv_standard_deviation", 0), currency=currency), cell_right),
        ],
        [
            _p("Payback Period", cell_bold_left),
            _p(pb_str, cell_right),
            _p(f"RADR ({radr.get('adjusted_discount_rate_pct', 0):.1f}%)", cell_bold_left),
            _p(_format_pdf_currency(radr.get("adjusted_npv", 0), currency=currency), cell_right),
        ],
    ]
    t_biz = Table(biz_rows, colWidths=[125, 115, 125, 115], repeatRows=1)
    t_biz.setStyle(_table_style(numeric_cols=[1, 3]))
    elements.append(t_biz)

    # 7. Quality Scorecard
    elements.append(_p("7. McCall's Software Quality Scorecard (Module 5)", h2_style))
    quality = report_data.get("quality", {})
    mqi_score = quality.get("overall_index", 0.0)
    mqi_pct = quality.get("overall_percentage", 0.0)
    cats = quality.get("categories", {})

    q_rows = [[
        _p("Quality Pillar", hdr_left),
        _p("Average (1-5)", hdr_right),
        _p("Compliance %", hdr_right),
        _p("Audit Status", hdr_left),
    ]]
    for c_name, c_info in cats.items():
        avg = float(c_info.get("average_score", 0))
        status_label = "Strong" if avg >= 4.0 else ("Adequate" if avg >= 3.0 else "Needs Improvement")
        q_rows.append([
            _p(c_name, cell_left),
            _p(f"{avg:.2f} / 5.0", cell_right),
            _p(f"{c_info.get('percentage', 0):.1f}%", cell_right),
            _p(status_label, cell_left),
        ])
    q_rows.append([
        _p("Overall McCall Quality Index", cell_bold_left),
        _p(f"{mqi_score:.2f} / 5.0", cell_right),
        _p(f"{mqi_pct:.1f}%", cell_right),
        _p(quality.get("sqa_verdict", "N/A"), cell_left),
    ])

    t_qual = Table(q_rows, colWidths=[142, 80, 86, 172], repeatRows=1)
    q_style = _table_style(numeric_cols=[1, 2])
    q_style.add("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#C7E9A5"))
    t_qual.setStyle(q_style)
    elements.append(t_qual)

    doc.build(elements, canvasmaker=_NumberedCanvas)
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()
