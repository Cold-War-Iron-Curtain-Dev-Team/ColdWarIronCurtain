'use strict';
const fs=require('node:fs'),path=require('node:path'),B=require('./binary'),P=require('./publication'),M=require('./media');
const read=f=>fs.readFileSync(path.join(__dirname,'..',f),'utf8');
const json=obj=>JSON.stringify(obj).replace(/</g,'\\u003c');
function inspect(doc,base,preset='maximum',cache=new Map()){
  const result=Object.create(null);
  for(const m of doc.cast.values()){
    const file=M.resolve(base,m.file),s=fs.statSync(file);
    const key=JSON.stringify([file,s.size,s.mtimeMs,m.kind,m.start,m.end,preset]);
    if(!cache.has(key))cache.set(key,M.inspect(M.load(base,m),preset));
    result[m.id]=cache.get(key);
  }
  return result;
}
function offline(source,doc,base,preset){
  const packed=[],ids={},dedup=new Map();
  for(const [key,item] of Object.entries(inspect(doc,base,preset))){
    const hash=M.hash(item.src);
    if(!dedup.has(hash)){dedup.set(hash,packed.length);packed.push(item);}
    ids[key]=dedup.get(hash);
  }
  return '<!doctype html><html><meta charset="utf-8"><title>HyperCurtain Reader</title><style>'+
    read('studio/player.css')+'body{display:grid;place-content:center;height:100vh;overflow:hidden}main{transform-origin:center}</style><main></main><script>'+
    read('src/publication.js')+'\n'+read('studio/player.js')+'\n'+
    'const doc=Publication.compile('+json(source)+'),packed='+json(packed)+',ids='+json(ids)+
    ';const media=Object.fromEntries(Object.entries(ids).map(([id,i])=>[id,packed[i]]));'+
    'document.title=doc.title;const main=document.querySelector("main"),key="hypercurtain."+doc.id;let saved;try{saved=JSON.parse(localStorage.getItem(key))}catch{}'+
    'Reader.mount(main,doc,media,{saved:saved||{},save:s=>{try{localStorage.setItem(key,JSON.stringify(s))}catch{}}});'+
    'onresize=()=>main.style.transform="scale("+Math.min(innerWidth/800,innerHeight/476,1.6)+")";onresize();</script></html>';
}
function publish(source,base,target,preset){
  const doc=P.compile(source);
  if(target==='offline')return offline(source,doc,base,preset);
  const files={[doc.id+'.ct']:source};
  if(target==='project'){
    for(const m of doc.cast.values()){
      if(m.file.toLowerCase()===(doc.id+'.ct').toLowerCase())throw Error('Project file collision');
      files[m.file]=fs.readFileSync(M.resolve(base,m.file));
    }
  }else if(['cwic','test'].includes(target)){
    const {files:game,report}=require('./native').build(doc,base,target==='test');
    Object.assign(files,game);files['publication.json']=JSON.stringify(report,null,2);
  }else throw Error('Choose project, offline, cwic or test.');
  return B.zip(files);
}
module.exports={inspect,publish,read,json};
