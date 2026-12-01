"""Green glass design system, accessibility tokens, and Plotly theming."""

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
    except Exception:
        pass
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
    --pc-popover-bg: rgba(255, 255, 255, 0.88);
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
    --pc-popover-bg: rgba(255, 255, 255, 0.88);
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
    --pc-app-bg:
        radial-gradient(640px circle at 12% 8%, rgba(46, 93, 44, 0.38), transparent 60%),
        radial-gradient(720px circle at 88% 18%, rgba(91, 143, 67, 0.18), transparent 62%),
        radial-gradient(680px circle at 50% 88%, rgba(46, 93, 44, 0.25), transparent 64%),
        linear-gradient(180deg, #091508 0%, #112410 55%, #163015 100%);
}
"""

COMPONENT_CSS = """
/* Background & Scroll Clearance */
html, [data-testid="stAppViewContainer"] {
    scroll-padding-top: 5.5rem !important;
}

[data-testid="stAppViewContainer"] {
    background: var(--pc-app-bg) !important;
    background-attachment: fixed !important;
    color: var(--pc-text) !important;
    font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Typography Hierarchy */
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

/* Tabular Numbers Everywhere Numerical Data Lives */
[data-testid="stMetricValue"],
[data-testid="stMetricDelta"],
[data-testid="stDataFrame"],
[data-testid="stNumberInputField"],
.pc-tabular {
    font-variant-numeric: tabular-nums !important;
    font-feature-settings: "tnum" 1 !important;
}

/* Centered Container with Clear Space Below Floating Top Nav */
[data-testid="stMainBlockContainer"] {
    max-width: 1200px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding-top: calc(5.25rem + env(safe-area-inset-top)) !important;
    padding-bottom: calc(3rem + env(safe-area-inset-bottom)) !important;
    padding-left: max(1.25rem, env(safe-area-inset-left)) !important;
    padding-right: max(1.25rem, env(safe-area-inset-right)) !important;
}

/* Header Background Only - Do Not Alter stHeader/stToolbar Dimensions */
[data-testid="stHeader"] {
    background: transparent !important;
}

/* Floating Dark-Green Glass Top Navigation Pill Bar */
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

/* Mobile Sidebar Drawer (only appears below Streamlit breakpoint) */
[data-testid="stSidebar"] {
    background: var(--pc-popover-bg) !important;
    color: var(--pc-text) !important;
}

[data-testid="stTopNavLink"] {
    border-radius: 999px !important;
    padding: 0.3rem 0.75rem !important;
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

/* Glass Cards (st.container(border=True)) */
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

/* Metric Rows CSS Grid auto-fit */
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
    display: grid !important;
    grid-template-columns: repeat(auto-fit, minmax(min(180px, 100%), 1fr)) !important;
    gap: 0.875rem !important;
    align-items: stretch !important;
}

[data-testid="stColumn"]:has([data-testid="stMetric"]) {
    width: 100% !important;
    flex: initial !important;
    min-width: 0 !important;
}

/* Icon Tile + st.metric Grid inside Glass Metric Cards */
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
[data-testid="stMetricValue"] > div {
    font-size: 1.45rem !important;
    font-weight: 600 !important;
    color: var(--pc-text) !important;
    line-height: 1.2 !important;
}

[data-testid="stMetricDelta"] {
    font-size: 0.78rem !important;
}

/* Primary Buttons (Pill Glass Green-800) */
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

/* Secondary Buttons & Popover Trigger (Clear Glass Pill) */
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

/* Focus Ring Accessibility (3px Green-800 / Green-400) */
button:focus-visible,
[data-testid="stPopoverButton"]:focus-visible,
[data-testid="stTab"]:focus-visible {
    outline: 3px solid var(--pc-focus-ring) !important;
    outline-offset: 2px !important;
}

/* Popover Surface */
[data-testid="stPopoverBody"],
[data-baseweb="popover"] > div {
    background: var(--pc-popover-bg) !important;
    backdrop-filter: blur(16px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
    border: 1px solid var(--pc-glass-border) !important;
    border-radius: 16px !important;
}

/* Tabs, Expanders, DataFrames */
[data-testid="stExpander"] {
    background: var(--pc-glass-bg) !important;
    border: 1px solid var(--pc-glass-border) !important;
    border-radius: 16px !important;
    overflow: hidden;
}

[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow-x: auto !important;
    max-width: 100% !important;
}

[data-testid="stTabs"] [data-testid="stTab"] {
    min-height: 44px !important;
    font-weight: 500 !important;
    transition: color 180ms ease, border-color 180ms ease !important;
}

/* Fallback for browsers without backdrop-filter */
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

/* Mobile Nav Icons Only Below 640px */
@media (max-width: 640px) {
    [data-testid="stTopNavLink"] [data-testid="stMarkdownContainer"] {
        display: none !important;
    }
    [data-testid="stTopNavLink"] {
        padding: 0.35rem 0.55rem !important;
    }
}

/* Responsive Breakpoints */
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
}

@media (max-width: 480px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: max(0.625rem, env(safe-area-inset-left)) !important;
        padding-right: max(0.625rem, env(safe-area-inset-right)) !important;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        transition: none !important;
        animation: none !important;
    }
}
"""


def inject_theme():
    """Inject green glass stylesheet and theme-mode token overrides."""
    mode = get_theme_mode()
    override = ""
    if mode == "dark":
        override = THEME_OVERRIDE_DARK
    elif mode == "light":
        override = THEME_OVERRIDE_LIGHT
    css = "\n".join(line for line in (BASE_CSS + override + COMPONENT_CSS).splitlines() if line.strip())
    if hasattr(st, "html"):
        st.html(f"<style>{css}</style>")
    else:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def apply_plotly_theme(fig: go.Figure, height: int = 340) -> go.Figure:
    """Apply minimal green palette Plotly theme adapting to light and dark modes."""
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
            PALETTE["green_800"],
            PALETTE["green_600"],
            PALETTE["green_400"],
            PALETTE["amber"],
            PALETTE["red"],
        ],
        margin=dict(l=40, r=24, t=20, b=48),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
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
        tickfont=dict(size=11, color=text_color),
        title_font=dict(size=12, color=text_color),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=grid_color,
        zeroline=False,
        linecolor=line_color,
        tickfont=dict(size=11, color=text_color),
        title_font=dict(size=12, color=text_color),
    )
    return fig
