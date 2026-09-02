"""Scenario API routes."""

from pathlib import Path

import yaml
from fastapi import APIRouter

from app.core.config import settings
from app.schemas.simulation import ScenarioResponse

router = APIRouter(prefix="/scenarios", tags=["scenarios"])


@router.get("", response_model=list[ScenarioResponse])
async def list_scenarios():
    path = settings.scenarios_path
    if not path.exists():
        return [ScenarioResponse(id="default_mce", name="Default MCE", description="60 victims in 30 min")]
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    scenarios = []
    for sid, cfg in data.get("scenarios", {}).items():
        scenarios.append(
            ScenarioResponse(
                id=sid,
                name=cfg.get("name", sid),
                description=cfg.get("description"),
            )
        )
    return scenarios
