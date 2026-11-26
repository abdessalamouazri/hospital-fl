"""Sample synthetic patients for one hospital: fit the CVAE on the real training
rows (locally standardised), decode z ~ N(0, I) plus the decoder's residual
noise, then snap the rows onto the real encoding (snap.py)."""
import numpy as np

from hospital_fl.augment import cvae, snap
from hospital_fl.data.arrays import Split


def labels(n_real: int, prior: float, ratio: float) -> np.ndarray:
    """Synthetic labels with the hospital's own class balance (so the prior is unchanged)."""
    n = int(round(n_real * ratio))
    positives = int(round(n * prior))
    return np.array([1.0] * positives + [0.0] * (n - positives), dtype=np.float32)


def generate(split: Split, cfg: dict) -> tuple[np.ndarray, np.ndarray, dict]:
    """Fit on the real training rows and sample ratio x rows; returns (x, y, audit info)."""
    aug = cfg["augment"]
    mean, scale = np.array(split.scaler_mean, dtype=np.float32), np.array(split.scaler_scale, dtype=np.float32)
    model, history = cvae.fit((split.x_train - mean) / scale, split.y_train, aug["cvae"], cfg["seed"])
    y = labels(len(split.y_train), split.prior, float(aug["ratio"]))
    raw = cvae.sample(model, y, cfg["seed"]) * scale + mean
    x = snap.snap(raw, split.x_train, split.fill, cfg, cfg["seed"])
    info = {"method": aug["method"], "ratio": float(aug["ratio"]), "cvae": dict(aug["cvae"]), "seed": cfg["seed"],
            "train_rows": len(split.y_train), "synthetic_rows": len(y), "fit_loss_first": round(history[0], 4),
            "fit_loss_last": round(history[-1], 4), "residual_noise_std": [round(float(v), 3) for v in model.noise],
            "column_kinds": [snap.kind(split.x_train[:, j]) for j in range(x.shape[1])]}
    return x, y, info
