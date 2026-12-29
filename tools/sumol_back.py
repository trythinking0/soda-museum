"""Reconstruct the PT/ES retail panel, EAN 5601045000434, on the UV seam."""
from math import cos, sin, tau
from PIL import Image, ImageChops, ImageDraw
from pepsi import KX, KY, SIZE, WHITE, ean, lettering


def panel(im):
    im = ImageChops.offset(im, SIZE // 2, 0)
    draw = ImageDraw.Draw(im)
    def p(x,y):
        return round(SIZE/2+x*KX), round(y*KY)
    def rule(x,y,u,v):
        draw.line([p(x,y),p(u,v)], WHITE, width=8)
    def text(t,x,y,w,h=1.96,bold=True):
        lettering(im,t,x,y,w,h,bold)
    # Retain the photographed nutrition values and the order of the ingredients.
    rows = [
        "PT  Refrigerante de laranja (10% de sumo) com açúcar e edulcorantes.",
        "Ingredientes: água gaseificada, sumo e polpa de laranja a partir de",
        "concentrado, açúcar, aromas, reguladores de acidez (ácido cítrico,",
        "ácido málico e citrato de sódio), goma de guar (estabilizador), sorbato",
        "de potássio (conservante), ácido ascórbico (antioxidante), sucralose",
        "e acessulfame K (edulcorantes), concentrado de cenoura.",
        "ES  Refresco con gas y zumo de naranja (10%). Con azúcar y edulcorantes.",
        "Ingredientes: agua carbonatada, zumo y pulpa de naranja a partir de",
        "concentrado, azúcar, aromas, correctores de acidez (ácido cítrico, ácido",
        "málico y citrato de sodio), goma guar (estabilizador), sorbato potásico",
        "(conservador), ácido ascórbico (antioxidante), sucralosa y acesulfamo K",
        "(edulcorantes), concentrado de zanahoria.  Proteger do calor / del calor.",
        "Consumir de preferência antes de / Consumir preferentemente antes de:",
        "ver fundo da lata / ver la base de la lata.",
    ]
    for i,line in enumerate(rows):
        text(line,-30.6,6.4+3.06*i,min(61.2,len(line)*1.02),2.44,i in (0,6))
    for x in [-31,1.3,12.7,23.2,31]:rule(x,50,x,95.3)
    for y in [50,58.4,95.3]:rule(-31,y,31,y)
    text('Declaração nutricional',-30,51.25,28.5,2.7)
    text('Información nutricional',-30,54.95,29.3,2.65)
    text('100 ml',3.2,53,7.8,2.4)
    text('330 ml',14,53,8,2.4)
    text('% IR*',24.3,51.6,5.55)
    text('330 ml',24.2,55,5.7)
    fields=[
        ('Energia / Energía','59 kJ','196 kJ','2'),
        ('','14 kcal','46 kcal',''),
        ('Lípidos / Grasas','<0,5 g','<0,5 g','0'),
        ('  dos quais saturados / saturadas','<0,1 g','<0,1 g','0'),
        ('Hidratos de carbono','3,2 g','10,6 g','4'),
        ('  dos quais açúcares / azúcares','3,1 g','10,2 g','11'),
        ('Proteínas','<0,5 g','<0,5 g','0'),
        ('Sal','0,02 g','0,07 g','1'),
    ]
    for i,(label,a,b,c) in enumerate(fields):
        y=60.2+4.32*i
        if label:text(label.strip(),-30+(1 if label[0]==' ' else 0),y,min(29,len(label.strip())*1.22),2.47,i not in (3,5))
        for value,right in [(a,11.4),(b,22.2),(c,29.6)]:
            if value:
                w=1.32*len(value)
                text(value,right-w,y,w,2.43)
    text('* Referência diária / Ingesta de referencia de un adulto medio:',-30.6,96.6,60.5,2.05,False)
    text('8400 kJ / 2000 kcal.   1 lata = 1 dose / 1 porción.',-30.6,99.5,43.6,2.05,False)
    for i in range(10):
        a=tau*i/10
        x,y=-27.4+2.2*cos(a),107+2.2*sin(a)
        draw.ellipse([p(x-.8,y-.8),p(x+.8,y+.8)],WHITE)
    text('sumol+compal',-23.4,105.45,22.8,3.35)
    for i,line in enumerate(['Produzido por / Producido por','SUMOL+COMPAL Marcas, S.A.','Rua Dr. António João Eusébio, 24','2790-179 Carnaxide • Portugal']):
        text(line,-30.5,112+i*2.8,min(len(line)*1.02,31),2.16,i==1)
    draw.rounded_rectangle([p(-30.8,124),p(1,133.7)],radius=35,outline=WHITE,width=8)
    text('800 207 264    •    www.sumol.com',-29.8,125.3,29.7,2.1)
    text('consumidor@sumolcompal.pt',-29.8,129.4,28.9,2.2,False)
    text('0,33 L',3,126,9,3.45)
    text('METAL',2.2,105,10)
    text('∞',2.7,108.2,8.9,4.7)
    text('41',5.45,117,3.5,2.2)
    draw.line([p(7,114.3),p(11.25,120.8),p(2.75,120.8),p(7,114.3)],WHITE,width=15)
    text('ALU',4.2,121.8,5.7)
    # Use the vertical code orientation visible in the reference.
    small=Image.new('RGB',(SIZE//2+1500,round(39*KY)),WHITE)
    ean(small,0,0,'5601045000434')
    code=small.crop((SIZE//2,0,SIZE//2+round(30.3*KX),round(38.5*KY)))
    im.paste(code.resize((round(17*KX),round(33.8*KY)),Image.Resampling.LANCZOS),p(14,100.2))
    return ImageChops.offset(im,-SIZE//2,0)
