# 训练 ACT：.\scripts\train.ps1 b_only  或  abc
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("b_only", "abc")]
    [string]$Mode
)

. "$PSScriptRoot\env_d_drive.ps1"
# 避免 .pydeps 覆盖 venv 里的 lerobot
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue

$py = "$env:VENV_DIR\Scripts\python.exe"
$Data = "$env:PROJECT_DIR\data"

switch ($Mode) {
    "b_only" {
        $dsRoot = "$Data\splitB"
        $repoId = "local/calvin_b"
        $out    = "$env:PROJECT_DIR\outputs\act_b_only"
        $job    = "act_b_only"
    }
    "abc" {
        $dsRoot = "$Data\splitABC"
        $repoId = "local/calvin_abc"
        $out    = "$env:PROJECT_DIR\outputs\act_abc"
        $job    = "act_abc"
    }
}

New-Item -ItemType Directory -Force -Path "$env:PROJECT_DIR\outputs", "$env:PROJECT_DIR\results" | Out-Null
if ((Test-Path $out) -and -not (Test-Path "$out\checkpoints")) {
    Remove-Item $out -Recurse -Force -ErrorAction SilentlyContinue
}

$logPath = "$env:PROJECT_DIR\results\train_${job}.log"

# Y9000P 4060 8GB：batch_size=4 更稳
& $py "$env:PROJECT_DIR\scripts\run_train.py" `
    --dataset.repo_id=$repoId `
    --dataset.root=$dsRoot `
    --dataset.use_imagenet_stats=false `
    --policy.type=act `
    --policy.chunk_size=100 `
    --policy.n_action_steps=100 `
    --output_dir=$out `
    --job_name=$job `
    --batch_size=4 `
    --steps=50000 `
    --eval_freq=5000 `
    --log_freq=200 `
    --save_freq=5000 `
    --policy.device=cuda `
    --policy.push_to_hub=false `
    --wandb.enable=false `
    2>&1 | Tee-Object -FilePath $logPath -Append

Write-Host "训练完成 -> $out"
Write-Host "日志 -> $logPath"
