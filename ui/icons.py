"""Unified duotone inline SVG icon set (10 domain icons on a 24px grid with 1.75px rounded strokes)."""

import html
from typing import Optional

# Exactly 10 domain icons: 24x24 viewBox, 1.75px stroke, duotone CSS tokens (--pc-svg-fill + --pc-svg-stroke)
DUOTONE_ICONS = {
    "compass": (
        '<circle cx="12" cy="12" r="9.5" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<polygon points="15.8 8.2 13.7 13.7 8.2 15.8 10.3 10.3 15.8 8.2" '
        'fill="var(--pc-svg-highlight)" stroke="var(--pc-svg-stroke)"/>'
    ),
    "folder": (
        '<path d="M3 7a2 2 0 0 1 2-2h4.2l2 2.4H19a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z" '
        'fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<line x1="7.5" y1="13.5" x2="16.5" y2="13.5" stroke="var(--pc-svg-stroke)"/>'
    ),
    "git-branch": (
        '<circle cx="6.5" cy="6.5" r="2.5" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<circle cx="6.5" cy="17.5" r="2.5" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<circle cx="17.5" cy="8.5" r="2.5" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<path d="M6.5 9v6M17.5 11c0 3.5-4.5 4-11 4" fill="none" stroke="var(--pc-svg-stroke)"/>'
    ),
    "zap": (
        '<polygon points="13 2.5 4.5 13.5 11.5 13.5 10.5 21.5 19.5 10.5 12.5 10.5 13 2.5" '
        'fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
    ),
    "clock": (
        '<circle cx="12" cy="12" r="9.25" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<polyline points="12 7 12 12 15.5 14" fill="none" stroke="var(--pc-svg-stroke)"/>'
    ),
    "shield-alert": (
        '<path d="M12 2.75 4.5 5.8v5.9c0 4.6 3.2 8.4 7.5 9.6 4.3-1.2 7.5-5 7.5-9.6V5.8L12 2.75Z" '
        'fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<line x1="12" y1="8.5" x2="12" y2="12.5" stroke="var(--pc-svg-stroke)"/>'
        '<circle cx="12" cy="15.8" r="0.7" fill="var(--pc-svg-stroke)" stroke="var(--pc-svg-stroke)"/>'
    ),
    "trending-up": (
        '<rect x="3" y="4" width="18" height="16" rx="3" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<polyline points="6.5 14.5 10.2 10.8 13.2 13.3 17.5 8.5" fill="none" stroke="var(--pc-svg-stroke)"/>'
        '<polyline points="14.5 8.5 17.5 8.5 17.5 11.5" fill="none" stroke="var(--pc-svg-stroke)"/>'
    ),
    "award": (
        '<circle cx="12" cy="9" r="5.5" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<path d="m9 13.8-1 7.2 4-2.2 4 2.2-1-7.2" fill="none" stroke="var(--pc-svg-stroke)"/>'
    ),
    "file-check": (
        '<path d="M6.5 3h7l4.5 4.5V19a2 2 0 0 1-2 2h-9.5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z" '
        'fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<path d="m9 14.2 2 2 4.2-4.2" fill="none" stroke="var(--pc-svg-stroke)"/>'
    ),
    "empty": (
        '<rect x="4.5" y="4.5" width="15" height="15" rx="3.5" fill="var(--pc-svg-fill)" stroke="var(--pc-svg-stroke)"/>'
        '<line x1="8.5" y1="9.5" x2="15.5" y2="9.5" stroke="var(--pc-svg-stroke)"/>'
        '<line x1="8.5" y1="13" x2="13.5" y2="13" stroke="var(--pc-svg-stroke)"/>'
        '<circle cx="15" cy="15.5" r="2" fill="var(--pc-svg-highlight)" stroke="var(--pc-svg-stroke)"/>'
    ),
}


def render_svg_icon(name: str, size: int = 22, alt: Optional[str] = None) -> str:
    """Return an inline 24px-grid duotone SVG string."""
    shapes = DUOTONE_ICONS.get(name, DUOTONE_ICONS["compass"])
    aria = (
        f'role="img" aria-label="{html.escape(alt)}"'
        if alt
        else 'aria-hidden="true"'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke-width="1.75" '
        f'stroke-linecap="round" stroke-linejoin="round" {aria}>{shapes}</svg>'
    )


def get_icon_tile_html(
    icon: str = "compass",
    tile_size: int = 44,
    icon_size: int = 22,
    alt: Optional[str] = None,
) -> str:
    """Render a duotone inline SVG nested cleanly inside a rounded-square tile."""
    svg = render_svg_icon(icon, size=icon_size, alt=alt)
    aria = f'aria-label="{html.escape(alt)}"' if alt else 'aria-hidden="true"'
    return (
        f'<div class="pc-svg-tile" style="width:{tile_size}px;height:{tile_size}px;" {aria}>'
        f'{svg}</div>'
    )


def render_check_svg(size: int = 18, animated: bool = False, seq: int = 1) -> str:
    """Return a clean checkmark SVG for step completion and inline confirmations."""
    cls = f"pc-check-draw pc-check-seq-{seq}" if animated else "pc-check-static"
    return (
        f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path class="pc-check-path" d="M5 12.5l4.5 4.5L19 7"/></svg>'
    )
