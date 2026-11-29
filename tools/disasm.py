import os
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "english-reference.gba")
off = int(sys.argv[2], 0)
n = int(sys.argv[3], 0) if len(sys.argv) > 3 else 256
mode = sys.argv[4] if len(sys.argv) > 4 else "arm"
d = open(path, "rb").read()[off:off + n]
md = Cs(CS_ARCH_ARM, CS_MODE_ARM if mode == "arm" else CS_MODE_THUMB)
md.detail = False
md.skipdata = True
for ins in md.disasm(d, 0x08000000 + off):
    print(f"{ins.address:08x}: {ins.mnemonic:<8} {ins.op_str}")
