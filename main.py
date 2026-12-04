#!/usr/bin/env python3
"""Copy entry.txt to $MAKEFUN_OUTPUT_DIR/entry.txt.

Reads the single-sentence late excuse from entry.txt next to this script,
refuses anything over 1 MiB or anything that is not plain UTF-8 text, writes
the copy, and verifies the copy is byte-identical before reporting success.
Standard library only; no network access.
"""

import hashlib
import os
import sys

MAX_BYTES = 1 * 1024 * 1024
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        return fail("MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isfile(SOURCE):
        return fail("entry.txt not found next to main.py")
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        return fail("entry.txt is %d bytes, over the 1 MiB limit" % size)
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return fail("entry.txt is not valid UTF-8 plain text")
    if "\x00" in text:
        return fail("entry.txt contains NUL bytes, so it is not plain text")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.txt")
    with open(dest, "wb") as handle:
        handle.write(data)
    if sha256_of(SOURCE) != sha256_of(dest):
        return fail("copied file is not byte-identical to entry.txt")
    print("wrote %s (%d bytes, sha256 %s)" % (dest, size, sha256_of(dest)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
