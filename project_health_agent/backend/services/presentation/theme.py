from .constants import (
    DARK, MUTED, HEADER_FILL, HEADER_TEXT, ROW_ALT_FILL,
    RAG_COLORS, PRIORITY_COLORS,
    TITLE_FONT_SIZE,
)

PALETTE = {
    "dark": DARK,
    "muted": MUTED,
    "header_fill": HEADER_FILL,
    "header_text": HEADER_TEXT,
    "row_alt_fill": ROW_ALT_FILL,
}

TITLE_STYLE = {
    "font_size": TITLE_FONT_SIZE,
    "bold": True,
    "color": DARK,
}

BODY_STYLE = {
    "color": DARK,
    "muted_color": MUTED,
}

TABLE_STYLE = {
    "header_fill": HEADER_FILL,
    "header_text": HEADER_TEXT,
    "alt_row_fill": ROW_ALT_FILL,
}


def rag_color(rag_status: str):
    """Return the RGBColor for a given RAG status label."""
    return RAG_COLORS.get(rag_status, DARK)


def priority_color(priority: str):
    """Return the RGBColor for a given priority label."""
    return PRIORITY_COLORS.get(priority, DARK)
