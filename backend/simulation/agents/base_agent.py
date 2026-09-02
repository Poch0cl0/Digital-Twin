"""Base agent for SimPy-based ABS."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import simpy

if TYPE_CHECKING:
    from simulation.hybrid_simulator import HybridSimulator


class BaseAgent(ABC):
    def __init__(self, agent_id: str, simulator: HybridSimulator) -> None:
        self.agent_id = agent_id
        self.simulator = simulator
        self.env: simpy.Environment = simulator.env

    @abstractmethod
    def run(self):
        """SimPy process entry point."""
        ...

    def start(self) -> simpy.events.Process:
        return self.env.process(self.run())
