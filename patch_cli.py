#!/usr/bin/env python3
"""Replace the bundled codex CLI (codex.elf + codex-code-mode-host) inside
core/codex-core.tar.gz with the binaries from the @openai/codex npm package.

usage: patch_cli.py <repo-src-dir> <version>   e.g. patch_cli.py src 0.177.4
"""
import glob
import hashlib
import io
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request

NPM = "https://registry.npmjs.org/@openai/codex/-/codex-{ver}-linux-arm64.tgz"
PREFIX = "package/vendor/aarch64-unknown-linux-musl/bin/"


def die(msg):
    print("ERROR:", msg)
    sys.exit(1)


def reassemble(path):
    if os.path.isfile(path):
        return path
    parts = sorted(glob.glob(path + ".part-*"))
    if not parts:
        die("archive missing and no parts: " + path)
    print(f"reassembling {os.path.basename(path)} from {len(parts)} parts")
    tmp = path + ".tmp"
    with open(tmp, "wb") as out:
        for p in parts:
            with open(p, "rb") as f:
                shutil.copyfileobj(f, out)
    os.replace(tmp, path)
    return path


def fetch(ver, dest):
    url = NPM.format(ver=ver)
    print("download", url)
    with urllib.request.urlopen(url, timeout=600) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return dest


def main():
    src, ver = sys.argv[1], sys.argv[2]
    core = os.path.join(src, "core")
    tgz = reassemble(os.path.join(core, "codex-core.tar.gz"))

    tmp = "/tmp/codex-cli.tgz"
    fetch(ver, tmp)

    wanted = {}
    with tarfile.open(tmp, "r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            if m.name in (PREFIX + "codex", PREFIX + "codex-code-mode-host"):
                wanted[os.path.basename(m.name)] = tf.extractfile(m).read()
    for need in ("codex", "codex-code-mode-host"):
        if need not in wanted:
            die(f"{need} not found inside npm package {ver}")
        print(f"  new {need}: {len(wanted[need])} bytes")

    # Android has no /etc/resolv.conf -> apply the repo's musl DNS path patch
    tmpbin = "/tmp/codex.elf"
    with open(tmpbin, "wb") as f:
        f.write(wanted["codex"])
    os.chmod(tmpbin, 0o755)
    tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_musl_resolv_all.py")
    subprocess.run([sys.executable, tool, tmpbin], check=True)
    with open(tmpbin, "rb") as f:
        wanted["codex"] = f.read()
    print(f"  resolv-patched codex: {len(wanted['codex'])} bytes")

    # codex-code-mode-host ships the same static-musl resolver
    hostbin = "/tmp/codex-code-mode-host"
    with open(hostbin, "wb") as f:
        f.write(wanted["codex-code-mode-host"])
    os.chmod(hostbin, 0o755)
    subprocess.run([sys.executable, tool, hostbin], check=True)
    with open(hostbin, "rb") as f:
        wanted["codex-code-mode-host"] = f.read()
    print(f"  resolv-patched host: {len(wanted['codex-code-mode-host'])} bytes")

    out = os.path.join(core, "codex-core.tar.gz.new")
    replaced = []
    with tarfile.open(tgz, "r:gz") as tf, tarfile.open(out, "w:gz") as of:
        for m in tf.getmembers():
            data = tf.extractfile(m).read() if m.isfile() else None
            base = os.path.basename(m.name)
            if base in ("codex", "codex.elf"):
                data = wanted["codex"]
                m.mode = 0o755
                replaced.append(m.name)
            elif base == "codex-code-mode-host":
                data = wanted["codex-code-mode-host"]
                m.mode = 0o755
                replaced.append(m.name)
            if data is not None:
                m.size = len(data)
                of.addfile(m, io.BytesIO(data))
            else:
                of.addfile(m)

    if not replaced:
        os.remove(out)
        die("no codex/codex.elf/codex-code-mode-host member found in archive")

    os.replace(out, tgz)
    print("replaced members:", ", ".join(replaced))

    h = hashlib.sha256()
    with open(tgz, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    sha = h.hexdigest()
    with open(os.path.join(core, "codex-core.tar.gz.sha256"), "w") as f:
        f.write(f"{sha}  codex-core.tar.gz\n")
    print("new sha256:", sha)


if __name__ == "__main__":
    main()
