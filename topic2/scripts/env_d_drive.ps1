# 全部缓存与虚拟环境放在 D 盘（Y9000P 本机用）
# 用法：cd 题目二_ACT 后  . .\scripts\env_d_drive.ps1

$ProjectDir = Split-Path $PSScriptRoot -Parent

$CacheRoot = "D:\lerobot_cache"
New-Item -ItemType Directory -Force -Path @(
    $CacheRoot,
    "$CacheRoot\pip",
    "$CacheRoot\huggingface",
    "$CacheRoot\torch",
    "$CacheRoot\tmp",
    "$ProjectDir\data",
    "$ProjectDir\outputs",
    "$ProjectDir\results"
) | Out-Null

$env:PROJECT_DIR = $ProjectDir
$env:PIP_CACHE_DIR = "$CacheRoot\pip"
$env:HF_HOME = "$CacheRoot\huggingface"
$env:HUGGINGFACE_HUB_CACHE = "$CacheRoot\huggingface\hub"
$env:HF_DATASETS_CACHE = "$CacheRoot\huggingface\datasets"
$env:TRANSFORMERS_CACHE = "$CacheRoot\huggingface\transformers"
$env:TORCH_HOME = "$CacheRoot\torch"
$env:TMP = "$CacheRoot\tmp"
$env:TEMP = "$CacheRoot\tmp"
$env:VENV_DIR = "$ProjectDir\.venv"

Write-Host "D 盘路径已设置:"
Write-Host "  项目     $ProjectDir"
Write-Host "  虚拟环境 $env:VENV_DIR"
Write-Host "  HF 缓存  $env:HF_HOME"
Write-Host "  pip 缓存 $env:PIP_CACHE_DIR"
