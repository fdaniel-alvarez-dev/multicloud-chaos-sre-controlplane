from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from controlplane.core.config import Settings
from controlplane.core.cost import CostAnomalyService
from controlplane.core.drills import DrillRunner
from controlplane.core.metrics import METRICS
from controlplane.core.slo import SLORegistry
from controlplane.models import (
    DrillRunRequest,
    DrillRunResponse,
    SLORegisterResponse,
    StatusResponse,
)
from controlplane.storage import JsonStateStore

settings = Settings.load()
store = JsonStateStore(settings.state_dir)
slo_registry = SLORegistry(settings.slo_dir)
drills = DrillRunner(settings=settings, store=store, slo_registry=slo_registry)
cost = CostAnomalyService(settings=settings, store=store)

app = FastAPI(title="Multicloud Chaos SRE Controlplane", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/slo/register", response_model=SLORegisterResponse)
def register_slos() -> SLORegisterResponse:
    loaded = slo_registry.load_all()
    METRICS.slos_loaded.set(len(loaded))
    return SLORegisterResponse(loaded=len(loaded), slos=[s.name for s in loaded])


@app.get("/slo/{service}/budget")
def slo_budget(service: str) -> dict:
    slos = slo_registry.by_service(service)
    if not slos:
        raise HTTPException(status_code=404, detail=f"no SLOs for service={service}")
    return {
        "service": service,
        "slos": [
            {
                "name": s.name,
                "objective": s.objective,
                "window_days": s.window_days,
                "error_budget_seconds": s.error_budget_seconds(),
            }
            for s in slos
        ],
    }


@app.post("/drills/run", response_model=DrillRunResponse)
def run_drill(req: DrillRunRequest) -> DrillRunResponse:
    try:
        result = drills.run(req)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.get("/status", response_model=StatusResponse)
def status() -> StatusResponse:
    return drills.status()


@app.get("/cost/anomalies")
def cost_anomalies() -> dict[str, Any]:
    return cost.detect_and_correlate()


@app.get("/__debug/settings")
def debug_settings() -> dict[str, Any]:
    return settings.model_dump()
