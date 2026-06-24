from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent.parent))

from src.dreamfusion import export_mesh, find_latest_trial, train_dreamfusion  # noqa: E402
from libs.threestudio_setup import install  # noqa: E402


def load_config() -> dict:
    with (ROOT / "config.yaml").open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def cmd_install(_: argparse.Namespace) -> None:
    install()


def cmd_train(_: argparse.Namespace) -> None:
    c = load_config()
    train_dreamfusion(
        prompt=c["prompt"],
        sd_model=c["sd_model"],
        gpu=str(c["gpu"]),
        config=c["train"]["config"],
        max_steps=int(c["train"]["max_steps"]),
    )
    latest = find_latest_trial()
    if latest:
        print("Latest trial:", latest)


def cmd_export(args: argparse.Namespace) -> None:
    c = load_config()
    trial = args.trial_dir or c["export"]["trial_dir"]
    export_mesh(
        trial_dir=trial,
        gpu=str(c["gpu"]),
        config=c["export"]["config"],
        ckpt=args.ckpt,
    )


def cmd_all(args: argparse.Namespace) -> None:
    cmd_install(args)
    cmd_train(args)
    latest = find_latest_trial()
    if latest is None:
        raise SystemExit("No trial found after training")
    from libs.threestudio_setup import threestudio_root

    args.trial_dir = str(latest.relative_to(threestudio_root()))
    args.ckpt = "last"
    cmd_export(args)


def main() -> None:
    parser = argparse.ArgumentParser(description="Object B: DreamFusion text-to-3D")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("install").set_defaults(func=cmd_install)
    sub.add_parser("train").set_defaults(func=cmd_train)
    p_exp = sub.add_parser("export")
    p_exp.add_argument("--trial-dir", default=None)
    p_exp.add_argument("--ckpt", default="last")
    p_exp.set_defaults(func=cmd_export)
    sub.add_parser("all").set_defaults(func=cmd_all)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
