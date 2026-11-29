"""Find English-looking strings in the patched ROM, grouped by modified IPS runs."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ips import read_ips

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "roms", "base", "Tales of the World - Narikiri Dungeon 2 (Japan).gba")
PATCH = os.path.join(ROOT, "reference", "eng-patch", "nd2ke230.ips")
ENG = os.path.join(ROOT, "build", "english-reference.gba")

WORD_RE = re.compile(rb"[A-Za-z][A-Za-z' ,.!?\-:/()%0-9]{2,}")


def englishy(s):
    t = s.decode("ascii", "replace")
    letters = sum(c.isalpha() for c in t)
    if letters < max(3, len(t) // 2):
        return False
    # must contain at least one common english token or be mostly letters+spaces
    if re.search(r"\b(the|and|you|is|to|of|a|in|it|for|with|on|at|this|that|not|are|was|he|she|do|have|from|your|my|all|but|can|will|just|now|here|there|what|who|how|attack|defend|item|menu|save|load|name|level|hp|mp|yes|no|ok|start|exit|back|next|end)\b", t, re.I):
        return True
    if re.fullmatch(r"[A-Za-z][A-Za-z '\-.,!?]+", t) and len(t) >= 5:
        return True
    return False


def main():
    recs = read_ips(PATCH)
    runs = []
    cur_start = cur_end = None
    for addr, chunk in recs:
        if cur_start is None:
            cur_start, cur_end = addr, addr + len(chunk)
        elif addr <= cur_end + 16:
            cur_end = max(cur_end, addr + len(chunk))
        else:
            runs.append((cur_start, cur_end))
            cur_start, cur_end = addr, addr + len(chunk)
    if cur_start is not None:
        runs.append((cur_start, cur_end))
    print("IPS contiguous runs:", len(runs))
    big = [r for r in runs if r[1] - r[0] >= 0x100]
    print("runs >= 0x100:", len(big))
    for s, e in big:
        print(f"  0x{s:06x}-0x{e:06x} ({e-s} bytes)")

    data = open(ENG, "rb").read()
    hits = []
    for m in WORD_RE.finditer(data):
        s = m.group()
        if englishy(s):
            hits.append((m.start(), s.decode("ascii", "replace")))
    print("English-looking strings:", len(hits))
    out = os.path.join(ROOT, "build", "english_strings.tsv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        for addr, txt in hits:
            f.write(f"{addr:08X}\t{txt}\n")
    print("wrote", out)
    print("---- sample (first 200) ----")
    for addr, txt in hits[:200]:
        print(f"0x{addr:06x}: {txt}")


if __name__ == "__main__":
    main()
