"""Scan patched ROM for likely VWF width tables and ASCII font blobs."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(ROOT, "build", "english-reference.gba")
data = open(ENG, "rb").read()

# A proportional font width table for ASCII 0x20..0x7F: values typically 2..8,
# space (index 0) small, 'M'/'W' (indices 0x2D/0x37) widest.
cands = []
for off in range(0, len(data) - 0x100):
    seg = data[off:off + 0x60]
    if not all(1 <= b <= 10 for b in seg):
        continue
    # space index 0 should be small
    if seg[0] > 5:
        continue
    # check 'M' (0x20+0x2d=0x4d) and 'W' (0x20+0x37=0x57) are among widest
    if seg[0x2d] < seg[1] or seg[0x37] < seg[1]:
        continue
    # enough variety
    if len(set(seg)) < 3:
        continue
    cands.append((off, seg[:16].hex(), seg[0x2d], seg[0x37]))
print("width table candidates:", len(cands))
for c in cands[:80]:
    print(f"  0x{c[0]:06x} first={c[1]} M={c[2]} W={c[3]}")
