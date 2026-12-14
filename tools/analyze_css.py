#!/usr/bin/env python3
"""Extract the app's CSS, print design tokens/class map, and save the top CSS files."""
import collections
import gzip
import json
import os
import re
import sys
import zlib

try:
    import brotli
except Exception:
    brotli = None

SRC = sys.argv[1] if len(sys.argv) > 1 else "src"
OUT = sys.argv[2] if len(sys.argv) > 2 else "cssout"
PAK = "/tmp/wv.pak"


def decode(b):
    for fn in (zlib.decompress, lambda x: zlib.decompress(x, -15), gzip.decompress):
        try:
            return fn(b)
        except Exception:
            pass
    if brotli:
        try:
            return brotli.decompress(b)
        except Exception:
            pass
    return None


def main():
    idx = json.load(open(os.path.join(SRC, "core/host/webview-index.json"), encoding="utf-8"))
    pak = open(PAK, "rb").read()
    os.makedirs(OUT, exist_ok=True)

    files = []
    for path, meta in idx.items():
        off, size, flag, mime = meta[0], meta[1], meta[2], meta[3]
        if mime and "text/css" in mime and size < 3_000_000:
            blob = pak[off:off + size]
            data = decode(blob) if flag else blob
            if data:
                files.append((path, data.decode("utf-8", "replace")))
    files.sort(key=lambda t: -len(t[1]))
    print(f"css files: {len(files)} sizes: {[len(t) for t in files[:5]]}", flush=True)

    for path, text in files[:3]:
        name = path.replace("/", "__")
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(text)
    print("saved:", [p for p, _ in files[:3]], flush=True)

    css = "\n".join(t for _, t in files[:3])

    vars_ = collections.OrderedDict()
    for m in re.finditer(r"--([a-z0-9-]{2,40})\s*:\s*([^;{}]{1,120});", css):
        vars_.setdefault(m.group(1), collections.Counter())[m.group(2).strip()] += 1
    print(f"\n=== tokens: {len(vars_)} ===", flush=True)
    for k, vals in vars_.items():
        v, n = vals.most_common(1)[0]
        print(f"--{k}: {v}", flush=True)

    print("\n=== classes ===", flush=True)
    cls = collections.Counter(
        re.findall(r"\.((?:chat|composer|sidebar|message|thread|panel|btn|input|code|tool|diff|header|footer|tab|menu|dialog|markdown|prompt|session|title|card|list|row|icon)[\w-]{1,32})", css)
    )
    for k, n in cls.most_common(70):
        print(f".{k} x{n}", flush=True)

    cols = collections.Counter(re.findall(r"#(?:[0-9a-fA-F]{3,8})\b", css))
    print("\n=== colors ===", flush=True)
    for k, n in cols.most_common(30):
        print(f"{k} x{n}", flush=True)


if __name__ == "__main__":
    main()
