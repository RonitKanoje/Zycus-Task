import pandas as pd
from project_health_agent.backend.pipeline.config import SCHEMA_MAPPING, DATE_FIELDS, REQUIRED_FIELDS

def first_available(df, candidates):
    result = None
    for col in candidates:
        if col not in df.columns:
            continue
        if result is None:
            result = df[col].copy()
        else:
            result = result.combine_first(df[col])

    if result is None:
        return pd.Series(pd.NA, index=df.index)
    return result

def adapt(df, mapping=SCHEMA_MAPPING, date_fields=DATE_FIELDS, required_fields=REQUIRED_FIELDS, validate=True):
    df = df.copy()

    for canonical_col in date_fields:
        for src_col in mapping.get(canonical_col, []):
            if src_col in df.columns:
                df[src_col] = pd.to_datetime(df[src_col], errors="coerce")

    canonical = pd.DataFrame(index=df.index)
    canonical["task_id"] = df.index

    for canonical_col, source_cols in mapping.items():
        canonical[canonical_col] = first_available(df, source_cols)

    if validate:
        for field in required_fields:
            if canonical[field].isna().all():
                raise ValueError(
                    f"Required field '{field}' could not be mapped from any of "
                    f"{mapping[field]} — check the source file's column names."
                )

    return canonical
