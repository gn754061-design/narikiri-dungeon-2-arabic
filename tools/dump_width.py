import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(ROOT, "build", "english-reference.gba"), "rb").read()
for start in (0x80bd40, 0x721d38, 0x1c03c0):
    print(f"--- 0x{start:x} ---")
    seg = d[start:start + 0x60]
    for i in range(0, 0x60, 16):
        print(" ".join(f"{b:02x}" for b in seg[i:i + 16]))
    if start == 0x80bd40:
        chars = "".join(chr(0x20 + i) for i in range(0x60))
        print("chars:", chars)
        print("widths:", " ".join(str(b) for b in seg))
