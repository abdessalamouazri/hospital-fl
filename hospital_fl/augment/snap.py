"""Decoded CVAE output -> valid encoded patient rows.

Column kinds are read from the real data, not hard-coded: a column whose real
values are all 0/1 is binary (drawn as Bernoulli of the decoded value); any other
column (integer or continuous) is snapped to the NEAREST VALUE THE HOSPITAL HAS
ACTUALLY RECORDED, which keeps clinical rounding (blood pressure 130/140, ST
depression 0/0.5/1) and the real range. One-hot groups (config.yaml -> data.one_hot) draw one category from
the decoded weights. Finally the pipeline's own rule is enforced: a column whose
`<col>_missing` flag is 1 holds the hospital's imputation value, exactly as it
does for real imputed patients.
"""
import numpy as np

from hospital_fl.settings import features


def kind(real: np.ndarray) -> str:
    binary = set(np.unique(real)) <= {0.0, 1.0}
    integer = bool(np.all(np.rint(real) == real))
    return {(True, True): "binary", (False, True): "integer", (False, False): "float"}[(binary, integer)]


def _binary(col, real, rng) -> np.ndarray:
    return (rng.random(len(col)) < np.clip(col, 0.0, 1.0)).astype(np.float32)


def _observed(col, real, rng) -> np.ndarray:
    """Nearest value among those recorded at this hospital (sorted unique real values)."""
    levels = np.unique(real)
    right = np.clip(np.searchsorted(levels, col), 1, len(levels) - 1)
    nearer_left = np.abs(col - levels[right - 1]) <= np.abs(col - levels[right])
    return np.where(nearer_left, levels[right - 1], levels[right]).astype(np.float32)


SNAP = {"binary": _binary, "integer": _observed, "float": _observed}


def _groups(cfg: dict) -> list[list[int]]:
    names = features(cfg)
    return [[names.index(f"{col}_{v}") for v in values] for col, values in cfg["data"].get("one_hot", {}).items()]


def _draw_category(weights: np.ndarray, rng) -> np.ndarray:
    """One index per row, drawn with probability proportional to the clipped decoded weights."""
    w = np.clip(weights, 1e-3, None)
    cumulative = np.cumsum(w / w.sum(axis=1, keepdims=True), axis=1)
    return (rng.random((len(w), 1)) > cumulative).sum(axis=1).clip(0, w.shape[1] - 1)


def _impute_consistency(out: np.ndarray, fill: dict, cfg: dict) -> np.ndarray:
    names = features(cfg)
    for col in cfg["data"].get("missing_indicators", []):
        flagged = out[:, names.index(f"{col}_missing")] >= 0.5
        out[flagged, names.index(col)] = float(fill[col])
    return out


def snap(raw: np.ndarray, x_real: np.ndarray, fill: dict, cfg: dict, seed: int) -> np.ndarray:
    """Decoded rows -> rows that obey every rule a real encoded row obeys."""
    rng = np.random.default_rng(seed)
    out = np.stack([SNAP[kind(x_real[:, j])](raw[:, j], x_real[:, j], rng) for j in range(raw.shape[1])], axis=1)
    for group in _groups(cfg):
        chosen = _draw_category(raw[:, group], rng)
        out[:, group] = 0.0
        out[np.arange(len(out)), [group[c] for c in chosen]] = 1.0
    return _impute_consistency(out, fill, cfg).astype(np.float32)
