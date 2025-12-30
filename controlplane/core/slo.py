from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class SLO:
    name: str
    service: str
    objective: float
    window_days: int
    prometheus_query: str

    def error_budget_fraction(self) -> float:
        return max(0.0, 1.0 - self.objective)

    def error_budget_seconds(self) -> float:
        return self.window_days * 24 * 3600 * self.error_budget_fraction()


def burn_rate(*, error_fraction: float, objective: float) -> float:
    budget = 1.0 - objective
    if budget <= 0:
        return 0.0
    return error_fraction / budget


class SLORegistry:
    def __init__(self, slo_dir: Path) -> None:
        self.slo_dir = slo_dir

    def load_all(self) -> list[SLO]:
        slos: list[SLO] = []
        for path in sorted(self.slo_dir.glob("*.yaml")):
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            slos.append(_parse_slo(data, path))
        return slos

    def by_service(self, service: str) -> list[SLO]:
        return [s for s in self.load_all() if s.service == service]


def _parse_slo(data: dict[str, Any], path: Path) -> SLO:
    required = ["name", "service", "objective", "window_days", "prometheus_query"]
    missing = [k for k in required if k not in data]
    if missing:
        raise ValueError(f"{path}: missing keys: {missing}")
    objective = float(data["objective"])
    if not (0.0 < objective < 1.0):
        raise ValueError(f"{path}: objective must be between 0 and 1")
    return SLO(
        name=str(data["name"]),
        service=str(data["service"]),
        objective=objective,
        window_days=int(data["window_days"]),
        prometheus_query=str(data["prometheus_query"]),
    )
