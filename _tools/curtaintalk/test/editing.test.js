'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {join}=require('node:path');
const L=require('../src/language'),S=require('../src/editing');
const read=file=>fs.readFileSync(join(__dirname,'..',file),'utf8').replace(/\r\n?/g,'\n');
// The commented example in the design guide is the pinned fixture for this edit.
const room=read('DESIGN.md').match(/```ct\n([\s\S]*?)```/)[1];
const follow='"Follow the link" GO TO quadra  # keep this comment';
const pick=(source,card,label)=>{
  const o=S.objects(L.compile(source).cards.find(c=>c.name===card)).find(o=>(o.text||o.name)===label);
  assert.ok(o,label);
  return {source,card,line:o.line};
};
test('a retargeted link changes its destination token and nothing else',()=>{
  assert.equal(room.match(/GO TO quadra/g).length,2);
  for(const eol of ['\n','\r\n','\r'])for(const bom of ['','\uFEFF']){
    const source=bom+room.replace(/\n/g,eol);
    const sel=pick(source,'hypercard','Follow the link');
    const at=S.link(source,sel);
    assert.equal(at.target,'quadra');assert.equal(source.slice(at.start,at.end),'quadra');
    const next=S.retarget(source,sel,'windows');
    assert.equal(next.source,source.replace(follow,follow.replace('quadra','windows')));
    assert.deepEqual([next.card,next.line],['hypercard',sel.line]);
    assert.equal(S.retarget(next.source,{...next},'quadra').source,source);
  }
});
test('quotes, hash signs, case and tight comments survive a retarget',()=>{
  const source='STACK a\nCARD one\n\tButton 5 5 200 20 "Say \\"GO TO two\\" #1 \\\\"   go  To\tTWO# two\nCARD two\nCARD three\n  BUTTON 5 5 60 20 "two" GO TO two\n';
  const sel={source,card:'one',line:3};
  assert.equal(S.retarget(source,sel,'three').source,source.replace('TWO# two','three# two'));
  assert.equal(S.retarget(source,sel,'two'),null,'the same card in another case is no change');
});
test('links in programmable stacks name every card that shares them',()=>{
  const source='STACK a\nBACKGROUND page\n  BUTTON home 5 5 60 20 "Home" GO TO one\n  HOTSPOT corner 90 5 20 20 GO TO two\nEND BACKGROUND\n'
    +'CARD one USE page\nEND CARD\nCARD two USE page\n  FIELD note 5 40 90 10\n  BUTTON run 5 60 60 20 "Run"\n  BUTTON off 5 90 60 20 "Off" CLOSE\n'
    +'  BUTTON buy 5 120 60 20 "Buy" OPEN quotes\n  BUTTON idle 5 150 60 20 "Idle"\n  ON CLICK run\n    GO TO one\n  END CLICK\nEND CARD\n';
  const at=S.link(source,pick(source,'two','Home'));
  assert.deepEqual([at.type,at.target,at.cards],['go','one',['one','two']]);
  assert.equal(S.retarget(source,pick(source,'one','corner'),'one').source,source.replace('GO TO two','GO TO one'));
  for(const [label,type] of [['Run','script'],['Off','close'],['Buy','open'],['Idle','none'],['note','none']]){
    const sel=pick(source,'two',label);
    assert.equal(S.link(source,sel).type,type);
    assert.throws(()=>S.retarget(source,sel,'one'),/GO TO link/);
  }
});
test('stale selections, unknown cards and broken source are refused',()=>{
  const sel=pick(room,'hypercard','Follow the link');
  assert.throws(()=>S.retarget('# moved\n'+room,sel,'windows'),/Source changed/);
  assert.throws(()=>S.retarget(room,sel,'nowhere'),/Choose a card/);
  assert.throws(()=>S.retarget(room,{...sel,line:sel.line+1,card:'catalog'},'windows'),/Select an object/);
  const broken=room+'\nBOGUS';
  assert.throws(()=>S.retarget(broken,{...sel,source:broken},'windows'),/Unknown command/);
});
test('every inline link in the bundled stacks can be pointed elsewhere and back',()=>{
  let count=0;
  for(const file of fs.readdirSync(join(__dirname,'../examples')).filter(f=>f.endsWith('.ct'))){
    const source=read('examples/'+file),stack=L.compile(source);
    for(const c of stack.cards)for(const o of S.objects(c)){
      const sel={source,card:c.name,line:o.line},at=S.link(source,sel);
      const other=stack.cards.find(d=>d.name!==at.target);
      if(at.type!=='go'||!other)continue;
      const next=S.retarget(source,sel,other.name);
      assert.equal(S.link(next.source,next).target,other.name,file);
      const back=S.retarget(next.source,next,at.target).source;
      assert.equal(back.toLowerCase(),source.toLowerCase(),file);
      count++;
    }
  }
  assert(count>50);
});
