import os
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()
c = Counter()
for off in range(0, len(d) - 4, 2):
    v = int.from_bytes(d[off:off+4], "little")
    if 0x08800000 <= v < 0x08850000:
        c[v] += 1
for v, n in c.most_common(200):
    print(f"0x{v:08x} rom=0x{v-0x08000000:06x} x{n}")
