"""UI theme — the single source of colors, fonts, and QSS builders.

NC Flash force-pins the Light palette (``main.py``), so styling is a flat set of
named constants + small QSS builder functions, NOT a theming framework and NOT
a light/dark mode switch of our own. New widget styling should pull colors from
here and, where a stylesheet repeats across widgets, add a builder here instead
of pasting the QSS again. The hex-literal ratchet
(``tests/test_theme_ratchet.py``) keeps inline ``setStyleSheet`` from regrowing.

This lives alongside the older ``utils.constants.get_table_stylesheet``; new
style helpers land here (Phase 6a).

The light pin is a hint to the platform theme, not a guarantee. A hardcoded
light tint with a palette-driven text color paints white on white under a dark
scheme, so neutral tints (panels, captions, rules) come from the live
``QPalette`` — see :func:`panel_color` and friends.
"""

from PySide6.QtGui import QColor, QPalette

# --- Named colors -----------------------------------------------------------
# Neutral hover/press wash used on flat tool buttons (theme-agnostic grey so it
# reads on either palette).
HOVER_WASH = "rgba(128, 128, 128, 0.15)"
HOVER_BORDER = "rgba(128, 128, 128, 0.25)"
PRESSED_WASH = "rgba(128, 128, 128, 0.3)"

# Accent (Windows-blue) used for a checked/toggled tool button.
ACCENT = "#0078d7"
ACCENT_WASH = "rgba(0, 120, 215, 0.15)"
ACCENT_BORDER = "rgba(0, 120, 215, 0.4)"

# Table axis header cell matching the current selection (row/column breakpoint).
AXIS_HIGHLIGHT = ACCENT

# Amber for warning states (e.g. the ECU window's unexpected-disconnect label).
WARNING_AMBER = "#cc6600"

# Muted text for an unavailable reading (e.g. an ECU status card showing N/A).
TEXT_MUTED = "#888"

# Calm informational banner (the ECU window's recovery-mode notice): a steady
# blue, deliberately not the red/amber of a failure.
INFO_BANNER_BG = "#22384f"
INFO_BANNER_BORDER = "#4a7bb0"
INFO_BANNER_TEXT = "#e6eef8"
INFO_TEXT = "#6fa8dc"


def get_info_banner_stylesheet() -> str:
    """QSS for a calm informational banner frame and its labels."""
    return (
        f"QFrame#infoBanner {{ background: {INFO_BANNER_BG}; "
        f"border: 1px solid {INFO_BANNER_BORDER}; border-radius: 6px; }} "
        f"QFrame#infoBanner QLabel {{ color: {INFO_BANNER_TEXT}; border: none; }}"
    )


# --- Table graph (GPU renderer) ----------------------------------------------
# The graph pane is a dark "stage" inside the light app: a vertical gradient
# with light text, so the per-cell table colors pop. sRGB hex; the GPU backend
# converts to linear where pygfx expects it.
GRAPH_STAGE_TOP = "#3a4760"
GRAPH_STAGE_BOTTOM = "#161b27"
GRAPH_FLOOR_GRID = "#56627a"
GRAPH_AXIS = "#c8d0e0"
GRAPH_CELL_EDGE = "#1c2029"
GRAPH_TEXT = "#e8ecf4"
GRAPH_TITLE = "#ffffff"
GRAPH_TEXT_OUTLINE = "#000000"
GRAPH_AMBIENT_LIGHT = "#ffffff"
GRAPH_KEY_LIGHT = "#fff4e0"
GRAPH_FILL_LIGHT = "#cfe0ff"
GRAPH_SPECULAR = "#555555"
GRAPH_MARKER_RING = "#ffffff"
GRAPH_CROSSHAIR = "#ffffff"  # row/column guide through the selected cell
GRAPH_CALLOUT = "#ffffff"  # axis values of the selected cell

# --- Live table cursor (Datalogger values on an open table) -------------------
# Crosshair through the operating point: dark lines on a white halo read on any
# cell color; the dot is magenta, which stands apart from the blue-green-red
# cell colors in the table and the graph. Axis tags are dark chips.
LIVE_CURSOR = "#ff00e6"  # the dot (table) and the marker (graph)
LIVE_CURSOR_LINE = "#000000"
LIVE_CURSOR_HALO = "#ffffff"
LIVE_TAG_BG = "#1c2029"
LIVE_TAG_TEXT = "#ffffff"
LIVE_TAG_OFF = "#ffb340"  # tag text when the value is off the table
LIVE_CURSOR_EDGE = LIVE_CURSOR_LINE  # classic graph marker edge
GRAPH_LIVE_MARKER = LIVE_CURSOR


def get_graph_readout_stylesheet() -> str:
    """Hover readout chip floating over the graph (value under the cursor)."""
    return (
        "QLabel {"
        " background-color: rgba(10, 14, 22, 0.82);"
        f" color: {GRAPH_TEXT};"
        " border: 1px solid rgba(200, 208, 224, 0.35);"
        " border-radius: 6px;"
        " padding: 4px 8px;"
        " font-size: 9pt;"
        "}"
    )


def get_graph_status_stylesheet() -> str:
    """'Preparing graph…' placeholder shown while the GPU warms up."""
    return (
        "QLabel {"
        f" background-color: {GRAPH_STAGE_BOTTOM};"
        f" color: {GRAPH_AXIS};"
        " font-size: 10pt;"
        "}"
    )


# --- Palette-derived neutrals ------------------------------------------------
# Fraction of the way from the window color to the text color: mixing toward TEXT
# darkens a light palette and lightens a dark one, so the shift always contrasts
# with the text it sits behind.
PANEL_MIX = 0.05
RULE_MIX = 0.22
MUTED_MIX = 0.62  # ~#5b5b5b on the light scheme
SUBTLE_MIX = 0.45

# Status text ("Installed" / "Not installed") mixes its hue into the palette's
# text color: a raw green/red disappears on a dark palette.
STATUS_OK_HUE = "#2e9e4f"
STATUS_BAD_HUE = "#d64545"
STATUS_MIX = 0.7

# Search-hit highlight: warm wash with explicit dark text, so the match reads
# whatever the palette's text color is.
SEARCH_HIGHLIGHT_BG = "#fff3cd"
SEARCH_HIGHLIGHT_TEXT = "#1c2029"


def _mix(base: QColor, other: QColor, t: float) -> QColor:
    """Linear RGB mix: ``t`` = 0 gives ``base``, 1 gives ``other``."""
    t = min(max(t, 0.0), 1.0)
    return QColor(
        round(base.red() * (1 - t) + other.red() * t),
        round(base.green() * (1 - t) + other.green() * t),
        round(base.blue() * (1 - t) + other.blue() * t),
    )


def _tint(palette: QPalette, t: float) -> QColor:
    """Window color shifted ``t`` of the way toward the palette's text color."""
    return _mix(palette.color(QPalette.Window), palette.color(QPalette.Text), t)


def panel_color(palette: QPalette) -> QColor:
    """A sidebar/panel wash, one subtle step off the window color."""
    return _tint(palette, PANEL_MIX)


def rule_color(palette: QPalette) -> QColor:
    """Separator rules between sections."""
    return _tint(palette, RULE_MIX)


def muted_text_color(palette: QPalette) -> QColor:
    """Secondary text (setting descriptions, result counts)."""
    return _tint(palette, MUTED_MIX)


def subtle_text_color(palette: QPalette) -> QColor:
    """Tertiary text (paths, hints) — dimmer than :func:`muted_text_color`."""
    return _tint(palette, SUBTLE_MIX)


def _status_tint(palette: QPalette, hue: str) -> QColor:
    return _mix(palette.color(QPalette.Text), QColor(hue), STATUS_MIX)


def status_ok_color(palette: QPalette) -> QColor:
    """Green-ish text that still reads against the window color."""
    return _status_tint(palette, STATUS_OK_HUE)


def status_bad_color(palette: QPalette) -> QColor:
    """Red-ish text that still reads against the window color."""
    return _status_tint(palette, STATUS_BAD_HUE)


def get_settings_nav_stylesheet(palette: QPalette) -> str:
    """QSS for the settings dialog's navigation tree (the left sidebar)."""
    highlight = palette.color(QPalette.Highlight)
    highlighted_text = palette.color(QPalette.HighlightedText)
    return (
        f"QTreeWidget {{ border: none; outline: none; font-size: 12px; "
        f"border-right: 1px solid {rule_color(palette).name()}; "
        f"background: {panel_color(palette).name()}; }}"
        "QTreeWidget::item { padding: 3px 8px; border-radius: 3px; margin: 1px 4px; }"
        f"QTreeWidget::item:selected {{ background: {highlight.name()}; "
        f"color: {highlighted_text.name()}; }}"
        f"QTreeWidget::item:hover:!selected {{ background: {HOVER_WASH}; }}"
    )


def get_settings_search_stylesheet(palette: QPalette) -> str:
    """QSS for the settings search field."""
    return (
        f"QLineEdit {{ padding: 5px 8px; border: 1px solid {rule_color(palette).name()}; "
        "border-radius: 4px; font-size: 12px; }"
        f"QLineEdit:focus {{ border-color: {ACCENT}; }}"
    )


def get_settings_title_stylesheet(palette: QPalette) -> str:
    """QSS for the page title at the top of a settings page."""
    return (
        "font-size: 14px; font-weight: 600; padding-bottom: 6px; "
        f"border-bottom: 1px solid {rule_color(palette).name()}; margin-bottom: 4px;"
    )


#: Object names for the settings dialog's secondary labels. Their color comes
#: from :func:`get_settings_caption_stylesheet` on the dialog, so one re-apply
#: recolors every page; each label keeps only its size/padding.
CAPTION_OBJECT = "settingsCaption"
SUBTLE_OBJECT = "settingsSubtle"


def get_settings_caption_stylesheet(palette: QPalette) -> str:
    """QSS for the settings dialog: colors only, keyed by caption object name."""
    return (
        f"QLabel#{CAPTION_OBJECT} {{ color: {muted_text_color(palette).name()}; }}"
        f" QLabel#{SUBTLE_OBJECT} {{ color: {subtle_text_color(palette).name()}; }}"
    )


def get_toolbar_stylesheet(checked: bool = False) -> str:
    """QSS for the app's flat icon toolbars (main / table / compare windows).

    Args:
        checked: include a ``:checked`` rule (accent wash) for toolbars that have
            checkable buttons, e.g. the table window's graph toggle.
    """
    base = f"""
            QToolBar {{
                spacing: 1px;
                padding: 1px 4px;
                border: none;
            }}
            QToolButton {{
                padding: 3px;
                border: 1px solid transparent;
                border-radius: 3px;
            }}
            QToolButton:hover {{
                background: {HOVER_WASH};
                border: 1px solid {HOVER_BORDER};
            }}
            QToolButton:pressed {{
                background: {PRESSED_WASH};
            }}
    """
    if checked:
        base += f"""
            QToolButton:checked {{
                background: {ACCENT_WASH};
                border: 1px solid {ACCENT_BORDER};
            }}
    """
    return base
