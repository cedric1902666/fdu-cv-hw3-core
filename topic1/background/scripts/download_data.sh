#!/usr/bin/env bash
# 下载 Mip-NeRF 360 数据集并解压指定场景（默认 garden）
# 用法: bash download_data.sh [scene_name]
# 可选场景: garden bicycle counter bonsai kitchen room stump

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_ROOT="${SCRIPT_DIR}/data/mipnerf360"
SCENE="${1:-garden}"
ZIP_URL="https://storage.googleapis.com/gresearch/refraw360/360_v2.zip"
ZIP_PATH="${DATA_ROOT}/360_v2.zip"
SCENE_DIR="${DATA_ROOT}/${SCENE}"

VALID_SCENES=(garden bicycle counter bonsai kitchen room stump)
if [[ ! " ${VALID_SCENES[*]} " =~ " ${SCENE} " ]]; then
  echo "错误: 不支持的场景 '${SCENE}'"
  echo "可选: ${VALID_SCENES[*]}"
  exit 1
fi

mkdir -p "${DATA_ROOT}"

if [[ -d "${SCENE_DIR}/images" || -d "${SCENE_DIR}/images_2" ]]; then
  echo "==> 场景 ${SCENE} 已存在: ${SCENE_DIR}"
  exit 0
fi

echo "==> 下载 Mip-NeRF 360 完整包 (~12GB)，随后仅保留 ${SCENE} 场景..."
echo "    URL: ${ZIP_URL}"
if [[ ! -f "${ZIP_PATH}" ]]; then
  wget -c --progress=bar:force "${ZIP_URL}" -O "${ZIP_PATH}"
else
  echo "==> 发现已有 zip: ${ZIP_PATH}，跳过下载"
fi

echo "==> 解压场景 ${SCENE} ..."
# zip 内顶层目录即为场景名（garden/ bicycle/ ...）
unzip -q "${ZIP_PATH}" "${SCENE}/*" -d "${DATA_ROOT}" || {
  echo "==> 尝试备用解压方式..."
  cd "${DATA_ROOT}"
  unzip -q "${ZIP_PATH}" "${SCENE}/*"
}

if [[ ! -d "${SCENE_DIR}" ]]; then
  echo "错误: 解压后未找到 ${SCENE_DIR}"
  exit 1
fi

echo "==> 删除 zip 以释放磁盘（约 12GB）..."
rm -f "${ZIP_PATH}"

echo ""
echo "============================================================"
echo "数据集就绪: ${SCENE_DIR}"
echo "图像目录:"
ls -d "${SCENE_DIR}"/images* 2>/dev/null || ls "${SCENE_DIR}"
echo "============================================================"
