import os
"""Vector artwork for the cylindrical print layer of the Blender model.
Reference projection in photo pixels 720 x 1720; Blender seam at negative Y's opposite."""
from PIL import Image,ImageDraw,ImageFont,ImageChops
from math import *
from pathlib import Path

import random
base=Path(__file__).parent
rng=random.Random(533)
N=S=8192
R=324
W=2*pi*R
sx=S/W
sy=S/1600
persp=29/620
im=Image.new("RGB",(S,S))
ink=ImageDraw.Draw(im)
def point(x,y):
    return (round(S/2+x*sx),round((y-40)*sy))
def coords(x,y):
    p=max(-.9998,min(.9998,(x-360)/R))
    a=asin(p/sqrt(1-persp**2+p**2*persp**2))-atan2(p*persp,sqrt(1-persp**2))
    return R*a,840+(y-840)*(1-persp*cos(a))-11*cos(a)
def uv(x,y):
    return point(*coords(x,y))
def path(color,mapfn,*pts):
    nodes=[]
    for p in pts:
        if len(p)==2:
            xy=p
            nodes.append(mapfn(*xy))
        elif len(p)==6:
            h,k=xy
            a,b,c,d,e,f=p
            nn=max(12,round((hypot(a-h,b-k)+hypot(c-a,d-b)+hypot(e-c,f-d))/3))
            for j in range(1,nn+1):
                t=j/nn
                s=1-t
                nodes.append(mapfn(s*s*s*h+3*s*s*t*a+3*s*t*t*c+t**3*e,
                                   s*s*s*k+3*s*s*t*b+3*s*t*t*d+t**3*f))
            xy=(e,f)
    ink.polygon(nodes,fill=color)
def art(color,*pts):
    path('#'+color,uv,*pts)
def segment(color,*pts):
    # Straight lines in the reference image are curved in cylindrical UV space.
    nodes=[]
    for i,(x,y) in enumerate(pts):
        xx,yy=pts[(i+1)%len(pts)]
        n=max(1,int(abs(x-xx)/9))
        for j in range(n):
            t=j/n
            nodes.append(uv(x+(xx-x)*t,y+(yy-y)*t))
    ink.polygon(nodes,'#'+color)
def printline(text,x,y,w,h,face='Arial Bold',fill='#FFFEF3',tracking=0):
    if text!='R':return
    font=ImageFont.truetype(os.getenv('SUMOL_FONT','/System/Library/Fonts/Supplemental/'+face+'.ttf'),230)
    width=sum(font.getlength(ch) for ch in text)+len(text)*tracking+30
    mask=Image.new('L',(round(width),325))
    drawer=ImageDraw.Draw(mask)
    offset=15
    for ch in text:
        drawer.text((offset,265),ch,font=font,fill=255,anchor='ls')
        offset+=font.getlength(ch)+tracking
    mask=mask.crop(mask.getbbox()).resize((round(w*sx),round(h*sy)),Image.Resampling.LANCZOS)
    px,py=point(x,y)
    im.paste(fill,(px-mask.width//2,py-mask.height//2,px-mask.width//2+mask.width,py-mask.height//2+mask.height),mask)

# Green field and warm citrus sweep. The rear stays green to carry the white print.
for col in range(S):
    a=2*pi*(col/S-.5)
    y=790-510*sin(a)-96*sin(a)**9+2250*max(0,-cos(a))**2
    n=round((y-40)*sy)
    colr=(0,139+round(6*sin(3*a)),51+round(5*cos(3*a)))
    gold=(255,161+round(8*cos(3*a+.4)),1)
    ink.line((col,0,col,n),colr)
    if n<S:ink.line((col,n,col,S),gold)
# Peel crown, rind, triangular juice and pulp.
art('ffba14',(63,607),(77,388,194,249,403,242),(511,238,558,268,617,306),
    (569,404,446,581,416,607),(145,640))
art('fffbec',(64,559),(101,336,215,266,344,248),(246,285,126,356,64,559))
A=(75,550);B=(133,405);C=(193,340);D=(318,304);E=(344,249);F=(510,254);G=(616,306)
H=(410,377);I=(275,410);J=(286,447);K=(204,469);L=(151,495);M=(300,537);O=(484,520)
P=(440,600);Q=(356,630);T=(266,642);U=(119,640);V=(65,598)
for f in [
 ('ffc336',A,B,L),('ffdc50',B,C,K),('ffbc0a',C,D,K),('ffcf18',C,(282,287),D),
 ('ffeb9b',C,(300,269),E),('fff5be',C,(230,296),(300,269)),
 ('ffdf2d',C,E,D),('ff9403',D,E,F),('f85a00',D,F,H),('ff8a00',(344,249),(435,242),F),
 ('ffae00',(435,242),(507,250),F),('ffdc16',F,(563,271),G),('ffcc20',G,(603,334),F),
 ('ffb000',F,(558,359),H),('ffdf4c',F,G,(596,351)),('ffbd26',F,(596,351),(549,376)),
 ('eb3d01',D,H,I),('f75902',D,I,(354,351)),('ff7900',I,H,J),
 ('ffb813',B,K,L),('ff8b00',B,(260,453),K),('ffbf19',K,L,(280,416)),
 ('fffeed',D,(268,415),(254,403)),('ffc108',K,(254,403),D),
 ('ffea84',K,J,M),('ffdc3f',K,M,L),('ffd42c',J,H,M),
 ('ff7000',H,(596,351),O),('ff8f00',H,(594,351),(499,375)),
 ('ff9b06',(499,375),(594,351),O),('ef4800',M,H,O),
 ('ff6512',(410,377),(499,375),(460,453)),('cf2502',M,O,P),('ed3000',P,M,Q),
 ('ff8e01',M,Q,T),('ffbd18',M,T,U),('ffcb24',M,L,U),
 ('ffc203',L,U,V),('ff9d02',A,L,V),('fca700',A,(151,495),(97,569)),
 ('ffad05',(65,598),(119,640),(92,612))]:
    segment(*f)
art('ffcc29',(78,515),(97,396,201,294,294,274),(170,336,135,388,78,515))
art('fffadf',(77,517),(101,393,185,301,292,270),(172,316,116,407,77,517))
segment('fff9da',(315,306),(274,413),(261,398))
# Cut angular leaf and stem.
segment('00a94d',(205,410),(245,415),(261,392),(286,444),(207,467),(220,443))
segment('008c42',(207,467),(261,392),(286,444))
segment('38b142',(205,410),(245,415),(219,444))
segment('009951',(207,467),(249,447),(286,444))
segment('008654',(248,447),(264,414),(286,444))
segment('ffab01',(110,906),(194,936),(157,990))
segment('ffe237',(110,906),(165,953),(157,990))
segment('fff8d7',(510,581),(541,536),(589,604),(560,620),(493,600))
segment('ffbd27',(514,582),(538,556),(579,589))

# Lower orange wedge meets the broad green band.
art('ff9b00',(98,1193),(143,1108,222,981,277,899),(613,839),(637,1032),
    (609,1201,470,1321,273,1310),(160,1275))
A=(278,891); B=(99,1194); C=(171,1227); D=(275,1211); E=(359,1160); F=(395,1136)
G=(478,1046); H=(510,965); I=(541,888); J=(582,884); K=(578,979); L=(636,1060)
M=(559,1212); O=(440,1180); P=(275,1268); Q=(150,1275); T=(276,1310); U=(436,1283)
for f in [
 ('fffcba',A,B,C),('ffca0d',A,(129,1185),C),('ffed77',A,(127,1180),(149,1171)),
 ('ffae00',A,(154,1181),C),('ffd734',A,C,D),('ffb90a',A,C,(211,1181)),
 ('ffeb72',A,(210,1177),(235,1208)),('fffdef',(211,1178),(239,1115),(228,1207)),
 ('fffcec',A,(248,1175),D),('fff7cf',A,(268,1162),D),('ffcb08',A,D,E),
 ('ffef9a',A,(286,1145),(321,1120)),('ffe94b',D,(286,1145),(321,1120)),
 ('fff7e2',A,(316,1108),(336,1139)),('ff9700',A,E,F),
 ('ff5c00',A,E,(362,1080)),('ffe635',E,(365,1090),F),
 ('ff8000',A,F,G),('f04300',A,(392,1060),(403,1012)),
 ('ff5400',A,(421,1013),(451,1074)),('ffbc0b',A,G,H),
 ('ffef99',A,(450,985),H),('fffef0',A,(516,963),(449,984)),
 ('ffb907',A,H,I),('ff9b00',(320,904),(511,946),I),
 ('fffefa',I,J,K),('ffefba',I,K,G),('ffdb60',I,G,H),
 ('fff0a0',K,G,O),('fffde9',G,O,F),('ffecaa',O,(442,1087),G),
 ('ff8713',J,L,K),('f5820f',K,L,M),('ffa301',K,M,O),
 ('ff6410',M,O,U),('ef4400',O,P,U),('ff5b00',U,(368,1305),P),
 ('fb6800',P,T,(368,1305)),('ffb905',Q,P,T),('ff9a02',B,Q,T),
 ('fffef1',B,Q,C),('ffecb3',Q,P,C),('fffbf4',P,C,D),('ffdf62',P,D,O),
 ('fffded',D,O,F),('fffdfa',D,E,F),('ffeeae',D,E,(305,1199)),
 ('ffc215',P,(375,1209),O),('ffa702',P,U,(333,1236))]:
    segment(*f)
art('ffd533',(100,1194),(148,1095,222,977,275,908),(198,1043,139,1127,100,1194))
art('ffbd34',(581,904),(609,1000,620,1040,636,1060),(628,1013,620,985,581,904))
def wordmark(cx,cy,scale=1):
    def local(x,y):
        return point(cx+scale*(x+.046*y),cy+scale*(y-.055*x))
    # A single die-cut backing keeps the green and white keylines continuous.
    outline=[(-460,-15),(-460,-83,-417,-135,-355,-135),
      (-314,-135,-293,-129,-274,-122),(-265,-132,-258,-132,-244,-132),
      (94,-132),(106,-132,111,-128,115,-120),
      (134,-136,160,-140,185,-140),(219,-140,242,-132,262,-122),
      (271,-134,280,-134,293,-134),(349,-134),
      (368,-134,373,-124,373,-104),(373,35),(400,47,418,63,418,86),(418,111),
      (418,125,407,131,396,131),(275,131),(262,131,257,129,250,124),
      (231,135,205,141,179,141),(153,141,130,135,111,125),
      (105,130,99,131,88,131),(-100,131),(-112,131,-117,129,-121,123),
      (-140,134,-158,140,-186,140),(-230,140,-256,129,-273,109),
      (-295,131,-324,140,-365,140),(-425,140,-462,125,-462,102),
      (-462,67),(-462,58,-458,52,-454,46),(-458,34,-460,15,-460,-15)]
    for scaleX,scaleY,dy,col in [(1.072,1.161,1,'#00682f'),(1.054,1.133,0,'#008035'),(1,1,0,'#fffef8')]:
        path(col,lambda x,y:local(x*scaleX,y*scaleY+dy),*outline)
    red='#ea101e'
    paths=[
      [(-418,31),(-431,14,-433,-8,-433,-23),(-433,-73,-398,-108,-353,-108),
       (-326,-108,-305,-104,-284,-92)],
      [(-439,94),(-317,-27),(-298,-12,-287,4,-287,29),
       (-287,78,-322,111,-364,111),(-396,111,-421,105,-439,94)],
      [(-249,-104),(-190,-104),(-190,109),(-225,106,-249,89,-249,60)],
      [(-173,-104),(-112,-104),(-112,60),(-112,89,-138,105,-173,109)],
      [(-92,-104),(-18,-104),(-1,-18),(13,-104),(88,-104),(88,104),(36,104),
       (35,-31),(16,104),(-19,104),(-40,-31),(-40,104),(-92,104)],
      [(169,-109),(169,109),(134,104,111,86,111,52),(111,-52),(111,-86,134,-104,169,-109)],
      [(188,-109),(229,-106,256,-87,256,-52),(256,52),(256,86,229,106,188,109)],
      [(278,-104),(342,-104),(342,57),(357,57),(375,57,390,69,390,86),
       (390,104),(278,104)]]
    for shape in paths:path(red,local,*shape)
    if scale>.7:
        # Sparse ink breaks and narrow print wear.
        for _ in range(435):
            x,y=rng.uniform(-435,390),rng.uniform(-109,109)
            a,b=local(x,y)
            if im.getpixel((a,b))!=(234,16,30):continue
            u,v=rng.uniform(.15,1.15)*sx,rng.uniform(.25,1.65)*sy
            ink.polygon([(a-u,b+v*.5),(a-u*.6,b-v*.8),(a+u*.4,b-v),(a+u,b+.8*v)],
                fill=rng.choice(['#f03b32','#f14d44','#ffb18e','#eb3033','#f12822','#d80b17']))
    # Registration symbol
    p,q=local(414,-144)
    a,b=13.8*scale*sx,13.8*scale*sy
    ink.ellipse((p-a,q-b,p+a,q+b),fill='#00853c')
    a,b=10.4*scale*sx,10.4*scale*sy
    ink.ellipse((p-a,q-b,p+a,q+b),outline='#ffffee',width=max(1,round(1.5*scale*sx)))
    printline('R',cx+scale*(414-.046*144),cy+scale*(-144-.055*414),9*scale,13*scale)
wordmark(0,751)
printline('ORANGE',-5,1407,282,42,'Arial Bold',tracking=10)
printline('WITH FRUIT JUICE AND PULP. SLIGHTLY SPARKLING',0,1461,625,20,'Arial Bold',tracking=0)
printline('AVEC JUS ET PULPE DE FRUIT. LÉGÈREMENT PÉTILLANT',0,1493,680,24,'Arial Bold',tracking=0)
# Additional print, wrapped continuously across the UV seam.
im=ImageChops.offset(im,S//2,0)
ink=ImageDraw.Draw(im)
wordmark(0,363,.60)
printline('ORANGE',0,519,221,32,tracking=22)
def rule(y,w):
    ink.line((point(-w/2,y),point(w/2,y)),fill='#cce6bf',width=round(1.4*sy))
rule(617,476)
for y,txt,w,ht in [
 (673,'WITH FRUIT JUICE AND PULP.',412,22),
 (711,'SLIGHTLY SPARKLING',313,22),
 (786,'AVEC JUS ET PULPE DE FRUIT.',430,22),
 (824,'LÉGÈREMENT PÉTILLANT',366,25),
 (900,'COM SUMO E POLPA DE FRUTA.',448,22),
 (938,'LIGEIRAMENTE GASEIFICADO',419,22)]:
    printline(txt,0,y,w,ht)
rule(992,476)
# Small geometric fruit roundel on the back of the can.
def disk(x,y,r,c):
    ink.ellipse((*point(x-r,y-r),*point(x+r,y+r)),fill=c)
disk(0,1170,108,'#ffb20e')
disk(0,1170,99,'#fff3c6')
for i in range(9):
    a=2*pi*i/9-.22
    b=a+.63
    def vertex(t,r):return r*cos(t),1170+r*sin(t)
    path('#ff9500',point,vertex(a,9),vertex(a,91),vertex(a+.31,91),vertex(b,91))
    path('#ffce0c',point,vertex(a+.31,91),vertex(b,91),vertex(a,9))
    path('#ff7011',point,vertex(a,91),vertex(a+.32,91),vertex(a+.23,49))
disk(0,1170,6,'#ffecad')
printline('330 ml',0,1388,192,42)
im=ImageChops.offset(im,-S//2,0)
im.save(base.parent/'assets/print.png',compress_level=3)
