"""Turn a cleaned frame (or one patient) into the model's input matrix.

Two steps, both driven by config.yaml -> data:
  impute   gaps are filled with values fitted on the hospital's training rows
           (or config.yaml -> impute.fallback when the hospital never recorded the column)
  one_hot  configured categoricals become one 0/1 column per listed value
The column order is settings.features(cfg), so training, the query round
and inference all agree on what input j means.
"""
import numpy as np
import pandas as pd

from hospital_fl.settings import features, raw_features


def _fill_value(col: str, median: float, fallback: dict) -> float:
    """Training median when it exists, else the configured fallback."""
    choices = [v for v in (median, fallback.get(col)) if v is not None and v == v]
    assert choices, f"{col}: never observed at this hospital and no impute.fallback entry"
    return float(choices[0])


def medians(train: pd.DataFrame, cfg: dict) -> dict[str, float]:
    """Per-column fill values, computed on training rows only."""
    fallback = cfg["impute"].get("fallback", {})
    return {col: _fill_value(col, train[col].median(), fallback) for col in raw_features(cfg)}


def impute(df: pd.DataFrame, fill: dict[str, float]) -> pd.DataFrame:
    return df.fillna(fill)


def one_hot(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Add one 0/1 column per configured category value; keep the originals."""
    out = df.copy()
    for col, values in cfg["data"].get("one_hot", {}).items():
        for value in values:
            out[f"{col}_{value}"] = (out[col] == value).astype(np.float32)
    return out


def matrix(df: pd.DataFrame, cfg: dict) -> np.ndarray:
    """Input matrix in settings.features(cfg) order (float32, no NaN expected)."""
    return one_hot(df, cfg)[features(cfg)].to_numpy(dtype=np.float32)


def row(patient: dict, cfg: dict, fill: dict | None = None) -> np.ndarray:
    """One patient (raw feature dict) -> one input row. A feature absent from
    the dict is imputed from `fill` (a hospital's card values) and flagged 1."""
    indicators = cfg["data"].get("missing_indicators", [])
    flags = {f"{col}_missing": float(col not in patient) for col in indicators}
    values = {**{col: (fill or {}).get(col) for col in raw_features(cfg)}, **patient}
    return matrix(pd.DataFrame([{**values, **flags}]), cfg)[0]
