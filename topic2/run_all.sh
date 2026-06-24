#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

bash scripts/setup_env.sh
eval "$(conda shell.bash hook)"
conda activate act_hw

bash scripts/download_data.sh
bash scripts/preprocess.sh
bash scripts/train.sh b_only
bash scripts/train.sh abc
bash scripts/eval.sh

echo "ALL DONE. See outputs/ and results/"
