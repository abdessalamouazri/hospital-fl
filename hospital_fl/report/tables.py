"""Tiny Markdown helpers shared by the evaluation and baseline scripts."""
import numpy as np
import torch

from hospital_fl.fl.hospital import Hospital
from hospital_fl.model.inference import logit, sigmoid
from hospital_fl.model.mlp import HeartMLP


def fmt(value) -> str:
    """Floats to 3 decimals, ints as is, NaN as a dash."""
    is_float = isinstance(value, float)
    nan = is_float and value != value
    return "–" if nan else (f"{value:.3f}" if is_float else str(value))


def table(rows: list[dict], columns: list[str], header: dict | None = None) -> str:
    """Rows of dicts -> Markdown table with the given column order."""
    names = header or {c: c for c in columns}
    lines = ["| " + " | ".join(names[c] for c in columns) + " |", "|" + "|".join("---" for _ in columns) + "|"]
    lines += ["| " + " | ".join(fmt(r.get(c, "")) for c in columns) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def shift_for(card: dict, hospital: str) -> float:
    """Prior correction applied at inference (0 when the switch is off)."""
    return (logit(card["hospitals"][hospital]["prior"]) - logit(card["global"]["prior"])) * bool(card["fixes"]["prior_correction"])


@torch.no_grad()
def probabilities(model: HeartMLP, card: dict, hospital: Hospital, x: np.ndarray) -> np.ndarray:
    """Score an encoded matrix the way the federation did at evaluation time."""
    stats = {"global": card["global"], "local": card["hospitals"][hospital.name]}[card["fixes"]["scaler"]]
    z = ((x - np.array(stats["scaler_mean"])) / np.array(stats["scaler_scale"])).astype(np.float32)
    logits = model(torch.from_numpy(z)).numpy() + shift_for(card, hospital.name)
    return np.array([sigmoid(float(v)) for v in logits])
