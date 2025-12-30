from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

RemediationMode = Literal["restart", "scale", "route-switch"]


class DrillRunRequest(BaseModel):
    scenario: str
    cluster: str = "cluster-a"
    service: str = "podinfo"
    namespace: str = "apps"
    dry_run: bool = False
    remediation: RemediationMode | None = None


class DrillRunResponse(BaseModel):
    drill_id: str
    scenario: str
    cluster: str
    started_at: datetime
    remediation_mode: RemediationMode
    chaos_applied: bool


class SLORegisterResponse(BaseModel):
    loaded: int
    slos: list[str]


class RemediationAction(BaseModel):
    action: str
    cluster: str
    namespace: str
    service: str
    at: datetime
    ok: bool
    detail: str


class StatusResponse(BaseModel):
    active_drill_id: str | None
    last_drill: dict | None = None
    slos_loaded: int = 0
    last_remediation: RemediationAction | None = None
    summary: dict = Field(default_factory=dict)
