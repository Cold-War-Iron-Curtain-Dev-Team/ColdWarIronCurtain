"""Build the Factbook's read-only CWIC data. No campaign scripts are executed."""
from pathlib import Path
from collections import Counter, defaultdict
from PIL import Image, ImageDraw
import re, json, sys, csv, unicodedata

HERE=Path(__file__).resolve().parent
MOD=HERE.parents[2]/'Cold War Iron Curtain'
LOC=MOD/'localisation/english'
ASSETS=HERE/'assets'
def read(p):
    return p.read_text(encoding='utf-8-sig',errors='replace')
def loc(file):
    return dict(re.findall(r'(?m)^\s*([\w.]+)\s*:\d*\s*"(.+)"',read(LOC/(file+'_l_english.yml'))))
def plain(s):
    return re.sub(r'§.|(?:\[GetNewspaperHeader\])','',s).replace('\\n','\n').replace('\\"','"').strip()
def dump(file,data):
    file.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
def parse(s):
    # Keep order and repeated, dated entries. Ignore conditions and effects within nested scopes.
    tokens=iter(re.findall(r'"[^"]*"|[{}=]|[^\s{}=]+',re.sub(r'#[^\n]*','',s)))
    def block():
        out=[]
        for k in tokens:
            if k=='}':break
            if k=='=' and out:
                v=next(tokens,'')
                out[-1]=(out[-1][0],block() if v=='{' else v.strip('"'))
            else:out.append((k,None))
        return out
    return block()
def at(items,when):
    rows=[]; later=[]
    for k,v in items:
        if re.fullmatch(r'\d{4}\.\d+\.\d+(?:\.\d+)?',k) and isinstance(v,list):
            date=tuple(map(int,k.split('.')))
            if date<=when: later.append((date,v))
        else:rows.append((k,v))
    for _,v in sorted(later,key=lambda r:r[0]):rows.extend(v)
    return rows
DATES=[(1949,5,23,1),(1980,1,1,12)]
names={'USA':'United States','SOV':'Soviet Union','PRC':"People’s Republic of China",'CHI':'Republic of China','ENG':'United Kingdom','AST':'Australia','RAJ':'India','DDR':'East Germany','WGR':'West Germany','GER':'Germany (special record)','KOR':'South Korea','KPA':'North Korea','FRA':'France','JAP':'Japan','CUB':'Cuba','BRA':'Brazil','EGY':'Egypt','SAF':'South Africa','ARG':'Argentina','CZE':'Czechoslovakia','YUG':'Yugoslavia','POL':'Poland','CAN':'Canada','ISR':'Israel','ITA':'Italy','VIN':'North Vietnam','VIE':'South Vietnam','IDN':'Indonesia','ETH':'Ethiopia','MEX':'Mexico','TUR':'Turkey','AUS':'Austria'}
tags={}
for p in sorted((MOD/'common/country_tags').glob('0*.txt')):
    tags.update(re.findall(r'(?m)^\s*(\w{3})\s*=\s*"countries/(.+?)\.txt"',read(p)))
def countries():
    states=loc('state_names'); vp=loc('victory_points'); cn=loc('countries')
    prov={}; region={}; bytag=defaultdict(list); cores=defaultdict(list); bystate={}
    for row in csv.reader(read(MOD/'map/definition.csv').splitlines(),delimiter=';'):
        if len(row)>=8 and row[0].isdigit():prov[row[0]]=row[-1].strip()
    regions=['','Europe','North America','South America','Oceania','Africa','Asia','Middle East','Antarctica']
    for p in sorted((MOD/'history/states').glob('*.txt')):
        state=dict(parse(read(p))).get('state',[])
        d=dict(state); sid=d.get('id','')
        if not sid: continue
        c=Counter(prov.get(k) for k,_ in d.get('provinces',[]))
        if c:
            code=c.most_common(1)[0][0]
            if code in '12345678':region[sid]=regions[int(code)]
        hist=d.get('history',[])
        label=states.get('STATE_'+sid,p.stem.partition('-')[2].strip() or 'State '+sid)
        for i,when in enumerate(DATES):
            rows=at(hist,when); owner=dict(rows).get('owner')
            cities=[]; claim=set()
            for k,v in rows:
                if k=='add_core_of':claim.add(v)
                if k=='remove_core_of':claim.discard(v)
                if k=='victory_points' and isinstance(v,list) and len(v)>=2:
                    city=vp.get('VICTORY_POINTS_'+v[0][0])
                    if city and v[1][0].isdigit():cities.append((int(v[1][0]),city))
            bystate[i,sid]=(label,max(cities)[1] if cities else '',owner)
            if owner:bytag[i,owner].append(sid)
            for t in sorted(claim):cores[i,t].append(sid)
    result=[]
    for p in sorted((MOD/'history/countries').glob('*.txt')):
        t=p.name[:3].upper()
        if t not in tags:continue
        hist=parse(read(p)); snaps=[]
        for i,when in enumerate(DATES):
            items=at(hist,when); d=dict(items); capital=d.get('capital','')
            if isinstance(capital,list):capital=dict(capital).get('state','')
            party=''
            for k,v in items:
                if k=='set_politics' and isinstance(v,list):party=dict(v).get('ruling_party',party)
            label,city,owner=bystate.get((i,capital),('','',None))
            land=bytag[i,t];core=cores[i,t]
            footprint=land or core or ([capital] if capital else [])
            rel=Counter(bystate[i,j][2] for j in core if bystate[i,j][2] in tags and bystate[i,j][2]!=t)
            r=Counter(region[j] for j in footprint if j in region)
            snaps.append(dict(seat=label,city=city,party=party.replace('_',' '),states=len(land),cores=len(core),
                places=[bystate[i,j][0] for j in footprint[:4] if (i,j) in bystate],region=r.most_common(1)[0][0] if r else '',
                others=[v for v,_ in rel.most_common(3)],official=cn.get(t+'_'+party,cn.get(t,''))))
        name=names.get(t) or cn.get(t) or snaps[0]['official'] or cn.get(t+'_neutrality') or cn.get(t+'_Social_Democratic') or p.stem[3:].lstrip(' -_') or tags[t]
        result.append(dict(tag=t,title=plain(name),file=p.name,years=snaps))
    assert len(tags)==len({r['tag'] for r in result})==len(result), 'Country coverage mismatch'
    return result

def museum():
    txt=read(MOD/'events/CWIC_Museum_events.txt'); labels=loc('CWIC_Museum')
    art=dict(re.findall(r'name\s*=\s*"([^"]+)"\s*texturefile\s*=\s*"([^"]+)"',read(MOD/'interface/CWIC_Museum_news.gfx')+'\n'+read(MOD/'interface/CWIC_windows_95.gfx')))
    credits={r[0]:r[1:5] for r in csv.reader(read(HERE.parents[1]/'assets/museum_news/pictures.tsv').splitlines(),delimiter='\t') if r and not r[0].startswith('#')}
    # Link a dated country event to its news ID rather than guessing from the prose.
    dates={int(n):int(y) for y,n in re.findall(r'date\s*>\s*(\d{4})\.\d+\.\d+\s*\}\s*news_event\s*=\s*\{\s*id\s*=\s*cwic_museum\.(\d+)',txt)}
    for block in re.split(r'(?m)^news_event\s*=\s*\{',txt)[1:]:
        refs=re.findall(r'\bid\s*=\s*cwic_museum\.(\d+)',block.split('\n}',1)[0])
        if refs and int(refs[0]) in dates:
            for ref in refs[1:]:
                if int(ref)==int(refs[0])+100:dates.setdefault(int(ref),dates[int(refs[0])])
    rows=[]
    for match in re.finditer(r'(?m)^news_event\s*=\s*\{([^}]+)',txt):
        x=match[1]; title=re.search(r'\btitle\s*=\s*(cwic_museum\.(\d+)\.t)\b',x)
        if not title:continue
        n=title[2]; key='cwic_museum.'+n
        pic=re.search(r'\bpicture\s*=\s*(\w+)',x); image=art.get(pic[1],'') if pic else ''
        credit=credits.get(Path(image).name,[])
        if image and not (MOD/image).exists():image=''
        heading=plain(labels.get(key+'.t','')); body=plain(labels.get(key+'.d',''))
        if heading and body:
            rows.append(dict(id='museum.'+n,title=heading,body=body,group='Museum',year=dates.get(int(n)),image=image,credit=credit,source='CWIC Museum • '+key))
    return rows

def sprites(records):
    flags=MOD/'gfx/flags'; table={p.name:p for p in sorted(flags.glob('*.tga'))}
    sheet=Image.new('RGB',(24*60,((len(records)+23)//24)*40),'#253751')
    for i,r in enumerate(records):
        t=r['tag']; f=next((table[n] for n in (t+'_49.tga',t+'_'+r['years'][0]['party'].replace(' ','_')+'.tga',t+'.tga') if n in table),None)
        if f:
            with Image.open(f) as im:sheet.paste(im.convert('RGB').resize((57,37),Image.Resampling.LANCZOS),((i%24)*60,i//24*40))
            r.update(flag=i,flagSource=f.name)
    sheet.save(ASSETS/'flags.png',optimize=True)

if __name__=='__main__':
    ASSETS.mkdir(exist_ok=True)
    records=countries()
    sprites(records)
    exhibits=museum()
    dump(HERE/'records.json',dict(countries=records,museum=exhibits))
    print(len(records),'countries',sum('flag' in r for r in records),'flags',len(exhibits),'museum records',sum(bool(r['image']) for r in exhibits),'pictures')
