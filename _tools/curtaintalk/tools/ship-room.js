'use strict';
const fs=require('node:fs'),path=require('node:path'),P=require('../src/publication'),N=require('../src/native'),B=require('../src/binary');
const dir=path.join(__dirname,'../examples/room'),source=fs.readFileSync(path.join(dir,'computer_room.ct'),'utf8');
const doc=P.compile(source),{files,report}=N.build(doc,dir,false);
const check=process.argv.includes('--check');
for(const [name,data] of Object.entries(files)){
  if(!name.split('/').at(-1).startsWith('hcp_computer_room')&&!name.includes('/hcp_computer_room/'))throw Error(name);
  const file=path.join(__dirname,'../../..',name);
  if(check){
    if(!fs.readFileSync(file).equals(Buffer.from(data)))throw Error('Stale museum asset '+name);
  }else{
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
