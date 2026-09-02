"""API integration tests."""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_list_scenarios(client):
    response = await client.get("/api/v1/scenarios")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_simulation_start(client):
    response = await client.post(
        "/api/v1/simulation/start",
        json={"scenario_id": "default_mce", "mode": 0, "seed": 42},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["scenario_id"] == "default_mce"
    await client.post("/api/v1/simulation/stop")
