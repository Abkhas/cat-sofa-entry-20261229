# SPDX-License-Identifier: MIT
"""Write the entry image for 'The Cat Who Definitely Didn't Touch the Sofa'.

The picture: a ginger tabby sits primly beside a shredded teal sofa,
paws together, eyes wide with innocence -- while its giant shadow on
the wall rears up with a raised clawed paw over the wreckage. The
image was made with an image model from a prompt written for this
entry, as the bounty rules explicitly allow, and is stored beside
this program as entry-image.jpg. This program copies it to
/output/entry.png (the gate accepts a whole PNG or JPEG there).
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry-image.jpg")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")
MAX_BYTES = 1_048_576  # 1 MiB gate cap
MAX_SIDE = 1024  # neither dimension may exceed 1024 pixels


def jpeg_dimensions(data):
    """Return (width, height) parsed from a JPEG's start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry image is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0 / SOF1 / SOF2
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + length
    raise ValueError("no start-of-frame marker found in JPEG")


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry image is {len(data)} bytes, over the 1 MiB cap")
    width, height = jpeg_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry image is {width}x{height}, over 1024x1024")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("entry image is truncated: missing JPEG end marker")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    with open(OUTPUT, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("output copy differs from the stored entry image")
    print(f"wrote {OUTPUT}: {width}x{height} JPEG, {len(data)} bytes, verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
