"""Draw original desk and compound pieces from primitives."""
from io import BytesIO
import random
import sys
from PIL import Image, ImageDraw
from common import MOD, DIFF, block, write

BASE = "gfx/interface/cwic_mercenaries/"
SPRITES = []
def sprite(name, path):
    SPRITES.append(block("spriteType", f'name = "GFX_cm_{name}"', f'texturefile = "{path}"'))

def asset(name, canvas):
    path = BASE+name+".dds"
    sink = BytesIO()
    canvas.save(sink, format="DDS")
    out = MOD / path
    if "--check" in sys.argv:
        if not out.exists() or out.read_bytes() != sink.getvalue():
            DIFF.append(path)
    else:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(sink.getvalue())
    sprite(name, path)

def roof(d,x,y,w,h,color,side):
    d.polygon([(x,y),(x+w,y-w//2),(x+w+h,y-w//2+h//2),(x+h,y+h//2)],color)
    d.line([(x,y),(x+w,y-w//2),(x+w+h,y-w//2+h//2)],side)

def art():
    random.seed(1701)
    bg = Image.new("RGBA",(1056,654),"#141d21")
    d = ImageDraw.Draw(bg)
    for inset,tone in [(0,"#080d10"),(2,"#9c916f"),(5,"#49504b"),(9,"#232d30")]:
        d.rectangle((inset,inset,1055-inset,653-inset),outline=tone)
    d.rectangle((14,13,1041,77),"#273336")
    d.rectangle((14,78,1041,80),"#c29c5e")
    d.rectangle((14,87,210,635),"#192326")
    d.rectangle((219,87,1041,635),"#233034",outline="#475554")
    d.rectangle((221,89,1039,130),"#303f41")
    for i in range(24000):
        x,y = random.randrange(16,1040), random.randrange(15,634)
        p = bg.getpixel((x,y))
        a=random.randrange(-4,5)
        d.point((x,y),tuple(c+a for c in p[:3]))
    for x in (11,1044):
        for y in (11,642):
            d.ellipse((x-4,y-4,x+4,y+4),"#525957",outline="#0c1111")
            d.line((x-2,y+2,x+2,y-2),"#131b1b")
    asset("desk",bg)
    for name,w,h,fill,edge in [("button",183,35,"#36494c","#687674"),("tab",178,40,"#253537","#4e5a53"),
                                 ("current",178,40,"#605139","#bc9e68"),("action",183,35,"#625237","#caa65e")]:
        im=Image.new("RGBA",(w,h),fill)
        d=ImageDraw.Draw(im)
        d.rectangle((0,0,w-1,h-1),outline="#10191b")
        d.line((1,h-2,1,1,w-2,1),edge)
        d.line((3,h-3,w-3,h-3,w-3,3),"#152225")
        asset(name,im)
    for i in range(1,4):
        im=Image.new("RGBA",(54,54))
        d=ImageDraw.Draw(im)
        d.polygon([(4,7),(27,2),(50,7),(47,35),(27,51),(7,35)],["#465e53","#334e63","#764537"][i-1],outline="#dbbf79",width=2)
        for t in range(i):
            d.line([(14,18+t*6),(27,12+t*6),(40,18+t*6)],"#e4ca91",3)
        asset("crest"+str(i),im)
    im=Image.new("RGBA",(546,290),"#17282c")
    d=ImageDraw.Draw(im)
    for x in range(-600,1200,36):
        for s in (-1,1):
            d.line((x,0,x+s*580,290),"#22393a")
    asset("map",im)
    for kind in range(1,13):
        for level in range(1,6):
            im=Image.new("RGBA",(120,78))
            d=ImageDraw.Draw(im)
            roof(d,4,48,62,48,"#394b47","#78846e")
            for n in range(1+(level>=3)):
                x,y=17+n*36,43-n*12
                h=7+level*3 if not n else 10
                w=30 if not n else 19
                a=22
                d.polygon([(x,y),(x+a,y+11),(x+a,y+11-h),(x,y-h)],"#78775f")
                d.polygon([(x+a,y+11),(x+a+w,y+11-w//2),(x+a+w,y+11-w//2-h),(x+a,y+11-h)],"#4f615b")
                roof(d,x,y-h,w,a,["#b1a37e","#818d76","#789397"][kind%3],"#d6caa6")
                for k in range(0,w-4,6):
                    yy=y+7-h-k//2
                    d.rectangle((x+a+k+1,yy,x+a+k+3,yy+2),"#edcb78")
                if kind in (1,5,9,10):
                    d.line((x+21,y-h,x+21,1),"#bbc4ad")
                    d.line((x+18,5,x+24,5),"#bbc4ad")
                if kind==6:
                    d.line((x+18,y-h-5,x+26,y-h-5),"#ab3932",3)
                    d.line((x+22,y-h-9,x+22,y-h),"#ab3932",3)
            for j in range(level):
                d.rectangle((42+7*j,69,46+7*j,71),"#e4bc69")
            asset(f"b{kind}_{level}",im)
    for i,n in enumerate([10,11,12,14,15,16,17,18],1):
        sprite("face"+str(i),f"gfx/leaders/_espionage/Europe/portrait_europe_generic_operative_male_{n}.dds")
    for start,region,prefix in [(8,"Europe","WesternWorld"),(16,"LatinAmerica","LatinAmerica"),
            (24,"South_Asian","IndianSubcontinent"),(32,"Eastern_Europe","EasternEurope"),
            (40,"Africa","Africa"),(48,"East_Asian","EastAsia")]:
        for i in range(1,9):
            sprite("face"+str(start+i),f"gfx/leaders/_espionage/{region}/{prefix}_Spy_{i:02}.png")
    # The American and Chinese lists take the next eight portraits of their regions.
    for start,region,prefix in [(56,"Europe","WesternWorld"),(64,"East_Asian","EastAsia")]:
        for i in range(1,9):
            sprite("face"+str(start+i),f"gfx/leaders/_espionage/{region}/{prefix}_Spy_{i+8:02}.png")
    write("interface/CWIC_Mercenaries.gfx",block("spriteTypes",*SPRITES))
