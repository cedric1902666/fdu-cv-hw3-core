from __future__ import annotations

import argparse
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from huggingface_hub import HfApi
from tqdm import tqdm

REPO_ID = "xiaoma26/calvin-lerobot"
SPLITS = ("splitB", "splitD", "splitA", "splitC")
DEFAULT_ENDPOINT = "https://hf-mirror.com"


def endpoint_url(use_mirror: bool) -> str:
    if use_mirror:
        return os.environ.get("HF_ENDPOINT", DEFAULT_ENDPOINT).rstrip("/")
    return "https://huggingface.co"


def resolve_url(endpoint: str, repo_path: str) -> str:
    return f"{endpoint}/datasets/{REPO_ID}/resolve/main/{repo_path}"


def download_file(url: str, dest: Path, retries: int = 5) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return

    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = Request(url, headers={"User-Agent": "lerobot-calvin-download/1.0"})
            with urlopen(req, timeout=120) as resp, dest.open("wb") as out:
                while chunk := resp.read(1024 * 1024):
                    out.write(chunk)
            return
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            last_err = exc
            if dest.exists():
                dest.unlink(missing_ok=True)
            time.sleep(min(2 ** attempt, 30))
    raise RuntimeError(f"下载失败 {url}: {last_err}") from last_err


def list_split_files(api: HfApi, split: str) -> list[str]:
    prefix = f"{split}/"
    return [p for p in api.list_repo_files(REPO_ID, repo_type="dataset") if p.startswith(prefix)]


def download_split(
    data_root: Path,
    split: str,
    endpoint: str,
    max_workers: int,
) -> None:
    api = HfApi(endpoint=endpoint)
    print(f"列出 {split} 文件列表（endpoint={endpoint}）...")
    files = list_split_files(api, split)
    if not files:
        raise RuntimeError(f"未找到 {split} 文件列表")

    missing = [
        p for p in files
        if not (data_root / p).exists() or (data_root / p).stat().st_size == 0
    ]
    if not missing:
        print(f"已完整，跳过 {split}（{len(files)} 个文件）")
        return

    print(
        f"下载 {split} -> {data_root} "
        f"（缺 {len(missing)}/{len(files)} 个, workers={max_workers}）..."
    )

    def _job(repo_path: str) -> str:
        dest = data_root / repo_path
        download_file(resolve_url(endpoint, repo_path), dest)
        return repo_path

    failed: list[str] = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(_job, p): p for p in missing}
        for fut in tqdm(as_completed(futures), total=len(futures), desc=split):
            path = futures[fut]
            try:
                fut.result()
            except Exception as exc:
                print(f"WARN 跳过 {path}: {exc}")
                failed.append(path)

    still_missing = [
        p for p in files
        if not (data_root / p).exists() or (data_root / p).stat().st_size == 0
    ]
    if still_missing:
        raise RuntimeError(
            f"{split} 仍有 {len(still_missing)} 个文件未下完（例如 {still_missing[0]}），请重新运行脚本续传"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data_root",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data",
    )
    parser.add_argument("--splits", nargs="+", default=list(SPLITS))
    parser.add_argument("--max-workers", type=int, default=8)
    parser.add_argument(
        "--mirror",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    args = parser.parse_args()

    endpoint = endpoint_url(args.mirror)
    if args.mirror:
        os.environ["HF_ENDPOINT"] = endpoint

    args.data_root.mkdir(parents=True, exist_ok=True)
    for split in args.splits:
        download_split(args.data_root, split, endpoint, args.max_workers)
    print(f"完成。数据目录: {args.data_root}")


if __name__ == "__main__":
    main()
