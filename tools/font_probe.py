"""Write known glyph codes at a visible dialogue string and reboot for a font probe."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "build", "arabic-engine.gba")
OUT = os.path.join(ROOT, "build", "sandbox", "font_probe.gba")
d = bytearray(open(SRC, "rb").read())
addr = 0x33BE0A
codes = bytes([0x41, 0x42, 0x43, 0x44, 0x45, 0x46])
d[addr:addr + len(codes) + 1] = codes + b"\x00"
open(OUT, "wb").write(d)
print("wrote", OUT)
