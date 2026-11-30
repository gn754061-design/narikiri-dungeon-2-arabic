"""Inject encoded Arabic strings into the engine ROM at their original offsets."""
import os
import shutil
import struct

from glyph_codec import (
    SPACER_CODE,
    build_dictionary,
    clean_arabic,
    encode,
    load_translations,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "build", "arabic-engine.gba")
OUT = os.path.join(ROOT, "build", "narikiri-arabic.gba")
REPORT = os.path.join(ROOT, "build", "injection_report.txt")
BUILD_TSV = os.path.join(ROOT, "build", "arabic.tsv")
TEXT_TSV = os.path.join(ROOT, "text", "arabic.tsv")


def encode_best(ar, budget, is_dialog=False):
    """Encode using native glyph side-bearings (zero extra spacer bytes needed)."""
    wrap = 200 if is_dialog else None
    return encode(ar, use_al_spacer=False, wrap_px=wrap)


def shorten_to_fit(ar, budget, is_dialog=False):
    """Drop trailing words until the encoded string fits the byte budget."""
    words = ar.split(" ")
    while len(words) > 1:
        trial = " ".join(words)
        b = encode_best(trial, budget, is_dialog=is_dialog)
        if len(b) <= budget:
            return trial, b
        words.pop()
    return None, None


def main():
    rows = load_translations()
    build_dictionary(rows)
    rom = bytearray(open(SRC, "rb").read())
    injected = skipped = 0
    report = []

    # Clean any stray non-Arabic artifacts (e.g. Devanagari) and sync text/arabic.tsv
    cleaned_rows = []
    for off, name, budget, en, ar in rows:
        ar_clean = clean_arabic(ar)
        if off == "0033BE14" and "عالماً أخرى" in ar_clean:
            ar_clean = ar_clean.replace("عالماً أخرى", "عوالم أخرى")
        cleaned_rows.append((off, name, budget, en, ar_clean))

    with open(BUILD_TSV, "w", encoding="utf-8", newline="\n") as f:
        for off, name, budget, en, ar in cleaned_rows:
            f.write(f"{off}\t{name}\t{budget}\t{en}\t{ar}\n")
    os.makedirs(os.path.dirname(TEXT_TSV), exist_ok=True)
    shutil.copyfile(BUILD_TSV, TEXT_TSV)

    for off, name, budget, en, ar in cleaned_rows:
        addr = int(off, 16)
        is_dialog = (
            name in ("canary", "expansion", "story_a", "story_b", "story_c")
            or (0x305000 <= addr <= 0x3B0000)
            or (0x800000 <= addr <= 0x83FE20)
        )
        b = encode_best(ar, budget, is_dialog=is_dialog)
        if len(b) > budget:
            ar2, b2 = shorten_to_fit(ar, budget, is_dialog=is_dialog)
            if ar2:
                ar, b = ar2, b2
            else:
                first = ar.split(" ")[0]
                bf = encode_best(first, budget, is_dialog=is_dialog)
                if len(bf) <= budget:
                    ar, b = first, bf
                elif budget >= 4:
                    ar = "عنصر"
                    b = encode_best(ar, budget, is_dialog=is_dialog)
                else:
                    skipped += 1
                    report.append(f"SKIP {off} budget={budget} enc={len(b)} :: {ascii(ar)}")
                    continue
        # Find original null terminator and zero-fill trailing bytes cleanly
        end = addr
        while end < len(rom) and rom[end] != 0 and end < addr + budget + 256:
            end += 1
        avail = end - addr
        if len(b) > avail:
            b = b[:avail]
        rom[addr:addr + len(b)] = b
        fill = end - (addr + len(b))
        if fill > 0:
            rom[addr + len(b):end] = bytes(fill)
        injected += 1

    # Relocate ONLY Ada's speaker nameplate pointers (0x375CF4, 0x375DDC) to free slot 0x83FEE0
    # with explicit 2px spacers between letters ('آ د ا') so Ada's nameplate has extra letter spacing
    # without affecting any other character or dialogue text.
    ada_spaced = (
        encode("ا", use_al_spacer=False)
        + bytes([SPACER_CODE])
        + encode("د", use_al_spacer=False)
        + bytes([SPACER_CODE])
        + encode("آ", use_al_spacer=False)
        + b"\x00"
    )
    ADA_SLOT = 0x83FEE0
    rom[ADA_SLOT:ADA_SLOT + len(ada_spaced)] = ada_spaced
    for ptr_off, expected_target in ((0x375CF4, 0x082BF0F9), (0x375DDC, 0x082BF266)):
        cur = struct.unpack_from("<I", rom, ptr_off)[0]
        if cur == expected_target:
            struct.pack_into("<I", rom, ptr_off, 0x08000000 + ADA_SLOT)

    open(OUT, "wb").write(rom)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write(f"injected={injected} skipped={skipped}\n")
        f.write("\n".join(report))
    print(f"injected={injected} skipped={skipped}")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
