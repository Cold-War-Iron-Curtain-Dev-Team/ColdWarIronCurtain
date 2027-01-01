#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const L = require('./src/language');
const B = require('./src/binary');
const E = require('./src/export');
const M = require('./src/motion');
const VM = require('./src/runtime');
const Targets = require('./src/targets');

function run(args) {
  const [command,input,...flags] = args;
  const usage=()=>{throw Error('Usage: node cli.js check input.ct|input.ctp [--target cwic|motion|frames|offline] [--machines m.json] | run input.ct|input.ctp [--date YYYY-MM-DD] [--bloc west|east] [--click name]... [--trace] [--json] | json|frames|cwic|motion input output | publish input.ct|input.ctp output --target ... | font input.bdf outDir --face "Name" --file name --cell WxH --ascent A');};
  if(!input)usage();
  if(command==='font')return require('./src/reference_cli').fontCli([input,...flags]);
  const raw=fs.readFileSync(input,'utf8');
  if(/^\s*(APPLICATION|MODULE)\s+/im.test(raw)){
    if(command!=='check')throw Error('Use Application Studio to run applications');
    const doc=require('./platform/language').compile(raw);
    console.log(doc.id+' · '+doc.controls.length+' controls');return;
  }
  if(/^\s*PUBLICATION\s+[^"\r\n]+$/im.test(raw)&&/^\s*THEME\s+[^\r\n|]+\|/im.test(raw))return require('./factbook/cli')(command,raw,flags);
  if(input.toLowerCase().endsWith('.ctp')||require('./src/reference').is(raw))return require('./src/reference_cli').run(raw,command,input,flags);
  if(require('./src/publication').is(raw))return require('./src/publication-cli')(raw,command,input,flags);
  let stack=L.compile(raw);
  if(command==='run'){
    const vm=VM.create(stack).start().finish();
    let trace=false,json=false;
    while(flags.length){
      const f=flags.shift();
      if(f==='--click'&&flags.length)vm.click(flags.shift()).finish();
      else if(f==='--trace')trace=true;
      else if(f==='--json')json=true;
      else usage();
    }
    const report=vm.inspect();
    if(!trace)delete report.trace;
    if(!json)console.log(stack.name+' · '+report.card+' · '+report.time+' ms');
    console.log(JSON.stringify(report,null,json?0:2));
    return;
  }
  const [output]=flags;
  const target=command==='check'&&output==='--target'?flags[1]:command;
  if(command==='check'?flags.length&&!(flags.length===2&&output==='--target'&&['cwic','motion','frames'].includes(target)):
    !['json','frames','cwic','motion'].includes(command)||flags.length!==1)usage();
  console.log(stack.name+' · '+stack.width+'x'+stack.height+' · '+stack.cards.length+' cards'+(stack.version===1?' · '+L.route(stack).duration+' ms to first stop':' · programmable'));
  for (const w of stack.warnings) console.warn('Line '+w.line+' · '+w.message);
  if(['frames','cwic','motion'].includes(target)&&stack.version===2){
    stack=Targets.lower(stack,target);
    console.log(target+' · '+stack.stateCount+' interactive states');
    for(const w of stack.warnings)console.warn('Line '+w.line+' · '+w.message);
  }
  if(command==='check'){
    if(target!=='check')(target==='motion'?M.cwic:E[target])(stack,raw);
    return;
  }
  if (path.resolve(input)===path.resolve(output)) throw new Error('Use a separate output path.');
  // motion: the CWIC package that plays WAIT, FADE and VISUAL in the game.
  const bytes=command==='json'?JSON.stringify(stack,null,2)+'\n':B.zip(command==='motion'?M.cwic(stack,raw):E[command](stack,raw));
  fs.writeFileSync(output,bytes,{flag:'wx'});
  console.log('Wrote '+output);
}
try {run(process.argv.slice(2));}
catch (e) {console.error(e.message);process.exitCode=1;}
