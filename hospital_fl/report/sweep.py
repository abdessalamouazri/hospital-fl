"""Summarise sweep runs and pick a configuration by the one-standard-error
rule: among configurations whose mean validation loss is within one standard
error of the best, take the simplest (fewest parameters, then lowest mu, lr).

A run row looks like {"name", "seed", "parameters", "best_round", "val_loss",
"accuracy", "loss", **overrides}; the server's run_finished event supplies it.
"""
import json
import math
from collections import defaultdict
from pathlib import Path


def load_rows(path: Path) -> list[dict]:
    """Rows already recorded (one JSON object per line); empty if the file is absent."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    return [json.loads(line) for line in lines if line.strip()]


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def _sem(xs: list[float]) -> float:
    """Standard error of the mean (0 for a single run)."""
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) if len(xs) > 1 else 0.0


def summarise(rows: list[dict]) -> list[dict]:
    """One line per configuration name with means over seeds."""
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        groups[row["name"]].append(row)
    return [{
        "name": name, "runs": len(rs), "parameters": rs[0]["parameters"],
        "val_loss": _mean([r["val_loss"] for r in rs]), "val_sem": _sem([r["val_loss"] for r in rs]),
        "accuracy": _mean([r["accuracy"] for r in rs]), "loss": _mean([r["loss"] for r in rs]),
        "best_round": _mean([r["best_round"] for r in rs]),
        "simplicity": (rs[0]["parameters"], rs[0].get("proximal_mu", 0.0), rs[0].get("learning_rate", 0.0)),
    } for name, rs in groups.items()]


def one_se_choice(summary: list[dict], ceiling: float = math.inf) -> dict:
    """Simplest configuration within one s.e. of the best validation loss.
    Configurations whose best round sits at the round ceiling never converged
    (still improving when training was cut off), so they are not candidates."""
    best = min(summary, key=lambda s: s["val_loss"])
    threshold = best["val_loss"] + best["val_sem"]
    candidates = [s for s in summary if s["val_loss"] <= threshold and s["best_round"] < ceiling]
    return min(candidates or [best], key=lambda s: s["simplicity"])


def markdown(title: str, summary: list[dict], chosen: dict) -> str:
    lines = [f"## {title}", "",
             "| config | runs | params | val loss (mean ± s.e.) | test acc | test loss | best round | |",
             "|--------|-----:|-------:|------------------------:|---------:|----------:|-----------:|--|"]
    for s in sorted(summary, key=lambda s: s["val_loss"]):
        mark = "**chosen**" if s["name"] == chosen["name"] else ""
        lines.append(f"| {s['name']} | {s['runs']} | {s['parameters']} | {s['val_loss']:.3f} ± {s['val_sem']:.3f} "
                     f"| {s['accuracy']:.3f} | {s['loss']:.3f} | {s['best_round']:.1f} | {mark} |")
    lines += ["", f"One-standard-error rule: best mean val loss {min(s['val_loss'] for s in summary):.3f}; "
              f"simplest config within one s.e. of it that stopped before the round ceiling: **{chosen['name']}**.", ""]
    return "\n".join(lines)
