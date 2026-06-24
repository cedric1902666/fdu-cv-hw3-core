#!/usr/bin/env bash
# 使用 2DGS 训练 Mip-NeRF 360 背景场景
# 用法: bash train.sh [scene_name] [resolution_factor]
# 例:   bash train.sh garden 4    # images_4 降采样，省显存

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCENE="${1:-garden}"
RES_FACTOR="${2:-4}"
DATA_DIR="${SCRIPT_DIR}/data/mipnerf360/${SCENE}"
OUTPUT_DIR="${SCRIPT_DIR}/output/${SCENE}"
TWO_DGS="${SCRIPT_DIR}/2dgs"

# shellcheck disable=SC1091
source "${SCRIPT_DIR}/activate_env.sh"

if [[ ! -d "${DATA_DIR}" ]]; then
  echo "错误: 数据集不存在，请先运行: bash download_data.sh ${SCENE}"
  exit 1
fi

# 选择降采样图像目录（2DGS -r 参数：1=images, 2=images_2, 4=images_4, 8=images_8）
IMAGE_SUB="images"
if [[ -d "${DATA_DIR}/images_${RES_FACTOR}" ]]; then
  IMAGE_SUB="images_${RES_FACTOR}"
elif [[ "${RES_FACTOR}" != "1" && -d "${DATA_DIR}/images_4" ]]; then
  echo "警告: images_${RES_FACTOR} 不存在，使用 images_4"
  RES_FACTOR=4
fi

mkdir -p "${OUTPUT_DIR}"

# 默认 6029，避免与 object_a 等任务争用 6009（SIBR 远程查看器端口）
PORT="${TRAIN_PORT:-6029}"
while ss -tln 2>/dev/null | grep -q ":${PORT} "; do
  PORT=$((PORT + 1))
done

cd "${TWO_DGS}"
echo "==> 训练场景: ${SCENE} | 数据: ${DATA_DIR} | 输出: ${OUTPUT_DIR}"
echo "==> 分辨率因子: -r ${RES_FACTOR} (${IMAGE_SUB})"
echo "==> 无界场景建议使用 depth_ratio=0（均值深度）"
echo "==> 远程查看器端口: ${PORT}"

python train.py \
  -s "${DATA_DIR}" \
  -m "${OUTPUT_DIR}" \
  -r "${RES_FACTOR}" \
  --depth_ratio 0 \
  --port "${PORT}" \
  --eval

echo ""
echo "训练完成。模型保存在: ${OUTPUT_DIR}"
echo "下一步: bash render.sh ${SCENE}"
