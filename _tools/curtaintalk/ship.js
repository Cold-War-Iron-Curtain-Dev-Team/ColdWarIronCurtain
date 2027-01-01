#!/usr/bin/env node
'use strict';
// Writes the stacks CWIC ships into the mod, so that no shipped file is edited by hand.
//
//   node ship.js           write the files
//   node ship.js --check   compare the mod with what would be written; exit 1 on a difference
//   node ship.js --list    print the shipped paths, relative to the mod folder
//
// The Reference Library mounts inside its own monitor; the reference publication
// (publications/library.ctp) is written beside it. --finance-only omits it
// for the older isolated Workbench fixture. examples/wbboot1.ct plays over the
// Finance screen's Workbench 1.x window and examples/wbboot2.ct over the 2.x window, the
// first time Finance opens in each look. The one line that calls them is in
// common/scripted_effects/CWIC_Stock_Market_Screen.txt (cwic_stock_open_screen):
//   ct_wbboot_on_open = yes
// Text files are compared byte for byte, textures by their pixels.
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const L = require('./src/language');
const M = require('./src/motion');

const MOD = path.join(__dirname,'../../Cold War Iron Curtain');
const PREFIX = 'Cold War Iron Curtain/';
const boots = [['wbboot1','cwic_stock_wb1'],['wbboot2','cwic_stock_wb2']];
const crlf = lines => lines.join('\r\n')+'\r\n';
const NOTE = '# Written by _tools/curtaintalk/ship.js. Do not edit by hand: change the stack and run it again.';

const files = {}, folders = [];
for (const [name,parent] of boots) {
  const source = fs.readFileSync(path.join(__dirname,'examples',name+'.ct'),'utf8');
  for (const [file,content] of Object.entries(M.cwic(L.compile(source),source,{parent,x:0,y:0})))
    // The console events are for testing a package and stay out of the mod.
    if (file.startsWith(PREFIX) && !file.startsWith(PREFIX+'events/')) files[file.slice(PREFIX.length)] = content;
  folders.push('gfx/interface/curtaintalk/'+name+'_motion');
}
files['common/scripted_effects/CWIC_Stock_Market_Workbench_boot.txt'] = crlf([NOTE,
  '# The Workbench start-up sequence. Called from cwic_stock_open_screen each time Finance opens:',
  '# it plays the first time the screen opens in each Workbench look, once per country and game.',
  'ct_wbboot_on_open = {',
  '\tctm_wbboot1_stop = yes',
  '\tctm_wbboot2_stop = yes',
  '\tif = {',
  '\t\tlimit = {',
  '\t\t\tis_ai = no',
  '\t\t\tcwic_stock_look_wb2 = yes',
  '\t\t\tNOT = { has_country_flag = ct_wbboot2_seen }',
  '\t\t}',
  '\t\tset_country_flag = ct_wbboot2_seen',
  '\t\tset_variable = { ct_wbboot_day = global.num_days }',
  '\t\tctm_wbboot2_start = yes',
  '\t}',
  '\telse_if = {',
  '\t\tlimit = {',
  '\t\t\tis_ai = no',
  '\t\t\tcwic_stock_look_wb1 = yes',
  '\t\t\tNOT = { has_country_flag = ct_wbboot1_seen }',
  '\t\t}',
  '\t\tset_country_flag = ct_wbboot1_seen',
  '\t\tset_variable = { ct_wbboot_day = global.num_days }',
  '\t\tctm_wbboot1_start = yes',
  '\t}',
  '}']);
// A finished sequence is all holes, but its window is still shown, and a save loaded with
// Finance open would play it again: the game has no on-action for loading (on_startup is
// a new game only, seen in game 2026-12-17). So a daily tick puts it away once it is more
// than three game days old. A game day can pass in 1.3 s at top speed (CWIC 1980, measured
// 2026-12-17), shorter than the 2.5 s sequence, so clearing it on the next day would cut it.
files['common/on_actions/CWIC_Stock_Market_Workbench_boot.txt'] = crlf([NOTE,
  'on_actions = {','\ton_daily = {','\t\teffect = {',
  ...boots.flatMap(([name])=>['\t\t\tif = {','\t\t\t\tlimit = { has_country_flag = ctm_'+name+'_r0 }',
    '\t\t\t\tset_temp_variable = { ct_wbboot_age = global.num_days }',
    '\t\t\t\tsubtract_from_temp_variable = { ct_wbboot_age = ct_wbboot_day }',
    '\t\t\t\tif = {','\t\t\t\t\tlimit = { check_variable = { ct_wbboot_age > 3 } }','\t\t\t\t\tctm_'+name+'_stop = yes','\t\t\t\t}','\t\t\t}']),
  '\t\t}','\t}','}']);

// Mounted reader and hardware shell. Keep the Finance-only fixture independent.
if (!process.argv.includes('--finance-only')) {
  const reader=require('./src/encyclopedia').generate(fs.readFileSync(path.join(__dirname,'examples/encyclopedia.ct'),'utf8'));
  Object.assign(files,reader.files);
  folders.push(...reader.folders);
}

// The reference library (publications/library.ctp), read through its period machines:
// src/reference.js reads it, src/reference_cwic.js lays it out and src/mac1987.js draws the
// 1987 Macintosh. The book button opens it while one of its editions is in service (see
// cwic_ref_in_service in CWIC_Opening_Screen_scripted_gui.txt).
if (!process.argv.includes('--finance-only')) {
  const P = require('./src/reference'), X = require('./src/reference_cwic'), Mac = require('./src/mac1987');
  const dir = path.join(__dirname,'publications');
  const pub = P.compile(fs.readFileSync(path.join(dir,'library.ctp'),'utf8'),
    {file:'publications/library.ctp', read:f=>fs.readFileSync(path.join(dir,'..',f),'utf8')});
  const fonts = Mac.faces();
  Object.assign(files, X.build(pub,{machines:{mac1987:Mac.profile(fonts)},expanded:true}).files, Mac.files(fonts));
  folders.push('gfx/interface/cwic_ref');
}

// The pixels of a PNG, whatever its compression.
function pixels(png) {
  const parts = [];
  for (let at=8; at<png.length;) {
    const size = png.readUInt32BE(at), type = png.toString('latin1',at+4,at+8);
    if (type==='IHDR') parts.push(png.subarray(at+8,at+8+size));
    if (type==='IDAT') parts.push(zlib.inflateSync(png.subarray(at+8,at+8+size)));
    at += size+12;
  }
  return Buffer.concat(parts);
}
const same = (file,content) => {
  const target = path.join(MOD,file);
  if (!fs.existsSync(target)) return false;
  const now = fs.readFileSync(target), want = Buffer.from(content);
  return file.endsWith('.png') ? pixels(now).equals(pixels(want)) : now.equals(want);
};
// Textures in the shipped folders that this run does not write.
const stale = folders.flatMap(folder=>fs.existsSync(path.join(MOD,folder))
  ? fs.readdirSync(path.join(MOD,folder)).map(f=>folder+'/'+f).filter(f=>!(f in files)) : []);

if (process.argv.includes('--list')) console.log(Object.keys(files).join('\n'));
else if (process.argv.includes('--check')) {
  if(!process.argv.includes('--finance-only'))require('./factbook/verify').check();
  const wrong = Object.keys(files).filter(f=>!same(f,files[f]));
  for (const f of wrong) console.log('differs or missing: '+f);
  for (const f of stale) console.log('not written by ship.js: '+f);
  console.log(wrong.length+stale.length ? 'The mod does not match the stacks. Run node ship.js.' : 'The mod matches the stacks: '+Object.keys(files).length+' files.');
  process.exitCode = wrong.length+stale.length ? 1 : 0;
} else {
  let written = 0;
  for (const [file,content] of Object.entries(files)) {
    if (same(file,content)) continue;
    const target = path.join(MOD,file);
    fs.mkdirSync(path.dirname(target),{recursive:true});
    fs.writeFileSync(target,content);
    written++;
  }
  for (const f of stale) fs.unlinkSync(path.join(MOD,f));
  console.log('Wrote '+written+' of '+Object.keys(files).length+' files'+(stale.length?', removed '+stale.length:'')+'.');
}
