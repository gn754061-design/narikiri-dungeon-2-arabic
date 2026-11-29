"""Find a 2bpp tile matching the on-screen 'A' glyph."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(ROOT, "screenshots", "nav_a4.png")).convert("L")
target = []
for y in range(148, 156):
    target.append([1 if im.getpixel((2 * (12 + x), 2 * y)) < 100 else 0 for x in range(8)])
for romname in ("build/english-reference.gba", "roms/base/Tales of the World - Narikiri Dungeon 2 (Japan).gba"):
    d = open(os.path.join(ROOT, romname), "rb").read()
    print("===", romname)
    limit = len(d)
    for off in range(0, limit - 16, 16):
        raw = d[off:off + 16]
        got = []
        for y in range(8):
            got.append([(raw[y * 2 + x // 4] >> (6 - (x % 4) * 2)) & 3
                        for x in range(8)])
        # compare with target under horizontal shifts
        for s in range(8):
            ok = True
            for y in range(8):
                for x in range(8 - s):
                    if got[y][x + s] != target[y][x]:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                print("match", hex(off), "shift", s)
