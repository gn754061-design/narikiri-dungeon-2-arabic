"""Compare hex around an offset in base vs patched ROM."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "roms", "base", "Tales of the World - Narikiri Dungeon 2 (Japan).gba")
ENG = os.path.join(ROOT, "build", "english-reference.gba")

off = int(sys.argv[1], 0)
n = int(sys.argv[2], 0) if len(sys.argv) > 2 else 64
b = open(BASE, "rb").read()[off:off + n]
e = open(ENG, "rb").read()[off:off + n]


def show(label, data):
    print(label)
    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        hx = " ".join(f"{x:02x}" for x in chunk)
        asc = "".join(chr(x) if 32 <= x < 127 else "." for x in chunk)
        print(f"  {off+i:08x}: {hx:<47}  {asc}")


show("BASE", b)
show("ENG ", e)
