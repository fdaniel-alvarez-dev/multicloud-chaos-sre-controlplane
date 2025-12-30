from datetime import UTC, datetime, timedelta

from controlplane.core.remediation import Safeguards, decide_remediation


def test_blocks_after_max_attempts() -> None:
    d = decide_remediation(
        requested="restart",
        attempts=2,
        last_attempt_at=None,
        safeguards=Safeguards(max_attempts=2, cooldown_seconds=30),
    )
    assert d.allowed is False
    assert d.reason == "max_attempts_exceeded"


def test_blocks_during_cooldown() -> None:
    now = datetime.now(UTC)
    d = decide_remediation(
        requested="restart",
        attempts=0,
        last_attempt_at=now - timedelta(seconds=10),
        safeguards=Safeguards(max_attempts=2, cooldown_seconds=30),
    )
    assert d.allowed is False
    assert d.reason == "cooldown_active"


def test_allows_when_ok() -> None:
    d = decide_remediation(
        requested=None,
        attempts=0,
        last_attempt_at=None,
        safeguards=Safeguards(max_attempts=2, cooldown_seconds=30),
    )
    assert d.allowed is True
    assert d.mode == "restart"
