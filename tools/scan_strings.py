"""Scan ROMs for ASCII and Shift-JIS strings, grouped by 0x1000-byte block."""
import re
import sys
from collections import Counter

ASCII_RE = re.compile(rb"[\x20-\x7e]{4,}")
SJIS_RE = re.compile(
    rb"(?:(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc])|[\x20-\x7e]){4,}"
)


def blocks(matches, block_size=0x1000):
    c = Counter(addr // block_size for addr, _ in matches)
    return c


def scan(path, pattern):
    data = open(path, "rb").read()
    out = [(m.start(), m.group()) for m in pattern.finditer(data)]
    return data, out


if __name__ == "__main__":
    path = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "ascii"
    pat = ASCII_RE if mode == "ascii" else SJIS_RE
    data, matches = scan(path, pat)
    print(f"total matches: {len(matches)}")
    for addr, s in blocks(matches).most_common(40):
        print(f"  0x{addr * 0x1000:06x}: {s}")
    print("---- first 120 ----")
    for addr, s in matches[:120]:
        try:
            txt = s.decode("shift-jis" if mode == "sjis" else "ascii", "replace")
        except Exception:
            txt = repr(s)
        print(f"0x{addr:06x}: {txt[:120]}")
