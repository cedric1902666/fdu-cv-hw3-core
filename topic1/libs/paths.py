from __future__ import annotations

from pathlib import Path

TOPIC1_ROOT = Path(__file__).resolve().parents[1]
THIRD_PARTY = TOPIC1_ROOT / "third_party"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def repo_root_for(name: str) -> Path:
    return THIRD_PARTY / name
