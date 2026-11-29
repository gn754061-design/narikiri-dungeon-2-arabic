"""Find all ROM locations containing copies of the ASCII font (tile 'A' pattern)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()

# 'A' tile in the VWF font at 0x80c000, index code-0x10
tile = d[0x80C000 + (0x41 - 0x10) * 32: 0x80C000 + (0x41 - 0x10) * 32 + 32]
print("pattern", tile.hex())

# search exact
pos = 0
exact = []
while True:
    pos = d.find(tile, pos)
    if pos < 0:
        break
    exact.append(pos)
    pos += 1
print("exact copies:", [hex(x) for x in exact])

# search mask-insensitive: compare nibble nonzero pattern
def mask32(b):
    return bytes(1 if x else 0 for x in b)

target = mask32(tile)
hits = []
for off in range(0, len(d) - 32, 2):
    seg = d[off:off + 32]
    if mask32(seg) == target:
        hits.append(off)
print("mask copies:", len(hits))
for h in hits[:80]:
    print(hex(h))
