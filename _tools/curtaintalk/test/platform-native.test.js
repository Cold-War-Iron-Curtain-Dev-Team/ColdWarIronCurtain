'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {build}=require('../platform/native');
const scenario=require('../platform/native-qa');
const {actions,output}=build({debug:true});
const gui=output['common/scripted_guis/hc_platform.txt'];
const fx=output['common/scripted_effects/hc_platform.txt'];
test('Factbook page changes cannot overwrite calculator entry or editor key',()=>{
  const paint=fx.slice(fx.indexOf('hc_paint = {'),fx.indexOf('hc_book_open = {'));
  const written=new Set([...paint.matchAll(/set_variable = \{ hc_(\w+) =/g)].map(m=>m[1]));
  for(const key of written)assert.ok(key==='booksheet'||key==='bookframe'||key.startsWith('hits_'),key);
  for(const kind of ['entry','key']){
    assert.ok(written.has('hits_'+kind));
    assert.ok(gui.includes('check_variable = { hc_hits_'+kind+' > 0 }'));
  }
});
test('Every generated click guard and action is present in the native GUI',()=>{
  for(const [win,items] of Object.entries(actions)){
    assert.ok(items.length);
    for(const {k,effect,when} of items){
      assert.ok(gui.includes(k+'_click = {'),win+'.'+k);
      assert.ok(gui.includes(effect),win+'.'+k);
      if(when)assert.ok(gui.includes(k+'_visible = { '+when+' }'),win+'.'+k);
    }
  }
});
test('Resolve all platform effects, window sprites, dynamic page sheets and film cues',()=>{
  const mod=path.resolve(__dirname,'../../../Cold War Iron Curtain');
  const common=fs.readFileSync(path.join(mod,'interface/CWIC_Factbook.gfx'),'utf8')+output['interface/hc_platform.gfx'];
  const sprites=new Set(Array.from(common.matchAll(/name\s*=\s*"(GFX_\w+)"/g),m=>m[1]));
  const sound=fs.readFileSync(path.join(mod,'sound/cwic_factbook.asset'),'utf8');
  const ui=output['interface/hc_platform.gui']+output['common/scripted_localisation/hc_platform.txt'];
  for(const [name] of ui.matchAll(/GFX_\w+/g))assert.ok(sprites.has(name),name);
  for(const [,name] of fx.matchAll(/scoped_sound_effect = (\w+)/g))assert.ok(sound.includes(name),name);
  const known=new Set(Array.from(fx.matchAll(/^(hc_\w+) = \{/gm),m=>m[1]));
  for(const [,name] of (fx+gui).matchAll(/\b(hc_\w+) = yes\b/g))assert.ok(known.has(name),name);
});
test('Fresh and reload runs use separate actions and check persisted state before modifications',()=>{
  const fresh=scenario(actions),reload=scenario(actions,true);
  assert.match(fresh,/HCQA\|PASS\|seven_windows/);
  assert.match(fresh,/HCQA\|PASS\|atomic_full/);
  assert.match(reload,/HCQA\|PASS\|restored/);
  assert.ok(reload.indexOf('HCQA|PASS|restored')<reload.indexOf('clr_country_flag = hc_book'));
  assert.doesNotMatch(reload,/set_variable = \{ hc_os = 4 \}/);
  assert.ok(!fresh.includes('undefined')&&!reload.includes('undefined'));
  assert.ok(!fx.includes('undefined')&&!gui.includes('undefined'));
});
test('Every native drive operation has a selectable route',()=>{
  for(const op of ['New','Folder','Up','Rename','Move','Copy','Delete','Paste'])assert.ok(actions.drive.some(b=>b.text===op));
  for(const id of ['x','c'])for(const op of ['mount','park'])assert.ok(fx.includes('hc_'+op+'_'+id+' = {'));
  assert.match(fx,/hc_need > hc_space/);
  assert.match(fx,/hc_target8/);
  assert.equal(actions.drive.filter(x=>x.text==='Open').length,8);
});
