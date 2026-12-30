"""Pack eight adjacent pages per GPU texture. Use the same layout in both palettes."""
from pages import *
import hashlib,sys
from concurrent.futures import ThreadPoolExecutor
OUT=ROOT/'pages'
def store(image,file):
    image.save(file,compress_level=8)
def make(batch):
    num,items=batch
    strip=Image.new('RGB',(620*8,476),PAPER)
    for j,pg in enumerate(items):strip.paste(pg.image,(620*j,0))
    file=OUT/('%03d.png'%num)
    # The first sheet holds the three desktops and the cover. A shared palette would dull their icons.
    store(indexed(strip,128) if num else strip,file)
    store(classic(strip),OUT/('%03dc.png'%num))
def batches(out):
    batch=[]
    for p in allpages():
        out[p.id]=p.links
        batch.append(p)
        if len(batch)==8:yield (len(out)-1)//8,batch;batch=[]
    if batch:yield (len(out)-1)//8,batch
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    out={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        pending=collections.deque()
        for n,batch in batches(out):
            if '--layout' not in sys.argv:pending.append(pool.submit(make,(n,batch)))
            if len(pending)>6:pending.popleft().result()
        for job in pending:job.result()
    (HERE/'layout.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print(len(out),'pages,',sum(f.stat().st_size for f in OUT.glob('*.png')),'bytes')
