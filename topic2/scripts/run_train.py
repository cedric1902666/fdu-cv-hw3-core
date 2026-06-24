from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    os.environ.pop("PYTHONPATH", None)
    root = Path(__file__).resolve().parents[1]
    cmd = [sys.executable, "-m", "lerobot.scripts.train", *sys.argv[1:]]
    raise SystemExit(subprocess.call(cmd, cwd=root))


if __name__ == "__main__":
    main()
