"""API integration tests."""

from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.api import audited_route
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


@pytest.mark.asyncio
async def test_simulation_operation_records_route_for_browser_session(client, monkeypatch):
    recorded = []
    session = uuid4()

    async def record(*event):
        recorded.append(event)

    monkeypatch.setattr(audited_route, "record", record)
    reply = await client.post("/api/v1/simulation/stop", headers={"X-Session-Id": str(session)})

    assert reply.status_code == 200
    assert recorded == [(session, "/simulation/stop", "api", "200")]
