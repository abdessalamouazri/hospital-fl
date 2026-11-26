"""The ledger tab: every event of a run in time order, each line saying what
crossed the hospital boundary. The sentence per event kind is a dispatch
table; an unknown kind falls back to its name."""
import pandas as pd

from hospital_fl.ui import events

SENTENCES = {
    "run_started": lambda e: f"server built a {e['model']['parameters']}-parameter model on {len(e['features'])} inputs; "
                             f"expects {e['expected_clients']} hospitals",
    "data_prepared": lambda e: f"{e['hospital']} cleaned and split its own rows "
                               f"({e['split']['train_rows']} train / {e['split']['val_rows']} val / {e['split']['test_rows']} test). Nothing sent.",
    "moments_shared": lambda e: f"{e['hospital']} sent Σx, Σx² over its {e['n']} training rows and {e['positives']} positives. No rows.",
    "moments_pooled": lambda e: f"server pooled the sums into one mean/std and a prior of {e['global_prior']:.3f} over {e['train_rows']} rows",
    "local_train": lambda e: f"{e['hospital']} trained locally (round {e['round']}, loss {e['train_loss']:.3f}) and sent its weights",
    "round_trained": lambda e: f"server averaged {e['clients']} weight vectors into one (round {e['round']}, train loss {e['train_loss']:.3f})",
    "local_evaluate": lambda e: f"{e['hospital']} scored the global model on its val/test rows (round {e['round']}, "
                                f"test acc {e['accuracy']:.3f}) and sent the metrics",
    "round_evaluated": lambda e: f"server aggregated round {e['round']}: val loss {e['val_loss']:.3f}, test acc {e['accuracy']:.3f}"
                                 + {True: " · new best", False: ""}[e.get("best_round") == e["round"]],
    "run_finished": lambda e: f"server kept round {e['best_round']} of {e['rounds_run']} and wrote the model card",
}

ACTOR = {"server": "server"}


def _sentence(e: dict) -> str:
    return SENTENCES.get(e["event"], lambda e: e["event"])(e)


def table(cfg: dict, run_id: int) -> pd.DataFrame:
    """All events of one run, merged across the server and hospital files."""
    rows = events.for_run(events.load("server"), run_id)
    for name in cfg["data"]["hospitals"]:
        rows += events.for_run(events.load(f"hospital_{name}"), run_id)
    rows.sort(key=lambda e: e["time"])
    return pd.DataFrame([{"time (UTC)": e["time"][11:19], "actor": e.get("hospital", "server"),
                          "what crossed the boundary": _sentence(e)} for e in rows])
