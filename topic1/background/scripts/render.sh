#!/usr/bin/env bash
# 2DGS 背景场景 — 渲染测试集 / 导出无界 mesh / 生成漫游视频
# 用法: bash render.sh [scene_name]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCENE="${1:-garden}"
DATA_DIR="${SCRIPT_DIR}/data/mipnerf360/${SCENE}"
MODEL_DIR="${SCRIPT_DIR}/output/${SCENE}"
TWO_DGS="${SCRIPT_DIR}/2dgs"

# shellcheck disable=SC1091
source "${SCRIPT_DIR}/activate_env.sh"

if [[ ! -d "${MODEL_DIR}" ]]; then
  echo "错误: 未找到训练模型 ${MODEL_DIR}，请先运行: bash train.sh ${SCENE}"
  exit 1
fi

cd "${TWO_DGS}"

echo "==> 渲染测试视角 + 导出无界 mesh (mesh_res=1024)..."
python render.py \
  -s "${DATA_DIR}" \
  -m "${MODEL_DIR}" \
  -r 4 \
  --depth_ratio 0 \
  --unbounded \
  --skip_train \
  --mesh_res 1024

echo ""
echo "输出目录: ${MODEL_DIR}/"
echo "  - test/          测试集渲染图"
echo "  - train/ours_*   训练视角渲染"
echo "  - fuse.ply       融合 mesh（若成功）"
