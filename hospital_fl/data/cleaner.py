"""Cleaning = drop configured columns, drop rows with gaps, binarise target.

Each step returns a new frame and a small dict describing what it did, so the
report can show exactly how many rows survived each step.
"""
import pandas as pd

Step = tuple[pd.DataFrame, dict]


def drop_columns(df: pd.DataFrame, cfg: dict) -> Step:
    cols = cfg["data"]["drop_columns"]
    return df.drop(columns=cols), {"dropped_columns": cols}


def drop_missing_rows(df: pd.DataFrame, cfg: dict) -> Step:
    kept = df.dropna()
    return kept, {"rows_before": len(df), "rows_after": len(kept)}


def binarise_target(df: pd.DataFrame, cfg: dict) -> Step:
    target = cfg["data"]["target"]
    out = df.assign(**{target: (df[target] > 0).astype(int)})
    return out, {"positives": int(out[target].sum()), "rows": len(out)}


PIPELINE = (drop_columns, drop_missing_rows, binarise_target)


def clean(df: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, list[dict]]:
    """Apply every step in PIPELINE and collect their audit dicts."""
    audit: list[dict] = []
    for step in PIPELINE:
        df, info = step(df, cfg)
        audit.append({"step": step.__name__, **info})
    return df, audit
