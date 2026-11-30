"""Extract the next N untranslated rows into build/_todo.tsv for manual translation.

Priority order: selected_en.tsv first (phase 1), then english_dump.tsv (phase 2).
Usage:
    python batch_extract.py N [SECTION]
Writes build/_todo.tsv with columns: OFFSET  SECTION  BUDGET  ENGLISH
Prints a readable numbered list.
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
_TOK = re.compile(r"(%\d*[a-zA-Z]|@[a-zA-Z]|\\n|\n)")


def load(fn):
    rows = []
    for ln in open(os.path.join(BUILD, fn), encoding="utf-8"):
        parts = ln.rstrip("\n").split("\t")
        if len(parts) >= 4:
            rows.append(parts)
    return rows


SKIP_OFFSETS = {"00311A06"}


def is_garbage(off, budget=99, text=""):
    a = int(off, 16)
    if off in SKIP_OFFSETS or (0x374420 <= a < 0x800000) or budget <= 3:
        return True
    clean = _TOK.sub("", text)
    if re.search(r"ABCDEFGHIJKLMNOP|abcdefghijklmnop|0123456789", clean):
        return True
    letters = re.sub(r"[^A-Za-z]", "", clean)
    if len(letters) < 2 or not re.search(r"[a-z]{3,}", clean):
        return True


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    want_sec = sys.argv[2] if len(sys.argv) > 2 else None
    ar = load("arabic.tsv")
    done = {r[0] for r in ar}
    sel = [r for r in load("selected_en.tsv") if r[0] not in done and not is_garbage(r[0], int(r[2]), r[3])]
    dump = [r for r in load("english_dump.tsv") if r[0] not in done and not is_garbage(r[0], int(r[2]), r[3])]
    # selected rows already exclude done; dump may re-list selected offsets, filter again
    ordered = sel + [r for r in dump if r[0] not in {x[0] for x in sel}]
    if want_sec:
        ordered = [r for r in ordered if r[1] == want_sec]
    batch = ordered[:n]
    outp = os.path.join(BUILD, "_todo.tsv")
    with open(outp, "w", encoding="utf-8", newline="\n") as f:
        for off, sec, bud, en in batch:
            f.write(f"{off}\t{sec}\t{bud}\t{en}\n")
    print(f"wrote {len(batch)} rows to {outp} (remaining pool {len(ordered)})")
    for i, (off, sec, bud, en) in enumerate(batch):
        print(f"{i:03d}|{off}|{sec}|b{bud}| {en}")


if __name__ == "__main__":
    main()