"""Classification metrics for one set of probabilities and labels, beyond
accuracy: AUC, sensitivity/specificity, Brier score, calibration error and the
majority-class baseline. Pure functions over numpy arrays."""
import numpy as np
from sklearn.metrics import roc_auc_score


def confusion(y: np.ndarray, pred: np.ndarray) -> dict:
    tp = int(((pred == 1) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    return {"tp": tp, "tn": tn, "fp": fp, "fn": fn}


def _rate(num: int, den: int) -> float:
    return num / den if den else float("nan")


def expected_calibration_error(y: np.ndarray, p: np.ndarray, bins: int = 10) -> float:
    """Mean |accuracy - confidence| over equal-width probability bins, weighted by count."""
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    total = 0.0
    for b in range(bins):
        mask = idx == b
        total += mask.sum() * abs(y[mask].mean() - p[mask].mean()) if mask.any() else 0.0
    return float(total / len(y))


def auc_or_nan(y: np.ndarray, p: np.ndarray) -> float:
    return float(roc_auc_score(y, p)) if len(np.unique(y)) == 2 else float("nan")


def summary(y: np.ndarray, p: np.ndarray, threshold: float = 0.5) -> dict:
    """Everything the report needs for one (labels, probabilities) pair."""
    pred = (p >= threshold).astype(int)
    c = confusion(y, pred)
    return {
        "n": int(len(y)), "prevalence": float(y.mean()), "majority_baseline": float(max(y.mean(), 1 - y.mean())),
        "accuracy": float((pred == y).mean()), "auc": auc_or_nan(y, p),
        "sensitivity": _rate(c["tp"], c["tp"] + c["fn"]), "specificity": _rate(c["tn"], c["tn"] + c["fp"]),
        "precision": _rate(c["tp"], c["tp"] + c["fp"]),
        "brier": float(np.mean((p - y) ** 2)), "ece": expected_calibration_error(y, p),
        "log_loss": float(-np.mean(y * np.log(np.clip(p, 1e-7, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-7, 1)))),
        **c,
    }


def threshold_table(y: np.ndarray, p: np.ndarray, thresholds=(0.3, 0.4, 0.5, 0.6, 0.7)) -> list[dict]:
    """Sensitivity / specificity trade-off: what a clinic would tune."""
    return [{"threshold": t, **{k: summary(y, p, t)[k] for k in ("accuracy", "sensitivity", "specificity", "fn", "fp")}}
            for t in thresholds]
