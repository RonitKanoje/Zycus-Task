import pandas as pd

SCHEMA_MAPPING = {
    "project_manager":  ["Project Manager"],
    "task_name":        ["Task Name"],
    "phase_milestone":  ["Phase/Milestone"],
    "status":           ["Status"],
    "pct_complete":     ["% Complete"],

    "start_date":       ["Start Date"],
    "end_date":         ["End Date"],

    "baseline_start":   ["Baseline Start", "Baseline Start2", "Baseline Start Date"],
    "baseline_finish":  ["Baseline Finish", "Baseline Finish2", "Baseline End Date"],

    "variance":         ["Variance", "Variance2"],

    "hierarchy_level":  ["Level", "Ancestors"],

    "comments":         ["Comments", "Status Comment"],
    "duration":         ["Duration"],
    "total_float":      ["Total Float"],
    "critical":         ["Critical ?"],
    "on_hold":          ["On Hold?"],
    "predecessors":     ["Predecessors"],
    "assigned_to":      ["Assigned To"],
    "known_rag":        ["RAG"],
}

DATE_FIELDS = {"start_date", "end_date", "baseline_start", "baseline_finish"}

REQUIRED_FIELDS = ["task_name", "status", "start_date", "end_date"]

BLOCKER_KEYWORDS = ["blocked", "pending", "waiting", "delay", "hold", "dependency"]

RAG_ORDER = {
    "Green": 0,
    "Amber": 1,
    "Red": 2
}

SCORABLE = {
    "Green",
    "Amber",
    "Red"
}
