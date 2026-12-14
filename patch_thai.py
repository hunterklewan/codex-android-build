#!/usr/bin/env python3
"""Append Thai-output / Thai-thinking rules to the seeded AGENTS.md files.

usage: patch_thai.py <repo-src-dir>
"""
import os
import sys

MARK = "## ภาษาไทย (Thai output & thinking)"

BLOCK = f"""
{MARK}

- **ตอบเป็นภาษาไทยเสมอ** — คำอธิบาย, สรุป, แผนงาน, และข้อความคุยกับผู้ใช้ ให้เขียนเป็นภาษาไทย
  เว้นแต่ผู้ใช้ขอภาษาอื่น หรือเป็นโค้ด/คำสั่ง/ชื่อไฟล์/ชื่อแพ็กเกจ (คงต้นฉบับไว้)
- **โหมดคิด (thinking / reasoning summary) ให้เป็นภาษาไทย** — เมื่อแสดงความคิดก่อนลงมือ
  ให้เรียบเรียงเป็นภาษาไทยว่า: จะทำอะไร, ทำไมต้องทำ, เลือกวิธีไหนเพราะอะไร, เสี่ยงตรงไหน, และจะตรวจสอบผลอย่างไร
- **สรุปงานท้ายเทิร์นเป็นภาษาไทยสั้น ๆ** — ทำอะไรไปแล้ว, ผลที่ตรวจได้จริง, ยังไม่ได้ทำอะไร
- ถ้าต้องอ้างข้อความจาก log/error ให้ยกมาตรง ๆ ตามต้นฉบับ แล้วอธิบายเป็นภาษาไทยต่อท้าย
"""


def patch(path):
    if not os.path.isfile(path):
        print("  skip (missing):", path)
        return 0
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    if MARK in text:
        print("  already patched:", os.path.relpath(path))
        return 0
    if not text.endswith("\n"):
        text += "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + BLOCK)
    print("  patched:", os.path.relpath(path))
    return 1


def main():
    src = sys.argv[1]
    n = 0
    for rel in ("core/seed/AGENTS.md", "config/AGENTS.md"):
        n += patch(os.path.join(src, rel))
    if not n:
        print("nothing patched")
    else:
        print(f"thai rules added to {n} file(s)")


if __name__ == "__main__":
    main()
