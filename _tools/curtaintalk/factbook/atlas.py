"""Create each separately credited historical atlas from the CShapes 2.0 GeoJSON."""
from extract import HERE,ASSETS,dump
from PIL import Image, ImageDraw
import sys,json,re,unicodedata,math,datetime

codes="""USA United States of America
SOV Russia (Soviet Union)
ENG United Kingdom
PRC China
CHI Taiwan
WGR German Federal Republic
DDR German Democratic Republic
KPA Korea, People's Republic of
KOR Korea, Republic of
CZE Czechoslovakia
RAJ India
ITA Italy/Sardinia
AUS Austria
ROM Rumania
SPR Spain
FIN Finland
PER Iran (Persia)
VIN Vietnam, Democratic Republic of
VIN Vietnam (Annam/Cochin China/Tonkin)
VIE Vietnam, Republic of
FRA France
AST Australia
BRA Brazil
ARG Argentina
SAF South Africa
TUR Turkey (Ottoman Empire)
EGY Egypt
CUB Cuba
YUG Yugoslavia
MEX Mexico
JAP Japan
ISR Israel
CAN Canada
POL Poland
UKR Ukraine
BEL Belgium
DEN Denmark
NOR Norway
POR Portugal
HOL Netherlands
ICE Iceland
HUN Hungary
LUX Luxembourg
BUL Bulgaria
GRE Greece
AFG Afghanistan
PAK Pakistan
DOC Congo, Democratic Republic of (Zaire)
ETH Ethiopia
NZL New Zealand
SWI Switzerland
SWE Sweden"""
def norm(name):
    return re.sub('[^a-z]','',unicodedata.normalize('NFKD',name.lower()))
def main(raw):
    countries=json.loads((HERE/'records.json').read_text(encoding='utf8'))['countries']
    manual={s[4:]:s[:3] for s in codes.splitlines()}
    tags={r['tag'] for r in countries}
    lookup={norm(n):r['tag'] for r in countries for n in
            [r['title'],re.sub(r'\.txt$','',r['file'][3:].lstrip(' -_'))]}
    data=json.loads(raw.read_text(encoding='utf8'))['features']
    output=ASSETS/'atlas';output.mkdir(exist_ok=True)
    records={}
    def pt(p):
        return (round((p[0]+180)*4),round((90-p[1])*4))
    def date(p,prefix):
        return tuple(p['gw'+prefix+k] for k in ('year','month','day'))
    for year,mo,day in [(1949,5,23),(1960,12,31),(1975,12,31),(1980,1,1),(1989,12,31),(1991,12,31)]:
        stamp=(year,mo,day)
        mapimg=Image.new('P',(1440,720),0)
        draw=ImageDraw.Draw(mapimg); rows=[]
        for obj in sorted(data,key=lambda x:-x['properties']['area']):
            p=obj['properties']
            if not date(p,'s')<=stamp<=date(p,'e'):continue
            name=p['cntry_name'];tag=manual.get(name,lookup.get(norm(name)))
            if name=='China' and year==1949:tag='CHI'
            if name=='Russia (Soviet Union)' and year==1991:tag='RUS'
            if name=='German Federal Republic' and year==1991:name='Germany'
            if tag not in tags:tag=None
            if year<1991 and name=='Russia (Soviet Union)':name='Soviet Union'
            if year==1991 and name=='Russia (Soviet Union)':name='Russia'
            row=[name,p['capname'],tag,*pt((p['caplong'],p['caplat']))]
            rows.append(row)
            for poly in obj['geometry']['coordinates']:
                for j,ring in enumerate(poly):
                    if len(ring)>2:draw.polygon([pt(v) for v in ring],fill=0 if j else len(rows))
        assert len(rows)<256
        out=Image.new('P',mapimg.size);out.putpalette([x for i in range(256) for x in (i,i,i)])
        out.paste(mapimg)
        # Keep the one-byte index in the red channel for offline map hit testing.
        out.putpalette([x for i in range(256) for x in (i,i,i)])
        out.save(output/(str(year)+'.png'),optimize=True)
        records[year]={'date':'%04d-%02d-%02d'%stamp,'areas':rows}
        print(year,len(rows),'areas',sum(bool(r[2]) for r in rows),'cross-references')
    dump(output/'boundaries.json',records)
if __name__=='__main__':main(__import__('pathlib').Path(sys.argv[1]))
