#!/usr/bin/env python3
"""Copy the bundled news image to /output/entry.png.

Reads image.png.b64 next to this file (base64 of the 1024x1024
newspaper-style image summing up 27 November 2026's world news in six
stories), decodes it, validates that it is a real PNG whose IHDR width
and height are each at most 1024 px, then writes the exact same bytes
to /output/entry.png. Standard library only.
"""

import base64
import os
import struct

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_SIDE = 1024


def read_png(path):
    with open(path, "r", encoding="ascii") as f:
        data = base64.b64decode(f.read())
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: bad signature")
    if len(data) < 33:
        raise ValueError("not a PNG file: too short for an IHDR chunk")
    # IHDR chunk: length (4 bytes) + type "IHDR" (4 bytes) + data (13 bytes).
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    ihdr_type = data[12:16]
    if ihdr_type != b"IHDR" or ihdr_len != 13:
        raise ValueError("not a PNG file: missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return data, width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "image.png.b64")
    data, width, height = read_png(src)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(
            f"image too large: {width}x{height}, max {MAX_SIDE}x{MAX_SIDE}"
        )
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)
    print(f"wrote /output/entry.png ({width}x{height}, {len(data)} bytes)")


if __name__ == "__main__":
    main()
