from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import yaml

from controlplane.core.config import Settings
from controlplane.core.metrics import METRICS
from controlplane.storage import JsonStateStore


class CostAnomalyService:
    def __init__(self, *, settings: Settings, store: JsonStateStore) -> None:
        self.settings = settings
        self.store = store

    def detect_and_correlate(self) -> dict[str, Any]:
        anomalies, mode, note = self._detect()
        METRICS.cost_anomalies.set(len(anomalies))

        last_drill = self.store.read_json("last_drill.json") or {}
        started_at = last_drill.get("started_at")

        correlations: list[dict[str, Any]] = []
        for a in anomalies:
            correlations.append(
                {
                    "anomaly": a,
                    "correlates_with_last_drill": bool(
                        started_at and _close_in_time(started_at, a["at"])
                    ),
                }
            )
        payload: dict[str, Any] = {
            "mode": mode,
            "anomalies": anomalies,
            "correlations": correlations,
        }
        if note:
            payload["note"] = note
        return payload

    def _detect(self) -> tuple[list[dict[str, Any]], str, str | None]:
        if self.settings.cost_mode == "aws":
            try:
                return self._detect_aws(), "aws", None
            except Exception as e:  # noqa: BLE001
                # Safe fallback for demos: stay functional even without creds.
                anomalies, _, _ = self._detect_mock()
                return (
                    anomalies,
                    "mock",
                    f"aws integration disabled (fallback to mock): {type(e).__name__}: {e}",
                )

        return self._detect_mock()

    def _detect_mock(self) -> tuple[list[dict[str, Any]], str, str | None]:
        # Mock-first: a simple “spike” detector from a repo-local JSON/YAML blob.
        raw = yaml.safe_load(self.settings.cost_mock_path.read_text(encoding="utf-8"))
        points = raw.get("daily_cost_usd", [])
        anomalies: list[dict[str, Any]] = []
        if not points:
            return anomalies, "mock", None

        # naive: flag points > mean + 2*std
        values = [float(p["cost_usd"]) for p in points]
        mean = sum(values) / len(values)
        var = sum((v - mean) ** 2 for v in values) / max(1, len(values) - 1)
        std = var**0.5
        threshold = mean + 2.0 * std

        for p in points:
            if float(p["cost_usd"]) > threshold:
                anomalies.append(
                    {
                        "at": p["date"],
                        "cost_usd": float(p["cost_usd"]),
                        "threshold": threshold,
                        "reason": "mock_spike_detector",
                    }
                )
        return anomalies, "mock", None

    def _detect_aws(self) -> list[dict[str, Any]]:
        import boto3

        ce = boto3.client("ce")

        # Last 14 days (UTC) to keep it fast.
        end = datetime.now(UTC).date()
        start = end.fromordinal(end.toordinal() - 14)

        resp = ce.get_cost_and_usage(
            TimePeriod={"Start": start.isoformat(), "End": end.isoformat()},
            Granularity="DAILY",
            Metrics=["UnblendedCost"],
        )

        points: list[dict[str, Any]] = []
        for r in resp.get("ResultsByTime", []):
            amt = float(r["Total"]["UnblendedCost"]["Amount"])
            points.append({"date": r["TimePeriod"]["Start"], "cost_usd": amt})

        # Reuse the mock detector logic by writing the same shape.
        raw = {"daily_cost_usd": points}
        tmp = {"daily_cost_usd": raw["daily_cost_usd"]}
        values = [float(p["cost_usd"]) for p in tmp["daily_cost_usd"]] or [0.0]
        mean = sum(values) / len(values)
        var = sum((v - mean) ** 2 for v in values) / max(1, len(values) - 1)
        std = var**0.5
        threshold = mean + 2.0 * std

        anomalies: list[dict[str, Any]] = []
        for p in tmp["daily_cost_usd"]:
            if float(p["cost_usd"]) > threshold:
                anomalies.append(
                    {
                        "at": p["date"],
                        "cost_usd": float(p["cost_usd"]),
                        "threshold": threshold,
                        "reason": "aws_cost_explorer_spike_detector",
                    }
                )
        return anomalies


def _close_in_time(drill_iso: str, date_str: str) -> bool:
    try:
        drill_t = datetime.fromisoformat(drill_iso.replace("Z", "+00:00"))
    except ValueError:
        return False
    day = datetime.fromisoformat(date_str).replace(tzinfo=UTC)
    return abs((day - drill_t).total_seconds()) <= 36 * 3600
