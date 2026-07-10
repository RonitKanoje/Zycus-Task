import numpy as np
import pandas as pd
from project_health_agent.backend.pipeline.utils import count_dependencies
from project_health_agent.backend.pipeline.config import BLOCKER_KEYWORDS

def add_base_features(df, as_of_date):
    df = df.copy()
    
    if "variance" in df.columns:
        df["schedule_slip_days"] = (df["variance"]
            .astype(str)
            .str.replace("d", "", regex=False)
            .replace("nan", np.nan)
            .astype(float)
        )
    else:
        df["schedule_slip_days"] = np.nan
        
    if "duration" in df.columns:
        df["planned_duration_days"] = (
            df["duration"]
            .astype(str)
            .str.replace("d", "", regex=False)
            .replace("nan", np.nan)
            .astype(float)
        )
    else:
        df["planned_duration_days"] = np.nan
        
    df["elapsed_days"] = ((as_of_date - df["start_date"]).dt.days)
    df["elapsed_days"] = df["elapsed_days"].clip(lower=0)
    
    return df

def add_is_critical(df):
    df = df.copy()
    df["is_critical"] = (
        (df["critical"] == True) |
        (df["total_float"] <= 0)
    )
    return df

def add_dependency_count(df):
    df = df.copy()
    df["dependency_count"] = df["predecessors"].apply(count_dependencies)
    return df

def add_is_blocked(df, blocker_keywords=BLOCKER_KEYWORDS):
    df = df.copy()
    comments = df["comments"].fillna("").str.lower()
    df["is_blocked"] = (
        (df["on_hold"] == True)
        |
        comments.str.contains("|".join(blocker_keywords))
    )
    return df

def add_slip_float_ratio(df):
    df = df.copy()
    df["delay_days"] = df["schedule_slip_days"].apply(lambda x: max(0, -x) if pd.notna(x) else np.nan)
    df["slip_float_ratio"] = np.where(
        df["total_float"] > 0,
        df["delay_days"] / df["total_float"],
        np.where(df["delay_days"] > 0, np.inf, 0)
    )
    return df

def add_delay_days(df, as_of_date):
    df = df.copy()
    df["delay_days"] = (
        (as_of_date - df["end_date"])
        .dt.days
        .clip(lower=0)
    )
    return df

def add_expected_progress(df):
    df = df.copy()
    df["expected_pct_complete"] = np.where(
        df["planned_duration_days"] > 0,
        df["elapsed_days"] / df["planned_duration_days"],
        np.nan
    )
    df["expected_pct_complete"] = (
        df["expected_pct_complete"]
        .clip(0, 1)
    )
    return df

def add_progress_gap(df):
    df = df.copy()
    df["pct_complete_gap"] = (
        df["expected_pct_complete"] -
        df["pct_complete"]
    )
    return df
