from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

from controlplane.core.kubectl import patch_service_selector, rollout_restart, scale_deployment

RemediationMode = Literal["restart", "scale", "route-switch"]


@dataclass
class Safeguards:
    max_attempts: int
    cooldown_seconds: int


@dataclass
class RemediationDecision:
    mode: RemediationMode
    allowed: bool
    reason: str


def decide_remediation(
    *,
    requested: RemediationMode | None,
    attempts: int,
    last_attempt_at: datetime | None,
    safeguards: Safeguards,
) -> RemediationDecision:
    mode: RemediationMode = requested or "restart"

    if attempts >= safeguards.max_attempts:
        return RemediationDecision(mode=mode, allowed=False, reason="max_attempts_exceeded")

    if last_attempt_at is not None:
        now = datetime.now(UTC)
        if now - last_attempt_at < timedelta(seconds=safeguards.cooldown_seconds):
            return RemediationDecision(mode=mode, allowed=False, reason="cooldown_active")

    return RemediationDecision(mode=mode, allowed=True, reason="ok")


def execute_remediation(
    *,
    mode: RemediationMode,
    context: str,
    namespace: str,
    service: str,
) -> tuple[bool, str]:
    if mode == "restart":
        r = rollout_restart(context=context, namespace=namespace, deployment=service)
        ok = r.code == 0
        return ok, (r.out.strip() if ok else r.err.strip())

    if mode == "scale":
        r = scale_deployment(context=context, namespace=namespace, deployment=service, replicas=2)
        ok = r.code == 0
        return ok, (r.out.strip() if ok else r.err.strip())

    if mode == "route-switch":
        selector = {"app.kubernetes.io/name": f"{service}-fallback"}
        r = patch_service_selector(
            context=context, namespace=namespace, service=service, selector=selector
        )
        ok = r.code == 0
        return ok, (r.out.strip() if ok else r.err.strip())

    raise ValueError(f"unknown remediation mode: {mode}")
