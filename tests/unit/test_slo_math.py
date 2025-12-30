import pytest

from controlplane.core.slo import SLO, burn_rate


def test_error_budget_seconds() -> None:
    slo = SLO(
        name="test",
        service="svc",
        objective=0.999,
        window_days=30,
        prometheus_query="up == 1",
    )
    assert round(slo.error_budget_seconds(), 1) == 2592.0


def test_burn_rate() -> None:
    assert burn_rate(error_fraction=0.01, objective=0.999) == pytest.approx(10.0)
