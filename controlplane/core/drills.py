from __future__ import annotations

import uuid
from datetime import UTC, datetime
from pathlib import Path

from tenacity import retry, stop_after_attempt, wait_fixed

from controlplane.core.config import Settings
from controlplane.core.kubectl import apply_yaml
from controlplane.core.metrics import METRICS
from controlplane.core.prometheus import PrometheusClient
from controlplane.core.remediation import (
    Safeguards,
    decide_remediation,
    execute_remediation,
)
from controlplane.core.slo import SLORegistry
from controlplane.models import DrillRunRequest, DrillRunResponse, RemediationAction, StatusResponse
from controlplane.storage import JsonStateStore


class DrillRunner:
    def __init__(
        self, *, settings: Settings, store: JsonStateStore, slo_registry: SLORegistry
    ) -> None:
        self.settings = settings
        self.store = store
        self.slo_registry = slo_registry

    def run(self, req: DrillRunRequest) -> DrillRunResponse:
        if req.cluster not in self.settings.clusters:
            raise ValueError(f"unknown cluster: {req.cluster} (known: {self.settings.clusters})")

        scenario_path = (self.settings.drills_dir / f"{req.scenario}.yaml").resolve()
        if not scenario_path.exists():
            raise ValueError(f"unknown scenario: {req.scenario} (missing {scenario_path})")

        decision = decide_remediation(
            requested=req.remediation,
            attempts=0,
            last_attempt_at=None,
            safeguards=Safeguards(
                max_attempts=self.settings.remediation_max_attempts,
                cooldown_seconds=self.settings.remediation_cooldown_seconds,
            ),
        )
        if not decision.allowed:
            raise ValueError(f"remediation blocked: {decision.reason}")

        drill_id = uuid.uuid4().hex[:12]
        started_at = datetime.now(UTC)

        chaos_yaml = _load_scenario_yaml(
            scenario_path=scenario_path,
            namespace=req.namespace,
            service=req.service,
            drill_id=drill_id,
        )

        chaos_applied = False
        if not req.dry_run:
            r = apply_yaml(chaos_yaml, context=req.cluster)
            if r.code != 0:
                raise ValueError(f"failed to apply chaos: {r.err.strip()}")
            chaos_applied = True

        self.store.write_json(
            "last_drill.json",
            {
                "drill_id": drill_id,
                "scenario": req.scenario,
                "cluster": req.cluster,
                "service": req.service,
                "namespace": req.namespace,
                "started_at": started_at.isoformat(),
                "remediation_mode": decision.mode,
                "attempts": 0,
                "last_attempt_at": None,
            },
        )

        METRICS.drills_started.inc()

        if not req.dry_run:
            self._monitor_and_remediate(
                cluster=req.cluster, namespace=req.namespace, service=req.service
            )

        return DrillRunResponse(
            drill_id=drill_id,
            scenario=req.scenario,
            cluster=req.cluster,
            started_at=started_at,
            remediation_mode=decision.mode,
            chaos_applied=chaos_applied,
        )

    def status(self) -> StatusResponse:
        last = self.store.read_json("last_drill.json")
        slos_loaded = len(self.slo_registry.load_all())
        remediation = self.store.read_json("last_remediation.json")
        return StatusResponse(
            active_drill_id=(last or {}).get("drill_id"),
            last_drill=last,
            slos_loaded=slos_loaded,
            last_remediation=RemediationAction.model_validate(remediation) if remediation else None,
            summary={
                "clusters": self.settings.clusters,
                "prometheus_urls": self.settings.prometheus_urls,
            },
        )

    @retry(stop=stop_after_attempt(24), wait=wait_fixed(5))
    def _wait_for_alert_firing(self, *, prom: PrometheusClient) -> None:
        firing = [a for a in prom.alerts() if a.name == "PodinfoDown" and a.state == "firing"]
        if not firing:
            raise ValueError("PodinfoDown not firing yet")

    @retry(stop=stop_after_attempt(12), wait=wait_fixed(5))
    def _wait_for_alert_resolved_quick(self, *, prom: PrometheusClient) -> None:
        firing = [a for a in prom.alerts() if a.name == "PodinfoDown" and a.state == "firing"]
        if firing:
            raise ValueError("PodinfoDown still firing")

    def _monitor_and_remediate(self, *, cluster: str, namespace: str, service: str) -> None:
        prom_url = self.settings.prometheus_urls.get(cluster)
        if not prom_url:
            raise ValueError(
                f"missing Prometheus URL for {cluster}. Run `make up` (port-forward) or set .state/ports.json."
            )

        prom = PrometheusClient(prom_url)

        # Wait for the breach signal (alert firing), then remediate, then ensure recovery.
        self._wait_for_alert_firing(prom=prom)

        while True:
            last = self.store.read_json("last_drill.json") or {}
            attempts = int(last.get("attempts", 0))
            last_attempt_at = None
            if last.get("last_attempt_at"):
                last_attempt_at = datetime.fromisoformat(last["last_attempt_at"])

            decision = decide_remediation(
                requested=last.get("remediation_mode", "restart"),
                attempts=attempts,
                last_attempt_at=last_attempt_at,
                safeguards=Safeguards(
                    max_attempts=self.settings.remediation_max_attempts,
                    cooldown_seconds=self.settings.remediation_cooldown_seconds,
                ),
            )
            if not decision.allowed:
                METRICS.drills_failed.inc()
                raise ValueError(f"remediation blocked: {decision.reason}")

            ok, detail = execute_remediation(
                mode=decision.mode, context=cluster, namespace=namespace, service=service
            )
            METRICS.remediation_actions.labels(action=decision.mode, ok=str(ok).lower()).inc()

            action = RemediationAction(
                action=decision.mode,
                cluster=cluster,
                namespace=namespace,
                service=service,
                at=datetime.now(UTC),
                ok=ok,
                detail=detail,
            )
            self.store.write_json("last_remediation.json", action.model_dump(mode="json"))

            last["attempts"] = attempts + 1
            last["last_attempt_at"] = action.at.isoformat()
            self.store.write_json("last_drill.json", last)

            if not ok:
                METRICS.drills_failed.inc()
                raise ValueError(f"remediation failed: {detail}")

            try:
                self._wait_for_alert_resolved_quick(prom=prom)
                METRICS.drills_succeeded.inc()
                return
            except Exception:
                # If still firing, loop and try again (bounded by safeguards).
                continue


def _load_scenario_yaml(*, scenario_path: Path, namespace: str, service: str, drill_id: str) -> str:
    text = scenario_path.read_text(encoding="utf-8")
    # Safe, deterministic, bounded templating (no logic; only token replacement).
    return (
        text.replace("${NAMESPACE}", namespace)
        .replace("${SERVICE}", service)
        .replace("${DRILL_ID}", drill_id)
    )
