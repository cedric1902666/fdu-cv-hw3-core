from __future__ import annotations

from pathlib import Path

from libs.paths import ensure_dir, repo_root_for
from libs.shell import run

THREESTUDIO_REPO = "https://github.com/threestudio-project/threestudio.git"


def threestudio_root() -> Path:
    return repo_root_for("threestudio")


def install(force: bool = False) -> Path:
    root = threestudio_root()
    if root.exists() and (root / "launch.py").is_file() and not force:
        print(f"threestudio already at {root}")
        return root

    ensure_dir(root.parent)
    if root.exists():
        import shutil

        shutil.rmtree(root)
    run(["git", "clone", "--depth", "1", THREESTUDIO_REPO, str(root)])
    run(["pip", "install", "-e", "."], cwd=root)
    return root
