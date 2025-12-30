.PHONY: help setup up drill status logs test unit integration e2e lint format destroy

SHELL := bash

help:
	@printf "%s\n" \
	"Targets:" \
	"  make setup      Create .venv and install dependencies" \
	"  make up         Create 2 kind clusters, install Prom/Grafana + Chaos Mesh, deploy apps, start control plane" \
	"  make drill      Run the default chaos drill (pod kill)" \
	"  make status     Show drill + SLO status (from control plane)" \
	"  make logs       Tail control plane logs" \
	"  make test       Run unit + (optional) integration tests" \
	"  make e2e        Run end-to-end drill scenario (requires kind)" \
	"  make lint       ruff + mypy" \
	"  make format     ruff format" \
	"  make destroy    Tear everything down"

setup:
	@./hack/setup-venv.sh

up:
	@./hack/preflight.sh
	@./hack/kind-up.sh
	@./hack/install-observability.sh
	@./hack/install-chaos-mesh.sh
	@./hack/deploy-apps.sh
	@./hack/port-forward.sh
	@./hack/run-controlplane.sh
	@printf "\nControl plane: http://127.0.0.1:8000/docs\n"

drill:
	@./hack/setup-venv.sh
	@. .venv/bin/activate && python -m controlplane.cli drill run --scenario pod-kill --cluster cluster-a

status:
	@./hack/setup-venv.sh
	@. .venv/bin/activate && python -m controlplane.cli status

logs:
	@./hack/tail-controlplane-logs.sh

unit:
	@./hack/setup-venv.sh
	@. .venv/bin/activate && pytest -q tests/unit

integration:
	@./hack/setup-venv.sh
	@. .venv/bin/activate && pytest -q tests/integration

e2e:
	@./hack/setup-venv.sh
	@RUN_E2E=1 . .venv/bin/activate && pytest -q tests/e2e

test:
	@./hack/setup-venv.sh
	@. .venv/bin/activate && pytest -q

lint:
	@./hack/setup-venv.sh
	@. .venv/bin/activate && ruff check .
	@. .venv/bin/activate && mypy controlplane tests

format:
	@./hack/setup-venv.sh
	@. .venv/bin/activate && ruff format .

destroy:
	@./hack/destroy.sh

