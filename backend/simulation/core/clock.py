"""Simulation clock tracking."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SimulationClock:
    current_time: float = 0.0
    step_size: float = 1.0

    def advance(self, delta: float | None = None) -> float:
        delta = delta if delta is not None else self.step_size
        self.current_time += delta
        return self.current_time

    def to_dict(self) -> dict:
        return {"current_time": self.current_time, "step_size": self.step_size}

    @classmethod
    def from_dict(cls, data: dict) -> SimulationClock:
        return cls(
            current_time=data.get("current_time", 0.0),
            step_size=data.get("step_size", 1.0),
        )
