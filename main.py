"""Hamster vs. Croissant: The Wordless Rescue.

Writes one wordless comedy image to /output/entry.png: a tiny hamster in a
red bandana strains in a twine harness to drag a croissant many times its
size across a cozy, sunlit kitchen counter, leaving a trail of crumbs.
No speech, captions or lettering appear anywhere in the picture.
"""

import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.jpg"
OUTPUT = Path("/output/entry.png")
MAX_BYTES = 1_048_576


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg does not start with a JPEG signature")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("entry.jpg has a malformed JPEG marker")
        marker = data[pos + 1]
        length = int.from_bytes(data[pos + 2 : pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            return width, height
        pos += 2 + length
    raise ValueError("entry.jpg has no JPEG frame header")


def check_gate(data: bytes) -> None:
    """Enforce the whole gate: complete JPEG, 1024x1024, at most 1 MiB."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB gate")
    if not data.endswith(b"\xff\xd9"):
        raise ValueError("image is truncated: no JPEG end-of-image marker")
    size = jpeg_size(data)
    if size != (1024, 1024):
        raise ValueError(f"image is {size}, expected (1024, 1024)")


def main() -> None:
    data = PICTURE.read_bytes()
    check_gate(data)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    # Stage beside the destination, then rename, so the graded file is
    # never a half-written image if the run is interrupted mid-copy.
    staging = OUTPUT.with_name("entry.png.staging")
    shutil.copyfile(PICTURE, staging)
    staging.replace(OUTPUT)
    written = OUTPUT.read_bytes()
    if written != data or jpeg_size(written) != (1024, 1024):
        raise ValueError("written /output/entry.png does not match the source")


if __name__ == "__main__":
    main()
