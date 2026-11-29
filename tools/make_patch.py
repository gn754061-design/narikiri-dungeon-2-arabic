"""Create and verify the final BPS patch with Flips."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLIPS = r"C:\Users\reva4\Documents\Default Project\Phantasy Star IV\tools\flips\flips.exe"
BASE = os.path.join(ROOT, "roms", "base", "Tales of the World - Narikiri Dungeon 2 (Japan).gba")
FINAL = os.path.join(ROOT, "build", "narikiri-arabic.gba")
PATCH = os.path.join(ROOT, "patch", "narikiri_dungeon_2_ar.bps")
VERIFY = os.path.join(ROOT, "build", "sandbox", "verify_rebuilt.gba")


def run(args):
    print("running:", " ".join(args), flush=True)
    p = subprocess.run(args, capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        print(p.stdout)
        print(p.stderr)
        raise SystemExit(f"flips failed: {p.returncode}")
    return p.stdout


def main():
    os.makedirs(os.path.dirname(PATCH), exist_ok=True)
    os.makedirs(os.path.dirname(VERIFY), exist_ok=True)
    run([FLIPS, "--create", BASE, FINAL, PATCH])
    run([FLIPS, "--apply", PATCH, BASE, VERIFY])
    import hashlib
    h1 = hashlib.sha256(open(FINAL, "rb").read()).hexdigest()
    h2 = hashlib.sha256(open(VERIFY, "rb").read()).hexdigest()
    print("final  sha256:", h1)
    print("verify sha256:", h2)
    assert h1 == h2, "patch rebuild mismatch"
    print("VERIFIED: BPS rebuild matches final ROM")
    print("patch:", PATCH, os.path.getsize(PATCH), "bytes")


if __name__ == "__main__":
    main()
