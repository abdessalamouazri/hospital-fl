"""Evaluate the trained global model (reports/global_model.*) on every hospital's
test rows, the way a clinic would judge it: accuracy against the majority
baseline, AUC, sensitivity/specificity, Brier score, calibration error, the
confusion matrix, and a threshold table for VA. Writes reports/evaluation.md.

    python scripts/evaluate_model.py
"""
import numpy as np

from hospital_fl import settings
from hospital_fl.fl.hospital import build_hospital
from hospital_fl.model import bundle
from hospital_fl.report import metrics
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.report.tables import probabilities, table

COLS = ["hospital", "n", "prevalence", "majority_baseline", "accuracy", "auc", "sensitivity", "specificity",
        "precision", "brier", "ece", "log_loss", "tp", "fn", "fp", "tn"]


def score(model, card, name: str, split_name: str) -> tuple[np.ndarray, np.ndarray]:
    hospital = build_hospital(name)
    x = {"val": hospital.split.x_val, "test": hospital.split.x_test}[split_name]
    y = {"val": hospital.split.y_val, "test": hospital.split.y_test}[split_name]
    return y, probabilities(model, card, hospital, x)


def section(model, card, cfg, split_name: str) -> str:
    rows, ys, ps = [], [], []
    for name in cfg["data"]["hospitals"]:
        y, p = score(model, card, name, split_name)
        rows.append({"hospital": name, **metrics.summary(y, p)})
        ys.append(y), ps.append(p)
    rows.append({"hospital": "**all (pooled)**", **metrics.summary(np.concatenate(ys), np.concatenate(ps))})
    return f"### {split_name} rows\n\n" + table(rows, COLS)


def main() -> None:
    cfg = settings.load()
    model, card = bundle.load(REPORTS_DIR, cfg)
    text = ["# Evaluation of the global model", "",
            f"Architecture `{cfg['model']['hidden_units']}` ({card['model']['parameters']} parameters), "
            f"fixes {card['fixes']}, encoding {card['encoding']}.", "",
            "Decision threshold 0.5 on the prior-corrected probability. `ece` = expected calibration error "
            "(10 bins); `brier` = mean squared error of the probability. Sensitivity = sick patients caught.", ""]
    text += [section(model, card, cfg, "test"), section(model, card, cfg, "val")]
    y, p = score(model, card, "va", "test")
    text += ["### Threshold trade-off at Long Beach VA (test rows)", "",
             table(metrics.threshold_table(y, p), ["threshold", "accuracy", "sensitivity", "specificity", "fn", "fp"]),
             "A clinic that fears missed cases lowers the threshold and accepts more false alarms.", ""]
    (REPORTS_DIR / "evaluation.md").write_text("\n".join(text), encoding="utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    main()
