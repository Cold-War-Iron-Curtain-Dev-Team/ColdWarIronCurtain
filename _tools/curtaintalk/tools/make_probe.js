#!/usr/bin/env node
'use strict';
// Writes a small HOI4 mod that puts questions to the engine about real-time interface
// animation, with the 0.1 museum package and three motion packages beside it. Nothing
// here is CWIC-specific: the mod loads on the base game. Roadmap 0.7, "native timing
// experiment".
//
//   node tools/make_probe.js <output folder>
//
// The folder receives the mod's files and probe.json, which tells the measuring script
// where every sprite sits. A column of buttons at the right opens one window at a time.
const fs = require('node:fs');
const path = require('node:path');
const L = require('../src/language');
const R = require('../src/raster');
const B = require('../src/binary');
const E = require('../src/export');
const M = require('../src/motion');

const out = process.argv[2];
// --without lists,image,frame,child,element,pausing leaves parts of the restart window out,
// to find which one the engine objects to.
const without = new Set((process.argv[process.argv.indexOf('--without')+1]||'').split(',').filter(()=>process.argv.includes('--without')));
if (!out) { console.error('Usage: node tools/make_probe.js <output folder>'); process.exit(1); }

const PAL = ['#000000','#ffffff','#ff0000','#00ff00','#0000ff','#ff00ff','#282828','#ffff00','#808080',
  '#000022','#0055aa','#ff8800'];
const [BLACK,WHITE,RED,GREEN,BLUE,MAGENTA,GROUND,YELLOW,GREY,INK,MID,ACCENT] = PAL.keys();
const GREYS = 16;                       // sync tiles: one grey level per frame
for (let n=0;n<16;n++) { const v=(n*16+8).toString(16).padStart(2,'0'); PAL.push('#'+v+v+v); }

const files = {}, gfx = [], gui = [], script = [], loc = [], layout = {origin:{x:5,y:78},windows:{}};
const art = 'gfx/interface/ct_probe/';
const put = (name,s) => { files[art+name+'.png'] = B.png(s,PAL,1,R.rgba(s,PAL,1),true); return art+name+'.png'; };

// One frame of a counting strip: a magenta marker, eight cells that spell the frame
// number in binary (white 1, grey 0), the number in digits, and a hole to the right.
const FW = 112, FH = 32;
function countFrame(s,x,n) {
  s.box(x,0,FW,FH,BLACK);
  s.box(x+3,3,8,8,MAGENTA);
  for (let bit=0;bit<8;bit++) s.box(x+13+bit*10,3,8,8,(n>>bit)&1?WHITE:GREY);
  s.text(x+3,15,2,WHITE,String(n));
  s.box(x+96,3,14,10,R.CLEAR);
}
function strip(frames) {
  const s = R.surface(FW*frames,FH);
  for (let n=0;n<frames;n++) countFrame(s,n*FW,n);
  return s;
}
function flat(w,h,...colors) {
  const s = R.surface(w*colors.length,h);
  colors.forEach((c,i)=>s.box(i*w,0,w,h,c));
  return s;
}
function animated(name,file,frames,fps,{loop=false,show=true,extra=[]}={}) {
  gfx.push('\tframeAnimatedSpriteType = {','\t\tname = "GFX_ct_probe_'+name+'"','\t\ttexturefile = "'+file+'"',
    '\t\tnoOfFrames = '+frames,'\t\tanimation_rate_fps = '+fps,'\t\tlooping = '+(loop?'yes':'no'),
    '\t\tplay_on_show = '+(show?'yes':'no'),'\t\tpause_on_loop = 0.0',...extra.map(e=>'\t\t'+e),'\t}');
}
function still(name,file,extra=[]) {
  gfx.push('\tspriteType = {','\t\tname = "GFX_ct_probe_'+name+'"','\t\ttexturefile = "'+file+'"',...extra.map(e=>'\t\t'+e),'\t}');
}
const icon = (name,sprite,x,y,extra=[]) => ['\t\ticonType = {','\t\t\tname = "'+name+'"','\t\t\tposition = { x = '+x+' y = '+y+' }',
  '\t\t\tspriteType = "GFX_ct_probe_'+sprite+'"',...extra.map(e=>'\t\t\t'+e),'\t\t}'];
function button(name,label,x,y) {
  const s = R.surface(96,22);
  s.box(0,0,96,22,WHITE); s.frame(0,0,96,22,BLACK);
  s.text(Math.floor((96-label.length*6+1)/2),8,1,BLACK,label);
  still('btn_'+name,put('btn_'+name,s),['effectFile = "gfx/FX/buttonstate.lua"']);
  return ['\t\tbuttonType = {','\t\t\tname = "'+name+'"','\t\t\tposition = { x = '+x+' y = '+y+' }',
    '\t\t\tquadTextureSprite = "GFX_ct_probe_btn_'+name+'"','\t\t\tclicksound = click_default','\t\t}'];
}
function window_(name,w,h,body,{x=5,y=78,ground=true}={}) {
  gui.push('\tcontainerWindowType = {','\t\tname = "'+name+'"','\t\tposition = { x = '+x+' y = '+y+' }',
    '\t\tsize = { width = '+w+' height = '+h+' }');
  if (ground) gui.push('\t\tbackground = { name = "Background" quadTextureSprite = "GFX_ct_probe_ground" }');
  gui.push(...body,'\t}');
}
function scripted(name,lines) {
  script.push('\t'+name+' = {','\t\tai_enabled = { always = no }','\t\tcontext_type = player_context',...lines.map(l=>'\t\t'+l),'\t}');
}
const shown = n => 'visible = { check_variable = { ct_probe_show = '+n+' } }';
// An effect that turns a variable from a to b and back.
const flip = (name,a=0,b=1) => 'if = { limit = { check_variable = { '+name+' = '+b+' } } set_variable = { '+name+' = '+a+' } } else = { set_variable = { '+name+' = '+b+' } }';
// A scripted localisation that answers with key b while the variable is 1, else key a.
const scriptedLoc = [];
const choice = (name,variable,a,b) => scriptedLoc.push('defined_text = {','\tname = '+name,'\ttext = {','\t\ttrigger = { check_variable = { '+variable+' = 1 } }',
  '\t\tlocalization_key = '+b,'\t}','\ttext = {','\t\tlocalization_key = '+a,'\t}','}');

// ---------------------------------------------------------------------------- shared art
const W = 980, H = 500;
{
  const s = R.surface(W,H);
  s.box(0,0,W,H,GROUND); s.frame(0,0,W,H,WHITE); s.box(1,1,16,16,MAGENTA);
  still('ground',put('ground',s));
}
still('red',put('red',flat(64,64,RED)));
still('green',put('green',flat(64,64,GREEN)));
still('blue',put('blue',flat(64,64,BLUE)));

// ---------------------------------------------------------------------- 1 one-shot strip
animated('count16',put('count16',strip(16)),16,10);
animated('count16_idle',art+'count16.png',16,10,{show:false});
window_('ct_probe_w1',W,H,[...icon('one_shot','count16',20,40),...icon('not_played','count16_idle',160,40)]);
scripted('ct_probe_w1',['window_name = "ct_probe_w1"',shown(1)]);
layout.windows.w1 = {strips:[{name:'one_shot',x:20,y:40,frames:16,fps:10},{name:'not_played',x:160,y:40,frames:16,fps:10}]};

// ------------------------------------------------------------------------ 2 decimal rates
// A ten-frames-a-second counter is the reference clock; each square turns from red to
// green after one frame, 1 / fps seconds. The last two differ only in the fourth decimal.
animated('count64',put('count64',strip(64)),64,10);
const rates = ['0.5','0.465','0.2','0.123','0.1239'];
const two = put('switch',flat(48,48,RED,GREEN));
rates.forEach((fps,i)=>animated('switch_'+i,two,2,fps));
window_('ct_probe_w2',W,H,[...icon('clock','count64',20,40),...rates.flatMap((_,i)=>icon('switch_'+i,'switch_'+i,20+i*60,90))]);
scripted('ct_probe_w2',['window_name = "ct_probe_w2"',shown(2)]);
layout.windows.w2 = {strips:[{name:'clock',x:20,y:40,frames:64,fps:10}],
  switches:rates.map((fps,i)=>({fps:+fps,x:20+i*60,y:90,w:48,h:48,expectMs:1000/+fps}))};

// ------------------------------------------------------------------------------- 3 sync
{
  const s = R.surface(32*GREYS,32);
  for (let n=0;n<GREYS;n++) s.box(n*32,0,32,32,PAL.length-GREYS+n);
  animated('tile',put('tile',s),GREYS,20,{loop:true});
  const at = Array.from({length:24},(_,i)=>({x:20+(i%6)*40,y:40+Math.floor(i/6)*40}));
  window_('ct_probe_w3',W,H,at.flatMap((p,i)=>icon('tile_'+i,'tile',p.x,p.y)));
  scripted('ct_probe_w3',['window_name = "ct_probe_w3"',shown(3)]);
  layout.windows.w3 = {tiles:at.map(p=>({...p,w:32,h:32})),frames:GREYS,fps:20};
}

// --------------------------------------------------------------------- 4 order and clicks
{
  still('big_red',put('big_red',flat(100,100,RED)));
  still('big_green',put('big_green',flat(100,100,GREEN)));
  still('big_blue',put('big_blue',flat(100,100,BLUE)));
  still('cover',put('cover',flat(96,22,YELLOW)));
  // Opaque for five seconds, then a hole. With transparencecheck, does the click follow the frame?
  animated('cover_timed',put('cover_timed',flat(96,22,YELLOW,R.CLEAR)),2,'0.2',{extra:['transparencecheck = yes']});
  gfx.push('\tspriteType = {','\t\tname = "GFX_ct_probe_number"','\t\ttexturefile = "'+art+'count16.png"','\t\tnoOfFrames = 16','\t}');
  const keys = [['k1','passes',40],['k2','timed',160],['k3','blocked',280],['k4','bare',400]];
  const body = [
    ...icon('first','red',40,40),...icon('second','green',60,60),...icon('third','blue',80,80),
    ...keys.flatMap(([name,label,x])=>button(name,label,x,200)),
    ...icon('cover_1','cover',40,200,['alwaystransparent = yes']),
    ...icon('cover_2','cover_timed',160,200),
    ...icon('cover_3','cover',280,200),
    ...keys.flatMap(([name,,x],i)=>icon('n'+(i+1),'number',x,240)),
    ...icon('parent_square','big_red',480,20)];
  window_('ct_probe_w4',W,H,body);
  window_('ct_probe_w4a',100,100,icon('a','big_green',0,0),{x:500,y:40,ground:false});
  window_('ct_probe_w4b',100,100,icon('b','big_blue',0,0),{x:530,y:70,ground:false});
  scripted('ct_probe_w4',['window_name = "ct_probe_w4"',shown(4),'effects = {',
    ...keys.map(([name],i)=>'\t'+name+'_click = { add_to_variable = { ct_probe_c'+(i+1)+' = 1 } }'),'}',
    'properties = {',...keys.map((_,i)=>'\tn'+(i+1)+' = { frame = ct_probe_c'+(i+1)+' }'),'}']);
  for (const child of ['ct_probe_w4a','ct_probe_w4b'])
    scripted(child,['parent_scripted_gui = "ct_probe_w4"','window_name = "'+child+'"','visible = { always = yes }']);
  layout.windows.w4 = {order:{x:90,y:90,declared:['red','green','blue']},
    keys:keys.map(([name,label,x],i)=>({name,label,x,y:200,w:96,h:22,counter:{x,y:240,frames:16}})),
    children:[{x:510,y:50,candidates:['parent red','first child green']},{x:540,y:80,candidates:['first child green','second child blue']}]};
}

// ------------------------------------------------------------------------------ 5 scale
{
  const s = R.surface(64,64);
  s.box(0,0,64,64,BLACK);
  for (let y=0;y<64;y++) for (let x=0;x<32;x++) if ((x+y)&1) s.pixels[y*64+x]=WHITE;
  for (let level=0;level<4;level++) s.box(32+level*8,0,8,32,WHITE,4+level*4);
  s.line(32,32,63,63,WHITE); s.text(36,50,1,WHITE,'Aa');
  const twice = R.surface(128,128);
  for (let y=0;y<128;y++) for (let x=0;x<128;x++) twice.pixels[y*128+x]=s.pixels[(y>>1)*64+(x>>1)];
  const pair = R.surface(128,64);
  for (let y=0;y<64;y++) for (let x=0;x<128;x++) pair.pixels[y*128+x]=s.pixels[y*64+(x%64)];
  still('small',put('small',s)); still('doubled',put('doubled',twice));
  animated('small_anim',put('small_pair',pair),2,1,{loop:true});
  still('small_button',art+'small.png',['effectFile = "gfx/FX/buttonstate.lua"']);
  window_('ct_probe_w5',W,H,[...icon('scaled','small',20,40,['scale = 2']),...icon('reference','doubled',180,40),
    ...icon('scaled_anim','small_anim',340,40,['scale = 2']),...icon('scaled_effect','small_button',500,40,['scale = 2']),
    ...icon('scaled_count','count16',20,200,['scale = 2'])]);
  scripted('ct_probe_w5',['window_name = "ct_probe_w5"',shown(5)]);
  layout.windows.w5 = {reference:{x:180,y:40,w:128,h:128},scaled:[{name:'still',x:20,y:40},{name:'animated',x:340,y:40},{name:'with buttonstate effect',x:500,y:40}]};
}

// ------------------------------------------------------------------------ 6 wide strips
{
  const sizes = [73,110,146,178];        // 8,176 / 12,320 / 16,352 / 19,936 px wide
  sizes.forEach(n=>animated('wide_'+n,put('wide_'+n,strip(n)),n,20,{loop:true}));
  window_('ct_probe_w6',W,H,sizes.flatMap((n,i)=>icon('wide_'+n,'wide_'+n,20,40+i*40)));
  scripted('ct_probe_w6',['window_name = "ct_probe_w6"',shown(6)]);
  layout.windows.w6 = {strips:sizes.map((n,i)=>({name:'wide_'+n,x:20,y:40+i*40,frames:n,fps:20,width:n*FW}))};
}

// -------------------------------------------------------------------------------- 7 font
{
  const fonts = [];
  for (const size of [1,2]) {
    const name = 'ct_probe_font'+size, f = R.font(size,name);
    files['gfx/fonts/'+name+'.fnt'] = f.fnt;
    files['gfx/fonts/'+name+'.dds'] = B.dds(f.width,f.height,f.data);
    fonts.push('\tbitmapfont = {','\t\tname = "'+name+'"','\t\tpath = "gfx/fonts/'+name+'"','\t\tcolor = 0xffffffff',
      '\t\ttextcolors = {','\t\t\tP = { 255 255 255 }','\t\t\tA = { 255 136 0 }','\t\t\tM = { 0 85 170 }','\t\t\tI = { 0 0 34 }','\t\t}','\t}');
  }
  layout.fonts = fonts;
  const lines = [
    ['plain',1,'The quick brown fox jumps 0123456789 .,:;!?+-=<>/',40,900],
    ['colours',1,'§PPAPER§! §AACCENT§! §MMID§! §IINK§!',70,900],
    ['large',2,'Market Wire 1974',100,900],
    ['live',1,'Clicks [?ct_probe_c4|0]  [GetDateText]',150,900],
    ['exact',1,'ABCDEFGH',180,96],          // a box exactly as wide as its text
    ['roomy',1,'ABCDEFGH',210,98]];
  const body = lines.flatMap(([name,size,,y,width])=>['\t\tinstantTextboxType = {','\t\t\tname = "'+name+'"',
    '\t\t\tposition = { x = 20 y = '+y+' }','\t\t\tfont = "ct_probe_font'+size+'"','\t\t\ttext = "ct_probe_text_'+name+'"',
    '\t\t\tmaxWidth = '+width,'\t\t\tmaxHeight = '+(size*16+4),'\t\t\tformat = left','\t\t\talwaystransparent = yes','\t\t}']);
  for (const [name,,text] of lines) loc.push(' ct_probe_text_'+name+':0 "'+text+'"');
  window_('ct_probe_w7',W,H,body);
  scripted('ct_probe_w7',['window_name = "ct_probe_w7"',shown(7)]);
  layout.windows.w7 = {lines:lines.map(([name,size,text,y,width])=>({name,size,text,x:20,y,width}))};
}

// ---------------------------------------------------------------------------- 10 restart
// A one-shot plays once per element and is found finished on a second show (measured
// 2026-12-16). Each row tries one way to get a fresh run; every row has a long counter
// (6.4 s) and a short one (1.6 s), and starts out of sight so its first show is ours.
if (!without.has('restart')) {
  const rowY = r => 60+r*44, pair = (prefix,x,y,long='count64',short='count16') =>
    [...icon(prefix+'_long',long,x,y),...icon(prefix+'_short',short,x+140,y)];
  for (const v of ['a','b']) {
    animated('long_'+v,art+'count64.png',64,10); animated('short_'+v,art+'count16.png',16,10);
    window_('ct_probe_entry_'+v,300,32,pair('entry',0,0),{x:0,y:0,ground:false});
  }
  animated('pausing',art+'count16.png',16,10,{loop:true}); gfx.splice(gfx.length-2,1,'\t\tpause_on_loop = 2.0');
  window_('ct_probe_r4_entry',300,32,pair('listed',0,0),{x:0,y:0,ground:false});
  window_('ct_probe_w10c',300,32,pair('child',0,0),{x:20,y:rowY(3),ground:false});
  const grid = (name,y) => ['\t\tgridboxtype = {','\t\t\tname = "'+name+'"','\t\t\tposition = { x = 20 y = '+y+' }',
    '\t\t\tsize = { width = 300 height = 32 }','\t\t\tslotsize = { width = 300 height = 32 }','\t\t\tmax_slots_horizontal = 1','\t\t\tformat = "UPPER_LEFT"','\t\t}'];
  const toggles = ['element','image','child','list on','list off','entry','frame'];
  window_('ct_probe_w10',W,H,[
    ...toggles.flatMap((label,i)=>button('t'+(i+1),label,20+i*100,16)),
    ...pair('plain',20,rowY(0)),...pair('r1',20,rowY(1)),...pair('r2',20,rowY(2),'long_a','short_a'),
    ...(without.has('lists')?[]:[...grid('r4_grid',rowY(4)),...grid('r6_grid',rowY(5))]),...pair('r5',20,rowY(6)),
    ...(without.has('pausing')?[]:icon('pausing','pausing',20,rowY(7)))]);
  const part = (name,lines) => without.has(name)?[]:lines;
  scripted('ct_probe_w10',['window_name = "ct_probe_w10"',shown(10),
    'effects = {',
    '\tt1_click = { '+flip('ct_r1')+' }','\tt2_click = { '+flip('ct_r2')+' }','\tt3_click = { '+flip('ct_r3')+' }',
    '\tt4_click = { add_to_variable = { ct_r4n = 1 } clear_array = ct_r4 add_to_array = { ct_r4 = ct_r4n } }','\tt5_click = { clear_array = ct_r4 }',
    '\tt6_click = { if = { limit = { check_variable = { ct_r6^num < 1 } } add_to_array = { ct_r6 = 1 } } '+flip('ct_r6v')+' }',
    '\tt7_click = { '+flip('ct_r5',1,30)+' }','}',
    ...part('element',['triggers = {','\tr1_long_visible = { check_variable = { ct_r1 = 1 } }','\tr1_short_visible = { check_variable = { ct_r1 = 1 } }','}']),
    'properties = {',...part('image',['\tr2_long = { image = "[CtProbeLong]" }','\tr2_short = { image = "[CtProbeShort]" }']),
    ...part('frame',['\tr5_long = { frame = ct_r5 }','\tr5_short = { frame = ct_r5 }']),'}',
    ...part('lists',['dynamic_lists = {','\tr4_grid = { array = ct_r4 change_scope = no entry_container = "ct_probe_r4_entry" }',
    '\tr6_grid = { array = ct_r6 change_scope = no entry_container = "[CtProbeEntry]" }','}'])]);
  if (!without.has('child')) scripted('ct_probe_w10c',['parent_scripted_gui = "ct_probe_w10"','window_name = "ct_probe_w10c"','visible = { check_variable = { ct_r3 = 1 } }']);
  for (const [name,variable,a,b] of [['CtProbeLong','ct_r2','GFX_ct_probe_long_a','GFX_ct_probe_long_b'],
    ['CtProbeShort','ct_r2','GFX_ct_probe_short_a','GFX_ct_probe_short_b'],['CtProbeEntry','ct_r6v','ct_probe_entry_a','ct_probe_entry_b']])
    choice(name,variable,a,b);
  const rows = ['plain','element visibility','image swap','child window','list entry','list entry by name','frame property'];
  layout.windows.w10 = {strips:[...rows.flatMap((name,r)=>[{name:name+', long',x:20,y:rowY(r),frames:64,fps:10},{name:name+', short',x:160,y:rowY(r),frames:16,fps:10}]),
    {name:'looping with a two-second pause',x:20,y:rowY(7),frames:16,fps:10}],
    toggles:toggles.map((label,i)=>({label,x:20+i*100+48,y:16+11}))};
}

// ----------------------------------------------------------------------------- 11 replay
// The restart that worked (measured 2026-12-16): an icon whose image property comes to name
// another sprite definition of the same texture starts again at frame 0. This window is a
// rehearsal of an exported stack: one click flips that choice for every element and shows
// the window, twenty tiles must stay in step, and a cover keeps a button from clicks for
// its first two seconds on every run.
if (!without.has('replay')) {
  const tiles = Array.from({length:20},(_,i)=>({x:20+(i%10)*34,y:150+Math.floor(i/10)*34}));
  for (const v of ['a','b']) {
    animated('replay_long_'+v,art+'count64.png',64,10); animated('replay_short_'+v,art+'count16.png',16,10);
    animated('replay_tile_'+v,art+'tile.png',GREYS,20);
    animated('replay_cover_'+v,art+'cover_timed.png',2,'0.5',{extra:['transparencecheck = yes']});
  }
  window_('ct_probe_w11',W,H,[...icon('long','replay_long_a',20,60),...icon('short','replay_short_a',160,60),
    ...tiles.flatMap((p,i)=>icon('tile_'+i,'replay_tile_a',p.x,p.y)),
    ...button('under','under',20,240),...icon('cover','replay_cover_a',20,240),...icon('presses','number',160,236)]);
  const images = [['long','CtReplayLong'],['short','CtReplayShort'],['cover','CtReplayCover'],...tiles.map((_,i)=>['tile_'+i,'CtReplayTile'])];
  scripted('ct_probe_w11',['window_name = "ct_probe_w11"',shown(11),
    'effects = {','\tunder_click = { add_to_variable = { ct_replay_presses = 1 } }','}',
    'properties = {',...images.map(([element,name])=>'\t'+element+' = { image = "['+name+']" }'),'\tpresses = { frame = ct_replay_presses }','}']);
  for (const [name,sprite] of [['CtReplayLong','replay_long'],['CtReplayShort','replay_short'],['CtReplayTile','replay_tile'],['CtReplayCover','replay_cover']])
    choice(name,'ct_gen','GFX_ct_probe_'+sprite+'_a','GFX_ct_probe_'+sprite+'_b');
  layout.windows.w11 = {story:true,strips:[{name:'long',x:20,y:60,frames:64,fps:10},{name:'short',x:160,y:60,frames:16,fps:10},
      {name:'presses under the cover (shows one less than the count after the first)',x:160,y:236,frames:16,fps:0}],
    tiles:tiles.map(p=>({...p,w:32,h:32})),frames:GREYS,fps:20,points:[{name:'cover',x:24,y:244}],under:{x:68,y:251}};
}

// ----------------------------------------------------------------------------- 12 layers
// Can an icon hide text, in its own window and from a child window? And does a child
// window lying over a parent's button let the press through once its icon is a hole?
{
  const say = (name,y) => ['\t\tinstantTextboxType = {','\t\t\tname = "'+name+'"','\t\t\tposition = { x = 20 y = '+y+' }','\t\t\tfont = "ct_probe_font1"',
    '\t\t\ttext = "ct_probe_text_layer"','\t\t\tmaxWidth = 900','\t\t\tmaxHeight = 20','\t\t\tformat = left','\t\t\talwaystransparent = yes','\t\t}'];
  loc.push(' ct_probe_text_layer:0 "HHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH"');
  animated('veil',art+'cover_timed.png',2,'0.5',{extra:['transparencecheck = yes']});
  window_('ct_probe_w12',W,H,[
    ...say('text_then_icon',60),...icon('icon_after_text','cover',80,56),
    ...icon('icon_before_text','cover',80,96),...say('icon_then_text',100),
    ...say('text_under_child',140),
    ...button('reach','reach',20,200),...icon('reached','number',160,196)]);
  window_('ct_probe_w12c',96,22,icon('child_icon','cover',0,0),{x:80,y:136,ground:false});
  window_('ct_probe_w12d',300,60,icon('veil','veil',20,20),{x:0,y:180,ground:false});
  scripted('ct_probe_w12',['window_name = "ct_probe_w12"',shown(12),'effects = {','\treach_click = { add_to_variable = { ct_reached = 1 } }','}',
    'properties = {','\treached = { frame = ct_reached }','}']);
  for (const child of ['ct_probe_w12c','ct_probe_w12d'])
    scripted(child,['parent_scripted_gui = "ct_probe_w12"','window_name = "'+child+'"','visible = { always = yes }']);
  // Each sample point lies on a glyph stroke of the row of H (left stem of the eleventh letter).
  layout.windows.w12 = {story:true,strips:[{name:'presses on the button under the child window (shows one less than the count after the first)',x:160,y:196,frames:16,fps:0}],
    points:[{name:'text declared before an icon',x:140,y:66},{name:'text declared after an icon',x:140,y:106},{name:'parent text under a child window icon',x:140,y:146},
      {name:'the same text beside the icons',x:380,y:66},{name:'veil over the button',x:24,y:204}],reach:{x:68,y:211}};
}

// ------------------------------------------------------------------------ motion packages
// Stacks compiled for the game as they would be for CWIC: the seven visual effects, the
// museum with its fade, the trial stack that has every kind of route, and the two
// screen-sized start-up sequences, here over the map.
const motion = [];
layout.motion = {};
// The trial stack is there twice: as "trial" with the game's default lazy texture loading,
// and as "eager" with every sprite loaded at the start, as the exporter writes them.
// The desk shows live values. Here they come from variables that two buttons set, so the
// recording can be held against known figures.
const host = {
  sources:{date:{text:'[GetDateText]'},treasury:{text:'[?ct_probe_money|1]'},issues:{text:'[?ct_probe_issues|0]'},
    weeks:{text:'[?global.ct_probe_weeks|0]'},asset:{text:'Probe Exchange'},
    quote:{text:'[?%_quote|3]',prepare:['set_variable = { %_quote = ct_probe_quotes^ct_probe_slot }']}},
  series:{selected:{array:'ct_probe_series'}}
};
const figures = {
  A:{money:1250.5,issues:12,weeks:1612,quotes:[100.25,838.74,7],slot:1,
    series:Array.from({length:52},(_,i)=>Math.round((100+40*Math.sin(i/5)+i*1.5)*1000)/1000)},
  B:{money:98765.4,issues:3,weeks:7,quotes:[100.25,838.74,7],slot:2,series:[50,0,20,80,80]}
};
layout.desk = Object.fromEntries(Object.entries(figures).map(([k,f])=>[k,{texts:{treasury:f.money.toFixed(1),issues:String(f.issues),
  weeks:String(f.weeks),asset:'Probe Exchange',quote:f.quotes[f.slot].toFixed(3)},series:f.series}]));
const give = f => ['set_variable = { ct_probe_money = '+f.money+' }','set_variable = { ct_probe_issues = '+f.issues+' }',
  'set_variable = { global.ct_probe_weeks = '+f.weeks+' }','clear_array = ct_probe_quotes',...f.quotes.map(q=>'add_to_array = { ct_probe_quotes = '+q+' }'),
  'set_variable = { ct_probe_slot = '+f.slot+' }','clear_array = ct_probe_series',...f.series.map(v=>'add_to_array = { ct_probe_series = '+v+' }')].join(' ');
// Live text in each type size, to see where the game puts the glyphs.
const sizes = ['STACK sizes','SIZE 310 210','PALETTE workbench','CARD a','  CLEAR mid','  LIVE TEXT 8 8 1 paper asset 14 "Probe Exchange"',
  '  LIVE TEXT 8 24 2 paper asset 14 "Probe Exchange"','  LIVE TEXT 8 48 3 accent asset 14 "Probe Exchange"','  LIVE TEXT 8 80 4 ink issues 4 "12"',
  '  LIVE TEXT 120 80 4 ink weeks 6 "1612"','  BUTTON 250 180 48 22 "Close" CLOSE',''].join('\r\n');
for (const [file,rename,lazy,live] of [['examples/effects.ct'],['examples/museum.ct'],['test/trial.ct',null,true],['test/trial.ct','eager'],
  ['examples/wbboot1.ct'],['examples/wbboot2.ct'],['examples/desk.ct',null,false,host],[sizes,null,false,host]]) {
  let source = file.startsWith('STACK')?file:fs.readFileSync(path.join(__dirname,'..',file),'utf8');
  if (rename) source = source.replace(/^STACK \w+/m,'STACK '+rename);
  // The base game has no Finance screen to hand over to: the desk goes without that button.
  if (live) source = source.replace(/^.*\bOPEN \w+.*\r?\n/m,'');
  const stack = L.compile(source);
  for (const [name,content] of Object.entries(M.cwic(stack,source,live?{host:live}:{lazy})))
    if (name.startsWith('Cold War Iron Curtain/')) files[name.slice('Cold War Iron Curtain/'.length)] = content;
    else if (name==='motion.json') layout.motion[stack.name] = {source:file.startsWith('STACK')?stack.name+'.ct':file,...JSON.parse(content)};
    else if (live && name.endsWith('.ct')) files[name] = content;   // what was compiled, to measure against
  motion.push(stack.name);
}

// ------------------------------------------------------------------------ control column
{
  const labels = ['0 hide','1 one-shot','2 rates','3 sync','4 order','5 scale','6 wide','7 font','8 museum','9 museum off','10 restart','11 replay','12 layers',
    ...motion.flatMap(name=>[name+' play',name+' off'])];
  const first = labels.length;
  const more = [['desk data A',give(figures.A)],['desk data B',give(figures.B)],['desk refresh','ctm_desk_refresh_desk = yes']];
  labels.push(...more.map(m=>m[0]));
  // Two columns: the first 25 buttons, then the rest beside them.
  const place = i => ({x:i<25?0:100,y:(i<25?i:i-25)*26});
  // A motion package is started and stopped by its own two effects. Starting one puts the others away.
  const away = 'set_variable = { ct_probe_show = 0 } ct_museum_stop = yes';
  const play = i => i%2 ? 'ctm_'+motion[(i-1)>>1]+'_stop = yes'
    : away+' '+motion.filter((_,n)=>n!==i>>1).map(name=>'ctm_'+name+'_stop = yes').join(' ')+' ctm_'+motion[i>>1]+'_start = yes';
  window_('ct_probe_control',196,25*26,labels.flatMap((label,i)=>button('b'+i,label,place(i).x,place(i).y)),{x:1000,y:80,ground:false});
  scripted('ct_probe_control',['window_name = "ct_probe_control"','visible = { always = yes }','effects = {',
    ...labels.map((_,i)=>'\tb'+i+'_click = { '+(i===8?'set_variable = { ct_probe_show = 0 } ct_museum_start = yes'
      :i===9?'ct_museum_stop = yes':i===11?flip('ct_gen')+' set_variable = { ct_probe_show = 11 }':i>=first?more[i-first][1]:i>12?play(i-13):'set_variable = { ct_probe_show = '+i+' }')+' }'),'}']);
  layout.control = labels.map((label,i)=>({label,x:1000+48+place(i).x,y:80+place(i).y+11}));
}

// --------------------------------------------------------------------------- write files
const text = lines => lines.join('\r\n')+'\r\n';
files['interface/ct_probe.gfx'] = text(['bitmapfonts = {',...layout.fonts,'}','spriteTypes = {',...gfx,'}']);
delete layout.fonts;
files['interface/ct_probe.gui'] = text(['guiTypes = {',...gui,'}']);
files['common/scripted_guis/ct_probe.txt'] = text(['scripted_gui = {',...script,'}']);
if (scriptedLoc.length) files['common/scripted_localisation/ct_probe.txt'] = text(scriptedLoc);
files['common/on_actions/ct_probe.txt'] =text(['on_actions = {','\ton_startup = {','\t\teffect = {','\t\t\tlog = "CT_PROBE|ready"','\t\t}','\t}','}']);
files['localisation/english/ct_probe_l_english.yml'] = '﻿l_english:\r\n'+loc.join('\r\n')+'\r\n';
files['descriptor.mod'] = 'name="CurtainTalk Engine Probe"\nversion="1"\n';

// The 0.1 museum package, as its exporter writes it today.
const museumSource = fs.readFileSync(path.join(__dirname,'../examples/museum.ct'),'utf8');
for (const [name,content] of Object.entries(E.cwic(L.compile(museumSource),museumSource)))
  if (name.startsWith('Cold War Iron Curtain/')) files[name.slice('Cold War Iron Curtain/'.length)] = content;

files['probe.json'] = JSON.stringify(layout,null,1)+'\n';
// Files an earlier run wrote and this one does not are removed, so the folder is exactly this mod.
const listFile = path.join(out,'probe-files.json');
if (fs.existsSync(listFile)) for (const old of JSON.parse(fs.readFileSync(listFile,'utf8')))
  if (!(old in files) && fs.existsSync(path.join(out,old))) fs.unlinkSync(path.join(out,old));
files['probe-files.json'] = JSON.stringify(Object.keys(files).concat('probe-files.json'))+'\n';
for (const [name,content] of Object.entries(files)) {
  const target = path.join(out,name);
  fs.mkdirSync(path.dirname(target),{recursive:true});
  fs.writeFileSync(target,content);
}
console.log('Wrote '+Object.keys(files).length+' files to '+out);
