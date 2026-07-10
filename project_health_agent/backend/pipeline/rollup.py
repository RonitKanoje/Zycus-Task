import pandas as pd
import numpy as np
from collections import defaultdict
from project_health_agent.backend.pipeline.config import SCORABLE

def build_children_lookup(df):
    children_of = defaultdict(list)
    for task_id, parent_id in df["parent_task_id"].items():
        if pd.notna(parent_id):
            children_of[parent_id].append(task_id)
    return children_of

def initialize_leaf_node(task_id, leaf_rag, leaf_score, leaf_reason, rollup_rag, rollup_score, rollup_reason):
    rollup_rag[task_id] = leaf_rag.get(
        task_id,
        "Insufficient Data"
    )
    rollup_score[task_id] = leaf_score.get(task_id)
    rollup_reason[task_id] = leaf_reason.get(
        task_id,
        ""
    )

def get_scorable_children(task_id, children_of, rollup_rag, scorable_set):
    children = children_of.get(task_id, [])
    scorable = [
        c
        for c in children
        if rollup_rag.get(c) in scorable_set
    ]
    return children, scorable

def apply_hard_override(task_id, scorable_children, df, rollup_rag, rollup_score):
    forced_red = [
        c
        for c in scorable_children
        if (
            rollup_rag[c] == "Red"
            and
            (
                df.loc[c, "is_critical"]
                or
                df.loc[c, "is_blocked"]
            )
        )
    ]

    if not forced_red:
        return None

    names = [
        df.loc[c, "task_name"]
        for c in forced_red[:2]
    ]

    return {
        "rag": "Red",
        "score": min(
            rollup_score[c]
            for c in forced_red
        ),
        "reason": "Critical/blocked task(s) are Red: " + ", ".join(names)
    }

def compute_weighted_score(scorable_children, df, rollup_score):
    scores = []
    weights = []

    for child in scorable_children:
        score = rollup_score[child]
        if score is None or pd.isna(score):
            continue

        status = df.loc[child, "status"]
        if status == "Completed":
            weight = 0.25
        elif status == "In Progress":
            weight = 1.25
        elif status == "On Hold":
            weight = 1.50
        else:
            weight = 1.0

        scores.append(score)
        weights.append(weight)

    if not scores:
        return None

    weighted_avg = np.average(
        scores,
        weights=weights
    )

    worst_score = min(scores)

    final_score = (0.70 * weighted_avg + 0.30 * worst_score)

    weakest = min(scorable_children,key=lambda x: rollup_score[x])

    return {
        "score": round(final_score, 2),
        "weakest": weakest,
        "count": len(scores)
    }

def assign_rollup_rag(score):
    if score >= 90:
        return "Green"
    elif score >= 70:
        return "Amber"
    return "Red"

def rollup(canonical_df, scored_df, scorable_set=SCORABLE):
    df = canonical_df.set_index("task_id", drop=False).copy()

    leaf_rag = scored_df.set_index("task_id")["rag"].to_dict()
    leaf_score = scored_df.set_index("task_id")["score"].to_dict()
    leaf_reason = scored_df.set_index("task_id")["reasons"].to_dict()

    children_of = build_children_lookup(df)

    rollup_rag = {}
    rollup_score = {}
    rollup_reason = {}

    for task_id in reversed(df.index.tolist()):
        if df.loc[task_id, "is_leaf_node"]:
            initialize_leaf_node(
                task_id, leaf_rag, leaf_score, leaf_reason,
                rollup_rag, rollup_score, rollup_reason
            )
            continue

        _, scorable_children = get_scorable_children(
            task_id, children_of, rollup_rag, scorable_set
        )

        if not scorable_children:
            rollup_rag[task_id] = "Not Due"
            rollup_score[task_id] = np.nan
            rollup_reason[task_id] = "No in-scope (due) sub-items yet."
            continue

        override = apply_hard_override(
            task_id, scorable_children, df, rollup_rag, rollup_score
        )

        if override:
            rollup_rag[task_id] = override["rag"]
            rollup_score[task_id] = override["score"]
            rollup_reason[task_id] = override["reason"]
            continue

        result = compute_weighted_score(
            scorable_children, df, rollup_score
        )

        if result is None:
            rollup_rag[task_id] = "Not Due"
            rollup_score[task_id] = np.nan
            rollup_reason[task_id] = "No scorable tasks."
            continue

        rag = assign_rollup_rag(result["score"])
        rollup_rag[task_id] = rag
        rollup_score[task_id] = result["score"]
        weakest = result["weakest"]

        rollup_reason[task_id] = (
            f"{rag} — weighted health score across "
            f"{result['count']} task(s). "
            f"Weakest task: "
            f"'{df.loc[weakest,'task_name']}' "
            f"({rollup_rag[weakest]})."
        )

    df["rollup_rag"] = df.index.map(rollup_rag)
    df["rollup_score"] = df.index.map(rollup_score)
    df["rollup_reason"] = df.index.map(rollup_reason)

    return df.reset_index(drop=True)
