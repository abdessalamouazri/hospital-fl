"""Observer pattern: training code publishes events, listeners decide what
to do with them (print, write JSON, ...). Training never knows about outputs.
"""
from collections import defaultdict
from typing import Callable, Protocol

Listener = Callable[[str, dict], None]


class Publisher(Protocol):
    def publish(self, event: str, **payload) -> None: ...


class EventBus:
    """Minimal synchronous event bus. '*' subscribes to every event."""

    def __init__(self) -> None:
        self._listeners: dict[str, list[Listener]] = defaultdict(list)

    def subscribe(self, event: str, listener: Listener) -> None:
        self._listeners[event].append(listener)

    def publish(self, event: str, **payload) -> None:
        for listener in self._listeners[event] + self._listeners["*"]:
            listener(event, payload)
