import io
from pptx import Presentation
from .constants import SLIDE_W, SLIDE_H
from .slides import (
    add_title_slide,
    add_dashboard_slide,
    add_phase_health_slide,
    add_critical_risks_slide,
    add_trends_slide,
    add_recommendations_slide,
)


def generate_pptx_from_json(json_data: dict, llm_narratives: dict) -> io.BytesIO:
    """
    Build a six-slide executive PPTX from structured JSON data and LLM narratives.

    Parameters
    ----------
    json_data : dict
        Structured analysis output containing project_summary, phase_summary,
        critical_tasks, and charts keys.
    llm_narratives : dict
        LLM-generated text for executive_summary, cross_project_trends,
        and executive_recommendations.

    Returns
    -------
    io.BytesIO
        In-memory PPTX byte stream, ready to be streamed or saved.
    """
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    proj_summary = json_data.get("project_summary", {})
    phase_summary = json_data.get("phase_summary", [])
    critical_tasks = json_data.get("critical_tasks", [])
    charts_data = json_data.get("charts", {})

    add_title_slide(prs, proj_summary, llm_narratives)         # 1. Executive Overview
    add_dashboard_slide(prs, proj_summary, charts_data)        # 2. Project Health Dashboard
    add_phase_health_slide(prs, phase_summary)                 # 3. Phase Health Analysis
    add_critical_risks_slide(prs, critical_tasks)              # 4. Critical Risks
    add_trends_slide(prs, llm_narratives)                      # 5. Cross-Project Trends
    add_recommendations_slide(prs, llm_narratives)             # 6. Recommendations

    ppt_stream = io.BytesIO()
    prs.save(ppt_stream)
    ppt_stream.seek(0)
    return ppt_stream
