"""Generate the regular Pepsi 330 mL Ukrainian wrap. Run with Python 3 + Pillow.

Product reference, views 001–004 and 016–017, EAN 4823063126878:
https://products.pepsico.ua/products/pepsi-cola-033l-zbsleek-1-24-uacp
The emblem, type, barcode and symbols are procedural. No photo is composited.
Set PEPSI_FONT / PEPSI_BOLD to regular and bold Cyrillic-capable TrueType files
to override the local defaults. The output is an illustrative reconstruction.
"""

from functools import lru_cache
import math
import os
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

SIZE = 8192
RADIUS = 29
KX = SIZE / (RADIUS * math.tau)
KY = SIZE / 141
BLUE, INK, WHITE = "#0947b7", "#060810", "#fffefd"
RED, NAVY = "#e00728", "#183678"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "pepsi.png"


@lru_cache(maxsize=2)
def typeface(bold):
    apple = Path("/System/Library/Fonts/Supplemental")
    paths = [
        os.getenv("PEPSI_BOLD" if bold else "PEPSI_FONT"),
        apple / ("Arial Bold.ttf" if bold else "Arial.ttf"),
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in filter(None, paths):
        try:
            return ImageFont.truetype(str(path), 130)
        except OSError:
            pass
    raise FileNotFoundError("Set PEPSI_FONT and PEPSI_BOLD to Cyrillic-capable fonts")


def lettering(im, text, x, y, w, h, bold=False, vertical=False, color=WHITE):
    """Fit print outlines to a physical bounding box in millimeters."""
    font = typeface(bold)
    l, t, r, b = font.getbbox(text)
    mask = Image.new("L", (r-l, b-t))
    ImageDraw.Draw(mask).text((-l, -t), text, font=font, fill=255)
    mask = mask.crop(mask.getbbox())
    if vertical:
        mask = mask.transpose(Image.Transpose.ROTATE_90)
    mask = mask.resize((round(w*KX), round(h*KY)), Image.Resampling.LANCZOS)
    px, py = round(SIZE/2+x*KX), round(y*KY)
    im.paste(color, (px, py, px+mask.width, py+mask.height), mask)


def bezier(*segments):
    """Sample a sequence of line and cubic Bézier segments."""
    pts = []
    for segment in segments:
        if len(segment) == 2:
            pts.append(segment)
        else:
            x, y = pts[-1]
            a, b, c, d, e, f = segment
            for i in range(1, 81):
                t = i / 80
                s = 1-t
                pts.append((s**3*x+3*s*s*t*a+3*s*t*t*c+t**3*e,
                            s**3*y+3*s*s*t*b+3*s*t*t*d+t**3*f))
    return pts


def globe(im, cx, cy, radius, front=False):
    """Custom wordmark and two waves, with cylindrical compensation on the face."""
    pen = ImageDraw.Draw(im)

    def xy(x, y):
        dx = (x-339) / 379
        if front:
            # Inverse cylinder projection at the front camera's 620 mm distance.
            # Correct both axes for perspective so the printed circle stays round.
            ratio = RADIUS / 620
            projected = dx * radius / RADIUS
            theta = math.asin(projected / math.hypot(1, projected * ratio))
            theta -= math.atan(projected * ratio)
            mx = theta * RADIUS
            radius_scale = 1 - ratio * math.cos(theta)
        else:
            mx = dx*radius
            radius_scale = 1
        return round(SIZE/2+(cx+mx)*KX), round((cy+(y-432)*radius*radius_scale/379)*KY)

    def shape(fill, *parts):
        pen.polygon([xy(x, y) for x, y in bezier(*parts)], fill)

    for r, col in [(379, INK), (364, WHITE)]:
        pen.polygon([xy(339+r*math.cos(i*math.tau/960),
                        432+r*math.sin(i*math.tau/960)) for i in range(960)], col)
    shape(RED, (28, 298), (80, 177, 200, 93, 339, 93),
          (478, 93, 598, 177, 650, 298), (447, 229, 233, 370, 28, 298))
    shape(NAVY, (28, 568), (231, 638, 447, 495, 650, 568),
          (597, 689, 478, 772, 339, 772), (200, 772, 81, 689, 28, 568))

    for x in (25, 314):
        shape(INK, (x,362), (x+76,362), (x+111,362,x+134,377,x+134,408),
              (x+134,441,x+112,451,x+89,460), (x+48,475),
              (x+48,501), (x,501))
        shape(WHITE, (x+48,397), (x+68,397), (x+78,397,x+85,401,x+85,412),
              (x+85,423,x+78,427,x+68,431), (x+48,439))
    shape(INK, (172,362), (294,362), (294,397), (221,397), (221,415),
          (278,415), (278,449), (221,449), (221,466), (295,466),
          (295,501), (172,501))
    shape(INK, (586,393), (581,370,557,359,517,359),
          (478,359,456,377,456,405), (456,454,543,443,543,463),
          (543,476,495,476,486,456), (447,471), (456,496,484,506,524,506),
          (563,506,590,490,590,459), (590,407,504,423,504,404),
          (504,390,540,389,548,408))
    shape(INK, (604,377), (653,360), (653,501), (604,501))


def ean(im, x, y, digits):
    """EAN-13, oriented bottom to top as on the rear panel."""
    assert len(digits)==13 and sum(int(d)*(1 if i%2==0 else 3)
                                   for i,d in enumerate(digits))%10==0
    left = ("0001101","0011001","0010011","0111101","0100011",
            "0110001","0101111","0111011","0110111","0001011")
    right = [s.translate(str.maketrans("01", "10")) for s in left]
    parity = ("LLLLLL","LLGLGG","LLGGLG","LLGGGL","LGLLGG",
              "LGGLLG","LGGGLL","LGLGLG","LGLGGL","LGGLGL")
    middle = "".join(left[int(c)] if flag=="L" else right[int(c)][::-1]
                     for c,flag in zip(digits[1:7],parity[int(digits[0])]))
    bits = "101"+middle+"01010"+"".join(right[int(c)] for c in digits[7:])+"101"
    w, h = 30.3, 38.5
    def point(dx,dy):
        return (round(SIZE/2+(x+dx)*KX), round((y+h-dy)*KY))
    pen = ImageDraw.Draw(im)
    pen.rectangle([point(0,h),point(w,0)], WHITE)
    for i, bit in enumerate(bits):
        if bit=="1":
            size = w-1.6 if i<3 or 45<=i<50 or i>91 else w-3.85
            pen.rectangle([point(.37,3.8+(i+1)*.34),point(size,3.8+i*.34)], INK)
    for group, offset, length in [(digits[0],.78,1.56),
                                   (" ".join(digits[1:7]),5.29,13.07),
                                   (" ".join(digits[7:]),21.31,13.07)]:
        lettering(im, group, x+w-3.38, y+h-offset-length, 2.64,length,
                  vertical=True, color=INK)
    pen.line([point(w-2.85,36.64),point(w-1.65,37.9),point(w-.46,36.64)],
             fill=INK,width=8)


def side(im):
    """Energy lozenge on the right, left flank unprinted."""
    x = RADIUS*math.radians(73)
    def p(i,j):
        return (round(SIZE/2+(x+i)*KX), round(j*KY))
    pen=ImageDraw.Draw(im)
    pen.line([p(i,j) for i,j in bezier((-4.64,113.1),(-1.65,110.56,1.65,110.56,4.64,113.1),
                                       (4.64,125.0),(2.3,127.6,-2.3,127.6,-4.64,125.0),
                                       (-4.64,113.1))],fill=WHITE,width=31,joint="curve")
    pen.ellipse([p(-3.15,121.5),p(3.15,126.95)], WHITE)
    for string, width, top, height in [
        ("330 мл (ml):",9.55,108.25,1.95), ("93 ккал",6.4,112.6,1.64),
        ("(kcal)",4.9,114.73,1.72), ("395 кДж",6.72,116.85,1.61),
        ("(kJ)",3.28,118.88,1.77), ("5%*",4.18,123.1,2.0),
        ("100 мл (ml):",9.34,128.13,1.84), ("120 кДж (kJ)/28 ккал (kcal)",18.83,130.3,1.73),
        ("330 мл (ml)",18,132.85,4.56)]:
        lettering(im,string,x-width/2,top,width,height,True,
                  color=BLUE if string=="5%*" else WHITE)


def marks(im):
    """Food contact, tidy person, ALU 41 and recycling pictograms."""
    pen=ImageDraw.Draw(im)
    def p(x,y):
        return round(SIZE/2+KX*x),round(KY*y)
    def line(*points,w=.21):
        pen.line([p(*pt) for pt in points], WHITE, round(KX*w), joint="curve")
    def polygon(*points):
        pen.polygon([p(*pt) for pt in points],WHITE)
    pen.ellipse((p(-24,100.16),p(-18.03,106.24)),outline=WHITE,width=8)
    line((-22.67,101.39),(-20.62,101.39),(-20.62,103.14),(-21.61,103.93),
         (-22.67,103.14),(-22.67,101.39))
    line((-21.61,103.9),(-21.61,105.31))
    line((-22.22,105.31),(-21,105.31))
    for dx in [-.3,0,.3]:line((-19.82+dx,101.32),(-19.82+dx,102.9),(-19.82,103.14),w=.13)
    line((-19.82,103.14),(-19.82,105.27))
    line((-16.92,102.79),(-14.35,102.79),(-14.69,106.19),(-16.55,106.19),(-16.92,102.79))
    for i in (0,1,2):
        line((-16.46+.76*i,102.79),(-16.19+.52*i,106.19),w=.14)
        line((-16.75,103.54+i*.85),(-14.49,103.54+i*.85),w=.14)
    pen.ellipse([p(-13.96,100.07),p(-12.86,101.23)],WHITE)
    polygon((-16.45,100.73),(-13.04,101.32),(-12.1,105.99),(-13.34,104.25),(-14.28,106.17),(-14.17,102.09))
    polygon((-16.02,101.48),(-14.99,101.93),(-15.53,102.47),(-16.49,102.13))
    line((-10.48,102.06),(-9.19,100.12),(-8.66,100.09),(-7.49,102.08),w=.33)
    line((-7.03,102.65),(-5.84,104.66),(-6.07,104.92),(-8.49,104.92),w=.33)
    line((-9.31,104.92),(-11.82,104.92),(-11.86,104.5),(-10.89,102.74),w=.33)
    lettering(im,"41",-9.9,102.36,1.95,1.28,True)
    lettering(im,"ALU",-10.37,105.41,2.96,1.09,True)
    pen.ellipse([p(-21.0,107.59),p(-13.38,115.34)],"#8e9098")
    lettering(im,"ПІКЛУЙСЯ ПРО",-22.18,116.38,10.43,1.31,True)
    lettering(im,"ПЛАНЕТУ!",-20.91,118,7.77,1.31,True)
    lettering(im,"023833",-7.85,109.06,1.58,5.81,True,True)
    pen.rectangle([p(-9.7,125.32),p(-5.84,138.39)],"#a1a1a6")
    pen.ellipse([p(-8.9,119.7),p(-6.16,124.15)],outline="#b4b5bc",width=9)
    lettering(im,"CP",-8.48,120.46,1.62,2.87,True,True,"#b4b5bc")
    for a in range(3):
        angle = math.tau*a/3
        def rot(x,y):
            return (-17.21+x*math.cos(angle)-y*math.sin(angle),
                    127.96+x*math.sin(angle)+y*math.cos(angle))
        line(rot(-5.22,-2.56),rot(-3.36,-5.7),rot(-2.39,-6.18),rot(.2,-6.18),w=.72)
        polygon(rot(-.7,-7.29),rot(1.14,-6.18),rot(-.7,-5.07))
    pen.rounded_rectangle([p(-18.73,124.21),p(-15.6,131.35)],radius=34,fill=WHITE)
    pen.ellipse([p(-18.19,124.44),p(-16.13,125.02)],BLUE)
    lettering(im,"УТИЛІЗУЙ",-20.8,134.84,7.03,1.49,True)
    lettering(im,"ВІДПОВІДАЛЬНО",-23.19,136.72,11.67,1.46,True)


def rear(im):
    # Ukrainian copy is condensed, retaining the package's numerical data.
    globe(im,19.15,21.58,7.65)
    labels = [
        "PEPSI-COLA  •  CARBONATED SOFT DRINK",
        "WITH SUGAR AND SWEETENERS",
        "INGREDIENTS",
        "Purified water, sugar, carbon dioxide, colour",
        "(caramel E150d), flavourings, acidity regulator",
        "(phosphoric acid), caffeine and sweeteners",
        "(acesulfame potassium and sucralose).",
        "Поживна цінність у 100 мл (ml) готового напою",
        "Енергетична цінність: 120 кДж (kJ) / 28 ккал (kcal).",
        "Жири: 0 г, у тому числі насичені жирні кислоти: 0 г.",
        "Вуглеводи: 7,0 г, у тому числі цукри: 7,0 г.",
        "Вміст білків: 0 г. Вміст солі: 0,01 г на 100 мл.",
        "*Частку добового споживання розраховано для",
        "дорослої людини: 8400 кДж (kJ) або 2000 ккал (kcal).",
        "Одна банка містить одну порцію об’ємом 330 мл.",
        "Умови зберігання: від 0 °C до 25 °C у місці,",
        "захищеному від впливу прямого сонячного світла.",
        "Виробник — ПрАТ «Карлсберг Україна», м. Запоріжжя,",
        "вул. Василя Стуса, буд. 6, індекс 69123, Україна.",
        "Напій виготовлено для ТОВ «Сандора» з концентрату",
        "компанії «ПепсіКо Інк.» за ліцензією виробника.",
        "Торговельні марки Пепсі, Пепсі-Кола та Пепсі Глоуб",
        "належать компанії «ПепсіКо Інк.».",
        "Інформація про продукт — ТОВ «Сандора»",
        "Україна, 57262, Миколаївська обл., Миколаївський",
        "район, с. Миколаївське. Гаряча лінія: 0 800 300 309.",
        "Дату виготовлення та кінцеву дату споживання",
        "дивіться на денці. Рекомендуємо пити охолодженим.",
        "ДСТУ 4069. Номінальний об’єм напою: 330 мл (ml).",
    ]
    for i, label in enumerate(labels):
        lettering(im,label,-24,30.85+i*2.35,{1:39, 2:17, 6:44, 22:38}.get(i,51.8),
                  1.94 if i<3 else 1.98,i in (0,1,2,7,23))
    lettering(im,"НАПІЙ БЕЗАЛКОГОЛЬНИЙ СИЛЬНОГАЗОВАНИЙ",-29.71,39.29,2.68,52.07,True, True)
    ean(im,-5.2,99.95,"4823063126878")
    marks(im)


def main():
    im = Image.new("RGB",(SIZE,SIZE),BLUE)
    globe(im,0,64.78,28.25,front=True)
    side(im)
    im = ImageChops.offset(im,SIZE//2,0)
    rear(im)
    im = ImageChops.offset(im,SIZE//2,0)
    im.save(OUTPUT,compress_level=4)


if __name__ == "__main__":
    main()
