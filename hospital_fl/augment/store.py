"""Frozen synthetic rows on disk and the switch that adds them to a Split.

data/synthetic/<hospital>.csv  encoded inputs (settings.features order) + target
data/synthetic/<hospital>.json how they were made (seed, rows, generator settings)

extend() is a dispatch on config.yaml -> augment.enabled. When on, it refuses
rows made from a different split (seed or train size changed), because those
could have seen validation or test patients.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from hospital_fl.data.arrays import Split
from hospital_fl.settings import ROOT, features


def folder(cfg: dict) -> Path:
    return ROOT / cfg["augment"]["dir"]


def save(name: str, x: np.ndarray, y: np.ndarray, info: dict, cfg: dict) -> Path:
    folder(cfg).mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(x, columns=features(cfg))
    frame[cfg["data"]["target"]] = y.astype(int)
    frame.to_csv(folder(cfg) / f"{name}.csv", index=False)
    (folder(cfg) / f"{name}.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return folder(cfg) / f"{name}.csv"


def load(name: str, cfg: dict) -> tuple[np.ndarray, np.ndarray, dict]:
    frame = pd.read_csv(folder(cfg) / f"{name}.csv")
    info = json.loads((folder(cfg) / f"{name}.json").read_text(encoding="utf-8"))
    x = frame[features(cfg)].to_numpy(dtype=np.float32)
    return x, frame[cfg["data"]["target"]].to_numpy(dtype=np.float32), info


def _unchanged(split: Split, name: str, cfg: dict) -> Split:
    return split


def _extended(split: Split, name: str, cfg: dict) -> Split:
    x, y, info = load(name, cfg)
    same_split = info["seed"] == cfg["seed"] and info["train_rows"] == len(split.y_train)
    assert same_split, f"{name}: synthetic rows were made from another split; rerun scripts/augment_data.py"
    return split.with_synthetic(x, y)


EXTEND = {False: _unchanged, True: _extended}


def enabled(cfg: dict) -> bool:
    return bool(cfg.get("augment", {}).get("enabled", False))


def extend(split: Split, name: str, cfg: dict) -> Split:
    """The Split the hospital trains on: real rows, plus frozen synthetic rows when the switch is on."""
    return EXTEND[enabled(cfg)](split, name, cfg)
