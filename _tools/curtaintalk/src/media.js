'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const sdk=path.join(__dirname,'../bin');
const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const formats='mov,matroska,webm,avi,wav,ogg,mp3,flac,image2,png_pipe,jpeg_pipe,dds_pipe,webp_pipe,bmp_pipe,gif,aac';
function tool(name,args,input){
  const exe=path.join(sdk,name+(process.platform==='win32'?'.exe':''));
  if(fs.existsSync(path.join(__dirname,'../extension.js'))&&!fs.existsSync(exe))throw Error('Bundled '+name+' missing. Reinstall the matching extension.');
  // Keep shipped ADPCM reproducible when the system video encoder uses a
  // different resampler. Packaged extensions always use their own binaries.
  const fallback=name==='ffmpeg'&&args.includes('adpcm_ms')&&process.env.HC_AUDIO_FFMPEG||name;
  try{return execFileSync(fs.existsSync(exe)?exe:fallback,['-v','error',...args],{
    input,windowsHide:true,timeout:180000,maxBuffer:128*1024*1024,stdio:['pipe','pipe','pipe']});}
  catch(e){throw Error(name+' · '+(e.stderr?.toString().trim().slice(-600)||e.message));}
}
function resolve(base,file){
  const root=fs.realpathSync(base),p=fs.realpathSync(path.resolve(root,file)),rel=path.relative(root,p);
  if(rel.startsWith('..')||path.isAbsolute(rel)||!fs.statSync(p).isFile())throw Error('Media outside project: '+file);
  return p;
}
const inputArgs=file=>['-protocol_whitelist','file,pipe','-format_whitelist',formats,'-i',file];
function probe(file){
  const info=JSON.parse(tool('ffprobe',['-print_format','json','-show_format','-show_streams',...inputArgs(file)]));
  const v=info.streams.find(s=>s.codec_type==='video'&&!s.disposition?.attached_pic);
  const audio=info.streams.some(s=>s.codec_type==='audio');
  return {video:!!v,audio,width:v?.width,height:v?.height,ms:Math.round(1000*Number(info.format.duration||v?.duration||0))};
}
function load(base,m){
  const file=resolve(base,m.file),info=probe(file);
  if(!(m.kind==='AUDIO'?info.audio:info.video))throw Error('Expected '+m.kind+' stream in '+m.file);
  if(m.kind!=='PHOTO'&&(!info.ms||m.start>=info.ms||m.end>info.ms+50))throw Error('Invalid duration or trim for '+m.id);
  const duration=(m.end||info.ms)-m.start;
  if(m.chapters.at(-1)?.ms>=duration)throw Error('Chapter outside clip '+m.id);
  return {...info,file,duration,m};
}
function transcode(asset,options,from=0,ms=0){
  const {m,file,duration}=asset;
  return tool('ffmpeg',['-nostdin','-ss',String((from+m.start)/1000),...inputArgs(file),
    ...(duration?['-t',String((ms||duration-from)/1000)]:[]),'-map_metadata','-1','-fflags','+bitexact','-flags:a','+bitexact','-flags:v','+bitexact',...options,'pipe:1']);
}
function image(asset,w,h,mode='png'){
  return transcode(asset,['-an','-vf','scale='+w+':'+h+':force_original_aspect_ratio=decrease,pad='+w+':'+h+':(ow-iw)/2:(oh-ih)/2:color=0x10182a',
    '-frames:v','1','-c:v',mode,...(mode==='png'?['-compression_level','9']:['-quality','80']),'-f','image2pipe']);
}
function proxy(a,preset='maximum'){
  const n=['maximum','balanced','quality'].indexOf(preset);
  if(n<0)throw Error('Unknown compression preset '+preset);
  const size=[480,640,960][n],rate=[40,56,96][n]+'k';
  if(a.m.kind==='PHOTO')return ['image/webp',image(a,size,size*3/4,'libwebp')];
  const audio=['-ac','1','-ar','48000','-c:a','libopus','-b:a',rate];
  if(a.m.kind==='AUDIO')return ['audio/ogg',transcode(a,['-vn',...audio,'-f','ogg'])];
  return ['video/webm',transcode(a,['-vf','scale=min(iw\\,'+size+'):-2,fps=24,format=yuv420p',
    '-c:v','libvpx-vp9','-threads','2','-cpu-used','4','-b:v','0','-crf',String([39,32,25][n]),...audio,'-f','webm'])];
}
function inspect(a,preset){
  const uri=(mime,bytes)=>'data:'+mime+';base64,'+bytes.toString('base64');
  const [mime,bytes]=proxy(a,preset);
  const obj={src:uri(mime,bytes),duration:a.duration,bytes:bytes.length};
  if(a.m.kind==='MOVIE')obj.poster=uri('image/png',image(a,320,240));
  if(a.audio){
    const raw=transcode(a,['-vn','-ac','1','-ar','8000','-f','s8']);
    obj.wave=Array.from({length:80},(_,i)=>{
      let peak=0;for(let j=Math.floor(i*raw.length/80);j<(i+1)*raw.length/80;j++)peak=Math.max(peak,Math.abs(raw.readInt8(j)));
      return peak;
    });
  }
  return obj;
}
function sound(a,start,duration){
  // 1024-byte mono ADPCM blocks carry 2036 samples. Older FFmpeg muxers
  // write the default encoder bitrate into the WAV header unless set explicitly.
  const rate = Math.floor(44100 * 1024 / 2036) * 8;
  return transcode(a,['-vn','-ac','1','-ar','44100','-c:a','adpcm_ms','-b:a',String(rate),'-f','wav'],start,duration);
}
function strip(a,start,duration,w,h,rate=12){
  const count=Math.max(1,Math.ceil(duration*rate/1000));
  if(w*count>16384)throw Error(a.m.id+' · add a chapter boundary before '+(start+Math.floor(16384/w/rate*1000))+' ms.');
  const filter='fps='+rate+',scale='+w+':'+h+':force_original_aspect_ratio=decrease,pad='+w+':'+h+':(ow-iw)/2:(oh-ih)/2,tpad=stop_mode=clone:stop_duration=1,tile='+count+'x1,format=rgb8';
  const data=transcode(a,['-an','-vf',filter,'-frames:v','1','-c:v','png','-compression_level','9','-f','image2pipe'],start,duration);
  if(!data.length||data.readUInt32BE(16)!==w*count)throw Error('Cannot encode strip '+a.m.id);
  return {data,count,rate};
}
module.exports={resolve,probe,tool,hash,load,transcode,image,inspect,sound,strip,proxy};
