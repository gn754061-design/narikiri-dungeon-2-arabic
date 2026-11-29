import os
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
which = sys.argv[1] if len(sys.argv) > 1 else "eng"
p = os.path.join(ROOT, "roms", "base", "Tales of the World - Narikiri Dungeon 2 (Japan).gba") if which == "base" else os.path.join(ROOT, "build", "english-reference.gba")
d = open(p, "rb").read()
off = int(sys.argv[2], 0)
n = int(sys.argv[3], 0) if len(sys.argv) > 3 else 128
seg = d[off:off + n]
for i in range(0, len(seg), 16):
    print(f"{off+i:08x}: {' '.join(f'{b:02x}' for b in seg[i:i+16]):<47}  {''.join(chr(b) if 32<=b<127 else '.' for b in seg[i:i+16])}")
