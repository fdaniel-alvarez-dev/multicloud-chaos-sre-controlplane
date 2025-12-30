import os
import shutil
import subprocess
import time

import pytest


@pytest.mark.skipif(os.getenv("RUN_E2E") != "1", reason="set RUN_E2E=1 to run")
@pytest.mark.skipif(shutil.which("kind") is None, reason="kind not installed")
def test_e2e_drill_flow() -> None:
    # This is intentionally a "black box" check that validates the full loop.
    subprocess.check_call(["make", "up"])
    try:
        subprocess.check_call(["make", "drill"])
        # Give the system a moment to settle after remediation.
        time.sleep(5)
        out = subprocess.check_output(["make", "status"]).decode("utf-8")
        assert "last_remediation" in out
    finally:
        subprocess.check_call(["make", "destroy"])
