"""Read the JSON Lines reports back, grouped by Flower run, for the monitor."""
from pathlib import Path

from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.report.json_writer import read_events


def load(actor: str, reports_dir: Path = REPORTS_DIR) -> list[dict]:
    path = reports_dir / f"{actor}.jsonl"
    return read_events(path) if path.exists() else []


def for_run(events: list[dict], run_id: int) -> list[dict]:
    return [e for e in events if e["run_id"] == run_id]


def first(events: list[dict], kind: str) -> dict:
    return next((e for e in events if e["event"] == kind), {})


def of_kind(events: list[dict], kind: str) -> list[dict]:
    return [e for e in events if e["event"] == kind]


# How each server event updates the one-line summary of its run
def _started(run: dict, e: dict) -> None:
    run.update(ceiling=e["config"]["train"]["rounds"], patience=e["config"]["train"].get("patience", 0),
               expected=e["expected_clients"], inputs=len(e["features"]), parameters=e["model"]["parameters"])


def _evaluated(run: dict, e: dict) -> None:
    run.update(rounds=max(run["rounds"], e["round"]), accuracy=e.get("accuracy"), val_loss=e.get("val_loss"),
               best_round=e.get("best_round"), last=e["time"])


def _finished(run: dict, e: dict) -> None:
    """Runs before Phase 7 have no best_round / rounds_run: the last round was kept."""
    run.update(finished=True, accuracy=e["final_metrics"].get("accuracy"), loss=e["final_metrics"].get("loss"),
               best_round=e.get("best_round", run["rounds"]), rounds=e.get("rounds_run", run["rounds"]), last=e["time"])


UPDATE = {"run_started": _started, "round_evaluated": _evaluated, "run_finished": _finished}


def runs(server_events: list[dict]) -> list[dict]:
    """One summary per run_id, newest first."""
    by: dict[int, dict] = {}
    for e in server_events:
        run = by.setdefault(e["run_id"], {"run_id": e["run_id"], "started": e["time"], "last": e["time"], "finished": False,
                                          "rounds": 0, "ceiling": None, "patience": 0, "expected": None, "accuracy": None,
                                          "val_loss": None, "best_round": None, "inputs": None, "parameters": None})
        UPDATE.get(e["event"], lambda r, e: None)(run, e)
    return sorted(by.values(), key=lambda r: r["started"], reverse=True)


def status(run: dict) -> str:
    """Why the run is where it is, in one sentence."""
    early = run["finished"] and run["ceiling"] and run["rounds"] < run["ceiling"]
    return {
        (True, True): f"stopped early: validation loss did not improve for {run['patience']} rounds",
        (True, False): "finished at the round ceiling",
        (False, False): f"running · last event {run['last'][11:19]} UTC",
        (False, True): "running",
    }[(bool(run["finished"]), bool(early))]
