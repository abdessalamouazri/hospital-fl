"""Cleaning = drop configured columns, mark impossible zeros as gaps, binarise
the target, then handle gaps by the configured strategy.

Each step returns a new frame and a small dict describing what it did, so the
report can show exactly what happened to the rows. Gap *filling* (median
imputation) is not done here: it must be fitted on training rows only, so it
lives in the splitter. This module only decides whether gap rows survive and
adds the 0/1 indicator columns.
"""
import numpy as np
import pandas as pd

Step = tuple[pd.DataFrame, dict]


def drop_columns(df: pd.DataFrame, cfg: dict) -> Step:
    cols = cfg["data"]["drop_columns"]
    return df.drop(columns=cols), {"dropped_columns": cols}


def zero_to_missing(df: pd.DataFrame, cfg: dict) -> Step:
    """A 0 in e.g. blood pressure is a recording gap; treat it as NaN."""
    cols = [c for c in cfg["data"].get("zero_is_missing", []) if c in df.columns]
    out = df.copy()
    zeros = {c: int((out[c] == 0).sum()) for c in cols}
    out[cols] = out[cols].replace(0, np.nan)
    return out, {"zeros_marked_missing": zeros}


def binarise_target(df: pd.DataFrame, cfg: dict) -> Step:
    target = cfg["data"]["target"]
    out = df.assign(**{target: (df[target] > 0).astype(int)})
    return out, {"positives": int(out[target].sum()), "rows": len(out)}


def _drop_gaps(df: pd.DataFrame, cfg: dict) -> Step:
    kept = df.dropna()
    return kept, {"strategy": "drop", "rows_before": len(df), "rows_after": len(kept)}


def _keep_gaps(df: pd.DataFrame, cfg: dict) -> Step:
    """Keep every row; add `<col>_missing` flags; values are filled later."""
    out = df.copy()
    for col in cfg["data"].get("missing_indicators", []):
        out[f"{col}_missing"] = out[col].isna().astype(np.float32)
    gaps = {c: int(n) for c, n in df.isna().sum().items() if n}
    return out, {"strategy": "median", "rows": len(out), "gaps": gaps}


STRATEGIES = {"drop": _drop_gaps, "median": _keep_gaps}


def handle_gaps(df: pd.DataFrame, cfg: dict) -> Step:
    return STRATEGIES[cfg["impute"]["strategy"]](df, cfg)


PIPELINE = (drop_columns, zero_to_missing, binarise_target, handle_gaps)


def clean(df: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, list[dict]]:
    """Apply every step in PIPELINE and collect their audit dicts."""
    audit: list[dict] = []
    for step in PIPELINE:
        df, info = step(df, cfg)
        audit.append({"step": step.__name__, **info})
    return df, audit
