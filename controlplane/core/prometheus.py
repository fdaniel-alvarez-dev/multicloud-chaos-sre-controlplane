from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx


@dataclass(frozen=True)
class PrometheusAlert:
    name: str
    state: str
    labels: dict[str, str]
    annotations: dict[str, str]


class PrometheusClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def query(self, expr: str) -> dict[str, Any]:
        r = httpx.get(
            f"{self.base_url}/api/v1/query",
            params={"query": expr},
            timeout=10,
        )
        r.raise_for_status()
        return r.json()

    def alerts(self) -> list[PrometheusAlert]:
        r = httpx.get(f"{self.base_url}/api/v1/alerts", timeout=10)
        r.raise_for_status()
        data = r.json()
        alerts: list[PrometheusAlert] = []
        for a in data.get("data", {}).get("alerts", []):
            alerts.append(
                PrometheusAlert(
                    name=a.get("labels", {}).get("alertname", ""),
                    state=a.get("state", ""),
                    labels=a.get("labels", {}),
                    annotations=a.get("annotations", {}),
                )
            )
        return alerts
