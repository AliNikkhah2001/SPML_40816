#!/usr/bin/env python3
"""Poll P01 Kaggle kernel; pull outputs on COMPLETE. Logs to artifacts/metrics/p01_poll.log."""
from __future__ import annotations

import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
import os

KERNEL = "alinikkhah2001/spml-hw2-p01-dd-zoo"


def _kaggle_env() -> dict[str, str]:
    env = os.environ.copy()
    token_path = Path.home() / ".kaggle" / "access_token"
    if not env.get("KAGGLE_API_TOKEN") and token_path.is_file():
        env["KAGGLE_API_TOKEN"] = token_path.read_text().strip()
    return env


_KAGGLE_ENV = _kaggle_env()
HERE = Path(__file__).resolve().parent
LOG = HERE / "artifacts/metrics/p01_poll.log"
OUT = HERE / "artifacts/p01/kaggle_out"
INTERVAL_S = 120
MAX_ROUNDS = 120  # ~4h


def log(msg: str) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    line = f"{datetime.now().isoformat()} {msg}"
    print(line)
    with LOG.open("a") as f:
        f.write(line + "\n")


def status() -> str | None:
    try:
        r = subprocess.run(
            [sys.executable, "-m", "kaggle", "kernels", "status", KERNEL],
            capture_output=True,
            text=True,
            timeout=120,
            env=_KAGGLE_ENV,
        )
    except Exception as e:
        log(f"POLL_NET_FAIL {e!r}")
        return None
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0:
        log(f"POLL_API_FAIL rc={r.returncode} {out.strip()[:500]}")
        return None
    return out.strip()


def main() -> int:
    log("poll_start")
    for _ in range(MAX_ROUNDS):
        st = status()
        if st is None:
            time.sleep(INTERVAL_S)
            continue
        log(st)
        if "KernelWorkerStatus.COMPLETE" in st:
            OUT.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [sys.executable, "-m", "kaggle", "kernels", "output", KERNEL, "-p", str(OUT)],
                check=False,
                env=_KAGGLE_ENV,
            )
            log("OUTPUT_PULL_DONE")
            return 0
        if "KernelWorkerStatus.ERROR" in st:
            log("KERNEL_ERROR_STOP")
            return 2
        time.sleep(INTERVAL_S)
    log("POLL_TIMEOUT")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())