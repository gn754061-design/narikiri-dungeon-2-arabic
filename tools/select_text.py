"""Select high-quality English strings for Arabic translation."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(ROOT, "build", "english_dump.tsv")
rows = []
for line in open(src, encoding="utf-8"):
    parts = line.rstrip("\n").split("\t", 3)
    if len(parts) != 4:
        continue
    off, name, n, txt = parts
    try:
        n = int(n)
    except ValueError:
        continue
    txt = txt.replace("\\n", "\n")
    if n < 8 or n > 180:
        continue
    if "\n" in txt:
        continue
    words = re.findall(r"[A-Za-z]+", txt)
    if len(words) < 2:
        continue
    # require mostly ASCII letters/spaces/punctuation
    if not re.fullmatch(r"[A-Za-z0-9 '.,!?\-:/()%&+~}{=<>]+", txt):
        continue
    rows.append((off, name, n, txt))
print("selected", len(rows))
out = os.path.join(ROOT, "build", "selected_en.tsv")
with open(out, "w", encoding="utf-8", newline="") as f:
    for off, name, n, txt in rows:
        f.write(f"{off}\t{name}\t{n}\t{txt}\n")
print("wrote", out)
from collections import Counter
print(Counter(r[1] for r in rows))
