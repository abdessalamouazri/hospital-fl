"""Map a cohort with its own schema onto the 14 UCI columns.

Every rule comes from config.yaml -> sources.<name>; nothing about the source
is hard-coded here. Four rule kinds cover the Tehran cohort:

  copy        ours: theirs                      value copied as is
  equals      ours: [theirs, code]              1 when value == code, else 0
  first_flag  ours: {theirs: code, ..., default} code of the first flag that is set
  above       ours: [theirs, limit]             1 when value > limit, else 0

Columns listed under `unavailable` become NaN (written as the missing marker),
so the normal cleaning / imputation path handles them like any other gap.
"""
import numpy as np
import pandas as pd

SET = {1, "1", "Y", "y", True}  # how source files write "flag present"


def is_set(value) -> bool:
    return value in SET


def _copy(df: pd.DataFrame, spec: str) -> pd.Series:
    return df[spec]


def _equals(df: pd.DataFrame, spec: list) -> pd.Series:
    column, code = spec
    return (df[column] == code).astype(int)


def _first_flag(df: pd.DataFrame, spec: dict) -> pd.Series:
    flags = {col: code for col, code in spec.items() if col != "default"}
    pick = lambda row: next((code for col, code in flags.items() if is_set(row[col])), spec["default"])  # noqa: E731
    return df.apply(pick, axis=1)


def _above(df: pd.DataFrame, spec: list) -> pd.Series:
    column, limit = spec
    return (df[column] > limit).astype(int)


RULES = {"copy": _copy, "equals": _equals, "first_flag": _first_flag, "above": _above}


def adapt(df: pd.DataFrame, source: dict, cfg: dict) -> pd.DataFrame:
    """Source frame -> frame with exactly cfg.data.columns, in order.
    A column no rule produces raises KeyError: every UCI column must be accounted for."""
    out = pd.DataFrame(index=df.index)
    for rule, fn in RULES.items():
        for ours, spec in source.get(rule, {}).items():
            out[ours] = fn(df, spec)
    for column in source.get("unavailable", []):
        out[column] = np.nan
    return out[cfg["data"]["columns"]]


def audit(df: pd.DataFrame, source: dict, cfg: dict) -> dict:
    """What the mapping produced, for the report and the console."""
    target = cfg["data"]["target"]
    counts = lambda col: {str(k): int(v) for k, v in df[col].value_counts().sort_index().items()}  # noqa: E731
    return {"rows": int(len(df)), "positives": int(df[target].sum()), "unavailable": list(source.get("unavailable", [])),
            "cp": counts("cp"), "restecg": counts("restecg"), "sex": counts("sex"), "citation": source.get("citation", "")}
