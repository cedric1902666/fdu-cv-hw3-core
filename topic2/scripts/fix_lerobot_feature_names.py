from __future__ import annotations

import argparse
import json
from pathlib import Path

import pyarrow.parquet as pq

RENAME = {
    "image": "observation.images.image",
    "wrist_image": "observation.images.wrist_image",
    "state": "observation.state",
    "actions": "action",
}


def rename_info_features(split_dir: Path) -> None:
    info_path = split_dir / "meta" / "info.json"
    info = json.loads(info_path.read_text(encoding="utf-8"))
    feats = info["features"]
    new_feats = {}
    for old, new in RENAME.items():
        if old in feats:
            new_feats[new] = feats.pop(old)
    new_feats.update(feats)
    info["features"] = new_feats
    info_path.write_text(json.dumps(info, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")


def rename_episodes_stats(split_dir: Path) -> None:
    stats_path = split_dir / "meta" / "episodes_stats.jsonl"
    if not stats_path.exists():
        return
    lines = []
    with stats_path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            stats = row["stats"]
            for old, new in RENAME.items():
                if old in stats:
                    stats[new] = stats.pop(old)
            row["stats"] = stats
            lines.append(json.dumps(row, ensure_ascii=False))
    stats_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def rename_parquet(path: Path) -> None:
    table = pq.read_table(path)
    names = table.column_names
    mapping = {old: new for old, new in RENAME.items() if old in names}
    if not mapping:
        return
    table = table.rename_columns([mapping.get(n, n) for n in names])
    pq.write_table(table, path)


def fix_split(split_dir: Path) -> None:
    print(f"fix feature names -> {split_dir}")
    rename_info_features(split_dir)
    rename_episodes_stats(split_dir)
    for pq_path in split_dir.rglob("*.parquet"):
        rename_parquet(pq_path)
    print(f"  done {split_dir.name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_root", type=Path, required=True)
    parser.add_argument("--splits", nargs="+", default=["splitB", "splitABC"])
    args = parser.parse_args()
    for name in args.splits:
        p = args.data_root / name
        if p.exists():
            fix_split(p)


if __name__ == "__main__":
    main()
