# Incident response runbook

## Goals
- Restore service safely and quickly.
- Preserve evidence for postmortem.
- Prevent recurrence via follow-ups.

## Triage checklist
1) Confirm impact: which clusters and which services?
2) Confirm scope: user-visible vs internal SLI-only degradation.
3) Identify primary symptom: latency, errors, saturation, or total outage.
4) Check whether a chaos drill is active (`GET /status`).

## Primary actions (order matters)
1) Stop active chaos experiments (if any):
   - `kubectl --context kind-cluster-a -n apps get podchaos,networkchaos`
   - `kubectl --context kind-cluster-a -n apps delete podchaos --all`
2) Validate remediation safeguards aren’t looping:
   - Check `.state/last_remediation.json`
3) Execute safe recovery:
   - `kubectl --context kind-cluster-a -n apps rollout restart deploy/podinfo`
4) Verify recovery:
   - Prometheus `up{job="podinfo"}`
   - Grafana dashboard panels back to normal

## Communications
- Announce status updates with current blast radius and ETA.
- If error budget is at risk, declare “budget burn event” and elevate priority.

## Handoff notes
- Record: time started, what changed, what worked, what didn’t, and links to dashboards.

