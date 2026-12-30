'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const P=require('../factbook/publication'),{compile}=require('../factbook/compile'),p=compile();
const {byId,search}=P.index(p);
const layout=require('../factbook/layout.json');
const records=require('../factbook/records.json');
test('Publication has a route to every permanent dossier, report and guide',()=>{
  assert.equal(records.countries.length,476);
  assert.equal(records.museum.length,243);
  assert.equal(p.articles.length,773);
  assert.deepEqual(P.validate(p).unreferenced,[]);
  for(const r of records.countries){
    const a=byId.get('country.'+r.tag);
    assert.equal(a.tag,r.tag);assert.ok(a.scenario.includes('1949')&&a.scenario.includes('1980'));
    const links=Object.values(layout[a.id]).flat().map(([,,id])=>id);
    assert.ok(links.includes('live.'+r.tag));
    assert.ok(links.some(t=>t.startsWith('atlas.')));
    assert.ok(a.flagSource);
  }
  for(const a of records.museum)assert.ok(a.year&&a.image&&layout['photo.'+a.id],a.id);
  assert.equal(p.articles.filter(a=>a.legacy).length,12);
  assert.ok(search('USA','Countries').some(a=>a.id==='country.USA'));
  assert.ok(search('Korea','History').length);
});
test('The guided tour, map years and two-part movies resolve to articles',()=>{
  assert.equal(p.tour.length,12);
  assert.equal(byId.get(p.tour[0]).year,1949);assert.equal(byId.get(p.tour.at(-1)).year,1991);
  assert.deepEqual(Object.keys(p.atlas),['1949','1960','1975','1980','1989','1991']);
  for(const [year,map] of Object.entries(p.atlas)){
    assert.ok(map.date.startsWith(year)&&layout['atlas.'+year]);
    for(const [name,cap,t] of map.areas)if(t)assert.ok(byId.has('country.'+t),name);
  }
  for(const m of p.media){
    assert.equal(m.captions.length,2);assert.ok(m.source&&m.credit&&m.sha256.length===64);
    for(const n of ['film.','audio.'])assert.ok(layout[n+m.id]);
    for(let i=1;i<=2;i++){
      const b=fs.readFileSync('../../Cold War Iron Curtain/sound/cwic_factbook/'+m.id+i+'.wav');
      assert.equal(b.toString('ascii',0,4),'RIFF');
      assert.equal(b.readUInt32LE(24),44100);assert.equal(b.readUInt16LE(20),2);
    }
  }
});
test('Separate histories restore offsets and survive a switch and round trip',()=>{
  const vm=P.session(p);
  assert.equal(vm.boot(),true);assert.equal(vm.boot(),false);
  vm.open(p.tour[0],'main');vm.state.main.offset=35;
  vm.open('country.USA');vm.state.compare.offset=17;vm.open('history.cuba');
  vm.history('compare','back');assert.equal(vm.state.compare.offset,17);
  assert.equal(vm.boot('mac9'),true);assert.equal(vm.boot('mac9',true),true);
  vm.swap();const restored=P.session(p,JSON.parse(JSON.stringify(vm.state)));
  assert.equal(restored.state.compare.offset,35);restored.replace();
  assert.equal(restored.state.main.id,p.tour[0]);assert.equal(restored.state.compare.id,null);
  restored.history('main','back');assert.equal(restored.state.main.id,'country.USA');
  restored.history('main','next');assert.equal(restored.state.main.offset,35);
  assert.equal(restored.boot('win95'),false);
});
test('Malformed references and unsupported visual effects fail during publication',()=>{
  const ct=fs.readFileSync('factbook/world.ct','utf8');
  assert.throws(()=>compile(ct+'\nTEXT [[country.zzz|Here]]'),/Unknown link/);
  assert.throws(()=>compile(ct+'\nTEXT [[oops'),/Bad link/);
  assert.throws(()=>compile(ct+'\nPLAY gone'),/Missing movie/);
  assert.throws(()=>compile(ct+'\nVISUAL home spin 30'),/transition/);
});
test('Offline bundle, native destinations and build receipt match the publication',()=>require('../factbook/verify').check());
