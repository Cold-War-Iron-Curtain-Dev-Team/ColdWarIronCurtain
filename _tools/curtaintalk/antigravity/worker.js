'use strict';
const {parentPort}=require('node:worker_threads'),pub=require('./src/publication'),publish=require('./src/publisher');
const cache=new Map();
parentPort.on('message',({seq,op,source,base,target,preset})=>{
  try{
    if(cache.size>32)cache.clear();
    const data=op==='media'?publish.inspect(pub.compile(source),base,preset,cache):publish.publish(source,base,target,preset);
    parentPort.postMessage({seq,data});
  }catch(e){parentPort.postMessage({seq,error:e.message});}
});
