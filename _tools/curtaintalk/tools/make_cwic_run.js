#!/usr/bin/env node
'use strict';
// Writes a run-only mod that puts motion packages into Cold War Iron Curtain for a game
// test, without changing a file of CWIC: the market desk with the Finance screen's own
// figures, and the two start-up sequences mounted over the Finance screen's Workbench
// windows. Load it after CWIC in an isolated profile.
//
//   node tools/make_cwic_run.js <output folder>
//
// A column of buttons at the right starts and stops each package, so that a recording
// has nothing else on the card. The packages' console events work as well
// (event ctm_desk_debug.1, event ctm_wbboot1_debug.1, event ctm_wbboot2_debug.1).
// "log figures" writes what the desk should be showing to game.log, for measure_motion.js.
// run.json lists where the buttons are.
const fs = require('node:fs');
const path = require('node:path');
const L = require('../src/language');
const R = require('../src/raster');
const B = require('../src/binary');
const M = require('../src/motion');

const out = process.argv[2];
if (!out) { console.error('Usage: node tools/make_cwic_run.js <output folder>'); process.exit(1); }
const files = {}, layout = {origin:{x:5,y:78},packages:{}};
const prefix = 'Cold War Iron Curtain/';
// The Finance screen's two Workbench windows are 620 x 630 at (5, 78); a start-up
// sequence is a child of the one it belongs to and covers it.
for (const [file,mount] of [['examples/desk.ct',{}],['examples/wbboot1.ct',{parent:'cwic_stock_wb1',x:0,y:0}],
  ['examples/wbboot2.ct',{parent:'cwic_stock_wb2',x:0,y:0}]]) {
  const source = fs.readFileSync(path.join(__dirname,'..',file),'utf8'), stack = L.compile(source);
  for (const [name,content] of Object.entries(M.cwic(stack,source,mount)))
    if (name.startsWith(prefix)) files[name.slice(prefix.length)] = content;
    else if (name==='motion.json') layout.packages[stack.name] = {source:file,...JSON.parse(content)};
}

// The column of buttons.
const PAL = ['#000000','#ffffff'], art = 'gfx/interface/ct_run/';
const samples = Array.from({length:52},(_,i)=>'[?cwic_stock_chart_samples^'+i+'|3]').join(',');
const buttons = [
  ['desk play','ctm_wbboot1_stop = yes ctm_wbboot2_stop = yes ctm_desk_start = yes'],
  ['desk off','ctm_desk_stop = yes'],
  ['desk refresh','ctm_desk_refresh_desk = yes'],
  ['log figures','ctm_desk_refresh_desk = yes log = "CT_RUN;figures;[GetDateText];[?currentMoney|1];[?global.cwic_stock_listed_slots^num|0];'+
    '[?global.cwic_stock_history_count|0];[GetCWICScreenSelected];[?ctm_desk_quote|3];[?cwic_stock_chart_samples^num|0];'+samples+'"'],
  ['boot 1 play','ctm_desk_stop = yes ctm_wbboot1_start = yes'],
  ['boot 2 play','ctm_desk_stop = yes ctm_wbboot2_start = yes'],
  ['boots off','ctm_wbboot1_stop = yes ctm_wbboot2_stop = yes'],
  ['finance','cwic_stock_open_finance_screen = yes'],
  ['look 2.x','set_country_flag = cwic_stock_ui_force_wb2'],
  ['look by date','clr_country_flag = cwic_stock_ui_force_wb2']
];
const gui = ['guiTypes = {','\tcontainerWindowType = {','\t\tname = "ct_run_control"','\t\tposition = { x = 1000 y = 80 }',
  '\t\tsize = { width = 96 height = '+buttons.length*26+' }'], gfx = ['spriteTypes = {'], clicks = [];
buttons.forEach(([label,effect],i)=>{
  const s = R.surface(96,22);
  s.box(0,0,96,22,1); s.frame(0,0,96,22,0);
  s.text(Math.floor((96-label.length*6+1)/2),8,1,0,label);
  files[art+'btn_'+i+'.png'] = B.png(s,PAL,1,R.rgba(s,PAL,1),true);
  gfx.push('\tspriteType = {','\t\tname = "GFX_ct_run_btn_'+i+'"','\t\ttexturefile = "'+art+'btn_'+i+'.png"','\t\teffectFile = "gfx/FX/buttonstate.lua"','\t}');
  gui.push('\t\tbuttonType = {','\t\t\tname = "b'+i+'"','\t\t\tposition = { x = 0 y = '+i*26+' }','\t\t\tspriteType = "GFX_ct_run_btn_'+i+'"','\t\t\tclicksound = click_default','\t\t}');
  clicks.push('\t\t\tb'+i+'_click = { '+effect+' }');
});
layout.control = buttons.map(([label],i)=>({label,x:1000+48,y:80+i*26+11}));
const text = lines => lines.join('\r\n')+'\r\n';
files['interface/ct_run.gui'] = text([...gui,'\t}','}']);
files['interface/ct_run.gfx'] = text([...gfx,'}']);
files['common/scripted_guis/zz_ct_run.txt'] = text(['scripted_gui = {','\tct_run_control = {','\t\tai_enabled = { always = no }','\t\tcontext_type = player_context',
  '\t\twindow_name = "ct_run_control"','\t\tvisible = { always = yes }','\t\teffects = {',...clicks,'\t\t}','\t}','}']);
files['common/on_actions/zz_ct_run.txt'] = text(['on_actions = {','\ton_startup = {','\t\teffect = {','\t\t\tlog = "CT_CWIC_RUN|ready"','\t\t}','\t}','}']);
files['descriptor.mod'] = 'name="CurtainTalk CWIC Run"\nversion="1"\ndependencies={\n\t"Cold War Iron Curtain Dev Build"\n}\n';
files['run.json'] = JSON.stringify(layout,null,1)+'\n';
// Files an earlier run wrote and this one does not are removed, so the folder is exactly this mod.
const listFile = path.join(out,'run-files.json');
if (fs.existsSync(listFile)) for (const old of JSON.parse(fs.readFileSync(listFile,'utf8')))
  if (!(old in files) && fs.existsSync(path.join(out,old))) fs.unlinkSync(path.join(out,old));
files['run-files.json'] = JSON.stringify(Object.keys(files).concat('run-files.json'))+'\n';
for (const [name,content] of Object.entries(files)) {
  const target = path.join(out,name);
  fs.mkdirSync(path.dirname(target),{recursive:true});
  fs.writeFileSync(target,content);
}
console.log('Wrote '+Object.keys(files).length+' files to '+out);
