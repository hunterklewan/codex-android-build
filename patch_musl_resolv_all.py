#!/usr/bin/env python3
"""Patch every "/etc/resolv.conf" reference in a static aarch64-musl binary to
the app's real path, handling multiple occurrences (upstream tool refuses >1).

usage: patch_musl_resolv_all.py <elf-path> [...]
"""
import os
import struct
import sys

OLD_STR = b"/etc/resolv.conf\x00"
NEW_STR = b"/data/data/com.ce.ide/files/etc/resolv.conf\x00"


def encode_adrp(rd, pc, target_va):
    diff_pages = ((target_va & ~0xFFF) - (pc & ~0xFFF)) >> 12
    if not -(1 << 20) <= diff_pages < (1 << 20):
        raise ValueError(f"ADRP page delta out of range: {diff_pages}")
    imm = diff_pages & ((1 << 21) - 1)
    return 0x90000000 | ((imm & 0x3) << 29) | (((imm >> 2) & 0x7FFFF) << 5) | (rd & 0x1F)


def encode_add_imm12_x(rd, rn, imm12):
    return 0x91000000 | ((imm12 & 0xFFF) << 10) | ((rn & 0x1F) << 5) | (rd & 0x1F)


def patch_elf(path):
    with open(path, "rb") as f:
        data = bytearray(f.read())

    if data[:4] != b"\x7fELF":
        raise RuntimeError(f"{path}: not an ELF file")
    e_phoff = struct.unpack_from("<Q", data, 0x20)[0]
    e_phentsize = struct.unpack_from("<H", data, 0x36)[0]
    e_phnum = struct.unpack_from("<H", data, 0x38)[0]

    pt_loads = []
    for i in range(e_phnum):
        ph_pos = e_phoff + i * e_phentsize
        p_type, p_flags, p_offset, p_vaddr, _pa, p_filesz, p_memsz, p_align = struct.unpack_from(
            "<IIQQQQQQ", data, ph_pos
        )
        if p_type == 1:
            pt_loads.append({"ph_pos": ph_pos, "flags": p_flags, "offset": p_offset,
                             "vaddr": p_vaddr, "filesz": p_filesz, "memsz": p_memsz})
    pt_loads.sort(key=lambda s: s["offset"])

    def off_to_va(foff):
        for s in pt_loads:
            if s["offset"] <= foff < s["offset"] + s["filesz"]:
                return s["vaddr"] + (foff - s["offset"])
        return None

    strs = []
    pos = data.find(OLD_STR)
    while pos != -1:
        va = off_to_va(pos)
        if va is not None:
            strs.append(va)
        pos = data.find(OLD_STR, pos + 1)
    if not strs:
        raise RuntimeError(f"{path}: {OLD_STR!r} not found")

    targets = {(va & ~0xFFF, va & 0xFFF) for va in strs}
    mv = memoryview(data)
    xrefs = {}
    for s in pt_loads:
        if not (s["flags"] & 0x1):
            continue
        start = s["offset"]
        end = start + (s["filesz"] & ~3)
        for ppos in range(start, end - 4, 4):
            insn = struct.unpack_from("<I", mv, ppos)[0]
            if (insn & 0x9F000000) != 0x90000000:
                continue
            pc = s["vaddr"] + (ppos - start)
            immlo = (insn >> 29) & 0x3
            immhi = (insn >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= 1 << 21
            page = (pc & ~0xFFF) + (imm << 12)
            rd = insn & 0x1F
            if rd == 31:
                continue
            for k in range(1, 5):
                if ppos + 4 * k >= end:
                    break
                i2 = struct.unpack_from("<I", mv, ppos + 4 * k)[0]
                if (i2 & 0xFFC00000) == 0x91000000:
                    rn = (i2 >> 5) & 0x1F
                    imm12 = (i2 >> 10) & 0xFFF
                    if rn == rd and (page, imm12) in targets:
                        xrefs[ppos] = (ppos, ppos + 4 * k, pc, rd, i2 & 0x1F)
                        break
                    if (i2 & 0x1F) == rd:
                        break
                elif (i2 & 0x1F) == rd and (
                    (i2 & 0x1F000000) in (0x10000000, 0x11000000, 0x12000000)
                    or (i2 & 0x0E000000) == 0x0A000000
                ):
                    break

    if not xrefs:
        raise RuntimeError(f"{path}: no ADRP+ADD xref found for {OLD_STR!r}")

    exec_seg = next(s for s in pt_loads if s["flags"] & 0x1)
    idx = pt_loads.index(exec_seg)
    next_seg = pt_loads[idx + 1] if idx + 1 < len(pt_loads) else None
    cave_off = (exec_seg["offset"] + exec_seg["filesz"] + 0x3F) & ~0x3F
    end_off = cave_off + len(NEW_STR)
    cave_va = exec_seg["vaddr"] + (cave_off - exec_seg["offset"])
    if next_seg is not None and end_off > next_seg["offset"]:
        raise RuntimeError(f"{path}: insufficient file gap for cave")
    if any(b != 0 for b in data[cave_off:end_off]):
        raise RuntimeError(f"{path}: cave region is not zero-filled")

    data[cave_off:end_off] = NEW_STR
    new_filesz = end_off - exec_seg["offset"]
    struct.pack_into("<QQ", data, exec_seg["ph_pos"] + 32, new_filesz,
                     max(exec_seg["memsz"], new_filesz))

    for adrp_off, add_off, adrp_pc, rd, add_rd in xrefs.values():
        struct.pack_into("<I", data, adrp_off, encode_adrp(rd, adrp_pc, cave_va))
        struct.pack_into("<I", data, add_off, encode_add_imm12_x(add_rd, rd, cave_va & 0xFFF))

    tmp = path + ".patched"
    with open(tmp, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o755)
    os.replace(tmp, path)
    print(f"[patch_all] {os.path.basename(path)}: {len(strs)} string(s), "
          f"{len(xrefs)} xref(s) -> cave_off={cave_off:#x}")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        patch_elf(p)
