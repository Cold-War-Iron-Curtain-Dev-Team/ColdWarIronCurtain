'use strict';
// Rebuild the small, project-relative museum cast from CWIC assets and original artwork.
const path=require('node:path'),fs=require('node:fs'),M=require('../src/media'),R=require('../src/raster');
const root=path.join(__dirname,'../../../Cold War Iron Curtain');
const dir=path.join(__dirname,'../examples/room/media');
fs.mkdirSync(dir,{recursive:true});
const originals=['cwic_news_m50_macintosh','cwic_news_m51_quadra_840av','news_event_windows_95','cwic_news_m53_windows_98'];
const chimes=['cwic_macintosh','cwic_macintosh_quadra','cwic_windows_95','cwic_windows_98'];
for(const [i,key] of ['mac','quadra','win95','win98'].entries()){
  const src=path.join(root,'gfx/event_pictures',originals[i]+'.png');
  const pic=M.load(path.dirname(src),{file:path.basename(src),start:0,kind:'PHOTO',chapters:[]});
  fs.writeFileSync(path.join(dir,key+'.webp'),M.image(pic,480,360,'libwebp'));
  const cue=path.join(root,'sound/events',chimes[i]+'_startup.wav');
  const a=M.load(path.dirname(cue),{file:path.basename(cue),start:0,kind:'AUDIO',chapters:[]});
  fs.writeFileSync(path.join(dir,key+'.ogg'),M.proxy(a,'balanced')[1]);
}
// Original six-second two-shot demonstration. Paint input and recorded samples separately.
const frames=[],sound=Buffer.alloc(6*48000*2);
for(let i=0;i<144;i++){
  const s=R.surface(240,180),t=i%72,p=t/71;
  s.box(0,0,240,180,0);s.box(8,9,224,16,1);
  s.text(13,13,1,0,i<72?'01   /   CAMERA INPUT':'02   /   DIGITAL CAPTURE');
  s.frame(8,30,224,112,2);s.text(11,157,1,1,'FRAME '+String(i+1).padStart(3,'0')+'    24 FPS');
  for(let x=12;x<228;x++){
    const y=85+Math.round(26*Math.sin(x/15+t/6)*Math.cos(x/60));
    if(i<72)s.box(x,y,2,3,3);
    else if(x%6===0&&x<12+216*p)s.box(x,Math.min(y,85),3,Math.abs(y-85)+1,1);
    if(x%12===0)s.box(x,85,1,1,2);
  }
  s.box(126,159,Math.floor(102*p),4,3);
  if(i>=72)s.box(12+Math.floor(215*p),34,1,104,3);
  frames.push(Buffer.from(R.rgba(s,['#10182b','#faf2d9','#4a7f96','#fc9957'],2)));
}
for(let i=0;i<sound.length/2;i++){
  const t=i/48000;
  const env=Math.min(1,(t%0.5)*16)*Math.exp(-6*(t%0.5));
  sound.writeInt16LE(Math.round(6500*env*Math.sin(t*2*Math.PI*[220,330,440,550,660,440][Math.floor(t*2)%6])),2*i);
}
const tmp=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'hc-sound-'));
const pcm=path.join(tmp,'pulse.s16');
fs.writeFileSync(pcm,sound);
try{
  const film=M.tool('ffmpeg',['-f','rawvideo','-pix_fmt','rgba','-s','480x360','-r','24','-i','pipe:0','-f','s16le','-ar','48000','-ac','1','-i',pcm,
    '-fflags','+bitexact','-pix_fmt','yuv420p','-c:v','libvpx-vp9','-b:v','0','-crf','28','-threads','2','-c:a','libopus','-b:a','36k','-f','webm','pipe:1'],Buffer.concat(frames));
  // Pipe muxing omits duration. Remux into a seekable local file.
  require('node:child_process').execFileSync('ffmpeg',['-v','error','-y','-i','pipe:0','-c','copy','-fflags','+bitexact',path.join(dir,'signal.webm')],{input:film,windowsHide:true});
}finally{fs.unlinkSync(pcm);fs.rmdirSync(tmp);}
