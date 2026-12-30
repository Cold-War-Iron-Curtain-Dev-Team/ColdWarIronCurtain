"""Lay out pages and their hit regions together. No handwritten native coordinates."""
from art import *
import re, collections
BOOK=json.loads((HERE/'catalogue.js').read_text(encoding='utf8').split('=',1)[1].strip(';\n'))
ART={a['id']:a for a in BOOK['articles']}
FILMS={a['id']:a for a in BOOK['media']}
TOUR=BOOK['tour']
PICS=[a for a in ART.values() if a.get('image')]
PHOTOS=[50,76,63,3,79,93,99]
flags=Image.open(ASSETS/'flags.png').convert('RGB')
groups=list(dict.fromkeys(a['group'] for a in ART.values()))
SIZES={'tap':(174,25),'entry':(270,26),'word':(32,17),'key':(87,27),'icon':(98,69),'pic':(58,54)}
class Page:
    def __init__(self,id,head=None,section='REFERENCE',image=None):
        self.id=id;self.links=collections.defaultdict(list)
        self.image=image if image is not None else Image.new('RGB',(620,476),PAPER)
        self.d=ImageDraw.Draw(self.image)
        if head:
            rect(self.d,0,0,620,66,INK)
            rect(self.d,0,63,620,3,'#d2b472')
            label(self.d,18,10,'CWIC    /    '+section.upper(),12,GOLD,'b',limit=588)
            for sz in (23,21,19,17,15):
                if font(sz,'serif').getlength(head)<585:break
            label(self.d,17,30,head,sz,'white','serif',limit=585)
    def hit(self,kind,x,y,to):
        w,h=SIZES[kind]
        assert 0<=x<=620-w and 0<=y<=476-h,(x,y,kind,self.id)
        self.links[kind].append((x,y,to))
    def button(self,x,y,name,to,kind='tap',dark=False):
        w,h=SIZES[kind]
        rect(self.d,x,y,w,h,BLUE if dark else '#e1e7ef','#97a8ba')
        label(self.d,x+7,y+h//2,name,12,'white' if dark else BLUE,'b','lm',w-11)
        self.hit(kind,x,y,to)
    def footer(self,prev=None,nxt=None,mid=None):
        rect(self.d,0,434,620,42,'#c9d0d8')
        for x,pair in [(8,prev),(223,mid),(438,nxt)]:
            if pair:self.button(x,442,*pair,dark=True)
    def text(self,x,y,s,w=563,n=15,gap=20):
        for i,line in enumerate(wrap(s,w,n)):
            line_at(self,x,y+gap*i,line,n)

def wrap(text,width,n):
    lines=[];line=[];x=0;f=font(n,'serif')
    for token in re.split(r'(\[\[.*?\]\]|\n|[^\s\[]+)',text):
        if token=='\n':
            lines.append(line);line=[];x=0;continue
        if not token.strip():continue
        dest=None
        if token.startswith('[['):
            parts=token[2:-2].split('|',1);dest=parts[0];token=parts[-1]
        while f.getlength(token)>width:
            i=1
            while f.getlength(token[:i+1])<=width:i+=1
            if line:lines.append(line);line=[];x=0
            lines.append([(0,token[:i],None,0)]);token=token[i:]
        length=math.ceil(f.getlength(token))
        if x+length>width:lines.append(line);line=[];x=0
        if token[:1] in '.,!?:' and x>=4:x-=4
        line.append((x,token,dest,length));x+=length+4
    if line:lines.append(line)
    return lines
def line_at(pg,x,y,line,n=15):
    for dx,t,to,w in line:
        label(pg.d,x+dx,y,t,n,BLUE if to else INK,'serif','la')
        if to:
            rect(pg.d,x+dx,y+n+1,w,1,BLUE)
            for j in range(0,w,32):pg.hit('word',x+dx+max(0,min(j,w-32)),y+1,'+'+to)
def pic(a,size):
    return ImageOps.fit(Image.open(MOD/a['image']).convert('RGB'),size,centering=(.5,.42))
def part(id,i):
    return id+(':'+str(i) if i else '')
def articles():
    for id,a in ART.items():
        lines=wrap(a['body'],388,15)
        batches=[lines[i:i+17] for i in range(0,len(lines),17)]
        is_country=id.startswith('country.')
        year=a.get('year')
        if is_country:batches.extend([wrap(a['scenario'],388,15)])
        for k,batch in enumerate(batches):
            details=is_country and k==len(batches)-1
            sub='CWIC scenarios' if details else a['group']+('   /   '+str(year) if year else '')
            if id in TOUR:sub+='    •   World tour '+str(TOUR.index(id)+1)+'/12'
            pg=Page(part(id,k),a['title'],sub+f'     •    {k+1}/{len(batches)}')
            d=pg.d
            for j,line in enumerate(batch):line_at(pg,16,76+j*19,line)
            rect(d,414,66,206,368,'#e7e6db')
            label(d,16,409,a['source'].replace('https://',''),11,'#4d6175',limit=382)
            y=81
            if is_country:
                f=a['flag'];x0=f%24*60;y0=f//24*40
                pg.image.paste(flags.crop((x0,y0,x0+57,y0+37)),(430,y))
                label(d,501,y+8,a['tag'],20,INK,'b');y+=45
                label(d,430,y,a['region'],13,INK,'b',limit=170);y+=25
                for name,dest in [('Historical atlas','atlas.'+('1980' if year and year>=1980 else '1949')),('Live campaign','live.'+a['tag']),('Main article' if details else 'Scenario files',id if details else part(id,len(batches)-1))]:
                    pg.button(430,y,name,dest,dark=True);y+=29
            elif a.get('image'):
                pg.image.paste(pic(a,(174,102)),(430,y));y+=105
                pg.button(430,y,'Enlarge photograph','photo.'+id);y+=32
            if a.get('media'):
                f=a['media'];pg.image.paste(Image.open(ASSETS/(f+'.jpg')).resize((174,130)),(430,y));y+=133
                pg.button(430,y,'Play film','film.'+f,dark=True);y+=31
            label(d,430,y+4,'SEE ALSO',11,BLUE,'b');y+=23
            for to in a['see']:
                if y>405:break
                pg.button(430,y,ART[to]['title'],'+'+to);y+=29
            prev=('‹ Previous page',part(id,k-1)) if k else ('‹ '+a['group'],'list.'+a['group'])
            nxt=('More  ›',part(id,k+1)) if k+1<len(batches) else ('Next entry  ›',a['next'])
            if id in TOUR:
                t=TOUR.index(id)
                if not k:prev=('‹ Previous stop',TOUR[t-1]) if t else ('‹ Tour index','tour')
                if k==len(batches)-1:nxt=('Next stop  ›',TOUR[t+1]) if t+1<len(TOUR) else ('Tour index','tour')
            pg.footer(prev,nxt,('My campaign','live.self') if id in TOUR else ('Contents','index'))
            yield pg

def lists(id,name,rows,back='index'):
    pages=[rows[i:i+24] for i in range(0,len(rows),24)]
    for i,batch in enumerate(pages):
        pg=Page(part(id,i),name,f'Index    /    {len(rows)} entries    •    {i+1}/{len(pages)}')
        for j,(s,to) in enumerate(batch):pg.button(24+298*(j//12),78+(j%12)*29,s,to,'entry')
        pg.footer(('‹ Earlier',part(id,i-1)) if i else None,('Later  ›',part(id,i+1)) if i+1<len(pages) else None,('Index',back))
        yield pg
def shelves():
    pg=Page('index','Encyclopedia','World Factbook 98')
    for j,group in enumerate(groups+['Timeline','Guided tour','Media','Atlas']):
        to={'Timeline':'timeline','Guided tour':'tour','Media':'media','Atlas':'atlas.1949'}.get(group,'list.'+group)
        pg.button(21+j%2*300,82+34*(j//2),group,to,'entry')
    label(pg.d,22,268,'COUNTRY DIRECTORY    /    JUMP TO LETTER',13,BLUE,'b')
    countries=sorted((a for a in ART.values() if a['group']=='Countries'),key=lambda a:a['title'].lower())
    for j,l in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        found=next((i for i,a in enumerate(countries) if a['title'].upper().startswith(l)),None)
        if found!=None:pg.button(20+j%6*98,285+29*(j//6),l,part('list.Countries',found//24),'key',True)
    pg.footer(('Home','home'),('Preferences','preferences'),('My campaign','live.self'))
    yield pg
    for group in groups:
        rows=[(a['title']+('  •  '+a['tag'] if a.get('tag') else ''),id) for id,a in ART.items() if a['group']==group]
        yield from lists('list.'+group,group,sorted(rows,key=lambda r:ART[r[1]]['title'].lower()))
    yield from lists('timeline','Timeline',[(str(a['year'])+'    '+a['title'],a['id']) for a in sorted(ART.values(),key=lambda a:a.get('year') or 0) if a.get('year')])
    yield from lists('tour','The Cold War   /   1949–1991',[(str(i+1)+'    '+str(ART[id]['year'])+'   •   '+ART[id]['title'],id) for i,id in enumerate(TOUR)])

def atlas():
    colors=['#2c547e','#9eaf77','#e8b882','#c88979','#e2d7a9','#8cc2ac','#a198be','#c5cb8f']
    for year,geo in BOOK['atlas'].items():
        pg=Page('atlas.'+year,'Political atlas    /    '+geo['date'],'Historical map    •    CShapes 2.0    /    CC BY-NC-SA 4.0')
        im=Image.open(ASSETS/('atlas/'+year+'.png')).convert('L')
        pal=Image.new('P',im.size);pal.paste(im)
        pal.putpalette([int(colors[1+(i-1)%7 if i else 0][j:j+2],16) for i in range(256) for j in [1,3,5]])
        pg.image.paste(pal.convert('RGB').resize((620,310),Image.Resampling.LANCZOS),(0,67))
        for i,y in enumerate(BOOK['atlas']):pg.button(15+i*100,387,y,'atlas.'+y,'key',year==y)
        pg.footer(('Countries','list.Countries'),('Map directory','areas.'+year),('Live campaign','live.self'))
        yield pg
        yield from lists('areas.'+year,'Places    /    '+geo['date'],sorted((name+'    /    '+str(cap),'+'+'country.'+tag) for name,cap,tag,x,y in geo['areas'] if tag),'atlas.'+year)

def special():
    # The application state remembers the target article behind a desktop or settings visit.
    for k in ('win95','mac8','mac9'):
        pg=Page('desk.'+k,image=Image.open(UI/('desktop_'+k+'.png')).convert('RGB'))
        if k=='win95':
            for j,(_,_,to) in enumerate(win95.PROGRAMS):
                if to:pg.hit('icon',0,2+win95.STEP*j,to)
            pg.hit('tap',61,450,'home')
            for x in (2,25):pg.hit('word',x,454,'preferences')
        else:
            for j,to in enumerate(['home','atlas.1949','media','preferences']):pg.hit('icon',515,36+j*92,to)
        yield pg
    pg=Page('home',image=Image.open(UI/'home.png').convert('RGB'))
    for j,to in enumerate(['index','atlas.1949','media','tour','timeline','list.Museum']):
        pg.hit('entry',75,51+j*49,to);pg.hit('tap',90,71+j*49,to)
    for j,n in enumerate(PHOTOS):pg.hit('pic',0,28+57*j,'museum.'+str(n))
    yield pg
    pg=Page('preferences','Computers and reading','Control panel')
    pg.text(22,86,'Choose a computer. The first visit runs its startup sequence. Switching returns you to the article you were reading.')
    for j,t in enumerate(BOOK['themes']):
        pg.button(28+j*193,163,t['system'],'!'+t['id'],dark=True)
        label(pg.d,29+j*193,200,t['name'],13,INK,'serif')
    pg.text(24,259,'Blue references open a second window. Drag its frame to compare entries. Choose Replace to continue in the first window or Swap to exchange them.')
    pg.button(24,360,'Restart computer','!restart')
    pg.button(221,360,'Resume reading','!resume')
    pg.button(418,360,'Link mode: toggle','!mode')
    pg.footer(('Desktop','!desktop'),('Home','home'),('Contents','index'))
    yield pg
    pg=Page('live','Live campaign','Read-only    /    Current save')
    pg.text(20,90,'These figures follow the campaign. Game names, alliances and borders can change independently of the historical maps.')
    rect(pg.d,16,160,587,221,'#1c3451')
    pg.footer(('Historical atlas','atlas.1949'),('World tour','tour'),('Countries','list.Countries'))
    yield pg
    pg=Page('media','Media library','Film   /   Sound   /   Photography')
    for j,m in enumerate(FILMS.values()):
        x=24+198*j;pg.image.paste(Image.open(ASSETS/(m['id']+'.jpg')).resize((174,131)),(x,101))
        pg.button(x,241,m['title'],'film.'+m['id'],dark=True)
        pg.button(x,276,'Sound   •   '+str(m['year']),'audio.'+m['id'])
        label(pg.d,x,78,str(m['year'])+'    /    00:06',13,INK,'b')
    pg.button(24,342,'Photo album','photo.'+PICS[0]['id'],dark=True)
    pg.button(222,342,'Museum','list.Museum')
    pg.button(420,342,'World tour','tour')
    pg.footer(('Home','home'),('Index','index'),('Timeline','timeline'))
    yield pg
    for i,a in enumerate(PICS):
        pg=Page('photo.'+a['id'],a['title'],f'Museum    /    Photograph {i+1} of {len(PICS)}')
        im=Image.open(MOD/a['image']).convert('RGB')
        im=ImageOps.contain(im,(576,323));pg.image.paste(im,((620-im.width)//2,75))
        label(pg.d,20,408,'   •   '.join(a.get('credit',[])[1:3]) or a['source'],12,INK,limit=570)
        pg.footer(('‹ Previous','photo.'+PICS[i-1]['id']),('Next  ›','photo.'+PICS[(i+1)%len(PICS)]['id']),('Read article','+'+a['id']))
        yield pg
    for key,m in FILMS.items():
        for mode in ['film','audio']:
            pg=Page(mode+'.'+key,m['title'],mode+'    •    '+str(m['year'])+'    /    '+m['author'])
            rect(pg.d,16,81,260,237,'#a9a9aa',INK)
            rect(pg.d,25,91,242,182,'black')
            if mode=='film':pg.image.paste(Image.open(ASSETS/(key+'.jpg')),(26,92))
            else:
                label(pg.d,145,172,'♪',50,'white','serif','mm')
                label(pg.d,145,222,'AUDIO ONLY',13,'white','b','mm')
            for j in range(2):pg.button(38+112*j,281,'▶   0:0'+str(j*3),'!play'+str(j+1),'key')
            pg.text(296,85,m['note'],302,14)
            pg.button(296,235,'Replay chapter','!replay')
            pg.button(296,266,'Subtitles on / off','!cc')
            pg.button(296,297,'Audio only' if mode=='film' else 'Picture and sound',('audio.' if mode=='film' else 'film.')+key)
            label(pg.d,18,337,'Select either three-second chapter. Sound finishes at the chapter boundary.',13,BLUE)
            rect(pg.d,17,361,582,57,INK)
            pg.footer(('Media','media'),('Related article','+'+m['article']),('World tour','tour'))
            yield pg
def allpages():
    yield from special()
    yield from shelves()
    yield from atlas()
    yield from articles()
if __name__=='__main__':
    ids=set();counts=collections.Counter();links=set()
    for p in allpages():
        assert p.id not in ids
        ids.add(p.id)
        for k,hits in p.links.items():
            counts[k]=max(counts[k],len(hits));links.update(t for x,y,t in hits)
    print(len(ids),counts,'unresolved:',{x for x in links if x.lstrip('+') not in ids and not x.startswith(('live.','!'))})
