#!/usr/bin/env bash
# 训练 ACT：mode = b_only | abc
set -euo pipefail
MODE=${1:-b_only}
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data"
export PYTHONPATH=""

case "$MODE" in
  b_only)
    DS_ROOT="$DATA/splitB"
    REPO_ID="local/calvin_b"
    OUT="$ROOT/outputs/act_b_only"
    JOB="act_b_only"
    ;;
  abc)
    DS_ROOT="$DATA/splitABC"
    REPO_ID="local/calvin_abc"
    OUT="$ROOT/outputs/act_abc"
    JOB="act_abc"
    ;;
  *)
    echo "usage: $0 b_only|abc"
    exit 1
    ;;
esac

mkdir -p "$OUT"

# 与 b_only 相同超参（作业要求）
python -m lerobot.scripts.train \
  --dataset.repo_id="$REPO_ID" \
  --dataset.root="$DS_ROOT" \
  --policy.type=act \
  --policy.chunk_size=100 \
  --policy.n_action_steps=100 \
  --output_dir="$OUT" \
  --job_name="$JOB" \
  --batch_size=8 \
  --steps=50000 \
  --eval_freq=5000 \
  --log_freq=200 \
  --save_freq=5000 \
  --policy.device=cuda \
  --wandb.enable=false \
  2>&1 | tee "$OUT/train.log"

echo "training finished -> $OUT"
