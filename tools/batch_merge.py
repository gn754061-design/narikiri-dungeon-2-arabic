"""Validate and merge manually translated rows into build/arabic.tsv.

Reads build/_done.tsv with columns: OFFSET<TAB>ARABIC
For each row:
  - looks up SECTION/BUDGET/ENGLISH from selected_en.tsv or english_dump.tsv
  - verifies the multiset of control tokens in ARABIC matches the ENGLISH source
  - verifies byte budget via glyph_codec.encode (mirrors inject_text: dialog wrap=200)
  - rejects mojibake / U+FFFD
Valid rows are appended to build/arabic.tsv (no silent truncation).
Usage:
    python batch_merge.py [build/_done.tsv]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

from glyph_codec import encode, clean_arabic  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
TOKEN_RE = re.compile(r"(%\d*[a-zA-Z]|@[a-zA-Z]|\\n|\n)")


def load(fn):
    rows = []
    for ln in open(os.path.join(BUILD, fn), encoding="utf-8"):
        parts = ln.rstrip("\n").split("\t")
        if len(parts) >= 4:
            rows.append(parts)
    return rows


def is_dialog(off, name):
    addr = int(off, 16)
    return name == "canary" or (0x305000 <= addr <= 0x3B0000)


def encode_best(ar, budget, dialog):
    return encode(ar, use_al_spacer=False, wrap_px=200 if dialog else None)


def main():
    done_file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BUILD, "_done.tsv")
    src = {}
    for r in load("selected_en.tsv") + load("english_dump.tsv"):
        src.setdefault(r[0], (r[1], r[2], r[3]))
    existing = {r[0] for r in load("arabic.tsv")}

    good, bad = [], []
    for ln in open(done_file, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.strip():
            continue
        parts = ln.split("\t")
        if len(parts) != 2:
            bad.append((parts[0] if parts else "?", "BAD_COLUMNS", ln[:80]))
            continue
        off, ar = parts
        if off in existing:
            bad.append((off, "DUPLICATE", ""))
            continue
        if off not in src:
            bad.append((off, "NO_SOURCE", ""))
            continue
        sec, bud_s, en = src[off]
        bud = int(bud_s)
        if "\ufffd" in ar or "Ã" in ar or "Ø" in ar:
            bad.append((off, "MOJIBAKE", ar[:60]))
            continue
        # control token multiset check
        en_toks = sorted(TOKEN_RE.findall(en))
        ar_toks = sorted(TOKEN_RE.findall(ar))
        if en_toks != ar_toks:
            bad.append((off, "CTRL_MISMATCH", f"en={en_toks} ar={ar_toks}"))
            continue
        ar_clean = clean_arabic(ar)
        b = encode_best(ar_clean, bud, is_dialog(off, sec))
        if len(b) > bud:
            bad.append((off, f"OVER_BUDGET {len(b)}>{bud}", ar_clean[:60]))
            continue
        good.append((off, sec, bud_s, en, ar_clean))

    if good:
        with open(os.path.join(BUILD, "arabic.tsv"), "a", encoding="utf-8", newline="\n") as f:
            for off, sec, bud_s, en, ar in good:
                f.write(f"{off}\t{sec}\t{bud_s}\t{en}\t{ar}\n")
    print(f"MERGED={len(good)} REJECTED={len(bad)}")
    for off, reason, extra in bad:
        print(f"  REJ {off} {reason} :: {extra}")


if __name__ == "__main__":
    main()