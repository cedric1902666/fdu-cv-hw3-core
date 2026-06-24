#!/usr/bin/env bash
# 数据预处理：patch stats + 合并 ABC
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data"

python "$ROOT/scripts/patch_episodes_stats.py" --data_root "$DATA" \
  --splits splitA splitB splitC splitD

if [ ! -d "$DATA/splitABC/meta" ]; then
  python "$ROOT/scripts/merge_splits.py" --data_root "$DATA" --out splitABC
  python "$ROOT/scripts/patch_episodes_stats.py" --data_root "$DATA" --splits splitABC
fi

echo "preprocess done"
