'use strict';
const fs=require('node:fs'),path=require('node:path'),P=require('./publication'),M=require('./media');
module.exports=function run(source,command,input,flags){
  const doc=P.compile(source),base=path.dirname(input);
  if(command==='run'){
    const vm=P.session(doc),trace=[vm.page.id];
    for(let i=0;i<flags.length;i++){
      const f=flags[i];
      if(f==='--click'){
        const key=flags[++i],o=vm.page.objects.find(o=>o.id===key);
        if(!o?.to||!vm.go(o.to))throw Error('Unavailable button '+key);
      }else if(f==='--next')vm.next();
      else if(f==='--back')vm.back();
      else if(f==='--go'){if(!vm.go(flags[++i]))throw Error('Locked article');}
      else if(f==='--json'||f==='--trace')continue;
      else throw Error('Unknown action '+f);
      trace.push(vm.page.id);
    }
    console.log(JSON.stringify({...vm.save(),trace}));return;
  }
  if(command==='check'){
    const target=flags[1]||'offline';
    if(flags.length&&(flags.length!==2||flags[0]!=='--target'||!['cwic','test','offline','project'].includes(target)))throw Error('Invalid check target');
    for(const m of doc.cast.values())M.load(base,m);
    console.log(doc.title,doc.articles.length,'articles,',doc.cast.size,'media,',doc.tours.length,'tours');
    if(['cwic','test'].includes(target)){
      const native=require('./native'),result=native.preflight(doc);
      if(result.errors.length)throw Error(result.errors.join('\n'));
      for(const w of result.warnings)console.warn(w);
    }
    return;
  }
  const [out,option,target,preset]=flags;
  if(command!=='publish'||!out||option!=='--target'||!target||flags.length>4)
    throw Error('Usage: node cli.js publish input.ct output --target project|offline|cwic|test [maximum|balanced|quality]');
  const bytes=require('./publisher').publish(source,base,target,preset);
  fs.writeFileSync(out,bytes,{flag:'wx'});
  console.log('Published',out,Buffer.byteLength(bytes),'bytes');
};
