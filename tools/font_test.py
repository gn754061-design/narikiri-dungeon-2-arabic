import os
import unicodedata
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = r"C:\Users\reva4\Documents\Default Project\crisis-beat-arabic\tools\fonts\PixelAE-Bold.ttf"
chars = list("ابتثجحخدذرزسشصضطظعغفقكلمنهوي")


def base_form(ch):
    return ch


for size in (8, 9, 10, 11):
    font = ImageFont.truetype(FONT, size)
    sheet = Image.new("RGB", (16 * 16, 4 * 16), (20, 20, 20))
    for i, ch in enumerate(chars):
        box = font.getbbox(ch)
        ink = Image.new("L", (32, 32), 0)
        ImageDraw.Draw(ink).text((8 - box[0], 8 - box[1]), ch, font=font, fill=255)
        bb = ink.getbbox()
        if not bb:
            continue
        small = ink.crop(bb)
        ox = (16 - small.width) // 2
        oy = 16 - small.height - 2
        for y in range(small.height):
            for x in range(small.width):
                if small.getpixel((x, y)) > 100:
                    sheet.putpixel(((i % 16) * 16 + ox + x, (i // 16) * 16 + oy + y), (255, 255, 255))
    p = os.path.join(ROOT, "build", "sandbox", f"font_test_{size}.png")
    sheet.save(p)
    print(p)
