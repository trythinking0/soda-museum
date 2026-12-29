"""Generate two original, stylized wrap textures for the shared Blender shell."""
import math
import os
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

assets = Path(__file__).resolve().parents[1] / "assets"
fonts = "/System/Library/Fonts/Supplemental/"
bold = os.getenv("COLA_BOLD", fonts + "Arial Black.ttf")
script = os.getenv("COLA_SCRIPT", fonts + "SnellRoundhand.ttc")
N = 4096
white = "#fffdf6"


def lettering(canvas, text, xy, size, color=white, italic=False, turn=0):
    font = ImageFont.truetype(script if italic else bold, 400,
                              index=int(os.getenv("COLA_FACE", "2")) if italic else 0)
    box = font.getbbox(text)
    mask = Image.new("L", (box[2] - box[0] + 50, box[3] - box[1] + 50))
    ImageDraw.Draw(mask).text((25-box[0], 25-box[1]), text, font=font, fill=255)
    mask = mask.crop(mask.getbbox()).resize(size, Image.Resampling.LANCZOS)
    if turn:
        mask = mask.rotate(turn, expand=True)
    canvas.paste(color, (xy[0]-mask.width//2, xy[1]-mask.height//2,
                        xy[0]-mask.width//2+mask.width,
                        xy[1]-mask.height//2+mask.height), mask)


def finish(canvas, brand):
    # A second print faces the rear. Offset before painting to cross the UV seam.
    canvas = ImageChops.offset(canvas, N//2, 0)
    lettering(canvas, brand, (2048, 2050), (1210, 360), italic=brand=="Coca-Cola")
    lettering(canvas, "330 mL", (2048, 3490), (245, 58))
    return ImageChops.offset(canvas, N//2, 0)


red = Image.new("RGB", (N,N), "#e2081c")
pen = ImageDraw.Draw(red)
for x in range(N):
    phase = x*math.tau/N
    y = 3160 + 300*math.sin(phase*2+.7) + 60*math.cos(phase*3)
    width = 38 + 180*(.5+.5*math.sin(phase*2+1.6))
    pen.line((x,y,x,y+width),fill=white)
    pen.line((x,y+width+28,x,y+width+36),fill="#ffaea5")
lettering(red,"ORIGINAL TASTE",(2048,410),(784,78))
lettering(red,"Coca-Cola",(2048,1740),(2250,1100),italic=True,turn=90)
lettering(red,"330 mL",(2048,3650),(260,62))
finish(red,"Coca-Cola").save(assets/"cola.png")

blue = Image.new("RGB", (N,N), "#0748cc")
ink = "#070b17"
# Project the roundel onto the cylinder so it reads as a circle from the front.
pen = ImageDraw.Draw(blue)
for x in range(1100, 2997):
    u = 652*math.sin((x-2048)/652)
    for radius, color in [(617,ink),(570,white),(541,"#e71c32")]:
        if abs(u)>radius: continue
        dy = math.sqrt(radius**2-u**2)
        top, bottom = 1930-1.29*dy, 1930+1.29*dy
        if radius!=541:
            pen.line((x,top,x,bottom),fill=color)
        else:
            wave=56*math.sin(u*math.pi/541)
            pen.line((x,top,x,max(top,1930-1.29*(175+wave))),fill=color)
            pen.line((x,min(bottom,1930+1.29*(175-wave)),x,bottom),fill="#073fbf")
lettering(blue,"PEPSI",(2048,1930),(1190,270),ink)
lettering(blue,"330 mL",(2048,3630),(260,62))
finish(blue,"PEPSI").save(assets/"pepsi.png")
