# Loom demo script (bullet points)

- Start with the problem statement: “multi-cluster reliability requires repeatable signals and safe automation.”
- Show `make up` output and the two kind clusters (`kind get clusters`).
- Open Grafana dashboard “SRE Controlplane Demo” for `cluster-a` and show baseline `up{job="podinfo"}`.
- Open the control plane Swagger UI at `/docs` and show `/slo/register`, `/drills/run`, `/status`, `/cost/anomalies`.
- Run `make drill` and narrate safety boundaries (namespace `apps`, label selector, duration).
- In Prometheus, show `ALERTS{alertname="PodinfoDown"}` firing.
- In `/status`, show the remediation action recorded (restart, guarded by cooldown/max attempts).
- Show the alert resolving and `up{job="podinfo"}` returning to 1.
- End with “what I’d do next”: multi-cluster traffic steering, real burn-rate SLIs, and AWS cost integration.

