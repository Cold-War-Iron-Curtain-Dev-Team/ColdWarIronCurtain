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
  const ctx=vm.createContext({document,window:new Element(),getComputedStyle:()=>({padding:'20px'}),
    ResizeObserver:class{observe(){}},ImageData:class{constructor(data,w,h){assert.equal(data.length,w*h*4);this.data=data;}},
    requestAnimationFrame:f=>{callbacks.set(++seq,f);return seq;},cancelAnimationFrame:i=>callbacks.delete(i),
    setTimeout,clearTimeout,performance:{now:()=>clock},TextEncoder,Blob,URL,confirm:()=>true});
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
  return {el:elements,advance,document};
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
  el.play.click();advance(520);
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
