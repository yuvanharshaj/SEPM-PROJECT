"""Sample Project Data Definitions and Derived Estimation Defaults.

Preloaded benchmark projects illustrating diverse software engineering profiles:
1. College ERP System (Semi-detached, medium stability/risk, high customer involvement)
2. Mobile Banking App (Semi-detached, low stability, high risk, early delivery)
3. Embedded IoT Medical Device (Embedded, high stability, high risk, low customer involvement)
"""

from typing import Dict, Any, List


SAMPLE_PROJECTS: List[Dict[str, Any]] = [
    {
        "name": "College ERP System",
        "description": (
            "Integrated campus management platform handling admissions, course registration, "
            "fee payments, attendance tracking, and semester exam grading for 15,000 students."
        ),
        "team_size": 10,
        "duration": 11,
        "budget": 7900000.0,
        "req_stability": "Medium",
        "customer_involvement": "High",
        "risk_level": "Medium",
        "early_delivery": "Medium",
        "team_experience": "Medium",
        "cocomo_mode": "semi-detached",
        "kloc": 24.0,
        "preferred_language": "Java",
        "fp_components": {
            "EI": {"low": 8, "average": 14, "high": 4},
            "EO": {"low": 6, "average": 10, "high": 4},
            "EQ": {"low": 10, "average": 12, "high": 4},
            "ILF": {"low": 3, "average": 5, "high": 2},
            "EIF": {"low": 2, "average": 3, "high": 1},
        },
        "gsc_ratings": [3, 3, 3, 3, 3, 4, 3, 4, 3, 3, 2, 3, 3, 2],
        "cosmic_processes": [
            {"process_id": "P-01", "name": "Student Admissions & Counseling", "entries": 68, "exits": 54, "reads": 48, "writes": 42},
            {"process_id": "P-02", "name": "Course Registration & Timetable", "entries": 56, "exits": 48, "reads": 52, "writes": 38},
            {"process_id": "P-03", "name": "Online Fee Ledger & Receipts", "entries": 62, "exits": 58, "reads": 46, "writes": 44},
            {"process_id": "P-04", "name": "Attendance & Biometric Sync", "entries": 48, "exits": 36, "reads": 40, "writes": 34},
            {"process_id": "P-05", "name": "Semester Exam Grading & Marks", "entries": 72, "exits": 66, "reads": 64, "writes": 52},
            {"process_id": "P-06", "name": "Faculty Portal & Compliance Reports", "entries": 44, "exits": 68, "reads": 54, "writes": 26},
        ],
        "pert_tasks": [
            {"task_id": "WBS-01", "name": "Domain Modeling & Academic Schema", "category": "Architecture", "optimistic": 1400.0, "most_likely": 1800.0, "pessimistic": 2400.0},
            {"task_id": "WBS-02", "name": "Student & Faculty Portal UI", "category": "Frontend", "optimistic": 3200.0, "most_likely": 4000.0, "pessimistic": 5200.0},
            {"task_id": "WBS-03", "name": "Core Admissions, Grading & Fee APIs", "category": "Backend", "optimistic": 4800.0, "most_likely": 5800.0, "pessimistic": 7600.0},
            {"task_id": "WBS-04", "name": "RBAC, SSO & Payment Webhook Hardening", "category": "Security", "optimistic": 1500.0, "most_likely": 2100.0, "pessimistic": 2900.0},
            {"task_id": "WBS-05", "name": "Load Testing, UAT & Migration", "category": "QA", "optimistic": 2200.0, "most_likely": 2900.0, "pessimistic": 4000.0},
        ],
        "sprint_defaults": {"backlog_points": 600.0, "velocity": 25.0, "sprint_weeks": 2},
        "risks": [
            {
                "id": "R-01",
                "category": "Requirements & Scope",
                "description": "Mid-semester changes in autonomous grading and credit rules",
                "probability": 0.45,
                "impact_cost": 950000.0,
                "mitigation": "Establish an Academic Senate Change Control Board and isolate grading rules in versioned config tables.",
            },
            {
                "id": "R-02",
                "category": "Technical",
                "description": "Database connection pool exhaustion during simultaneous semester result releases",
                "probability": 0.40,
                "impact_cost": 1100000.0,
                "mitigation": "Deploy read replicas, CDN caching for published grade cards, and request queue throttling.",
            },
            {
                "id": "R-03",
                "category": "Operational & Human Resources",
                "description": "Legacy faculty resistance during transition from manual paper registers",
                "probability": 0.50,
                "impact_cost": 450000.0,
                "mitigation": "Run department-level workshops and support a 30-day parallel verification period.",
            },
            {
                "id": "R-04",
                "category": "Financial & Budget",
                "description": "Fee gateway reconciliation delays during peak admission deadlines",
                "probability": 0.35,
                "impact_cost": 720000.0,
                "mitigation": "Integrate dual fallback payment gateways with idempotent webhook handlers and nightly ledger audits.",
            },
        ],
        "business_case": {
            "initial_investment": 7900000.0,
            "annual_benefits": [2800000.0, 3800000.0, 4600000.0, 5200000.0, 5600000.0],
            "annual_costs": [650000.0, 750000.0, 850000.0, 900000.0, 950000.0],
            "discount_rate_pct": 10.0,
        },
        "quality_scores": {
            "Correctness": 4.2,
            "Reliability": 4.0,
            "Efficiency": 3.8,
            "Integrity": 4.5,
            "Usability": 4.1,
            "Maintainability": 4.0,
            "Flexibility": 3.9,
            "Testability": 3.7,
            "Portability": 3.4,
            "Reusability": 3.6,
            "Interoperability": 4.1,
        },
    },
    {
        "name": "Mobile Banking App",
        "description": (
            "Retail mobile banking application featuring biometric login, UPI/IMPS instant transfers, "
            "multi-currency wallets, savings analytics, and real-time fraud scoring."
        ),
        "team_size": 12,
        "duration": 13,
        "budget": 15200000.0,
        "req_stability": "Low",
        "customer_involvement": "High",
        "risk_level": "High",
        "early_delivery": "High",
        "team_experience": "High",
        "cocomo_mode": "semi-detached",
        "kloc": 34.0,
        "preferred_language": "TypeScript",
        "fp_components": {
            "EI": {"low": 10, "average": 16, "high": 8},
            "EO": {"low": 8, "average": 12, "high": 6},
            "EQ": {"low": 10, "average": 14, "high": 6},
            "ILF": {"low": 3, "average": 6, "high": 4},
            "EIF": {"low": 3, "average": 4, "high": 2},
        },
        "gsc_ratings": [5, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3, 3],
        "cosmic_processes": [
            {"process_id": "P-01", "name": "Biometric Auth & Device Binding", "entries": 88, "exits": 74, "reads": 72, "writes": 66},
            {"process_id": "P-02", "name": "UPI & IMPS Settlement Engine", "entries": 120, "exits": 108, "reads": 96, "writes": 92},
            {"process_id": "P-03", "name": "Multi-Currency Wallet & FX Quotes", "entries": 82, "exits": 78, "reads": 74, "writes": 54},
            {"process_id": "P-04", "name": "Real-Time Fraud Scoring & Alerts", "entries": 96, "exits": 84, "reads": 112, "writes": 70},
            {"process_id": "P-05", "name": "Wealth Dashboard & Statements", "entries": 68, "exits": 106, "reads": 98, "writes": 38},
            {"process_id": "P-06", "name": "KYC Onboarding & Compliance Audit", "entries": 86, "exits": 68, "reads": 64, "writes": 78},
        ],
        "pert_tasks": [
            {"task_id": "WBS-01", "name": "Zero-Trust Mobile & API Architecture", "category": "Architecture", "optimistic": 2200.0, "most_likely": 2800.0, "pessimistic": 3800.0},
            {"task_id": "WBS-02", "name": "React Native Biometric & Wallet Clients", "category": "Frontend", "optimistic": 5400.0, "most_likely": 6600.0, "pessimistic": 8600.0},
            {"task_id": "WBS-03", "name": "Payment Orchestration & Fraud Microservices", "category": "Backend", "optimistic": 6800.0, "most_likely": 8200.0, "pessimistic": 10800.0},
            {"task_id": "WBS-04", "name": "TLS Pinning, Keystore & Penetration Audits", "category": "Security", "optimistic": 2600.0, "most_likely": 3400.0, "pessimistic": 4600.0},
            {"task_id": "WBS-05", "name": "Automated Chaos, Load & Store Compliance QA", "category": "QA", "optimistic": 2800.0, "most_likely": 3600.0, "pessimistic": 4800.0},
        ],
        "sprint_defaults": {"backlog_points": 980.0, "velocity": 35.0, "sprint_weeks": 2},
        "risks": [
            {
                "id": "R-01",
                "category": "Security & Compliance",
                "description": "Mobile token leakage or session hijack vulnerability during biometric fallback",
                "probability": 0.25,
                "impact_cost": 2100000.0,
                "mitigation": "Enforce hardware-backed keystores, TLS certificate pinning, and automated SAST/DAST gates.",
            },
            {
                "id": "R-02",
                "category": "Requirements & Scope",
                "description": "Unscheduled central bank regulatory updates altering KYC and audit retention",
                "probability": 0.60,
                "impact_cost": 1500000.0,
                "mitigation": "Decouple compliance rules into feature-flagged microservices with versioned policy schemas.",
            },
            {
                "id": "R-03",
                "category": "Technical",
                "description": "Core banking gateway latency spikes causing instant settlement timeouts",
                "probability": 0.45,
                "impact_cost": 1750000.0,
                "mitigation": "Apply circuit breakers, asynchronous reconciliation queues, and automated reversal safeguards.",
            },
            {
                "id": "R-04",
                "category": "Project Management & Schedule",
                "description": "App Store and Play Store review holds delaying coordinated release windows",
                "probability": 0.50,
                "impact_cost": 900000.0,
                "mitigation": "Submit release candidates 3 weeks early and control rollouts via remote feature flags.",
            },
        ],
        "business_case": {
            "initial_investment": 15200000.0,
            "annual_benefits": [5500000.0, 7800000.0, 9600000.0, 11200000.0, 12500000.0],
            "annual_costs": [1800000.0, 2100000.0, 2400000.0, 2600000.0, 2800000.0],
            "discount_rate_pct": 12.0,
        },
        "quality_scores": {
            "Correctness": 4.9,
            "Reliability": 4.8,
            "Efficiency": 4.6,
            "Integrity": 5.0,
            "Usability": 4.8,
            "Maintainability": 4.2,
            "Flexibility": 4.5,
            "Testability": 4.4,
            "Portability": 4.7,
            "Reusability": 4.0,
            "Interoperability": 4.6,
        },
    },
    {
        "name": "Embedded IoT Medical Device",
        "description": (
            "Safety-critical wearable cardiac monitor on Cortex-M4 firmware capturing continuous ECG, "
            "SpO2, and arrhythmia telemetry over encrypted BLE and LTE-M."
        ),
        "team_size": 8,
        "duration": 15,
        "budget": 10600000.0,
        "req_stability": "High",
        "customer_involvement": "Low",
        "risk_level": "High",
        "early_delivery": "Low",
        "team_experience": "High",
        "cocomo_mode": "embedded",
        "kloc": 18.0,
        "preferred_language": "C",
        "fp_components": {
            "EI": {"low": 3, "average": 4, "high": 2},
            "EO": {"low": 2, "average": 3, "high": 2},
            "EQ": {"low": 2, "average": 2, "high": 1},
            "ILF": {"low": 1, "average": 1, "high": 1},
            "EIF": {"low": 1, "average": 1, "high": 0},
        },
        "gsc_ratings": [4, 2, 5, 4, 4, 1, 2, 4, 4, 3, 4, 4, 1, 2],
        "cosmic_processes": [
            {"process_id": "P-01", "name": "DMA Sensor Acquisition & Filtering", "entries": 96, "exits": 64, "reads": 58, "writes": 72},
            {"process_id": "P-02", "name": "Arrhythmia Detection State Machine", "entries": 84, "exits": 78, "reads": 88, "writes": 62},
            {"process_id": "P-03", "name": "BLE / LTE-M Telemetry Packetizer", "entries": 72, "exits": 94, "reads": 66, "writes": 58},
            {"process_id": "P-04", "name": "Flash Ring Buffer & Power Manager", "entries": 54, "exits": 48, "reads": 76, "writes": 84},
            {"process_id": "P-05", "name": "Watchdog Fault Trap & OTA Bootloader", "entries": 62, "exits": 56, "reads": 68, "writes": 64},
        ],
        "pert_tasks": [
            {"task_id": "WBS-01", "name": "IEC 62304 Safety Architecture & RMA Proof", "category": "Architecture", "optimistic": 2100.0, "most_likely": 2600.0, "pessimistic": 3400.0},
            {"task_id": "WBS-02", "name": "FreeRTOS Scheduler & Sensor Drivers", "category": "Backend", "optimistic": 4200.0, "most_likely": 5200.0, "pessimistic": 6800.0},
            {"task_id": "WBS-03", "name": "ECG Signal Processing & Alert Firmware", "category": "Backend", "optimistic": 3400.0, "most_likely": 4200.0, "pessimistic": 5600.0},
            {"task_id": "WBS-04", "name": "AES-CCM Telemetry & Bootloader Signing", "category": "Security", "optimistic": 1900.0, "most_likely": 2500.0, "pessimistic": 3300.0},
            {"task_id": "WBS-05", "name": "HIL Bench Verification & Audit Traceability", "category": "QA", "optimistic": 3200.0, "most_likely": 4100.0, "pessimistic": 5400.0},
        ],
        "sprint_defaults": {"backlog_points": 640.0, "velocity": 20.0, "sprint_weeks": 2},
        "risks": [
            {
                "id": "R-01",
                "category": "Technical",
                "description": "Real-time FreeRTOS deadline slip during high-frequency sensor interrupt bursts",
                "probability": 0.25,
                "impact_cost": 1500000.0,
                "mitigation": "Use hardware DMA buffers for ADC transfers, Rate Monotonic Analysis, and hardware watchdogs.",
            },
            {
                "id": "R-02",
                "category": "Security & Compliance",
                "description": "ISO 13485 and IEC 62304 traceability findings delaying clinical certification",
                "probability": 0.35,
                "impact_cost": 1300000.0,
                "mitigation": "Enforce MISRA C:2012 static checks and automated requirement-to-test traceability matrices.",
            },
            {
                "id": "R-03",
                "category": "Technical",
                "description": "Excessive radio current draw shortening wearable battery autonomy below 48 hours",
                "probability": 0.45,
                "impact_cost": 650000.0,
                "mitigation": "Batch telemetry packets and use deep-sleep STOP2 intervals between sampling windows.",
            },
            {
                "id": "R-04",
                "category": "Financial & Budget",
                "description": "Microcontroller silicon supply allocation delays extending PCB assembly",
                "probability": 0.40,
                "impact_cost": 950000.0,
                "mitigation": "Qualify pin-compatible alternate MCU footprints and pre-order safety stock for pilot runs.",
            },
        ],
        "business_case": {
            "initial_investment": 10600000.0,
            "annual_benefits": [3200000.0, 5200000.0, 6800000.0, 8200000.0, 9000000.0],
            "annual_costs": [900000.0, 1100000.0, 1200000.0, 1300000.0, 1400000.0],
            "discount_rate_pct": 8.0,
        },
        "quality_scores": {
            "Correctness": 5.0,
            "Reliability": 5.0,
            "Efficiency": 4.8,
            "Integrity": 4.9,
            "Usability": 3.7,
            "Maintainability": 3.5,
            "Flexibility": 2.8,
            "Testability": 4.7,
            "Portability": 2.5,
            "Reusability": 3.0,
            "Interoperability": 4.2,
        },
    },
]


def _match_sample(project: Dict[str, Any]) -> Dict[str, Any] | None:
    name = str(project.get("name", "")).strip()
    for s in SAMPLE_PROJECTS:
        if s["name"] == name:
            return s
    return None


def get_default_cosmic_processes(project: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Return sample COSMIC processes or scale synthetic modules cleanly to project effort."""
    matched = _match_sample(project)
    if matched and matched.get("cosmic_processes"):
        return [dict(item) for item in matched["cosmic_processes"]]

    team = max(1, int(project.get("team_size", 6)))
    dur = max(1, int(project.get("duration", 8)))
    target_pm = max(12.0, float(team * dur))
    target_cfp = max(120, int(round((target_pm * 160.0) / 12.0)))
    weights = [0.22, 0.28, 0.25, 0.25]
    names = [
        "Identity & Access Workflows",
        "Core Domain Transactions",
        "Integration & External Sync",
        "Reporting & Audit Exports",
    ]
    rows: List[Dict[str, Any]] = []
    for idx, (label, w) in enumerate(zip(names, weights), start=1):
        sub_cfp = max(12, int(round(target_cfp * w)))
        e = max(2, int(round(sub_cfp * 0.28)))
        x = max(2, int(round(sub_cfp * 0.26)))
        r = max(2, int(round(sub_cfp * 0.26)))
        w_cnt = max(2, sub_cfp - (e + x + r))
        rows.append({
            "process_id": f"P-{idx:02d}",
            "name": label,
            "entries": e,
            "exits": x,
            "reads": r,
            "writes": w_cnt,
        })
    return rows


def get_default_pert_tasks(project: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Return sample WBS PERT tasks or scale synthetic tasks cleanly to project effort."""
    matched = _match_sample(project)
    if matched and matched.get("pert_tasks"):
        return [dict(item) for item in matched["pert_tasks"]]

    team = max(1, int(project.get("team_size", 6)))
    dur = max(1, int(project.get("duration", 8)))
    target_hrs = max(800.0, float(team * dur * 160.0))
    specs = [
        ("Architecture & Specification", "Architecture", 0.14),
        ("Frontend Experience", "Frontend", 0.24),
        ("Core Services & Persistence", "Backend", 0.34),
        ("Security Hardening", "Security", 0.12),
        ("Verification & Release QA", "QA", 0.16),
    ]
    tasks: List[Dict[str, Any]] = []
    for idx, (label, cat, share) in enumerate(specs, start=1):
        m = round(target_hrs * share, 0)
        o = round(m * 0.78, 0)
        p = round(m * 1.32, 0)
        tasks.append({
            "task_id": f"WBS-{idx:02d}",
            "name": label,
            "category": cat,
            "optimistic": float(o),
            "most_likely": float(m),
            "pessimistic": float(p),
        })
    return tasks


def get_default_sprint_params(project: Dict[str, Any]) -> Dict[str, float | int]:
    """Return default sprint backlog/velocity aligned near project duration."""
    matched = _match_sample(project)
    if matched and matched.get("sprint_defaults"):
        return dict(matched["sprint_defaults"])

    team = max(1, int(project.get("team_size", 6)))
    dur_months = max(1, int(project.get("duration", 8)))
    sprint_weeks = 2
    sprints_target = max(4, int(round((dur_months * 4.33) / sprint_weeks)))
    velocity = max(15.0, float(round(team * 2.5)))
    backlog = float(round(sprints_target * velocity))
    return {"backlog_points": backlog, "velocity": velocity, "sprint_weeks": sprint_weeks}
