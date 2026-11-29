"""Build Golden Sun's crisp Rooyin pixel font into Narikiri Dungeon 2.

Patches BOTH font engines in Narikiri Dungeon 2:
  1. Story Dialogue 16x16 1bpp VWF font at 0x810000 (1:1 pixel-for-pixel Rooyin!)
     + extends 0x080ACC80 width lookup to cover 0x20..0xDF via 0x0883FE20.
  2. Menu 8x8 4bpp VWF font (crisp 1-bit pixel Rooyin, no blur, no connector blocks)
     + extends 0x080AEA90..0x080AEB60 to cover 0x20..0xDF via 0x0883FF00..0x08842080.
"""
import os
import struct
from PIL import Image

from glyph_codec import (
    CODE_TO_INFO,
    GS_FONT_BIN,
    PRESERVED_ASCII,
    build_dictionary,
    encode,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(ROOT, "build", "engine-base.gba")
OUT = os.path.join(ROOT, "build", "arabic-engine.gba")
PREVIEW_SHEET = os.path.join(ROOT, "screenshots", "arabic_font_preview.png")
PREVIEW_SAMPLE = os.path.join(ROOT, "build", "sandbox", "arabic_words_preview.png")

# Dialogue 16x16 1bpp font & ASCII/Kana->SJIS tables
DIALOG_FONT_BASE = 0x810000
ASCII_SJIS_TABLE = 0x0CADA4  # 0x20..0x7E
KANA_SJIS_TABLE = 0x0CAE64   # 0xA1..0xDD

# Original 8x8 menu font & width tables
OLD_DIALOG_W = 0x80BC00
OLD_MENU_W = 0x80BD40
OLD_MENU_X = 0x80BDA0
OLD_MENU_FONT_MAIN = 0x80C000
OLD_MENU_FONT_SMALL = 0x80BF80

# Extended ROM region (appended cleanly after 0x83FE20)
ROM_EXT_SIZE = 0x842080
EXT_DIALOG_W = 0x83FE20      # 192 bytes (0x20..0xDF)
EXT_MENU_W = 0x83FF00        # 192 bytes (0x20..0xDF)
EXT_MENU_X = 0x83FFC0        # 192 bytes (0x20..0xDF)
EXT_MENU_TILES = 0x840080    # 256 * 32 = 8192 bytes (tile_idx = code - 0x10)


def read_gs_bitmap(gs_bin, gs_code):
    """Read a 15x16 1bpp bitmap + width from Golden Sun's ar_font_new.bin."""
    off = gs_code * 32
    w = gs_bin[off]
    grid = []
    for y in range(15):
        b0 = gs_bin[off + 1 + 2 * y]
        b1 = gs_bin[off + 2 + 2 * y]
        row = [0] * 16
        for x in range(8):
            if b0 & (1 << (7 - x)):
                row[x] = 1
        for x in range(8):
            if b1 & (1 << (7 - x)):
                row[8 + x] = 1
        grid.append(row)
    return w, grid


def synthesize_waw_hamza(gs_bin, waw_code, hamza_code):
    """Create crisp pixel-art ؤ (waw + hamza above) from Golden Sun's و and ء."""
    w, grid = read_gs_bitmap(gs_bin, waw_code)
    _, hgrid = read_gs_bitmap(gs_bin, hamza_code)
    # Extract hamza ink bounding box
    h_pts = [(x, y) for y in range(15) for x in range(16) if hgrid[y][x]]
    hx0 = min(x for x, _ in h_pts)
    hy0 = min(y for _, y in h_pts)
    hy1 = max(y for _, y in h_pts)
    # Find top of waw
    wy0 = min(y for y in range(15) for x in range(16) if grid[y][x])
    # Place hamza 1px above waw, centered horizontally over waw
    out = [row[:] for row in grid]
    target_y0 = max(1, wy0 - (hy1 - hy0 + 1) - 1)
    for x, y in h_pts:
        nx = (x - hx0) + max(0, (w - 3) // 2)
        ny = target_y0 + (y - hy0)
        if 1 <= ny < 15 and 0 <= nx < 16:
            out[ny][nx] = 1
    return max(w, 4), out


def gs_grid_to_nd2_dialog_tile(grid, pad_l=0, y_shift=0):
    """Convert Golden Sun 15x16 grid (baseline row 11, row 0 empty) to ND2 16x16 1bpp (baseline row 10).

    pad_l shifts ink right by pad_l columns to create clean left-side bearing (visual left = after in RTL).
    y_shift restores exact baseline alignment for glyphs that were nudged in Golden Sun's 14-row box.
    """
    # Default: GS row y (1..14) -> ND2 row (y - 1 + y_shift) (0..15)
    # ND2 format: 16 x uint16 little-endian, bit x = pixel x (LSB = left)
    rows_u16 = [0] * 16
    for y in range(1, 15):
        ny = y - 1 + y_shift
        if not (0 <= ny < 16):
            continue
        bits = 0
        for x in range(16):
            if grid[y][x]:
                nx = x + pad_l
                if 0 <= nx < 16:
                    bits |= (1 << nx)
        rows_u16[ny] = bits
    return struct.pack("<16H", *rows_u16)


def compute_side_bearings(rec):
    """Return (pad_l, pad_r, y_shift) for clean Arabic typography with zero collision.

    In visual LTR draw order [L][R] (R precedes L in logical Arabic):
      gap(L, R) = pad_r(L) + pad_l(R).
      - Connected pair (L in {med, fin}, R in {ini, med}): pad_r(L)=0 + pad_l(R)=0 -> 0px seamless!
      - Non-connecting pair (R in {iso, fin}): pad_l(R) provides crisp 1px (or 2px for Alef) gap!
    """
    key = rec["key"]
    form = rec["form"]
    # Restore exact baseline for glyphs nudged -1px in Golden Sun's 14-row box (ND2 has 16 rows!)
    y_shift = 1 if key in ("alefHB", "lamalefHB") else 0

    if key in ("arComma", "arSemi", "arQuestion"):
        return 1, 1, y_shift
    if key == "spacer":
        return 0, 0, 0
    if form == "med":
        return 0, 0, y_shift
    if form == "ini":
        return 0, 0, y_shift
    if form == "fin":
        return 1, 0, y_shift
    # form == "iso"
    if key == "alef":
        return 2, 1, y_shift
    if key in ("alefHA", "alefHB", "alefMA"):
        return 1, 1, y_shift
    return 1, 0, y_shift


def gs_grid_to_nd2_menu_8x8(grid, w):
    """Convert Golden Sun 15x16 grid into a crisp 1-bit 8x8 4bpp tile (no blur, baseline at row 5)."""
    # Golden Sun baseline is at row 11 -> map to 8x8 row 5 (shift = -6)
    pts = [(x, y) for y in range(15) for x in range(16) if grid[y][x]]
    tile_px = [[0] * 8 for _ in range(8)]
    if not pts:
        return bytes(32), max(1, min(w, 7))

    min_x = min(x for x, _ in pts)
    max_x = max(x for x, _ in pts)
    min_y = min(y for _, y in pts)
    max_y = max(y for _, y in pts)
    ink_w = max_x - min_x + 1
    ink_h = max_y - min_y + 1

    # Horizontal: if ink_w <= 8, keep 1:1; else nearest-neighbor compress to 8px
    if ink_w <= 8:
        def map_x(x):
            return x
        out_w = min(w, 8)
    else:
        def map_x(x):
            return min(7, int(round((x - min_x) * 7 / (ink_w - 1))))
        out_w = 8

    # Vertical: shift baseline row 11 -> row 5; nudge only if clipping top/bottom
    shift_y = -6
    if max_y + shift_y > 7:
        shift_y -= (max_y + shift_y - 7)
    if min_y + shift_y < 0:
        shift_y += (0 - (min_y + shift_y))

    if ink_h <= 8:
        for x, y in pts:
            nx = map_x(x)
            ny = y + shift_y
            if 0 <= nx < 8 and 0 <= ny < 8:
                tile_px[ny][nx] = 1
    else:
        for x, y in pts:
            nx = map_x(x)
            ny = min(7, int(round((y - min_y) * 7 / (ink_h - 1))))
            if 0 <= nx < 8 and 0 <= ny < 8:
                tile_px[ny][nx] = 1

    # Pack 8x8 4bpp tile (color 0xF = crisp white foreground, 0 = transparent)
    raw = bytearray(32)
    for y in range(8):
        for x in range(8):
            if tile_px[y][x]:
                idx = y * 4 + x // 2
                if x % 2 == 0:
                    raw[idx] |= 0x0F
                else:
                    raw[idx] |= 0xF0
    return bytes(raw), max(1, min(out_w, 8))


def sjis_to_dialog_offset(rom, code):
    """Compute exact ROM offset in 0x810000 for single-byte code (0x20..0x7E or 0xA1..0xDD)."""
    if 0x20 <= code <= 0x7E:
        u16 = struct.unpack_from("<H", rom, ASCII_SJIS_TABLE + (code - 0x20) * 2)[0]
    elif 0xA1 <= code <= 0xDD:
        u16 = struct.unpack_from("<H", rom, KANA_SJIS_TABLE + (code - 0xA1) * 2)[0]
    else:
        raise ValueError(f"Unsupported code: 0x{code:02x}")
    hi = u16 & 0xFF
    lo = (u16 >> 8) & 0xFF
    r1 = (hi - 0x81) if hi <= 0x87 else (hi - 0x85)
    idx = (r1 * 3) * 64 + lo - 0x40
    return DIALOG_FONT_BASE + idx * 32


def patch_code_for_extended_codes(rom):
    """Patch both VWF engines to support codes 0x20..0xDF seamlessly."""
    # 1) Dialogue VWF width lookup (0x080ACC80):
    #    0x080ACC92: beq #0x80accc4 -> bge #0x80accc6 (0xDA18)
    #    0x080ACC94: bge #0x80accea -> nop (0x46C0)
    #    0x080ACCF0: pointer 0x0880BC00 -> 0x0883FE20 (192-byte table)
    assert rom[0x0ACC90:0x0ACC96] == bytes([0xA1, 0x2B, 0x17, 0xD0, 0x29, 0xDA]), \
        f"Unexpected bytes at 0x0ACC90: {rom[0x0ACC90:0x0ACC96].hex()}"
    rom[0x0ACC92:0x0ACC96] = bytes([0x18, 0xDA, 0xC0, 0x46])
    struct.pack_into("<I", rom, 0x0ACCF0, 0x08000000 + EXT_DIALOG_W)

    # 2) Menu 8x8 VWF routines (0x080AEA90..0x080AED38):
    #    Extend cmp rX, #0x5F -> cmp rX, #0xBF (covers 0x20..0xDF)
    for off, expected in [
        (0x0AEAA6, bytes([0x5F, 0x2A])),  # cmp r2, #0x5f
        (0x0AEAC8, bytes([0x5F, 0x2B])),  # cmp r3, #0x5f
        (0x0AEB3A, bytes([0x5F, 0x2A])),  # cmp r2, #0x5f
        (0x0AEBA4, bytes([0x5F, 0x2D])),  # cmp r5, #0x5f
    ]:
        assert rom[off:off + 2] == expected, f"Unexpected at 0x{off:06x}: {rom[off:off+2].hex()}"
        rom[off] = 0xBF

    #    Redirect menu width/offset/tile pointers to extended tables
    for off in (0x0AEAB8, 0x0AEB5C, 0x0AED30):
        assert struct.unpack_from("<I", rom, off)[0] == 0x0880BD40
        struct.pack_into("<I", rom, off, 0x08000000 + EXT_MENU_W)
    for off in (0x0AEAD8, 0x0AED38):
        assert struct.unpack_from("<I", rom, off)[0] == 0x0880BDA0
        struct.pack_into("<I", rom, off, 0x08000000 + EXT_MENU_X)
    assert struct.unpack_from("<I", rom, 0x0AED34)[0] == 0x0600C000
    struct.pack_into("<I", rom, 0x0AED34, 0x08000000 + EXT_MENU_TILES)

    # 3) Disable English letter-pair kerning (0x080AD7F4 dialogue, 0x080AD884 menu)
    #    which otherwise subtracts -1/-2px on ASCII pairs reused by Arabic (e.g. 'آدا').
    #    Thumb: movs r0, #0 (0x2000); bx lr (0x4770)
    rom[0x0AD7F4:0x0AD7F8] = bytes([0x00, 0x20, 0x70, 0x47])
    rom[0x0AD884:0x0AD888] = bytes([0x00, 0x20, 0x70, 0x47])


def render_previews(grids_by_code, widths_by_code):
    """Generate crisp 1:1 preview sheet and sample Arabic sentences."""
    # 1) Glyph sheet (16 columns, 16x16 cells, 2x zoom)
    items = sorted(grids_by_code.items())
    cols = 16
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 16, rows * 16), (255, 255, 255))
    for i, (code, grid) in enumerate(items):
        cx, cy = (i % cols) * 16, (i // cols) * 16
        for y in range(len(grid)):
            for x in range(16):
                if grid[y][x]:
                    sheet.putpixel((cx + x, cy + y), (0, 0, 0))
    os.makedirs(os.path.dirname(PREVIEW_SHEET), exist_ok=True)
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(PREVIEW_SHEET)

    # 2) Sample dialogue words preview (yellow ND2 dialogue background, 3x zoom)
    samples = [
        "آدا، إن استمر هذا ستفنى الشجرة العظيمة...",
        "لا، العالم نفسه سيدمر حتماً!",
        "هؤلاء الأبطال أنقذوا عوالم أخرى من قبل.",
        "يصعب تصديق أن هذا يفوق حتى حدود مهاراتهم.",
    ]
    canvas = Image.new("RGB", (260, len(samples) * 20 + 12), (255, 238, 0))
    for li, text in enumerate(samples):
        enc = encode(text, use_al_spacer=False)
        x_cur = 8
        y_base = 6 + li * 20
        for b in enc:
            if b in grids_by_code:
                g = grids_by_code[b]
                for y in range(len(g)):
                    for x in range(16):
                        if g[y][x] and x_cur + x < canvas.width:
                            canvas.putpixel((x_cur + x, y_base + y), (0, 0, 0))
                x_cur += widths_by_code[b]
            elif b == 0x20:
                x_cur += 5
            elif b == 0x2E:
                for dx in range(2):
                    if x_cur + dx < canvas.width:
                        canvas.putpixel((x_cur + dx, y_base + 10), (0, 0, 0))
                x_cur += 3
            elif b == 0x21:
                for dy in range(3, 9):
                    canvas.putpixel((x_cur + 1, y_base + dy), (0, 0, 0))
                canvas.putpixel((x_cur + 1, y_base + 10), (0, 0, 0))
                x_cur += 4
    os.makedirs(os.path.dirname(PREVIEW_SAMPLE), exist_ok=True)
    canvas.resize((canvas.width * 3, canvas.height * 3), Image.NEAREST).save(PREVIEW_SAMPLE)


def main():
    build_dictionary()
    gs_bin = open(GS_FONT_BIN, "rb").read()
    rom = bytearray(open(ENG, "rb").read())
    if len(rom) < ROM_EXT_SIZE:
        rom.extend(bytes(ROM_EXT_SIZE - len(rom)))

    # Initialize extended tables with original ASCII values
    dialog_w = bytearray([4] * 192)
    dialog_w[:96] = rom[OLD_DIALOG_W:OLD_DIALOG_W + 96]
    # Make word space 4+1 = 5px so word breaks are clearly wider than 1-2px non-connecting gaps
    dialog_w[0] = 4

    menu_w = bytearray([4] * 192)
    menu_w[:96] = rom[OLD_MENU_W:OLD_MENU_W + 96]

    menu_x = bytearray([0] * 192)
    menu_x[:96] = rom[OLD_MENU_X:OLD_MENU_X + 96]

    # Copy original 8x8 tiles (0x00..0x7F -> indices 0x00..0x6F) into EXT_MENU_TILES
    # Note: tile_idx = code - 0x10, so code 0x20 = tile 0x10 (offset 0x200, must be 0 for fast path)
    rom[EXT_MENU_TILES:EXT_MENU_TILES + 128 * 32] = rom[OLD_MENU_FONT_MAIN:OLD_MENU_FONT_MAIN + 128 * 32]
    # Ensure tile 0x10 (space) is all zeros
    rom[EXT_MENU_TILES + 0x10 * 32:EXT_MENU_TILES + 0x11 * 32] = bytes(32)

    hamza_gs = next(r["gs_code"] for r in CODE_TO_INFO.values() if r["key"] == "hamza")

    grids_by_code = {}
    widths_by_code = {}

    for nd2_code, rec in sorted(CODE_TO_INFO.items()):
        assert nd2_code not in PRESERVED_ASCII
        if rec["synth"] == "wawH":
            w, grid = synthesize_waw_hamza(gs_bin, rec["gs_code"], hamza_gs)
        else:
            w, grid = read_gs_bitmap(gs_bin, rec["gs_code"])

        pad_l, pad_r, y_shift = compute_side_bearings(rec)
        # Keep shifted grid for crisp 1:1 preview rendering
        shifted_grid = [[0] * 16 for _ in range(16)]
        for y in range(1, 15):
            ny = y - 1 + y_shift
            if 0 <= ny < 16:
                for x in range(16):
                    if grid[y][x] and 0 <= x + pad_l < 16:
                        shifted_grid[ny][x + pad_l] = 1
        adv_w = min(15, w + pad_l + pad_r)
        grids_by_code[nd2_code] = shifted_grid
        widths_by_code[nd2_code] = adv_w

        # 1) Write 16x16 1bpp Dialogue glyph at its exact 0x810000 slot
        d_off = sjis_to_dialog_offset(rom, nd2_code)
        rom[d_off:d_off + 32] = gs_grid_to_nd2_dialog_tile(grid, pad_l=pad_l, y_shift=y_shift)
        # Dialogue engine does (signed_width + 1), so store (adv_w - 1) for exact advance!
        dialog_w[nd2_code - 0x20] = max(0, adv_w - 1)

        # 2) Write 8x8 4bpp Menu glyph into EXT_MENU_TILES (and old 0x80C000 if < 0x80)
        m_tile, m_w = gs_grid_to_nd2_menu_8x8(grid, w)
        t_idx = nd2_code - 0x10
        rom[EXT_MENU_TILES + t_idx * 32:EXT_MENU_TILES + (t_idx + 1) * 32] = m_tile
        if nd2_code <= 0x7F:
            rom[OLD_MENU_FONT_MAIN + (nd2_code - 0x10) * 32:OLD_MENU_FONT_MAIN + (nd2_code - 0x10) * 32 + 32] = m_tile
            rom[OLD_MENU_FONT_SMALL + (nd2_code - 0x0C) * 32:OLD_MENU_FONT_SMALL + (nd2_code - 0x0C) * 32 + 32] = m_tile
        menu_w[nd2_code - 0x20] = max(0, m_w - 1)
        menu_x[nd2_code - 0x20] = 0

    # Write width/offset tables
    rom[EXT_DIALOG_W:EXT_DIALOG_W + 192] = dialog_w
    rom[OLD_DIALOG_W:OLD_DIALOG_W + 96] = dialog_w[:96]

    rom[EXT_MENU_W:EXT_MENU_W + 192] = menu_w
    rom[OLD_MENU_W:OLD_MENU_W + 96] = menu_w[:96]

    rom[EXT_MENU_X:EXT_MENU_X + 192] = menu_x
    rom[OLD_MENU_X:OLD_MENU_X + 96] = menu_x[:96]

    # Patch VWF routines for extended 0x20..0xDF range
    patch_code_for_extended_codes(rom)

    open(OUT, "wb").write(rom)
    render_previews(grids_by_code, widths_by_code)
    print(f"wrote {OUT} ({len(rom)} bytes), {len(CODE_TO_INFO)} Golden Sun Rooyin glyphs")
    print(f"preview sheet:  {PREVIEW_SHEET}")
    print(f"preview sample: {PREVIEW_SAMPLE}")


if __name__ == "__main__":
    main()
