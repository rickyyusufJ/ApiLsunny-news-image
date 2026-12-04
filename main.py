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

Before copying, the source is checked: it must be non-empty and start
with the PNG magic bytes, otherwise the program fails loudly instead
of shipping a corrupt image. The copy is atomic: the image is written
to a temporary file in the destination directory, its size is verified
against the source, and only then is it moved into place with
os.replace(), so the grader never sees a half-written file.
"""

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def output_path() -> Path:
    """Where the graded image must land."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(out_dir) / "entry.png"


def check_source() -> int | None:
    """Return the source size if entry.png looks like a real PNG.

    Returns None after printing an error when the file is missing,
    empty, or does not start with the PNG magic bytes.
    """
    if not SOURCE.is_file():
        print(f"entry.png not found next to {__file__}", file=sys.stderr)
        return None
    size = SOURCE.stat().st_size
    if size == 0:
        print("entry.png is empty; refusing to copy a corrupt image", file=sys.stderr)
        return None
    with SOURCE.open("rb") as f:
        magic = f.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        print(
            "entry.png does not start with the PNG magic bytes; "
            "refusing to copy a corrupt image",
            file=sys.stderr,
        )
        return None
    return size


def main() -> int:
    size = check_source()
    if size is None:
        return 1

    dest = output_path()
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Copy atomically: write beside the destination first, verify the
    # byte count, then replace entry.png in one step.
    tmp = dest.with_name(dest.name + ".tmp")
    try:
        shutil.copyfile(SOURCE, tmp)
        copied = tmp.stat().st_size
        if copied != size:
            print(
                f"copy incomplete: wrote {copied} of {size} bytes",
                file=sys.stderr,
            )
            tmp.unlink(missing_ok=True)
            return 1
        os.replace(tmp, dest)
    except OSError as exc:
        tmp.unlink(missing_ok=True)
        print(f"failed to write {dest}: {exc}", file=sys.stderr)
        return 1

    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
