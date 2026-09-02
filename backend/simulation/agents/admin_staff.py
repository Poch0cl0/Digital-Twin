"""Administrative staff agent."""

from __future__ import annotations

from simulation.agents.base_agent import BaseAgent
from simulation.core.domain import HumanRole


class AdminStaffAgent(BaseAgent):
    def __init__(self, agent_id: str, simulator) -> None:
        super().__init__(agent_id, simulator)
        staff = simulator.state.staff.get(agent_id)
        if staff:
            staff.role = HumanRole.ADMIN

    def run(self):
        while True:
            staff = self.simulator.state.staff[self.agent_id]
            staff.available = True
            yield self.env.timeout(self.simulator.params.get("admin_tick", 60.0))
