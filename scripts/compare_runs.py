"""Compare two kept model bundles on the same real validation and test rows.

    python scripts/compare_runs.py real augmented

reads reports/global_model_<a>.{pt,json} and reports/global_model_<b>.{pt,json}
and writes reports/augmentation.md: the data each run trained on, the run
facts, and per-hospital metrics side by side with the accuracy difference.
"""
import sys

from hospital_fl import settings
from hospital_fl.report import compare
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.report.tables import table

DATA_COLS = ["hospital", "real_train", "synthetic_train", "val", "test", "real_prior"]


def metric_table(rows: list[dict], labels: tuple[str, str]) -> str:
    cols = ["hospital", "n"] + [f"{m}_{lab}" for m in compare.METRICS for lab in labels] + ["delta_accuracy"]
    header = {c: c.replace("_", " ") for c in cols}
    header["delta_accuracy"] = f"Δ accuracy ({labels[1]} − {labels[0]})"
    return table(rows, cols, header)


def main(a: str = "real", b: str = "augmented") -> None:
    cfg = settings.load()
    bundle_a, bundle_b = compare.load(f"global_model_{a}", cfg), compare.load(f"global_model_{b}", cfg)
    facts = {a: compare.run_facts(bundle_a[1]), b: compare.run_facts(bundle_b[1])}
    text = ["# Real data vs AI-augmented data", "",
            f"Same model ({cfg['model']['hidden_units'] or 'logistic regression'}), same seed {cfg['seed']}, same five "
            "hospitals, same real validation and test rows. The only difference is what the optimiser saw during "
            f"training: `{a}` = real training rows only; `{b}` = real rows plus the frozen synthetic rows of "
            "`data/synthetic/` (see `reports/synthetic_fidelity.md`). Scaler, prior and FedAvg weights are real-only in both.", "",
            "## Runs", "", table([{"run": k, **v} for k, v in facts.items()], ["run", "run_id", "best_round", "rounds_run", "augment"]),
            "## Rows each hospital trained on", "", table(compare.data_rows(bundle_b[1], cfg), DATA_COLS)]
    for part in ("test", "val"):
        rows = compare.side_by_side(bundle_a, bundle_b, (a, b), cfg, part)
        text += [f"## {part} rows", "", metric_table(rows, (a, b))]
    text += ["Sensitivity = sick patients caught; specificity = healthy patients cleared; brier = mean squared "
             "error of the probability (lower is better). A positive Δ means the augmented run scored higher.", ""]
    (REPORTS_DIR / "augmentation.md").write_text("\n".join(text), encoding="utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    main(*sys.argv[1:3])
