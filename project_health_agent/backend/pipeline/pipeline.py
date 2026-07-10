import pandas as pd
from project_health_agent.backend.pipeline.schema import adapt
from project_health_agent.backend.pipeline.hierarchy import build_project_tree
from project_health_agent.backend.pipeline.features import (
    add_base_features, add_is_critical, add_dependency_count,
    add_is_blocked, add_slip_float_ratio, add_delay_days,
    add_expected_progress, add_progress_gap
)
from project_health_agent.backend.pipeline.scoring import score_task_row
from project_health_agent.backend.pipeline.rollup import rollup
from project_health_agent.backend.pipeline.summary import generate_summary
from project_health_agent.backend.pipeline.config import BLOCKER_KEYWORDS

def engineer_features(df, as_of_date, blocker_keywords=BLOCKER_KEYWORDS):
    df = add_base_features(df, as_of_date)
    df = add_is_critical(df)
    df = add_dependency_count(df)
    df = add_is_blocked(df, blocker_keywords)
    df = add_slip_float_ratio(df)
    df = add_delay_days(df, as_of_date)
    df = add_expected_progress(df)
    df = add_progress_gap(df)
    return df

def score_leaf_tasks(df, as_of_date):
    scored_df = df[df["should_score"]].copy()
    scored_df[['rag', 'score', 'reasons']] = scored_df.apply(
        lambda row: score_task_row(row, as_of_date), axis=1
    )
    return scored_df

def rollup_project(canonical_df, scored_df):
    return rollup(canonical_df, scored_df)

def run_pipeline(raw_df, as_of_date=None):
    """End to End pipeline"""

    if as_of_date is None:
        as_of_date = pd.Timestamp.today().normalize()

    df = adapt(raw_df)

    df = build_project_tree(df)

    df = engineer_features(df, as_of_date)

    scored_df = score_leaf_tasks(df, as_of_date)

    final_df = rollup_project(df, scored_df)

    final_df = final_df.merge(scored_df[["task_id","rag","score","reasons"]],on="task_id",how="left")

    summary_df = generate_summary(final_df)

    return final_df, summary_df