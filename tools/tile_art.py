import os
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()
base = int(sys.argv[1], 0)
for idx in [int(x, 0) for x in sys.argv[2:]]:
    raw = d[base + idx * 32: base + idx * 32 + 32]
    print(f"tile {idx} (0x{idx:x})")
    for y in range(8):
        print("".join("#" if ((raw[y*4+x//2] >> (0 if x%2==0 else 4)) & 0xF) else "." for x in range(8)))
