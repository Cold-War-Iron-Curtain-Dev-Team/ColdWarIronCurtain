"""Build a private, movable copy of the reader with its local media dependencies."""
from pathlib import Path
import json,sys,zipfile
here=Path(__file__).resolve().parent
tool=here.parent
mod=tool.parents[1]/'Cold War Iron Curtain'

def build(out):
    book=json.loads((here/'catalogue.js').read_text(encoding='utf8').split('=',1)[1].strip(';\n'))
    files=['World-Factbook.html']+['src/'+k+'.js' for k in ['language','program','runtime','raster']]
    files+=['factbook/'+f for f in ['world.ct','publication.js','catalogue.js','resources.js','studio.js','reader.js','reader.css','media.json']]
    files+=sorted(f.relative_to(tool).as_posix() for f in (here/'assets').rglob('*') if f.is_file())
    art={a['image'] for a in book['articles'] if a.get('image')}
    art.update('sound/events/'+t['boot']+'.wav' for t in book['themes'])
    art.add('gfx/interface/curtaintalk/encyclopedia_terminal/monitor.png')
    for k in ['case_mac9','case_win95','desktop_mac9','desktop_mac8','desktop_win95','home','home_mac8','startup_mac9','startup_win95']:
        art.add('gfx/interface/cwic_factbook/ui/'+k+'.png')
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for f in files:
            b=(tool/f).read_bytes()
            if f=='factbook/reader.js':b=b.replace(b'../../Cold War Iron Curtain/',b'CWIC/')
            if f=='factbook/reader.css':b=b.replace(b'../../../Cold War Iron Curtain/',b'../CWIC/')
            z.writestr(f,b)
        for f in sorted(art):
            if not (mod/f).resolve().is_relative_to(mod):raise ValueError(f)
            z.write(mod/f,'CWIC/'+f)
        z.write(tool.parent/'assets/museum_news/pictures.tsv','CWIC/Museum-art.tsv')
        z.writestr('Start here.txt','Extract the whole folder and open World-Factbook.html in a desktop browser. Select Settings to switch computers. The live campaign requires the mod. For local evaluation only. See factbook/assets/atlas/NOTICE.md for CC BY-NC-SA map terms, factbook/media.json for film sources and CWIC/Museum-art.tsv for the existing mod picture ledger.')
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
    print(out.stat().st_size,'bytes,',len(art),'dependencies')

if __name__=='__main__':build(Path(sys.argv[1]))
