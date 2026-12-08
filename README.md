<div align="center">

# ProcessCompass

### Decision-Support Tool for Software Process Model Selection, Sizing, Risk, Business Case, and Quality Management

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67.0-0F766E?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![pytest](https://img.shields.io/badge/pytest-Passing%20(86%2F86)-0D9488?style=flat&logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Curriculum](https://img.shields.io/badge/Curriculum-24CS51%20SEPM-0F766E.svg)](#24cs51-syllabus-mapping)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Private Workspaces & Security](#private-workspaces--security)
- [24CS51 Syllabus Mapping](#24cs51-syllabus-mapping)
- [System Architecture](#system-architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [How to Use (Step-by-Step Walkthrough)](#how-to-use-step-by-step-walkthrough)
- [Mathematical Formulas & Theoretical Models](#mathematical-formulas--theoretical-models)
- [Automated Test Suite](#automated-test-suite)
- [Visual Showcase & Screenshots](#visual-showcase--screenshots)
- [Assumptions & Limitations](#assumptions--limitations)
- [References](#references)
- [Author](#author)
- [License](#license)

---

## Overview

**ProcessCompass** is an end-to-end, decision-support software engineering management application built for the **5th Semester Computer Science & Engineering syllabus (24CS51: Software Engineering & Project Management)**.

Software project failures frequently originate from premature process model selection, unrealistic parametric effort estimation, unquantified risk exposures, or misaligned capital budgeting. **ProcessCompass** bridges classical software engineering literature with modern agile practices. Given high-level project parameters and environmental drivers, it automatically:
- Synthesizes lifecycle suitability across predictive, iterative, and agile models.
- Explores 7 agile frameworks, forecasts sprint release burndown, and analyzes Beck's cost-of-change dynamics.
- Computes empirical and decomposition estimates via **Boehm's COCOMO**, **Albrecht's FPA**, **COSMIC Full Function Points (ISO/IEC 19761)**, and **Bottom-Up Three-Point (PERT)** statistical modeling.
- Quantifies risk exposure ($RE = P \times I$) and visualizes 2D consequence projections.
- Forecasts discounted cash flows, Net Present Value (NPV), ROI, Payback, and conducts scenario risk evaluations (Expected NPV / EMV).
- Benchmarks quality posture across **McCall's 11-factor software quality model**.
- Compiles consolidated executive summaries downloadable in **PDF** and **CSV** formats.

The interface uses a guided **7-step workflow** (`st.navigation(position="hidden")` paired with an interactive numbered step bar) on a calm teal palette in light mode (`#F6F8F7` page, `#FFFFFF` cards, `#0F766E` accents) and dark-teal surfaces in dark mode (`#0D1719` page, `#132326` cards, `#2DD4BF` accents). Every step puts plain-language summary answers first, hides optional advanced controls under expandable sections (`More options`), supports a compact top-right **Settings** gear icon (switch projects, switch currency, or toggle **"Show academic details"** for 24CS51 Module/CO tags and formulas), provides calm placeholders and safe blank-field handling on every input, uses tabular numerals and INR (`₹`) / USD (`$`) / EUR (`€`) formatting, honors `prefers-reduced-motion`, and responds cleanly from `320px` mobile screens to `2560px` desktop monitors.

---

## Key Features

0. **Start here (`home`)**:
   - Friendly launch screen explaining the 7-step flow with **Start planning**, **Start a new blank project** (empty inputs displaying calm placeholders), and three clickable sample project cards (**College ERP System**, **Mobile Banking App**, **Embedded IoT Medical Device**).
1. **Step 1 — About your project (Setup)**:
   - Isolated SQLite workspaces (`?ws=`) and read-only shared sample templates (copy-on-edit).
   - Main inputs for project name, team size, duration, budget (`INR ₹`, `USD $`, `EUR €`), and plan stability; full driver options, custom project creation, and reset controls under `More options`.
2. **Step 2 — Pick a method (Process Model Advisor)**:
   - Weighted evaluation across **Waterfall, Incremental, Evolutionary/Spiral, Scrum, XP, and Unified Process (UP)** with plain-English recommendations and interactive rankings.
3. **Step 3 — Work in sprints (Agile Lab)**:
   - Sprint count and target release forecasting with an interactive burndown chart; 7 agile frameworks taxonomy and Boehm vs. Beck Cost-of-Change curves under `More options`.
4. **Step 4 — How big and how long? (Effort Estimate)**:
   - Parametric sizing with **Boehm's Basic COCOMO**, plus **Albrecht's FPA** (with language conversion), **COSMIC FFP (ISO/IEC 19761)**, and **Bottom-Up Three-Point (PERT)** inside `More options`.
5. **Step 5 — What could go wrong? (Risk Register)**:
   - Risk table capturing likelihood, financial cost, expected exposure ($RE = P \times I$), mitigation plans, interactive scatter plot, and consequence heatmap.
6. **Step 6 — Is it worth it? (Business Case)**:
   - 5-year discounted cash flows, Net Present Value (NPV), ROI, payback horizon, Scenario EMV, and Risk-Adjusted Discount Rate (RADR).
7. **Step 7 — How good will it be? (Quality Scorecard)**:
   - 11-factor McCall compliance sliders with an animated score ring gauge and polar radar comparison chart.
8. **Step 8 — Get your report (Consolidated Report)**:
   - Combined summary of steps 1 to 7 with one-click **PDF** (ReportLab + DejaVu Sans `₹`) and sanitized **CSV** downloads.

---

## Private Workspaces & Security

ProcessCompass runs without user accounts while keeping visitor projects isolated:

- **Private Workspace Links (`?ws=`)**: Visiting the app assigns a 192-bit URL-safe capability token in `?ws=`. Any edits or new projects saved in that session belong strictly to that workspace (`owner = ?`), enforced server-side in [`db/database.py`](db/database.py).
- **Copy-on-Edit Benchmarks**: The 3 preloaded sample projects live under a read-only shared template owner (`__template__`). Modifying a sample creates a private copy in the active workspace without affecting other visitors.
- **Abuse & Output Protections**: Server-side payload validation (`security/validation.py`), per-workspace rate limits (`30` writes/min, `10` exports/min) and quotas (`20` projects max, `200` risks/project, `30`-day idle cleanup in `security/limits.py`), HTML/PDF escaping, and CSV formula-injection neutralization (`'`).

Full threat model details, platform notes, and the 20-point security audit table are documented in [SECURITY.md](SECURITY.md).

---

## 24CS51 Syllabus Mapping

| App Page / Tab | 24CS51 Module | Syllabus Topic Covered | Course Outcome |
| :--- | :--- | :--- | :--- |
| **Setup** | **Module 3** | Project Context, Stakeholders, Objectives & Scope Constraints | **CO3** |
| **Process** | **Module 1** | Generic & Prescriptive Process Models (Waterfall, Incremental, Spiral), Unified Process (UP) | **CO1** |
| **Agile** | **Module 2** | Agility Principles, The Cost of Change, Extreme Programming (XP), Scrum, Kanban, ASD, DSDM, Crystal, FDD | **CO2** |
| **Estimate** | **Module 4 & 5** | Parametric Cost Estimation (COCOMO), Albrecht FPA, COSMIC FFP (ISO/IEC 19761), Bottom-Up Decomposition & Three-Point (PERT) Estimation | **CO4** |
| **Risk** | **Module 4** | Software Risks, Risk Table, Risk Projection, Risk Exposure ($RE = P \times I$), RMMM Plan | **CO4** |
| **Business** | **Module 3** | Project Evaluation, Cost-Benefit Analysis, Cash Flow Forecasting, NPV, ROI, Payback, Scenario Risk Evaluation (EMV), RADR | **CO3** |
| **Quality** | **Module 5** | Software Quality Concepts, McCall's Quality Factors (Operation, Revision, Transition), SQA Audit | **CO5** |
| **Report** | **Modules 1–5** | Decision-Support Synthesis, Technical Documentation, Executive Reporting | **CO1–CO5** |

---

## System Architecture

```mermaid
flowchart TD
    subgraph UI_Layer["Presentation Layer (Streamlit Top Navigation)"]
        Router["app.py<br/>(Top Navigation Router)"]
        P1["ui/project_setup.py<br/>(Setup)"]
        P2["ui/model_advisor.py<br/>(Process)"]
        P3["ui/agile_lab.py<br/>(Agile)"]
        P4["ui/effort_estimator.py<br/>(Estimate)"]
        P5["ui/risk_register.py<br/>(Risk)"]
        P6["ui/business_case.py<br/>(Business)"]
        P7["ui/quality_scorecard.py<br/>(Quality)"]
        P8["ui/report_view.py<br/>(Report)"]
        Router --> P1 & P2 & P3 & P4 & P5 & P6 & P7 & P8
    end

    subgraph Core_Layer["Pure Computation Layer (core/)"]
        C1["core/advisor.py<br/>(Weighted Scoring Engine)"]
        C2["core/agile.py<br/>(Sprint Planner & Cost-of-Change)"]
        C3["core/cocomo.py<br/>(Boehm Basic COCOMO Engine)"]
        C4["core/function_points.py<br/>(Albrecht FPA & Language Gears)"]
        C5["core/cosmic.py<br/>(COSMIC ISO 19761 FFP Engine)"]
        C6["core/pert.py<br/>(Three-Point PERT Engine)"]
        C7["core/risk.py<br/>(Risk Exposure & 2D Projection)"]
        C8["core/business_case.py<br/>(DCF, NPV, ROI, EMV & RADR)"]
        C9["core/quality.py<br/>(McCall 11-Factor Engine)"]
        C10["core/report.py<br/>(ReportLab PDF & CSV Generators)"]
    end

    subgraph Storage_Layer["Data & Persistence Layer"]
        DB[(SQLite 3 Database<br/>process_compass.db)]
        DBMgr["db/database.py<br/>(DatabaseManager CRUD)"]
        Samples["sample_data/samples.py<br/>(3 Reference Benchmarks)"]
        DBMgr --> DB
        Samples --> DBMgr
    end

    P1 & P2 & P3 & P4 & P5 & P6 & P7 & P8 --> DBMgr
    P2 --> C1
    P3 --> C2
    P4 --> C3 & C4 & C5 & C6
    P5 --> C7
    P6 --> C8
    P7 --> C9
    P8 --> C10
    C10 --> C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9
```

---

## Tech Stack

The technology stack is explicitly pinned to eliminate dependency drift:

- **Language**: Python 3.11 / 3.12 / 3.13
- **Web Application Framework**: `streamlit==1.67.0`
- **Image Processing**: `pillow==13.0.0`
- **Data Engineering**: `pandas==3.0.2`, `numpy==2.4.4`
- **Interactive Visualizations**: `plotly==7.1.0`, `matplotlib==3.10.8`
- **Document & PDF Generation**: `reportlab==4.4.4`
- **Automated Testing Suite**: `pytest==9.2.0`
- **Embedded Database**: SQLite 3 (native Python standard library)

---

## Project Structure

```text
SEPM-PROJECT/
├── .github/
│   ├── dependabot.yml             # Weekly automated pip and GitHub Actions security updates
│   └── workflows/
│       └── ci.yml                 # pytest, pip-audit, and Bandit CI security pipeline
├── .gitignore                     # Git ignore rules for Python, SQLite, secrets & environments
├── .streamlit/
│   └── config.toml                # Solid green light/dark themes, XSRF, CORS & client hardening
├── LICENSE                        # MIT License
├── README.md                      # Project overview and usage guide
├── SECURITY.md                    # Threat model, 20-point security audit table & disclosure policy
├── requirements.txt               # Pinned runtime dependencies
├── run.bat                        # Windows automated launcher
├── run.sh                         # Linux/macOS automated launcher
├── app.py                         # Application entrypoint with st.navigation(position="hidden") & error boundary
│
├── core/                          # Pure algorithmic computation engines (zero UI dependencies)
│   ├── __init__.py                # Package exports
│   ├── advisor.py                 # Multi-criteria lifecycle scoring & justifications
│   ├── agile.py                   # Agile frameworks taxonomy, sprint planner & cost-of-change
│   ├── cocomo.py                  # Boehm's Basic COCOMO formulas & empirical modes
│   ├── function_points.py         # Albrecht's FPA (UFP, TDI, VAF, AFP) & language gears
│   ├── cosmic.py                  # COSMIC Full Function Points (E, X, R, W) ISO/IEC 19761
│   ├── pert.py                    # Three-Point PERT statistical estimation & confidence ranges
│   ├── risk.py                    # Risk Table, Risk Exposure (P x I), and 2D matrix
│   ├── business_case.py           # Cash flows, NPV, ROI, Payback, Scenario EMV & RADR
│   ├── quality.py                 # McCall's 11 Quality Factors & SQA assessment
│   └── report.py                  # ReportLab A4 PDF & CSV export engines with formula/XSS escaping
│
├── db/                            # SQLite Persistence Layer
│   ├── __init__.py
│   └── database.py                # Parameterized DatabaseManager, workspace ownership & migrations
│
├── security/                      # Input validation, output sanitization & abuse controls
│   ├── __init__.py
│   ├── limits.py                  # Per-workspace rate limits, project/risk quotas & 30-day TTL
│   └── validation.py              # Strict payload bounds, workspace tokens, CSV & filename sanitizers
│
├── sample_data/                   # Curated benchmark reference projects
│   ├── __init__.py
│   └── samples.py                 # College ERP, Mobile Banking App, Embedded IoT Medical Device
│
├── ui/                            # Streamlit presentation views & guided flow controllers
│   ├── __init__.py
│   ├── theme.py                   # Calm teal light/dark design tokens, CSS motion & Plotly theme
│   ├── icons.py                   # 10 unified duotone inline SVG icons (24px grid) + checkmarks
│   ├── flow.py                    # 7-step registry, plain-language copy & answer card summaries
│   ├── components.py              # Header popover, step bar, answer cards, wrapped tables & state
│   ├── home.py                    # Start here welcome page and sample project cards
│   ├── project_setup.py           # Step 1: About your project (Setup)
│   ├── model_advisor.py           # Step 2: Pick a method (Process Model Advisor)
│   ├── agile_lab.py               # Step 3: Work in sprints (Agile Lab)
│   ├── effort_estimator.py        # Step 4: How big and how long? (COCOMO, FPA, COSMIC, PERT)
│   ├── risk_register.py           # Step 5: What could go wrong? (Risk Register)
│   ├── business_case.py           # Step 6: Is it worth it? (Business Case)
│   ├── quality_scorecard.py       # Step 7: How good will it be? (Quality Scorecard)
│   └── report_view.py             # Step 8: Get your report (PDF & CSV exports)
│
├── docs/                          # Project documentation & graphical assets
│   └── screenshots/               # Light, dark, and responsive mobile application screenshots
│       ├── 00_home.png
│       ├── 01_project_setup.png
│       ├── 02_model_advisor.png
│       ├── 03_effort_estimator.png
│       ├── 04_risk_register.png
│       ├── 05_business_case.png
│       ├── 06_quality_scorecard.png
│       ├── 07_consolidated_report.png
│       ├── 08_agile_lab.png
│       ├── dark_quality_scorecard.png
│       ├── mobile_navigation.png
│       └── mobile_estimate.png
│
└── tests/                         # Automated test suite (73 tests)
    ├── test_advisor.py            # Lifecycle scoring & weights validation
    ├── test_agile.py              # Agile models, sprint planning & cost curves
    ├── test_business_case.py      # NPV, ROI, Payback, Scenario EMV & RADR tests
    ├── test_cocomo.py             # Boehm equations & mode coefficient verification
    ├── test_cosmic.py             # COSMIC data movements & hours/PM conversion
    ├── test_db.py                 # SQLite DDL, preloading, ownership & deletion rules
    ├── test_flow.py               # Guided step flow order, Back/Next & plain-language summaries
    ├── test_function_points.py    # Albrecht UFP, VAF boundaries & language factors
    ├── test_pert.py               # Three-point expected effort & confidence intervals
    ├── test_quality.py            # McCall 11-factor taxonomy & MQI indexing
    ├── test_report.py             # Automated ReportLab A4 PDF & CSV compilation
    ├── test_risk.py               # Risk Exposure (P x I) & matrix categorization
    ├── test_security.py           # SQLi, XSS, CSV injection, isolation, quotas & validation tests
    └── test_ui_smoke.py           # AppTest smoke tests across Home + 8 steps (samples & empty workspace)
```

---

## Quick Start

### Direct Execution
Install dependencies and launch the application directly:
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

### Windows (Automated Launcher)
Run the batch script (creates virtual environment, installs requirements, and launches app):
```cmd
run.bat
```

### Linux / macOS (Automated Launcher)
```bash
chmod +x run.sh
./run.sh
```

---

## How to Use (Guided 7-Step Walkthrough)

1. **Start here**: Open the app and click **Start planning** to continue an active project, **Start a new blank project** to type from scratch using placeholders, or pick one of the three ready-made examples (**College ERP System**, **Mobile Banking App**, **Embedded IoT Medical Device**).
2. **Header Settings (top-right gear icon)**: Open the compact gear popover anytime to switch projects, switch currency (`INR ₹`, `USD $`, `EUR €`), copy your private workspace link (`?ws=...`), or toggle **Show academic details** to display 24CS51 Module/CO chips and underlying equations. You can also switch between light and dark mode automatically with your OS setting or via Streamlit's top-right `⋮` -> **Settings** -> **Theme** menu.
3. **Walk Steps 1 through 7**: Adjust the main controls at the top of each page (or expand **More options** for advanced sizing, 5-year projections, and McCall revision/transition ratings), read the plain-language **Answer card** first, and move forward with the bottom **Next** button (or jump directly via the top step bar).
4. **Step 8 — Get your report**: Download the A4 **PDF report** or sanitized **CSV spreadsheet** containing the integrated synthesis across every module.

---

## Mathematical Formulas & Theoretical Models

### 1. Boehm's Basic COCOMO Model (Module 4 & 5)
```math
\text{Effort} = a \cdot (\text{KLOC})^b \quad [\text{Person-Months (PM)}]
```
```math
\text{Development Time} = c \cdot (\text{Effort})^d \quad [\text{Calendar Months}]
```
```math
\text{Average Staffing} = \frac{\text{Effort}}{\text{Development Time}} \quad [\text{Engineers}]
```
```math
\text{Productivity} = \frac{\text{KLOC} \times 1000}{\text{Effort}} \quad [\text{LOC / PM}]
```

| Software Mode | $a$ | $b$ | $c$ | $d$ | Characteristic Domain |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Organic** | 2.4 | 1.05 | 2.5 | 0.38 | Small teams, familiar environment, stable requirements |
| **Semi-Detached** | 3.0 | 1.12 | 2.5 | 0.35 | Medium teams, mixed experience, intermediate constraints |
| **Embedded** | 3.6 | 1.20 | 2.5 | 0.32 | Strict hardware interfaces, safety/mission-critical regulations |

---

### 2. Albrecht's Function Point Analysis (Module 4 & 5)
```math
\text{UFP} = \sum_{i=1}^{5} \sum_{j=1}^{3} (\text{Count}_{i,j} \times W_{i,j})
```
```math
\text{TDI} = \sum_{k=1}^{14} F_k \quad (0 \le F_k \le 5)
```
```math
\text{VAF} = 0.65 + (0.01 \times \text{TDI}) \quad \implies 0.65 \le \text{VAF} \le 1.35
```
```math
\text{AFP} = \text{UFP} \times \text{VAF}
```
```math
\text{Equivalent KLOC} = \frac{\text{AFP} \times \text{LOC Factor}_{\text{Language}}}{1000}
```

---

### 3. COSMIC Full Function Points - ISO/IEC 19761 (Module 4)
```math
\text{Process Size (CFP)} = E + X + R + W
```
```math
\text{Total Project Size} = \sum_{i=1}^{M} \text{CFP}_i
```
```math
\text{Effort (Hours)} = \text{Total CFP} \times \text{Productivity (Hours / CFP)}
```

---

### 4. Bottom-Up & Three-Point PERT Estimating (Module 4)
```math
E_i = \frac{O_i + 4M_i + P_i}{6}, \quad SD_i = \frac{P_i - O_i}{6}, \quad V_i = SD_i^2
```
```math
E_{\text{total}} = \sum_{i=1}^{N} E_i, \quad SD_{\text{total}} = \sqrt{\sum_{i=1}^{N} V_i}
```
```math
90\% \text{ Confidence Interval} = \left[ E_{\text{total}} - 1.645 \cdot SD_{\text{total}}, \; E_{\text{total}} + 1.645 \cdot SD_{\text{total}} \right]
```

---

### 5. Software Risk Exposure & Prioritization (Module 4)
```math
\text{Risk Exposure (RE)} = \text{Probability } (P) \times \text{Impact Cost } (I)
```
```math
\text{Total Project Exposure} = \sum_{j=1}^{K} \text{RE}_j
```

---

### 6. Economic Feasibility, Scenario Risk & RADR (Module 3)
```math
\text{Discount Factor at Year } t = \frac{1}{(1 + r)^t}
```
```math
\text{Net Present Value (NPV)} = -C_0 + \sum_{t=1}^{N} \frac{B_t - O_t}{(1 + r)^t}
```
```math
\text{Simple ROI (\%)} = \left( \frac{\sum_{t=1}^{N} (B_t - O_t) - C_0}{C_0} \right) \times 100
```
```math
\text{Payback Period} = \text{Year}_{t-1} + \frac{|\text{Cumulative Deficit}_{t-1}|}{\text{Net Inflow}_t}
```
```math
E(\text{NPV}) = \sum_{s \in \{\text{Opt, Likely, Pess}\}} p_s \cdot \text{NPV}_s
```
```math
\sigma(\text{NPV}) = \sqrt{ \sum_{s} p_s \cdot (\text{NPV}_s - E(\text{NPV}))^2 }
```
```math
r_{\text{adjusted}} = r_{\text{base}} + r_{\text{premium}}, \quad \text{NPV}_{\text{RADR}} = -C_0 + \sum_{t=1}^{N} \frac{\text{NCF}_t}{(1 + r_{\text{adjusted}})^t}
```

---

### 7. McCall's Software Quality Model (Module 5)
```math
\text{MQI} = \frac{1}{11} \sum_{k=1}^{11} \text{Rating}_k \quad (1.0 \le \text{Rating}_k \le 5.0)
```
- **Product Operation (5 Factors)**: Correctness, Reliability, Efficiency, Integrity, Usability.
- **Product Revision (3 Factors)**: Maintainability, Flexibility, Testability.
- **Product Transition (3 Factors)**: Portability, Reusability, Interoperability.

---

## Automated Test Suite

The test suite validates every calculation formula, guided workflow helper, WCAG contrast pair, database rule, security boundary, and Streamlit page across **86 automated tests**:

```bash
python -m pytest tests/ -v
```

### Test Coverage Summary:
- `test_advisor.py`: Scoring matrices, agile vs predictive preference validation, custom weight tuning.
- `test_agile.py`: Agile 7-framework coverage, sprint burndown calculations, and cost-of-change phase curves.
- `test_cocomo.py`: Boehm equations for organic, semi-detached, and embedded modes, invalid inputs handling.
- `test_cosmic.py`: ISO/IEC 19761 data movements ($E, X, R, W$), summation, and labor effort conversions.
- `test_pert.py`: Three-point expected value, combined standard deviation, and confidence range clamping.
- `test_function_points.py`: UFP summation, VAF boundary clamping ($0.65$ to $1.35$), language gear factors.
- `test_risk.py`: $RE = P \times I$ calculation, exposure ranking, empty register handling.
- `test_business_case.py`: Cash flow discounting, NPV, ROI, linear payback, scenario EMV, and RADR.
- `test_quality.py`: McCall's 11-factor taxonomy, pillar averages, MQI score calculation.
- `test_db.py`: SQLite DDL execution, sample preloading, ownership guards, and deletion locks.
- `test_flow.py`: Guided 7-step ordering, Back/Next navigation targets, duotone SVG icon set, and plain-language answer generators.
- `test_report.py`: Automated ReportLab A4 PDF compilation and CSV formatting.
- `test_security.py`: SQLi literal storage, XSS escaping, CSV formula neutralization (preserving negative values), workspace isolation, 30-day TTL cleanup, idempotent migration, rate limits, quotas, and strict input bounds.
- `test_contrast.py`: Automated WCAG 2.1 AA contrast ratio checks across light and dark calm teal tokens (`>=4.5:1` text & placeholders, `>=3.0:1` UI controls & focus rings).
- `test_ui_smoke.py`: Streamlit `AppTest` verifying Home and all 8 steps across all 3 samples, empty workspaces, non-empty widget placeholders, blank drafts, cleared-input safety, consistent financial labels, and zero exceptions.

---

## Visual Showcase & Screenshots

### Start Here (Home & Sample Cards)
![Start Here View](docs/screenshots/00_home.png)

---

### 1. About your project (Setup)
![Setup View](docs/screenshots/01_project_setup.png)

---

### 2. Pick a method (Process Model Advisor)
![Process View](docs/screenshots/02_model_advisor.png)

---

### 3. Work in sprints (Agile Lab)
![Agile View](docs/screenshots/08_agile_lab.png)

---

### 4. How big and how long? (Effort Estimate)
![Estimate View](docs/screenshots/03_effort_estimator.png)

---

### 5. What could go wrong? (Risk Register)
![Risk View](docs/screenshots/04_risk_register.png)

---

### 6. Is it worth it? (Business Case)
![Business View](docs/screenshots/05_business_case.png)

---

### 7. How good will it be? (Quality Scorecard)
![Quality View](docs/screenshots/06_quality_scorecard.png)

---

### 8. Get your report (Consolidated Report)
![Report View](docs/screenshots/07_consolidated_report.png)

---

### Dark Mode

*High-contrast dark teal surfaces (`#0D1719` page, `#132326` cards, `#2DD4BF` accent) across every step.*
![Dark Mode Quality View](docs/screenshots/dark_quality_scorecard.png)

---

### Responsive Layout

ProcessCompass automatically adapts across viewports from 320px mobile displays up to 2560px ultra-wide monitors without horizontal scroll.

<p align="center">
  <img src="docs/screenshots/mobile_navigation.png" width="45%" alt="Mobile Navigation View" />
  &nbsp; &nbsp;
  <img src="docs/screenshots/mobile_estimate.png" width="45%" alt="Mobile Estimate View" />
</p>

---

## Assumptions & Limitations

1. **Empirical Model Calibration**:
   - Boehm's Basic COCOMO constants ($a, b, c, d$) are calibrated on historical aerospace and commercial project datasets (1981). Modern software using high-level frameworks, microservices, and AI assistance will typically exhibit higher productivity rates than raw nominal predictions.
2. **Estimates vs Guarantees**:
   - Parametric sizing and PERT intervals represent statistical forecasts based on input parameters. Unplanned scope creep, personnel turnover, or unmitigated risks can induce schedule variance.
3. **Function Point Conversion**:
   - Language gear factors (e.g. 53 LOC/FP for Python, 128 LOC/FP for C) represent industry median benchmarks published by QSM and Capers Jones; actual code density varies by architecture.
4. **Discount Rate Constancy**:
   - Business case calculations assume a uniform annual discount rate and predictable yearly operating costs over the 5-year appraisal horizon.

---

## References

1. **Pressman, Roger S.** *Software Engineering: A Practitioner's Approach*. 7th Edition, McGraw-Hill, 2010. (Prescriptive models, Agile development, SQA, Risk management).
2. **Hughes, Bob, Mike Cotterell, and Rajib Mall.** *Software Project Management*. 6th Edition, McGraw-Hill Education, 2018. (Project evaluation, Cost-benefit, Bottom-up and PERT estimation, Cash flow forecasting).
3. **Boehm, Barry W.** *Software Engineering Economics*. Prentice-Hall, 1981. (COCOMO model formulation, Cost-of-change curve).
4. **Albrecht, Allan J.** "Measuring Application Development Productivity." *Proceedings of the Joint SHARE/GUIDE/IBM Application Development Symposium*, 1979. (Function Point Analysis).
5. **McCall, James A., Paul K. Richards, and Gene F. Walters.** *Factors in Software Quality*. US Rome Air Development Center Reports, 1977. (McCall's Quality Factors taxonomy).
6. **COSMIC Measurement Manual.** *The COSMIC Functional Size Measurement Method*, Version 5.0, Common Software Measurement International Consortium (ISO/IEC 19761), 2020.
7. **Visvesvaraya Technological University (VTU).** *Curriculum and Syllabus for B.E. Computer Science & Engineering (24CS51: Software Engineering & Project Management)*, 2024–2025.

---

## Author

**YUVAN HARSHAJ**  
Department of Computer Science & Engineering  
East Point College of Engineering & Technology, Bangalore  
(Affiliated to Visvesvaraya Technological University - VTU)  
Course: **24CS51 - Software Engineering & Project Management**

---

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for complete details.
