"""Stratified train / val / test split inside one hospital, then imputation
(fitted on train rows) and encoding. Standardisation happens later (fl/scaling.py);
the arrays live in data/arrays.py (Split)."""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from hospital_fl.data import encode
from hospital_fl.data.arrays import Arrays, Split  # noqa: F401  (re-exported for callers)


def _parts(df: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    data, target = cfg["data"], cfg["data"]["target"]
    rest, test = train_test_split(df, test_size=data["test_fraction"], stratify=df[target], random_state=cfg["seed"])
    train, val = train_test_split(rest, test_size=data["val_fraction"], stratify=rest[target], random_state=cfg["seed"])
    return train, val, test


def split(df: pd.DataFrame, cfg: dict) -> Split:
    """Split one hospital's cleaned frame; impute with train medians; encode."""
    train, val, test = _parts(df, cfg)
    fill = encode.medians(train, cfg)
    target = cfg["data"]["target"]
    xy = lambda part: (encode.matrix(encode.impute(part, fill), cfg), part[target].to_numpy(dtype=np.float32))  # noqa: E731
    (x_tr, y_tr), (x_va, y_va), (x_te, y_te) = xy(train), xy(val), xy(test)
    return Split(x_tr, y_tr, x_va, y_va, x_te, y_te, fill)
