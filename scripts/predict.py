"""Score one patient from the command line with the trained global model.

    python scripts/predict.py va thalach=150 age=63 cp=4
    python scripts/predict.py --all thalach=150        # same patient, every hospital

Features not given take the default from config.yaml -> ui.ranges. Prints the
full transparent result as JSON: z-scores, raw logit, prior shift, probability.
"""
import json
import sys

from hospital_fl import settings
from hospital_fl.model.inference import Predictor
from hospital_fl.report.bus_factory import REPORTS_DIR


def defaults(cfg: dict) -> dict:
    return {name: spec[3] for name, spec in cfg["ui"]["ranges"].items()}


def parse(args: list[str], cfg: dict) -> tuple[list[str], dict]:
    """First non key=value token is the hospital; --all means every hospital."""
    pairs = dict(a.split("=", 1) for a in args if "=" in a)
    patient = {**defaults(cfg), **{k: float(v) for k, v in pairs.items()}}
    picks = [a for a in args if "=" not in a and a != "--all"] or cfg["data"]["hospitals"]
    return picks, patient


def main(argv: list[str]) -> None:
    cfg = settings.load()
    hospitals, patient = parse(argv, cfg)
    predictor = Predictor.load(REPORTS_DIR, cfg)
    results = [predictor.predict(patient, h) for h in hospitals]
    print(json.dumps({"patient": patient, "results": results}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
