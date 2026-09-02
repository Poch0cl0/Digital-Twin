"""Lightweight event bus for simulation notifications."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Callable


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[Callable[[dict[str, Any]], None]]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: Callable[[dict[str, Any]], None]) -> None:
        self._handlers[event_type].append(handler)

    def publish(self, event_type: str, payload: dict[str, Any] | None = None) -> None:
        payload = payload or {}
        for handler in self._handlers.get(event_type, []):
            handler(payload)

    def clear(self) -> None:
        self._handlers.clear()
