"""Locate the dialogue font by searching for the on-screen 'A' tile pattern."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(ROOT, "screenshots", "nav_a4.png")).convert("L")
# Extract an 8x8 'A' from the dialogue line (x=14..21, y=296..303)
mask = []
for y in range(148, 156):
    mask.append([1 if im.getpixel((24 + 2 * x, 2 * y)) < 100 else 0 for x in range(8)])
print("target mask:")
for row in mask:
    print("".join("#" if v else "." for v in row))


def nibbles(rows):
    out = []
    for row in rows:
        for x in range(0, 8, 2):
            out.append(row[x] | (row[x + 1] << 4))
    return bytes(out)


target = nibbles(mask)


def same_mask(a, b):
    return all((bool((a[i // 4] >> ((i % 4) * 2)) & 0xF) if False else True) for i in range(0))


def mask_of(raw):
    return bytes(1 if ((raw[y * 4 + x // 2] >> (0 if x % 2 == 0 else 4)) & 0xF) else 0
                 for y in range(8) for x in range(8))


base_mask = mask_of(target)
for romname in ("build/english-reference.gba", "roms/base/Tales of the World - Narikiri Dungeon 2 (Japan).gba"):
    d = open(os.path.join(ROOT, romname), "rb").read()
    print("===", romname)
    for shift in range(8):
        shifted = bytearray(64)
        for y in range(8):
            for x in range(8 - shift):
                shifted[y * 8 + x + shift] = base_mask[y * 8 + x]
        hits = []
        for off in range(0, len(d) - 32, 2):
            if mask_of(d[off:off + 32]) == bytes(shifted):
                hits.append(off)
        if hits:
            print(" shift", shift, "hits", len(hits), [hex(h) for h in hits[:20]])
