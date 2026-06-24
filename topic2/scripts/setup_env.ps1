# 本机 Y9000P：在 D 盘创建 venv + 安装依赖（不占用 C 盘）
# 用法：cd 题目二_ACT 后  .\scripts\setup_env.ps1

$ErrorActionPreference = "Stop"
. "$PSScriptRoot\env_d_drive.ps1"

if (-not (Test-Path "$env:VENV_DIR\Scripts\python.exe")) {
    Write-Host "创建虚拟环境 -> $env:VENV_DIR"
    py -3.11 -m venv $env:VENV_DIR
}

$pip = "$env:VENV_DIR\Scripts\pip.exe"
$py  = "$env:VENV_DIR\Scripts\python.exe"

& $pip install -U pip
# 固定 cu121 版本，避免清华镜像装成 CPU 版 torch
& $pip install --default-timeout=1000 `
    torch==2.3.1+cu121 torchvision==0.18.1+cu121 `
    --index-url https://download.pytorch.org/whl/cu121
& $pip install "lerobot==0.3.3" "datasets==2.19.1" wandb matplotlib pandas pyarrow huggingface_hub tqdm termcolor

& $py -c "import torch; print('cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0))"
& $py -c "import lerobot; print('lerobot', lerobot.__version__)"
Write-Host "完成。以后先执行: . .\scripts\env_d_drive.ps1"
