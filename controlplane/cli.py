from __future__ import annotations

import json

import httpx
import typer

app = typer.Typer(no_args_is_help=True)


def _base_url() -> str:
    return "http://127.0.0.1:8000"


@app.command()
def status() -> None:
    r = httpx.get(f"{_base_url()}/status", timeout=10)
    r.raise_for_status()
    typer.echo(json.dumps(r.json(), indent=2, sort_keys=True))


drill_app = typer.Typer()
app.add_typer(drill_app, name="drill")


@drill_app.command("run")
def drill_run(
    scenario: str = typer.Option(..., help="Scenario name under drills/, e.g. pod-kill"),
    cluster: str = typer.Option("cluster-a", help="Target cluster context name"),
    service: str = typer.Option("podinfo", help="Target service name"),
    namespace: str = typer.Option("apps", help="Kubernetes namespace"),
    dry_run: bool = typer.Option(False, help="Validate only, do not apply Chaos Mesh resources"),
    remediation: str | None = typer.Option(
        None, help="Override remediation: restart|scale|route-switch"
    ),
) -> None:
    payload = {
        "scenario": scenario,
        "cluster": cluster,
        "service": service,
        "namespace": namespace,
        "dry_run": dry_run,
        "remediation": remediation,
    }
    r = httpx.post(f"{_base_url()}/drills/run", json=payload, timeout=30)
    r.raise_for_status()
    typer.echo(json.dumps(r.json(), indent=2, sort_keys=True))


@app.command()
def register_slos() -> None:
    r = httpx.post(f"{_base_url()}/slo/register", timeout=30)
    r.raise_for_status()
    typer.echo(json.dumps(r.json(), indent=2, sort_keys=True))


slo_app = typer.Typer()
app.add_typer(slo_app, name="slo")


@slo_app.command("budget")
def slo_budget(service: str = typer.Argument(..., help="Service name, e.g. podinfo")) -> None:
    r = httpx.get(f"{_base_url()}/slo/{service}/budget", timeout=10)
    r.raise_for_status()
    typer.echo(json.dumps(r.json(), indent=2, sort_keys=True))


if __name__ == "__main__":
    app()
