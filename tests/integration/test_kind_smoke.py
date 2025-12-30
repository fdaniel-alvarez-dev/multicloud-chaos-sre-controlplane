import shutil
import subprocess

import pytest


@pytest.mark.skipif(shutil.which("kind") is None, reason="kind not installed")
def test_kind_available() -> None:
    r = subprocess.run(["kind", "version"], check=False, capture_output=True)
    assert r.returncode == 0
