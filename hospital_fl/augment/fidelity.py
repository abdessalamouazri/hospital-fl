"""How close the synthetic patients are to the real ones, and whether any of
them is a copy. Pure functions over encoded matrices."""
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_predict


def marginals(x_real: np.ndarray, x_synth: np.ndarray, names: list[str]) -> list[dict]:
    """Per input: mean and standard deviation of the real and the synthetic rows."""
    return [{"feature": n, "real_mean": float(x_real[:, j].mean()), "synth_mean": float(x_synth[:, j].mean()),
             "real_std": float(x_real[:, j].std()), "synth_std": float(x_synth[:, j].std())}
            for j, n in enumerate(names)]


def _corr(x: np.ndarray) -> np.ndarray:
    keep = x.std(axis=0) > 0
    c = np.full((x.shape[1], x.shape[1]), np.nan)
    sub = np.corrcoef(x[:, keep], rowvar=False)
    c[np.ix_(keep, keep)] = sub
    return c


def correlation_gap(x_real: np.ndarray, x_synth: np.ndarray) -> float:
    """Mean |corr_real - corr_synth| over input pairs that vary in both sets (0 = same structure)."""
    diff = np.abs(_corr(x_real) - _corr(x_synth))
    off = ~np.eye(diff.shape[0], dtype=bool)
    return float(np.nanmean(diff[off]))


def copies(x_real: np.ndarray, x_synth: np.ndarray) -> int:
    """Synthetic rows identical to some real training row (a privacy leak if > 0)."""
    real = {tuple(np.round(r, 4)) for r in x_real}
    return int(sum(tuple(np.round(s, 4)) in real for s in x_synth))


def twins(x_real: np.ndarray) -> int:
    """Real rows identical to another real row: the baseline `copies` should be read against."""
    keys = [tuple(np.round(r, 4)) for r in x_real]
    return int(sum(keys.count(k) > 1 for k in keys))


def nearest_distance(x_real: np.ndarray, x_synth: np.ndarray, scale: list[float]) -> float:
    """Median standardised distance from a synthetic row to its closest real row."""
    s = np.asarray(scale, dtype=np.float32)
    d = np.sqrt((((x_synth[:, None, :] - x_real[None, :, :]) / s) ** 2).sum(axis=2))
    return float(np.median(d.min(axis=1)))


def detectability(x_real: np.ndarray, x_synth: np.ndarray, seed: int) -> float:
    """AUC of a classifier told to separate real from synthetic rows (5-fold, out-of-fold).
    0.5 = indistinguishable, 1.0 = obviously fake."""
    x = np.concatenate([x_real, x_synth])
    is_real = np.concatenate([np.ones(len(x_real)), np.zeros(len(x_synth))])
    clf = GradientBoostingClassifier(n_estimators=100, max_depth=2, random_state=seed)
    p = cross_val_predict(clf, x, is_real, cv=5, method="predict_proba")[:, 1]
    return float(roc_auc_score(is_real, p))


def report(x_real, y_real, x_synth, y_synth, scale, seed: int) -> dict:
    return {"real_rows": int(len(y_real)), "synthetic_rows": int(len(y_synth)),
            "real_prior": round(float(y_real.mean()), 3), "synth_prior": round(float(y_synth.mean()), 3),
            "correlation_gap": round(correlation_gap(x_real, x_synth), 3), "copies_of_real_rows": copies(x_real, x_synth), "real_twins": twins(x_real),
            "median_nearest_distance": round(nearest_distance(x_real, x_synth, scale), 3),
            "detectability_auc": round(detectability(x_real, x_synth, seed), 3)}
