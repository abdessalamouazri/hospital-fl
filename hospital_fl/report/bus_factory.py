"""Build the standard bus: console + JSON report for a given actor name."""
from pathlib import Path

from hospital_fl.report.console import console_listener
from hospital_fl.report.json_writer import JsonReport
from hospital_fl.report.observer import EventBus
from hospital_fl.settings import ROOT

REPORTS_DIR = ROOT / "reports"


def make_bus(actor: str, run_id: int = 0) -> EventBus:
    bus = EventBus()
    bus.subscribe("*", console_listener)
    bus.subscribe("*", JsonReport(REPORTS_DIR / f"{actor}.jsonl", run_id))
    return bus
