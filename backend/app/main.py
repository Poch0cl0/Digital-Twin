"""MCEDT FastAPI application."""

from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import allocations, kpis, lab, patients, resources, scenarios, simulation
from app.api.websocket import websocket_endpoint
from app.core.config import settings
from app.core.database import engine, init_db
from app.core.logging import setup_logging
from app.services.simulation_orchestrator import orchestrator


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(settings.debug)
    await init_db()
    try:
        yield
    finally:
        await orchestrator.stop()
        await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="Mass Casualty Event Digital Twin API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(simulation.router, prefix=API_PREFIX)
app.include_router(patients.router, prefix=API_PREFIX)
app.include_router(resources.router, prefix=API_PREFIX)
app.include_router(kpis.router, prefix=API_PREFIX)
app.include_router(scenarios.router, prefix=API_PREFIX)
app.include_router(allocations.router, prefix=API_PREFIX)
app.include_router(lab.router, prefix=API_PREFIX)

app.add_api_websocket_route("/ws/state", websocket_endpoint)


@app.get("/health")
async def health():
    return {"status": "ok", "app": settings.app_name}


frontend_dist = os.getenv("FRONTEND_DIST")
if frontend_dist:
    dist = Path(frontend_dist)
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")
    app.mount("/data", StaticFiles(directory=dist / "data"), name="data")

    async def frontend():
        return FileResponse(dist / "index.html")

    for path in sorted(lab.PAGES):
        app.add_api_route(path, frontend, include_in_schema=False)
