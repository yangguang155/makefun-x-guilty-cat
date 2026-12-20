#!/usr/bin/env python3
"""Ship the guilty-cat picture to the judge's output path.

The artwork lives beside this file as entry.png. Running the
program checks the PNG header really says 1024 by 1024, then
copies the bytes unchanged into the output folder, honouring
MAKEFUN_OUTPUT_DIR when the sandbox sets it and otherwise
writing to /output, with the working directory as a last resort
when /output is not writable. Nothing here touches the network
and only the standard library is used.
"""

import os
import shutil
import struct
import sys

SIGNATURE = bytes([137, 80, 78, 71, 13, 10, 26, 10])
WANTED = (1024, 1024)
CEILING = 1048576


def verify(path):
    with open(path, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24 or head[:8] != SIGNATURE:
        raise SystemExit("entry.png is not a PNG file")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != WANTED:
        raise SystemExit(f"entry.png is {width}x{height}, want 1024x1024")


def destination():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        folder = os.getcwd()
    return os.path.join(folder, "entry.png")


def run():
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    verify(source)
    target = destination()
    if os.path.abspath(source) != os.path.abspath(target):
        shutil.copyfile(source, target)
    size = os.path.getsize(target)
    if size > CEILING:
        print(f"entry.png weighs {size} bytes, over the 1 MiB ceiling", file=sys.stderr)
        return 1
    print(f"entry.png delivered to {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(run())
