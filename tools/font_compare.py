"""Compare candidate pixel fonts for 8x8 Arabic rendering."""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from glyph_codec import visual_of

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = {
    "PixelAE": r"C:\Users\reva4\Documents\Default Project\crisis-beat-arabic\tools\fonts\PixelAE-Bold.ttf",
    "Rooyin": r"C:\Users\reva4\Desktop\game\Games\game\GS_Arabic_Final\fonts\RooyinFree-Regular.ttf",
    "Arabixel": r"C:\Users\reva4\Desktop\game\Games\game\GS_Arabic_Arabixel\fonts\Arabixel-Basic.ttf",
    "Unixel": r"C:\Users\reva4\Desktop\game\Games\game\GS_Arabic_Unixel\fonts\Unixel-Regular.ttf",
    "SorenaPixel": r"C:\Users\reva4\Desktop\game\Games\game\GS_Arabic_Sorena\fonts\Sorena-Pixel.ttf",
}

TEXT = "الشجرة العملاقة ستنقذ العالم"
OUT = os.path.join(ROOT, "build", "sandbox", "font_compare.png")
cell = 16
sheet = Image.new("RGB", (cell * 40, cell * len(FONTS)), (15, 15, 15))
for row, (name, path) in enumerate(FONTS.items()):
    try:
        font = ImageFont.truetype(path, 8)
    except Exception as e:
        print(name, "fail", e)
        continue
    vis = visual_of(TEXT)
    x = 0
    for ch in vis:
        box = font.getbbox(ch)
        if box[2] > box[0] and box[3] > box[1]:
            ink = Image.new("L", (32, 32), 0)
            ImageDraw.Draw(ink).text((8 - box[0], 8 - box[1]), ch, font=font, fill=255)
            bb = ink.getbbox()
            if bb:
                small = ink.crop(bb)
                h = min(small.height, 8)
                small = small.crop((0, small.height - h, small.width, small.height))
                for yy in range(h):
                    for xx in range(min(small.width, 8)):
                        if small.getpixel((xx, yy)) > 90:
                            sheet.putpixel((row * 0 + x + xx, row * cell + yy), (255, 255, 255))
        x += 7
    print(name, "bbox(range)", font.getbbox("ا"), font.getbbox("ب"))
sheet.save(OUT)
print(OUT)
