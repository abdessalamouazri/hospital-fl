"""Stratified train/test split inside one hospital, then standardise."""
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from hospital_fl.settings import features


@dataclass(frozen=True)
class Split:
    x_train: np.ndarray
    y_train: np.ndarray
    x_test: np.ndarray
    y_test: np.ndarray
    scaler_mean: list[float]
    scaler_scale: list[float]

    def summary(self) -> dict:
        return {
            "train_rows": len(self.y_train),
            "test_rows": len(self.y_test),
            "scaler_mean": [round(v, 3) for v in self.scaler_mean],
            "scaler_scale": [round(v, 3) for v in self.scaler_scale],
        }


def split(df: pd.DataFrame, cfg: dict) -> Split:
    """Split one hospital's cleaned frame; scaler is fit on train only."""
    x = df[features(cfg)].to_numpy(dtype=np.float32)
    y = df[cfg["data"]["target"]].to_numpy(dtype=np.float32)
    x_tr, x_te, y_tr, y_te = train_test_split(
        x, y, test_size=cfg["data"]["test_fraction"],
        stratify=y, random_state=cfg["seed"],
    )
    scaler = StandardScaler().fit(x_tr)
    return Split(
        scaler.transform(x_tr).astype(np.float32), y_tr,
        scaler.transform(x_te).astype(np.float32), y_te,
        scaler.mean_.tolist(), scaler.scale_.tolist(),
    )
