. "$PSScriptRoot\env_d_drive.ps1"
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
$ProjectTmp = "$env:LOCALAPPDATA\Temp\lerobot_act_eval"
New-Item -ItemType Directory -Force -Path $ProjectTmp | Out-Null
$env:TMP = $ProjectTmp
$env:TEMP = $ProjectTmp
$py = "$env:VENV_DIR\Scripts\python.exe"
$Data = "$env:PROJECT_DIR\data\splitD"
$Res  = "$env:PROJECT_DIR\results"
New-Item -ItemType Directory -Force -Path $Res | Out-Null

function Find-Ckpt($outDir) {
    $lastTxt = "$outDir\checkpoints\last_checkpoint.txt"
    if (Test-Path $lastTxt) {
        $step = (Get-Content $lastTxt -Raw).Trim()
        $p = "$outDir\checkpoints\$step\pretrained_model"
        if (Test-Path $p) { return $p }
    }
    $latest = Get-ChildItem "$outDir\checkpoints" -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '^\d+$' } |
        Sort-Object Name -Descending |
        Select-Object -First 1
    if ($latest) {
        $p = Join-Path $latest.FullName "pretrained_model"
        if (Test-Path $p) { return $p }
    }
    return $null
}

foreach ($tag in @("act_b_only", "act_abc")) {
    $out = "$env:PROJECT_DIR\outputs\$tag"
    $ckpt = Find-Ckpt $out
    if (-not $ckpt) { Write-Host "skip $tag : no checkpoint"; continue }
    Write-Host "eval $tag -> splitD"
    & $py "$env:PROJECT_DIR\scripts\eval_split_d.py" `
        --checkpoint $ckpt `
        --split_d $Data `
        --out "$Res\${tag}_splitD.json"
}
Write-Host "results -> $Res"
