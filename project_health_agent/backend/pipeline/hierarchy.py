import pandas as pd
from collections import defaultdict

def build_project_tree(df):
    df = df.copy()

    parent_of = {}
    children_of = defaultdict(list)

    stack = {}
    level0_nodes = []

    for _, row in df.iterrows():
        task_id = row["task_id"]
        depth = row["hierarchy_level"]

        parent = stack.get(depth - 1)

        if depth == 0:
            level0_nodes.append(task_id)
            if len(level0_nodes) > 1:
                parent = level0_nodes[0]

        parent_of[task_id] = parent

        if parent is not None:
            children_of[parent].append(task_id)

        stack[depth] = task_id

        remove = [d for d in stack if d > depth]
        for d in remove:
            del stack[d]

    df["parent_task_id"] = df["task_id"].map(parent_of)

    df["children_count"] = (
        df["task_id"]
        .map(lambda x: len(children_of.get(x, [])))
    )

    df["is_leaf_node"] = df["children_count"] == 0
    df["should_score"] = df["is_leaf_node"]

    return df
