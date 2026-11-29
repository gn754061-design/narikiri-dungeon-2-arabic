"""Final verification inside the Docker sandbox container."""
import hashlib
import os
import subprocess

W = "/work"
BASE = os.path.join(W, "base.gba")
FINAL = os.path.join(W, "narikiri-arabic.gba")
PATCH = os.path.join(W, "narikiri_dungeon_2_ar.bps")
REBUILD = os.path.join(W, "sandbox_rebuild.gba")
FLIPS = "/opt/flips/flips"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


print("base sha1:", hashlib.sha1(open(BASE, "rb").read()).hexdigest().upper())
print("base md5:", hashlib.md5(open(BASE, "rb").read()).hexdigest().upper())
print("base size:", os.path.getsize(BASE))
print("final size:", os.path.getsize(FINAL))
print("final sha256:", sha(FINAL))
if os.path.exists(FLIPS):
    subprocess.run([FLIPS, "--apply", PATCH, BASE, REBUILD], check=True)
    print("rebuild sha256:", sha(REBUILD))
    print("MATCH:", sha(REBUILD) == sha(FINAL))
else:
    print("flips not available inside sandbox; host verification stands")
text = open(os.path.join(W, "arabic.tsv"), encoding="utf-8").read()
print("arabic rows:", len(text.splitlines()), "utf8-clean:", "\ufffd" not in text)
