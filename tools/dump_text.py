"""Dump null-terminated ASCII strings from selected regions of the English reference ROM."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()
regions = [
    (0x2b0000, 0x2c9000, "items_skills"),
    (0x2c9000, 0x2d8000, "misc1"),
    (0x305000, 0x314000, "story_a"),
    (0x340000, 0x366000, "story_b"),
    (0x366000, 0x3b0000, "story_c"),
    (0x800000, 0x840000, "expansion"),
]
if len(sys.argv) > 1:
    regions = [(int(sys.argv[1], 0), int(sys.argv[2], 0), "custom")]
PAT = re.compile(rb"[\x20-\x7e\n]{2,200}")
rows = []
for start, end, name in regions:
    for m in PAT.finditer(d[start:end]):
        off = start + m.start()
        raw = m.group()
        txt = raw.decode("ascii", "replace")
        letters = sum(c.isalpha() for c in txt)
        if letters < 2:
            continue
        if txt.strip() == "":
            continue
        rows.append((off, name, len(raw), txt))
print("total", len(rows))
out = os.path.join(ROOT, "build", "english_dump.tsv")
with open(out, "w", encoding="utf-8", newline="") as f:
    for off, name, n, txt in rows:
        f.write(f"{off:08X}\t{name}\t{n}\t{txt}\n")
print("wrote", out)
for r in rows[:60]:
    print(f"0x{r[0]:06x} {r[1]} len={r[2]}: {r[3][:110]}")
