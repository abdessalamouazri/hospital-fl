"""Listener that prints every event as one readable line."""
import json


def console_listener(event: str, payload: dict) -> None:
    body = json.dumps(payload, default=str)
    print(f"[{event}] {body[:400]}", flush=True)
