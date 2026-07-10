import pandas as pd
import numpy as np

def evaluate_completed_task(row):
    if row["status"] not in ("Completed", "Not Applicable"):
        return None

    if row["status"] == "Completed" and pd.notna(row["schedule_slip_days"]) and row["schedule_slip_days"] < 0:
        late_by = abs(row["schedule_slip_days"])
        penalty = min(35, late_by * 1.5)
        score = max(65, 100 - penalty)
        rag = "Green" if score >= 90 else ("Amber" if score >= 70 else "Red")
        return {"rag": rag, "score": score,
                "reasons": f"Completed, but finished {late_by:.0f} day(s) behind baseline."}

    return {"rag": "Green", "score": 100, "reasons": f"Task is marked '{row['status']}'."}

def validate_schedule(row, as_of_date):
    if (
        pd.notna(row["start_date"])
        and row["start_date"] > as_of_date
    ):
        return {
            "rag": "Not Due",
            "score": np.nan,
            "reasons": "Task has not started yet as of the report date."
        }

    if (
        pd.isna(row["start_date"])
        or
        pd.isna(row["end_date"])
    ):
        return {
            "rag": "Insufficient Data",
            "score": np.nan,
            "reasons": "Start/End dates missing — cannot assess."
        }
    return None

def score_progress(row, score, reasons):
    if pd.notna(row["pct_complete_gap"]):
        gap = row["pct_complete_gap"]
        if gap > 0.25:
            score -= 30
            reasons.append(
                f"Only {row['pct_complete']*100:.0f}% complete "
                f"vs expected ~{row['expected_pct_complete']*100:.0f}%."
            )
        elif gap > 0.10:
            score -= 15
            reasons.append(
                f"Slightly behind expected progress "
                f"({row['pct_complete']*100:.0f}% vs "
                f"~{row['expected_pct_complete']*100:.0f}%)."
            )
    return score

def score_blockers(row, score, reasons):
    if row["is_blocked"]:
        score -= 40
        reasons.append(
            "Task is blocked/on hold"
            +
            (
                f": {row['comments']}"
                if pd.notna(row["comments"])
                else "."
            )
        )
    return score

def calculate_delay_penalty(effective_delay, float_d, is_critical, slip_float_ratio):
    if pd.notna(float_d) and float_d <= 0:
        return (
            60,
            f"{effective_delay:.0f} day(s) delayed on a ZERO-FLOAT task."
        )

    if is_critical:
        return (
            50,
            f"{effective_delay:.0f} day(s) delayed on a critical-path task."
        )

    if slip_float_ratio >= 1:
        return (
            40,
            f"{effective_delay:.0f} day(s) delayed beyond available float."
        )
    elif slip_float_ratio >= 0.5:
        return (
            20,
            f"{effective_delay:.0f} day(s) delayed using over half the float."
        )

    float_val = float_d if pd.notna(float_d) else 1
    penalty = max(5, min(15, 15 - (float_val / 20)))

    return (
        penalty,
        f"{effective_delay:.0f} day(s) delayed within available float."
    )

def score_delay(row, score, reasons, as_of_date):
    baseline_delay = (
        row["delay_days"]
        if pd.notna(row["delay_days"])
        else 0
    )
    current_overdue = (
        max(0, (as_of_date - row["end_date"]).days)
        if pd.notna(row["end_date"])
        else 0
    )
    effective_delay = max(
        baseline_delay,
        current_overdue
    )
    float_d = row["total_float"]

    if effective_delay > 0:
        penalty, reason = calculate_delay_penalty(
            effective_delay=effective_delay,
            float_d=float_d,
            is_critical=row["is_critical"],
            slip_float_ratio=row["slip_float_ratio"]
        )
        score -= penalty
        reasons.append(reason)
        if current_overdue > baseline_delay:
            reasons.append(
                f"Currently {current_overdue:.0f} day(s) past planned finish."
            )
    elif row["is_critical"]:
        reasons.append(
            "Critical-path task with no current schedule slip."
        )

    return score, effective_delay, float_d

def score_dependencies(row, score, reasons):
    if row["dependency_count"] > 3:
        score -= 5
        reasons.append(
            f"{row['dependency_count']} upstream dependencies increase cascade risk."
        )
    return score

def assign_rag(score, effective_delay, float_d):
    score = max(0, min(100, score))
    if score >= 90:
        rag = "Green"
    elif score >= 70:
        rag = "Amber"
    else:
        rag = "Red"

    if (
        effective_delay > 0
        and pd.notna(float_d)
        and float_d <= 0
    ):
        rag = "Red"

    return rag, score

def score_task_row(row, as_of_date):
    completed = evaluate_completed_task(row)
    if completed is not None:
        return pd.Series(completed)

    validation = validate_schedule(row, as_of_date)
    if validation is not None:
        return pd.Series(validation)

    score = 100
    reasons = []

    score = score_progress(row, score, reasons)
    score = score_blockers(row, score, reasons)

    score, effective_delay, float_d = score_delay(
        row,
        score,
        reasons,
        as_of_date
    )

    score = score_dependencies(row, score, reasons)

    rag, score = assign_rag(
        score,
        effective_delay,
        float_d
    )

    if not reasons:
        reasons.append(
            "On track: progress aligns with schedule, no blockers, adequate float."
        )

    return pd.Series({
        "rag": rag,
        "score": score,
        "reasons": " | ".join(reasons)
    })
