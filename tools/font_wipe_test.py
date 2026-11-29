"""Test which font is used for dialogue: wipe the VWF font region."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "build", "english-reference.gba")
OUT = os.path.join(ROOT, "build", "sandbox", "font_wipe.gba")
d = bytearray(open(SRC, "rb").read())
# VWF font lives at 0x80BE00 + code*32; wipe 224 glyphs to solid black
start = 0x80BE00
d[start:start + 224 * 32] = bytes([0x00]) * (224 * 32)
open(OUT, "wb").write(d)
print("wrote", OUT)
