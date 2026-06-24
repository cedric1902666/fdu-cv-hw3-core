#!/usr/bin/env bash
# CALVIN-LeRobot 数据集下载（助教划分版）
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data"
REPO="xiaoma26/calvin-lerobot"

mkdir -p "$DATA"
cd "$DATA"

download_split() {
  local split=$1
  echo "==> downloading $split (this may take a while)..."
  hf download "$REPO" --repo-type dataset --local-dir "$DATA" --include "${split}/**"
}

# 按需下载；首次建议四个都下
for s in splitA splitB splitC splitD; do
  if [ ! -d "$DATA/$s/meta" ]; then
    download_split "$s"
  else
    echo "skip existing $s"
  fi
done

echo "Done. Data root: $DATA"
