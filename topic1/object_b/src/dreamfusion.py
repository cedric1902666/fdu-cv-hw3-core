from __future__ import annotations

from pathlib import Path

from libs.shell import run
from libs.threestudio_setup import install, threestudio_root


def train_dreamfusion(
    *,
    prompt: str,
    sd_model: str,
    gpu: str = "0",
    config: str = "configs/dreamfusion-sd.yaml",
    max_steps: int = 10000,
) -> None:
    root = install()
    cmd = [
        "python",
        "launch.py",
        "--config",
        config,
        "--train",
        "--gpu",
        gpu,
        f"system.prompt_processor.pretrained_model_name_or_path={sd_model}",
        f"system.guidance.pretrained_model_name_or_path={sd_model}",
        f"system.prompt_processor.prompt={prompt}",
        f"trainer.max_steps={max_steps}",
        "system.loggers.wandb.enable=false",
    ]
    run(cmd, cwd=root)


def export_mesh(
    *,
    trial_dir: str,
    gpu: str = "0",
    config: str = "configs/dreamfusion-sd.yaml",
    ckpt: str = "last",
) -> None:
    root = threestudio_root()
    resume = f"{trial_dir}/ckpts/{ckpt}.ckpt"
    cmd = [
        "python",
        "launch.py",
        "--config",
        config,
        "--export",
        "--gpu",
        gpu,
        "system.exporter_type=mesh-exporter",
        f"resume={resume}",
    ]
    run(cmd, cwd=root)


def find_latest_trial(exp_name: str = "dreamfusion-sd") -> Path | None:
    root = threestudio_root()
    out = root / "outputs" / exp_name
    if not out.is_dir():
        return None
    trials = sorted(out.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
    return trials[0] if trials else None
