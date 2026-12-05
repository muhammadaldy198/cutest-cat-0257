#!/usr/bin/env python3
"""Write the contest picture as a 1024x1024 PNG under the size limit."""

# The blep stays; only the bytes get trimmed.

import os
from pathlib import Path

from PIL import Image

SIZE = 1024
MAX_BYTES = 1024 * 1024


def square_picture(source: Path) -> Image.Image:
    """Load the photo, center-crop it square, and resize it to SIZE."""
    with Image.open(source) as opened:
        picture = opened.convert("RGB")
    width, height = picture.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    picture = picture.crop((left, top, left + side, top + side))
    if picture.size != (SIZE, SIZE):
        picture = picture.resize((SIZE, SIZE), Image.LANCZOS)
    return picture


def save_under_limit(picture: Image.Image, destination: Path) -> None:
    """Save as PNG, stepping down the palette only if the file is too big."""
    picture.save(destination, format="PNG", optimize=True)
    if destination.stat().st_size < MAX_BYTES:
        return
    for colors in (256, 224, 192, 160, 128, 96, 64):
        reduced = picture.quantize(colors=colors, method=Image.MEDIANCUT)
        reduced.save(destination, format="PNG", optimize=True)
        if destination.stat().st_size < MAX_BYTES:
            return
    raise RuntimeError("could not fit the PNG under 1 MiB")


def output_directory() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    return Path("/output")


def main() -> None:
    here = Path(__file__).resolve().parent
    picture = square_picture(here / "cat.jpg")
    target_dir = output_directory()
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        save_under_limit(picture, target_dir / "entry.png")
    except OSError:
        fallback = Path("./out")
        fallback.mkdir(parents=True, exist_ok=True)
        save_under_limit(picture, fallback / "entry.png")


if __name__ == "__main__":
    main()
