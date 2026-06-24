#!/usr/bin/env bash
# 激活背景场景 2DGS 专用 conda 环境
CONDA_DIR="${CONDA_DIR:-/root/miniconda3}"
ENV_NAME="${ENV_NAME:-2dgs_bg}"
# shellcheck disable=SC1091
source "${CONDA_DIR}/etc/profile.d/conda.sh"
set +u
conda activate "${ENV_NAME}"
set -u 2>/dev/null || true
# CUDA 11.8 nvcc（与 PyTorch cu118 匹配，由 conda 安装）
export CUDA_HOME="${CONDA_PREFIX}"
export PATH="${CUDA_HOME}/bin:${PATH}"
export LD_LIBRARY_PATH="${CUDA_HOME}/lib64:${LD_LIBRARY_PATH:-}"
# gcc-11（CUDA 11.8 编译需要）
export CC="${CONDA_PREFIX}/bin/x86_64-conda-linux-gnu-gcc"
export CXX="${CONDA_PREFIX}/bin/x86_64-conda-linux-gnu-g++"
export NVCC_PREPEND_FLAGS="-allow-unsupported-compiler"
export TORCH_CUDA_ARCH_LIST="${TORCH_CUDA_ARCH_LIST:-8.9}"
