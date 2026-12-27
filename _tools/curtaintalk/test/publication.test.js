'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const P=require('../src/publication'),N=require('../src/native'),Publisher=require('../src/publisher');
const room=fs.readFileSync(path.join(__dirname,'../examples/room/computer_room.ct'),'utf8');
const empty='PUBLICATION demo "Test"\nARTICLE a "Home"\nTEXT note 24 84 580 60 "Hello"\nEND ARTICLE\n';
test('tour visits four machines and unlocks a persistent special collection',()=>{
  const doc=P.compile(room),s=P.session(doc);
  assert.equal(s.go('collection'),false);
  s.start('desk');s.next();s.mark();s.next();s.back();assert.equal(s.page.id,'quadra');
  s.forward();assert.equal(s.page.id,'studio');
  s.next();s.next();s.next();assert.equal(s.page.id,'collection');
  const r=P.session(doc,s.save());assert.ok(r.bookmarks.has('quadra'));assert.equal(r.page.id,'collection');
  assert.equal(doc.cast.get('signal').chapters[1].ms,3000);
});
test('unrelated source remains byte identical through visual edits',()=>{
  for(const eol of ['\r\n','\n']){
    const src=empty.replace('84','84  ').replace('"Hello"','"Hello"   # caption').replace(/\n/g,eol);
    const changed=P.patch(src,src,3,{2:32,6:'She said "hello".'});
    assert.equal(changed,src.replace('24','32').replace('"Hello"',JSON.stringify('She said "hello".')));
    assert.equal(P.compile(changed).articles[0].objects[0].value,'She said "hello".');
    assert.throws(()=>P.patch(src,changed,3,{2:41}),/changed/);
  }
});
test('inline links wrap into bounded clickable runs',()=>{
  const parts=P.wrap({value:'Read [[mac|the long article]]',x:10,y:80,w:120}).filter(r=>r.to);
  assert.deepEqual(parts.map(r=>r.y),[80,102,124]);assert.ok(parts.every(r=>r.x+r.text.length*12<=130));
});
test('validate links, escapes, coordinates and automatic cycles',()=>{
  for(const [src,re] of [[empty.replace('Hello','[[bad|missing]]'),/Missing article/],
    [empty+'PHOTO invalid "../file" "src" "own"',/relative/],
    [empty.replace('84','480'),/content area/],
    [empty.replace('END ARTICLE','AT 200 GO a\nEND ARTICLE'),/cycle/],
    [empty.replace('END ARTICLE','PLACE film 40 150 100 70 nonexistent\nEND ARTICLE'),/Missing media/],
    [empty.replace('Hello','[[oops'),/link syntax/]])assert.throws(()=>P.compile(src),re);
});
test('indexed 2,000-page catalog retains bookmarks and numeric IDs after sorting',()=>{
  const pages=Array.from({length:2000},(_,i)=>'ARTICLE art_'+i+' "Entry '+i+'"\nTEXT "Read [[art_'+((i+1)%2000)+'|next]]"\nEND ARTICLE');
  const make=()=>P.compile('PUBLICATION atlas "Atlas"\n'+pages.join('\n'));
  const a=make(),s=P.session(a);s.go('art_1765');s.mark();
  const first=N.preflight(a);
  pages.reverse();const b=make(),second=N.preflight(b);
  assert.equal(a.articles.length,2000);assert.deepEqual(first.numbers,second.numbers);
  assert.deepEqual(first.errors,[]);assert.ok(P.session(b,s.save()).bookmarks.has('art_1765'));
});
test('native export rejects unsupported behavior and keeps diagnostic events optional',()=>{
  const doc=P.compile(empty),a=N.build(doc,'.'),b=N.build(doc,'.',true);
  assert.deepEqual(N.build(doc,'.').files,a.files);
  assert.ok(!Object.keys(a.files).some(f=>f.includes('/events/')));
  assert.ok(Object.keys(b.files).some(f=>f.endsWith('_debug.txt')));
  assert.throws(()=>N.build(P.compile(empty.replace('END ARTICLE','AT 50 HIDE note\nEND ARTICLE')),'.'),/cannot schedule/);
  assert.throws(()=>N.build(P.compile(empty.replace('END ARTICLE','RECEIPT arbitrary\nEND ARTICLE')),'.'),/unsupported receipt/);
});
test('HTML embeds all runtime code and escapes script delimiters',()=>{
  const page=Publisher.publish(empty.replace('Hello','</script>'),'.','offline');
  assert.ok(!page.includes('"</script>'));assert.ok(!page.includes('script src='));
  assert.equal(Publisher.publish(empty,'.','project')[0],80);
});
test('permanent museum output cannot redispatch news or grant rewards',()=>{
  const pathTo=f=>path.join(__dirname,'../../../Cold War Iron Curtain/common',f,'hcp_computer_room.txt');
  const data=['scripted_guis','scripted_effects'].map(n=>fs.readFileSync(pathTo(n),'utf8')).join('\n');
  assert.doesNotMatch(data,/news_event\s*=|country_event\s*=|add_political_power|add_tech_bonus|add_building_construction|add_ideas|set_country_flag\s*=\s*cwic_museum/);
  for(const p of P.compile(room).articles)if(p.receipt)assert.ok(data.includes('has_country_flag = '+p.receipt));
});
test('ship-room --check verifies shipped museum assets by decoded pixels and text bytes',()=>{
  const {execFileSync}=require('node:child_process');
  const out=execFileSync(process.execPath,['tools/ship-room.js','--check'],{encoding:'utf8'});
  assert.match(out,/^Verified \d+ files/);
});
