"""WCAG 2.1 AA color contrast verification for calm teal light and dark palettes."""

from ui.theme import PALETTE


def _srgb_channel(c: int) -> float:
    x = c / 255.0
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def _rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * _srgb_channel(r) + 0.7152 * _srgb_channel(g) + 0.0722 * _srgb_channel(b)


def contrast_ratio(fg: str, bg: str) -> float:
    """Return WCAG contrast ratio between two #RRGGBB colors."""
    l1 = _rel_luminance(fg)
    l2 = _rel_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def test_light_palette_wcag_aa_contrast():
    """Verify every light text, placeholder, button, status, and focus color passes AA."""
    page = PALETTE["teal_50"]
    card = "#FFFFFF"
    soft = PALETTE["teal_75"]
    text = PALETTE["teal_950"]
    muted = PALETTE["muted_light"]
    placeholder = PALETTE["placeholder_light"]
    primary = PALETTE["teal_800"]
    primary_hover = PALETTE["teal_hover"]
    control_border = PALETTE["control_border_light"]
    accent_ui = PALETTE["teal_600"]

    for bg in (page, card, soft):
        assert contrast_ratio(text, bg) >= 4.5, f"Light text contrast failed on {bg}"
        assert contrast_ratio(muted, bg) >= 4.5, f"Light muted text failed on {bg}"
        assert contrast_ratio(primary, bg) >= 4.5, f"Light primary/focus failed on {bg}"

    assert contrast_ratio(placeholder, card) >= 4.5
    assert contrast_ratio(placeholder, card) < contrast_ratio(text, card)
    assert contrast_ratio("#FFFFFF", primary) >= 4.5
    assert contrast_ratio("#FFFFFF", primary_hover) >= 4.5

    assert contrast_ratio(PALETTE["ok"], card) >= 4.5
    assert contrast_ratio(PALETTE["amber"], card) >= 4.5
    assert contrast_ratio(PALETTE["red"], card) >= 4.5

    assert contrast_ratio(control_border, card) >= 3.0
    assert contrast_ratio(control_border, page) >= 3.0
    assert contrast_ratio(accent_ui, card) >= 3.0
    assert contrast_ratio(accent_ui, soft) >= 3.0


def test_dark_palette_wcag_aa_contrast():
    """Verify every dark text, placeholder, button, status, and focus color passes AA."""
    page = PALETTE["dark_page"]
    card = PALETTE["dark_card"]
    soft = PALETTE["dark_answer"]
    input_bg = "#0F1C1E"
    text = PALETTE["dark_text"]
    muted = PALETTE["dark_muted"]
    placeholder = PALETTE["dark_placeholder"]
    primary = PALETTE["dark_primary"]
    primary_hover = PALETTE["dark_primary_hover"]
    primary_text = PALETTE["dark_primary_text"]
    control_border = PALETTE["dark_control_border"]

    for bg in (page, card, soft):
        assert contrast_ratio(text, bg) >= 4.5, f"Dark text contrast failed on {bg}"
        assert contrast_ratio(muted, bg) >= 4.5, f"Dark muted text failed on {bg}"
        assert contrast_ratio(primary_hover, bg) >= 3.0, f"Dark focus ring failed on {bg}"
        assert contrast_ratio(primary, bg) >= 3.0, f"Dark accent failed on {bg}"

    assert contrast_ratio(placeholder, input_bg) >= 4.5
    assert contrast_ratio(placeholder, card) >= 4.5
    assert contrast_ratio(placeholder, card) < contrast_ratio(text, card)

    assert contrast_ratio(primary_text, primary) >= 4.5
    assert contrast_ratio(primary_text, primary_hover) >= 4.5

    assert contrast_ratio(PALETTE["ok_dark"], card) >= 4.5
    assert contrast_ratio(PALETTE["amber_dark"], card) >= 4.5
    assert contrast_ratio(PALETTE["red_dark"], card) >= 4.5

    assert contrast_ratio(control_border, card) >= 3.0
    assert contrast_ratio(control_border, page) >= 3.0
