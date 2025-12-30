from __future__ import annotations

import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class KubectlResult:
    code: int
    out: str
    err: str


def kubectl(
    args: list[str],
    *,
    context: str | None = None,
    input_text: str | None = None,
    timeout_s: int = 60,
) -> KubectlResult:
    cmd = ["kubectl"]
    if context:
        cmd += ["--context", f"kind-{context}"]
    cmd += args
    p = subprocess.run(
        cmd,
        input=(input_text.encode("utf-8") if input_text is not None else None),
        capture_output=True,
        timeout=timeout_s,
        check=False,
    )
    return KubectlResult(p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8"))


def apply_yaml(yaml_text: str, *, context: str) -> KubectlResult:
    return kubectl(["apply", "-f", "-"], context=context, input_text=yaml_text)


def delete_yaml(yaml_text: str, *, context: str) -> KubectlResult:
    return kubectl(
        ["delete", "--ignore-not-found", "-f", "-"], context=context, input_text=yaml_text
    )


def rollout_restart(*, context: str, namespace: str, deployment: str) -> KubectlResult:
    return kubectl(
        ["-n", namespace, "rollout", "restart", f"deployment/{deployment}"],
        context=context,
        timeout_s=60,
    )


def scale_deployment(
    *, context: str, namespace: str, deployment: str, replicas: int
) -> KubectlResult:
    return kubectl(
        ["-n", namespace, "scale", f"deployment/{deployment}", f"--replicas={replicas}"],
        context=context,
        timeout_s=60,
    )


def patch_service_selector(
    *,
    context: str,
    namespace: str,
    service: str,
    selector: dict[str, str],
) -> KubectlResult:
    import json

    patch = {"spec": {"selector": selector}}
    return kubectl(
        ["-n", namespace, "patch", f"service/{service}", "--type=merge", "-p", json.dumps(patch)],
        context=context,
        timeout_s=60,
    )
