"""Preview how an Arabic string will look with the injected 8x8 font."""
import json
import os
import sys
from PIL import Image

from glyph_codec import encode

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
codes = json.load(open(os.path.join(ROOT, "build", "glyph_dict.json"), encoding="utf-8"))
rom = open(os.path.join(ROOT, "build", "arabic-engine.gba"), "rb").read()
FONT_MAIN = 0x80C000

text = sys.argv[1] if len(sys.argv) > 1 else "سيف الأرض"
b = encode(text, codes)
W = 8 * len(b)
img = Image.new("RGB", (max(W, 16), 16), (20, 20, 20))
x = 0
for code in b:
    raw = rom[FONT_MAIN + (code - 0x10) * 32: FONT_MAIN + (code - 0x10) * 32 + 32]
    for y in range(8):
        for px in range(8):
            v = (raw[y * 4 + px // 2] >> (0 if px % 2 == 0 else 4)) & 0xF
            if v:
                img.putpixel((x + px, y + 4), (255, 255, 255) if v == 0xF else (120, 120, 120))
    x += 7
p = os.path.join(ROOT, "build", "sandbox", "text_preview.png")
img.save(p)
print(ascii(text), "bytes", len(b))
print(p)
