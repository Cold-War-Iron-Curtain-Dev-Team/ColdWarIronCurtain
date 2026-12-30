"""Prepare bounded chapters and portable offline copies. Originals stay outside the mod."""
from extract import HERE,MOD,ASSETS,dump
from pathlib import Path
from PIL import Image,ImageOps
from io import BytesIO
import subprocess as sp,sys,json,hashlib,argparse,csv
import numpy as np

def ff(*args):
    return sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','2','-y',*map(str,args)])
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
def samples(f,start,duration,width,fps):
    h=width*3//4
    frame=ff('-ss',start,'-i',f,'-t',duration,'-an','-vf',f'fps={fps},scale={width}:{h}:force_original_aspect_ratio=decrease,pad={width}:{h}:(ow-iw)/2:(oh-ih)/2,format=gray','-f','rawvideo','pipe:1')
    return np.frombuffer(frame,dtype=np.uint8).reshape(-1,h,width)
def packed(frames,tones):
    # Linear luminance quantisation with fixed thresholds. Identical palette on every frame.
    raw=Image.fromarray(np.hstack(frames))
    return raw.point([round(round(i*(tones-1)/255)*255/(tones-1)) for i in range(256)])
def png(im):
    b=BytesIO();im.save(b,format='PNG',compress_level=9,optimize=True);return b.getvalue()
def bench(f,out):
    rows=[]
    for w in (160,240,320):
        for fps in (8,12,15,24):
            buf=samples(f,15,3,w,fps)
            for n in (4,16,32,64,256):
                strip=packed(buf,n)
                if strip.width>16384:continue
                data=png(strip)
                rows.append(dict(width=w,fps=fps,tones=n,png=len(data),rgba=strip.width*strip.height*4,
                    bc1=((strip.width+3)//4)*((strip.height+3)//4)*8,
                    bc3=((strip.width+3)//4)*((strip.height+3)//4)*16,
                    rms=round(float(np.sqrt(((np.array(strip,dtype=float)-np.hstack(buf))**2).mean())),2)))
    dump(out,rows)
def encode(f,base,start,length=6):
    info=probe(f)
    has=lambda k:any(s['codec_type']==k for s in info['streams'])
    if not has('audio') and not has('video'):raise ValueError('No playable stream')
    args=['-ss',start,'-i',f,'-t',length]
    if has('video'):
        args+=['-vf','fps=24,scale=480:360:force_original_aspect_ratio=decrease,pad=480:360:(ow-iw)/2:(oh-ih)/2,setsar=1','-c:v','libvpx-vp9','-b:v','0','-crf','32','-threads','3','-row-mt','1']
    if has('audio'):
        args+=['-c:a','libopus','-ac','1','-b:a','48k','-af','afade=t=in:d=0.04,afade=t=out:st='+str(max(0,length-.08))+':d=.08'.replace('.08','0.08')]
    ff(*args,base)
def build(raw):
    directory=MOD/'gfx/interface/cwic_factbook/film'
    sound=MOD/'sound/cwic_factbook'
    for p in [directory,sound,ASSETS]:p.mkdir(exist_ok=True,parents=True)
    films=json.loads((HERE/'films.json').read_text(encoding='utf8'))
    for film in films:
        key=film['id'];f=raw/film['file']; t=film['start']
        if not f.is_file():raise FileNotFoundError(f)
        film['sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
        film['originalBytes']=f.stat().st_size
        encode(f,ASSETS/(key+'.webm'),t)
        for part in range(2):
            dest=key+str(part+1)
            frames=samples(f,t+part*3,3,240,12)
            assert len(frames)==36
            for colors,suffix in [(32,''),(4,'_classic')]:
                strip=packed(frames,colors)
                image=strip.convert('RGB')
                if colors==4:
                    image=ImageOps.colorize(strip,'#14151a','#fdfdfb',mid='#414e94',midpoint=85)
                    pixels=np.array(image);pixels[np.asarray(strip)==170]=[164,165,170]
                    image=Image.fromarray(pixels)
                # Indexed PNG preserves the palette and keeps cost down on disk.
                (directory/(dest+suffix+'.png')).write_bytes(png(image.convert('P',palette=Image.Palette.ADAPTIVE,colors=colors,dither=Image.Dither.NONE)))
            ff('-ss',t+part*3,'-i',f,'-t',3,'-vn','-ac',1,'-ar',44100,'-c:a','adpcm_ms','-af','afade=t=in:d=0.04,afade=t=out:st=2.94:d=0.06',sound/(dest+'.wav'))
            if part==0: Image.fromarray(frames[8]).save(ASSETS/(key+'.jpg'),quality=88)
        print(key,film['originalBytes'],(ASSETS/(key+'.webm')).stat().st_size)
    dump(HERE/'media.json',films)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('source',type=Path)
    a.add_argument('--bench',type=Path)
    a.add_argument('--import-to',type=Path)
    a.add_argument('--start',type=float,default=0)
    a.add_argument('--length',type=float,default=6)
    opts=a.parse_args()
    if opts.import_to:encode(opts.source,opts.import_to,opts.start,opts.length)
    else:
        build(opts.source)
        if opts.bench:bench(opts.source/'1957-10-07_New_Moon.ogv',opts.bench)
