# multicloud-chaos-sre-controlplane

A Staff SRE-style “control plane” that demonstrates production thinking end-to-end:
**SLOs + error budgets**, **chaos engineering**, **safe self-healing**, **cost anomaly correlation**, and **on-call runbooks** — all runnable locally with **two kind clusters** to simulate “multi-cloud”.

## What you get
- Two local clusters: `cluster-a` and `cluster-b` (kind)
- Observability per-cluster: Prometheus + Grafana (kube-prometheus-stack)
- Chaos Mesh per-cluster for fault injection
- Sample workload: `podinfo` + synthetic traffic generator
- SRE control plane (FastAPI): SLO registry, error budget math, drill runner, remediation hooks, cost anomaly correlation

## Architecture (local)
```mermaid
flowchart LR
  Dev[Developer laptop] -->|make up| KindA[kind: cluster-a]
  Dev -->|make up| KindB[kind: cluster-b]

  subgraph KindA
    PMA[Prometheus] --> GFA[Grafana]
    CM1[Chaos Mesh]
    APP1[podinfo + loadgen]
  end
  subgraph KindB
    PMB[Prometheus]
    GFB[Grafana]
    CM2[Chaos Mesh]
    APP2[podinfo + loadgen]
  end

  Dev -->|port-forward| PMA
  Dev -->|port-forward| GFA
  Dev -->|port-forward| PMB
  Dev -->|port-forward| GFB

  CP[FastAPI control plane\nlocalhost:8000] -->|kubectl apply| CM1
  CP -->|kubectl apply| CM2
  CP -->|Prometheus HTTP API| PMA
  CP -->|Prometheus HTTP API| PMB
```

## Quickstart (<15 minutes)
Prereqs: Docker, `kind`, `kubectl`, `helm`, Python 3.11.

```bash
make up
```

Then open:
- Control plane: `http://127.0.0.1:8000/docs`
- Grafana cluster-a: `http://127.0.0.1:13000` (admin/admin)
- Prometheus cluster-a: `http://127.0.0.1:19090`
- Grafana cluster-b: `http://127.0.0.1:23000` (admin/admin)
- Prometheus cluster-b: `http://127.0.0.1:29090`

## Demo script (2–4 minutes)
```bash
make drill
make status
```

What to watch:
1) In Grafana, open dashboard “SRE Controlplane Demo” and observe `podinfo` `up` and request/error rate.
2) The drill triggers a bounded Chaos Mesh `PodChaos` against `podinfo` in `cluster-a`.
3) Prometheus alert `PodinfoDown` flips to `firing`.
4) The control plane executes remediation (`rollout restart`) with cooldown + max-attempt safeguards.
5) `podinfo` recovers and the alert resolves.

## Safety model (high level)
- Drills are allowlisted and namespace-scoped (`apps` only).
- Blast radius bounded by label selector (`app.kubernetes.io/name=podinfo`).
- Remediation is rate-limited (cooldown) and capped (max attempts) per drill.
- Every action is recorded to `.state/` and exported via `/metrics`.

## Repository map
- `controlplane/` FastAPI API + CLI
- `slo/` YAML SLO registry
- `drills/` Chaos Mesh experiments
- `k8s/` k8s manifests + Helm values
- `observability/` alert rules + Grafana dashboards
- `runbooks/` incident response, rollback, postmortem
- `docs/` SLO math deep dive
- `terraform/` optional AWS/EKS deployment

## Run tests
```bash
make test
make e2e   # requires kind clusters
```

## Loom demo script
See `docs/loom-script.md`.

## Notes
- AWS integrations are mock-first. If AWS creds are absent, the cost anomaly module stays fully functional in mock mode.

