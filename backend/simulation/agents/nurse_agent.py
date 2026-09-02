"""Nurse agent."""

from __future__ import annotations

from simulation.agents.base_agent import BaseAgent
from simulation.core.domain import HumanRole


class NurseAgent(BaseAgent):
    def __init__(self, agent_id: str, simulator) -> None:
        super().__init__(agent_id, simulator)
        staff = simulator.state.staff.get(agent_id)
        if staff:
            staff.role = HumanRole.NURSE

    def run(self):
        while True:
            staff = self.simulator.state.staff[self.agent_id]
            staff.available = True
            yield self.env.timeout(self.simulator.params.get("staff_shift_tick", 30.0))
            staff.fatigue = min(1.0, staff.fatigue + 0.015)
