import pandas as pd

def count_dependencies(x):
    if pd.isna(x):
        return 0
    return len(str(x).split(","))
