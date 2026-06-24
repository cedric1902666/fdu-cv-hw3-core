#!/usr/bin/env bash
# 题目一 — 背景场景 2DGS 重建 — 国内镜像环境安装脚本
# 用法: bash setup_env_cn.sh
# 建议在 AutoDL / 有 NVIDIA GPU 的机器上运行

set -eo pipefail
# 注意：不用 set -u，否则 conda activate 时 binutils 脚本报 ADDR2LINE unbound variable

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TWO_DGS_ROOT="${SCRIPT_DIR}/2dgs"
CONDA_DIR="${CONDA_DIR:-/root/miniconda3}"
ENV_NAME="${ENV_NAME:-2dgs_bg}"

export PIP_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"
export PIP_TRUSTED_HOST="pypi.tuna.tsinghua.edu.cn"
export GIT_TERMINAL_PROMPT=0

echo "==> 2DGS 目录: ${TWO_DGS_ROOT}"
if [[ ! -d "${TWO_DGS_ROOT}" ]]; then
  echo "错误: 未找到 2dgs 代码，请先运行: ln -s ../object_a/2dgs ${TWO_DGS_ROOT}"
  exit 1
fi

# ========== 1. Miniconda（清华镜像） ==========
if [[ ! -d "${CONDA_DIR}" ]]; then
  echo "==> 安装 Miniconda（清华镜像）..."
  MINICONDA_SH="/tmp/Miniconda3-latest-Linux-x86_64.sh"
  wget -q --show-progress \
    "https://mirrors.tuna.tsinghua.edu.cn/anaconda/miniconda/Miniconda3-latest-Linux-x86_64.sh" \
    -O "${MINICONDA_SH}"
  bash "${MINICONDA_SH}" -b -p "${CONDA_DIR}"
  rm -f "${MINICONDA_SH}"
fi

"${CONDA_DIR}/bin/conda" config --remove-key channels 2>/dev/null || true
"${CONDA_DIR}/bin/conda" config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main
"${CONDA_DIR}/bin/conda" config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/r
"${CONDA_DIR}/bin/conda" config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/conda-forge
"${CONDA_DIR}/bin/conda" config --set show_channel_urls yes
"${CONDA_DIR}/bin/conda" tos accept --override-channels \
  --channel https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main 2>/dev/null || true
"${CONDA_DIR}/bin/conda" tos accept --override-channels \
  --channel https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/r 2>/dev/null || true

TSINGHUA_CHANNELS=(
  -c https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main
  -c https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/r
  -c https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/conda-forge
  --override-channels
)

# ========== 2. 创建 Python 3.8 环境（与 2DGS 官方一致） ==========
if ! "${CONDA_DIR}/bin/conda" env list | grep -q "^${ENV_NAME} "; then
  echo "==> 创建 conda 环境 ${ENV_NAME} (python=3.8)..."
  "${CONDA_DIR}/bin/conda" create -y -n "${ENV_NAME}" "${TSINGHUA_CHANNELS[@]}" \
    python=3.8 pip ffmpeg pillow typing_extensions
fi

# shellcheck disable=SC1091
source "${CONDA_DIR}/etc/profile.d/conda.sh"
conda activate "${ENV_NAME}"

# CUDA 11.8 nvcc + gcc-11（与 PyTorch cu118 匹配，编译 2DGS 扩展需要）
if ! command -v "${CONDA_PREFIX}/bin/nvcc" &>/dev/null; then
  echo "==> 安装 conda CUDA 11.8 nvcc..."
  conda install -y -c nvidia/label/cuda-11.8.0 cuda-nvcc cuda-cudart-dev
fi
if ! command -v "${CONDA_PREFIX}/bin/x86_64-conda-linux-gnu-gcc" &>/dev/null; then
  echo "==> 安装 gcc-11（CUDA 11.8 编译需要）..."
  conda install -y -c conda-forge gxx_linux-64=11.4.0 gcc_linux-64=11.4.0
fi
export CUDA_HOME="${CONDA_PREFIX}"
export PATH="${CUDA_HOME}/bin:${PATH}"
export CC="${CONDA_PREFIX}/bin/x86_64-conda-linux-gnu-gcc"
export CXX="${CONDA_PREFIX}/bin/x86_64-conda-linux-gnu-g++"
export NVCC_PREPEND_FLAGS="-allow-unsupported-compiler"
export TORCH_CUDA_ARCH_LIST="${TORCH_CUDA_ARCH_LIST:-8.9}"
export TMPDIR="${TMPDIR:-/root/tmp}"
mkdir -p "${TMPDIR}"

PYTHON="${CONDA_DIR}/envs/${ENV_NAME}/bin/python"
"${PYTHON}" -m pip install --upgrade "pip<24" setuptools wheel

# ========== 3. PyTorch（按 CUDA 版本选择 cu118/cu121） ==========
CUDA_MAJOR=""
if command -v nvcc &>/dev/null; then
  CUDA_MAJOR="$(nvcc --version | sed -n 's/.*release \([0-9]*\)\.*/\1/p' | head -1)"
fi
WHEEL_DIR="/tmp/pytorch_wheels_2dgs"
mkdir -p "${WHEEL_DIR}"

if [[ -n "${CUDA_MAJOR}" && "${CUDA_MAJOR}" -ge 12 ]]; then
  echo "==> 检测到 CUDA ${CUDA_MAJOR}.x，安装 PyTorch 2.0.1+cu121..."
  TORCH_TAG="2.0.1+cu121"
  VISION_TAG="0.15.2+cu121"
  CUDA_TAG="cu121"
else
  echo "==> 安装 PyTorch 2.0.1+cu118..."
  TORCH_TAG="2.0.1+cu118"
  VISION_TAG="0.15.2+cu118"
  CUDA_TAG="cu118"
fi

TORCH_WHL="${WHEEL_DIR}/torch-${TORCH_TAG}-cp38-cp38-linux_x86_64.whl"
VISION_WHL="${WHEEL_DIR}/torchvision-${VISION_TAG}-cp38-cp38-linux_x86_64.whl"
TORCH_URL="https://download.pytorch.org/whl/${CUDA_TAG}/torch-${TORCH_TAG//+/%2B}-cp38-cp38-linux_x86_64.whl"
VISION_URL="https://download.pytorch.org/whl/${CUDA_TAG}/torchvision-${VISION_TAG//+/%2B}-cp38-cp38-linux_x86_64.whl"
[[ -f "${TORCH_WHL}" ]] || wget -c --progress=bar:force "${TORCH_URL}" -O "${TORCH_WHL}"
[[ -f "${VISION_WHL}" ]] || wget -c --progress=bar:force "${VISION_URL}" -O "${VISION_WHL}"
"${PYTHON}" -m pip install "${TORCH_WHL}" "${VISION_WHL}"

"${PYTHON}" -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"

# ========== 4. 2DGS Python 依赖 ==========
"${PYTHON}" -m pip install ninja "setuptools<70"
"${PYTHON}" -m pip install \
  open3d==0.18.0 mediapy==1.1.2 lpips==0.1.4 scikit-image==0.21.0 \
  tqdm==4.66.2 trimesh==4.3.2 plyfile opencv-python

# ========== 5. 编译 CUDA 扩展（需 GPU 驱动 + nvcc） ==========
cd "${TWO_DGS_ROOT}"
echo "==> 编译 diff-surfel-rasterization 与 simple-knn..."
"${PYTHON}" -m pip install submodules/diff-surfel-rasterization submodules/simple-knn

# ========== 6. pip 镜像持久化 ==========
mkdir -p "${CONDA_DIR}/envs/${ENV_NAME}/pip"
cat > "${CONDA_DIR}/envs/${ENV_NAME}/pip/pip.conf" << 'EOF'
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = pypi.tuna.tsinghua.edu.cn
EOF

cat << EOF

============================================================
背景场景 2DGS 环境安装完成！
============================================================
激活环境:
  source ${SCRIPT_DIR}/activate_env.sh

下载 Mip-NeRF 360 数据集 (garden 场景):
  bash ${SCRIPT_DIR}/download_data.sh

开始训练背景:
  bash ${SCRIPT_DIR}/train.sh

训练完成后导出 mesh / 渲染:
  bash ${SCRIPT_DIR}/render.sh
============================================================
EOF
