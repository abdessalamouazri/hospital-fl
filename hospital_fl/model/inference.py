"""Score one patient with the trained global model, transparently.

The result carries every intermediate number: the encoded inputs, their
z-scores under the scaler that applies, the raw logit, the prior shift for
the hospital the patient walked into, the final logit and the probability.
A feature missing from the patient dict (exercise test not done) is filled
with that hospital's own imputation value and its `<col>_missing` input is 1.
"""
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch

from hospital_fl.data import encode
from hospital_fl.model import bundle
from hospital_fl.model.mlp import HeartMLP

LABELS = {0: "no disease", 1: "disease"}


def logit(p: float) -> float:
    return math.log(p / (1.0 - p))


def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))


# Which statistics standardise the patient, and which logit shift applies,
# keyed by the fixes recorded in the card (same tables as fl/scaling.py).
SCALERS = {"global": lambda card, h: card["global"],
           "local": lambda card, h: card["hospitals"][h]}
PRIOR_SHIFTS = {False: lambda card, h: 0.0,
                True: lambda card, h: logit(card["hospitals"][h]["prior"]) - logit(card["global"]["prior"])}


@dataclass(frozen=True)
class Predictor:
    model: HeartMLP
    card: dict
    cfg: dict

    @classmethod
    def load(cls, reports_dir: Path, cfg: dict) -> "Predictor":
        return cls(*bundle.load(reports_dir, cfg), cfg)

    def encode(self, patient: dict, hospital: str) -> np.ndarray:
        """Raw patient dict -> encoded inputs (features order), gaps filled from the card."""
        return encode.row(patient, self.cfg, self.card["hospitals"][hospital].get("fill", {}))

    def standardise(self, patient: dict, hospital: str) -> np.ndarray:
        stats = SCALERS[self.card["fixes"]["scaler"]](self.card, hospital)
        return (self.encode(patient, hospital) - np.array(stats["scaler_mean"])) / np.array(stats["scaler_scale"])

    @torch.no_grad()
    def predict(self, patient: dict, hospital: str) -> dict:
        z = self.standardise(patient, hospital).astype(np.float32)
        raw = float(self.model(torch.from_numpy(z[None]))[0])
        shift = PRIOR_SHIFTS[bool(self.card["fixes"]["prior_correction"])](self.card, hospital)
        final = raw + shift
        return {
            "hospital": hospital,
            "z": {f: round(float(v), 3) for f, v in zip(self.card["features"], z)},
            "logit_raw": raw, "prior_shift": shift, "logit": final,
            "probability": sigmoid(final), "label": LABELS[int(final > 0)],
        }
