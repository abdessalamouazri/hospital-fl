"""Score two kept model bundles on the same real rows and lay the numbers side
by side (used by scripts/compare_runs.py)."""
import numpy as np

from hospital_fl.fl.hospital import build_hospital
from hospital_fl.model import bundle
from hospital_fl.report import metrics
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.report.json_writer import read_events
from hospital_fl.report.tables import probabilities

METRICS = ["accuracy", "auc", "sensitivity", "specificity", "brier"]


def load(stem: str, cfg: dict) -> tuple:
    return bundle.load(REPORTS_DIR, cfg, stem)


def run_facts(card: dict) -> dict:
    """best round / rounds run of the Flower run that produced this card (from server.jsonl)."""
    done = [e for e in read_events(REPORTS_DIR / "server.jsonl")
            if e["event"] == "run_finished" and e["run_id"] == card["run_id"]]
    facts = done[-1] if done else {}
    return {"run_id": card["run_id"], "best_round": facts.get("best_round", "–"), "rounds_run": facts.get("rounds_run", "–"),
            "augment": card.get("augment", {"enabled": False})}


def scores(model, card, name: str, part: str) -> tuple[np.ndarray, np.ndarray]:
    hospital = build_hospital(name)
    x = {"val": hospital.split.x_val, "test": hospital.split.x_test}[part]
    y = {"val": hospital.split.y_val, "test": hospital.split.y_test}[part]
    return y, probabilities(model, card, hospital, x)


def _row(name: str, pairs: dict, labels: tuple[str, str]) -> dict:
    row = {"hospital": name, "n": len(pairs[labels[0]][0])}
    for label in labels:
        row.update({f"{m}_{label}": metrics.summary(*pairs[label])[m] for m in METRICS})
    row["delta_accuracy"] = row[f"accuracy_{labels[1]}"] - row[f"accuracy_{labels[0]}"]
    return row


def side_by_side(a: tuple, b: tuple, labels: tuple[str, str], cfg: dict, part: str) -> list[dict]:
    """One row per hospital plus pooled: <metric>_<label> for both bundles and the accuracy delta."""
    per_hospital = {name: {lab: scores(*bund, name, part) for bund, lab in zip((a, b), labels)}
                    for name in cfg["data"]["hospitals"]}
    pooled = {lab: tuple(np.concatenate([per_hospital[n][lab][i] for n in per_hospital]) for i in (0, 1)) for lab in labels}
    return [_row(name, pairs, labels) for name, pairs in per_hospital.items()] + [_row("**all (pooled)**", pooled, labels)]


def data_rows(card_b: dict, cfg: dict) -> list[dict]:
    """Real train / synthetic / val / test counts per hospital, synthetic from the augmented card."""
    out = []
    for name in cfg["data"]["hospitals"]:
        s = build_hospital(name).split
        out.append({"hospital": name, "real_train": len(s.y_train), "synthetic_train": card_b["hospitals"][name].get("synthetic_rows", 0),
                    "val": len(s.y_val), "test": len(s.y_test), "real_prior": round(s.prior, 3)})
    return out
