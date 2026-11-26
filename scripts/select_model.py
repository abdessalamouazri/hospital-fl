"""Federated hyperparameter sweep with real Flower runs (3 seeds each).
Stage A: architecture {[], [8], [16], [32], [16, 16]}; Stage B: learning rate x
FedProx mu on the chosen architecture. Each run edits config.yaml in place
(backup restored at the end), runs `flwr run . local-sim --stream` (blocks until
the run ends) and reads the run_finished event with its own run id. Rows go to
reports/sweep_runs.jsonl (re-running resumes from it), the table to reports/model_selection.md.
"""
import json
import re
import shutil
import subprocess

import yaml

from hospital_fl.report import sweep
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.report.json_writer import read_events
from hospital_fl.settings import CONFIG_PATH

SEEDS = [42, 43, 44]
ARCHS = {"linear": [], "h8": [8], "h16": [16], "h32": [32], "h16x16": [16, 16]}
RATES, MUS = [0.003, 0.01, 0.03], [0.0, 0.1, 0.5]
BACKUP = CONFIG_PATH.with_suffix(".yaml.bak")
ROWS = REPORTS_DIR / "sweep_runs.jsonl"
DONE: dict = {}


def run_once(name: str, base: dict, **over) -> dict:
    """Write the config variant, run one federation, return its result row (or the stored one)."""
    if (name, over["seed"]) in DONE:
        return DONE[(name, over["seed"])]
    cfg = {**base, "seed": over["seed"], "model": {**base["model"], "hidden_units": over["hidden_units"]},
           "train": {**base["train"], "learning_rate": over["learning_rate"], "proximal_mu": over["proximal_mu"]}}
    CONFIG_PATH.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    out = subprocess.run(["flwr", "run", ".", "local-sim", "--stream"], check=True, capture_output=True, text=True).stdout
    run_id = int(re.search(r"Successfully started run (\d+)", out).group(1))
    done = [e for e in read_events(REPORTS_DIR / "server.jsonl") if e["event"] == "run_finished" and e["run_id"] == run_id][0]
    row = {"name": name, **over, "parameters": done["parameters"], "best_round": done["best_round"],
           "val_loss": done["final_metrics"]["val_loss"], "accuracy": done["final_metrics"]["accuracy"],
           "loss": done["final_metrics"]["loss"], "run_id": done["run_id"]}
    with open(ROWS, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")
    print(f"{name:10s} seed {over['seed']}  val {row['val_loss']:.3f}  acc {row['accuracy']:.3f}  round {row['best_round']}", flush=True)
    return row


def main() -> None:
    base = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    DONE.update({(r["name"], r["seed"]): r for r in sweep.load_rows(ROWS)})
    shutil.copy(CONFIG_PATH, BACKUP)
    lr, mu = base["train"]["learning_rate"], base["train"]["proximal_mu"]
    try:
        stage_a = [run_once(n, base, seed=s, hidden_units=h, learning_rate=lr, proximal_mu=mu)
                   for n, h in ARCHS.items() for s in SEEDS]
        arch = sweep.one_se_choice(sweep.summarise(stage_a), base["train"]["rounds"])
        hidden = ARCHS[arch["name"]]
        stage_b = [run_once(f"lr{r}_mu{m}", base, seed=s, hidden_units=hidden, learning_rate=r, proximal_mu=m)
                   for r in RATES for m in MUS for s in SEEDS]
        final = sweep.one_se_choice(sweep.summarise(stage_b), base["train"]["rounds"])
        text = "# Model selection (federated sweep, one-standard-error rule)\n\n"
        text += sweep.markdown("Stage A: architecture", sweep.summarise(stage_a), arch)
        text += sweep.markdown(f"Stage B: learning rate x FedProx mu on {arch['name']}", sweep.summarise(stage_b), final)
        (REPORTS_DIR / "model_selection.md").write_text(text, encoding="utf-8")
        print("chosen:", arch["name"], final["name"])
    finally:
        shutil.move(BACKUP, CONFIG_PATH)


if __name__ == "__main__":
    main()
