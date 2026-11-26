"""Turn encoded rows back into readable patients (age 58, male, asymptomatic,
BP 140 ...) so real and synthetic samples can be compared by eye in the report."""
import numpy as np

from hospital_fl.settings import features, raw_features


def _category(row: np.ndarray, names: list[str], col: str, values: list) -> str:
    hot = [v for v in values if row[names.index(f"{col}_{v}")] >= 0.5]
    return str(hot[0]) if hot else "?"


def _plain(row: np.ndarray, names: list[str], col: str) -> str:
    value = float(row[names.index(col)])
    return str(int(value)) if value == int(value) else f"{value:.1f}"


def _label(labels: dict, col: str, code: str) -> str:
    """Config label for a code when one exists (cp 4 -> asymptomatic), else the code itself."""
    key = code if code == "?" else int(float(code))
    return str(labels.get(col, {}).get(key, code))


def readable(row: np.ndarray, cfg: dict) -> dict:
    """One encoded row -> {feature: label} with config labels where they exist."""
    names, labels, one_hot = features(cfg), cfg["ui"]["labels"], cfg["data"].get("one_hot", {})
    out = {}
    for col in raw_features(cfg):
        code = _category(row, names, col, one_hot[col]) if col in one_hot else _plain(row, names, col)
        out[col] = _label(labels, col, code)
    gaps = [c for c in cfg["data"].get("missing_indicators", []) if row[names.index(f"{c}_missing")] >= 0.5]
    out["imputed"] = ", ".join(gaps) or "–"
    return out


def samples(x: np.ndarray, y: np.ndarray, cfg: dict, k: int, seed: int, origin: str) -> list[dict]:
    """k random rows of (x, y) as readable dicts, tagged with their origin."""
    idx = np.random.default_rng(seed).choice(len(x), size=min(k, len(x)), replace=False)
    return [{"origin": origin, **readable(x[i], cfg), "label": {0: "no disease", 1: "disease"}[int(y[i])]} for i in idx]
