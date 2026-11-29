"""Find ARM literal-pool references to a ROM address."""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()
target = int(sys.argv[1], 0)
pat = struct.pack("<I", (target + 0x08000000) & 0xFFFFFFFF)
print("pattern", pat.hex())
i = 0
hits = []
while True:
    i = d.find(pat, i)
    if i < 0:
        break
    hits.append(i)
    i += 1
print("hits", len(hits))
for h in hits[:100]:
    print(f"0x{h:06x}")
