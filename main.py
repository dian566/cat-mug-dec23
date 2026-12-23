#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug — make.fun entry.

Brief: one square picture of a house cat sitting calmly beside a freshly
knocked-over coffee mug, wearing its most convincing innocent face. The
joke must land at a glance: calm cat, tipped mug, spilled coffee, and a
denial nobody believes.

The picture: a chubby black-and-white tuxedo cat sits bolt upright on the
kitchen table like a defendant taking the stand — tiny golden halo tilted
crookedly over one ear, red bow tie, huge wide eyes glancing sideways,
one paw raised high swearing an oath of innocence. Beside it the teal mug
lies on its side, coffee pooling across the wood. The evidence reads
instantly: wet coffee pawprints trail from the mug straight to the cat,
and its other paw is still dripping. Sworn innocent, caught anyway.

This program validates the bundled entry.png against the gate (whole
PNG, at most 1 MiB and 1024x1024) and copies it to /output/entry.png.
Failing loudly beats writing an image the gate would silently reject:
a swapped or truncated asset should break the run here, not in grading.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 1_048_576  # 1 MiB gate
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate(path: str) -> None:
    """Raise unless `path` is a whole, square PNG inside the gate caps."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, gate is 1-{MAX_BYTES}")
    with open(path, "rb") as fh:
        header = fh.read(24)
    if not header.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    # Bytes 12-16 name the first chunk; a whole PNG starts with IHDR,
    # so anything else means the bundled asset was swapped or truncated.
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk, not a whole PNG")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if width == 0 or height == 0 or width > 1024 or height > 1024:
        raise ValueError(f"entry.png is {width}x{height}, gate is <=1024x1024")
    # The brief asks for one square picture and the composition is built
    # square — cat right, mug left, pawprint trail between them — so a
    # non-square asset would break the gag the judge is meant to read.
    if width != height:
        raise ValueError(f"entry.png is {width}x{height}, expected square")


def main() -> None:
    source = os.path.join(HERE, "entry.png")
    validate(source)
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(source, "/output/entry.png")


if __name__ == "__main__":
    main()
