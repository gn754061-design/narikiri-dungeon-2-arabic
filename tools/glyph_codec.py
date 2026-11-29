"""Full 4-form Arabic visual-glyph codec using Golden Sun's Rooyin pixel font.

Uses 154 unique single-byte slots in Narikiri Dungeon 2:
  - 24 preserved ASCII codes (space, digits, punctuation, %, @ control prefixes)
  - 130+ Arabic presentation forms (all 4 forms + lam-alef + 2px 'ال' spacer + ؤ)
    across 0x22..0x7E (free slots) and 0xA1..0xDD (excluding 0xA3 which overlaps ']').

Control codes (%s, %0t, @K, @L, @P, \\n, etc.) are preserved byte-for-byte.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GS_DIR = r"C:\Users\reva4\Desktop\game\Games\game\GS_Arabic_Final"
GS_FONT_BIN = os.path.join(GS_DIR, "ar_font_new.bin")
GS_FONT_MAP = os.path.join(GS_DIR, "ar_font_map.json")

AR_TSV = os.path.join(ROOT, "build", "arabic.tsv")
DICT = os.path.join(ROOT, "build", "glyph_dict.json")

# Preserve game control codes (%s, %0t, @K, @L, @P, \n)
TOKEN_RE = re.compile(r"(%\d*[a-zA-Z]|@[a-zA-Z]|\\n|\n)")

# Strip Arabic diacritics (harakat) and tatweel artifacts when shaping
DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")

# Preserved ASCII codes that must never be overwritten by Arabic glyphs
PRESERVED_ASCII = (
    {0x20, 0x21, 0x25, 0x28, 0x29, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x3A, 0x3F, 0x40}
    | set(range(0x30, 0x3A))
)

# Arabic joining classes (proper Unicode joining)
RIGHT_JOIN = set("اأإآدذرزوؤةى")
DUAL_JOIN = set("بتثجحخسشصضطظعغفقكلمنهيئ")
NON_JOIN = set("ء")
AR_LETTERS = RIGHT_JOIN | DUAL_JOIN | NON_JOIN

ALEF_VARIANTS = {
    "ا": "lamalef",
    "أ": "lamalefHA",
    "إ": "lamalefHB",
    "آ": "lamalefMA",
}


def build_code_pool():
    """Return the deterministic 131 single-byte slots available for Arabic."""
    pool = []
    for c in range(0x20, 0x7F):
        if c not in PRESERVED_ASCII:
            pool.append(c)
    for c in range(0xA1, 0xDE):
        if c != 0xA3:  # 0xA3 shares 0x8106C0 with ASCII 0x5D (']')
            pool.append(c)
    return pool


def load_gs_font_entries():
    """Load Golden Sun's 130 Rooyin glyph entries + synthesize ؤ (iso, fin)."""
    gs_map = json.load(open(GS_FONT_MAP, encoding="utf-8"))
    gs_bin = open(GS_FONT_BIN, "rb").read()
    entries = []
    for gs_code_str, info in sorted(gs_map.items(), key=lambda kv: int(kv[0])):
        # Drop guilOpen («) if needed to make exact room for ؤ:iso and ؤ:fin (131 total)
        if info["key"] == "guilOpen":
            continue
        gs_code = int(gs_code_str)
        w = gs_bin[gs_code * 32]
        entries.append({
            "gs_code": gs_code,
            "ch": info["ch"],
            "key": info["key"],
            "form": info["form"],
            "w": w,
            "synth": None,
        })
    # Synthesize ؤ (waw with hamza above) in iso and fin forms using Golden Sun's و + ء
    waw_iso = next(e for e in entries if e["key"] == "waw" and e["form"] == "iso")
    waw_fin = next(e for e in entries if e["key"] == "waw" and e["form"] == "fin")
    entries.append({
        "gs_code": waw_iso["gs_code"],
        "ch": "ؤ",
        "key": "wawH",
        "form": "iso",
        "w": max(waw_iso["w"], 4),
        "synth": "wawH",
    })
    entries.append({
        "gs_code": waw_fin["gs_code"],
        "ch": "ؤ",
        "key": "wawH",
        "form": "fin",
        "w": max(waw_fin["w"], 5),
        "synth": "wawH",
    })
    return entries


def build_table():
    """Assign each Golden Sun glyph entry to a fixed ND2 single-byte code."""
    pool = build_code_pool()
    entries = load_gs_font_entries()
    assert len(entries) <= len(pool), f"Need {len(entries)} slots, have {len(pool)}"
    table = {}
    lookup = {}  # (key, form) -> nd2_code
    ch_iso = {}  # standalone punct/char -> nd2_code
    widths = {}  # nd2_code -> pixel width
    for entry, nd2_code in zip(entries, pool):
        rec = dict(entry)
        rec["nd2_code"] = nd2_code
        table[nd2_code] = rec
        lookup[(rec["key"], rec["form"])] = nd2_code
        widths[nd2_code] = rec["w"]
        if rec["form"] == "iso" and rec["ch"] and rec["ch"] not in AR_LETTERS and rec["ch"] != "لا":
            ch_iso[rec["ch"]] = nd2_code
    return table, lookup, ch_iso, widths


_TABLE, _LOOKUP, _CH_ISO, _WIDTHS = build_table()

# Map Arabic letter -> Golden Sun key
_LETTER_KEY = {}
for _rec in _TABLE.values():
    if _rec["ch"] in AR_LETTERS and _rec["key"] not in ("lamalef", "lamalefHA", "lamalefHB", "lamalefMA"):
        _LETTER_KEY[_rec["ch"]] = _rec["key"]

# Reverse lookup for debugging
CODE_TO_INFO = _TABLE
SPACER_CODE = _LOOKUP[("spacer", "iso")]


def clean_arabic(text):
    """Strip diacritics and normalize stray characters."""
    text = DIACRITICS_RE.sub("", text)
    # Normalize Persian/Urdu variants if any
    text = text.replace("ی", "ي").replace("ک", "ك").replace("؟", "؟")
    # Remove any stray Devanagari or non-Arabic/non-ASCII garbage
    cleaned = []
    for ch in text:
        o = ord(ch)
        if o < 0x80 or (0x0600 <= o <= 0x06FF) or ch in "،؛؟»«":
            cleaned.append(ch)
    return "".join(cleaned)


def tokenize(text):
    parts = []
    i = 0
    while i < len(text):
        m = TOKEN_RE.match(text, i)
        if m:
            parts.append((True, m.group()))
            i = m.end()
        else:
            j = i
            while j < len(text) and not TOKEN_RE.match(text, j):
                j += 1
            parts.append((False, text[i:j]))
            i = j
    return parts


def shape_arabic_word(word, use_al_spacer=False):
    """Shape a contiguous Arabic word into a list of ND2 glyph codes (logical RTL order)."""
    chars = list(word)
    n = len(chars)
    out = []
    # Check Golden Sun 'ال' rule: word starts with ا + ل followed by another Arabic letter
    al_prefix = use_al_spacer and n >= 3 and chars[0] == "ا" and chars[1] == "ل"
    i = 0
    while i < n:
        ch = chars[i]
        if al_prefix and i == 0:
            # Put 2px spacer ONLY between ا and ل so ا never collides with ل,
            # while ل stays naturally connected to the following letter (or forms لأ/لا ligature).
            out.append(_LOOKUP[("alef", "iso")])
            out.append(SPACER_CODE)
            i = 1
            continue

        # Check Lam-Alef ligatures (لا, لأ, لإ, لآ)
        if ch == "ل" and i + 1 < n and chars[i + 1] in ALEF_VARIANTS:
            prev_connects = i > 0 and chars[i - 1] in DUAL_JOIN
            lig_key = ALEF_VARIANTS[chars[i + 1]]
            form = "fin" if prev_connects else "iso"
            out.append(_LOOKUP[(lig_key, form)])
            i += 2
            continue

        key = _LETTER_KEY.get(ch)
        if not key:
            if ch in _CH_ISO:
                out.append(_CH_ISO[ch])
            i += 1
            continue

        prev_connects = i > 0 and chars[i - 1] in DUAL_JOIN
        next_connects = (i + 1 < n) and (chars[i + 1] in AR_LETTERS) and (chars[i + 1] != "ء")

        if ch in DUAL_JOIN:
            if prev_connects and next_connects:
                form = "med"
            elif prev_connects:
                form = "fin"
            elif next_connects:
                form = "ini"
            else:
                form = "iso"
        elif ch in RIGHT_JOIN:
            form = "fin" if prev_connects else "iso"
        else:
            form = "iso"

        code = _LOOKUP.get((key, form)) or _LOOKUP.get((key, "iso"))
        if code is not None:
            out.append(code)
        i += 1
    return out


def encode_segment_visual(seg, use_al_spacer=False):
    """Shape and BiDi-reverse a plain text segment (no control codes) into ND2 byte codes.

    Runs of ASCII digits/numbers stay LTR; Arabic runs and overall sentence order are RTL.
    """
    seg = clean_arabic(seg)
    # Tokenize into Arabic words, digit/LTR runs, and punctuation/spaces
    toks = re.findall(r"[\u0621-\u064A]+|[0-9]+(?:\.[0-9]+)?|.", seg)
    # Build visual order (RTL): reverse token order, keeping LTR runs internal order LTR
    # and reversing shaped Arabic words (so rightmost char is last in LTR draw order).
    visual_codes = []
    for tok in reversed(toks):
        if re.fullmatch(r"[\u0621-\u064A]+", tok):
            shaped = shape_arabic_word(tok, use_al_spacer=use_al_spacer)
            visual_codes.extend(reversed(shaped))
        elif re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", tok):
            for c in tok:
                visual_codes.append(ord(c))
        else:
            ch = tok
            if ch == "?":
                visual_codes.append(_LOOKUP[("arQuestion", "iso")])
            elif ch == ",":
                visual_codes.append(_LOOKUP[("arComma", "iso")])
            elif ch == "«":
                visual_codes.append(ord("("))
            elif ch in _CH_ISO:
                visual_codes.append(_CH_ISO[ch])
            elif ord(ch) in PRESERVED_ASCII:
                visual_codes.append(ord(ch))
            elif ch == "(":
                visual_codes.append(ord(")"))
            elif ch == ")":
                visual_codes.append(ord("("))
            else:
                visual_codes.append(0x20)
    return bytes(visual_codes)


def pixel_width_of(codes_bytes):
    """Exact pixel advance of encoded bytes in the dialogue VWF engine (including side-bearings)."""
    total = 0
    for b in codes_bytes:
        if b in _TABLE:
            rec = _TABLE[b]
            w = rec["w"]
            key, form = rec["key"], rec["form"]
            if key in ("arComma", "arSemi", "arQuestion"):
                w += 2
            elif form == "fin":
                w += 1
            elif form == "iso" and key != "spacer":
                if key == "alef":
                    w += 3
                elif key in ("alefHA", "alefHB", "alefMA"):
                    w += 2
                else:
                    w += 1
            total += min(15, w)
        elif b == 0x20:
            total += 5
        elif 0x30 <= b <= 0x39:
            total += 7
        else:
            total += 4
    return total


def wrap_arabic_lines(seg, max_px=200, use_al_spacer=False):
    """Word-wrap logical Arabic text into lines that fit max_px so multi-line RTL reads top-to-bottom."""
    words = seg.split(" ")
    lines = []
    cur = []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and pixel_width_of(encode_segment_visual(trial, use_al_spacer=use_al_spacer)) > max_px:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    return lines


def encode(ar, codes=None, use_al_spacer=False, wrap_px=None):
    """Encode an Arabic string (with preserved control tokens) to ND2 bytes."""
    out = bytearray()
    for is_tok, val in tokenize(ar):
        if is_tok:
            if val in ("\\n", "\n"):
                out.append(0x0A)
            else:
                out += val.encode("ascii")
            continue
        if wrap_px:
            lines = wrap_arabic_lines(val, max_px=wrap_px, use_al_spacer=use_al_spacer)
            for idx, ln in enumerate(lines):
                if idx > 0:
                    out.append(0x0A)
                out += encode_segment_visual(ln, use_al_spacer=use_al_spacer)
        else:
            out += encode_segment_visual(val, use_al_spacer=use_al_spacer)
    return bytes(out)


def load_translations():
    rows = []
    for line in open(AR_TSV, encoding="utf-8"):
        parts = line.rstrip("\n").split("\t", 4)
        if len(parts) != 5:
            continue
        off, name, budget, en, ar = parts
        if not ar.strip():
            continue
        rows.append((off, name, int(budget), en, ar))
    return rows


def build_dictionary(rows=None):
    """Export the deterministic Golden Sun -> ND2 glyph map to build/glyph_dict.json."""
    out = {}
    for nd2_code, rec in sorted(_TABLE.items()):
        label = f"{rec['key']}:{rec['form']}"
        out[label] = {
            "nd2_code": nd2_code,
            "gs_code": rec["gs_code"],
            "ch": rec["ch"],
            "key": rec["key"],
            "form": rec["form"],
            "w": rec["w"],
        }
    os.makedirs(os.path.dirname(DICT), exist_ok=True)
    json.dump(out, open(DICT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"wrote {DICT} ({len(out)} Golden Sun Rooyin forms, codes 0x{min(_TABLE):02x}..0x{max(_TABLE):02x})")
    return out


if __name__ == "__main__":
    rows = load_translations()
    build_dictionary(rows)
    over_sp = over_no = 0
    for off, name, budget, en, ar in rows:
        if len(encode(ar, use_al_spacer=True)) > budget:
            over_sp += 1
        if len(encode(ar, use_al_spacer=False)) > budget:
            over_no += 1
    print(f"rows={len(rows)} over_budget(with_al_spacer)={over_sp} over_budget(no_spacer)={over_no}")
