from __future__ import annotations

from prometheus_client import Counter, Gauge


class _Metrics:
    slos_loaded = Gauge("controlplane_slos_loaded", "Number of SLOs loaded from registry")
    drills_started = Counter("controlplane_drills_started_total", "Total drills started")
    drills_succeeded = Counter("controlplane_drills_succeeded_total", "Total drills succeeded")
    drills_failed = Counter("controlplane_drills_failed_total", "Total drills failed")
    remediation_actions = Counter(
        "controlplane_remediation_actions_total",
        "Remediation actions executed",
        labelnames=("action", "ok"),
    )
    cost_anomalies = Gauge("controlplane_cost_anomalies", "Last detected cost anomaly count")


METRICS = _Metrics()
