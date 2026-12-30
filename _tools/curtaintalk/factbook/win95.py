"""The Windows 95 startup screen and desktop, redrawn in code for the 620 x 476 card.

Coordinates for the startup screen are 640 x 480 doubled. It is drawn at that size and
reduced once. The desktop is drawn at one pixel per pixel with no smoothing.
"""
from extract import ASSETS,Image,ImageDraw
from PIL import ImageFont,ImageFilter,ImageChops
from functools import lru_cache
import numpy as np
W,H=1280,960
FONTS=ASSETS/'win95'
GRAY,DARK,LITE,TEAL,NAVY='#c0c0c0','#808080','#dfdfdf','#008080','#000080'

@lru_cache(None)
def face(name,size):
    return ImageFont.truetype(str(FONTS/name),size,layout_engine=ImageFont.Layout.BASIC)
def noise(rng,w,h,cells,octaves=6,fall=.55):
    out=np.zeros((h,w));amp=1;total=0
    for o in range(octaves):
        n=cells*2**o
        grid=Image.fromarray((rng.random((max(2,n*h//w)+2,n+2))*255).astype('uint8'))
        out+=amp*np.asarray(grid.resize((w,h),Image.Resampling.BICUBIC),dtype=float)/255
        total+=amp;amp*=fall
    return out/total
def clouds():
    rng=np.random.default_rng(1995)
    y,x=np.mgrid[:H,:W].astype(float)
    wx=x+190*(noise(rng,W,H,5)-.5);wy=y+150*(noise(rng,W,H,5)-.5)
    # Centre, radii, strength and lean of each bank of cloud.
    banks=[(130,120,350,190,1.15,.22),(370,215,170,95,.80,.55),(240,330,190,70,.42,.45),(60,420,190,75,.40,.2),
           (50,580,190,85,.80,.1),(660,590,310,85,.85,.10),(500,430,180,120,.45,.2),(960,450,170,75,.92,.45),
           (1120,520,190,48,.62,.25),(1230,520,60,60,.5,.6),(860,40,300,75,.55,.1),(1240,130,120,190,.72,.4),
           (1130,900,230,75,.62,-.1),(930,800,260,45,.32,0),(200,870,300,45,.18,0),(680,150,200,40,.16,.2)]
    dens=np.zeros((H,W))
    for cx,cy,rx,ry,k,lean in banks:
        u=(wx-cx)/rx;v=(wy-cy-lean*(wx-cx)*.45)/ry
        dens=1-(1-dens)*(1-np.clip(k,0,1)*np.exp(-(u*u+v*v)*.8))
    billow=noise(rng,W,H,7,5,.5);wisp=noise(rng,W,H,16,3,.5)
    cover=dens*(.18+1.55*billow)+.55*dens*(wisp-.5)
    a=np.clip((cover-.15)/.68,0,1);a=a**1.25*(1.9-.9*a);a=np.clip(a,0,1)
    a=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6)),dtype=float)/255
    t=(y/H)[...,None]
    sky=np.array([113,170,216])*(1-t)+np.array([122,174,223])*t
    # Thick cloud is shaded a little where it turns away from the light.
    lit=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(14)),dtype=float)/255
    shade=np.clip(lit-np.roll(lit,(22,14),(0,1)),-.18,.18)[...,None]
    white=np.array([246,247,250])+np.array([150,105,55])*np.minimum(shade,0)
    return Image.fromarray(np.clip(sky+(white-sky)*a[...,None]*.97,0,255).astype('uint8'))

# The flag follows one curve along its top edge. Every other point hangs from it.
EDGE=np.array([(440,150),(466,172),(497,197),(525,223),(562,240),(603,254),(655,259),(710,258),(750,259),(788,265),(821,276),(850,290),(886,314),(920,345)],float)
def edge(x):
    xs,ys=EDGE.T;s=np.gradient(ys,xs)
    i=int(np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2));h=xs[i+1]-xs[i];t=(x-xs[i])/h
    return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h*s[i]+(3*t*t-2*t**3)*ys[i+1]+(t**3-t*t)*h*s[i+1]
def hang(x,v):return x-126*v,edge(x)+315*v
def patch(x0,x1,v0,v1,n=24):
    xs=np.linspace(x0,x1,n)
    return [hang(x,v0) for x in xs]+[hang(x,v1) for x in xs[::-1]]
RED,GREEN,BLUE,YELLOW=(232,98,34),(74,170,58),(52,112,190),(255,200,16)
def flag(size):
    k=2;ink=Image.new('RGBA',(size[0]*k,size[1]*k));d=ImageDraw.Draw(ink)
    def fill(points,c):d.polygon([(x*k,y*k) for x,y in points],c)
    # Left edge, then width and height of the black squares and of the coloured ones.
    columns=[(655,49,41,49,41),(603,49,34,42,27),(562,43,25,36,21),(525,37,21,28,18),(497,29,17,21,13),(466,24,15,16,11)]
    for c,(x,w,h,cw,ch) in enumerate(columns):
        for row in range(7):
            black=c==0 or row%3==0
            if not black:x0=x+(w-cw)/2;ww,hh=cw,ch
            else:x0=x;ww,hh=w,h
            v0=row*45.2/315+(0 if black else (h-ch)/2/315)
            shape=patch(x0,x0+ww,v0,v0+hh/315,6)
            if c:
                # The loose squares lie flat. Only the last column bends with the flag.
                (px,_),py=hang(x0,v0),edge(x)+315*v0;q=hh*.4
                shape=[(px,py),(px+ww,py),(px+ww-q,py+hh),(px-q,py+hh)]
            fill(shape,'black' if black else RED if row<3 else BLUE)
    fill(patch(710,920,0,1,60),'black')
    for c,x0,x1,v0,v1 in [(RED,715,788,.145,.452),(GREEN,821,887,.138,.445),(BLUE,715,790,.560,.868),(YELLOW,824,888,.553,.862)]:
        cell=Image.new('L',ink.size);ImageDraw.Draw(cell).polygon([(x*k,y*k) for x,y in patch(x0,x1,v0,v1)],255)
        # One soft diagonal highlight crosses each pane.
        yy,xx=np.mgrid[:ink.height,:ink.width]/k
        cx,cy=np.mean(patch(x0,x1,v0,v1),0)
        g=np.exp(-(((xx-cx)*.5+(yy-cy)*.86)/20)**2)*np.clip(1-np.hypot(xx-cx,yy-cy)/95,0,1)
        col=np.array(c)*(1-.42*g[...,None])+255*.42*g[...,None]
        ink.paste(Image.fromarray(col.astype('uint8')),(0,0),cell)
    return ink.resize(size,Image.Resampling.LANCZOS)
def words(im,x,y,s,name,size,fill,width,squeeze=0):
    """Draw s from its left edge x and baseline y, closed up and fitted to a width."""
    f=face(name,size*2);n=sum(f.getlength(c)+squeeze*2 for c in s)
    layer=Image.new('L',(int(n)+size*2,size*4));d=ImageDraw.Draw(layer);p=size*.5
    for c in s:d.text((p,size*2.6),c,font=f,fill=255,anchor='ls');p+=f.getlength(c)+squeeze*2
    box=layer.getbbox();ink=layer.crop((box[0],0,box[2],layer.height))
    ink=ink.resize((width,layer.height//2),Image.Resampling.LANCZOS)
    im.paste(Image.new('RGB',ink.size,fill),(x,round(y-size*1.3)),ink)
@lru_cache(None)
def poster():
    im=clouds();mark=flag((W,H))
    alpha=mark.getchannel('A')
    cast=ImageChops.offset(alpha,10,16).filter(ImageFilter.GaussianBlur(9)).point(lambda v:v*.62)
    im.paste(Image.new('RGB',im.size,'#3b4148'),(0,0),cast);im.paste(mark,(0,0),mark)
    words(im,943,71,'Microsoft','libre-franklin-latin-900-italic.woff2',70,'black',298,-2)
    words(im,212,705,'Microsoft','libre-franklin-latin-400-normal.woff2',82,'white',362,-1)
    words(im,266,810,'Windows','libre-franklin-latin-900-normal.woff2',146,'black',640,-5)
    words(im,914,812,'95','libre-franklin-latin-400-normal.woff2',148,'white',166,-9)
    d=ImageDraw.Draw(im)
    for x,y,r,c in [(1252,38,4,'#444'),(576,662,3,'white'),(900,728,5,'#444'),(785,672,5,'#444')]:d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    return im
def startup(step,size=(620,476)):
    """The bar at the foot is the only thing that moves. It rotates through its own colours."""
    im=poster().copy();d=ImageDraw.Draw(im);n=20
    a,b=np.array([70,122,184]),np.array([176,182,188])
    for i in range(n):
        t=.5-.5*np.cos(2*np.pi*((i-step)%n+.5)/n)
        d.rectangle((i*W//n,934,(i+1)*W//n-1,H),fill=tuple((a+(b-a)*t**.8).astype(int)))
    return im.resize(size,Image.Resampling.LANCZOS)

# The desktop. Icons are 32 x 32 and keep to the sixteen system colours.
def raised(d,x,y,w,h,fill=GRAY):
    d.rectangle((x,y,x+w-1,y+h-1),'black');d.rectangle((x,y,x+w-2,y+h-2),'white')
    d.rectangle((x+1,y+1,x+w-2,y+h-2),DARK);d.rectangle((x+1,y+1,x+w-3,y+h-3),fill)
def sunken(d,x,y,w,h):
    d.rectangle((x,y,x+w-1,y+h-1),'white');d.rectangle((x,y,x+w-2,y+h-2),DARK);d.rectangle((x+1,y+1,x+w-2,y+h-2),GRAY)
def text(d,x,y,s,fill='black',bold=False,anchor='ls'):
    d.fontmode='1'
    d.text((x,y),s,font=face('ms-sans-serif-bold.ttf' if bold else 'ms-sans-serif.ttf',11),fill=fill,anchor=anchor)
def screen(d,x,y,w,h,fill=TEAL):
    """A small monitor with its bezel."""
    d.rectangle((x,y,x+w-1,y+h-1),'black');d.rectangle((x,y,x+w-2,y+h-2),'white')
    d.rectangle((x+1,y+1,x+w-2,y+h-2),DARK);d.rectangle((x+1,y+1,x+w-3,y+h-3),GRAY)
    d.rectangle((x+3,y+3,x+w-5,y+h-5),DARK);d.rectangle((x+4,y+4,x+w-5,y+h-5),'white');d.rectangle((x+4,y+4,x+w-6,y+h-6),fill)
def box(d,x,y,w,h):
    """A computer case seen from the front."""
    d.rectangle((x,y,x+w-1,y+h-1),'black');d.rectangle((x,y,x+w-2,y+h-2),'white')
    d.rectangle((x+1,y+1,x+w-2,y+h-2),DARK);d.rectangle((x+1,y+1,x+w-3,y+h-3),GRAY)
def globe(d,cx,cy,r):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),'#0000ff','black')
    land=[[(-7,-8),(-1,-10),(2,-7),(-1,-4),(-3,-1),(-6,-2),(-9,-4)],[(-4,1),(0,2),(1,5),(-2,9),(-4,6)],[(5,-7),(9,-4),(10,1),(7,2),(5,-1),(3,-3)],[(6,5),(8,4),(7,7)]]
    for a in land:d.polygon([(cx+x*r/11,cy+y*r/11) for x,y in a],'#008000')
    for a in land[:3]:d.line([(cx+x*r/11,cy+y*r/11) for x,y in a[:3]],'#00ff00')
    d.arc((cx-r+2,cy-r+2,cx+r-2,cy+r-2),190,250,'#00ffff');d.ellipse((cx-r,cy-r,cx+r,cy+r),None,'black')
def icon(name):
    im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im);d.fontmode='1'
    if name=='computer':
        screen(d,5,1,23,18);d.line((10,6,13,6),'#00ffff');d.point((10,7),'#00ffff')
        d.rectangle((11,19,21,20),DARK);d.line((11,20,21,20),'black')
        box(d,2,21,29,8);d.line((18,24,26,24),'black');d.line((18,25,26,25),'white');d.rectangle((5,24,6,25),'#00ff00')
        d.line((4,30,28,30),DARK)
    if name=='network':
        d.line((8,17,8,27),'black');d.line((8,27,19,27),'black');d.line((9,18,9,26),'#ffff00');d.line((9,26,18,26),'#ffff00')
        screen(d,1,1,18,13);box(d,1,14,18,5);d.line((11,16,15,16),'black')
        screen(d,13,11,18,13);box(d,13,24,18,5);d.line((23,26,27,26),'black')
    if name=='bin':
        d.polygon([(6,7),(25,7),(22,30),(9,30)],'#c0c0c0','black')
        for x0,x1 in [(9,11),(13,14),(18,17),(22,20)]:d.line((x0,9,x1,28),'white');d.line((x0+1,9,x1+1,28),DARK)
        d.ellipse((5,3,26,10),'#dfdfdf','black');d.ellipse((8,5,23,9),'#404040',DARK)
        # Three arrows chase one another on the front of the bin.
        for a in [[(12,18),(15,13),(18,18),(16,18),(15,16),(14,18)],[(19,17),(21,21),(18,25),(18,23),(19,21),(17,19)],[(16,25),(11,25),(10,20),(12,20),(13,23),(16,23)]]:d.polygon(a,'#008000')
    if name=='book':
        d.polygon([(4,6),(8,2),(28,2),(28,25),(24,29),(4,29)],'black')
        d.polygon([(5,7),(8,3),(27,3),(24,7)],'white');d.polygon([(25,7),(27,4),(27,24),(25,27)],'#c0c0c0')
        for i in range(3):d.line((26,8+i*6,26,11+i*6),DARK)
        d.rectangle((5,7,24,28),NAVY);d.line((7,7,7,28),'#0000ff');d.rectangle((9,9,23,9),'#ffff00');d.rectangle((9,26,23,26),'#ffff00')
        globe(d,16,18,6)
    if name=='atlas':
        globe(d,15,14,12);d.arc((0,-1,30,29),285,75,'#808000',2);d.line((15,27,15,29),'#808000',3)
        d.polygon([(7,31),(9,29),(21,29),(23,31)],'#808000','black')
    if name=='media':
        d.rectangle((2,5,29,27),'black')
        for i in range(7):d.rectangle((4+4*i,7,5+4*i,8),'white');d.rectangle((4+4*i,24,5+4*i,25),'white')
        d.rectangle((4,11,27,21),'#00ffff');d.polygon([(4,21),(11,14),(17,21)],'#008080');d.polygon([(13,21),(20,16),(27,21)],'#008000');d.ellipse((21,12,24,15),'#ffff00')
        d.polygon([(13,11),(13,21),(21,16)],'white','black')
    return im
def shortcut(im):
    d=ImageDraw.Draw(im);d.rectangle((0,21,10,31),'white','black')
    d.line([(3,29),(3,27),(5,25),(7,25)],'black');d.line([(4,29),(4,27),(5,26),(7,26)],'black');d.polygon([(6,22),(9,25),(6,28)],'black')
    return im
def start_flag(d,x,y):
    """The sixteen pixel mark on the Start button."""
    rows=['....kk.kkkk....','.k.k.kkrrkggk..','r.rr.krrrkgggk.','.k..rkrrrkgggk.','r.rr.krrkkkggk.','.k.k.kkkkkkkkk.','b.bb.kbbkkyykk.','.b..bkbbbkyyyk.','b.bb.kbbbkyyyk.','.k.k.kbbkkkyyk.','....kkkkk..kkk.','....k........k.']
    ink=dict(k='black',r='#ff0000',g='#008000',b='#0000ff',y='#ffff00')
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            if c!='.':d.point((x+i,y+j),ink[c])
def window(picture,title):
    """The frame of an open program."""
    w,h=picture.width+8,picture.height+27
    im=Image.new('RGB',(w,h));d=ImageDraw.Draw(im);raised(d,0,0,w,h)
    d.rectangle((3,3,w-4,20),NAVY);text(d,8,16,title,'white',bold=True)
    if w>170:
        for i in range(3):
            x=w-22-18*i+(2 if i else 0);raised(d,x,5,16,14)
            if not i:d.line((x+4,8,x+10,14),'black',2);d.line((x+10,8,x+4,14),'black',2)
            if i==1:d.rectangle((x+3,7,x+11,15),None,'black');d.line((x+3,8,x+11,8),'black')
            if i==2:d.line((x+4,15,x+9,15),'black',2)
    im.paste(picture,(4,23))
    return im
def palette(im):
    """256 dithered colours, as the original startup screen was. Flat screens keep their exact colours."""
    im=im.convert('RGB')
    if im.getcolors(256):return im.quantize(256,dither=Image.Dither.NONE)
    # Count the flag several times over, or the sky takes nearly every colour.
    sample=Image.new('RGB',(im.width,im.height*2));sample.paste(im,(0,0))
    panes=im.crop((285,145,425,295))
    for k in range(12):sample.paste(panes,(k%4*140,im.height+k//4*150))
    return im.quantize(palette=sample.quantize(256),dither=Image.Dither.FLOYDSTEINBERG)
PROGRAMS=[('computer','My Computer','preferences'),('network',"Network|Neighborhood",'list.Countries'),('bin','Recycle Bin',None),
          ('book','World|Factbook','home'),('atlas','World Atlas','atlas.1949'),('media','Media Library','media')]
STEP=73
def desktop(clock='12:00 PM'):
    im=Image.new('RGB',(620,476),TEAL);d=ImageDraw.Draw(im)
    for i,(name,label,to) in enumerate(PROGRAMS):
        y=5+STEP*i;pic=icon(name)
        if i>2:pic=shortcut(pic)
        im.paste(pic,(32,y),pic)
        for j,line in enumerate(label.split('|')):text(d,48,y+46+13*j,line,'white',anchor='ms')
    d.rectangle((0,448,620,476),GRAY);d.line((0,449,620,449),'white')
    raised(d,2,452,55,22);start_flag(d,6,457);text(d,25,467,'Start',bold=True)
    raised(d,61,452,160,22);tiny=icon('book').resize((16,16),Image.Resampling.BOX);im.paste(tiny,(65,455),tiny);text(d,85,467,'World Factbook 98')
    sunken(d,539,452,79,22)
    d.polygon([(545,461),(548,461),(552,457),(552,469),(548,465),(545,465)],'#ffff00','black');d.arc((551,459,557,467),300,60,'black')
    text(d,612,467,clock,anchor='rs')
    return im
