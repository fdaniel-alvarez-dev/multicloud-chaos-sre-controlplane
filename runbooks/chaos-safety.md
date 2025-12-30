# Chaos safety checklist

## Before the drill
- Confirm SLO + alert rules exist for the target.
- Confirm you can stop experiments quickly (`kubectl delete <chaos-kind> --all`).
- Confirm blast radius is bounded:
  - Namespace-scoped
  - Label selector-scoped
  - Duration-limited
- Confirm remediation safeguards are set:
  - Max attempts
  - Cooldown

## During the drill
- Watch the primary SLI and burn rate signals.
- Ensure alerts fire for the expected failure mode.
- Confirm the system can recover (manually or automatically).

## After the drill
- Delete experiments and confirm no chaos resources remain.
- Capture artifacts:
  - Prometheus alerts
  - Grafana dashboard snapshots (store locally; do not commit images)
- Write a short drill report: outcome, learnings, follow-ups.

