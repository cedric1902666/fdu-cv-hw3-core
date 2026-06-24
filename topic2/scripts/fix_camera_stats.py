from __future__ import annotations

import argparse
import json
from pathlib import Path

# ImageNet 归一化（与 lerobot factory.IMAGENET_STATS 一致，按通道）
CAMERA_FEATURE_STATS = {
    "mean": [[[0.485]], [[0.456]], [[0.406]]],
    "std": [[[0.229]], [[0.224]], [[0.225]]],
    "min": [[[0.0]], [[0.0]], [[0.0]]],
    "max": [[[1.0]], [[1.0]], [[1.0]]],
}


def patch_split(split_dir: Path) -> None:
    stats_path = split_dir / "meta" / "episodes_stats.jsonl"
    ep_path = split_dir / "meta" / "episodes.jsonl"
    if not stats_path.exists():
        raise FileNotFoundError(stats_path)

    lengths = {}
    with ep_path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                lengths[row["episode_index"]] = row["length"]

    out_lines = []
    with stats_path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            stats = row["stats"]
            count = int(lengths[row["episode_index"]])
            for cam in ("image", "wrist_image"):
                if cam not in stats:
                    cam_stats = {k: v for k, v in CAMERA_FEATURE_STATS.items()}
                    cam_stats["count"] = [count]
                    stats[cam] = cam_stats
            row["stats"] = stats
            out_lines.append(json.dumps(row, ensure_ascii=False))

    backup = stats_path.with_suffix(".jsonl.bak_camera")
    if not backup.exists():
        stats_path.replace(backup)
    stats_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"patched camera stats -> {stats_path} ({len(out_lines)} episodes)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_root", type=Path, required=True)
    parser.add_argument(
        "--splits",
        nargs="+",
        default=["splitA", "splitB", "splitC", "splitD", "splitABC"],
    )
    args = parser.parse_args()

    for name in args.splits:
        split_dir = args.data_root / name
        if split_dir.exists():
            patch_split(split_dir)


if __name__ == "__main__":
    main()
