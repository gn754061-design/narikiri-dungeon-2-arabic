import os
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "build", "arabic-engine.gba")
d = open(p, "rb").read()
base = 0x80C000
for c in [int(x, 0) for x in sys.argv[1:]]:
    raw = d[base + (c - 0x10) * 32: base + (c - 0x10) * 32 + 32]
    print(f"code {c:#x}")
    for y in range(8):
        print("".join("#" if ((raw[y*4+x//2] >> (0 if x%2==0 else 4)) & 0xF) else "." for x in range(8)))
