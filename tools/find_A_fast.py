"""Fast search for the on-screen 'A' tile pattern (all horizontal shifts)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base_mask = bytes([
    0b00010000,  # ...#....
    0b00101000,  # ..#.#...
    0b00101000,
    0b01000100,  # .#...#..
    0b01000100,
    0b01111000,  # .#####..
    0b10000010,  # #.....#.
    0b10000010,
])


def bits(v):
    return [(v >> (7 - i)) & 1 for i in range(8)]


def tiles(rows):
    out = []
    for v in rows:
        r = bits(v)
        out.append(r[0] | (r[1] << 4))
        out.append(r[2] | (r[3] << 4))
        out.append(r[4] | (r[5] << 4))
        out.append(r[6] | (r[7] << 4))
    return bytes(out)


patterns = []
for shift in range(8):
    sm = bytearray(8)
    for y in range(8):
        v = base_mask[y]
        sm[y] = (v << shift) & 0xFF
    patterns.append((shift, tiles(sm)))

for romname in ("build/english-reference.gba", "roms/base/Tales of the World - Narikiri Dungeon 2 (Japan).gba"):
    d = open(os.path.join(ROOT, romname), "rb").read()
    print("===", romname)
    for shift, pat in patterns:
        pos = 0
        hits = []
        while True:
            pos = d.find(pat, pos)
            if pos < 0:
                break
            hits.append(pos)
            pos += 2
        if hits:
            print("shift", shift, "hits", [hex(h) for h in hits[:30]])
