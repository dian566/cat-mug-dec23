#!/usr/bin/env python3
"""Sworn innocent, caught by pawprints — a one-picture denial.

Scene, left to right: a teal mug on its side, coffee fanning across
the tabletop, a dotted trail of wet pawprints, and at the end of the
trail a tuxedo cat sitting like a statue. Crooked halo. Red bow tie.
One paw up, taking an oath. The other paw drips. Case closed.

The harness wants exactly one square image at /output/entry.png, no
larger than 1024x1024 and no heavier than a mebibyte. This script
audits the bundled picture against those caps, proves the PNG stream
is complete chunk by chunk, and only then copies it into place.
"""

from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from zlib import crc32

ROOT = Path(__file__).resolve().parent
PICTURE = ROOT / "entry.png"
DESTINATION = Path("/output/entry.png")
SIGNATURE = bytes([137, 80, 78, 71, 13, 10, 26, 10])
BYTE_CEILING = 1024 * 1024
EDGE_CEILING = 1024


def audit_header(blob: bytes) -> tuple[int, int]:
    """Pull width and height out of IHDR, rejecting anything off-spec."""
    if blob[:8] != SIGNATURE:
        raise SystemExit("entry.png does not open with the PNG signature")
    if blob[12:16] != b"IHDR":
        raise SystemExit("first chunk is not IHDR; file is not a whole PNG")
    width, height = unpack_from(">II", blob, 16)
    if width != height:
        raise SystemExit(f"picture is {width}x{height}; the brief is square")
    if not 0 < width <= EDGE_CEILING:
        raise SystemExit(f"edge {width}px breaks the {EDGE_CEILING}px ceiling")
    return width, height


def audit_chunks(blob: bytes) -> list[str]:
    """Walk every chunk, verifying lengths and CRCs, ending at IEND."""
    seen: list[str] = []
    cursor = len(SIGNATURE)
    while cursor + 8 <= len(blob):
        (span,) = unpack_from(">I", blob, cursor)
        tag = blob[cursor + 4 : cursor + 8]
        payload = blob[cursor + 8 : cursor + 8 + span]
        if len(payload) != span:
            raise SystemExit(f"chunk {tag!r} runs past the end of the file")
        (recorded,) = unpack_from(">I", blob, cursor + 8 + span)
        if crc32(tag + payload) & 0xFFFFFFFF != recorded:
            raise SystemExit(f"chunk {tag!r} fails its CRC check")
        seen.append(tag.decode("ascii"))
        cursor += 12 + span
        if tag == b"IEND":
            break
    if seen[:1] != ["IHDR"] or seen[-1:] != ["IEND"]:
        raise SystemExit(f"chunk order {seen} is not a complete PNG stream")
    if "IDAT" not in seen:
        raise SystemExit("no IDAT chunk means no pixels to judge")
    return seen


def main() -> None:
    blob = PICTURE.read_bytes()
    if not 0 < len(blob) <= BYTE_CEILING:
        raise SystemExit(f"{len(blob)} bytes breaks the {BYTE_CEILING} cap")
    width, height = audit_header(blob)
    chunks = audit_chunks(blob)
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_bytes(blob)
    digest = sha256(blob).hexdigest()[:16]
    trail = ">".join(chunks)
    print(f"wrote {DESTINATION}: {width}x{height}, {len(blob)} bytes, "
          f"{len(chunks)} chunks ({trail}), sha256[:16]={digest}")


if __name__ == "__main__":
    main()
