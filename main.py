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


def walk_chunks(path: str) -> list[str]:
    """Return the PNG chunk names in order, checking every CRC.

    The gate asks for a *whole* PNG: a file that starts with a good
    header but is cut off mid-stream would pass validate() above and
    still be rejected. Walking the chunk list proves the file ends
    with IEND and that no chunk was corrupted on the way into the repo.
    """
    import struct
    import zlib

    names: list[str] = []
    with open(path, "rb") as fh:
        blob = fh.read()
    offset = len(PNG_SIGNATURE)
    while offset + 8 <= len(blob):
        (length,) = struct.unpack(">I", blob[offset : offset + 4])
        name = blob[offset + 4 : offset + 8]
        data = blob[offset + 8 : offset + 8 + length]
        if len(data) != length:
            raise ValueError(f"chunk {name!r} truncated at {len(data)}/{length}")
        crc_at = offset + 8 + length
        (stored_crc,) = struct.unpack(">I", blob[crc_at : crc_at + 4])
        if zlib.crc32(name + data) & 0xFFFFFFFF != stored_crc:
            raise ValueError(f"chunk {name!r} has a bad CRC")
        names.append(name.decode("ascii"))
        offset = crc_at + 4
        if name == b"IEND":
            break
    if not names or names[0] != "IHDR":
        raise ValueError(f"first chunk is {names[:1]}, expected IHDR")
    if names[-1] != "IEND":
        raise ValueError(f"last chunk is {names[-1]}, expected IEND (truncated?)")
    if "IDAT" not in names:
        raise ValueError("no IDAT chunk: the picture has no pixel data")
    return names


def main() -> None:
    source = os.path.join(HERE, "entry.png")
    validate(source)
    walk_chunks(source)
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(source, "/output/entry.png")


if __name__ == "__main__":
    main()
