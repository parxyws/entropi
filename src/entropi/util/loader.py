from pathlib import Path

import pandas as pd

research_column = ["title", "abstract", "year", "author", "institution", "field", "started at", "finished at"]
keyword_column = ["keyword", "group", "language"]


def load_research_data(path: str) -> pd.DataFrame:
    p = Path(path)

    if not p.exists():
        raise FileNotFoundError(f"File not found: {p}")

    df = pd.read_excel(p, usecols=[0, 1, 2, 3, 4, 5, 6, 7])
    df.columns = [str(c).strip().lower() for c in df.columns]

    missing_cols = [c for c in research_column if c not in df.columns]
    if missing_cols:
        raise ValueError(f"missing required column(s) in excel file: {missing_cols}")

    # Reorder/select columns explicitly using your schema list
    res_df = df[research_column]

    return res_df


def load_keywords_data(path: str) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {p}")

    df = pd.read_excel(p, usecols=[0, 1, 2])
    df.columns = [str(c).strip().lower() for c in df.columns]

    missing_cols = [c for c in keyword_column if c not in df.columns]
    if missing_cols:
        raise ValueError(f"missing required column(s) in excel file: {missing_cols}")

    res_df = df[keyword_column]
    return res_df
