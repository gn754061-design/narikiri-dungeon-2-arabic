"""Render 2bpp 8x8 tiles to PNG."""
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
which = sys.argv[1]
p = os.path.join(ROOT, "roms/base", "Tales of the World - Narikiri Dungeon 2 (Japan).gba") if which == "base" else os.path.join(ROOT, "build", "english-reference.gba")
d = open(p, "rb").read()
off = int(sys.argv[2], 0)
count = int(sys.argv[3], 0) if len(sys.argv) > 3 else 256
cols = 16
rows = (count + cols - 1) // cols
img = Image.new("RGB", (cols * 8 * 2, rows * 8 * 2), (20, 20, 20))
pal = [(20, 20, 20), (120, 120, 120), (220, 220, 220), (255, 255, 255)]
for i in range(count):
    raw = d[off + i * 16: off + i * 16 + 16]
    tx, ty = (i % cols) * 16, (i // cols) * 16
    for y in range(8):
        for x in range(8):
            b = raw[y * 2 + x // 4]
            v = (b >> (6 - (x % 4) * 2)) & 3
            for sy in range(2):
                for sx in range(2):
                    img.putpixel((tx + x * 2 + sx, ty + y * 2 + sy), pal[v])
out = os.path.join(ROOT, "build", "sandbox", f"font2bpp_{which}_{off:x}.png")
img.save(out)
print(out)
