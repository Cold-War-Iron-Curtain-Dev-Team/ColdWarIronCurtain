#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const L = require('./src/language');
const B = require('./src/binary');
const E = require('./src/export');
const M = require('./src/motion');

function run(args) {
  const [command,input,output,...extra] = args;
  if (!['check','json','frames','cwic','motion'].includes(command) || !input || extra.length ||
      (command==='check' ? output : !output)) {
    throw new Error('Usage: node cli.js check input.ct  |  node cli.js json|frames|cwic|motion input.ct output');
  }
  const raw=fs.readFileSync(input,'utf8');
  const stack=L.compile(raw);
  console.log(stack.name+' · '+stack.width+'x'+stack.height+' · '+stack.cards.length+' cards · '+L.route(stack).duration+' ms to first stop');
  for (const w of stack.warnings) console.warn('Line '+w.line+' · '+w.message);
  if (command==='check') return;
  if (path.resolve(input)===path.resolve(output)) throw new Error('Use a separate output path.');
  // motion: the CWIC package that plays WAIT, FADE and VISUAL in the game.
  const bytes=command==='json'?JSON.stringify(stack,null,2)+'\n':B.zip(command==='motion'?M.cwic(stack,raw):E[command](stack,raw));
  fs.writeFileSync(output,bytes,{flag:'wx'});
  console.log('Wrote '+output);
}
try {run(process.argv.slice(2));}
catch (e) {console.error(e.message);process.exitCode=1;}
