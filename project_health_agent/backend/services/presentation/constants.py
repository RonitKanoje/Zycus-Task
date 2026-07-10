"""
Shared constants for the presentation package.

All magic numbers, colour palettes, layout dimensions, and per-slide
limits live here so every other module can import them from a single
source of truth.
"""
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

# ── Slide canvas ─────────────────────────────────────────────────────────────
SLIDE_W = Inches(10)
SLIDE_H = Inches(7.5)
MARGIN = Inches(0.5)
CONTENT_W = SLIDE_W - 2 * MARGIN          # 9"

# ── Title box geometry (shared by every slide) ────────────────────────────────
TITLE_BOX = dict(
    left=Inches(0.5),
    top=Inches(0.3),
    width=Inches(9),
    height=Inches(0.9),
)

# ── Vertical anchors ──────────────────────────────────────────────────────────
CONTENT_TOP = Inches(1.4)                  # body starts here on every slide
CONTENT_BOTTOM = Inches(7.0)               # nothing should render past this

# ── Typography ────────────────────────────────────────────────────────────────
TITLE_FONT_SIZE = Pt(26)

# ── Slide layout indices (as defined in the default pptx template) ────────────
BLANK_LAYOUT = 6
TITLE_ONLY_LAYOUT = 5

# ── Per-slide content limits ──────────────────────────────────────────────────
MAX_PHASES = 7
MAX_CRITICAL_TASKS = 5
MAX_TRENDS = 5
MAX_RECOMMENDATIONS = 5

# ── Colour palette ────────────────────────────────────────────────────────────
DARK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x5B, 0x6B, 0x7B)
HEADER_FILL = RGBColor(0x21, 0x3A, 0x56)
HEADER_TEXT = RGBColor(0xFF, 0xFF, 0xFF)
ROW_ALT_FILL = RGBColor(0xF2, 0xF5, 0xF8)

# ── RAG colour mappings ───────────────────────────────────────────────────────
RAG_COLORS = {
    "Green": RGBColor(0, 150, 70),
    "Amber": RGBColor(200, 140, 0),
    "Red": RGBColor(196, 43, 43),
    "Insufficient Data": RGBColor(120, 120, 120),
    "Not Due": RGBColor(120, 120, 120),
}

RAG_HEX = {
    "Green": "#00B050",
    "Amber": "#E6A000",
    "Red": "#D62728",
    "Insufficient Data": "#808080",
    "Not Due": "#808080",
}

PRIORITY_COLORS = {
    "High": RGBColor(196, 43, 43),
    "Medium": RGBColor(200, 140, 0),
    "Low": RGBColor(90, 90, 90),
}

# ── Chart dimensions (inches) — kept in sync between charts.py and slides.py ─
CHART_W_IN = 4.25
CHART_H_IN = 3.1

# ── Table column widths (inches) ──────────────────────────────────────────────
PHASE_TABLE_COL_WIDTHS = [2.2, 0.7, 0.8, 5.3]
RISKS_TABLE_COL_WIDTHS = [2.2, 0.7, 0.8, 5.3]

# ── Default text-truncation limits ───────────────────────────────────────────
MAX_CHARS_CELL = 170
MAX_CHARS_TITLE = 90
MAX_CHARS_SUMMARY = 750
MAX_CHARS_BULLET = 180
MAX_CHARS_REC_ACTION = 80
MAX_CHARS_REC_PROBLEM = 60
MAX_CHARS_REC_IMPACT = 45
MAX_CHARS_REC_OUTCOME = 80
