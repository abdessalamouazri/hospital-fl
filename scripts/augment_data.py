"""Make the frozen synthetic rows for every hospital (config.yaml -> augment)
and write the fidelity report.

    python scripts/augment_data.py

Per hospital: build the real split (same seed as training), fit the CVAE on the
real TRAINING rows only, sample ratio x rows, snap them onto the encoding, write
data/synthetic/<hospital>.csv + .json. reports/synthetic_fidelity.md then shows
the realism checks: marginals, correlation gap, class balance, copies, a
real-vs-synthetic detectability AUC, and sample patients side by side.
data/raw is never changed.
"""
from hospital_fl import settings
from hospital_fl.augment import fidelity, show, store, synth
from hospital_fl.fl.hospital import build_hospital
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.report.tables import table

SUMMARY = ["hospital", "real_rows", "synthetic_rows", "real_prior", "synth_prior", "correlation_gap",
           "detectability_auc", "copies_of_real_rows", "real_twins", "median_nearest_distance", "fit_loss_first", "fit_loss_last"]
MARGINS = ["feature", "real_mean", "synth_mean", "real_std", "synth_std"]
FLAG_AUC = 0.8  # above this the classifier tells real from synthetic too easily: flagged in the report


def verdict(row: dict) -> str:
    return {True: "flagged: too easy to tell apart", False: "ok"}[row["detectability_auc"] > FLAG_AUC]


def one(name: str, cfg: dict) -> tuple[dict, str]:
    split = build_hospital(name).split
    x, y, info = synth.generate(split, cfg)
    path = store.save(name, x, y, info, cfg)
    row = {"hospital": name, **fidelity.report(split.x_train, split.y_train, x, y, split.scaler_scale, cfg["seed"]),
           "fit_loss_first": info["fit_loss_first"], "fit_loss_last": info["fit_loss_last"]}
    row["verdict"] = verdict(row)
    print(f"{name:12s} {len(y):4d} rows -> {path}  corr gap {row['correlation_gap']}  detect AUC {row['detectability_auc']}  {row['verdict']}")
    people = show.samples(split.x_train, split.y_train, cfg, 5, cfg["seed"], "real") + show.samples(x, y, cfg, 5, cfg["seed"], "synthetic")
    detail = (f"### {name}\n\n{table(people, list(people[0]))}\n"
              + table(fidelity.marginals(split.x_train, x, settings.features(cfg)), MARGINS))
    return row, detail


def main() -> None:
    cfg = settings.load()
    aug = cfg["augment"]
    results = [one(name, cfg) for name in cfg["data"]["hospitals"]]
    text = ["# Synthetic data fidelity", "",
            f"Generator `{aug['method']}` {aug['cvae']}, ratio {aug['ratio']} synthetic row per real training row, "
            f"seed {cfg['seed']}. Fitted per hospital on its own real training rows only; validation and test rows "
            "were never shown to the generator. `correlation_gap` = mean |corr_real - corr_synth| over input pairs "
            "(0 = identical structure). `detectability_auc` = a gradient-boosted classifier trying to tell real from "
            f"synthetic rows (0.5 = indistinguishable, 1.0 = obviously fake; above {FLAG_AUC} is flagged). "
            "`copies_of_real_rows` counts synthetic rows equal to a real patient; `real_twins` is the baseline: real patients identical to another real patient (few free columns make exact matches common). `median_nearest_distance` = median "
            "standardised distance from a synthetic row to its closest real row. No clinician validated the rows: "
            "realism here is statistical.", "",
            table([r for r, _ in results], SUMMARY + ["verdict"]),
            "## Sample patients (5 real, 5 synthetic per hospital) and per-input marginals", ""] + [d for _, d in results]
    (REPORTS_DIR / "synthetic_fidelity.md").write_text("\n".join(text), encoding="utf-8")
    print(f"-> {REPORTS_DIR / 'synthetic_fidelity.md'}")


if __name__ == "__main__":
    main()
