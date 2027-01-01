'use strict';
// Package only release assets. Never ship the automated test overlay.
const fs=require('node:fs'),path=require('node:path');
const {build}=require('./native');
const {zip}=require('../src/binary');
const mod=path.resolve(__dirname,'../../../Cold War Iron Curtain');
function release(){
  const {output,diagnostics}=build();
  if(Object.keys(output).some(f=>f.includes('on_actions')||f.includes('tests/')))throw Error('Unexpected test artifact');
  if(!fs.existsSync(path.join(mod,'interface/CWIC_Factbook.gfx')))throw Error('The matching World Factbook package is required.');
  return {output,diagnostics};
}
function apply(mode){
  const {output,diagnostics}=release();
  if(mode==='--zip'){
    const dest=path.resolve(__dirname,'../../../_local/HyperCurtain-Native.zip');
    fs.mkdirSync(path.dirname(dest),{recursive:true});
    fs.writeFileSync(dest,zip(output));console.log(dest);
  }else if(mode==='--check'||mode==='--install'){
    const changes=[];
    for(const [file,data] of Object.entries(output)){
      if(!/^(?:interface|gfx\/interface\/hc_platform|localisation\/english|common\/scripted_(?:effects|guis|localisation))\/hc_[a-z0-9_]+\.(?:txt|gui|gfx|yml|png)$/.test(file))throw Error(file);
      const dest=path.join(mod,file);
      if(!fs.existsSync(dest)||!fs.readFileSync(dest).equals(Buffer.from(data)))changes.push([dest,data]);
    }
    if(mode==='--check'&&changes.length)throw Error('Missing or stale native files: '+changes.map(c=>path.basename(c[0])).slice(0,10));
    for(const [dest,data] of changes){
      fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,data);
    }
    console.log('Verified',Object.keys(output).length,'files, updated',changes.length);
  }else throw Error('Use --check, --zip or --install in the integration worktree');
  console.log(diagnostics.join('\n'));
}
if(require.main===module)apply(process.argv[2]);
module.exports={release};
