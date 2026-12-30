'use strict';
const {compile}=require('./compile'),P=require('./publication');
const fs=require('node:fs');
module.exports=function(command,source,args){
  const p=compile(source),index=P.index(p),report=P.validate(p);
  if(command==='check'){
    if(args.length&&!(args.length===2&&args[0]==='--target'&&['cwic','offline'].includes(args[1])))throw Error('Use --target cwic or offline.');
    console.log(p.name+' · CurtainTalk publication 0.4 · '+p.articles.length+' entries · '+report.unreferenced.length+' without inbound links · '+p.media.length+' movies');
    if(args[1]==='cwic')console.log('Native target uses rendered pages and 3 s media chapters. Continuous scrubbing, rate control and free-text input require the offline reader.');
    return;
  }
  if(command==='run'){
    const vm=P.session(p);vm.boot();
    const trace=[];
    while(args.length){
      const op=args.shift();
      if(op==='--json'||op==='--trace')continue;
      if(op==='--search'){if(!args.length)throw Error('Supply search terms');trace.push(index.search(args.shift()).map(a=>a.id));continue}
      if(op!=='--click'||!args.length)throw Error('Use --click [open|link|os]:ID or --search TERMS.');
      const [key,id]=args.shift().split(':');
      if(key==='os')vm.boot(id);
      else if(key==='link')vm.open(id);
      else if(key==='swap')vm.swap();
      else if(key==='replace')vm.replace();
      else if(key==='close')vm.closeComparison();
      else if(key==='back'||key==='next')vm.history(id||'main',key);
      else vm.open(id||key,'main');
      trace.push([vm.state.edition,vm.state.main.id,vm.state.compare.id]);
    }
    console.log(JSON.stringify({...vm.state,trace}));return;
  }
  if(command==='json'&&args.length===1){fs.writeFileSync(args[0],JSON.stringify(p,null,2)+'\n',{flag:'wx'});return}
  throw Error('Publication commands: check, run, json. For mounted CWIC output use factbook/render.py and factbook/native.py.');
};
if(require.main===module){
  const [command,file,...args]=process.argv.slice(2);
  if(!file){console.error('node factbook/cli.js check|run FILE.ct');process.exitCode=1}
  else module.exports(command,fs.readFileSync(file,'utf8'),args);
}
