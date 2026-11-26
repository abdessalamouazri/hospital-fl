"""The inference bundle: weights plus everything needed to score a new
patient the same way the hospitals did (feature order, pooled scaler, pooled
prior, each hospital's own scaler and prior, the fixes that were active).
Written by the server at the end of a run; read by the CLI and the UI."""
import json
from pathlib import Path

import torch

from hospital_fl.model.mlp import HeartMLP, build_model, describe
from hospital_fl.settings import features

WEIGHTS = "global_model.pt"
CARD = "global_model.json"


def make(model: HeartMLP, pooled: dict, cfg: dict, run_id: int = 0) -> dict:
    data = cfg["data"]
    return {
        "run_id": run_id, "features": features(cfg),
        "encoding": {"one_hot": data.get("one_hot", {}), "missing_indicators": data.get("missing_indicators", []),
                     "impute": cfg["impute"]["strategy"]},
        "fixes": dict(cfg["fixes"]),
        "augment": {k: v for k, v in cfg.get("augment", {"enabled": False}).items() if k != "cvae"},
        "model": describe(model),
        "global": {"prior": pooled["global_prior"], "train_rows": pooled["train_rows"],
                   "scaler_mean": pooled["scaler_mean"], "scaler_scale": pooled["scaler_scale"]},
        "hospitals": pooled["hospitals"],
    }


def save(reports_dir: Path, model: HeartMLP, pooled: dict, cfg: dict, run_id: int = 0) -> dict:
    reports_dir.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), reports_dir / WEIGHTS)
    card = make(model, pooled, cfg, run_id)
    (reports_dir / CARD).write_text(json.dumps(card, indent=2), encoding="utf-8")
    return card


def load(reports_dir: Path, cfg: dict, stem: str = "global_model") -> tuple[HeartMLP, dict]:
    """The served bundle by default; `stem` picks a kept copy such as global_model_real."""
    card = json.loads((reports_dir / f"{stem}.json").read_text(encoding="utf-8"))
    model = build_model(len(card["features"]), cfg)
    model.load_state_dict(torch.load(reports_dir / f"{stem}.pt", map_location="cpu"))
    model.eval()
    return model, card
