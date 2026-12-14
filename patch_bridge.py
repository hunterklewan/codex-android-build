#!/usr/bin/env python3
"""Teach the Codex app's agent to run Godot through the Termux bridge, and to keep
the workspace free of junk files.

usage: patch_bridge.py <repo-src-dir>
"""
import os
import sys

MARK = "## Godot & QA ผ่าน Termux bridge (ห้ามสร้างไฟล์ขยะ)"

BLOCK = f"""
{MARK}

- ในแอปนี้ **รัน Godot เองไม่ได้** (Android ห้าม exec ใน app data, `/storage` เป็น noexec)
  ห้ามพยายามติดตั้ง/คัดลอกไบนารี Godot ลงในเครื่องนี้
- ให้เรียก Godot ผ่าน bridge ที่รันอยู่ใน Termux (loopback เดียวกัน):

```bash
curl -s http://127.0.0.1:8798/health
curl -s -X POST http://127.0.0.1:8798/godot -H 'Content-Type: application/json' \\
  -d '{{"args":["--headless","--path","/storage/emulated/0/xshotportgodot4/xshot","--quit"],"timeout":180}}'
curl -s -X POST http://127.0.0.1:8798/shell -H 'Content-Type: application/json' \\
  -d '{{"cmd":"grep -rn TODO xshot/scripts | head"}}'
```

- ถ้า `/health` ไม่ตอบ ให้แจ้งผู้ใช้ครั้งเดียวว่า: เปิด Termux แล้วรัน `godot-bridge ensure`
  (ห้ามพยายามสตาร์ทเองด้วยวิธีอื่น)
- `/shell` อนุญาตเฉพาะ: `ls cat grep find sed head tail wc python3 git du df uname date`
  ถ้าต้องใช้คำสั่งอื่นให้ขอผู้ใช้รันใน Termux

### กฎเรื่องไฟล์ขยะ (บังคับ)
- ห้ามสร้างไฟล์ชั่วคราวใน `/storage/emulated/0` — ถ้าจำเป็นให้ใช้ `$TMPDIR` หรือ `/data/local/tmp`
- หลังจบงาน ให้ลบ temp ของตัวเองทันที: `tmp_*`, `_qa_*`, `qa_*`, `*.log`, `*.tmp`, `*.bak` ที่สร้างเอง
- ห้ามลบ/แก้ `.godot/` ของโปรเจกต์ (เป็นแคช import ที่ต้องใช้) และห้ามลบไฟล์ที่ผู้ใช้สร้าง
- ถ้าต้องรัน import/เทสต์ ให้รัน **serially** ทีละคำสั่ง แล้วสรุปผลสั้น ๆ ไม่ต้องเก็บ log ไว้ในโปรเจกต์
"""


def main():
    src = sys.argv[1]
    n = 0
    for rel in ("core/seed/AGENTS.md", "config/AGENTS.md"):
        p = os.path.join(src, rel)
        if not os.path.isfile(p):
            print("  skip:", rel)
            continue
        text = open(p, encoding="utf-8").read()
        if MARK in text:
            print("  already:", rel)
            continue
        if not text.endswith("\n"):
            text += "\n"
        open(p, "w", encoding="utf-8").write(text + BLOCK)
        n += 1
        print("  patched:", rel)
    print(f"bridge+junk rules added to {n} file(s)")


if __name__ == "__main__":
    main()
