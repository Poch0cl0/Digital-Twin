"""Doctor agent - provides clinical capacity."""

from __future__ import annotations

import simpy

from simulation.agents.base_agent import BaseAgent
from simulation.core.domain import HumanRole


class DoctorAgent(BaseAgent):
    def __init__(self, agent_id: str, simulator) -> None:
        super().__init__(agent_id, simulator)
        staff = simulator.state.staff.get(agent_id)
        if staff:
            staff.role = HumanRole.DOCTOR

    def run(self):
        while True:
            staff = self.simulator.state.staff[self.agent_id]
            staff.available = True
            yield self.env.timeout(self.simulator.params.get("staff_shift_tick", 30.0))
            staff.fatigue = min(1.0, staff.fatigue + 0.02)
            self.simulator.state.sd_state.stocks["staff_fatigue"] = max(
                self.simulator.state.sd_state.stocks.get("staff_fatigue", 0.0),
                staff.fatigue,
            )
