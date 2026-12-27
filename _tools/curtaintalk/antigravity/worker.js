'use strict';
const {parentPort}=require('node:worker_threads'),pub=require('./src/publication'),publish=require('./src/publisher');
const Ref=require('./src/reference'),RefReader=require('./src/reference_reader');
const cache=new Map();
parentPort.on('message',({seq,op,source,base,target,preset,file,includes})=>{
  try{
    if(cache.size>32)cache.clear();
    let data;
    if(op==='media')data=publish.inspect(pub.compile(source),base,preset,cache);
    else if(op==='publishRef'){
      if(target==='json'){
        const doc=Ref.compile(source,{file:file||'main.ctp',read:f=>includes?.[f]});
        data=JSON.stringify({...doc,retired:[...doc.retired].sort((a,b)=>a-b)},null,2)+'\n';
      }else{
        data=RefReader.offlineHtml(source,{file:file||'main.ctp',files:includes||{}});
      }
    }else data=publish.publish(source,base,target,preset);
    parentPort.postMessage({seq,data});
  }catch(e){parentPort.postMessage({seq,error:e.message});}
});
