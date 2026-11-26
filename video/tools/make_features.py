"""Write src/features.json: for each kept feature, how its values split
between healthy and sick patients (pooled cleaned data of the 4 hospitals),
plus the per-hospital train mean. Run from the project root:
    py -3.12 video/tools/make_features.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from hospital_fl import settings  # noqa: E402
from hospital_fl.data.cleaner import clean  # noqa: E402
from hospital_fl.data.loader import load_hospital  # noqa: E402

CONTINUOUS = {"age": 10, "trestbps": 10, "thalach": 10, "oldpeak": 8}


def histogram(values: pd.Series, sick: pd.Series, name: str) -> dict:
    """Bins (equal width for continuous, one per value otherwise) with the
    share of healthy and sick patients falling in each, and P(sick | bin)."""
    if name in CONTINUOUS:
        lo, hi = values.quantile(0.01), values.quantile(0.99)  # ignore a few corrupt extremes (e.g. trestbps = 0)
        edges = np.linspace(lo, hi, CONTINUOUS[name] + 1)
        idx = np.clip(np.digitize(values, edges[1:-1]), 0, len(edges) - 2)
        labels = [f"{edges[i]:.0f}" if name != "oldpeak" else f"{edges[i]:.1f}" for i in range(len(edges) - 1)]
    else:
        cats = sorted(values.unique())
        idx = values.map({c: i for i, c in enumerate(cats)}).to_numpy()
        labels = [f"{int(c)}" for c in cats]
    healthy = np.bincount(idx[~sick], minlength=len(labels)).astype(float)
    ill = np.bincount(idx[sick], minlength=len(labels)).astype(float)
    return {
        "bins": labels,
        "healthy": (healthy / healthy.sum()).round(3).tolist(),
        "sick": (ill / ill.sum()).round(3).tolist(),
        "rate": np.divide(ill, ill + healthy, out=np.zeros_like(ill), where=(ill + healthy) > 0).round(2).tolist(),
    }


def main() -> None:
    cfg = settings.load(ROOT / "config.yaml")
    frames = {h: clean(load_hospital(h, cfg), cfg)[0] for h in cfg["data"]["hospitals"]}
    pooled = pd.concat(frames.values(), ignore_index=True)
    sick = pooled[cfg["data"]["target"]].to_numpy() == 1
    out = {}
    for name in settings.features(cfg):
        out[name] = histogram(pooled[name], sick, name)
        out[name]["means"] = [round(float(f[name].mean()), 2) for f in frames.values()]
    out["_meta"] = {"rows": int(len(pooled)), "sick": int(sick.sum()), "hospitals": list(frames)}
    target = ROOT / "video" / "src" / "features.json"
    target.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("wrote", target, "rows", len(pooled))


if __name__ == "__main__":
    main()
