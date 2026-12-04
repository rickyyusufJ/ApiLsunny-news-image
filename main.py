#!/usr/bin/env python3
"""Entry program for the make.fun contest news-image-20261204.

"Sum up 4 December's world news in one image."

The poster artwork is rendered in advance and shipped in this
repository as entry.png. This program simply copies that image to
the path the grader reads, /output/entry.png (or to the directory
named by MAKEFUN_OUTPUT_DIR when that is set, which the kit uses
for local runs).

Standard library only, no network, deterministic: the bytes written
are exactly the bytes of entry.png in this repository.
"""

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"


def output_path() -> Path:
    """Where the graded image must land."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(out_dir) / "entry.png"


def main() -> int:
    if not SOURCE.is_file():
        print(f"entry.png not found next to {__file__}", file=sys.stderr)
        return 1

    dest = output_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
