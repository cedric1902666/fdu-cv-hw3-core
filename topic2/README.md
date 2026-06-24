# Topic 2 — LeRobot ACT

Dataset: [xiaoma26/calvin-lerobot](https://huggingface.co/datasets/xiaoma26/calvin-lerobot) (`splitA`–`splitD`).

**Linux**
```bash
cd topic2
bash scripts/setup_env.sh && conda activate act_hw
bash scripts/download_data.sh
bash scripts/preprocess.sh
bash scripts/train.sh b_only
bash scripts/train.sh abc
bash scripts/eval.sh
```

**Windows (4060 8GB)**
```powershell
cd topic2
.\scripts\env_d_drive.ps1
.\scripts\setup_env.ps1
.\scripts\download_data.ps1
.\scripts\preprocess.ps1
.\scripts\train.ps1 b_only
.\scripts\train.ps1 abc
.\scripts\eval.ps1
```

Or run all on Linux: `bash run_all.sh`
