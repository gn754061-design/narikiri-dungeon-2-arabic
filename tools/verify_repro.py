import hashlib
import sys

a = open("build/narikiri-arabic.gba", "rb").read()
b = open("build/sandbox/verify_rebuilt.gba", "rb").read()
base = open("roms/base/SC_PT_USA.gba", "rb").read()
print("MATCH:", a == b)
print("EXPANSION_UNCHANGED:", a[0x800000:] == base[0x800000:])
print("final sha256:", hashlib.sha256(a).hexdigest())
sys.stdout.reconfigure(encoding="utf-8")