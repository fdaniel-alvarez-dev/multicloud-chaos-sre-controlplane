# Rollback checklist

- Stop chaos experiments in affected namespaces.
- Identify the last known good deployment revision:
  - `kubectl -n apps rollout history deploy/podinfo`
- Roll back:
  - `kubectl -n apps rollout undo deploy/podinfo`
- Confirm health:
  - `kubectl -n apps rollout status deploy/podinfo`
  - Prometheus `up{job="podinfo"} == 1`
- Confirm alerts resolved and dashboards stabilized.
- Document the rollback trigger and outcome for postmortem.

