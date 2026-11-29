"""Search ROM for an on-screen glyph bitmap (4bpp tile mask)."""
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(ROOT, "screenshots", "nav_a4.png")).convert("L")
x0 = int(sys.argv[1], 0) if len(sys.argv) > 1 else 12
y0 = int(sys.argv[2], 0) if len(sys.argv) > 2 else 148
rows8 = []
for y in range(y0, y0 + 8):
    rows8.append([1 if im.getpixel((2 * (x0 + x), 2 * y)) < 100 else 0 for x in range(8)])
print("target:")
for r in rows8:
    print("".join("#" if v else "." for v in r))


def nibbles(rows):
    out = bytearray()
    for r in rows:
        for x in range(0, 8, 2):
            out.append(r[x] | (r[x + 1] << 4))
    return bytes(out)


def mask_of(raw):
    return bytes(1 if ((raw[y * 4 + x // 2] >> (0 if x % 2 == 0 else 4)) & 0xF) else 0
                 for y in range(8) for x in range(8))


tmask = bytes(v for r in rows8 for v in r)
for romname in ("build/english-reference.gba", "roms/base/Tales of the World - Narikiri Dungeon 2 (Japan).gba"):
    d = open(os.path.join(ROOT, romname), "rb").read()
    print("===", romname)
    for shift in range(8):
        pat_rows = [[0] * 8 for _ in range(8)]
        for y in range(8):
            for x in range(8 - shift):
                pat_rows[y][x + shift] = rows8[y][x]
        pat = nibbles(pat_rows)
        pat1 = bytes(sum(r[x] << (7 - x) for x in range(8)) for r in pat_rows)
        pat2 = bytes()
        for r in pat_rows:
            pat2 += bytes([sum(r[x] << (6 - x) for x in range(0, 4)),
                           sum(r[x] << (6 - (x - 4)) for x in range(4, 8))])
        for label, p, step in (("4bpp", pat, 32), ("2bpp", pat2, 16), ("1bpp", pat1, 8)):
            pos = 0
            hits = []
            while True:
                pos = d.find(p, pos)
                if pos < 0:
                    break
                hits.append(pos)
                pos += 1
            if hits:
                print("shift", shift, label, [hex(h) for h in hits[:20]])
