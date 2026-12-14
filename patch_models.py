#!/usr/bin/env python3
"""Patch model ids inside the bundled OpenAI extension.js (6.1 -> 6.3).

usage: patch_models.py <repo-src-dir>
"""
import os
import re
import sys

MAP = {
    "gpt-6.1-sol": "gpt-6.3-sol",
    "gpt-6.1-terra": "gpt-6.3-terra",
}


def main():
    src = sys.argv[1]
    path = os.path.join(src, "core/host/extension.js")
    if not os.path.isfile(path):
        print("ERROR: extension.js not found:", path)
        sys.exit(1)
    with open(path, "r", encoding="utf-8", errors="surrogateescape") as f:
        text = f.read()
    total = 0
    for old, new in MAP.items():
        n = text.count(old)
        if n:
            text = text.replace(old, new)
            total += n
            print(f"  {old} -> {new}  ({n})")
    if not total:
        print("nothing to patch (ids already newer?)")
        return
    with open(path, "w", encoding="utf-8", errors="surrogateescape") as f:
        f.write(text)
    print(f"patched {total} occurrences")


if __name__ == "__main__":
    main()
