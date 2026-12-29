"""Generate the Portuguese 330 mL Sabor Original wrap for the shared can.

Run with Pillow, resvg-py and qrcode. All lengths are in millimetres.
The © / trademark ownership of the brand stays with The Coca-Cola Company.
The SVG is from https://commons.wikimedia.org/wiki/File:Coca-Cola_logo.svg
(marked public domain by Wikimedia Commons). Render the mark in opaque white.

References for this illustrative reconstruction:
- https://www.coca-cola.com/pt/pt/brands/coca-cola (2026 Icon front)
- https://www.auchan.pt/pt/bebidas-e-garrafeira/refrigerantes/refrigerantes-colas/refrigerante-com-gas-coca-cola-original-0.33l-%28sdr%29/4014663.html
- https://ireland.apollo.olxcdn.com/v1/files/h8kxadwtvhqp1-PT/image (earlier
  Portuguese 330 mL declaration, can values and recycling panel)
- https://trade.zipwieczorek.pl/product-eng-28927-Coca-Cola-330-ml-CAN-SLEEK-DRS.html
  (European wave, script and side treatment).
No stock can photograph, photographed highlights or fixed condensation.
"""
import io
import math
import os
from pathlib import Path

import qrcode
import resvg_py
from PIL import Image, ImageChops, ImageDraw, ImageFont

TOOLS = Path(__file__).resolve().parent
N = 8192
X = N / (58 * math.pi)
Y = N / 141
RED = "#e10916"
WHITE = "#fffcf6"
BLACK = "#16151a"
FONTS = Path("/System/Library/Fonts/Supplemental")
BOLD = os.getenv("COLA_BOLD", str(FONTS / "Arial Bold.ttf"))
CONDENSED = os.getenv("COLA_NARROW", str(FONTS / "Arial Narrow Bold.ttf"))
EAN = "5000112686104"
BRAND_URL = "https://www.coca-cola.com/pt/pt/brands/coca-cola"


def xy(x, y):
    return round(N / 2 + x * X), round(y * Y)


def resize(mask, width, height, vertical=False):
    if vertical:
        mask = mask.transpose(Image.Transpose.ROTATE_90)
    return mask.resize((round(width*X), round(height*Y)), Image.Resampling.LANCZOS)


def stamp(mask, x, y, width, height, color=WHITE, vertical=False, left=False):
    mask = resize(mask, width, height, vertical)
    u, v = xy(x if left else x-width/2, y-height/2)
    print_area.paste(color, (u, v, u+mask.width, v+mask.height), mask)


def text(value, x, y, width, height, *, font=CONDENSED, color=WHITE,
         vertical=False, left=False, tracking=0):
    face = font_cache[font]
    offsets = []
    position = 12
    for glyph in value:
        offsets.append(position)
        position += face.getlength(glyph) + tracking
    mask = Image.new("L", (math.ceil(position)+12, 340))
    brush = ImageDraw.Draw(mask)
    for x0, glyph in zip(offsets, value):
        brush.text((x0, 256), glyph, 255, font=face, anchor="ls")
    stamp(mask.crop(mask.getbbox()), x, y, width, height, color, vertical, left)


def box(x1, y1, x2, y2, color=WHITE, radius=0):
    rect = (*xy(x1, y1), *xy(x2, y2))
    pen.rounded_rectangle(rect, radius=round(radius*X), fill=color)


def stroke(points, width=.14, color=WHITE):
    pen.line([xy(x, y) for x, y in points], fill=color,
             width=max(1, round(width*X)), joint="curve")


def logo(x, y, width, height, vertical=False):
    stamp(mark, x, y, width, height, vertical=vertical)


def register(x, y, size):
    radius = size / 2
    pen.ellipse((*xy(x-radius, y-radius), *xy(x+radius, y+radius)),
                outline=WHITE, width=round(.085*size*X))
    text("R", x, y, size*.40, size*.51, font=BOLD, vertical=True)


def front():
    # The script reads from the base toward the lid. The wave tapers at the
    # shoulder then bends away from the viewer before widening at the foot.
    wave = []
    for row in range(N):
        t = row / (N-1)
        bend = (1-math.cos(math.pi*t)) / 2
        inner = 14.7+6.6*bend + 20*math.sin(math.pi*t)**1.68
        width = 8.5+9.3*bend-2.6*math.sin(2*math.pi*t)
        wave.append((round(N/2+inner*X), round(N/2+(inner+width)*X)))
    for row, (start, end) in enumerate(wave):
        pen.line((start, row, end, row), fill=WHITE)
    logo(-4.65, 69.85, 42.8, 126.0, vertical=True)
    register(14.55, 16.75, 3.04)
    text("SABOR ORIGINAL", 22.4, 69.6, 3.55, 44.7,
         vertical=True, tracking=43, font=BOLD)


def nutrition():
    # Per-can values use the printed declaration, including label rounding.
    rows = [
        ("Energia", "180 kJ/42 kcal", "594 kJ/139 kcal", "7%"),
        ("Lípidos", "0 g", "0 g", "0%"),
        ("dos quais saturados", "0 g", "0 g", "0%"),
        ("Hidratos de carbono", "10,6 g", "35 g", "13%"),
        ("dos quais açúcares", "10,6 g", "35 g", "39%"),
        ("Proteínas", "0 g", "0 g", "0%"),
        ("Sal", "0 g", "0 g", "0%"),
    ]
    box(-25.8, 44.2, 25.8, 83.8, radius=.95)
    box(-25.57, 48.8, 25.57, 83.57, RED, radius=.65)
    text("INFORMAÇÃO NUTRICIONAL", 0, 46.57, 31.7, 2.92, color=RED)
    for x in (-5.85, 6.42, 19.9):
        stroke([(x, 48.66), (x, 83.66)], .19)
    stroke([(-25.7, 53.4), (25.7, 53.4)], .18)
    for x, label, width in [(.29, "100 ml", 6.6), (13.16, "330 ml", 6.6),
                             (22.75, "%*", 3.38)]:
        text(label, x, 51.08, width, 2.6)
    for j, (label, a, b, daily) in enumerate(rows):
        y = 55.74 + j*4.265
        inset = .9 if j in (2, 4) else 0
        text(label, -24.98 + inset, y, min(18.14-inset, len(label)*1.063),
             2.54 if j not in (2, 4) else 2.34, left=True)
        for value, right, limit in [(a, 5.85, 11.18), (b, 19.33, 12.35), (daily, 25.09, 4.65)]:
            w = min(limit, len(value)*1.095)
            text(value, right-w, y, w, 2.44 if j else 2.31, left=True)
    text("*Dose de referência para um adulto médio", -25.6, 86.43,
         44.72, 2.16, left=True)
    text("(8 400 kJ / 2 000 kcal).", -25.6, 89.68, 23.88, 2.14, left=True)


def ean13():
    # Build exactly the EAN-13 assigned to the Portuguese 330 mL SDR listing.
    assert sum(int(d)*(3 if j % 2 else 1) for j,d in enumerate(EAN)) % 10 == 0
    left = ("0001101", "0011001", "0010011", "0111101", "0100011",
            "0110001", "0101111", "0111011", "0110111", "0001011")
    parity = ("LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG",
              "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL")
    invert = str.maketrans("01", "10")
    bits = "101"
    for digit, kind in zip(EAN[1:7], parity[int(EAN[0])]):
        code = left[int(digit)]
        bits += code if kind == "L" else code.translate(invert)[::-1]
    bits += "01010"+"".join(left[int(d)].translate(invert) for d in EAN[7:])+"101"
    # Quarter turn, with the human readable numerals running up the right edge.
    box(29.3, 15.1, 51.3, 53.25)
    for col, bit in enumerate(bits):
        if bit == "1":
            y = 49.58-col*.335
            guard = col < 3 or 45 <= col < 50 or col >= 92
            box(31.3, y-.335, 48.2 if guard else 46.8, y, BLACK)
    for c, digit in enumerate(EAN):
        i = -7 if c == 0 else (6.5 + 7*(c-1) + (5 if c>6 else 0))
        text(digit, 48.95, 49.58-.335*i, 2.69, 1.68,
             font=BOLD, color=BLACK, vertical=True)


def side_panels():
    # The QR links to the product page, not to an invented promotion.
    box(-51.5, 12.0, -31.3, 58.2, radius=9.9)
    code = qrcode.QRCode(box_size=16, border=2)
    code.add_data(BRAND_URL)
    code.make(fit=True)
    mask = code.make_image(fill_color="white", back_color="black").convert("L")
    stamp(mask, -41.4, 36.2, 18.9, 18.9, BLACK)
    logo(-41.4, 21.3, 15.9, 5.15)
    # Red ink on the white lozenge.
    stamp(mark, -41.4, 21.3, 15.9, 5.15, RED)
    text("SABE", -41.4, 48.65, 9.0, 2.6, color=BLACK, font=BOLD)
    text("MAIS", -41.4, 52.15, 8.6, 2.62, color=BLACK, font=BOLD)
    ean13()
    # Vertical recycling callout and reference intake tab.
    text("RECICLA-ME", 43.0, 90.5, 5.3, 52.7, font=BOLD, vertical=True, tracking=10)
    text("100% RECICLÁVEL", 49.0, 90.5, 2.05, 29.45, font=BOLD, vertical=True)
    box(30.8, 103.35, 38.1, 126.6, radius=3.65)
    text("330 ml", 34.45, 107.75, 5.82, 1.57, color=RED)
    text("594 kJ", 34.45, 111.05, 5.49, 1.65, color=RED)
    text("139 kcal", 34.45, 114.2, 6.5, 1.74, color=RED)
    stroke([(31, 116.9), (38, 116.9)], .17, RED)
    text("7%*", 34.45, 120.7, 5.22, 2.55, color=RED)
    text("100 ml: 180 kJ / 42 kcal", 41.52, 124.02, 19.92, 1.67)


def back():
    logo(-14.35, 13.95, 22.4, 7.03)
    text("SABOR ORIGINAL", -14.44, 19.71, 20.86, 1.82, font=BOLD, tracking=12)
    text("330 ml", 10.77, 16.2, 21.44, 6.32)
    text("℮", 23.41, 16.75, 3.75, 3.71, font=BOLD)
    text("REFRIGERANTE DE EXTRATOS VEGETAIS", 0, 25.71, 51.45, 2.58, font=BOLD)
    for j, line in enumerate(["Ingredientes: água, açúcar, dióxido de carbono,",
                              "corante: caramelo E-150d, acidificante: ácido",
                              "fosfórico e aromas naturais (incluindo cafeína)."]):
        text(line, -25.54, 30.87+j*4.28, 51.12, 2.97, left=True)
    nutrition()
    for i, line in enumerate(["Servir fresco. Conservar em lugar fresco e seco,",
                              "protegido da luz solar e de odores fortes.",
                              "Consumir de preferência antes de: ver a base."]):
        text(line, -25.57, 95.48+i*3.59, len(line)*1.065, 2.38, left=True)
    stroke([(-25.58, 106.3), (25.58, 106.3)], .17)
    for i, line in enumerate(["Coca-Cola Europacific Partners", "Portugal Unipessoal, Lda.",
                              "Quinta da Salmoura · Cabanas", "2929-504 Azeitão · Portugal"]):
        text(line, -25.55, 110.58+i*3.51, len(line)*1.04, 2.27, left=True)
    text("coca-cola.com", -25.55, 126.0, 19.8, 2.39, left=True, font=BOLD)
    # Aluminum identification triangle with separate directional arrows.
    corners = [(17.0, 108.0), (25.0, 121.26), (9.0, 121.26)]
    for j, (x, y) in enumerate(corners):
        x1, y1 = corners[(j+1)%3]
        dx, dy = x1-x, y1-y
        stroke([(x+.11*dx,y+.11*dy),(x+.82*dx,y+.82*dy)], .88)
        pen.polygon([xy(x+.93*dx,y+.93*dy),
                     xy(x+.74*dx+.086*dy,y+.74*dy-.086*dx),
                     xy(x+.74*dx-.086*dy,y+.74*dy+.086*dx)],WHITE)
    text("41", 17.0, 116.63, 3.95, 3.14)
    text("ALU", 17.0, 124.49, 6.49, 2.77, font=BOLD)
    side_panels()


if __name__ == "__main__":
    font_cache = {name: ImageFont.truetype(name, 225) for name in {BOLD, CONDENSED}}
    wording = resvg_py.svg_to_bytes(svg_path=str(TOOLS / "coke-wordmark.svg"), width=7900)
    mark = Image.open(io.BytesIO(wording)).getchannel("A")
    print_area = Image.new("RGB", (N,N), RED)
    pen = ImageDraw.Draw(print_area)
    front()
    print_area = ImageChops.offset(print_area, N//2, 0)
    pen = ImageDraw.Draw(print_area)
    back()
    ImageChops.offset(print_area, -N//2, 0).save(TOOLS.parent / "assets" / "cola.png")
