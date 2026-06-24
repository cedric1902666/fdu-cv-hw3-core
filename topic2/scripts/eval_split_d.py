from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from tqdm import tqdm


def load_policy(ckpt_dir: Path, device: torch.device):
    import json

    import draccus
    from lerobot.policies.act.configuration_act import ACTConfig
    from lerobot.policies.act.modeling_act import ACTPolicy
    from safetensors.torch import load_model

    config_path = ckpt_dir / "config.json"
    config_dict = json.loads(config_path.read_text(encoding="utf-8"))
    config_dict.pop("type", None)
    tmp_cfg = ckpt_dir / "_eval_config.json"
    tmp_cfg.write_text(json.dumps(config_dict), encoding="utf-8")
    try:
        with draccus.config_type("json"):
            config = draccus.parse(ACTConfig, str(tmp_cfg), args=[])
    finally:
        tmp_cfg.unlink(missing_ok=True)
    config.device = str(device)
    policy = ACTPolicy(config)
    load_model(policy, str(ckpt_dir / "model.safetensors"), device=str(device))
    policy.to(device)
    policy.eval()
    return policy


def iter_episode_parquets(split_dir: Path, max_episodes: int | None = None):
    info = json.loads((split_dir / "meta" / "info.json").read_text(encoding="utf-8"))
    episodes = []
    with (split_dir / "meta" / "episodes.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                episodes.append(json.loads(line))
    if max_episodes is not None:
        episodes = episodes[:max_episodes]

    chunk_size = info.get("chunks_size", 1000)
    for ep in episodes:
        idx = ep["episode_index"]
        path = split_dir / info["data_path"].format(
            episode_chunk=idx // chunk_size,
            episode_index=idx,
        )
        if not path.exists():
            continue
        yield ep, pd.read_parquet(path)


def frame_to_batch(row: pd.Series, device: torch.device) -> dict:
    import io

    from PIL import Image

    def decode_img(val):
        if isinstance(val, dict):
            if val.get("bytes"):
                return np.array(Image.open(io.BytesIO(val["bytes"])).convert("RGB"))
            if val.get("path"):
                return np.array(Image.open(val["path"]).convert("RGB"))
        return np.asarray(val)

    def img_to_tensor(arr):
        arr = decode_img(arr)
        t = torch.from_numpy(arr).float()
        if t.ndim == 3 and t.shape[-1] == 3:  # HWC
            t = t.permute(2, 0, 1)
        if t.max() > 1.5:
            t = t / 255.0
        return t

    batch = {
        "observation.images.image": img_to_tensor(row["image"]).unsqueeze(0),
        "observation.images.wrist_image": img_to_tensor(row["wrist_image"]).unsqueeze(0),
        "observation.state": torch.from_numpy(np.asarray(row["state"], dtype=np.float32)).unsqueeze(0),
    }
    return {k: v.to(device) for k, v in batch.items()}


def evaluate(policy, split_dir: Path, device: torch.device, max_episodes: int | None, l1_thresh: float):
    ep_l1s = []
    frame_l1s = []
    success_proxy = []

    for ep_meta, df in tqdm(list(iter_episode_parquets(split_dir, max_episodes)), desc="eval D"):
        ep_frame_l1 = []
        for _, row in df.iterrows():
            gt = np.asarray(row["actions"], dtype=np.float32)
            with torch.no_grad():
                batch = frame_to_batch(row, device)
                try:
                    pred = policy.select_action(batch)
                except Exception:
                    pred = policy.predict_action_chunk(batch)[0, 0]
                if isinstance(pred, torch.Tensor):
                    pred = pred.squeeze(0).detach().cpu().numpy()
            l1 = float(np.mean(np.abs(pred - gt)))
            ep_frame_l1.append(l1)
            frame_l1s.append(l1)

        ep_mean = float(np.mean(ep_frame_l1)) if ep_frame_l1 else float("nan")
        ep_l1s.append(ep_mean)
        success_proxy.append(ep_mean < l1_thresh)

    return {
        "episodes": len(ep_l1s),
        "action_l1_mean": float(np.mean(frame_l1s)),
        "action_l1_episode_mean": float(np.mean(ep_l1s)),
        "success_rate_proxy": float(np.mean(success_proxy)) if success_proxy else 0.0,
        "l1_threshold": l1_thresh,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True, help="outputs/act_b_only/checkpoints/last")
    parser.add_argument("--split_d", type=Path, required=True, help="data/splitD")
    parser.add_argument("--max_episodes", type=int, default=None)
    parser.add_argument("--l1_thresh", type=float, default=0.15, help="success proxy threshold")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    policy = load_policy(args.checkpoint, device)
    metrics = evaluate(policy, args.split_d, device, args.max_episodes, args.l1_thresh)

    print(json.dumps(metrics, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(metrics, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
