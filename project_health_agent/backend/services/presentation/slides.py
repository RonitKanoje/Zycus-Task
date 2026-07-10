import datetime
from pptx.util import Inches, Pt
from .constants import (
    BLANK_LAYOUT, TITLE_ONLY_LAYOUT,
    CONTENT_W, CONTENT_TOP,
    MUTED, DARK,
    MAX_PHASES, MAX_CRITICAL_TASKS, MAX_TRENDS, MAX_RECOMMENDATIONS,
    PHASE_TABLE_COL_WIDTHS, RISKS_TABLE_COL_WIDTHS,
    MAX_CHARS_SUMMARY, MAX_CHARS_BULLET,
    MAX_CHARS_REC_ACTION, MAX_CHARS_REC_PROBLEM,
    MAX_CHARS_REC_IMPACT, MAX_CHARS_REC_OUTCOME,
    CHART_W_IN, CHART_H_IN,
)
from .utils import (
    add_slide, set_title_style, add_body_textbox, set_paragraph,
    add_bullet_list, style_table, set_cell_text, truncate_text, fit_text,
)
from .theme import rag_color, priority_color
from .charts import generate_rag_chart, generate_status_chart


# ── Slide 1: Executive Overview ───────────────────────────────────────────────

def add_title_slide(prs, proj_summary: dict, llm_narratives: dict) -> None:
    """Slide 1 - Executive Overview."""
    slide = add_slide(prs, BLANK_LAYOUT)

    project_name = proj_summary.get("project_name", "Project")
    set_title_style(
        slide,
        f"Executive Overview: {project_name}",
        max_chars=70,
        use_placeholder=False,
    )

    # Report date + overall health line
    _, tf = add_body_textbox(slide, Inches(0.5), Inches(1.35), CONTENT_W, Inches(0.5))
    date_str = datetime.date.today().strftime("%B %d, %Y")
    rag = proj_summary.get("rag", "Unknown")
    score = proj_summary.get("score")
    score_str = f"{score:.1f}" if isinstance(score, (int, float)) else "N/A"

    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = f"Report Date: {date_str}      Overall Health: "
    r1.font.size = Pt(14)
    r1.font.color.rgb = MUTED
    r2 = p.add_run()
    r2.text = f"{rag}"
    r2.font.size = Pt(14)
    r2.font.bold = True
    r2.font.color.rgb = rag_color(rag)
    r3 = p.add_run()
    r3.text = f"  (Score: {score_str})"
    r3.font.size = Pt(14)
    r3.font.color.rgb = MUTED

    # "Executive Summary" label
    _, label_tf = add_body_textbox(slide, Inches(0.5), Inches(2.0), CONTENT_W, Inches(0.4))
    set_paragraph(label_tf.paragraphs[0], "Executive Summary", size=Pt(15), bold=True, color=DARK)

    # Executive summary body - capped length + tiered font
    summary_text = truncate_text(
        llm_narratives.get("executive_summary", "No summary provided."),
        MAX_CHARS_SUMMARY,
    )
    _, body_tf = add_body_textbox(slide, Inches(0.5), Inches(2.45), CONTENT_W, Inches(4.3))
    body_tf.word_wrap = True
    set_paragraph(
        body_tf.paragraphs[0],
        summary_text,
        size=fit_text(summary_text, 18, 15, 13, 200, 500),
        color=DARK,
    )


# ── Slide 2: Project Health Dashboard ────────────────────────────────────────

def add_dashboard_slide(prs, proj_summary: dict, charts_data: dict) -> None:
    """Slide 2 - Project Health Dashboard with charts and KPI line."""
    slide = add_slide(prs, TITLE_ONLY_LAYOUT)
    set_title_style(slide, "Project Health Dashboard")

    chart_w = Inches(CHART_W_IN)
    chart_h = Inches(CHART_H_IN)
    rag_img = generate_rag_chart(charts_data.get("rag_distribution", {}))
    status_img = generate_status_chart(charts_data.get("status_distribution", {}))

    slide.shapes.add_picture(rag_img, Inches(0.5), CONTENT_TOP, width=chart_w, height=chart_h)
    slide.shapes.add_picture(status_img, Inches(5.25), CONTENT_TOP, width=chart_w, height=chart_h)

    # KPI textbox sits safely below both charts - no overlap
    kpi_top = CONTENT_TOP + chart_h + Inches(0.25)
    _, tf = add_body_textbox(slide, Inches(0.5), kpi_top, CONTENT_W, Inches(1.4))

    rag = proj_summary.get("rag", "Unknown")
    score = proj_summary.get("score")
    score_str = f"{score:.1f}" if isinstance(score, (int, float)) else "N/A"

    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = "Overall Project RAG: "
    r1.font.size = Pt(15)
    r1.font.color.rgb = MUTED
    r2 = p.add_run()
    r2.text = rag
    r2.font.size = Pt(15)
    r2.font.bold = True
    r2.font.color.rgb = rag_color(rag)
    r3 = p.add_run()
    r3.text = f"   |   Score: {score_str} / 100"
    r3.font.size = Pt(15)
    r3.font.color.rgb = MUTED

    p2 = tf.add_paragraph()
    set_paragraph(
        p2,
        "KPIs are driven by task float, completion delays, and blocking dependencies.",
        size=Pt(12),
        color=MUTED,
    )
    p2.space_before = Pt(6)


# ── Slide 3: Phase Health Analysis ───────────────────────────────────────────

def add_phase_health_slide(prs, phase_summary: list) -> None:
    """Slide 3 - Phase Health Analysis table."""
    slide = add_slide(prs, TITLE_ONLY_LAYOUT)
    set_title_style(slide, "Phase Health Analysis")

    phases = sorted(
        phase_summary or [],
        key=lambda x: x.get("rollup_score", 100) if x.get("rollup_score") is not None else 100,
    )[:MAX_PHASES]

    if not phases:
        _, tf = add_body_textbox(slide, Inches(0.5), CONTENT_TOP, CONTENT_W, Inches(1))
        set_paragraph(tf.paragraphs[0], "No phase data available.", color=MUTED)
        return

    rows, cols = len(phases) + 1, 4
    table_shape = slide.shapes.add_table(rows, cols, Inches(0.5), CONTENT_TOP, CONTENT_W, Inches(0.1))
    table = table_shape.table

    headers = ["Phase", "Score", "RAG", "Reason"]
    for c, h in enumerate(headers):
        table.cell(0, c).text = h

    for r, phase in enumerate(phases, start=1):
        set_cell_text(table.cell(r, 0), phase.get("task_name", ""), max_chars=60)
        score = phase.get("rollup_score")
        set_cell_text(table.cell(r, 1), f"{score:.0f}" if score is not None else "N/A", max_chars=10)
        set_cell_text(table.cell(r, 2), phase.get("rollup_rag", ""), max_chars=20)
        set_cell_text(table.cell(r, 3), phase.get("rollup_reason", ""), max_chars=140)

    style_table(table, col_widths_in=PHASE_TABLE_COL_WIDTHS)


# ── Slide 4: Critical Risks & Blockers ───────────────────────────────────────

def add_critical_risks_slide(prs, critical_tasks: list) -> None:
    """Slide 4 - Critical Risks & Blockers table."""
    slide = add_slide(prs, TITLE_ONLY_LAYOUT)
    set_title_style(slide, "Critical Risks & Blockers")

    tasks = (critical_tasks or [])[:MAX_CRITICAL_TASKS]

    if not tasks:
        _, tf = add_body_textbox(slide, Inches(0.5), CONTENT_TOP, CONTENT_W, Inches(1))
        set_paragraph(tf.paragraphs[0], "No critical risks identified.", color=MUTED)
        return

    rows, cols = len(tasks) + 1, 4
    table_shape = slide.shapes.add_table(rows, cols, Inches(0.5), CONTENT_TOP, CONTENT_W, Inches(0.1))
    table = table_shape.table

    headers = ["Task", "Delay", "Float", "Reason"]
    for c, h in enumerate(headers):
        table.cell(0, c).text = h

    for r, task in enumerate(tasks, start=1):
        set_cell_text(table.cell(r, 0), task.get("task_name", ""), max_chars=60)
        delay = task.get("delay_days")
        set_cell_text(table.cell(r, 1), f"{delay:.0f}d" if delay is not None else "0d", max_chars=10)
        float_val = task.get("total_float")
        set_cell_text(table.cell(r, 2), f"{float_val:.0f}d" if float_val is not None else "0d", max_chars=10)
        set_cell_text(table.cell(r, 3), task.get("reasons", ""), max_chars=140)

    style_table(table, col_widths_in=RISKS_TABLE_COL_WIDTHS)


# ── Slide 5: Cross-Project Trends ─────────────────────────────────────────────

def add_trends_slide(prs, llm_narratives: dict) -> None:
    """Slide 5 - Cross-Project Trends bullet list."""
    slide = add_slide(prs, TITLE_ONLY_LAYOUT)
    set_title_style(slide, "Cross-Project Trends")

    trends = llm_narratives.get("cross_project_trends", []) or []
    _, tf = add_body_textbox(slide, Inches(0.5), CONTENT_TOP, CONTENT_W, Inches(5.4))

    if not trends:
        set_paragraph(tf.paragraphs[0], "No clear trends identified.", color=MUTED)
        return

    intro = tf.paragraphs[0]
    set_paragraph(intro, "Identified Patterns and Bottlenecks", size=Pt(15), bold=True, color=DARK)
    intro.space_after = Pt(12)

    _, list_tf = add_body_textbox(slide, Inches(0.5), Inches(1.9), CONTENT_W, Inches(4.9))
    add_bullet_list(list_tf, trends, max_items=MAX_TRENDS, item_max_chars=MAX_CHARS_BULLET)


# ── Slide 6: Recommendations ─────────────────────────────────────────────────

def add_recommendations_slide(prs, llm_narratives: dict) -> None:
    """Slide 6 - Recommendations with priority tags."""
    slide = add_slide(prs, TITLE_ONLY_LAYOUT)
    set_title_style(slide, "Recommendations")

    recs = (llm_narratives.get("executive_recommendations", []) or [])[:MAX_RECOMMENDATIONS]
    _, tf = add_body_textbox(slide, Inches(0.5), CONTENT_TOP, CONTENT_W, Inches(5.5))

    if not recs:
        set_paragraph(tf.paragraphs[0], "No specific recommendations.", color=MUTED)
        return

    first = True
    for rec in recs:
        priority = rec.get("priority", "Medium")
        action = truncate_text(rec.get("suggested_action", ""), MAX_CHARS_REC_ACTION)
        problem = truncate_text(rec.get("problem", ""), MAX_CHARS_REC_PROBLEM)
        impact = truncate_text(rec.get("impact", ""), MAX_CHARS_REC_IMPACT)
        outcome = truncate_text(rec.get("expected_outcome", ""), MAX_CHARS_REC_OUTCOME)

        p1 = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p1.text = ""
        r_tag = p1.add_run()
        r_tag.text = f"[{priority}] "
        r_tag.font.size = Pt(13)
        r_tag.font.bold = True
        r_tag.font.color.rgb = priority_color(priority)
        r_action = p1.add_run()
        r_action.text = action
        r_action.font.size = Pt(13)
        r_action.font.bold = True
        r_action.font.color.rgb = DARK
        p1.space_before = Pt(6)
        p1.space_after = Pt(1)

        p2 = tf.add_paragraph()
        set_paragraph(p2, f"Problem: {problem} | Impact: {impact}", size=Pt(10), color=MUTED, level=1)
        p2.space_after = Pt(1)

        p3 = tf.add_paragraph()
        set_paragraph(p3, f"Expected Outcome: {outcome}", size=Pt(10), color=MUTED, level=1)
        p3.space_after = Pt(4)
