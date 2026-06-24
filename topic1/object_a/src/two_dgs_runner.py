from __future__ import annotations

from pathlib import Path

from libs.shell import run
from libs.two_dgs_setup import install, two_dgs_root


def train(
    source_path: Path,
    model_path: Path,
    *,
    iterations: int = 30000,
    checkpoint_iterations: list[int] | None = None,
) -> None:
    root = install()
    model_path.mkdir(parents=True, exist_ok=True)
    ckpt = checkpoint_iterations or [7000, 15000, 30000]
    cmd = [
        "python",
        "train.py",
        "-s",
        str(source_path),
        "-m",
        str(model_path),
        "--iterations",
        str(iterations),
        "--checkpoint_iterations",
        *[str(x) for x in ckpt],
    ]
    run(cmd, cwd=root)


def render_views(
    source_path: Path,
    model_path: Path,
    *,
    skip_mesh: bool = True,
    skip_test: bool = True,
    render_trajectory: bool = True,
) -> None:
    root = two_dgs_root()
    flags: list[str] = []
    if skip_mesh:
        flags.append("--skip_mesh")
    if skip_test:
        flags.append("--skip_test")
    run(
        ["python", "render.py", "-m", str(model_path), "-s", str(source_path), *flags],
        cwd=root,
    )
    if render_trajectory:
        run(
            [
                "python",
                "render.py",
                "-m",
                str(model_path),
                "-s",
                str(source_path),
                "--skip_mesh",
                "--skip_train",
                "--skip_test",
                "--render_path",
            ],
            cwd=root,
        )
