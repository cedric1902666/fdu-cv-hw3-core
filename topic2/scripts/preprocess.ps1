. "$PSScriptRoot\env_d_drive.ps1"
$py = "$env:VENV_DIR\Scripts\python.exe"
$Data = "$env:PROJECT_DIR\data"

& $py "$env:PROJECT_DIR\scripts\patch_episodes_stats.py" --data_root $Data --splits splitA splitB splitC splitD

if (-not (Test-Path "$Data\splitABC\meta\info.json")) {
    & $py "$env:PROJECT_DIR\scripts\merge_splits.py" --data_root $Data --out splitABC
    & $py "$env:PROJECT_DIR\scripts\patch_episodes_stats.py" --data_root $Data --splits splitABC
}
Write-Host "预处理完成"
