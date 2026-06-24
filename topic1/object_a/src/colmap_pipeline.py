from __future__ import annotations

import shutil
from pathlib import Path

from libs.shell import run


def _db_path(work: Path) -> Path:
    return work / "database.db"


def run_colmap_from_images(
    images_dir: Path,
    sparse_dir: Path,
    *,
    camera_model: str = "OPENCV",
    single_camera: bool = True,
) -> None:
    """Full COLMAP pipeline: features -> match -> mapper."""
    work = sparse_dir.parent / "colmap_work"
    work.mkdir(parents=True, exist_ok=True)
    db = _db_path(work)

    if db.exists():
        db.unlink()

    single_flag = ["--ImageReader.single_camera", "1"] if single_camera else []

    run(
        [
            "colmap",
            "feature_extractor",
            "--database_path",
            str(db),
            "--image_path",
            str(images_dir),
            "--ImageReader.camera_model",
            camera_model,
            *single_flag,
        ]
    )
    run(
        [
            "colmap",
            "exhaustive_matcher",
            "--database_path",
            str(db),
        ]
    )
    sparse_dir.mkdir(parents=True, exist_ok=True)
    run(
        [
            "colmap",
            "mapper",
            "--database_path",
            str(db),
            "--image_path",
            str(images_dir),
            "--output_path",
            str(sparse_dir.parent),
        ]
    )


def undistort(
    images_dir: Path,
    sparse_model_dir: Path,
    undistorted_root: Path,
) -> Path:
    """COLMAP image_undistorter -> PINHOLE views for 2DGS."""
    undistorted_root.mkdir(parents=True, exist_ok=True)
    run(
        [
            "colmap",
            "image_undistorter",
            "--image_path",
            str(images_dir),
            "--input_path",
            str(sparse_model_dir),
            "--output_path",
            str(undistorted_root),
            "--output_type",
            "COLMAP",
        ]
    )
    dst_sparse = undistorted_root / "sparse" / "0"
    dst_sparse.mkdir(parents=True, exist_ok=True)
    src_sparse = undistorted_root / "sparse"
    for f in src_sparse.glob("*.bin"):
        shutil.move(str(f), dst_sparse / f.name)
    return undistorted_root
