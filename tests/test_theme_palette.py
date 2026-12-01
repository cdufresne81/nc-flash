"""Palette-derived neutral tints: the settings dialog reads on ANY scheme.

A fixed light tint with a palette-driven text color paints white on white under
a dark scheme (``main.py``'s ``setColorScheme(Light)`` is only a hint).

Pure value types — QPalette/QColor need no QApplication, so these run headless.
"""

from PySide6.QtGui import QColor, QPalette

from src.ui import theme

LIGHT = ("#efefef", "#000000")  # (window, text)
DARK = ("#2b2b2b", "#eff0f1")


def _palette(window: str, text: str) -> QPalette:
    """A palette with the roles the settings dialog's QSS reads."""
    p = QPalette()
    p.setColor(QPalette.Window, QColor(window))
    p.setColor(QPalette.Text, QColor(text))
    p.setColor(QPalette.Highlight, QColor("#308cc6"))
    p.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    return p


def _luminance(color: QColor) -> float:
    def channel(value: int) -> float:
        c = value / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return (
        0.2126 * channel(color.red())
        + 0.7152 * channel(color.green())
        + 0.0722 * channel(color.blue())
    )


def _contrast(a: QColor, b: QColor) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class TestPanelIsPaletteRelative:
    def test_light_palette_panel_is_slightly_darker_than_window(self):
        palette = _palette(*LIGHT)
        assert _luminance(theme.panel_color(palette)) < _luminance(
            palette.color(QPalette.Window)
        )

    def test_dark_palette_panel_is_slightly_lighter_than_window(self):
        palette = _palette(*DARK)
        assert _luminance(theme.panel_color(palette)) > _luminance(
            palette.color(QPalette.Window)
        )

    def test_panel_stays_subtle(self):
        for window, text in (LIGHT, DARK):
            palette = _palette(window, text)
            contrast = _contrast(theme.panel_color(palette), QColor(window))
            assert contrast < 1.3, f"panel wash too strong on {window}"


class TestTextReadsOnBothSchemes:
    def test_tree_labels_contrast_with_the_panel(self):
        # No `color:` in the nav QSS means items inherit palette text; the panel
        # must therefore always sit far enough away from that text.
        for window, text in (LIGHT, DARK):
            palette = _palette(window, text)
            contrast = _contrast(
                palette.color(QPalette.Text), theme.panel_color(palette)
            )
            assert contrast >= 4.5, f"tree text unreadable on {window}: {contrast:.2f}"

    def test_muted_text_reads_on_the_window(self):
        # Captions sit at ~#5b5b5b on the light scheme: muted, still readable.
        for window, text in (LIGHT, DARK):
            palette = _palette(window, text)
            contrast = _contrast(
                theme.muted_text_color(palette), palette.color(QPalette.Window)
            )
            assert contrast >= 4.5, f"caption unreadable on {window}: {contrast:.2f}"

    def test_subtle_text_is_dimmer_than_muted(self):
        for window, text in (LIGHT, DARK):
            palette = _palette(window, text)
            window_color = palette.color(QPalette.Window)
            muted = _contrast(theme.muted_text_color(palette), window_color)
            subtle = _contrast(theme.subtle_text_color(palette), window_color)
            assert subtle < muted
            assert subtle >= 2.5, f"path hint invisible on {window}: {subtle:.2f}"

    def test_status_colors_stay_readable(self):
        # The hue rides the palette's text color, so it reads on both schemes.
        for window, text in (LIGHT, DARK):
            palette = _palette(window, text)
            window_color = palette.color(QPalette.Window)
            for color in (
                theme.status_ok_color(palette),
                theme.status_bad_color(palette),
            ):
                assert _contrast(color, window_color) >= 3.0, (
                    f"{color.name()} on {window}"
                )


class TestStylesheetsUseThePalette:
    def test_nav_stylesheet_drops_the_hardcoded_light_tint(self):
        sheet = theme.get_settings_nav_stylesheet(_palette(*DARK))
        assert "#fafafa" not in sheet.lower()
        assert "#e0ecf8" not in sheet.lower()
        assert theme.panel_color(_palette(*DARK)).name() in sheet

    def test_nav_selection_uses_the_palette_highlight(self):
        palette = _palette(*LIGHT)
        sheet = theme.get_settings_nav_stylesheet(palette)
        assert palette.color(QPalette.Highlight).name() in sheet
        assert palette.color(QPalette.HighlightedText).name() in sheet
        assert "color: black" not in sheet.lower()

    def test_caption_colors_come_from_the_dialog_not_each_label(self):
        # One re-apply recolors every page, so a live scheme switch can't leave
        # a stale caption behind; the labels themselves carry only their size.
        sheet = theme.get_settings_caption_stylesheet(_palette(*DARK))
        assert theme.CAPTION_OBJECT in sheet and theme.SUBTLE_OBJECT in sheet
        assert theme.muted_text_color(_palette(*DARK)).name() in sheet
