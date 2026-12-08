"""Solid bright green design system, light/dark accessibility tokens, CSS motion, and Plotly theming."""

from typing import Optional
import streamlit as st
import plotly.graph_objects as go


PALETTE = {
    "green_950": "#1B3B1A",
    "green_800": "#2E5D2C",
    "green_hover": "#26502A",
    "green_600": "#5B8F43",
    "green_400": "#8FCF6A",
    "green_200": "#C7E9A5",
    "green_100": "#DDEFC7",
    "green_75": "#E9F7D4",
    "green_50": "#F3FBE6",
    "muted_light": "#4A6B47",
    "dark_page": "#102410",
    "dark_card": "#1B3B1A",
    "dark_answer": "#234922",
    "dark_border": "#5B8F43",
    "amber": "#B7791F",
    "red": "#B3392F",
}


def get_theme_mode() -> Optional[str]:
    """Return active Streamlit theme type ('light', 'dark', or None if unknown)."""
    try:
        t = getattr(st.context, "theme", None)
        if t is not None:
            mode = getattr(t, "type", None) or (t.get("type") if isinstance(t, dict) else None)
            if mode in ("light", "dark"):
                return mode
    except (RuntimeError, AttributeError, KeyError, TypeError):
        return None
    return None


BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --green-950: #1B3B1A;
    --green-800: #2E5D2C;
    --green-hover: #26502A;
    --green-600: #5B8F43;
    --green-400: #8FCF6A;
    --green-200: #C7E9A5;
    --green-50: #F3FBE6;

    --pc-page-bg: #F3FBE6;
    --pc-card-bg: #FFFFFF;
    --pc-card-border: #DDEFC7;
    --pc-control-border: #5B8F43;
    --pc-card-shadow: 0 2px 8px rgba(27, 59, 26, 0.08);
    --pc-card-hover-shadow: 0 6px 16px rgba(27, 59, 26, 0.14);
    --pc-answer-bg: #E9F7D4;
    --pc-answer-border: #8FCF6A;
    --pc-text: #1B3B1A;
    --pc-muted: #4A6B47;
    --pc-primary: #2E5D2C;
    --pc-primary-hover: #26502A;
    --pc-primary-text: #F3FBE6;
    --pc-sec-bg: #FFFFFF;
    --pc-sec-hover: #E9F7D4;
    --pc-input-bg: #FFFFFF;
    --pc-tile-bg: #E9F7D4;
    --pc-tile-border: #8FCF6A;
    --pc-svg-fill: #C7E9A5;
    --pc-svg-highlight: #8FCF6A;
    --pc-svg-stroke: #2E5D2C;
    --pc-focus-ring: #8FCF6A;
    --pc-focus-border: #2E5D2C;
    --pc-track-bg: #DDEFC7;
    --pc-track-fill: #2E5D2C;
    --pc-ring-color: #2E5D2C;
    --pc-divider: #DDEFC7;
    --pc-table-hdr-bg: #1B3B1A;
    --pc-table-hdr-fg: #F3FBE6;
    --pc-table-stripe: #F3FBE6;
    --pc-badge-ok-bg: #E9F7D4;
    --pc-badge-ok-border: #5B8F43;
    --pc-badge-warn-bg: #FEF6E6;
    --pc-badge-warn-border: #B7791F;
    --pc-badge-danger-bg: #FDECEB;
    --pc-badge-danger-border: #B3392F;
    --pc-chip-bg: #C7E9A5;
}

@media (prefers-color-scheme: dark) {
    :root {
        --pc-page-bg: #102410;
        --pc-card-bg: #1B3B1A;
        --pc-card-border: #356633;
        --pc-control-border: #5B8F43;
        --pc-card-shadow: 0 2px 8px rgba(0, 0, 0, 0.28);
        --pc-card-hover-shadow: 0 6px 16px rgba(0, 0, 0, 0.42);
        --pc-answer-bg: #234922;
        --pc-answer-border: #8FCF6A;
        --pc-text: #F3FBE6;
        --pc-muted: #C7E9A5;
        --pc-primary: #2E5D2C;
        --pc-primary-hover: #3B7338;
        --pc-primary-text: #F3FBE6;
        --pc-sec-bg: #1B3B1A;
        --pc-sec-hover: #26502A;
        --pc-input-bg: #142C13;
        --pc-tile-bg: #234922;
        --pc-tile-border: #5B8F43;
        --pc-svg-fill: #2E5D2C;
        --pc-svg-highlight: #5B8F43;
        --pc-svg-stroke: #C7E9A5;
        --pc-focus-ring: #8FCF6A;
        --pc-focus-border: #C7E9A5;
        --pc-track-bg: #26502A;
        --pc-track-fill: #8FCF6A;
        --pc-ring-color: #8FCF6A;
        --pc-divider: #356633;
        --pc-table-hdr-bg: #102410;
        --pc-table-hdr-fg: #F3FBE6;
        --pc-table-stripe: #142C13;
        --pc-badge-ok-bg: #234922;
        --pc-badge-ok-border: #8FCF6A;
        --pc-badge-warn-bg: #4A3512;
        --pc-badge-warn-border: #B7791F;
        --pc-badge-danger-bg: #5C1F1A;
        --pc-badge-danger-border: #B3392F;
        --pc-chip-bg: #26502A;
    }
}
"""

THEME_OVERRIDE_LIGHT = """
:root {
    --pc-page-bg: #F3FBE6;
    --pc-card-bg: #FFFFFF;
    --pc-card-border: #DDEFC7;
    --pc-control-border: #5B8F43;
    --pc-card-shadow: 0 2px 8px rgba(27, 59, 26, 0.08);
    --pc-card-hover-shadow: 0 6px 16px rgba(27, 59, 26, 0.14);
    --pc-answer-bg: #E9F7D4;
    --pc-answer-border: #8FCF6A;
    --pc-text: #1B3B1A;
    --pc-muted: #4A6B47;
    --pc-primary: #2E5D2C;
    --pc-primary-hover: #26502A;
    --pc-primary-text: #F3FBE6;
    --pc-sec-bg: #FFFFFF;
    --pc-sec-hover: #E9F7D4;
    --pc-input-bg: #FFFFFF;
    --pc-tile-bg: #E9F7D4;
    --pc-tile-border: #8FCF6A;
    --pc-svg-fill: #C7E9A5;
    --pc-svg-highlight: #8FCF6A;
    --pc-svg-stroke: #2E5D2C;
    --pc-focus-ring: #8FCF6A;
    --pc-focus-border: #2E5D2C;
    --pc-track-bg: #DDEFC7;
    --pc-track-fill: #2E5D2C;
    --pc-ring-color: #2E5D2C;
    --pc-divider: #DDEFC7;
    --pc-table-hdr-bg: #1B3B1A;
    --pc-table-hdr-fg: #F3FBE6;
    --pc-table-stripe: #F3FBE6;
    --pc-badge-ok-bg: #E9F7D4;
    --pc-badge-ok-border: #5B8F43;
    --pc-badge-warn-bg: #FEF6E6;
    --pc-badge-warn-border: #B7791F;
    --pc-badge-danger-bg: #FDECEB;
    --pc-badge-danger-border: #B3392F;
    --pc-chip-bg: #C7E9A5;
}
"""

THEME_OVERRIDE_DARK = """
:root {
    --pc-page-bg: #102410;
    --pc-card-bg: #1B3B1A;
    --pc-card-border: #356633;
    --pc-control-border: #5B8F43;
    --pc-card-shadow: 0 2px 8px rgba(0, 0, 0, 0.28);
    --pc-card-hover-shadow: 0 6px 16px rgba(0, 0, 0, 0.42);
    --pc-answer-bg: #234922;
    --pc-answer-border: #8FCF6A;
    --pc-text: #F3FBE6;
    --pc-muted: #C7E9A5;
    --pc-primary: #2E5D2C;
    --pc-primary-hover: #3B7338;
    --pc-primary-text: #F3FBE6;
    --pc-sec-bg: #1B3B1A;
    --pc-sec-hover: #26502A;
    --pc-input-bg: #142C13;
    --pc-tile-bg: #234922;
    --pc-tile-border: #5B8F43;
    --pc-svg-fill: #2E5D2C;
    --pc-svg-highlight: #5B8F43;
    --pc-svg-stroke: #C7E9A5;
    --pc-focus-ring: #8FCF6A;
    --pc-focus-border: #C7E9A5;
    --pc-track-bg: #26502A;
    --pc-track-fill: #8FCF6A;
    --pc-ring-color: #8FCF6A;
    --pc-divider: #356633;
    --pc-table-hdr-bg: #102410;
    --pc-table-hdr-fg: #F3FBE6;
    --pc-table-stripe: #142C13;
    --pc-badge-ok-bg: #234922;
    --pc-badge-ok-border: #8FCF6A;
    --pc-badge-warn-bg: #4A3512;
    --pc-badge-warn-border: #B7791F;
    --pc-badge-danger-bg: #5C1F1A;
    --pc-badge-danger-border: #B3392F;
    --pc-chip-bg: #26502A;
}
"""

COMPONENT_CSS = """
html, body, [data-testid="stAppViewContainer"], .stApp, [data-testid="stMain"] {
    overflow-anchor: none !important;
}

html, body, [data-testid="stAppViewContainer"], .stApp {
    background-color: var(--pc-page-bg) !important;
    color: var(--pc-text) !important;
    font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-size: 17px !important;
    line-height: 1.55 !important;
}

html {
    scroll-padding-top: 5.5rem !important;
}

[data-testid="stAppViewContainer"] {
    background: var(--pc-page-bg) !important;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1100px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding-top: calc(4.25rem + env(safe-area-inset-top)) !important;
    padding-bottom: calc(3.25rem + env(safe-area-inset-bottom)) !important;
    padding-left: max(1.25rem, env(safe-area-inset-left)) !important;
    padding-right: max(1.25rem, env(safe-area-inset-right)) !important;
}

p, li, label, span, div {
    font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    font-size: 1.0625rem !important;
    line-height: 1.55 !important;
}

h1 {
    font-family: 'Inter', system-ui, sans-serif !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    letter-spacing: -0.02em !important;
    color: var(--pc-text) !important;
    margin: 0 0 0.25rem 0 !important;
}

h2 {
    font-family: 'Inter', system-ui, sans-serif !important;
    font-size: 1.35rem !important;
    font-weight: 600 !important;
    line-height: 1.35 !important;
    color: var(--pc-text) !important;
    margin: 1.1rem 0 0.55rem 0 !important;
}

h3 {
    font-family: 'Inter', system-ui, sans-serif !important;
    font-size: 1.125rem !important;
    font-weight: 600 !important;
    color: var(--pc-text) !important;
    margin: 0.75rem 0 0.5rem 0 !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] *,
[data-testid="stCaptionContainer"] p,
.pc-caption {
    font-size: 0.9rem !important;
    line-height: 1.45 !important;
    color: var(--pc-muted) !important;
    opacity: 1 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricDelta"],
[data-testid="stDataFrame"],
[data-testid="stNumberInputField"],
.pc-tabular {
    font-variant-numeric: tabular-nums !important;
    font-feature-settings: "tnum" 1 !important;
}

/* Header Brand Row */
.pc-brand-row {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.pc-brand-title {
    font-size: 1.125rem;
    font-weight: 700;
    color: var(--pc-text);
    line-height: 1.2;
}

.pc-brand-sub {
    font-size: 0.9rem;
    color: var(--pc-muted);
    line-height: 1.3;
}

/* Custom Step Bar */
.pc-stepper-wrap {
    margin: 0.5rem 0 1rem 0;
}

.pc-stepper-rail {
    position: relative;
    height: 36px;
    margin-bottom: 0.35rem;
    display: grid;
    grid-template-columns: repeat(8, minmax(0, 1fr));
    align-items: center;
}

.pc-stepper-track {
    position: absolute;
    left: calc(100% / 16);
    right: calc(100% / 16);
    top: 50%;
    height: 4px;
    transform: translateY(-50%);
    background: var(--pc-track-bg);
    border-radius: 999px;
    z-index: 1;
    overflow: hidden;
}

.pc-stepper-fill {
    height: 100%;
    background: var(--pc-track-fill);
    border-radius: 999px;
    transition: width 400ms ease;
}

.pc-step-node {
    position: relative;
    z-index: 2;
    width: 32px;
    height: 32px;
    border-radius: 999px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9rem;
    font-weight: 700;
    border: 2px solid var(--pc-track-bg);
    background: var(--pc-card-bg);
    color: var(--pc-muted);
}

.pc-step-node-done {
    background: var(--pc-primary);
    border-color: var(--pc-primary);
    color: var(--pc-primary-text);
}

.pc-step-node-current {
    background: var(--pc-card-bg);
    border-color: var(--pc-track-fill);
    color: var(--pc-text);
    box-shadow: 0 0 0 3px var(--pc-focus-ring);
}

.pc-step-node-upcoming {
    background: var(--pc-card-bg);
    border-color: var(--pc-track-bg);
    color: var(--pc-muted);
}

[data-testid="stHorizontalBlock"]:has(.pc-step-btn-marker) {
    display: grid !important;
    grid-template-columns: repeat(8, minmax(0, 1fr)) !important;
    gap: 0.35rem !important;
    align-items: stretch !important;
}

[data-testid="stHorizontalBlock"]:has(.pc-step-btn-marker) > [data-testid="stColumn"] {
    width: 100% !important;
    min-width: 0 !important;
    flex: initial !important;
}

[data-testid="stHorizontalBlock"]:has(.pc-step-btn-marker) button {
    min-height: 48px !important;
    padding: 0.25rem 0.35rem !important;
    font-size: 0.9rem !important;
    border-radius: 14px !important;
}

[data-testid="stColumn"]:has(.pc-step-state-current) button {
    border-color: var(--pc-track-fill) !important;
    background: var(--pc-answer-bg) !important;
    color: var(--pc-text) !important;
    font-weight: 700 !important;
}

[data-testid="stColumn"]:has(.pc-step-state-done) button {
    border-color: var(--pc-control-border) !important;
    background: var(--pc-card-bg) !important;
    color: var(--pc-text) !important;
}

[data-testid="stColumn"]:has(.pc-step-state-upcoming) button {
    border-color: var(--pc-card-border) !important;
    background: var(--pc-card-bg) !important;
    color: var(--pc-muted) !important;
}

/* Solid Cards & Containers */
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"]),
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {
    background: var(--pc-card-bg) !important;
    border: 1px solid var(--pc-card-border) !important;
    box-shadow: var(--pc-card-shadow) !important;
    border-radius: 20px !important;
    padding: 1.25rem !important;
    transition: transform 150ms ease, box-shadow 150ms ease, border-color 150ms ease !important;
}

/* Only clickable cards lift on hover */
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:has(.pc-clickable-marker):hover,
[data-testid="stVerticalBlockBorderWrapper"]:has(.pc-clickable-marker):hover {
    transform: translateY(-2px) !important;
    box-shadow: var(--pc-card-hover-shadow) !important;
    border-color: var(--pc-control-border) !important;
}

/* Dominant Answer Card */
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:has(.pc-answer-marker),
[data-testid="stVerticalBlockBorderWrapper"]:has(.pc-answer-marker) {
    background: var(--pc-answer-bg) !important;
    border: 1.5px solid var(--pc-answer-border) !important;
    box-shadow: var(--pc-card-shadow) !important;
    padding: 1.5rem !important;
}

.pc-answer-head {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    margin-bottom: 0.75rem;
}

.pc-answer-title {
    font-size: 1.35rem;
    font-weight: 700;
    line-height: 1.3;
    color: var(--pc-text);
    margin: 0 0 0.25rem 0;
}

.pc-answer-body {
    font-size: 1.0625rem;
    line-height: 1.55;
    color: var(--pc-text);
    margin: 0;
}

.pc-answer-kpi {
    font-size: 2rem;
    font-weight: 700;
    line-height: 1.2;
    color: var(--pc-text);
    margin: 0.25rem 0;
    font-variant-numeric: tabular-nums;
}

/* SVG Tile */
.pc-svg-tile {
    border-radius: 12px;
    background: var(--pc-tile-bg);
    border: 1px solid var(--pc-tile-border);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

/* Metric Cards Grid */
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
    display: grid !important;
    grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr)) !important;
    gap: 1rem !important;
    align-items: stretch !important;
}

[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="stColumn"] {
    width: 100% !important;
    flex: initial !important;
    min-width: 0 !important;
}

[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:has(.pc-metric-tile),
[data-testid="stVerticalBlockBorderWrapper"]:has(.pc-metric-tile) {
    display: grid !important;
    grid-template-columns: 44px minmax(0, 1fr) !important;
    align-items: center !important;
    column-gap: 0.875rem !important;
    height: 100% !important;
}

[data-testid="stMetric"] {
    padding: 0 !important;
    min-width: 0 !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    color: var(--pc-muted) !important;
    line-height: 1.35 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] > div,
[data-testid="stMetricValue"] * {
    font-size: 1.25rem !important;
    font-weight: 700 !important;
    color: var(--pc-text) !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    overflow-wrap: break-word !important;
}

[data-testid="stMetricDelta"] {
    font-size: 0.9rem !important;
}

/* Buttons (>=52px tall, 14px radius, crisp hover & pressed feedback) */
button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"],
[data-testid="stDownloadButton"] button[kind="primary"] {
    background: var(--pc-primary) !important;
    color: var(--pc-primary-text) !important;
    border: 1.5px solid var(--pc-primary) !important;
    border-radius: 14px !important;
    min-height: 52px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    padding: 0.625rem 1.25rem !important;
    box-shadow: var(--pc-card-shadow) !important;
    transition: transform 150ms ease, background-color 150ms ease, box-shadow 150ms ease !important;
}

button[data-testid="stBaseButton-primary"] *,
button[data-testid="stBaseButton-primaryFormSubmit"] *,
[data-testid="stDownloadButton"] button[kind="primary"] * {
    color: var(--pc-primary-text) !important;
}

button[data-testid="stBaseButton-secondary"] *,
button[data-testid="stBaseButton-secondaryFormSubmit"] *,
[data-testid="stDownloadButton"] button[kind="secondary"] *,
[data-testid="stPopoverButton"] * {
    color: inherit !important;
}

button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover,
[data-testid="stDownloadButton"] button[kind="primary"]:hover {
    background: var(--pc-primary-hover) !important;
    border-color: var(--pc-primary-hover) !important;
    color: var(--pc-primary-text) !important;
    transform: translateY(-2px) !important;
    box-shadow: var(--pc-card-hover-shadow) !important;
}

button[data-testid="stBaseButton-primary"]:active,
button[data-testid="stBaseButton-primaryFormSubmit"]:active,
[data-testid="stDownloadButton"] button[kind="primary"]:active {
    transform: scale(0.97) !important;
}

button[data-testid="stBaseButton-secondary"],
button[data-testid="stBaseButton-secondaryFormSubmit"],
[data-testid="stDownloadButton"] button[kind="secondary"],
[data-testid="stPopoverButton"] {
    background: var(--pc-sec-bg) !important;
    color: var(--pc-text) !important;
    border: 1.5px solid var(--pc-control-border) !important;
    border-radius: 14px !important;
    min-height: 52px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    padding: 0.5rem 1rem !important;
    transition: transform 150ms ease, background-color 150ms ease, box-shadow 150ms ease, border-color 150ms ease !important;
}

button[data-testid="stBaseButton-secondary"]:hover,
button[data-testid="stBaseButton-secondaryFormSubmit"]:hover,
[data-testid="stDownloadButton"] button[kind="secondary"]:hover,
[data-testid="stPopoverButton"]:hover {
    background: var(--pc-sec-hover) !important;
    border-color: var(--pc-primary) !important;
    color: var(--pc-text) !important;
    transform: translateY(-2px) !important;
    box-shadow: var(--pc-card-shadow) !important;
}

button[data-testid="stBaseButton-secondary"]:active,
button[data-testid="stBaseButton-secondaryFormSubmit"]:active,
[data-testid="stDownloadButton"] button[kind="secondary"]:active,
[data-testid="stPopoverButton"]:active {
    transform: scale(0.97) !important;
}

/* Inputs & Selects (>=48px tall, 14px radius, visible labels) */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    min-height: 48px !important;
    border-radius: 14px !important;
    border-color: var(--pc-control-border) !important;
    background-color: var(--pc-input-bg) !important;
    color: var(--pc-text) !important;
    font-size: 1rem !important;
}

[data-testid="stTextArea"] textarea {
    border-radius: 14px !important;
    border-color: var(--pc-control-border) !important;
    background-color: var(--pc-input-bg) !important;
    color: var(--pc-text) !important;
    font-size: 1rem !important;
}

[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] p {
    font-size: 1rem !important;
    font-weight: 600 !important;
    color: var(--pc-text) !important;
}

/* Focus Indicators (>=3:1 visible ring on every interactive control) */
button:focus-visible,
a:focus-visible,
input:focus-visible,
textarea:focus-visible,
select:focus-visible,
[tabindex]:focus-visible,
[data-testid="stPopoverButton"]:focus-visible,
[data-testid="stTab"]:focus-visible,
[data-baseweb="select"] [role="combobox"]:focus-visible {
    outline: 3px solid var(--pc-focus-ring) !important;
    outline-offset: 2px !important;
    box-shadow: 0 0 0 2px var(--pc-focus-border) !important;
}

/* Popovers, Expanders, Tabs, DataFrames */
[data-testid="stPopoverBody"],
[data-baseweb="popover"] > div {
    background: var(--pc-card-bg) !important;
    border: 1.5px solid var(--pc-control-border) !important;
    border-radius: 16px !important;
    color: var(--pc-text) !important;
}

[data-testid="stExpander"] {
    background: var(--pc-card-bg) !important;
    border: 1px solid var(--pc-control-border) !important;
    border-radius: 16px !important;
    box-shadow: var(--pc-card-shadow) !important;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    min-height: 52px !important;
    display: flex !important;
    align-items: center !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    color: var(--pc-text) !important;
}

[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 0.5rem !important;
    overflow-x: auto !important;
}

[data-testid="stTabs"] [data-testid="stTab"] {
    min-height: 48px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    border-radius: 14px !important;
    padding: 0.35rem 1rem !important;
}

[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow-x: auto !important;
    max-width: 100% !important;
}

/* Academic Module/CO Pill & Formula Box (Hidden unless toggle ON) */
.pc-academic-banner {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem;
    margin: 0.35rem 0 0.75rem 0;
}

.pc-academic-chip {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    background: var(--pc-chip-bg);
    color: var(--pc-text);
    font-size: 0.9rem;
    font-weight: 600;
}

.pc-academic-tech {
    font-size: 0.9rem;
    color: var(--pc-muted);
    font-weight: 500;
}

/* Status Pill (Never colour alone: icon + text) */
.pc-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--pc-text);
}

.pc-status-ok {
    background: var(--pc-badge-ok-bg);
    border: 1.5px solid var(--pc-badge-ok-border);
}

.pc-status-warn {
    background: var(--pc-badge-warn-bg);
    border: 1.5px solid var(--pc-badge-warn-border);
}

.pc-status-danger {
    background: var(--pc-badge-danger-bg);
    border: 1.5px solid var(--pc-badge-danger-border);
}

/* Inline Confirmation Badge & Empty State */
.pc-confirm-inline,
.pc-celebrate-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.45rem 0.9rem;
    border-radius: 14px;
    background: var(--pc-badge-ok-bg);
    border: 1.5px solid var(--pc-badge-ok-border);
    color: var(--pc-text);
    font-size: 0.95rem;
    font-weight: 600;
    margin: 0.5rem 0;
}

.pc-empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 0.75rem;
    padding: 1.5rem 1rem;
}

/* Ranking Bars & SVG Score Ring */
.pc-rank-row {
    margin-bottom: 0.75rem;
}

.pc-rank-meta {
    display: flex;
    justify-content: space-between;
    font-size: 0.95rem;
    font-weight: 600;
    margin-bottom: 0.3rem;
    color: var(--pc-text);
}

.pc-bar-track {
    width: 100%;
    height: 10px;
    border-radius: 999px;
    background: var(--pc-track-bg);
    overflow: hidden;
}

.pc-bar-fill {
    height: 100%;
    border-radius: 999px;
    background: var(--pc-track-fill);
    transform-origin: left center;
}

.pc-ring-wrap {
    display: flex;
    align-items: center;
    gap: 1.25rem;
}

.pc-ring-meta {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
}

.pc-ring-title {
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--pc-muted);
}

.pc-ring-score {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--pc-text);
    font-variant-numeric: tabular-nums;
}

.pc-ring-sub {
    font-size: 0.9rem;
    color: var(--pc-text);
}

/* Responsive Wrapped Solid Table (>=14px cells) */
.pc-table-wrap {
    width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    border: 1px solid var(--pc-card-border);
    border-radius: 16px;
    background: var(--pc-card-bg);
    box-shadow: var(--pc-card-shadow);
}

.pc-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.9rem;
    color: var(--pc-text);
}

.pc-table th {
    background: var(--pc-table-hdr-bg);
    color: var(--pc-table-hdr-fg);
    font-weight: 600;
    text-align: left;
    padding: 0.75rem 0.85rem;
    white-space: nowrap;
}

.pc-table th.num,
.pc-table td.num {
    text-align: right;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}

.pc-table th.nowrap,
.pc-table td.nowrap {
    white-space: nowrap;
}

.pc-table td {
    padding: 0.75rem 0.85rem;
    border-top: 1px solid var(--pc-divider);
    vertical-align: top;
    white-space: normal;
    word-break: normal;
    overflow-wrap: break-word;
}

.pc-table td:not(.nowrap):not(.num) {
    min-width: 120px;
}

.pc-table tbody tr:nth-child(even) {
    background: var(--pc-table-stripe);
}

.pc-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-size: 0.9rem;
    font-weight: 600;
    white-space: nowrap;
    color: var(--pc-text);
}

.pc-badge-low {
    background: var(--pc-badge-ok-bg);
    border: 1px solid var(--pc-badge-ok-border);
}

.pc-badge-medium {
    background: var(--pc-badge-warn-bg);
    border: 1px solid var(--pc-badge-warn-border);
}

.pc-badge-critical {
    background: var(--pc-badge-danger-bg);
    border: 1px solid var(--pc-badge-danger-border);
}

/* Loading Indicator */
[data-testid="stSpinner"] p {
    font-size: 0.95rem !important;
    color: var(--pc-muted) !important;
}

/* Checkmark stroke animation */
.pc-check-path {
    stroke-dasharray: 28;
    stroke-dashoffset: 0;
}

/* Mobile & Responsive Breakpoints (320px to 3840px) */
@media (max-width: 1024px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: max(1rem, env(safe-area-inset-left)) !important;
        padding-right: max(1rem, env(safe-area-inset-right)) !important;
    }
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-top: calc(4.25rem + env(safe-area-inset-top)) !important;
        padding-left: max(0.75rem, env(safe-area-inset-left)) !important;
        padding-right: max(0.75rem, env(safe-area-inset-right)) !important;
    }
    .pc-brand-row {
        margin-bottom: 0.5rem !important;
    }
    h1 {
        font-size: 1.65rem !important;
    }
    h2 {
        font-size: 1.2rem !important;
    }
    [data-testid="stHorizontalBlock"]:not(:has([data-testid="stMetric"])):not(:has(.pc-step-btn-marker)) {
        flex-direction: column !important;
        gap: 0.75rem !important;
    }
    [data-testid="stHorizontalBlock"]:not(:has([data-testid="stMetric"])):not(:has(.pc-step-btn-marker)) > [data-testid="stColumn"] {
        width: 100% !important;
        min-width: 100% !important;
    }
    button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-secondary"] {
        width: 100% !important;
    }
}

@media (max-width: 640px) {
    .pc-step-node {
        width: 26px;
        height: 26px;
        font-size: 0.875rem;
    }
    [data-testid="stHorizontalBlock"]:has(.pc-step-btn-marker) {
        gap: 0.15rem !important;
    }
    [data-testid="stHorizontalBlock"]:has(.pc-step-btn-marker) button {
        padding: 0.2rem !important;
        min-height: 48px !important;
        justify-content: center !important;
    }
    [data-testid="stHorizontalBlock"]:has(.pc-step-btn-marker) button [data-testid="stMarkdownContainer"] {
        position: absolute !important;
        width: 1px !important;
        height: 1px !important;
        overflow: hidden !important;
        clip: rect(0, 0, 0, 0) !important;
        white-space: nowrap !important;
    }
}

@media (max-width: 480px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: max(0.5rem, env(safe-area-inset-left)) !important;
        padding-right: max(0.5rem, env(safe-area-inset-right)) !important;
    }
    .pc-ring-wrap,
    .pc-answer-head {
        flex-direction: column;
        align-items: flex-start;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after,
    [data-testid],
    button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-secondary"],
    button[data-testid="stBaseButton-primaryFormSubmit"],
    button[data-testid="stBaseButton-secondaryFormSubmit"],
    [data-testid="stDownloadButton"] button,
    [data-testid="stPopoverButton"],
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
    [data-testid="stVerticalBlockBorderWrapper"],
    .pc-stepper-fill,
    .pc-check-draw .pc-check-path,
    .pc-bar-fill,
    .pc-ring-progress,
    .pc-celebrate-badge,
    .pc-confirm-inline {
        transition: none !important;
        transition-duration: 0s !important;
        animation: none !important;
        animation-duration: 0s !important;
    }
    button[data-testid]:hover,
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:hover {
        transform: none !important;
    }
}
"""


def _animation_css(
    animate_enter: bool,
    nav_seq: int,
    prev_step: int = 0,
    curr_step: int = 0,
    answer_anim: bool = False,
    answer_seq: int = 0,
    answer_counter: Optional[int] = None,
) -> str:
    """Emit bounded CSS-only animations (all <= 700ms, never looping, never replaying on widget reruns)."""
    blocks = []

    if animate_enter:
        prev_pct = max(0.0, min(100.0, ((prev_step - 1) / 7.0) * 100.0 if prev_step >= 1 else 0.0))
        curr_pct = max(0.0, min(100.0, ((curr_step - 1) / 7.0) * 100.0 if curr_step >= 1 else 0.0))
        blocks.append(f"""
@keyframes pcEnter_{nav_seq} {{
    from {{ opacity: 0; transform: translateY(12px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes pcStepFill_{nav_seq} {{
    from {{ width: {prev_pct:.2f}%; }}
    to {{ width: {curr_pct:.2f}%; }}
}}
@keyframes pcCheckDraw_{nav_seq} {{
    from {{ stroke-dashoffset: 28; }}
    to {{ stroke-dashoffset: 0; }}
}}
@keyframes pcGrowX_{nav_seq} {{
    from {{ transform: scaleX(0); }}
    to {{ transform: scaleX(1); }}
}}
@keyframes pcRing_{nav_seq} {{
    from {{ stroke-dashoffset: 314.16; }}
}}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(n+3) {{
    animation: pcEnter_{nav_seq} 280ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(4) {{ animation-delay: 50ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(5) {{ animation-delay: 100ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(6) {{ animation-delay: 150ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(7) {{ animation-delay: 200ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(8) {{ animation-delay: 250ms; }}
.pc-stepper-fill {{
    animation: pcStepFill_{nav_seq} 400ms ease both;
}}
.pc-check-draw .pc-check-path {{
    animation: pcCheckDraw_{nav_seq} 350ms ease both;
}}
.pc-bar-fill {{
    animation: pcGrowX_{nav_seq} 550ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
.pc-ring-progress {{
    animation: pcRing_{nav_seq} 600ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
""")

    if answer_anim:
        blocks.append(f"""
@keyframes pcAnswerPop_{answer_seq} {{
    from {{ opacity: 0; transform: scale(0.98); }}
    to {{ opacity: 1; transform: scale(1); }}
}}
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:has(.pc-answer-marker),
[data-testid="stVerticalBlockBorderWrapper"]:has(.pc-answer-marker) {{
    animation: pcAnswerPop_{answer_seq} 250ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
""")

    if answer_counter is not None:
        target_int = max(0, int(answer_counter))
        blocks.append(f"""
@property --pc-count-{answer_seq} {{
    syntax: "<integer>";
    initial-value: {target_int};
    inherits: false;
}}
@keyframes pcCountUp_{answer_seq} {{
    from {{ --pc-count-{answer_seq}: 0; }}
    to {{ --pc-count-{answer_seq}: {target_int}; }}
}}
.pc-count-value-{answer_seq} {{
    animation: pcCountUp_{answer_seq} 550ms ease-out both;
    counter-reset: pcCnt var(--pc-count-{answer_seq});
}}
.pc-count-value-{answer_seq}::before {{
    content: counter(pcCnt);
}}
.pc-count-fallback-{answer_seq} {{
    display: none;
}}
@media (prefers-reduced-motion: reduce) {{
    .pc-count-value-{answer_seq} {{
        display: none;
    }}
    .pc-count-fallback-{answer_seq} {{
        display: inline;
    }}
}}
""")

    blocks.append("""
@keyframes pcCelebrateBadge {
    from { opacity: 0; transform: scale(0.92); }
    to { opacity: 1; transform: scale(1); }
}
.pc-celebrate-badge,
.pc-confirm-inline {
    animation: pcCelebrateBadge 400ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}
""")
    return "\n".join(blocks)


def inject_theme(
    animate_enter: bool = False,
    nav_seq: int = 0,
    prev_step: int = 0,
    curr_step: int = 0,
    answer_anim: bool = False,
    answer_seq: int = 0,
    answer_counter: Optional[int] = None,
) -> None:
    """Inject solid light/dark CSS tokens, accessible styling, and bounded motion."""
    mode = get_theme_mode()
    override = ""
    if mode == "dark":
        override = THEME_OVERRIDE_DARK
    elif mode == "light":
        override = THEME_OVERRIDE_LIGHT

    anim = _animation_css(
        animate_enter=animate_enter,
        nav_seq=nav_seq,
        prev_step=prev_step,
        curr_step=curr_step,
        answer_anim=answer_anim,
        answer_seq=answer_seq,
        answer_counter=answer_counter,
    )
    css = "\n".join(line for line in (BASE_CSS + override + COMPONENT_CSS + anim).splitlines() if line.strip())
    if hasattr(st, "html"):
        st.html(f"<style>{css}</style>")
    else:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def apply_plotly_theme(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply clean green Plotly theme with >=14px labels, horizontal legend, and 400ms transitions."""
    is_dark = get_theme_mode() == "dark"
    text_color = PALETTE["green_50"] if is_dark else PALETTE["green_950"]
    grid_color = "rgba(199, 233, 165, 0.20)" if is_dark else "rgba(27, 59, 26, 0.12)"
    line_color = "rgba(199, 233, 165, 0.35)" if is_dark else "rgba(27, 59, 26, 0.25)"

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        font=dict(family="'Inter', system-ui, -apple-system, sans-serif", size=14, color=text_color),
        title_font=dict(size=16, color=text_color),
        colorway=[
            PALETTE["green_400"] if is_dark else PALETTE["green_800"],
            PALETTE["green_600"],
            PALETTE["green_200"] if is_dark else PALETTE["green_400"],
            PALETTE["amber"],
            PALETTE["red"],
        ],
        margin=dict(l=24, r=28, t=44, b=64),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.24,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=14, color=text_color),
        ),
        transition=dict(duration=400, easing="cubic-in-out"),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=grid_color,
        zeroline=False,
        linecolor=line_color,
        automargin=True,
        tickfont=dict(size=14, color=text_color),
        title_font=dict(size=14, color=text_color),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=grid_color,
        zeroline=False,
        linecolor=line_color,
        automargin=True,
        tickfont=dict(size=14, color=text_color),
        title_font=dict(size=14, color=text_color),
    )
    return fig


def render_plotly_chart(fig: go.Figure, height: int = 360) -> None:
    """Apply shared theme and render Plotly figure cleanly without modebar."""
    styled = apply_plotly_theme(fig, height=height)
    st.plotly_chart(
        styled,
        width="stretch",
        theme=None,
        config={"displayModeBar": False, "displaylogo": False},
    )
