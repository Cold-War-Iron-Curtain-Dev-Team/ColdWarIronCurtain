'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const L=require('../src/language');
const R=require('../src/raster');
const B=require('../src/binary');
const E=require('../src/export');
const raw=fs.readFileSync('examples/market.ct','utf8');
const market=L.compile(raw);
const tiny=s=>L.compile('STACK example\nCARD home\n'+s);
const render=(s,ms)=>R.render(s,s.cards[0],ms);
test('boundary times give exactly 2.5 seconds and a usable desk',()=>{
  const p=L.route(market);
  assert.equal(p.duration,2500);
  assert.equal(L.locate(p,2149).card.name,'boot');
  assert.equal(L.locate(p,2150).card.name,'desk');
  assert.equal(L.locate(p,2499).done,false);
  assert.equal(L.locate(p,2500).done,true);
  assert.equal(L.locate(p,6000).card.buttons.length,3);
  assert.deepEqual(market.warnings,[]);
});
test('can parse CRLF, a BOM, inline comments, escapes and case-insensitive names',()=>{
  const s=L.compile('\uFEFFStAck Demo\r\ncard FirSt\r\ntext 5 5 1 paper "A #B \\"C\\"" # ok\r\nGO TO mOre\r\nCARD MORE');
  assert.equal(s.cards[0].ops[0].text,'A #B "C"');
  assert.equal(L.locate(L.route(s),0).card.name,'more');
});
test('all printable ASCII characters render',()=>{
  const s=R.surface(600,16);
  s.text(0,0,1,2,Array.from({length:95},(_,i)=>String.fromCharCode(i+32)).join(''));
  assert(s.pixels.some(v=>v===2));
});
test('a diagnostic points at the actual faulty line',()=>{
  assert.throws(()=>tiny('WAIT 100\nGO TO nowhere'),e=>e.line===4 && /Unknown card/.test(e.message));
});
for (const [name,script] of Object.entries({
  'duplicate card':'CARD Home',
  'automatic cycle':'WAIT 1\nGO TO next\nCARD next\nGO TO home',
  'instruction after exit':'CLOSE\nWAIT 1',
  'ambiguous navigation':'BUTTON 1 1 50 18 "Go" CLOSE\nGO TO home',
  'overlapping targets':'BUTTON 0 0 40 20 "Go" CLOSE\nBUTTON 39 19 40 20 "Go" CLOSE',
  'text outside screen':'TEXT 309 0 1 paper "A"',
  'invalid destination':'OPEN anything',
  'bad number':'WAIT 4.5',
  'layer lookup':'SHOW missing',
  'hidden menu':'FADE OUT 100 4\nWAIT 100',
  'bad density':'BOX 0 0 10 10 paper 17',
  'unterminated label':'TEXT 1 1 1 paper "Oops',
  'bad argument count':'CLEAR ink 10',
  'invalid command':'EXEC "anything"'
})) test('rejects '+name,()=>assert.throws(()=>tiny(script),L.Diagnostic));
test('click cycles are legal and dead cards generate warnings',()=>{
  const s=tiny('BUTTON 0 0 50 20 "Back" GO TO home\nCARD unused');
  assert.equal(s.warnings[0].line,4);
  assert.equal(L.route(s).cards.length,1);
});
test('HIDE reveals the underlying pixels at the wait boundary',()=>{
  const s=L.compile('STACK x\nLAYER patch\nBOX 0 0 5 5 accent\nEND\nCARD a\nCLEAR paper\nSHOW patch\nWAIT 50\nHIDE patch');
  assert.equal(render(s,49).pixels[0],3);
  assert.equal(render(s,50).pixels[0],2);
});
test('ordered dither levels are deterministic and fade endpoints are exact',()=>{
  const s=tiny('BOX 0 0 4 4 paper\nFADE IN 160 16\nFADE OUT 160 16\nCLOSE');
  for(let i=0;i<=16;i++) {
    assert.equal(render(s,i*10).pixels.filter(Boolean).length,i);
    assert.equal(render(s,160+i*10).pixels.filter(Boolean).length,16-i);
  }
});
test('plot spans both corners and line raster works backwards',()=>{
  const s=tiny('PLOT 0 0 310 210 paper 0 100\nLINE 309 209 0 0 accent');
  const p=render(s).pixels;
  assert.equal(p[0],3);assert.equal(p.at(-1),3);assert.equal(p[309],2);assert.equal(p[209*310],2);
});
test('nonuniform fade times and button appearance are in the cue sheet',()=>{
  const s=tiny('FADE IN 101 3\nWAIT 25\nBUTTON 1 1 60 16 "Exit" CLOSE');
  assert.deepEqual(E.times(s.cards[0]),[0,34,68,101,126]);
  assert.equal(render(s,125).pixels.some(Boolean),false);
  assert.equal(render(s,126).pixels.some(Boolean),true);
});
test('CWIC textures, button actions, flags and script references match',()=>{
  const files=E.cwic(market,raw),root='Cold War Iron Curtain/';
  const gui=files[root+'interface/ct_market.gui'], gfx=files[root+'interface/ct_market.gfx'];
  const script=files[root+'common/scripted_guis/ct_market.txt'];
  const effects=files[root+'common/scripted_effects/ct_market.txt'];
  for (const text of [gui,gfx,script,effects]) {
    assert.equal(text.match(/\{/g).length,text.match(/\}/g).length);
    assert(!/(^|[^\r])\n/.test(text));
  }
  for(const [,texture] of gfx.matchAll(/textureFile = "([^"]+)"/g)) {
    const png=files[root+texture];
    assert.equal(png[24],8);
    assert.equal(png[25],6);
  }
  for(const [,name] of gui.matchAll(/(?:spriteType|quadTextureSprite) = "([^"]+)"/g))
    assert(gfx.includes('name = "'+name+'"'));
  for(const [,name] of gui.matchAll(/buttonType = \{\s+name = "([^"]+)"/g))
    assert(script.includes(name+'_click = {'));
  for(const [,name] of script.matchAll(/window_name = "([^"]+)"/g)) {
    assert(gui.includes('name = "'+name+'"'));
    assert(effects.includes('clr_country_flag = '+name));
  }
  assert.match(script,/cwic_stock_open_finance_screen = yes\s+cwic_stock_click_history = yes/);
  assert.match(script,/cwic_stock_open_finance_screen = yes\s+cwic_stock_click_portfolio = yes/);
  assert.equal((script.match(/_click_enabled/g)||[]).length,3);
  assert.equal(files['market.ct'],raw);
});
test('museum can be exported without market dependencies',()=>{
  const src=fs.readFileSync('examples/museum.ct','utf8');
  const files=E.cwic(L.compile(src),src);
  assert.doesNotMatch(Object.values(files).filter(f=>typeof f==='string').join(''),/cwic_stock/);
});
test('no sprite collision if a card has a button-like suffix',()=>{
  const s=tiny('GO TO home_b0\nCARD home_b0');
  const files=E.cwic(s,'');
  assert.equal(Object.keys(files).filter(k=>k.endsWith('.png')).length,5);
});
test('binary export is deterministic and complete',()=>{
  const files=E.frames(market,raw);
  const data=JSON.parse(files['timeline.json']);
  for (const c of data.cards) for (const {file} of c.frames)
    assert.deepEqual([...files[file].slice(0,8)],[137,80,78,71,13,10,26,10]);
  assert.deepEqual(B.zip(files),B.zip(E.frames(market,raw)));
});
test('missing downstream target gives a source error, not a compiler exception',()=>{
  assert.throws(()=>tiny('GO TO later\nCARD later\nGO TO missing'),e=>e instanceof L.Diagnostic && e.line===5);
});
test('debug events only start and stop the stack when manually triggered',()=>{
  const data=E.cwic(market,raw)['Cold War Iron Curtain/events/ct_market_debug.txt'];
  assert.equal((data.match(/is_triggered_only = yes/g)||[]).length,2);
  assert.match(data,/id = ct_market_debug\.1[\s\S]*ct_market_start = yes/);
  assert.match(data,/id = ct_market_debug\.2[\s\S]*ct_market_stop = yes/);
});
