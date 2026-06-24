# 下载 CALVIN 数据集（huggingface-cli + 国内镜像 + 多线程）
param(
    [string[]]$Splits = @(),
    [int]$Workers = 8,
    [switch]$Direct   # 加 -Direct 则不走镜像，直连 huggingface.co
)

. "$PSScriptRoot\env_d_drive.ps1"

if (-not $Direct) {
    $env:HF_ENDPOINT = "https://hf-mirror.com"
    Write-Host "加速: HF_ENDPOINT=$env:HF_ENDPOINT, workers=$Workers"
} else {
    Remove-Item Env:HF_ENDPOINT -ErrorAction SilentlyContinue
    Write-Host "直连 huggingface.co, workers=$Workers"
}

$DataDir = "$env:PROJECT_DIR\data"
New-Item -ItemType Directory -Force -Path $DataDir | Out-Null
$py = "$env:VENV_DIR\Scripts\python.exe"

$pyArgs = @(
    "$env:PROJECT_DIR\scripts\download_data.py",
    "--data_root", $DataDir,
    "--max-workers", $Workers
)
if ($Direct) { $pyArgs += "--no-mirror" }
if ($Splits.Count -gt 0) { $pyArgs += @("--splits") + $Splits }

$logPath = "$env:PROJECT_DIR\results\download_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
& $py @pyArgs 2>&1 | Tee-Object -FilePath $logPath
Write-Host "日志: $logPath"
Write-Host "数据目录: $DataDir"
