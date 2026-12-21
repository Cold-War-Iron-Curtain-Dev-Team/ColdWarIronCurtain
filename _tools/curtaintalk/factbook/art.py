"""The 620 x 476 card sits between two control strips on the colour machines."""
from extract import HERE,MOD,ASSETS,Image,ImageDraw
from PIL import ImageFont,ImageOps
import os,math,json
from functools import lru_cache
import numpy as np
ROOT=MOD/'gfx/interface/cwic_factbook'
UI=ROOT/'ui'
UI.mkdir(parents=True,exist_ok=True)
COL=['#121931','#203e76','#295d94','#5083b3','#aac6dc','#ecf3fb','#cfaf72','#ebd39b']
PAPER='#fbf8ef'
INK='#162c47'
BLUE='#144981'
GOLD='#f6d08c'
@lru_cache(None)
def font(n,k='sans'):
    family={'sans':'Sans','b':'Sans-Bold','serif':'Serif','sb':'Serif-Bold','mono':'SansMono','italic':'Serif-Italic'}[k]
    return ImageFont.truetype('DejaVu'+family+'.ttf',n)
def label(d,x,y,s,n=14,c=INK,k='sans',anchor='lt',limit=None):
    if limit:
        while len(s)>1 and font(n,k).getlength(s)>limit:s=s[:-2]+'…'
    d.text((x,y),s,font=font(n,k),fill=c,anchor=anchor)
def rect(d,x,y,w,h,fill,edge=None):
    d.rectangle((x,y,x+w-1,y+h-1),fill,edge)
def bevel(d,x,y,w,h,fill='#c0c0c0',down=False):
    a,b=('#494949','#fff') if down else ('#fff','#494949')
    rect(d,x,y,w,h,b);rect(d,x,y,w-1,h-1,a);rect(d,x+2,y+2,w-4,h-4,fill)
def indexed(image,n=128):
    return image.convert('RGB').quantize(n,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
def classic(im):
    colors=Image.new('P',(1,1))
    colors.putpalette([20,21,26,65,78,148,164,165,170,253,253,251]+[20,21,26]*252)
    return im.convert('RGB').quantize(palette=colors,dither=Image.Dither.NONE)
def save(im,name,n=128):
    indexed(im,n).save(UI/(name+'.png'),optimize=True)
def gradient(w,h,a,b):
    return ImageOps.colorize(Image.linear_gradient('L').resize((w,h)),a,b)
@lru_cache(None)
def globe(size):
    atlas=np.asarray(Image.open(ASSETS/'atlas/1980.png').convert('L'))
    v,u=np.mgrid[-1:1:size*1j,-1:1:size*1j];r=u*u+v*v
    z=np.sqrt(np.maximum(0,1-r));lat=np.arcsin(np.clip(-v*.88+z*.475,-1,1))
    lon=np.arctan2(u,z*.88+v*.475)+.34
    area=atlas[((.5-lat/math.pi)*719).astype(int),((.5+lon/(2*math.pi))*1439).astype(int)%1440]
    border=(np.roll(area,1,0)!=area)|(np.roll(area,1,1)!=area)
    grid=(np.abs(np.sin(lon*12))<.034)|(np.abs(np.sin(lat*12))<.034)
    shade=np.clip(.1+.8*z-.33*u-.23*v,.12,1.22)
    col=np.where((area>0)[:,:,None],np.array([201,184,134]),np.array([41,106,163]))*shade[:,:,None]
    col[border]*=.72;col[grid]+=24
    col+=np.power(np.maximum(0,r),9)[:,:,None]*np.array([47,72,94])
    return Image.fromarray(np.dstack((np.clip(col,0,255),255*(r<1))).astype('uint8'))
def emblem(im,x,y,s):
    sphere=globe(s);im.paste(sphere,(x,y),sphere)
def frame(os):
    if os=='mac8':return
    w,h=860,594
    base='#e3e0ce' if os=='win98' else '#c4d9db'
    im=gradient(w,h,base,'#827d72' if os=='win98' else '#638c9b')
    d=ImageDraw.Draw(im)
    for i,c in enumerate(['#494741','#f8f8ed',base,'#a39f97','#383832','#0d151b']):
        m=[0,2,5,15,20,25][i]
        d.rounded_rectangle((m,m,859-m,538-m//2),27-m//2,fill=c)
    d.rounded_rectangle((26,31,834,515),6,fill='black')
    for x in (30,740):
        rect(d,x,35,90,476,'#b6bec7' if os=='win98' else '#d8d9de')
    for x in (30,740):
        for j in range(14):rect(d,x+6+5*j,490,2,11,'#687077')
    rect(d,120,35,620,476,'#070809')
    label(d,15,553,'CWIC',13,'#242a33','b')
    for j in range(29):rect(d,294+j*6,576,3,7,'#596066')
    d.ellipse((490,575,501,586),'#9ffa55','#324421')
    save(im,'case_'+os)
def home(p):
    im=gradient(620,476,'#245697','#071b3b');d=ImageDraw.Draw(im)
    for y in range(15,476,36):d.line((0,y,620,y),'#285789')
    for x in range(14,620,36):d.line((x,0,x,476),'#244e7b')
    emblem(im,292,32,371)
    rect(d,0,0,620,27,'#07182f');label(d,16,7,'C W I C    •    M U L T I M E D I A    R E F E R E N C E',12,'#f4ebd6','b')
    for i,num in enumerate([50,76,63,3,79,93,99]):
        a=next(z for z in p['articles'] if z['id']=='museum.'+str(num))
        pic=Image.open(MOD/a['image']).convert('RGB')
        im.paste(ImageOps.fit(pic,(58,56),centering=(.5,.33)),(0,28+57*i))
    rect(d,58,27,2,403,GOLD)
    for i,(name,sub) in enumerate([('Encyclopedia','Articles, people and countries'),('World Atlas','Six maps across four decades'),('Media Library','Film, photographs and sound'),('Guided Tours','From Washington to Moscow'),('Timeline','Browse events by decade'),('Museum','Culture and technology')]):
        y=55+i*49
        rect(d,81,y,3,29,GOLD)
        label(d,94,y,name,18,'white','b');label(d,94,y+22,sub,12,'#c7e2fe','italic')
    d.polygon([(0,410),(620,369),(620,476),(0,476)],'#081628')
    d.line((0,410,620,369),GOLD,2)
    label(d,79,361,'WORLD',22,GOLD,'serif')
    label(d,72,398,'FACTBOOK',51,'#f2f0e5','serif')
    label(d,398,382,'98',80,'#a6c9e8','serif')
    label(d,509,415,'COLD WAR',13,GOLD,'b');label(d,509,434,'IRON CURTAIN',11,'#eff5ef','b')
    save(im,'home',256)
    return im
def desktop(os):
    win=os=='win98';im=Image.new('RGB',(620,476),'#008282') if win else gradient(620,476,'#243e7a','#719cb0')
    d=ImageDraw.Draw(im)
    if not win:
        for y in range(22,476,3): d.line((0,y,620,y),'#496693')
        rect(d,0,0,620,23,'#eeeded');label(d,10,5,'◆   File    Edit    View    Special    Help',13,'#14151a','b')
        label(d,553,5,'Finder',14,'black','b')
    else:
        bevel(d,0,444,620,32);bevel(d,3,447,82,26);label(d,14,453,'▣  Start',14,'black','b')
        bevel(d,94,447,174,26,down=True);label(d,104,453,'World Factbook 98',14,'black')
        label(d,558,453,'12:00',14,'black')
    for i,name in enumerate(['Factbook','World Atlas','Media','Preferences']):
        x=48 if win else 565;y=58+92*i
        if i==1:emblem(im,x-22,y-18,45)
        else:
            bevel(d,x-22,y-18,45,38,'#e6e4d8')
            rect(d,x-17,y-13,34,6,'#0f3d88')
            if i==0:
                for j in range(3):rect(d,x-14,y+j*5,26,2,'#34395d')
            if i==2:d.polygon([(x-6,y-5),(x-6,y+13),(x+10,y+4)],'#305ba4')
            if i==3:
                for j in range(3):
                    rect(d,x-12+11*j,y-4,2,17,'black');bevel(d,x-14+11*j,y-2+j*4,8,6)
        label(d,x,y+30,name,13,'#08162c','b','mt')
        label(d,x-1,y+29,name,13,'white','b','mt')
    save(im,'desktop_'+os)
    return im
def startup(os,i):
    win=os=='win98'
    im=Image.new('RGB',(620,476),'#080a0c' if win else '#a4a5aa');d=ImageDraw.Draw(im)
    if i<1:return Image.new('RGB',im.size,'#08090b')
    if win:
        if i<4:
            for j,s in enumerate(['CWIC  Multimedia PC   /   BIOS  4.51','Pentium II   350 MHz','Memory test:  65536K  OK','Primary master     IDE Hard Disk','Secondary master   ATAPI CD-ROM','Starting Windows 98...'][:2*i]):
                label(d,20,28+22*j,s,15,'#d8d9d6','mono')
            return im
        im=gradient(620,476,'#5d9bc7','#e1f3f9'); d=ImageDraw.Draw(im)
        for x in range(-200,920,38):d.line((310,214,x,468),'#cfe6f6',2)
        emblem(im,211,44,198)
        label(d,310,266,'Windows',54,'#0b171e','b','mt')
        label(d,462,266,'98',54,'#193856','serif')
        label(d,310,345,'C O L D   W A R    •    M U L T I M E D I A',12,INK,'b','mt')
        rect(d,0,452,620,24,'#1a377c')
        for j in range(7):rect(d,((i-4)*79+j*11)%620,454,8,18,'#b3e1ff')
    else:
        if i<4:
            bevel(d,289,210,42,51);rect(d,295,216,30,24,'#edf0ff','black')
            label(d,310,218,':)',15,INK,'b','mt');rect(d,307,247,17,2,'#131313')
        else:
            bevel(d,110,99,400,255,'#fdfdfb');emblem(im,260,122,100)
            label(d,310,237,'Mac OS 9',37,'#232b38','serif','mt')
            label(d,310,290,'Welcome to Mac OS 9' if i<6 else 'Starting Up…',15,'#14151a','b','mt')
            bevel(d,163,316,294,16,down=True);rect(d,166,319,max(1,(i-4)*32),10,'#47569b')
            for j in range(max(0,(i-5)*2)):
                x=16+38*j;bevel(d,x,424,32,32,'white');rect(d,x+6,429,20,15,COL[j%7],'#28273c')
                label(d,x+12,446,chr(65+j),8,INK,'b')
    return im
def assets(p):
    h=home(p)
    for os in ['win98','mac9','mac8']:
        frame(os);desk=desktop(os)
        if os=='mac8':
            classic(desk).save(UI/'desktop_mac8.png');classic(h).save(UI/'home_mac8.png');continue
        frames=[]
        for i in range(18):
            im=startup(os,i) if i<14 else desk.copy()
            if i>=15:
                w=[130,340,558][i-15];th=round(w*.74)
                im.paste(h.resize((w,th),Image.Resampling.LANCZOS),((620-w)//2,(476-th)//2))
            frames.append(im)
        sheet=Image.new('RGBA',(624*19,476))
        for i,im in enumerate(frames):sheet.paste(indexed(im,128).convert('RGB'),(i*624,0))
        sheet.save(UI/('startup_'+os+'.png'),optimize=True)
if __name__=='__main__':
    assets(json.loads((HERE/'catalogue.js').read_text(encoding='utf8').split('=',1)[1].strip(';\n')))
