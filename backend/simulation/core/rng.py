"""Reproducible random number generation."""

from __future__ import annotations

import random
from dataclasses import dataclass

import numpy as np


@dataclass
class SimulationRNG:
    seed: int

    def __post_init__(self) -> None:
        self._py_rng = random.Random(self.seed)
        self._np_rng = np.random.default_rng(self.seed)

    def fork(self, offset: int = 0) -> SimulationRNG:
        return SimulationRNG(seed=self.seed + offset)

    def random(self) -> float:
        return self._py_rng.random()

    def randint(self, a: int, b: int) -> int:
        return self._py_rng.randint(a, b)

    def choice(self, seq: list):
        return self._py_rng.choice(seq)

    def exponential(self, scale: float) -> float:
        return float(self._np_rng.exponential(scale))

    def uniform(self, low: float, high: float) -> float:
        return float(self._np_rng.uniform(low, high))

    def to_dict(self) -> dict:
        return {"seed": self.seed}

    @classmethod
    def from_dict(cls, data: dict) -> SimulationRNG:
        return cls(seed=data["seed"])
