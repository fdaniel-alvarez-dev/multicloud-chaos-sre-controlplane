# Why 99.99% Is an Engineering System

99.99% availability is not a number you “aim at”. It’s a system you build and operate:
architecture, deployment safety, observability, and disciplined incident response.

## The math you actually operate with
An SLO is typically expressed as:

- Objective: `SLO = 99.99% = 0.9999`
- Window: e.g. 30 days
- Error budget: `1 - SLO`

For a 30-day window:
- Total seconds ≈ `30 * 24 * 3600 = 2,592,000s`
- Error budget fraction: `0.0001`
- Error budget seconds: `2,592,000 * 0.0001 = 259.2s` (~4m 19s)

If you “spend” 5 minutes of downtime, you didn’t miss by a little — you exceeded the budget.

## Burn rate: how you avoid being surprised
Burn rate turns “how bad is it right now?” into “how fast are we spending the budget?”

Example:
- SLO = 99.9% → budget = 0.1%
- Current error fraction = 1% over the last 5 minutes
- Burn rate = `1% / 0.1% = 10x`

At 10x burn, a 30-day budget evaporates in ~3 days.

## Why this repo uses chaos drills
Chaos drills are not for drama; they are for confidence:
- Validate alerts fire on real failure modes
- Validate runbooks and automation
- Validate rollback paths
- Validate that remediation has safeguards (to avoid “automation incident”)

## What “production-grade” looks like here
- SLO registry as code (`slo/*.yaml`)
- Alert rules as code (`observability/prometheus/alert-rules.yaml`)
- Dashboards as code (`observability/grafana-dashboards/*.json`)
- Safe chaos experiments (`drills/*.yaml`)
- Remediation with limits (cooldown + max attempts)
- Cost anomalies correlated with incidents (mock-first)

