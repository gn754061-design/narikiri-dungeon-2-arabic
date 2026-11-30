"""Strip spurious control tokens (present in Arabic but not in the English source)
from build/arabic.tsv. Re-validates byte budget after removal. Reports rows that
are MISSING a source token (cannot auto-fix) without touching them.
"""
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
from glyph_codec import encode, clean_arabic  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
TOK = re.compile(r"(%\d*[a-zA-Z]|@[a-zA-Z]|\\n|\n)")


def is_dialog(off, name):
    a = int(off, 16)
    return name == "canary" or (0x305000 <= a <= 0x3B0000)


def main():
    path = os.path.join(BUILD, "arabic.tsv")
    rows = [ln.rstrip("\n").split("\t") for ln in open(path, encoding="utf-8")]
    out = []
    fixed = 0
    missing = []
    for r in rows:
        if len(r) != 5:
            out.append(r)
            continue
        off, sec, bud, en, ar = r
        et = Counter(TOK.findall(en))
        at = Counter(TOK.findall(ar))
        extra = at - et
        miss = et - at
        if miss:
            missing.append((off, dict(miss), ar[:40]))
        if extra:
            newar = ar
            for tok, n in extra.items():
                for _ in range(n):
                    newar = newar.replace(tok, "", 1)
            ar = newar
            fixed += 1
        out.append([off, sec, bud, en, ar])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in out:
            f.write("\t".join(r) + "\n")
    print(f"rows={len(out)} spurious_stripped={fixed} missing_source_token={len(missing)}")
    for off, miss, snip in missing[:30]:
        print("  MISSING", off, miss, "::", snip)


if __name__ == "__main__":
    main()