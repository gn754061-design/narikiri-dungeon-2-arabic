import os
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
target = "0x80aeb60"
hits = []
for off in range(0x090000, 0x0d0000, 2):
    chunk = d[off:off + 4]
    for ins in md.disasm(chunk, 0x08000000 + off):
        if ins.mnemonic == "bl" and ins.op_str == target:
            hits.append(off)
        break
print("xrefs to draw:", [hex(h) for h in hits])
