"""List literal words in code region pointing into the expansion area."""
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()
start, end = 0x0a0000, 0x0d0000
c = Counter()
for off in range(start, end, 2):
    v = int.from_bytes(d[off:off+4], "little")
    if 0x08800000 <= v < 0x08840000:
        c[v] += 1
for v, n in c.most_common(120):
    print(f"0x{v:08x} (rom 0x{v-0x08000000:06x}) x{n}")
