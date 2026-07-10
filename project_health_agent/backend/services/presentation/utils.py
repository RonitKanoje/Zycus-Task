from pptx.util import Inches, Pt
from pptx.enum.text import MSO_ANCHOR
from .constants import (
    DARK, MUTED, HEADER_FILL, HEADER_TEXT, ROW_ALT_FILL,
    TITLE_BOX, TITLE_FONT_SIZE,
)


# Text helpers
def truncate_text(text, max_chars=280):
    """Truncate on a word boundary and append an ellipsis, never mid-word."""
    text = "" if text is None else str(text)
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars].rsplit(" ", 1)[0]
    return cut.rstrip(",.;:- ") + "…"


def fit_text(text, short_pt=22, medium_pt=18, long_pt=14,
             short_max=80, medium_max=220):
    """Tiered font sizing so longer strings get smaller fonts."""
    n = len(text or "")
    if n <= short_max:
        return Pt(short_pt)
    if n <= medium_max:
        return Pt(medium_pt)
    return Pt(long_pt)


# Shape / TextFrame helpers
def style_textbox(text_frame, margin=Inches(0.05)):
    """Word-wrap + tight, consistent margins on every textbox."""
    text_frame.word_wrap = True
    text_frame.margin_left = margin
    text_frame.margin_right = margin
    text_frame.margin_top = margin
    text_frame.margin_bottom = margin


def add_slide(prs, layout_index):
    """Add and return a new slide using the given layout index."""
    return prs.slides.add_slide(prs.slide_layouts[layout_index])


def set_title_style(slide, text, max_chars=90, use_placeholder=True):
    """Apply a single fixed title box/style to any slide."""
    text = truncate_text(text, max_chars)
    if use_placeholder and slide.shapes.title is not None:
        title_shape = slide.shapes.title
        title_shape.left = TITLE_BOX["left"]
        title_shape.top = TITLE_BOX["top"]
        title_shape.width = TITLE_BOX["width"]
        title_shape.height = TITLE_BOX["height"]
        tf = title_shape.text_frame
    else:
        box = slide.shapes.add_textbox(**TITLE_BOX)
        title_shape = box
        tf = box.text_frame

    tf.clear()
    style_textbox(tf)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    run.font.size = TITLE_FONT_SIZE
    run.font.bold = True
    run.font.color.rgb = DARK
    return title_shape


def add_body_textbox(slide, left, top, width, height):
    """Add a word-wrapped textbox and return (shape, text_frame)."""
    box = slide.shapes.add_textbox(left, top, width, height)
    style_textbox(box.text_frame)
    return box, box.text_frame


def set_paragraph(paragraph, text, size=None, color=None, bold=False, level=0):
    """Set text, font size (auto if None), colour, bold, and indent level."""
    if color is None:
        color = DARK
    paragraph.text = text
    paragraph.level = level
    for run in paragraph.runs:
        run.font.size = size or fit_text(text)
        run.font.color.rgb = color
        run.font.bold = bold
    return paragraph


def add_bullet_list(text_frame, items, max_items=5,
                    item_max_chars=180, font_size=None):
    """Render a capped, truncated bullet list into text_frame."""
    items = list(items)[:max_items]
    if not items:
        set_paragraph(text_frame.paragraphs[0], "None identified.", color=MUTED)
        return
    size = font_size or (Pt(16) if len(items) <= 3 else Pt(14))
    first = True
    for item in items:
        p = text_frame.paragraphs[0] if first else text_frame.add_paragraph()
        first = False
        set_paragraph(p, "•  " + truncate_text(item, item_max_chars), size=size)
        p.space_after = Pt(10)


# Table helper
def style_table(table, col_widths_in, header_font=Pt(11), body_font=Pt(10.5),
                header_row_h=0.45, body_row_h=0.62):
    """One consistent look for every table in the deck."""
    for i, w in enumerate(col_widths_in):
        table.columns[i].width = Inches(w)
    for r_idx, row in enumerate(table.rows):
        row.height = Inches(header_row_h if r_idx == 0 else body_row_h)
        for cell in row.cells:
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.07)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            for p in tf.paragraphs:
                for run in p.runs:
                    run.font.size = header_font if r_idx == 0 else body_font
                    run.font.bold = (r_idx == 0)
                    run.font.color.rgb = HEADER_TEXT if r_idx == 0 else DARK
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = HEADER_FILL
            elif r_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = ROW_ALT_FILL


def set_cell_text(cell, text, max_chars=170):
    """Truncate and set text in a table cell."""
    cell.text = truncate_text(text, max_chars)
