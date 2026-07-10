import pandas as pd
from typing import Dict, Any, Tuple
from project_health_agent.backend.pipeline.pipeline import run_pipeline
import numpy as np

def run_project_pipeline(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:

    final_df, summary_df = run_pipeline(raw_df)
    return final_df, summary_df

def prepare_structured_data(final_df: pd.DataFrame, summary_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Extracts the key metrics from the dataframe to send to the LLM and frontend.
    Replaces NaN with None to ensure JSON serializability.
    """
    df = final_df.replace({np.nan: None})
    sum_df = summary_df.replace({np.nan: None})
    
    level_0 = sum_df[sum_df["hierarchy_level"] == 0]
    if not level_0.empty:
        project_name = level_0.iloc[0]["task_name"]
        project_score = level_0.iloc[0]["rollup_score"]
        project_rag = level_0.iloc[0]["rollup_rag"]
        project_reason = level_0.iloc[0]["rollup_reason"]
    else:
        project_name = "Overall Project"
        level_1_scores = [s for s in sum_df["rollup_score"].tolist() if s is not None]
        project_score = sum(level_1_scores) / len(level_1_scores) if level_1_scores else None
        
        # Determine RAG
        if project_score is None:
            project_rag = "Insufficient Data"
        elif project_score >= 90:
            project_rag = "Green"
        elif project_score >= 70:
            project_rag = "Amber"
        else:
            project_rag = "Red"
        
        project_reason = "Aggregated from phases"

    project_summary = {
        "project_name": project_name,
        "score": project_score,
        "rag": project_rag,
        "reason": project_reason
    }

    level_1 = sum_df[sum_df["hierarchy_level"] == 1]
    phase_summary = level_1.to_dict(orient="records")

    critical_mask = (
        (df["is_leaf_node"] == True) &
        ((df["rag"] == "Red") | (df["is_blocked"] == True) | (df["is_critical"] == True))
    )
    critical_df = df[critical_mask]
    
    cols_to_keep = [
        "task_name", "status", "score", "rag", "reasons", 
        "pct_complete", "delay_days", "dependency_count", "total_float",
        "is_blocked", "is_critical"
    ]
    
    existing_cols = [c for c in cols_to_keep if c in critical_df.columns]
    critical_tasks = critical_df[existing_cols].to_dict(orient="records")

    leaf_df = df[df["is_leaf_node"] == True]
    task_table = leaf_df[existing_cols].to_dict(orient="records")

    rag_counts = leaf_df["rag"].value_counts().to_dict()
    status_counts = leaf_df["status"].value_counts().to_dict()
    
    scores = [s for s in leaf_df["score"].tolist() if s is not None]

    charts = {
        "rag_distribution": rag_counts,
        "status_distribution": status_counts,
        "scores": scores
    }

    return {
        "project_summary": project_summary,
        "phase_summary": phase_summary,
        "critical_tasks": critical_tasks,
        "task_table": task_table,
        "charts": charts
    }
