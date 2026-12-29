'use strict';
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),P=require('../src/publication'),N=require('../src/native'),B=require('../src/binary');
const dir=path.join(__dirname,'../examples/room'),source=fs.readFileSync(path.join(dir,'computer_room.ct'),'utf8');
const doc=P.compile(source),{files,report}=N.build(doc,dir,false);
const check=process.argv.includes('--check');
function pixels(png){
  const meta=[],idats=[];
  for(let at=8;at<png.length;){
    const size=png.readUInt32BE(at),type=png.toString('latin1',at+4,at+8),body=png.subarray(at+8,at+8+size);
    if(type==='IHDR'||type==='PLTE'||type==='tRNS')meta.push(Buffer.from(type),body);
    if(type==='IDAT')idats.push(body);
    at+=size+12;
  }
  return Buffer.concat([...meta,zlib.inflateSync(Buffer.concat(idats))]);
}
const same=(name,file,data)=>{
  if(!fs.existsSync(file))return false;
  const now=fs.readFileSync(file),want=Buffer.from(data);
  return name.endsWith('.png')?pixels(now).equals(pixels(want)):now.equals(want);
};
for(const [name,data] of Object.entries(files)){
  if(!name.split('/').at(-1).startsWith('hcp_computer_room')&&!name.includes('/hcp_computer_room/'))throw Error(name);
  const file=path.join(__dirname,'../../..',name);
  if(check){
    if(!same(name,file,data))throw Error('Stale museum asset '+name);
  }else if(!same(name,file,data)){
    fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,data);
  }
}
console.log(check?'Verified':'Published',Object.keys(files).length,'files,',report.bytes,'bytes.');
if(!check){
  const out=path.join(__dirname,'../../../_local/hypercurtain');
  fs.mkdirSync(out,{recursive:true});
  const bundle={...files,'publication.json':JSON.stringify(report,null,2),'computer_room.ct':source};
  fs.writeFileSync(path.join(out,'Computer-Room-CWIC.zip'),B.zip(bundle));
  const test=N.build(doc,dir,true);
  const events='events/hcp_computer_room_debug.txt';
  const debug=path.join(out,'fixture',events);
  fs.mkdirSync(path.dirname(debug),{recursive:true});
  fs.writeFileSync(debug,test.files['Cold War Iron Curtain/'+events]);
  fs.writeFileSync(path.join(out,'Computer-Room-Isolated.zip'),B.zip({...bundle,...test.files}));
}
