from __future__ import annotations

import subprocess
from pathlib import Path


def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, check=check, text=True)


def run_ok(cmd: list[str], cwd: Path | None = None) -> bool:
    try:
        run(cmd, cwd=cwd, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
