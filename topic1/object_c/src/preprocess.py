from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image


def _try_rembg(img: Image.Image) -> Image.Image:
    try:
        from rembg import remove

        return remove(img)
    except ImportError:
        return img.convert("RGBA")


def prepare_rgba(
    input_path: Path,
    output_path: Path,
    *,
    target_size: int = 512,
    white_background: bool = True,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.open(input_path).convert("RGB")
    rgba = _try_rembg(img)
    if rgba.mode != "RGBA":
        rgba = rgba.convert("RGBA")

    rgba = rgba.resize((target_size, target_size), Image.Resampling.LANCZOS)

    if white_background:
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        rgba = Image.alpha_composite(bg, rgba)

    rgba.save(output_path)
    print("Saved RGBA:", output_path)
    return output_path


def ensure_square_crop(img: Image.Image) -> Image.Image:
    arr = np.asarray(img)
    if arr.ndim == 2:
        return img
    if arr.shape[2] == 4:
        mask = arr[:, :, 3] > 10
    else:
        mask = np.ones(arr.shape[:2], dtype=bool)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return img
    x0, x1 = xs.min(), xs.max()
    y0, y1 = ys.min(), ys.max()
    side = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    x0 = max(0, cx - side // 2)
    y0 = max(0, cy - side // 2)
    return img.crop((x0, y0, x0 + side, y0 + side))
