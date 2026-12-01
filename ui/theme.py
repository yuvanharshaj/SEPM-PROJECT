"""Green glass design system, accessibility tokens, CSS animations, and Plotly theming."""

from typing import Optional
import streamlit as st
import plotly.graph_objects as go


PALETTE = {
    "green_950": "#1B3B1A",
    "green_800": "#2E5D2C",
    "green_600": "#5B8F43",
    "green_400": "#8FCF6A",
    "green_200": "#C7E9A5",
    "green_50": "#F3FBE6",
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
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

:root {
    --green-950: #1B3B1A;
    --green-800: #2E5D2C;
    --green-600: #5B8F43;
    --green-400: #8FCF6A;
    --green-200: #C7E9A5;
    --green-50:  #F3FBE6;
    --status-amber: #B7791F;
    --status-red:   #B3392F;

    --pc-text: #1B3B1A;
    --pc-muted: #2E5D2C;
    --pc-glass-bg: rgba(255, 255, 255, 0.55);
    --pc-glass-border: rgba(255, 255, 255, 0.60);
    --pc-glass-highlight: rgba(255, 255, 255, 0.78);
    --pc-glass-shadow: 0 8px 24px -6px rgba(27, 59, 26, 0.08);
    --pc-solid-surface: #FFFFFF;
    --pc-solid-border: #C7E9A5;
    --pc-tile-bg: rgba(199, 233, 165, 0.48);
    --pc-tile-border: rgba(46, 93, 44, 0.18);
    --pc-tile-fg: #1B3B1A;
    --pc-focus-ring: rgba(46, 93, 44, 0.45);
    --pc-divider: rgba(27, 59, 26, 0.12);
    --pc-btn-sec-bg: rgba(255, 255, 255, 0.55);
    --pc-btn-sec-hover: rgba(199, 233, 165, 0.45);
    --pc-btn-sec-border: rgba(46, 93, 44, 0.30);
    --pc-popover-bg: rgba(255, 255, 255, 0.90);
    --pc-table-hdr-bg: #1B3B1A;
    --pc-table-hdr-fg: #F3FBE6;
    --pc-table-stripe: rgba(199, 233, 165, 0.22);
    --pc-bar-track: rgba(27, 59, 26, 0.10);
    --pc-bar-fill: #2E5D2C;
    --pc-ring-color: #2E5D2C;
    --pc-app-bg:
        radial-gradient(640px circle at 12% 8%, rgba(143, 207, 106, 0.28), transparent 60%),
        radial-gradient(720px circle at 88% 18%, rgba(199, 233, 165, 0.46), transparent 62%),
        radial-gradient(680px circle at 50% 88%, rgba(143, 207, 106, 0.20), transparent 64%),
        linear-gradient(180deg, #F3FBE6 0%, rgba(199, 233, 165, 0.38) 100%);
}

@media (prefers-color-scheme: dark) {
    :root {
        --pc-text: #F3FBE6;
        --pc-muted: #C7E9A5;
        --pc-glass-bg: rgba(255, 255, 255, 0.06);
        --pc-glass-border: rgba(255, 255, 255, 0.12);
        --pc-glass-highlight: rgba(255, 255, 255, 0.15);
        --pc-glass-shadow: 0 10px 28px -8px rgba(0, 0, 0, 0.48);
        --pc-solid-surface: #142B13;
        --pc-solid-border: #2E5D2C;
        --pc-tile-bg: rgba(143, 207, 106, 0.16);
        --pc-tile-border: rgba(143, 207, 106, 0.30);
        --pc-tile-fg: #8FCF6A;
        --pc-focus-ring: rgba(143, 207, 106, 0.50);
        --pc-divider: rgba(199, 233, 165, 0.16);
        --pc-btn-sec-bg: rgba(255, 255, 255, 0.07);
        --pc-btn-sec-hover: rgba(46, 93, 44, 0.55);
        --pc-btn-sec-border: rgba(143, 207, 106, 0.35);
        --pc-popover-bg: rgba(20, 43, 19, 0.94);
        --pc-table-hdr-bg: #1B3B1A;
        --pc-table-hdr-fg: #F3FBE6;
        --pc-table-stripe: rgba(46, 93, 44, 0.25);
        --pc-bar-track: rgba(243, 251, 230, 0.14);
        --pc-bar-fill: #8FCF6A;
        --pc-ring-color: #8FCF6A;
        --pc-app-bg:
            radial-gradient(640px circle at 12% 8%, rgba(46, 93, 44, 0.38), transparent 60%),
            radial-gradient(720px circle at 88% 18%, rgba(91, 143, 67, 0.18), transparent 62%),
            radial-gradient(680px circle at 50% 88%, rgba(46, 93, 44, 0.25), transparent 64%),
            linear-gradient(180deg, #091508 0%, #112410 55%, #163015 100%);
    }
}
"""

THEME_OVERRIDE_LIGHT = """
:root {
    --pc-text: #1B3B1A;
    --pc-muted: #2E5D2C;
    --pc-glass-bg: rgba(255, 255, 255, 0.55);
    --pc-glass-border: rgba(255, 255, 255, 0.60);
    --pc-glass-highlight: rgba(255, 255, 255, 0.78);
    --pc-glass-shadow: 0 8px 24px -6px rgba(27, 59, 26, 0.08);
    --pc-solid-surface: #FFFFFF;
    --pc-solid-border: #C7E9A5;
    --pc-tile-bg: rgba(199, 233, 165, 0.48);
    --pc-tile-border: rgba(46, 93, 44, 0.18);
    --pc-tile-fg: #1B3B1A;
    --pc-focus-ring: rgba(46, 93, 44, 0.45);
    --pc-divider: rgba(27, 59, 26, 0.12);
    --pc-btn-sec-bg: rgba(255, 255, 255, 0.55);
    --pc-btn-sec-hover: rgba(199, 233, 165, 0.45);
    --pc-btn-sec-border: rgba(46, 93, 44, 0.30);
    --pc-popover-bg: rgba(255, 255, 255, 0.90);
    --pc-table-stripe: rgba(199, 233, 165, 0.22);
    --pc-bar-track: rgba(27, 59, 26, 0.10);
    --pc-bar-fill: #2E5D2C;
    --pc-ring-color: #2E5D2C;
    --pc-app-bg:
        radial-gradient(640px circle at 12% 8%, rgba(143, 207, 106, 0.28), transparent 60%),
        radial-gradient(720px circle at 88% 18%, rgba(199, 233, 165, 0.46), transparent 62%),
        radial-gradient(680px circle at 50% 88%, rgba(143, 207, 106, 0.20), transparent 64%),
        linear-gradient(180deg, #F3FBE6 0%, rgba(199, 233, 165, 0.38) 100%);
}
"""

THEME_OVERRIDE_DARK = """
:root {
    --pc-text: #F3FBE6;
    --pc-muted: #C7E9A5;
    --pc-glass-bg: rgba(255, 255, 255, 0.06);
    --pc-glass-border: rgba(255, 255, 255, 0.12);
    --pc-glass-highlight: rgba(255, 255, 255, 0.15);
    --pc-glass-shadow: 0 10px 28px -8px rgba(0, 0, 0, 0.48);
    --pc-solid-surface: #142B13;
    --pc-solid-border: #2E5D2C;
    --pc-tile-bg: rgba(143, 207, 106, 0.16);
    --pc-tile-border: rgba(143, 207, 106, 0.30);
    --pc-tile-fg: #8FCF6A;
    --pc-focus-ring: rgba(143, 207, 106, 0.50);
    --pc-divider: rgba(199, 233, 165, 0.16);
    --pc-btn-sec-bg: rgba(255, 255, 255, 0.07);
    --pc-btn-sec-hover: rgba(46, 93, 44, 0.55);
    --pc-btn-sec-border: rgba(143, 207, 106, 0.35);
    --pc-popover-bg: rgba(20, 43, 19, 0.94);
    --pc-table-stripe: rgba(46, 93, 44, 0.25);
    --pc-bar-track: rgba(243, 251, 230, 0.14);
    --pc-bar-fill: #8FCF6A;
    --pc-ring-color: #8FCF6A;
    --pc-app-bg:
        radial-gradient(640px circle at 12% 8%, rgba(46, 93, 44, 0.38), transparent 60%),
        radial-gradient(720px circle at 88% 18%, rgba(91, 143, 67, 0.18), transparent 62%),
        radial-gradient(680px circle at 50% 88%, rgba(46, 93, 44, 0.25), transparent 64%),
        linear-gradient(180deg, #091508 0%, #112410 55%, #163015 100%);
}
"""

COMPONENT_CSS = """
html, [data-testid="stAppViewContainer"] {
    scroll-padding-top: 5.5rem !important;
}

[data-testid="stAppViewContainer"] {
    background: var(--pc-app-bg) !important;
    background-attachment: fixed !important;
    color: var(--pc-text) !important;
    font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, sans-serif !important;
}

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 16px;
    line-height: 1.5;
    color: var(--pc-text);
}

h1 {
    font-family: 'Inter', system-ui, sans-serif !important;
    font-size: 1.75rem !important;
    font-weight: 600 !important;
    line-height: 1.25 !important;
    letter-spacing: -0.015em !important;
    color: var(--pc-text) !important;
    margin: 0 0 0.25rem 0 !important;
}

h2 {
    font-family: 'Inter', system-ui, sans-serif !important;
    font-size: 1.25rem !important;
    font-weight: 600 !important;
    line-height: 1.35 !important;
    color: var(--pc-text) !important;
    margin: 1.5rem 0 0.75rem 0 !important;
}

h3 {
    font-family: 'Inter', system-ui, sans-serif !important;
    font-size: 1.0625rem !important;
    font-weight: 600 !important;
    color: var(--pc-text) !important;
    margin: 1rem 0 0.5rem 0 !important;
}

[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
    font-size: 0.875rem !important;
    color: var(--pc-muted) !important;
    line-height: 1.45 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricDelta"],
[data-testid="stDataFrame"],
[data-testid="stNumberInputField"],
.pc-tabular {
    font-variant-numeric: tabular-nums !important;
    font-feature-settings: "tnum" 1 !important;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1200px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding-top: calc(5.25rem + env(safe-area-inset-top)) !important;
    padding-bottom: calc(3rem + env(safe-area-inset-bottom)) !important;
    padding-left: max(1.25rem, env(safe-area-inset-left)) !important;
    padding-right: max(1.25rem, env(safe-area-inset-right)) !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stHeader"] .rc-overflow {
    background: rgba(27, 59, 26, 0.88) !important;
    backdrop-filter: blur(16px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.16), 0 8px 24px -6px rgba(10, 25, 10, 0.35) !important;
    border-radius: 999px !important;
    width: min(900px, calc(100% - 1rem)) !important;
    justify-content: center !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding: 0.25rem 0.5rem !important;
    gap: 0.25rem !important;
}

[data-testid="stSidebar"] {
    background: var(--pc-popover-bg) !important;
    color: var(--pc-text) !important;
}

[data-testid="stTopNavLink"] {
    border-radius: 999px !important;
    padding: 0.3rem 0.75rem !important;
    min-height: 40px !important;
    color: rgba(243, 251, 230, 0.88) !important;
    border: 1px solid transparent !important;
    transition: background-color 180ms cubic-bezier(0.2, 0.8, 0.2, 1), color 180ms ease, border-color 180ms ease !important;
    text-decoration: none !important;
}

[data-testid="stTopNavLink"] *,
[data-testid="stTopNavLink"] [data-testid="stMarkdownContainer"] p,
[data-testid="stTopNavLink"] [data-testid="stIconMaterial"] {
    color: inherit !important;
    font-size: 0.875rem !important;
    font-weight: 500 !important;
    margin: 0 !important;
}

[data-testid="stTopNavLink"]:hover {
    background: rgba(143, 207, 106, 0.18) !important;
    color: #F3FBE6 !important;
}

[data-testid="stTopNavLink"][aria-current="page"] {
    background: rgba(46, 93, 44, 0.92) !important;
    border-color: rgba(199, 233, 165, 0.36) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.20) !important;
    color: #F3FBE6 !important;
}

[data-testid="stTopNavLink"][aria-current="page"] p {
    font-weight: 600 !important;
}

[data-testid="stTopNavLink"]:focus-visible {
    outline: 3px solid var(--green-400) !important;
    outline-offset: 2px !important;
}

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {
    background: var(--pc-glass-bg) !important;
    backdrop-filter: blur(16px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
    border: 1px solid var(--pc-glass-border) !important;
    box-shadow: inset 0 1px 0 var(--pc-glass-highlight), var(--pc-glass-shadow) !important;
    border-radius: 16px !important;
    padding: 1rem 1.125rem !important;
    transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover,
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:hover {
    transform: translateY(-2px);
    border-color: rgba(143, 207, 106, 0.55) !important;
}

[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
    display: grid !important;
    grid-template-columns: repeat(auto-fit, minmax(min(180px, 100%), 1fr)) !important;
    gap: 0.875rem !important;
    align-items: stretch !important;
}

[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="stColumn"] {
    width: 100% !important;
    flex: initial !important;
    min-width: 0 !important;
}

[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:has(.pc-icon-tile),
[data-testid="stVerticalBlockBorderWrapper"]:has(.pc-icon-tile) {
    display: grid !important;
    grid-template-columns: 44px minmax(0, 1fr) !important;
    align-items: center !important;
    column-gap: 0.875rem !important;
    height: 100% !important;
}

.pc-icon-tile {
    width: 44px;
    height: 44px;
    border-radius: 999px;
    background: var(--pc-tile-bg);
    border: 1px solid var(--pc-tile-border);
    color: var(--pc-tile-fg);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

[data-testid="stMetric"] {
    padding: 0 !important;
    min-width: 0 !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    font-size: 0.8125rem !important;
    font-weight: 500 !important;
    color: var(--pc-muted) !important;
    line-height: 1.3 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] > div,
[data-testid="stMetricValue"] * {
    font-size: 1.2rem !important;
    font-weight: 600 !important;
    color: var(--pc-text) !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    word-break: normal !important;
    overflow-wrap: break-word !important;
}

[data-testid="stMetricDelta"] {
    font-size: 0.78rem !important;
}

button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"],
[data-testid="stDownloadButton"] button[kind="primary"] {
    background: rgba(46, 93, 44, 0.92) !important;
    color: #F3FBE6 !important;
    border: 1px solid rgba(255, 255, 255, 0.25) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), 0 4px 12px rgba(27, 59, 26, 0.18) !important;
    border-radius: 999px !important;
    min-height: 44px !important;
    font-weight: 500 !important;
    padding: 0.5rem 1.25rem !important;
    transition: background-color 150ms ease, transform 150ms ease, box-shadow 150ms ease !important;
}

button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover,
[data-testid="stDownloadButton"] button[kind="primary"]:hover {
    background: #387035 !important;
    color: #F3FBE6 !important;
}

button[data-testid="stBaseButton-primary"]:active,
button[data-testid="stBaseButton-primaryFormSubmit"]:active {
    transform: scale(0.98) !important;
}

button[data-testid="stBaseButton-secondary"],
button[data-testid="stBaseButton-secondaryFormSubmit"],
[data-testid="stPopoverButton"] {
    background: var(--pc-btn-sec-bg) !important;
    backdrop-filter: blur(12px) saturate(130%) !important;
    -webkit-backdrop-filter: blur(12px) saturate(130%) !important;
    color: var(--pc-text) !important;
    border: 1px solid var(--pc-btn-sec-border) !important;
    box-shadow: inset 0 1px 0 var(--pc-glass-highlight) !important;
    border-radius: 999px !important;
    min-height: 44px !important;
    font-weight: 500 !important;
    transition: background-color 150ms ease, transform 150ms ease, border-color 150ms ease !important;
}

button[data-testid="stBaseButton-secondary"]:hover,
button[data-testid="stBaseButton-secondaryFormSubmit"]:hover,
[data-testid="stPopoverButton"]:hover {
    background: var(--pc-btn-sec-hover) !important;
    border-color: var(--green-600) !important;
}

button[data-testid="stBaseButton-secondary"]:active,
[data-testid="stPopoverButton"]:active {
    transform: scale(0.98) !important;
}

button:focus-visible,
[data-testid="stPopoverButton"]:focus-visible,
[data-testid="stTab"]:focus-visible {
    outline: 3px solid var(--pc-focus-ring) !important;
    outline-offset: 2px !important;
}

[data-testid="stPopoverBody"],
[data-baseweb="popover"] > div {
    background: var(--pc-popover-bg) !important;
    backdrop-filter: blur(16px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
    border: 1px solid var(--pc-glass-border) !important;
    border-radius: 16px !important;
}

[data-testid="stExpander"] {
    background: var(--pc-glass-bg) !important;
    border: 1px solid var(--pc-glass-border) !important;
    border-radius: 16px !important;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    min-height: 44px !important;
    display: flex !important;
    align-items: center !important;
}

[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow-x: auto !important;
    max-width: 100% !important;
}

[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 0.35rem !important;
    overflow-x: auto !important;
}

[data-testid="stTabs"] [data-testid="stTab"] {
    min-height: 44px !important;
    font-weight: 500 !important;
    border-radius: 999px !important;
    padding: 0.25rem 0.9rem !important;
    transition: background-color 180ms ease, color 180ms ease, border-color 180ms ease !important;
}

/* Custom Animated Ranking Bar & SVG Score Ring */
.pc-rank-row {
    margin-bottom: 0.65rem;
}

.pc-rank-meta {
    display: flex;
    justify-content: space-between;
    font-size: 0.875rem;
    font-weight: 500;
    margin-bottom: 0.25rem;
    color: var(--pc-text);
}

.pc-bar-track {
    width: 100%;
    height: 8px;
    border-radius: 999px;
    background: var(--pc-bar-track);
    overflow: hidden;
}

.pc-bar-fill {
    height: 100%;
    border-radius: 999px;
    background: var(--pc-bar-fill);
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
    gap: 0.2rem;
}

.pc-ring-title {
    font-size: 0.875rem;
    font-weight: 500;
    color: var(--pc-muted);
}

.pc-ring-score {
    font-size: 1.5rem;
    font-weight: 600;
    color: var(--pc-text);
    font-variant-numeric: tabular-nums;
}

.pc-ring-sub {
    font-size: 0.8125rem;
    color: var(--pc-muted);
}

/* Responsive Wrapped Glass Table */
.pc-table-wrap {
    width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    border: 1px solid var(--pc-glass-border);
    border-radius: 14px;
    background: var(--pc-glass-bg);
}

.pc-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.875rem;
    color: var(--pc-text);
}

.pc-table th {
    background: var(--pc-table-hdr-bg);
    color: var(--pc-table-hdr-fg);
    font-weight: 600;
    text-align: left;
    padding: 0.65rem 0.75rem;
    white-space: nowrap;
}

.pc-table th.num, .pc-table td.num {
    text-align: right;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}

.pc-table th.nowrap, .pc-table td.nowrap {
    white-space: nowrap;
}

.pc-table td {
    padding: 0.65rem 0.75rem;
    border-top: 1px solid var(--pc-divider);
    vertical-align: top;
    white-space: normal;
    word-break: normal;
    overflow-wrap: break-word;
}

.pc-table td:not(.nowrap):not(.num) {
    min-width: 110px;
}

.pc-table tbody tr:nth-child(even) {
    background: var(--pc-table-stripe);
}

.pc-badge {
    display: inline-block;
    padding: 0.15rem 0.55rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    white-space: nowrap;
}

.pc-badge-low {
    background: rgba(91, 143, 67, 0.18);
    color: var(--pc-text);
    border: 1px solid rgba(91, 143, 67, 0.45);
}

.pc-badge-medium {
    background: rgba(183, 121, 31, 0.16);
    color: var(--pc-text);
    border: 1px solid rgba(183, 121, 31, 0.48);
}

.pc-badge-critical {
    background: rgba(179, 57, 47, 0.18);
    color: var(--pc-text);
    border: 1px solid rgba(179, 57, 47, 0.55);
}

@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
    [data-testid="stExpander"],
    button[data-testid="stBaseButton-secondary"],
    [data-testid="stPopoverButton"],
    [data-testid="stPopoverBody"] {
        background: var(--pc-solid-surface) !important;
        border-color: var(--pc-solid-border) !important;
    }
    [data-testid="stHeader"] .rc-overflow {
        background: #1B3B1A !important;
    }
}

@media (prefers-reduced-transparency: reduce) {
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
    [data-testid="stExpander"],
    button[data-testid="stBaseButton-secondary"],
    [data-testid="stPopoverButton"],
    [data-testid="stPopoverBody"] {
        background: var(--pc-solid-surface) !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        border-color: var(--pc-solid-border) !important;
    }
    [data-testid="stHeader"] .rc-overflow {
        background: #1B3B1A !important;
        backdrop-filter: none !important;
    }
}

@media (prefers-contrast: more) {
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
    [data-testid="stExpander"],
    button[data-testid="stBaseButton-secondary"],
    [data-testid="stPopoverButton"] {
        background: var(--pc-solid-surface) !important;
        backdrop-filter: none !important;
        border: 2px solid var(--pc-text) !important;
    }
}

@media (max-width: 1024px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: max(1rem, env(safe-area-inset-left)) !important;
        padding-right: max(1rem, env(safe-area-inset-right)) !important;
    }
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-top: calc(4.75rem + env(safe-area-inset-top)) !important;
        padding-left: max(0.875rem, env(safe-area-inset-left)) !important;
        padding-right: max(0.875rem, env(safe-area-inset-right)) !important;
    }
    h1 {
        font-size: 1.45rem !important;
    }
    h2 {
        font-size: 1.125rem !important;
    }
    [data-testid="stHorizontalBlock"]:not(:has([data-testid="stMetric"])) {
        flex-direction: column !important;
    }
    [data-testid="stHorizontalBlock"]:not(:has([data-testid="stMetric"])) > [data-testid="stColumn"] {
        width: 100% !important;
        min-width: 100% !important;
    }
}

@media (max-width: 640px) {
    [data-testid="stTopNavLink"] [data-testid="stMarkdownContainer"] {
        display: none !important;
    }
    [data-testid="stTopNavLink"] {
        padding: 0.35rem 0.55rem !important;
    }
}

@media (max-width: 480px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: max(0.625rem, env(safe-area-inset-left)) !important;
        padding-right: max(0.625rem, env(safe-area-inset-right)) !important;
    }
    .pc-ring-wrap {
        flex-direction: column;
        align-items: flex-start;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        transition: none !important;
        animation: none !important;
    }
}
"""


def _animation_css(animate_enter: bool, nav_seq: int) -> str:
    """Return CSS keyframes scoped cleanly to navigation transitions."""
    if not animate_enter:
        return ""
    return f"""
@keyframes pcEnter_{nav_seq} {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes pcGrowX_{nav_seq} {{
    from {{ transform: scaleX(0); }}
    to {{ transform: scaleX(1); }}
}}
@keyframes pcRing_{nav_seq} {{
    from {{ stroke-dashoffset: 314.16; }}
}}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(n+2) {{
    animation: pcEnter_{nav_seq} 280ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(3) {{ animation-delay: 40ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(4) {{ animation-delay: 80ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(5) {{ animation-delay: 120ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(6) {{ animation-delay: 160ms; }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:nth-child(7) {{ animation-delay: 200ms; }}
.pc-bar-fill {{
    animation: pcGrowX_{nav_seq} 650ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
.pc-ring-progress {{
    animation: pcRing_{nav_seq} 680ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}}
"""


def inject_theme(animate_enter: bool = False, nav_seq: int = 0):
    """Inject green glass stylesheet, theme overrides, and page-enter animations."""
    mode = get_theme_mode()
    override = ""
    if mode == "dark":
        override = THEME_OVERRIDE_DARK
    elif mode == "light":
        override = THEME_OVERRIDE_LIGHT
    anim = _animation_css(animate_enter, nav_seq)
    css = "\n".join(line for line in (BASE_CSS + override + COMPONENT_CSS + anim).splitlines() if line.strip())
    if hasattr(st, "html"):
        st.html(f"<style>{css}</style>")
    else:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def apply_plotly_theme(fig: go.Figure, height: int = 340) -> go.Figure:
    """Apply restrained green palette Plotly theme adapting to light and dark modes."""
    is_dark = get_theme_mode() == "dark"
    text_color = PALETTE["green_50"] if is_dark else PALETTE["green_950"]
    grid_color = "rgba(199, 233, 165, 0.16)" if is_dark else "rgba(27, 59, 26, 0.12)"
    line_color = "rgba(199, 233, 165, 0.30)" if is_dark else "rgba(27, 59, 26, 0.24)"

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        font=dict(family="'Inter', system-ui, -apple-system, sans-serif", size=12, color=text_color),
        colorway=[
            PALETTE["green_400"] if is_dark else PALETTE["green_800"],
            PALETTE["green_600"],
            PALETTE["green_200"] if is_dark else PALETTE["green_400"],
            PALETTE["amber"],
            PALETTE["red"],
        ],
        margin=dict(l=20, r=32, t=20, b=52),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color=text_color),
        ),
        transition=dict(duration=400, easing="cubic-in-out"),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=grid_color,
        zeroline=False,
        linecolor=line_color,
        automargin=True,
        tickfont=dict(size=11, color=text_color),
        title_font=dict(size=12, color=text_color),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=grid_color,
        zeroline=False,
        linecolor=line_color,
        automargin=True,
        tickfont=dict(size=11, color=text_color),
        title_font=dict(size=12, color=text_color),
    )
    return fig


def render_plotly_chart(fig: go.Figure, height: int = 340) -> None:
    """Apply shared green theme and render Plotly figure cleanly without modebar."""
    styled = apply_plotly_theme(fig, height=height)
    st.plotly_chart(
        styled,
        width="stretch",
        theme=None,
        config={"displayModeBar": False, "displaylogo": False},
    )
