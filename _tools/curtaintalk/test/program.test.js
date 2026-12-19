'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),{execFileSync}=require('node:child_process');
const L=require('../src/language'),VM=require('../src/runtime'),R=require('../src/raster');
const E=require('../src/export'),M=require('../src/motion'),T=require('../src/targets'),Edit=require('../src/editing');
const read=name=>fs.readFileSync('examples/'+name+'.ct','utf8');
const parse=name=>L.compile(read(name));
const run=source=>VM.create(L.compile(source)).start().finish();
const go=(v,...keys)=>{for(const k of keys)v.click(k).finish();return v.inspect();};
const script=body=>'STACK s\nCARD root\nON ENTER\n'+body+'\nEND ENTER\nEND CARD';
const error=(body,re)=>assert.throws(()=>run(script(body)),re);

test('all examples compile, execute, draw and round trip through JSON',()=>{
  for(const path of fs.readdirSync('examples').filter(p=>p.endsWith('.ct'))){
    const s=parse(path.slice(0,-3));
    assert.equal(s.version,/^(market|desk|museum|effects|blank|wbboot1|wbboot2)\.ct$/.test(path)?1:2,path);
    const vm=VM.create(JSON.parse(JSON.stringify(s))).start().finish();
    assert.equal(vm.picture().pixels.length,s.width*s.height);
  }
});
test('a named field wraps to its bounds and a hotspot can toggle it',()=>{
  const s=L.compile('STACK s\nCARD a\nFIELD f 5 5 30 16\nSET f "hello world"\nHOTSPOT h 20 70 10 10\nON CLICK h\nHIDE FIELD f\nEND CLICK');
  const vm=VM.create(s).start();
  assert.deepEqual(vm.view().ops.map(o=>o.text),['hello','world']);
  assert.ok(vm.picture().pixels.some(Boolean));
  vm.click('h');assert.ok(!vm.picture().pixels.some(Boolean));
  assert.throws(()=>T.lower(s,'cwic'),/invisible hit area/);
});
test('field and button updates report overflow at the write site',()=>{
  for(const [decl,put] of [['FIELD a 0 0 10 8','FIELD'],['BUTTON a 20 20 12 15 "X"','BUTTON']])
    assert.throws(()=>run('STACK s\nCARD c\n'+decl+'\nON ENTER\nPUT "Too long" INTO '+put+' a\nEND ENTER'),e=>e.line===5&&e instanceof L.Diagnostic);
});
test('typed expressions, short circuiting, lexical scope and both loop forms',()=>{
  const source='STACK a\nGLOBAL total = 0\nFUNCTION half(n)\nRETURN n / 2\nEND FUNCTION\nCARD c\nON ENTER\n'+
    'LOCAL size = 4\nREPEAT WITH i = 1 TO size\nIF i = 2 THEN\nNEXT REPEAT\nEND IF\nPUT total + i INTO total\nEND REPEAT\n'+
    'REPEAT 10 TIMES\nPUT total + half(-7) INTO total\nEXIT REPEAT\nEND REPEAT\n'+
    'IF (2 + 3 * 4 = 14 AND NOT NO) OR (1 / 0 = 1) THEN\nPUT total MOD 4 INTO total\nEND IF\nEND ENTER';
  assert.equal(run(source).inspect().globals.total,1);
  assert.equal(run(read('functions')).click('calculate').inspect().fields.result,'75%');
});
test('variables persist per card, event order is stable and restart is fresh',()=>{
  const src=['STACK a','GLOBAL log = ""','ON START','PUT "S" INTO log','END START','ON CLOSE','PUT log & "C" INTO log','END CLOSE',
    'CARD first','CARDVAR count = 0','ON ENTER','PUT count + 1 INTO count','PUT log & count INTO log','END ENTER',
    'ON LEAVE','PUT log & "L" INTO log','END LEAVE','BUTTON away 2 2 50 20 "Away" GO TO second','BUTTON exit 2 32 50 20 "Exit" CLOSE',
    'CARD second','BUTTON back 2 2 50 20 "Back" GO TO first'].join('\n');
  const v=run(src);
  assert.equal(go(v,'away','back','exit').globals.log,'S1L2LC');
  assert.throws(()=>v.click('exit'),/inactive/);
  assert.equal(v.start().inspect().globals.log,'S1');
});
test('waits suspend local frames, clicks do not reenter and stop cancels host requests',()=>{
  const v=run('STACK s\nCARD a\nBUTTON b 5 6 80 20 "Go"\nON CLICK b\nLOCAL x = 4\nWAIT 100\nOPEN quotes\nEND CLICK');
  v.click('b').advance(99);
  assert.equal(v.inspect().locals[0].locals.x,4);
  assert.throws(()=>v.click('b'),/inactive/);
  v.stop();v.advance(500);assert.equal(v.inspect().action,null);
  v.start().click('b').advance(100);
  assert.equal(v.inspect().action.target,'quotes');
  v.advance(500);
  assert.equal(v.inspect().trace.filter(t=>t.event==='open quotes').length,1);
});
test('shared field geometry and per-card text stay independent',()=>{
  const source=read('background').replace('FIELD headline 24','FIELD headline 20');
  const v=run(source);
  assert.equal(v.view().objects[0].x,20);assert.equal(v.inspect().fields.headline,'First edition');
  assert.equal(go(v,'next').fields.headline,'Evening edition');
  assert.equal(v.view().objects[0].x,20);
});
test('diagnostics cover bad expressions, contracts, duplicate objects and control flow',()=>{
  error('PUT 1 INTO typo',/Unknown variable/);
  error('IF YES THEN\nWAIT 2',/Expected IF/);
  error('LOCAL z = 1 / 0',/Division by zero/);
  error('LOCAL z = 2147483647 + 1',/overflow/);
  error('LOCAL z = "3" + 2',/Incompatible/);
  error('MOVE BUTTON missing TO 4 4',/Unknown button/);
  error('GO TO missing',/Unknown card/);
  error('CALL missing()',/Unknown command/);
  error('REPEAT 10001 TIMES\nEND REPEAT',/10000/);
  error('REPEAT 6000 TIMES\nLOCAL n = 1\nEND REPEAT',/instructions/);
  error('GO TO root',/Automatic navigation/);
  for(const [part,re] of [
    ['FUNCTION a()\nWAIT 5\nRETURN 1\nEND FUNCTION\nCARD c',/only change local/],
    ['FUNCTION a()\nIF YES THEN\nRETURN 1\nEND IF\nEND FUNCTION\nCARD c',/every path/],
    ['COMMAND r()\nCALL r()\nEND COMMAND\nCARD c\nON ENTER\nCALL r()\nEND ENTER',/depth/],
    ['COMMAND r(a)\nEND COMMAND\nCARD c\nON ENTER\nCALL r()\nEND ENTER',/expects 1/],
    ['CARD c\nFIELD f 0 0 30 20\nFIELD f 30 0 30 20',/Duplicate object/],
    ['CARD c\nBUTTON b 2 2 50 20 "Go" CLOSE\nON CLICK b\nEND CLICK',/inline action/]
  ])assert.throws(()=>run('STACK s\n'+part),re);
});
test('source conversion keeps legacy comments, CRLF, BOM, visual effects and old links',()=>{
  const src='\uFEFFSTACK demo\r\nCARD home\r\n VISUAL dissolve 200 4 # effect\r\n BUTTON 2 2 80 20 "A # B" GO TO other  # keep\r\nCARD other\r\n TEXT 0 0 1 paper "B"\r\n';
  const sel={source:src,line:4,card:'home'};
  const change=Edit.add(src,sel);
  assert.ok(change.source.startsWith('\uFEFFSTACK demo\r\n'));
  assert.match(change.source,/"A # B"  # keep\r\n/);
  assert.match(change.source,/VISUAL dissolve 200 4\r\n    GO TO other/);
  assert.equal(go(run(change.source),'button_1').card,'other');
  assert.throws(()=>Edit.add(src+' ',sel),/changed/);
});
test('editing one inherited control preserves the original action on every card',()=>{
  const src=read('encyclopedia'),s=L.compile(src);
  const c=s.cards.find(c=>c.name==='factions'),o=c.objects.find(o=>o.name==='index');
  const result=Edit.add(src,{source:src,line:o.line,card:c.name});
  assert.equal((result.source.match(/ON CLICK index/g)||[]).length,12);
  assert.equal(go(run(result.source),'treaties','index','markets','index').card,'index');
});
test('museum unlocks after two different visits in either order and never double counts',()=>{
  for(const pair of [['windows','quadra'],['quadra','windows']]){
    const v=run(read('computer_museum'));
    go(v,pair[0],'catalog',pair[0],'catalog');
    assert.equal(v.inspect().globals.discoveries,1);
    assert.throws(()=>v.click('special'),/Unavailable/);
    assert.equal(go(v,pair[1],'catalog','special').card,'collection');
    assert.equal(v.inspect().globals.discoveries,2);
    assert.equal(v.start().finish().inspect().globals.discoveries,0);
  }
});
test('calculator handles signed results, clear, range and zero division',()=>{
  const v=run(read('calculator'));
  assert.equal(go(v,'n9','subtract','n1','n1','equals').fields.display,'-2');
  assert.equal(go(v,'clear','n1','n2','multiply','n4','equals').fields.display,'48');
  assert.equal(go(v,'divide','n0','equals').fields.display,'Divide by zero');
  assert.equal(go(v,'n9','n9','n9','n9','multiply','n9','n9','equals').fields.display,'Range error');
});
test('the CLI replays the encyclopedia and emits only JSON on stdout',()=>{
  const json=execFileSync(process.execPath,['cli.js','run','examples/encyclopedia.ct','--json','--trace','--click','factions','--click','related','--click','index','--click','resume']);
  const r=JSON.parse(json);
  assert.equal(r.card,'treaties');assert.equal(r.time,8420);
  assert.equal(r.trace.filter(t=>t.event==='press resume').length,1);
});
test('all article links and automatic bookmarks match the exported finite states',()=>{
  const s=parse('encyclopedia'),out=T.lower(s,'cwic');
  assert.equal(out.stateCount,25);
  const find=name=>out.cards.find(c=>c.name===name);
  const click=(card,key)=>find(card.buttons.find(b=>b.key===key).action.target);
  for(const first of out.cards[0].buttons.filter(b=>b.key!=='quit')){
    const vm=VM.create(s).start().finish(),page=click(out.cards[0],first.key);
    go(vm,first.key);
    assert.deepEqual(vm.picture().pixels,R.render(out,page).pixels);
    const index=click(page,'index');
    assert.equal(click(index,'resume'),page);
    for(const dest of ['next','related']){
      const fresh=VM.create(s).start().finish();
      go(fresh,first.key,dest);
      assert.deepEqual(fresh.picture().pixels,R.render(out,click(page,dest)).pixels);
    }
  }
});
test('motion preserves every opening frame and refuses an unbounded counter',()=>{
  const s=parse('encyclopedia'),out=T.lower(s,'motion'),route=M.compile(out).routes[0];
  for(const t of M.cues(route.path).flatMap(t=>t?[t-1,t]:[0])){
    const v=VM.create(s).start().advance(t);
    assert.deepEqual(M.sample(out,route,t).pixels,v.picture().pixels,'frame '+t);
  }
  for(const target of ['frames','cwic','motion']){
    assert.throws(()=>T.lower(parse('counter'),target),/32 interactive states/);
  }
  assert.ok(Object.hasOwn(E.frames(s,read('encyclopedia')),'timeline.json'));
  assert.ok(Object.hasOwn(M.cwic(s,read('encyclopedia')),'motion.json'));
});
