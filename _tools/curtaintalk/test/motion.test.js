'use strict';
// The game cannot be asked what it would draw, so the motion compiler is held to a
// simulator of the one thing the game does: strips that start together, step at a fixed
// rate and rest on their last frame. These tests prove the compiler against the editor's
// own pictures. Whether the game behaves as the simulator assumes is proved in the game.
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const L=require('../src/language');
const R=require('../src/raster');
const B=require('../src/binary');
const E=require('../src/export');
const M=require('../src/motion');

// test/trial.ct holds every kind of route in one small stack.
const trial=fs.readFileSync('test/trial.ct','utf8');
const stacks=Object.fromEntries([['trial',trial],...['examples/effects.ct','examples/market.ct','examples/museum.ct',
  'examples/blank.ct','examples/desk.ct','study/computer_room.ct'].map(f=>[f,fs.readFileSync(f,'utf8')])]);
const differing=(a,b)=>{ let n=0; for (let i=0;i<a.length;i++) if (a[i]!==b[i]) n++; return n; };

for (const [name,source] of Object.entries(stacks)) test('the pile shows what the editor shows at every moment · '+name,()=>{
  const stack=L.compile(source), program=M.compile(stack);
  let moments=0;
  for (const route of program.routes) {
    const times=new Set(M.cues(route.path).flatMap(t=>[t-1,t,t+1]));
    if (name==='trial') for (let t=0;t<=route.duration+20;t+=7) times.add(t);
    for (const t of times) {
      if (t<0) continue;
      const wrong=differing(M.sample(stack,route,t).pixels,M.truth(stack,route.path,t).pixels);
      assert.equal(wrong,0,route.key+' at '+t+' ms: '+wrong+' pixels differ');
      moments++;
    }
  }
  assert(moments>=program.routes.length*3);
});
test('the trial stack has every kind of route',()=>{
  const stack=L.compile(trial), {routes}=M.compile(stack);
  const keys=routes.map(r=>r.key);
  assert.deepEqual(keys,['go intro','go twice','go outro from menu dissolve_80_4','close menu barn_door_close_60_3','go gone',
    'go menu from menu iris_open_64_4']);
  const [intro,twice,outro,shut,gone,again]=routes;
  assert.equal(intro.duration,430+120+290);
  assert.equal(intro.stop.name,'menu');
  assert.deepEqual(intro.links,['r1','r2','r3','r4','r5']);
  assert.equal(twice.duration,80+80+80+290);
  assert.equal(outro.duration,80+160+96);
  assert.equal(outro.stop,null);
  assert.equal(shut.duration,60);
  assert.equal(gone.stop,null);
  assert.equal(again.stop.name,'menu');
  // A route that ends closed leaves nothing behind, and nothing that could take a click.
  for (const route of [outro,shut,gone])
    assert(M.sample(stack,route,route.duration).pixels.every(v=>v===R.CLEAR),route.key);
  assert(routes.every(r=>r.layers.every(l=>l.kind!=='buttons' || r.stop)));
});
test('every effect starts on the old card, ends on the new and takes each pixel once',()=>{
  const old=R.surface(310,210), fresh=R.surface(310,210);
  old.pixels.fill(1); fresh.pixels.fill(2);
  for (const [word,rest] of Object.entries(L.effects)) {
    const names=rest.reduce((all,words)=>all.flatMap(a=>words.map(w=>a+' '+w)),[word]);
    for (const effect of names) for (const steps of effect==='venetian blinds'?[1,5,16]:[1,5,16,24]) {
      const visual={effect,ms:steps*10,steps}, map=R.stages(visual,310,210);
      assert.deepEqual([...new Set(map)].sort((a,b)=>a-b),Array.from({length:steps},(_,i)=>i+1),effect+' '+steps);
      assert(R.transition(old,fresh,visual,0).pixels.every(v=>v===1),effect);
      assert(R.transition(old,fresh,visual,steps).pixels.every(v=>v===2),effect);
      assert(R.transition(old,null,visual,steps).pixels.every(v=>v===R.CLEAR),effect);
      let before=0;
      for (let k=1;k<=steps;k++) {
        const now=R.transition(old,fresh,visual,k).pixels.filter(v=>v===2).length;
        assert(now>before,effect+' step '+k+' of '+steps+' changes nothing');
        before=now;
      }
    }
  }
});
test('opposite effects run the other way',()=>{
  // What one takes early the other takes late: no pixel pair keeps its order.
  for (const [a,b] of [['wipe left','wipe right'],['wipe up','wipe down'],['iris open','iris close'],['barn door open','barn door close']]) {
    const steps=8, one=R.stages({effect:a,steps},310,210), two=R.stages({effect:b,steps},310,210);
    const low=Array(steps+2).fill(steps+1), high=Array(steps+2).fill(0);
    one.forEach((k,i)=>{ low[k]=Math.min(low[k],two[i]); high[k]=Math.max(high[k],two[i]); });
    for (let k=1;k<steps;k++) assert(high[k+1]<=low[k],a+' / '+b+' at step '+k);
    assert.equal(low[steps],1);
    assert.equal(high[1],steps);
  }
});
test('VISUAL reads as HyperTalk does and says what is wrong',()=>{
  const tiny=s=>L.compile('STACK example\nCARD home\n'+s);
  const s=tiny('VISUAL Barn Door Open 480\nBUTTON 0 0 60 18 "Go" GO TO home\nVISUAL dissolve 90 3\nBUTTON 0 20 60 18 "Shut" CLOSE\nBUTTON 0 40 60 18 "Plain" CLOSE');
  assert.deepEqual(s.cards[0].buttons.map(b=>b.action.visual&&[b.action.visual.effect,b.action.visual.ms,b.action.visual.steps]),
    [['barn door open',480,16],['dissolve',90,3],undefined]);
  assert.equal(tiny('VISUAL wipe up 350\nCLOSE').cards[0].next.visual.steps,14);
  assert.deepEqual(JSON.parse(JSON.stringify(s)).cards[0].buttons[0].action.visual.effect,'barn door open');
  for (const [name,script] of Object.entries({
    'unknown effect':'VISUAL zoom 100\nCLOSE',
    'half a name':'VISUAL barn door 100\nCLOSE',
    'steps that do not divide the time':'VISUAL dissolve 100 3\nCLOSE',
    'too many steps':'VISUAL dissolve 250 25\nCLOSE',
    'more steps than a slat has lines':'VISUAL venetian blinds 240 24\nCLOSE',
    'no time':'VISUAL dissolve\nCLOSE',
    'nothing after it':'VISUAL dissolve 100',
    'two in a row':'VISUAL dissolve 100\nVISUAL wipe left 100\nCLOSE',
    'a hand-over':'VISUAL dissolve 100\nOPEN quotes',
    'a button that hands over':'VISUAL dissolve 100\nBUTTON 0 0 60 18 "Go" OPEN quotes'
  })) assert.throws(()=>tiny(script),L.Diagnostic,name);
  assert.throws(()=>tiny('WAIT 10\nVISUAL dissolve 100'),e=>e.line===4);
});
test('stacks without VISUAL compile to what they were',()=>{
  const market=L.compile(stacks['examples/market.ct']);
  assert.deepEqual(Object.keys(L.route(market)),['cards','duration']);
  assert.deepEqual(Object.keys(L.route(market).cards[0]),['card','offset']);
  assert(market.cards.every(c=>c.ops.every(d=>d.op!=='visual') && c.buttons.every(b=>!('visual' in b.action))));
});
test('a card can fill the Finance screen and wear its second look',()=>{
  const s=L.compile('STACK tall\nSIZE 310 315\nPALETTE workbench2\nCARD home\nBOX 0 300 310 15 accent');
  assert.equal(s.height,315);
  assert.deepEqual(L.palettes.workbench2,['#000000','#aaaaaa','#ffffff','#6688bb']);
  assert.throws(()=>L.compile('STACK tall\nSIZE 310 316\nCARD home'),L.Diagnostic);
});

const root='Cold War Iron Curtain/';
function parts(source) {
  const stack=L.compile(source), files=M.cwic(stack,source), id='ctm_'+stack.name;
  return {stack,files,id,report:JSON.parse(files['motion.json']),
    gui:files[root+'interface/'+id+'.gui'],gfx:files[root+'interface/'+id+'.gfx'],
    script:files[root+'common/scripted_guis/'+id+'.txt'],effects:files[root+'common/scripted_effects/'+id+'.txt'],
    choices:files[root+'common/scripted_localisation/'+id+'.txt'],events:files[root+'events/'+id+'_debug.txt']};
}
for (const name of ['trial','examples/effects.ct','examples/market.ct']) test('the game package refers only to what it holds · '+name,()=>{
  const {files,id,report,gui,gfx,script,effects,choices,events}=parts(stacks[name]);
  for (const text of [gui,gfx,script,effects,choices,events]) {
    assert.equal(text.match(/\{/g).length,text.match(/\}/g).length);
    assert(!/(^|[^\r])\n/.test(text),'CRLF');
    assert(!/[^\x00-\x7f]/.test(text),'ASCII');
  }
  const sprites=new Set(Array.from(gfx.matchAll(/name = "([^"]+)"/g),m=>m[1]));
  assert.equal(sprites.size,report.sprites);
  // Textures: doubled RGBA, no wider than the game takes, each frame a whole number of pixels.
  const textures=new Set();
  for (const [,type,body] of gfx.matchAll(/(spriteType|frameAnimatedSpriteType) = \{([^}]+)\}/g)) {
    const file=body.match(/texturefile = "([^"]+)"/)[1], png=files[root+file];
    assert(png,'missing '+file);
    textures.add(root+file);
    const view=new DataView(png.buffer,png.byteOffset), width=view.getUint32(16), height=view.getUint32(20);
    assert.deepEqual([png[24],png[25]],[8,6]);
    assert(width<=16384 && height<=16384,file+' is '+width+' wide');
    if (type==='frameAnimatedSpriteType') {
      const frames=+body.match(/noOfFrames = (\d+)/)[1];
      assert(frames>=2 && width%frames===0 && (width/frames)%2===0);
      assert.match(body,/animation_rate_fps = \d+\.\d{6}\s/);
      assert.match(body,/looping = no\s+play_on_show = yes/);
    }
    // Loaded with the game: a texture that came when first drawn would start its strip late.
    assert.match(body,/legacy_lazy_load = no\s*$/);
  }
  assert.deepEqual(Object.keys(files).filter(k=>k.endsWith('.png')).sort(),[...textures].sort());
  // Windows: every sprite is defined, every strip has its second definition and a chooser.
  const defined=new Set(Array.from(choices.matchAll(/name = (\S+)/g),m=>m[1]));
  for (const [,name] of gui.matchAll(/spriteType = "([^"]+)"/g)) assert(sprites.has(name),name);
  for (const [,key] of choices.matchAll(/localization_key = (\S+)/g)) assert(sprites.has(key),key);
  for (const [,element,key] of script.matchAll(/(\S+) = \{ image = "\[([^\]]+)\]" \}/g)) {
    assert(defined.has(key),key);
    assert(gui.includes('name = "'+element+'"'),element);
  }
  const animated=Array.from(gui.matchAll(/name = "([^"]+)"\s+position = [^\n]+\s+spriteType = "GFX_ctm_\w+_[fm]\d+a"/g),m=>m[1]);
  assert.equal(animated.length,(script.match(/image = "\[/g)||[]).length);
  assert.equal(animated.length,report.routes.reduce((n,r)=>n+r.films+r.tiles,0));
  // Script: each window has its flag, each button its click, each click a defined effect.
  const made=new Set(Array.from(effects.matchAll(/^(\w+) = \{/gm),m=>m[1]));
  for (const [,name] of script.matchAll(/window_name = "([^"]+)"/g)) {
    assert(gui.includes('containerWindowType = {\r\n    name = "'+name+'"'));
    assert(effects.includes('clr_country_flag = '+name) && effects.includes('set_country_flag = '+name));
    assert(script.includes('visible = { has_country_flag = '+name+' }'));
  }
  assert.equal((gui.match(/buttonType = \{/g)||[]).length,(script.match(/_click = \{/g)||[]).length);
  for (const [,effect] of script.matchAll(/^\s+(ctm_\w+) = yes/gm)) assert(made.has(effect),effect);
  for (const route of report.routes) {
    assert(made.has(id+'_show_'+route.name));
    assert.match(effects,new RegExp(id+'_show_'+route.name+' = \\{\\r\\n  '+id+'_stop = yes\\r\\n  set_country_flag = '+id+'_'+route.name+'\\r\\n'));
    for (const b of route.buttons) assert(b.to===null || report.routes.some(r=>r.name===b.to));
  }
  assert.match(events,new RegExp('id = '+id+'_debug\\.1[\\s\\S]*'+id+'_start = yes'));
  assert.equal(files[report.stack+'.ct'],stacks[name]);
});
test('ink is rounded late and pictures early, so a picture never shows through its fade',()=>{
  const {gfx}=parts('STACK x\nCARD a\nCLEAR paper\nFADE IN 300 3\nWAIT 33\nTEXT 1 1 1 ink "A"\nWAIT 300\nBUTTON 0 20 60 18 "Go" CLOSE');
  const rates=kind=>Array.from(gfx.matchAll(new RegExp('name = "GFX_ctm_x_'+kind+'\\d+a"[^}]*?noOfFrames = (\\d+)\\s+animation_rate_fps = (\\S+)','g')),m=>[+m[1],+m[2]]);
  // Ink: four patterns, 100 ms each. The picture changes 333 ms in and the button comes
  // at 633 ms: two frames each, of a hair under those times.
  for (const [frames,fps] of rates('m')) { assert.equal(frames,4); assert.equal(fps,10); }
  const films=rates('f').sort((a,b)=>b[1]-a[1]);
  assert.deepEqual(films.map(([frames])=>frames),[2,2]);
  films.forEach(([,fps],i)=>assert(1000/fps<=[333,633][i] && 1000/fps>[333,633][i]-0.01,String(fps)));
  assert.match(gfx,/name = "GFX_ctm_x_f\d+a"[^}]*transparencecheck = yes/);
  assert.doesNotMatch(gfx,/name = "GFX_ctm_x_m\d+a"[^}]*transparencecheck/);
});
test('lazy loading can be left on to measure it',()=>{
  const source=stacks['examples/museum.ct'], stack=L.compile(source);
  assert.doesNotMatch(M.cwic(stack,source,{lazy:true})[root+'interface/ctm_museum.gfx'],/legacy_lazy_load/);
  assert.equal((M.cwic(stack,source)[root+'interface/ctm_museum.gfx'].match(/legacy_lazy_load = no/g)||[]).length,15);
});
test('a card met again is in the package once',()=>{
  const {files,gui}=parts(stacks['examples/effects.ct']);
  const home=Array.from(gui.matchAll(/name = "l0"\s+position = \{ x = 0 y = 0 \}\s+spriteType = "(GFX_ctm_effects_s\d+)"/g),m=>m[1]);
  assert.equal(home.length,13);
  assert.equal(new Set(home).size,7);             // home and its six rooms
  assert(Object.keys(files).filter(k=>k.endsWith('.png')).length<260);
});
test('fades that share no unit are refused with advice',()=>{
  assert.throws(()=>parts('STACK x\nCARD a\nCLEAR paper\nWAIT 2501\nFADE OUT 100 4\nCLOSE'),/share a larger unit/);
});
test('a timed hand-over waits for Continue, and needs a button inside another window',()=>{
  const source='STACK x\nCARD a\nCLEAR paper\nWAIT 100\nOPEN history';
  const {gui,script}=parts(source);
  assert.match(gui,/name = "continue"/);
  assert.match(script,/continue_click = \{\s+ctm_x_stop = yes\s+cwic_stock_open_finance_screen = yes\s+cwic_stock_click_history = yes/);
  assert.match(script,/continue_click_enabled = \{ cwic_stock_enabled = yes has_global_flag = cwic_stock_ready \}/);
  const stack=L.compile(source);
  assert.throws(()=>M.cwic(stack,source,{parent:'host_window'}),/needs a button/);
  const inside=M.cwic(L.compile(stacks.trial),stacks.trial,{x:0,y:0,parent:'host_window'});
  const text=inside[root+'common/scripted_guis/zz_ctm_trial.txt'];
  assert.equal((text.match(/parent_scripted_gui = "host_window"/g)||[]).length,6);
  assert.doesNotMatch(inside[root+'interface/ctm_trial.gui'],/name = "(footer|close)"/);
  // The parent's file is read first: a mounted package's scripted windows sort after it.
  assert(inside[root+'common/scripted_guis/zz_ctm_trial.txt'] && !inside[root+'common/scripted_guis/ctm_trial.txt']);
});
const desk=stacks['examples/desk.ct'];
const card=lines=>'STACK s\nSIZE 160 96\nCARD a\nCLEAR ink\n'+lines+'\n';
test('LIVE TEXT and LIVE PLOT read their arguments and say what is wrong',()=>{
  const stack=L.compile(desk), lives=stack.cards[0].lives;
  assert.equal(lives.length,7);
  assert.deepEqual(lives[0],{kind:'text',line:lives[0].line,x:118,y:30,w:143,h:7,scale:1,color:2,source:'date',chars:24,
    text:'12:00, 1 January, 1980',at:400});
  assert.deepEqual([lives[4].at,lives[6].kind,lives[6].series,lives[6].values.length,lives[6].w],[700,'plot','selected',52,260]);
  assert.equal(stack.cards[1].lives,undefined);
  const refused=(lines,message)=>assert.throws(()=>L.compile(card(lines)),message);
  const button='BUTTON 4 70 40 16 "Go" CLOSE';
  refused('LIVE TEXT 4 4 1 paper rumour 8 "x"\n'+button,/Expected date \/ treasury/);
  refused('LIVE TEXT 4 4 1 paper date 3 "1980"\n'+button,/longer than the 3 characters/);
  refused('LIVE TEXT 100 4 1 paper date 12 "1980"\n'+button,/exceeds the card bounds/);
  refused('LIVE PLOT 4 4 100 40 accent selected 10 20 30\n'+button,/multiple of its 3 values/);
  refused('LIVE PLOT 4 4 100 40 accent selected 10\n'+button,/needs 2 to 64 values/);
  refused('LIVE PLOT 4 4 100 40 accent closes 10 20\n'+button,/Expected selected/);
  refused('LIVE SOUND 4 4\n'+button,/Expected text \/ plot/);
  refused('LIVE TEXT 4 4 1 paper date 8 "x"\nWAIT 100\nCLOSE',/LIVE values belong on a card that waits/);
  refused(Array(17).fill('LIVE TEXT 4 4 1 paper date 8 "x"').join('\n')+'\n'+button,/up to 16 live values/);
});
test('a stack without LIVE compiles to what it was',()=>{
  for (const name of ['examples/market.ct','examples/museum.ct','examples/effects.ct','trial'])
    assert.doesNotMatch(JSON.stringify(L.compile(stacks[name])),/lives/);
});
test('the editor shows the sample: text in the card type, a series as levels and risers',()=>{
  assert.deepEqual(R.cells([0,100,50,50],11),[{level:10,top:10,run:1},{level:0,top:0,run:11},{level:5,top:0,run:6},{level:5,top:5,run:1}]);
  const stack=L.compile(card('LIVE PLOT 10 20 40 11 accent selected 0 100 50 50\nLIVE TEXT 4 4 1 paper date 4 "1980"\nBUTTON 4 70 40 16 "Go" CLOSE'));
  const c=stack.cards[0], s=R.render(stack,c), at=(x,y)=>s.pixels[y*160+x];
  // Levels: ten pixels wide each. Risers: the first column of a cell, joining the level before.
  assert.deepEqual([at(10,30),at(19,30),at(20,30),at(20,20),at(29,20),at(30,25),at(31,24),at(30,20),at(49,25),at(40,24)],[3,3,3,3,3,3,0,3,3,0]);
  assert.equal(at(6,4),2);                         // the upright of the 1
  const bare=R.render(stack,c,c.duration,{noLive:true});
  assert.equal(differing(bare.pixels,R.render(stack,c,c.duration,{backgroundOnly:true}).pixels)>0,true);  // the button
  assert.equal([20*160+10,30*160+10,4*160+6].every(i=>bare.pixels[i]===0),true);
});
test('a live value is in no picture: an effect takes the card without it, and nothing may change under it',()=>{
  const stack=L.compile(desk), program=M.compile(stack), home=stack.cards[0];
  const blinds=program.routes.find(r=>r.key.startsWith('go about from desk'));
  const there=(s,v)=>{ let n=0; for (let y=v.y;y<v.y+v.h;y++) for (let x=v.x;x<v.x+v.w;x++) if (s.pixels[y*stack.width+x]===v.color) n++; return n; };
  const date=home.lives[0];
  assert(there(R.render(stack,home),date)>100);
  assert.equal(there(M.sample(stack,blinds,0),date),0);
  // On the way in the value lies under the pictures that come before it, and under the ink.
  const opening=program.routes[0];
  assert.deepEqual(opening.layers.map(l=>l.kind),['still','live','buttons','film','film','mask']);
  assert.equal(there(M.sample(stack,opening,0),date),0);
  assert(there(M.sample(stack,opening,400),date)>100);
  assert.equal(there(M.sample(stack,opening,699),home.lives[4]),0);
  assert(there(M.sample(stack,opening,700),home.lives[4])>100);
  assert.throws(()=>M.compile(L.compile(card('LIVE TEXT 4 4 1 paper date 4 "1980"\nWAIT 100\nBOX 0 0 40 20 mid\nBUTTON 4 70 40 16 "Go" CLOSE'))),
    /Card a: the picture changes under a live value after it shows \(line 5\)/);
  M.compile(L.compile(card('LIVE TEXT 4 4 1 paper date 4 "1980"\nWAIT 100\nBOX 0 40 40 20 mid\nBUTTON 4 70 40 16 "Go" CLOSE')));
});
test('the game draws live values itself: a font of the card type, bars moved by a script',()=>{
  const {stack,files,id,report,gui,gfx,script,effects}=parts(desk);
  const text=files[root+'localisation/english/ctm_desk_l_english.yml'];
  assert.equal(text.charCodeAt(0),0xfeff);
  assert.match(text,/^﻿l_english:\r\n ctm_desk_c0v0:0 "§P\[GetDateText\]§!"\r\n/);
  assert.match(text,/ ctm_desk_c0v4:0 "§A\[GetCWICScreenSelected\]§!"\r\n ctm_desk_c0v5:0 "§P\[\?ctm_desk_quote\|3\]§!"\r\n$/);
  // The font: the glyph table, its atlas and a definition with the palette as text colours.
  const fnt=files[root+'gfx/fonts/ctm_desk_font1.fnt'], dds=files[root+'gfx/fonts/ctm_desk_font1.dds'];
  assert.match(fnt,/^info face="CurtainTalk 5x7" size=16 /);
  assert.equal(String.fromCharCode(...dds.subarray(0,4)),'DDS ');
  assert.match(gfx,/^bitmapfonts = \{\r\n  bitmapfont = \{\r\n    name = "ctm_desk_font1"\r\n    path = "gfx\/fonts\/ctm_desk_font1"/);
  assert.match(gfx,/P = \{ 255 226 161 \}/);
  for (const text of [gui,gfx,script,effects]) assert.equal(text.match(/\{/g).length,text.match(/\}/g).length);
  // Both routes that stop on the desk carry the six texts and the 52 cells; the others none.
  const windows=gui.split('  containerWindowType = {').slice(1);
  assert.deepEqual(windows.map(w=>[(w.match(/instantTextboxType/g)||[]).length,(w.match(/name = "v6[dr]\d+"/g)||[]).length]),[[6,104],[0,0],[0,0],[6,104]]);
  assert.match(windows[0],/name = "v0"\r\n      position = \{ x = 236 y = 60 \}\r\n      font = "ctm_desk_font1"\r\n      text = "ctm_desk_c0v0"\r\n      maxWidth = 300\r\n      maxHeight = 20/);
  // A value lies over the still and under the buttons and every picture that hides it.
  const order=name=>windows[0].indexOf('name = "'+name+'"');
  assert(order('l0')<order('v0') && order('v0')<order('v6d0') && order('v6r51')<order('b0') && order('b0')<order('l3'));
  assert.match(windows[0],/name = "v6r3"\r\n      position = \{ x = 64 y = 214 \}\r\n      spriteType = "GFX_ctm_desk_p\d+"\r\n      frame = 1\r\n      alwaystransparent = yes/);
  assert.match(gfx,/name = "GFX_ctm_desk_p\d+"\r\n    texturefile = "[^"]+"\r\n    noOfFrames = 56\r\n/);
  assert.match(script,/v6d3 = \{ y = ctm_desk_c0v6_y3 \}\r\n      v6r3 = \{ y = ctm_desk_c0v6_t3 frame = ctm_desk_c0v6_n3 \}/);
  assert.match(script,/v6r51_visible = \{ check_variable = \{ ctm_desk_c0v6_y51 > -1 \} \}/);
  // The values are brought up to date as a route shows the desk, before its window opens.
  const shows=Object.fromEntries(Array.from(effects.matchAll(/^(ctm_desk_show_r\d) = \{\r\n([^]*?)\r\n\}/gm),m=>[m[1],m[2]]));
  assert.deepEqual(Object.values(shows).map(body=>/^  ctm_desk_stop = yes\r\n  ctm_desk_refresh_desk = yes\r\n  set_country_flag/.test(body)),[true,false,false,true]);
  assert.match(effects,/\r\nctm_desk_refresh_desk = \{\r\n  set_variable = \{ ctm_desk_quote = global\.cwic_stock_quote\^cwic_stock_screen_slot \}\r\n  cwic_stock_screen_build_chart = yes\r\n  ctm_desk_c0v6_plot = yes\r\n\}/);
  assert(effects.indexOf('ctm_desk_c0v6_cell = {')<effects.indexOf('ctm_desk_c0v6_plot = {') && effects.indexOf('ctm_desk_c0v6_plot = {')<effects.indexOf('ctm_desk_refresh_desk = {')
    && effects.indexOf('ctm_desk_refresh_desk = {')<effects.indexOf('ctm_desk_show_r0 = {'));
  assert.equal((effects.match(/ctm_desk_c0v6_cell = yes/g)||[]).length,52);
  assert.match(effects,/multiply_temp_variable = \{ ctm_y = 55 \}\r\n        divide_temp_variable = \{ ctm_y = ctm_span \}\r\n        round_temp_variable = ctm_y/);
  assert.match(effects,/add_to_temp_variable = \{ ctm_y = 214 \}/);
  assert.deepEqual(report.routes[0].live.map(v=>v.from),['date','treasury','issues','weeks','asset','quote','selected']);
  assert.equal(report.routes[1].live,undefined);
  assert.match(files['README.txt'],/selected <- cwic_stock_chart_samples\r\nTo bring them up to date while a card is open: ctm_desk_refresh_desk = yes\./);
});
test('another host names its own sources, and one that has none is refused',()=>{
  const stack=L.compile(desk);
  const host={sources:Object.fromEntries(L.sources.map(s=>[s,{text:'[?probe_'+s+'|0]'}])),series:{selected:{array:'probe_series'}}};
  const files=M.cwic(stack,desk,{host});
  assert.match(files[root+'localisation/english/ctm_desk_l_english.yml'],/ctm_desk_c0v1:0 "§P\[\?probe_treasury\|0\]§!"/);
  assert.match(files[root+'common/scripted_effects/ctm_desk.txt'],/set_temp_variable = \{ ctm_n = probe_series\^num \}/);
  assert.doesNotMatch(files[root+'common/scripted_effects/ctm_desk.txt'],/cwic_stock_screen_build_chart|_quote = global/);
  assert.throws(()=>M.cwic(stack,desk,{host:{sources:host.sources}}),/This host has no series "selected" \(line \d+\)/);
  delete host.sources.date;
  assert.throws(()=>M.cwic(stack,desk,{host}),/This host has no text "date"/);
});
test('the plot script scales a series to the box: lowest at the bottom, highest at the top',()=>{
  assert.deepEqual(M.plot([10,20,30],3,11),[{level:10,top:10,run:1},{level:5,top:5,run:6},{level:0,top:0,run:6}]);
  // Fewer values than cells fill from the left; more than cells, the last are shown.
  assert.deepEqual(M.plot([10,30],4,11),[{level:10,top:10,run:1},{level:0,top:0,run:11},null,null]);
  assert.deepEqual(M.plot([999,1,10,30],2,11),M.plot([10,30],2,11));
  // A value of zero or less is a gap; the line picks up from the level before it.
  assert.deepEqual(M.plot([10,0,30],3,11),[{level:10,top:10,run:1},null,{level:0,top:0,run:11}]);
  // A flat series runs along the middle. Nothing at all shows nothing.
  assert.deepEqual(M.plot([7,7],2,11),[{level:5,top:5,run:1},{level:5,top:5,run:1}]);
  assert.deepEqual(M.plot([],2,11),[null,null]);
  // The game keeps five decimals and drops the rest before it rounds.
  assert.equal(M.plot([0.001,1.001,2.001,3.001],4,4)[1].level,2);
});
test('the package is the same every time and the command line writes it',()=>{
  const source=stacks['examples/museum.ct'], stack=L.compile(source);
  assert.deepEqual(B.zip(M.cwic(stack,source)),B.zip(M.cwic(stack,source)));
  const out=path.join(fs.mkdtempSync(path.join(os.tmpdir(),'ct-motion-')),'museum.zip');
  const said=execFileSync(process.execPath,['cli.js','motion','examples/museum.ct',out],{encoding:'utf8'});
  assert.match(said,/museum · 310x210 · 2 cards/);
  assert.deepEqual([...fs.readFileSync(out).subarray(0,4)],[0x50,0x4b,3,4]);
  fs.rmSync(path.dirname(out),{recursive:true});
});
test('the start-up sequences in the mod are what ship.js writes from the stacks',()=>{
  const said=execFileSync(process.execPath,['ship.js','--check'],{encoding:'utf8'});
  assert.match(said,/The mod matches the stacks: \d+ files\./);
  const screen=fs.readFileSync('../../Cold War Iron Curtain/common/scripted_effects/CWIC_Stock_Market_Screen.txt','utf8');
  assert.match(screen,/\tset_country_flag = cwic_stock_screen_open\r\n\tct_wbboot_on_open = yes\r\n/);
  assert.equal((screen.match(/ct_wbboot_on_open/g)||[]).length,1);
});
test('the static export and the editor core do not need the motion compiler',()=>{
  for (const file of ['src/language.js','src/raster.js','src/binary.js','src/export.js','build.js','study/build.js'])
    assert.doesNotMatch(fs.readFileSync(file,'utf8'),/motion/i,file);
  const files=E.cwic(L.compile(stacks['examples/effects.ct']),stacks['examples/effects.ct']);
  assert.equal(Object.keys(files).filter(k=>k.endsWith('.png')).length,7+13+7);
});
test('readyEntry adds a direct route to the first interactive card and refuses non-interactive starts',()=>{
  const source='STACK x\nCARD boot\nCLEAR ink\nWAIT 100\nGO TO menu\nCARD menu\nCLEAR paper\nBUTTON 4 4 40 16 "Go" CLOSE';
  const stack=L.compile(source);
  const program=M.compile(stack,{readyEntry:true});
  const ready=program.routes.find(r=>r.key==='ready');
  assert.ok(ready);
  assert.equal(ready.stop.name,'menu');
  assert.equal(ready.duration,0);
  assert.deepEqual(ready.links,program.routes[0].links);
  const noStop=L.compile('STACK y\nCARD only\nWAIT 100\nCLOSE');
  assert.throws(()=>M.compile(noStop,{readyEntry:true}),/interactive first stop/);
});
test('padFilms widens transparent-ending strips with a zero-alpha RGB-bleed gutter',()=>{
  const source='STACK p\nSIZE 120 64\nCARD a\nCLEAR ink\nTEXT 3 3 1 paper "Hi"\nWAIT 100\nBOX 3 3 10 10 accent\nBUTTON 4 40 40 16 "Go" CLOSE';
  const stack=L.compile(source);
  const plain=M.cwic(stack,source,{padFilms:false});
  const padded=M.cwic(stack,source,{padFilms:true});
  const plainGfx=plain[root+'interface/ctm_p.gfx'];
  const paddedGfx=padded[root+'interface/ctm_p.gfx'];
  const getFilmWidth=(files,gfx)=>{
    const m=gfx.match(/name = "GFX_ctm_p_f\d+a"[^}]*texturefile = "([^"]+)"[^}]*noOfFrames = (\d+)/);
    assert.ok(m);
    const png=files[root+m[1]];
    const view=new DataView(png.buffer,png.byteOffset);
    return {w:view.getUint32(16),frames:Number(m[2])};
  };
  const a=getFilmWidth(plain,plainGfx),b=getFilmWidth(padded,paddedGfx);
  assert.ok(b.w/b.frames>a.w/a.frames,'padded strip should include the 2-card-px gutter');
});
test('bindRoutes injects extra effect lines into route show effects',()=>{
  const source='STACK b\nCARD a\nCLEAR paper\nBUTTON 4 4 40 16 "Next" GO TO c\nCARD c\nCLEAR ink\nBUTTON 4 4 40 16 "Back" GO TO a';
  const stack=L.compile(source);
  let seen=null;
  const files=M.cwic(stack,source,{bindRoutes(routes){seen=routes;return {[routes[0].name]:['  set_variable = { host_mark = 1 }']};}});
  assert.equal(seen.length,2);
  const effects=files[root+'common/scripted_effects/ctm_b.txt'];
  assert.match(effects,/ctm_b_show_r0 = \{\r\n  ctm_b_stop = yes\r\n  set_country_flag = ctm_b_r0\r\n  set_variable = \{ host_mark = 1 \}\r\n/);
});
