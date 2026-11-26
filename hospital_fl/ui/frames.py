"""DataFrames for the monitor's charts and tables, built from the event lists."""
import json

import pandas as pd

from hospital_fl.model import bundle
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.ui import events

ROUND_COLS = ["round", "train_loss", "val_loss", "loss", "accuracy", "val_accuracy", "clients"]


def rounds(server_events: list[dict]) -> pd.DataFrame:
    """One row per round: aggregated train loss, validation and test metrics."""
    trained = pd.DataFrame(events.of_kind(server_events, "round_trained"))
    evaluated = pd.DataFrame(events.of_kind(server_events, "round_evaluated"))
    both = (trained.merge(evaluated, on="round", how="outer", suffixes=("", "_eval"))
            if not trained.empty and not evaluated.empty else pd.concat([trained, evaluated]))
    return both.reindex(columns=[c for c in ROUND_COLS if c in both.columns]).sort_values("round")


def hospital_rounds(cfg: dict, run_id: int) -> pd.DataFrame:
    """Per-hospital test/validation metrics per round (local_evaluate events)."""
    frames = [pd.DataFrame(events.of_kind(events.for_run(events.load(f"hospital_{h}"), run_id), "local_evaluate"))
              for h in cfg["data"]["hospitals"]]
    df = pd.concat([f for f in frames if not f.empty], ignore_index=True) if any(not f.empty for f in frames) else pd.DataFrame()
    return df.rename(columns={"num-examples": "test_rows"})


def hospital_audit(cfg: dict, run_id: int) -> pd.DataFrame:
    """What each hospital did with its own rows before training (data_prepared events)."""
    rows = []
    for name in cfg["data"]["hospitals"]:
        prepared = events.first(events.for_run(events.load(f"hospital_{name}"), run_id), "data_prepared")
        rows.append(_audit_row(name, prepared))
    return pd.DataFrame(rows)


def _audit_row(name: str, prepared: dict) -> dict:
    split, steps = prepared.get("split", {}), prepared.get("cleaning", [])
    gaps = next((s for s in steps if s["step"] == "handle_gaps"), {})
    return {"hospital": name, "train": split.get("train_rows"), "val": split.get("val_rows"), "test": split.get("test_rows"),
            "prior": split.get("prior"), "gaps": ", ".join(f"{k} {v}" for k, v in gaps.get("gaps", {}).items()) or "none",
            "imputation fill": ", ".join(f"{k} {v}" for k, v in split.get("imputation_fill", {}).items())}


def worst(hospital_df: pd.DataFrame) -> str | None:
    """Hospital with the highest test loss at the last evaluated round."""
    last = hospital_df[hospital_df["round"] == hospital_df["round"].max()] if not hospital_df.empty else hospital_df
    return None if last.empty else str(last.sort_values("loss").iloc[-1]["hospital"])


def at_best(hospital_df: pd.DataFrame, best_round: int) -> dict[str, float]:
    """Per-hospital test accuracy at the round that was kept."""
    kept = hospital_df[hospital_df["round"] == best_round] if not hospital_df.empty else hospital_df
    return {str(r["hospital"]): float(r["accuracy"]) for _, r in kept.iterrows()}


def current(all_runs: list[dict]) -> int:
    """Index of the run that produced the model card in reports/ (newest run otherwise)."""
    card = json.loads((REPORTS_DIR / bundle.CARD).read_text(encoding="utf-8")) if (REPORTS_DIR / bundle.CARD).exists() else {}
    ids = [r["run_id"] for r in all_runs]
    return ids.index(card["run_id"]) if card.get("run_id") in ids else 0
