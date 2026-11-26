"""Which inputs moved the logit.

contribution_j = (d logit / d z_j) * z_j, evaluated at the patient's z. For
logistic regression this is exactly w_j * z_j and the contributions plus the
bias add up to the raw logit; for an MLP it is the first-order (gradient x
input) attribution. Standardised inputs, so the numbers are comparable.
"""
import numpy as np
import torch

from hospital_fl.model.mlp import HeartMLP


def contributions(model: HeartMLP, z: np.ndarray, features: list[str]) -> dict:
    x = torch.tensor(z, dtype=torch.float32, requires_grad=True)
    logit = model(x[None])[0]
    logit.backward()
    parts = (x.grad * x).detach().numpy()
    rows = [{"input": f, "z": float(v), "contribution": float(c)} for f, v, c in zip(features, z, parts)]
    rows.sort(key=lambda r: -abs(r["contribution"]))
    return {"rows": rows, "bias": float(logit) - float(parts.sum()), "logit": float(logit)}


def top(explained: dict, k: int = 4) -> list[dict]:
    """The k inputs that moved the logit most, with a sign word for the table."""
    direction = {True: "towards disease", False: "towards healthy"}
    return [{**r, "direction": direction[r["contribution"] > 0]} for r in explained["rows"][:k]]
