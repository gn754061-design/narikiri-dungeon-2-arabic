"""Render 8x8 4bpp tiles from ROM offset to PNG grid."""
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
which = sys.argv[1]
p = os.path.join(ROOT, "roms", "base", "Tales of the World - Narikiri Dungeon 2 (Japan).gba") if which == "base" else os.path.join(ROOT, "build", "english-reference.gba")
d = open(p, "rb").read()
off = int(sys.argv[2], 0)
count = int(sys.argv[3], 0) if len(sys.argv) > 3 else 256
cols = int(sys.argv[4], 0) if len(sys.argv) > 4 else 16
scale = 2
rows = (count + cols - 1) // cols
img = Image.new("RGB", (cols * 8 * scale, rows * 8 * scale), (30, 30, 30))
pal = [(255, 255, 255), (0, 0, 0), (80, 80, 80), (0, 0, 0, 0), (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255), (180, 120, 60), (120, 120, 120), (40, 40, 40), (200, 200, 200), (100, 60, 30), (255, 255, 255)]
for i in range(count):
    raw = d[off + i * 32: off + i * 32 + 32]
    tx, ty = (i % cols) * 8 * scale, (i // cols) * 8 * scale
    for y in range(8):
        for x in range(8):
            b = raw[y * 4 + x // 2]
            v = (b >> (0 if x % 2 == 0 else 4)) & 0xF
            c = pal[v] if v != 3 else (30, 30, 30)
            for sy in range(scale):
                for sx in range(scale):
                    img.putpixel((tx + x * scale + sx, ty + y * scale + sy), c)
out = os.path.join(ROOT, "build", "sandbox", f"tiles_{which}_{off:x}.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
img.save(out)
print(out)
