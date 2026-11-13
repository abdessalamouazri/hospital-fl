"""Listener that appends every event as one JSON line (JSON Lines format).

Flower may run a hospital in several processes, even at the same time, so the
listener keeps no state: each event is appended to the file in one write.
Nothing is lost between processes and the report is complete even if the run
is interrupted. Each line carries the Flower run id so several runs can share
one file without ambiguity.
"""
import json
from datetime import datetime, timezone
from pathlib import Path


class JsonReport:
    def __init__(self, path: Path, run_id: int = 0) -> None:
        self.path = path
        self.run_id = run_id

    def __call__(self, event: str, payload: dict) -> None:
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        record = {"time": stamp, "run_id": self.run_id, "event": event, **payload}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, default=str) + "\n")


def read_events(path: Path) -> list[dict]:
    """Load a report file back into a list of event dicts."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]
