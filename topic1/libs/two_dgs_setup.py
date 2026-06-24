from __future__ import annotations

from pathlib import Path

from libs.paths import ensure_dir, repo_root_for
from libs.shell import run

TWO_DGS_REPO = "https://github.com/hbb1/2d-gaussian-splatting.git"


def two_dgs_root() -> Path:
    return repo_root_for("2d-gaussian-splatting")


def install(force: bool = False) -> Path:
    root = two_dgs_root()
    if root.exists() and not force:
        print(f"2DGS already at {root}")
        return root

    ensure_dir(root.parent)
    if root.exists():
        import shutil

        shutil.rmtree(root)
    run(["git", "clone", "--depth", "1", TWO_DGS_REPO, str(root)])

    run(
        ["pip", "install", "submodules/diff-surfel-rasterization", "submodules/simple-knn"],
        cwd=root,
    )
    return root
