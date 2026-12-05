#!/usr/bin/env python3
"""Entry for make.fun's "Sum up 4 December's world news in one image".

The picture: "The World in One Day — Friday, 4 December 2026", an
editorial newspaper-style poster with six illustrated panels:

1. RUSSIA — a blast at the Sarov federal nuclear centre kills five
   staff; officials say radiation levels are normal.
2. SAUDI ARABIA — a Houthi strike hits a military base, killing
   Syria's navy commander and three other Syrian officers.
3. STRAIT OF HORMUZ — the US strikes Iranian sea drones suspected of
   laying mines near the strait as tanker-blast reports circulate.
4. CUBA — a Canadian pilot drops leaflets over Havana calling for
   free elections; Cuba protests.
5. INDONESIA — the death toll in Papua's unrest rises to 62.
6. PHILIPPINES — Vice President Sara Duterte testifies at her
   impeachment trial over unexplained-wealth charges.

The finished poster ships inside this repository as ``news.png``
(1024x1024, under the competition's 1 MiB / 1024x1024 gate). This
program is the delivery agent: when the grader runs it, it copies
that picture to ``/output/entry.png``, the single image the judge
compares against the other entries. It uses only the Python standard
library and reads nothing outside this repository, so both runs write
exactly the same bytes.
"""

from __future__ import annotations

import os
import shutil
import struct
import sys

# The picture lives beside this file in the repository.
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_IMAGE = os.path.join(HERE, "news.png")

# Where the grader expects the finished entry.
OUTPUT_DIR = "/output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "entry.png")

# Fallback if /output cannot be created (e.g. a local dry run by hand):
# write ./output/entry.png next to the repository instead of failing.
FALLBACK_DIR = os.path.join(HERE, "output")
FALLBACK_FILE = os.path.join(FALLBACK_DIR, "entry.png")


def deliver(source: str, destination_dir: str, destination: str) -> str:
    """Copy the entry picture to the destination, creating the folder."""
    os.makedirs(destination_dir, exist_ok=True)
    shutil.copyfile(source, destination)
    return destination


def describe_png(path: str) -> str:
    """Describe a PNG by reading its header (stdlib only, no PIL needed).

    A PNG starts with an 8-byte signature, then the IHDR chunk whose data
    begins with the width and height as big-endian uint32s. Anything else
    is reported plainly so a bad delivery is visible in the run log.
    """
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return "not a PNG file"
    width, height = struct.unpack(">II", head[16:24])
    return f"PNG {width}x{height}"


def main() -> int:
    if not os.path.isfile(SOURCE_IMAGE):
        print(f"error: entry picture not found: {SOURCE_IMAGE}", file=sys.stderr)
        return 1

    try:
        written = deliver(SOURCE_IMAGE, OUTPUT_DIR, OUTPUT_FILE)
    except OSError as exc:
        print(f"warning: cannot write {OUTPUT_FILE} ({exc}); using fallback")
        written = deliver(SOURCE_IMAGE, FALLBACK_DIR, FALLBACK_FILE)

    size = os.path.getsize(written)
    print(f"entry picture written to {written} ({describe_png(written)}, {size} bytes)")
    if size > 1_048_576:
        # The gate refuses images over 1 MiB; say so loudly in the log.
        print("warning: the written picture is over the 1 MiB gate", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
