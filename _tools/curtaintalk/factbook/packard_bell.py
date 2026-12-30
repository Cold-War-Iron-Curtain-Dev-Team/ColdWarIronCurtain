"""A Packard Bell multimedia PC of 1996, drawn in code around the 620 x 476 card.

Modelled on the machine photographed on the cover of the company's October 1996 booklet:
perforated speakers behind the monitor, a deep cream bezel, the MediaSelect bar with its oval
keys and the desktop case below. The photograph is reference only and is not part of the mod.
All coordinates are final pixels. Shapes are drawn three times larger and reduced once.
"""
from extract import Image,ImageDraw
from PIL import ImageFont,ImageFilter
from functools import lru_cache
import numpy as np
W,H=952,828
# The card, and the first key of each row on the bar.
SCREEN=(166,56)
KEY=(64,33)
ROWS=(156,638),(156,673)
S=3
CREAM,SHADE,TOP,BAR,GREY,STRIP,INK='#f1e6d6','#e2d5c4','#b5a898','#e5d9cb','#8f8883','#6d7674','#2f2d2d'

@lru_cache(None)
def face(size,name='Sans-Bold'):
    return ImageFont.truetype('DejaVu'+name+'.ttf',size,layout_engine=ImageFont.Layout.BASIC)
def rgb(c):
    return np.array([int(c[i:i+2],16) for i in (1,3,5)],'float32')
def blur(a,r):
    return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r*S)),'float32')/255
def shape(draw):
    im=Image.new('L',(W*S,H*S));draw(ImageDraw.Draw(im))
    return np.asarray(im,'float32')/255
def poly(points):
    return shape(lambda d:d.polygon([(x*S,y*S) for x,y in points],255))
def box(x,y,w,h,r=0):
    return shape(lambda d:d.rounded_rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1),r*S,255))
def oval(cx,cy,rx,ry):
    return shape(lambda d:d.ellipse(((cx-rx)*S,(cy-ry)*S,(cx+rx)*S,(cy+ry)*S),255))
def curve(a,b,sag,n=40):
    """Points from a to b along a shallow arc that drops by sag in the middle."""
    return [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+sag*4*t*(1-t)) for t in np.linspace(0,1,n)]

class Scene:
    def __init__(self):
        self.color=np.zeros((H*S,W*S,3),'float32');self.alpha=np.zeros((H*S,W*S),'float32')
        self.y,self.x=np.mgrid[:H*S,:W*S].astype('float32')/S
        self.grain=np.random.default_rng(1996).normal(0,1,(H*S,W*S)).astype('float32')
    def bounds(self,mask,pad=0):
        """Only the pixels near a part need work."""
        y=np.flatnonzero(mask.any(1));x=np.flatnonzero(mask.any(0));pad=round(pad*S)
        return slice(max(0,y[0]-pad),y[-1]+1+pad),slice(max(0,x[0]-pad),x[-1]+1+pad)
    def shadow(self,mask,dx,dy,r,k):
        """Darken what is already drawn. Nothing falls outside the machine."""
        at=self.bounds(mask,3*r+abs(dx)+abs(dy))
        cast=np.roll(blur(mask[at],r),(round(dy*S),round(dx*S)),(0,1))
        self.color[at]*=1-k*cast[:,:,None]
    def lay(self,mask,color,edge=3,relief=1.,extra=None,falloff=(0,0),grain=1.3):
        """Lay down a moulded part. Its rounded edge and any extra relief catch light from the upper left."""
        at=self.bounds(mask,3*edge);m=mask[at]
        z=blur(m,edge)*edge*2.2*relief
        if extra is not None:z=z+extra[at]
        gy,gx=np.gradient(z*S)
        n=1/np.sqrt(1+gx*gx+gy*gy)
        light=np.clip((.30*gx+.52*gy+.80)*n/.80,.28,1.32)
        light*=1+falloff[0]*(self.x[at]/W-.5)+falloff[1]*(self.y[at]/H-.5)
        c=(rgb(color) if isinstance(color,str) else color[at])*light[:,:,None]+self.grain[at][:,:,None]*grain
        self.color[at]=self.color[at]*(1-m[:,:,None])+c*m[:,:,None]
        self.alpha[at]=np.maximum(self.alpha[at],m)
    def line(self,mask,color='#4b443d',k=1.):
        at=self.bounds(mask);m=mask[at][:,:,None]*k
        self.color[at]=self.color[at]*(1-m)+rgb(color)*m
    def text(self,x,y,s,size,color=INK,anchor='ls',name='SansCondensed-Bold'):
        self.line(shape(lambda d:d.text((x*S,y*S),s,font=face(round(size*S),name),fill=255,anchor=anchor)),color)
    def groove(self,x,y,w,h,r=1):
        outer=box(x,y,w,h,r);inner=box(x+.9,y+.9,w-1.8,h-1.8,r)
        self.line(np.clip(outer-inner,0,1),'#5d5249',.85)
        self.line(np.clip(np.roll(outer-inner,(S,S),(0,1)),0,1)*(1-outer),'#fffaf0',.7)
    def result(self):
        rgba=np.dstack((np.clip(self.color,0,255),self.alpha*255)).astype('uint8')
        im=Image.fromarray(rgba)
        # Premultiply for the reduction so the outline carries no dark fringe.
        return im.convert('RGBa').resize((W,H),Image.Resampling.BOX).convert('RGBA')

def head(s,x,y,n):
    """The company's profile in blue, teal and red strokes on its small square plate."""
    u=n/24
    s.line(box(x,y,n,n,1),'#f8f2e6',.9);s.groove(x,y,n,n,1)
    def stroke(pts,w,c):s.line(shape(lambda d:d.line([((x+a*u)*S,(y+b*u)*S) for a,b in pts],255,max(1,round(w*u*S)),'curve')),c)
    for i,(a,b) in enumerate([(10,20.5),(12,21),(13.2,21),(14.2,20.6),(15,20.8),(15.6,20.2),(16,19.4)]):
        stroke([(a,3.6+i*2.05),(b,3.2+i*2.05)],1.25,'#d8403a')
    stroke([(12.6,8.2),(9.6,9.2),(8.4,11.6),(8.9,14.2),(11,15.6),(13.6,15.2)],1.5,'#2d8f8f')
    stroke([(4.4,12.4),(5.2,14.6)],1.4,'#3b4fa0');stroke([(4.6,17.4),(6.6,19.2)],1.4,'#3b4fa0');stroke([(8.6,18.6),(11.4,19.6)],1.4,'#3b4fa0')
    stroke([(7.8,20.9),(10.4,21.6)],1.2,'#3b4fa0')

def speakers(s):
    for left in (True,False):
        f=lambda pts:[(x if left else W-x,y) for x,y in pts]
        body=poly(f([(5,92),(118,92),(118,578),(17,578)]))
        s.lay(body,'#c3bab2',2.2,1.1)
        mesh=poly(f([(9,97),(118,97),(118,573),(21,573)]))
        px,py=2.6,2.25;row=np.floor(s.y/py)
        u=(s.x+(row%2)*px/2)%px-px/2;v=s.y%py-py/2
        holes=np.clip((.95-np.hypot(u,v))*2.2,0,1)
        base=rgb('#b0a6a0')*(1-holes[:,:,None])+rgb('#574d4a')*holes[:,:,None]
        # The cone bulges faintly behind the sheet of metal.
        cone=np.hypot(s.x-(58 if left else W-58),(s.y-250)/1.35)
        base=base*(1+.07*np.exp(-(cone/60)**2)-.06*np.exp(-((cone-68)/9)**2))[:,:,None]
        s.lay(mesh,base,1.2,.5,grain=.8)
def desktop_case(s):
    top=poly([(116,618),(836,618),(927,733),(25,733)])
    s.lay(top,TOP,2,.6,falloff=(-.10,.9))
    front=poly([(23,730),(929,730),(926,828),(26,828)])
    s.lay(front,CREAM,2.4,1.2,falloff=(-.05,-.12))
    s.line(box(24,732.5,904,.8),'#8d8174',.6)
    head(s,42,747,23);s.text(71,765,'Packard Bell',15.5)
    s.text(196,758,'Executive',9.5);s.text(196,768,'Multi-Media',8.5,'#6a625b',name='SansCondensed')
    s.line(oval(146,783,15,9.5),'#3a3536');s.text(146,781.5,'intel',7,'#f3eadf','ms','Sans-Oblique');s.text(146,788.5,'inside',6.5,'#f3eadf','ms','Sans-Oblique')
    s.text(146,801,'pentium',7,anchor='ms',name='Sans')
    # Lights and the reset key.
    s.groove(42,779,70,13)
    for x in (56,72):s.line(box(x,781.5,3.4,8),'#26211f')
    s.lay(box(88,781.5,18,8,1),CREAM,.8,.8);s.groove(88,781.5,18,8,1)
    # Floppy drive.
    s.groove(330,743,214,50,2);s.line(box(332,745,210,46,1),'#e9dccb',.6)
    s.line(box(340,754,194,3.2),'#4a403a',.9);s.line(box(340,757.2,194,1),'#fff8ec',.6)
    s.lay(poly([(400,749),(474,749),(480,763),(486,782),(388,782),(394,763)]),SHADE,1.4,.7)
    s.line(box(352,777,10,3.4),'#2c2624');s.lay(box(502,773,26,10,1),CREAM,1,1);s.groove(502,773,26,10,1)
    # CD-ROM drive and the empty bay below it.
    s.groove(562,743,350,77,1.5);s.line(box(564,778,346,1),'#6b5f55',.8)
    s.lay(box(574,746,326,17,1.5),'#ebddcb',1.2,.9);s.groove(574,746,326,17,1.5)
    s.text(872,755.5,'COMPACT',5,'#b3a593','ms');s.text(872,760.4,'DISC',5,'#b3a593','ms')
    s.line(oval(664,771,1.1,1.1),'#2c2624');s.line(oval(806,769,1,1),'#2c2624')
    s.lay(box(862,766.5,26,8.5,1),CREAM,.9,.9);s.groove(862,766.5,26,8.5,1)
    ribs=np.sin((s.y-805)*2*np.pi/7.4)*.55
    strip=poly([(25,805),(552,805),(552,822),(560,822),(560,828),(26,828)])
    s.lay(strip,STRIP,1.4,.8,extra=ribs,falloff=(-.1,0));s.line(box(25,804,527,1),'#45433e',.8)
    s.lay(oval(520,817,9.5,9.5),STRIP,1.2,1);s.line(np.clip(oval(520,817,10.1,10.1)-oval(520,817,9.3,9.3),0,1),'#343a39')
def monitor(s):
    s.lay(oval(476,634,232,24),'#cfc3b3',4,.9)
    neck=poly([(356,606),(596,606),(584,628)]+curve((584,628),(368,628),6)+[(368,628)])
    s.shadow(neck,0,5,5,.45);s.lay(neck,'#8e8377',4,1)
    body=poly([(101,9),(105,4),(847,4),(851,9),(842,589)]+curve((842,589),(110,589),25)+[(110,589)])
    s.shadow(body,0,9,9,.55);s.shadow(body,0,2,2,.35)
    under=poly([(110,584),(842,584)]+curve((838,591),(114,591),29)+[(110,584)])
    s.lay(under,'#a89b8c',2,1)
    s.lay(body,CREAM,3.2,1.5,falloff=(-.05,-.09))
    x,y=SCREEN
    # The bezel swells slightly, then falls away to the glass.
    s.lay(box(x-31,y-28,682,532,20),CREAM,3.6,.5,falloff=(-.05,-.09))
    well=box(x-21,y-19,662,514,14)
    s.lay(well,SHADE,4.5,-.42,falloff=(0,.10))
    s.line(np.clip(box(x-8,y-8,636,492,9)-box(x-4,y-4,628,484,6),0,1),'#a3978a',.6)
    s.line(box(x-5,y-5,630,486,7),'#171414');s.line(box(x,y,620,476,2),'#07090b')
    head(s,x+3,566,22);s.text(x+31,583,'Packard Bell',15.5)
    ring=oval(716,578,11.5,11.5)
    s.lay(ring,CREAM,1.2,.35);s.line(np.clip(ring-oval(716,578,10.8,10.8),0,1),'#7d6f62',.9)
    s.line(np.clip(oval(716,578,3,3)-oval(716,578,2.3,2.3),0,1),'#a99c8d',.8);s.line(box(715.6,575.8,.8,2.2),'#a99c8d',.8)
    s.line(box(745,575,5.5,5.5),'#3c5a2a');s.line(box(746,576,3.5,3.5),'#a8f05a')
def bar(s):
    top=curve((66,626),(886,626),7);fold=curve((896,707),(56,707),5)
    whole=poly(top+[(896,707),(897,738)]+curve((897,738),(55,738),4)+[(55,738),(56,707)])
    s.shadow(whole,0,6,6,.5);s.shadow(whole,0,-3,4,.22)
    s.lay(whole,BAR,2.4,1.1,falloff=(-.04,.2))
    sag=5*4*((s.x-56)/840)*(1-(s.x-56)/840)
    ribs=np.sin((s.y-sag-708)*2*np.pi/10)*.68
    s.lay(whole*(s.y-sag>707),CREAM,1.6,.4,extra=ribs,falloff=(-.04,0))
    s.line(np.clip(1-np.abs(s.y-sag-707)/.7,0,1)*whole,'#8b7d6f',.7)
    s.lay(poly(top+fold),BAR,1.8,.8,falloff=(-.05,.35))
    head(s,86,650,36)
    s.text(884,668,'MediaSelect',11,anchor='rs');s.text(884,678,'By Packard Bell',7,anchor='rs')
def case():
    s=Scene();speakers(s);desktop_case(s);monitor(s);bar(s)
    return s.result()
def key(name):
    """One oval key with its printed name. The bar shows through around it."""
    w,h=KEY;n=6
    y,x=np.mgrid[:h*n,:w*n]/n
    d=np.hypot((x-w/2)/14.4,(y-9)/7.2)
    a=np.clip((1-d)*14.4*n/2,0,1)
    core=np.clip((.9-d)*20,0,1)
    dome=1.12-.30*((y-9)/7.2)-.12*((x-w/2)/14.4)-.16*np.clip(d-.55,0,1)
    c=(rgb(GREY)*.36)[None,None]*(1-core[:,:,None])+(np.array([143,143,150.])*dome[:,:,None])*core[:,:,None]
    c+=70*np.exp(-(((x-w/2+3.5)/6)**2+((y-6)/1.6)**2))[:,:,None]*core[:,:,None]
    # Each key sits in a shallow dish. Its upper edge is in shade and its lower edge catches the light.
    ring=np.exp(-((np.hypot((x-w/2)/18.5,(y-9)/9.6)-.93)/.10)**2)*np.clip((18.5-np.abs(x-w/2))/2+1,0,1)
    down=np.clip((y-9)/7+(x-w/2)/40,-1,1)
    shade=np.where(down[:,:,None]>0,np.array([255,251,243.]),np.array([92,80,70.]))
    rim=ring*np.abs(down)*np.where(down>0,.8,.62)*(1-a)
    c=(c*a[:,:,None]+shade*rim[:,:,None])/np.maximum(a+rim,1e-6)[:,:,None];a=a+rim
    im=Image.fromarray(np.dstack((np.clip(c,0,255),np.clip(a,0,1)*255)).astype('uint8')).convert('RGBa').resize((w,h),Image.Resampling.BOX).convert('RGBA')
    t=Image.new('L',(w*4,h*4));ImageDraw.Draw(t).text((w*2,28.5*4),name,font=face(42,'SansCondensed-Bold'),fill=255,anchor='ms')
    ink=Image.new('RGBA',(w,h),INK);ink.putalpha(t.resize((w,h),Image.Resampling.LANCZOS))
    im.alpha_composite(ink)
    # HOI4 ignores a click on a fully clear pixel.
    p=np.array(im);clear=p[:,:,3]==0;p[clear]=(229,217,203,1)
    return Image.fromarray(p)
