def generate_summary(df):
    """
    Generates a summary dataframe containing top-level tasks.
    """
    summary_df = df[df["hierarchy_level"] <= 1][[
        "task_name",
        "hierarchy_level",
        "rollup_rag",
        "rollup_score",
        "rollup_reason"
    ]]
    return summary_df.copy()
