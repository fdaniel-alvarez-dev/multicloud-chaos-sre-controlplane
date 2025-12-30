from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel


class Settings(BaseModel):
    state_dir: Path
    slo_dir: Path
    drills_dir: Path

    # kind contexts (kubectl)
    clusters: list[str]

    # Prometheus HTTP API base URLs per cluster (port-forwarded by hack/port-forward.sh)
    prometheus_urls: dict[str, str]

    # Remediation safeguards
    remediation_max_attempts: int = 2
    remediation_cooldown_seconds: int = 30

    # Cost anomalies
    cost_mode: str = "mock"  # mock|aws
    cost_mock_path: Path

    @staticmethod
    def load() -> Settings:
        repo_root = Path(__file__).resolve().parents[2]
        state_dir = repo_root / ".state"

        ports_path = state_dir / "ports.json"
        prometheus_urls: dict[str, str] = {}
        if ports_path.exists():
            data: dict[str, Any] = json.loads(ports_path.read_text(encoding="utf-8"))
            prometheus_urls = data.get("prometheus", {})

        clusters = os.getenv("CONTROLPLANE_CLUSTERS", "cluster-a,cluster-b").split(",")
        clusters = [c.strip() for c in clusters if c.strip()]

        return Settings(
            state_dir=state_dir,
            slo_dir=repo_root / "slo",
            drills_dir=repo_root / "drills",
            clusters=clusters,
            prometheus_urls=prometheus_urls,
            remediation_max_attempts=int(os.getenv("REMEDIATION_MAX_ATTEMPTS", "2")),
            remediation_cooldown_seconds=int(os.getenv("REMEDIATION_COOLDOWN_SECONDS", "30")),
            cost_mode=os.getenv("COST_MODE", "mock"),
            cost_mock_path=repo_root / "data" / "cost_mock.json",
        )
