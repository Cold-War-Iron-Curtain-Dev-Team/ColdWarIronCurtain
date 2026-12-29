'use strict';
// Run the actual embedded scripts under a minimal DOM adapter. This is a logic
// check, not a substitute for browser layout and download tests.
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const html=fs.readFileSync('HyperCurtain.html','utf8');

function start(example='market') {
  class Element {
    constructor(){
      this.children=[]; this.style={};this.dataset={};this.attrs={};this.listeners={};
      this.value='';this.scrollLeft=0;this.scrollTop=0;this.hidden=false;
      this.clientWidth=680;this.clientHeight=490;this.nodes={};
    }
    getContext(){return {putImageData:img=>{this.image=img;}};}
    setSelectionRange(i){this.selectionStart=i;}
    setAttribute(k,v){this.attrs[k]=v;}
    append(node){this.children.push(node);}
    replaceChildren(){this.children=[];}
    querySelector(name){return this.nodes[name]??=new Element();}
    addEventListener(name,cb){this.listeners[name]=cb;}
    focus(){}
    click(){this.onclick?.();}
    remove(){}
    closest(){return this;}
  }
  const elements=Object.fromEntries(Array.from(html.matchAll(/ id="([^"]+)"/g),m=>[m[1],new Element()]));
  const document=new Element();
  document.body=new Element();
  document.getElementById=id=>{assert.ok(elements[id],'Missing '+id);return elements[id];};
  document.createElement=()=>new Element();
  const callbacks=new Map();
  let seq=0,clock=0;
  const saved=[];
  const ctx=vm.createContext({document,window:new Element(),getComputedStyle:()=>({padding:'20px'}),
    ResizeObserver:class{observe(){}},ImageData:class{constructor(data,w,h){assert.equal(data.length,w*h*4);this.data=data;}},
    requestAnimationFrame:f=>{callbacks.set(++seq,f);return seq;},cancelAnimationFrame:i=>callbacks.delete(i),
    setTimeout:(f,ms)=>setTimeout(f,ms).unref(),clearTimeout,performance:{now:()=>clock},TextEncoder,TextDecoder,Blob,confirm:()=>true,
    URL:{createObjectURL(blob){saved.push(blob);return 'blob:studio';},revokeObjectURL(){}}});
  for(const [,js] of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) vm.runInContext(js,ctx);
  function advance(ms){
    clock+=ms;
    for (const [id,cb] of [...callbacks]) {callbacks.delete(id);cb(clock);}
  }
  if(example!=='encyclopedia'){
    elements.file.dataset.example=example;
    document.listeners.click({target:elements.file});
    delete elements.file.dataset.example;
  }
  // Open a file through the picker, and press an overlay control by its label.
  const open=text=>{elements.picker.files=[new Blob([text])];return elements.picker.onchange();};
  const labels=()=>elements.actions.children.map(b=>b.attrs['aria-label']);
  const press=label=>{
    const b=elements.actions.children.find(b=>b.attrs['aria-label']===label);
    assert.ok(b,label+' is not among '+labels().join(' | '));
    b.click();
  };
  return {el:elements,advance,document,open,labels,press,saved};
}
test('bundled studio runs, pauses, resumes, navigates, and previews a handoff',()=>{
  const {el,advance}=start();
  assert.equal(el.feedback.textContent,'Compiled');
  assert.equal(el.strip.children.length,3);
  assert.equal(el.cardInfo.textContent,'desk · interactive');
  assert(el.screen.image.data.some(x=>x===255));
  el.play.click();advance(600);
  assert.equal(el.cardInfo.textContent,'boot · timed');
  el.play.click();advance(800);
  assert.equal(el.clock.textContent,'0.60 / 2.50 s');
  el.play.click();advance(1900);
  assert.equal(el.actions.children.length,3);
  el.actions.children[2].click();advance(240);
  assert.equal(el.cardInfo.textContent,'archive · interactive');
  el.actions.children[1].click();
  assert.equal(el.handoff.hidden,false);
  assert.match(el.effect.textContent,/cwic_stock_click_history/);
  el.return.click();assert.equal(el.handoff.hidden,true);
  el.actions.children[0].click();advance(350);
  assert.equal(el.cardInfo.textContent,'desk · interactive');
});
test('first launch opens the encyclopedia, remembers a link and resets on restart',()=>{
  const {el,advance}=start('encyclopedia');
  const click=label=>{
    const b=el.actions.children.find(b=>b.attrs['aria-label']===label);
    assert.ok(b,label);
    b.click();
  };
  assert.equal(el.filename.textContent,'encyclopedia.ct');
  assert.equal(el.cardInfo.textContent,'index · interactive');
  click('Factions');click('See: Treaties');click('< Index');click('Resume: Treaties');
  assert.equal(el.cardInfo.textContent,'treaties · interactive');
  el.restart.click();advance(200);el.play.click();advance(1000);
  assert.equal(el.clock.textContent,'0.20 s');
  el.play.click();advance(8220);
  assert.equal(el.cardInfo.textContent,'index · interactive');
  assert.equal(el.actions.children.length,13);
});
test('script selection and handler conversion support undo, redo and stale source',()=>{
  const {el}=start('encyclopedia');
  const original=el.code.value;
  el.scriptMode.click();
  el.actions.children[0].click();
  assert.equal(el.addHandler.disabled,false);
  el.addHandler.click();
  assert.match(el.code.value,/ON CLICK starts/);
  assert.equal(el.cardInfo.textContent,'index · interactive');
  const converted=el.code.value;
  el.undoEdit.click();assert.equal(el.code.value,original);
  el.redoEdit.click();assert.equal(el.code.value,converted);
  el.browse.click();el.actions.children[0].click();
  assert.equal(el.cardInfo.textContent,'starts · interactive');
  const preview=el.screen.image;
  el.code.value+='\nON CLICK bad';el.code.oninput();el.restart.click();
  assert.equal(el.screen.image,preview);
  assert.equal(el.stale.hidden,false);
  assert.equal(el.export.disabled,true);
  assert.equal(el.addHandler.disabled,true);
});
test('the studio stop control cancels a pending handler',()=>{
  const {el,advance}=start('blink');
  el.actions.children[0].click();advance(100);
  assert.equal(el.actions.children.length,0);
  el.stopRun.click();
  const picture=el.screen.image;
  advance(3000);
  assert.equal(el.screen.image,picture);
  assert.equal(el.scriptMode.attrs['aria-pressed'],'true');
  el.restart.click();assert.equal(el.actions.children.length,1);
});
// The commented example in the design guide is the pinned fixture for link editing.
const room=fs.readFileSync('DESIGN.md','utf8').replace(/\r\n?/g,'\n').match(/```ct\n([\s\S]*?)```/)[1];
const moved=room.replace('"Follow the link" GO TO quadra','"Follow the link" GO TO windows');
const followed='Edit · Follow the link · goes to quadra';
async function atHypercard(){
  const s=start();
  await s.open(room);
  s.press('HyperCard');s.advance(320);
  assert.equal(s.el.cardInfo.textContent,'hypercard · interactive');
  return s;
}
test('a link is followed in Browse, repointed in Edit and followed again',async()=>{
  const {el,advance,press,labels}=await atHypercard();
  press('Follow the link');advance(320);
  assert.equal(el.cardInfo.textContent,'quadra · interactive');
  press('HyperCard');advance(320);
  const image=el.screen.image.data.slice();
  el.editMode.click();
  assert.deepEqual([el.editMode,el.browse,el.scriptMode].map(b=>b.attrs['aria-pressed']),['true','false','false']);
  assert.equal(el.transport.hidden,true);assert.equal(el.linkBar.hidden,false);
  assert.deepEqual(labels(),[followed,'Edit · Catalog · goes to catalog']);
  // Selecting does not navigate, hand off or start a clock.
  press(followed);advance(1000);
  assert.equal(el.cardInfo.textContent,'hypercard · interactive');assert.equal(el.handoff.hidden,true);
  assert.deepEqual([...el.screen.image.data],[...image]);
  assert.equal(el.actions.children[0].attrs['aria-pressed'],'true');
  assert.equal(el.linkName.textContent,'Follow the link');
  assert.deepEqual(el.linkTo.children.map(o=>o.value),['catalog','hypercard','quadra','windows']);
  assert.equal(el.linkTo.value,'quadra');assert.equal(el.linkApply.disabled,true);
  el.linkTo.value='windows';el.linkTo.onchange();
  assert.equal(el.linkApply.disabled,false);
  el.linkApply.click();
  assert.equal(el.code.value,moved);
  assert.match(el.filename.textContent,/ \*$/);
  assert.equal(el.cardInfo.textContent,'hypercard · interactive');
  assert.equal(el.linkTo.value,'windows','the edited button stays selected');
  el.browse.click();
  assert.equal(el.transport.hidden,false);assert.equal(el.linkBar.hidden,true);
  press('Follow the link');advance(320);
  assert.equal(el.cardInfo.textContent,'windows · interactive');
  press('Catalog');press('Quadra 840AV');
  assert.equal(el.cardInfo.textContent,'quadra · interactive','the catalog link still works');
});
test('a repointed link undoes, redoes, saves and reopens',async()=>{
  const s=await atHypercard(),{el}=s;
  el.editMode.click();s.press(followed);
  el.linkTo.value='windows';el.linkTo.onchange();el.linkApply.click();
  el.strip.children[0].click();
  assert.equal(el.cardInfo.textContent,'catalog · interactive');
  el.undoEdit.click();
  assert.equal(el.code.value,room);
  assert.equal(el.cardInfo.textContent,'hypercard · interactive','undo returns to the edited card');
  assert.equal(el.linkTo.value,'quadra');
  assert.equal(el.undoEdit.disabled,true);
  el.redoEdit.click();assert.equal(el.code.value,moved);
  for(const eol of ['\n','\r\n']){
    const t=start();
    await t.open(room.replace(/\n/g,eol));
    t.el.strip.children[1].click();t.el.editMode.click();t.press(followed);
    t.el.linkTo.value='windows';t.el.linkTo.onchange();t.el.linkApply.click();
    t.el.save.click();
    const text=await t.saved.at(-1).text();
    assert.equal(text,moved.replace(/\n/g,eol));
    const again=start();
    await again.open(text);
    assert.equal(again.el.undoEdit.disabled,true);
    again.press('HyperCard');again.advance(320);again.press('Follow the link');
    assert.equal(again.el.cardInfo.textContent,'windows · interactive');
  }
});
test('cancel, an unchanged link and a stale or broken source leave no edit behind',async()=>{
  const {el,press,labels,document}=await atHypercard();
  el.editMode.click();press(followed);
  el.linkTo.value='windows';el.linkTo.onchange();el.linkCancel.click();
  assert.equal(el.code.value,room);assert.equal(el.undoEdit.disabled,true);
  assert.equal(el.linkTo.hidden,true);assert.equal(el.cardInfo.textContent,'hypercard · interactive');
  press(followed);
  document.listeners.keydown({key:'Escape'});
  assert.equal(el.linkTo.hidden,true,'Escape cancels too');
  press(followed);el.linkApply.click();
  assert.equal(el.code.value,room);assert.equal(el.undoEdit.disabled,true);
  // Lines inserted above the open button close it. Nothing is written until it is picked again.
  const longer=room.replace('CARD catalog','# A new note\n\nCARD catalog');
  el.linkTo.value='windows';el.linkTo.onchange();
  el.code.value=longer;el.code.oninput();
  assert.equal(el.linkApply.hidden,true);
  el.linkApply.click();assert.equal(el.code.value,longer);
  el.editMode.click();press(followed);
  el.linkTo.value='windows';el.linkTo.onchange();el.linkApply.click();
  assert.equal(el.code.value,longer.replace('"Follow the link" GO TO quadra','"Follow the link" GO TO windows'));
  // A broken command keeps the last picture and blocks edits and exports.
  const good=el.code.value,image=el.screen.image;
  el.code.value=good+'\nBOGUS';el.code.oninput();el.editMode.click();
  assert.equal(el.stale.hidden,false);assert.equal(el.screen.image,image);
  assert.equal(el.actions.inert,true);assert.equal(el.export.disabled,true);assert.equal(el.linkApply.hidden,true);
  el.linkApply.click();assert.equal(el.code.value,good+'\nBOGUS');
  el.code.value=good;el.code.oninput();el.editMode.click();
  assert.equal(el.stale.hidden,true);
  assert.equal(labels()[0],'Edit · Follow the link · goes to windows');
});
test('Edit names what it cannot change and settles a timed card without leaving it',()=>{
  const {el,advance,press,labels,document}=start();
  el.editMode.click();
  assert.deepEqual(labels(),['Edit · Quotes · opens Finance / quotes','Edit · Portfolio · opens Finance / portfolio','Edit · Archive > · goes to archive']);
  press('Edit · Quotes · opens Finance / quotes');
  assert.equal(el.handoff.hidden,true);
  assert.equal(el.linkTo.hidden,true);assert.equal(el.linkApply.hidden,true);
  assert.match(el.linkNote.textContent,/opens Finance \/ quotes. Change that in Script/);
  // Edit pressed during the introduction stops on that card, short of its exit.
  el.restart.click();advance(600);
  assert.equal(el.cardInfo.textContent,'boot · timed');
  el.editMode.click();advance(5000);
  assert.match(el.cardInfo.textContent,/^boot · /);
  assert.deepEqual(labels(),[]);
  assert.match(el.linkNote.textContent,/boot goes to desk by itself/);
  el.restart.click();advance(2500);
  assert.equal(el.cardInfo.textContent,'desk · interactive');
  press('Quotes');assert.equal(el.handoff.hidden,false);
  // A publication has its own reader. Edit does not follow the author into it.
  el.editMode.click();
  el.file.dataset.example='reference';
  document.listeners.click({target:el.file});
  assert.equal(el.linkBar.hidden,true);assert.equal(el.transport.hidden,false);assert.equal(el.editMode.disabled,true);
});
test('a shared link in a programmable stack says how many cards it is on',()=>{
  const {el,press,labels}=start('encyclopedia');
  assert(!labels().some(l=>/^Edit/.test(l)));
  el.editMode.click();
  assert(labels().includes('Edit · Select an article above · runs a script'));
  assert(labels().includes('Edit · Quit · closes the stack'));
  el.strip.children[2].click();
  assert.equal(el.cardInfo.textContent,'starts · interactive');
  press('Edit · < Index · goes to index');
  assert.equal(el.linkNote.textContent,'on 12 cards goes to');
  const before=el.code.value;
  el.linkTo.value='factions';el.linkTo.onchange();el.linkApply.click();
  assert.equal(el.code.value.length-before.length,'factions'.length-'index'.length);
  assert.equal(el.cardInfo.textContent,'starts · interactive');
  el.strip.children[4].click();
  assert(labels().includes('Edit · < Index · goes to factions'),'one edit reaches every card');
});
test('invalid builds retain the previous image, disable export and recover',()=>{
  const {el}=start();
  const src=el.code.value, image=el.screen.image;
  el.code.value=src+'\nGO TO missing';el.code.oninput();el.restart.click();
  assert.equal(el.screen.image,image);assert.equal(el.export.disabled,true);
  assert.equal(el.stale.hidden,false);
  el.code.value=src;el.code.oninput();el.restart.click();
  assert.equal(el.export.disabled,false);
  assert.equal(el.stale.hidden,true);
});
test('palette selection updates the source and card selection moves to the right time',()=>{
  const {el}=start();
  el.palette.value='mono';el.palette.onchange();
  assert.match(el.code.value,/PALETTE mono/);
  el.strip.children[0].click();
  assert.equal(el.clock.textContent,'1.80 / 2.15 s');
  el.time.value='400';el.time.oninput();assert.equal(el.clock.textContent,'0.40 / 2.15 s');
});
test('the alternate example starts with a directly usable menu',()=>{
  const {el,document,advance}=start();
  el.file.dataset.example='museum';
  document.listeners.click({target:el.file});
  assert.equal(el.filename.textContent,'museum.ct');
  el.actions.children[0].click();advance(800);
  assert.equal(el.cardInfo.textContent,'room · interactive');
  el.actions.children[1].click();
  assert.equal(el.target.textContent,'Stack closed');
});
test('a visual effect plays between cards and a closing one ends on the host',()=>{
  const {el,document,advance}=start();
  el.file.dataset.example='effects';
  document.listeners.click({target:el.file});
  assert.equal(el.filename.textContent,'effects.ct');
  assert.equal(el.cardInfo.textContent,'home · interactive');
  assert.equal(el.actions.children.length,7);
  const still=el.screen.image.data.slice();
  el.actions.children[2].click();advance(240);
  assert.equal(el.cardInfo.textContent,'home > iris · iris open');
  assert.equal(el.actions.children.length,0);
  assert.equal(el.clock.textContent,'0.24 / 0.48 s');
  const half=el.screen.image.data;
  // Half way the middle is the new card and the corner still the old one.
  assert.deepEqual([...half.slice(0,4)],[...still.slice(0,4)]);
  assert(half.some((v,i)=>v!==still[i]));
  advance(240);
  assert.equal(el.cardInfo.textContent,'iris · interactive');
  el.actions.children[0].click();advance(480);
  assert.equal(el.cardInfo.textContent,'home · interactive');
  assert.deepEqual([...el.screen.image.data],[...still]);
  // Selecting a card to inspect it shows the card, not the way in.
  el.strip.children[3].click();
  assert.equal(el.cardInfo.textContent,'iris · interactive');
  el.strip.children[0].click();
  el.actions.children[6].click();advance(240);
  assert.equal(el.cardInfo.textContent,'home > close · iris close');
  assert.equal(el.handoff.hidden,true);
  advance(240);
  assert.equal(el.handoff.hidden,false);
  assert.equal(el.target.textContent,'Stack closed');
  // The host shows through: the checked ground, not a card colour.
  assert.deepEqual([...el.screen.image.data.slice(0,4)],[62,66,63,255]);
});
test('studio loads dated reference (.ctp) and multimedia publication (.ct), then returns to stack',()=>{
  const {el,document}=start('encyclopedia');
  // Load .ctp reference publication
  el.file.dataset.example='reference';
  document.listeners.click({target:el.file});
  assert.equal(el.filename.textContent,'cold_war_reference.ctp');
  assert.equal(el.feedback.textContent,'Compiled');
  assert.equal(el.pubStage.hidden,false);
  assert.equal(el.screenWrap.hidden,true);
  assert.equal(el.exportOffline.hidden,false);
  assert.equal(el.exportCwic.hidden,true);
  assert.equal(el.strip.children.length,5);

  // Load .ct multimedia publication
  el.file.dataset.example='computer_room';
  document.listeners.click({target:el.file});
  assert.equal(el.filename.textContent,'computer_room.ct');
  assert.equal(el.feedback.textContent,'Compiled');
  assert.equal(el.pubStage.hidden,false);
  assert.equal(el.screenWrap.hidden,true);
  assert.equal(el.strip.children.length,8);

  // Return to stack
  el.file.dataset.example='market';
  document.listeners.click({target:el.file});
  assert.equal(el.filename.textContent,'market.ct');
  assert.equal(el.pubStage.hidden,true);
  assert.equal(el.screenWrap.hidden,false);
  assert.equal(el.exportOffline.hidden,true);
  assert.equal(el.exportCwic.hidden,false);
  assert.equal(el.strip.children.length,3);
});
