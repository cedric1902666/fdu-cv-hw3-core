from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import pandas as pd


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def merge(data_root: Path, sources: list[str], out_name: str = "splitABC") -> None:
    out = data_root / out_name
    if out.exists():
        shutil.rmtree(out)
    (out / "data").mkdir(parents=True)
    (out / "meta").mkdir(parents=True)

    task_desc_to_idx: dict[str, int] = {}
    merged_episodes: list[dict] = []
    merged_stats: list[dict] = []
    global_ep = 0
    global_frame = 0
    chunk_idx = 0
    files_in_chunk = 0
    chunk_size = 1000

    def task_index(desc: str) -> int:
        if desc not in task_desc_to_idx:
            task_desc_to_idx[desc] = len(task_desc_to_idx)
        return task_desc_to_idx[desc]

    for src_name in sources:
        src = data_root / src_name
        info = json.loads((src / "meta" / "info.json").read_text(encoding="utf-8"))
        episodes = load_jsonl(src / "meta" / "episodes.jsonl")
        stats_rows = {r["episode_index"]: r for r in load_jsonl(src / "meta" / "episodes_stats.jsonl")}

        for ep in episodes:
            old_idx = ep["episode_index"]
            src_parquet = src / info["data_path"].format(
                episode_chunk=old_idx // chunk_size,
                episode_index=old_idx,
            )
            if not src_parquet.exists():
                raise FileNotFoundError(src_parquet)

            if files_in_chunk >= chunk_size:
                chunk_idx += 1
                files_in_chunk = 0

            dst_parquet = out / "data" / f"chunk-{chunk_idx:03d}" / f"episode_{global_ep:06d}.parquet"
            dst_parquet.parent.mkdir(parents=True, exist_ok=True)
            df = pd.read_parquet(src_parquet)
            length = len(df)
            df["episode_index"] = global_ep
            if "index" in df.columns:
                df["index"] = range(global_frame, global_frame + length)
            if "frame_index" in df.columns:
                df["frame_index"] = range(length)
            df.to_parquet(dst_parquet, index=False)

            desc = ep["tasks"][0] if ep.get("tasks") else "unknown"
            new_ep = {
                "episode_index": global_ep,
                "tasks": [desc],
                "length": length,
                "source_episode_index": ep.get("source_episode_index", old_idx),
                "source_start_frame": ep.get("source_start_frame", 0),
                "source_end_frame": ep.get("source_end_frame", length),
                "scene": src_name.replace("split", ""),
                "task_index": task_index(desc),
            }
            merged_episodes.append(new_ep)

            st = json.loads(json.dumps(stats_rows[old_idx]))
            st["episode_index"] = global_ep
            merged_stats.append(st)

            global_ep += 1
            global_frame += length
            files_in_chunk += 1

    task_rows = [
        {"task_index": idx, "task": desc}
        for desc, idx in sorted(task_desc_to_idx.items(), key=lambda x: x[1])
    ]
    write_jsonl(out / "meta" / "tasks.jsonl", task_rows)
    write_jsonl(out / "meta" / "episodes.jsonl", merged_episodes)
    write_jsonl(out / "meta" / "episodes_stats.jsonl", merged_stats)

    template = data_root / sources[0]
    for fname in ["modality.json", "conversion.json"]:
        src_f = template / "meta" / fname
        if src_f.exists():
            shutil.copy2(src_f, out / "meta" / fname)

    info = json.loads((template / "meta" / "info.json").read_text(encoding="utf-8"))
    info.update(
        {
            "total_episodes": global_ep,
            "total_frames": global_frame,
            "total_chunks": chunk_idx + 1,
            "total_tasks": len(task_rows),
            "splits": {"train": f"0:{global_ep}"},
            "source_dataset": "task_ABC_D_merged",
            "source_split": "ABC",
            "scene": "ABC",
        }
    )
    (out / "meta" / "info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(f"merged {sources} -> {out} | episodes={global_ep}, frames={global_frame}, tasks={len(task_rows)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_root", type=Path, required=True)
    parser.add_argument("--out", default="splitABC")
    args = parser.parse_args()
    merge(args.data_root, ["splitA", "splitB", "splitC"], args.out)


if __name__ == "__main__":
    main()
