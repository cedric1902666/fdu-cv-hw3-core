#!/usr/bin/env bash
# 创建 conda 环境 act_hw（Python 3.10 + lerobot 0.3.3，兼容 v2.1 数据集）
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if ! command -v conda >/dev/null; then
  echo "请先安装 Miniconda/Anaconda"
  exit 1
fi

eval "$(conda shell.bash hook)"
if conda env list | grep -q '^act_hw '; then
  echo "环境 act_hw 已存在"
else
  conda create -y -n act_hw python=3.10
fi
conda activate act_hw

pip install -U pip
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
pip install "lerobot==0.3.3" wandb matplotlib pandas pyarrow huggingface_hub tqdm termcolor

echo "环境就绪: conda activate act_hw"
echo "项目目录: $ROOT"
