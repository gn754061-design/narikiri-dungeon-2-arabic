"""Extract on-screen glyph bitmaps from the dialogue screenshot."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(ROOT, "screenshots", "nav_a4.png")).convert("L")
rows = []
for y in range(148, 156):
    rows.append([1 if im.getpixel((2 * x, 2 * y)) < 100 else 0 for x in range(120)])
# split into connected column groups
groups = []
i = 4
while i < 120:
    if not any(rows[y][i] for y in range(8)):
        i += 1
        continue
    j = i
    while j < 120 and any(rows[y][j] for y in range(8)):
        j += 1
    groups.append((i, j))
    i = j
for k, (a, b) in enumerate(groups[:30]):
    print(f"glyph {k} x={a}-{b}")
    for y in range(8):
        print("".join("#" if rows[y][x] else "." for x in range(a, min(b, a + 10))))
