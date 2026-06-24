#!/usr/bin/env bash
# Zero-shot：在 splitD 上评估 b_only 与 abc 两个模型
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data/splitD"
RES="$ROOT/results"
mkdir -p "$RES"

find_ckpt() {
  local out=$1
  if [ -d "$out/checkpoints/last/pretrained_model" ]; then
    echo "$out/checkpoints/last/pretrained_model"
  elif [ -d "$out/checkpoints/last" ]; then
    echo "$out/checkpoints/last"
  else
    ls -d "$out"/*/pretrained_model 2>/dev/null | tail -1
  fi
}

for tag in act_b_only act_abc; do
  CKPT=$(find_ckpt "$ROOT/outputs/$tag")
  if [ -z "$CKPT" ] || [ ! -d "$CKPT" ]; then
    echo "skip $tag: checkpoint not found"
    continue
  fi
  echo "==> eval $tag on splitD"
  python "$ROOT/scripts/eval_split_d.py" \
    --checkpoint "$CKPT" \
    --split_d "$DATA" \
    --out "$RES/${tag}_splitD.json"
done

echo "results in $RES"
