"""Repository pattern for persistence abstraction."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.simulation import AllocationModel, KPISnapshotModel, ScenarioModel, SimulationRunModel
from app.schemas.simulation import KPIResponse


class SimulationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_run(self, scenario_id: str, mode: int, seed: int) -> SimulationRunModel:
        run = SimulationRunModel(scenario_id=scenario_id, mode=mode, seed=seed, status="running")
        self.session.add(run)
        await self.session.commit()
        await self.session.refresh(run)
        return run

    async def complete_run(self, run_id: int) -> None:
        result = await self.session.get(SimulationRunModel, run_id)
        if result:
            result.status = "completed"
            result.ended_at = datetime.now(timezone.utc)
            await self.session.commit()

    async def save_kpi_snapshot(
        self, kpis: KPIResponse, simulation_time: float, run_id: int | None = None
    ) -> KPISnapshotModel:
        snap = KPISnapshotModel(
            run_id=run_id,
            simulation_time=simulation_time,
            waiting_time=kpis.waiting_time,
            length_of_stay=kpis.length_of_stay,
            icu_occupancy_rate=kpis.icu_occupancy_rate,
            time_to_triage=kpis.time_to_triage,
            resource_utilization=kpis.resource_utilization,
            adjusted_mortality_rate=kpis.adjusted_mortality_rate,
            saturation_index=kpis.saturation_index,
        )
        self.session.add(snap)
        await self.session.commit()
        await self.session.refresh(snap)
        return snap

    async def list_scenarios(self) -> list[ScenarioModel]:
        result = await self.session.execute(select(ScenarioModel))
        return list(result.scalars().all())

    async def upsert_scenario(self, scenario_id: str, name: str, description: str, config: dict) -> None:
        existing = await self.session.get(ScenarioModel, scenario_id)
        if existing:
            existing.name = name
            existing.description = description
            existing.config_json = json.dumps(config)
        else:
            self.session.add(
                ScenarioModel(
                    id=scenario_id,
                    name=name,
                    description=description,
                    config_json=json.dumps(config),
                )
            )
        await self.session.commit()


class AllocationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save_allocation(self, allocation) -> AllocationModel:
        model = AllocationModel(
            id=allocation.id,
            patient_id=allocation.patient_id,
            resource_id=allocation.resource_id,
            resource_type=allocation.resource_type,
            score=allocation.score,
            status=allocation.status.value,
        )
        self.session.add(model)
        await self.session.commit()
        return model

    async def get_allocation(self, allocation_id: str) -> AllocationModel | None:
        return await self.session.get(AllocationModel, allocation_id)

    async def update_status(self, allocation_id: str, status: str) -> AllocationModel | None:
        model = await self.get_allocation(allocation_id)
        if model:
            model.status = status
            await self.session.commit()
        return model

    async def list_pending(self) -> list[AllocationModel]:
        result = await self.session.execute(
            select(AllocationModel).where(AllocationModel.status == "pending")
        )
        return list(result.scalars().all())
