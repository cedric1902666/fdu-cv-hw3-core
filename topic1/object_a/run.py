from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent.parent))

from src.colmap_pipeline import run_colmap_from_images, undistort
from src.two_dgs_runner import render_views, train
from libs.two_dgs_setup import install


def load_config() -> dict:
    with (ROOT / "config.yaml").open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def paths(cfg: dict) -> dict[str, Path]:
    base = ROOT / cfg["data_dir"]
    return {
        "images": base / cfg["images_subdir"],
        "sparse": base / cfg["sparse_subdir"],
        "undistorted": base / cfg["undistorted_subdir"],
        "output": ROOT / cfg["output_dir"],
    }


def cmd_install(_: argparse.Namespace) -> None:
    install()


def cmd_colmap(args: argparse.Namespace) -> None:
    cfg = load_config()
    p = paths(cfg)
    if not p["images"].is_dir():
        raise SystemExit(f"Missing images: {p['images']}")
    if args.from_scratch or not (p["sparse"] / "cameras.bin").exists():
        run_colmap_from_images(
            p["images"],
            p["sparse"],
            camera_model=cfg["colmap"]["camera_model"],
            single_camera=cfg["colmap"]["single_camera"],
        )
    undistort(p["images"], p["sparse"], p["undistorted"])
    print("COLMAP done:", p["undistorted"])


def cmd_train(_: argparse.Namespace) -> None:
    cfg = load_config()
    p = paths(cfg)
    train(
        p["undistorted"],
        p["output"],
        iterations=cfg["train"]["iterations"],
        checkpoint_iterations=cfg["train"]["checkpoint_iterations"],
    )


def cmd_render(_: argparse.Namespace) -> None:
    cfg = load_config()
    p = paths(cfg)
    r = cfg["render"]
    render_views(
        p["undistorted"],
        p["output"],
        skip_mesh=r["skip_mesh"],
        skip_test=r["skip_test"],
        render_trajectory=r["render_trajectory"],
    )


def cmd_all(args: argparse.Namespace) -> None:
    cmd_install(args)
    cmd_colmap(args)
    cmd_train(args)
    cmd_render(args)


def main() -> None:
    parser = argparse.ArgumentParser(description="Object A: multi-view 2DGS")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("install").set_defaults(func=cmd_install)
    p_colmap = sub.add_parser("colmap")
    p_colmap.add_argument("--from-scratch", action="store_true")
    p_colmap.set_defaults(func=cmd_colmap)
    sub.add_parser("train").set_defaults(func=cmd_train)
    sub.add_parser("render").set_defaults(func=cmd_render)
    sub.add_parser("all").set_defaults(func=cmd_all)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
