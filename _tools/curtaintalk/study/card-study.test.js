'use strict';
// Run the checked-in HTML with simulated controls and a deterministic clock.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),test=require('node:test');
const {join}=require('node:path');
const {buildStudy}=require('./build');
const read=file=>fs.readFileSync(join(__dirname,file),'utf8').replace(/\r\n?/g,'\n');
const html=read('HyperCurtain-Card-Study.html');
const L=require('../src/language'),E=require('../src/export'),B=require('../src/binary');
function boot(){
  class El {
    constructor(){this.children=[];this.style={};this.dataset={};this.attrs={};this.value='';this.hidden=false;this.open=false;this.width=310;this.height=210;this.inert=false;}
    getContext(){return {putImageData:img=>this.image=img};}
    setAttribute(k,v){this.attrs[k]=v;}
    append(...n){this.children.push(...n);}
    replaceChildren(){this.children=[];}
    focus(){} setSelectionRange(){} setPointerCapture(){}
    getBoundingClientRect(){return {width:620,height:420};}
    click(){this.onclick?.();}
    close(){this.open=false;}
    showModal(){this.open=true;}
    remove(){}
  }
  const el=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],new El()]));
  const document={getElementById:id=>{assert(el[id],'Missing '+id);return el[id]},createElement:()=>new El(),body:new El()};
  const callbacks=new Map();
  let i=0,clock=0;
  const downloads=[];
  const ctx=vm.createContext({document,window:{addEventListener(){}},ImageData:class{constructor(data,w,h){assert(data.length===w*h*4);this.data=data;}},
    requestAnimationFrame:f=>{callbacks.set(++i,f);return i;},cancelAnimationFrame:id=>callbacks.delete(id),
    performance:{now:()=>clock},setTimeout:()=>0,Blob,TextEncoder,confirm:()=>true,
    URL:{createObjectURL(blob){downloads.push(blob);return 'blob:study';},revokeObjectURL(){}}});
  for(const [,js] of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) vm.runInContext(js,ctx);
  const advance=ms=>{clock+=ms;for(const [id,cb]of [...callbacks]){callbacks.delete(id);cb(clock);}};
  const click=name=>{const b=el.picks.children.find(o=>o.attrs['aria-label']===name);assert(b,'No '+name);b.click();advance(3000);};
  const source=()=>{el.script.click();el.cancel.click();return el.raw.value;};
  const submit=()=>el.selectFields.onsubmit({preventDefault(){}});
  return {el,advance,click,source,submit,ctx,downloads};
}
test('the committed study rebuilds from the shared core and embeds the source stack',()=>{
 assert.equal(html,buildStudy());
 assert.equal(boot().source(),read('computer_room.ct'));
});
test('the demo loads and follows both historical exhibits',()=>{
 const {el,click}=boot();
 assert.equal(el.cards.children.length,4);click('Quadra 840AV');click('Windows 95  >');click('Catalog');
 assert.match(el.ident.textContent,/catalog/);
});
test('edit a live link and change only the action tokens',()=>{
 const {el,click,source,submit}=boot();const before=source();
 click('HyperCard');el.edit.click();click('Edit Follow the link');
 el.action.value='GO TO windows';submit();
 const after=source();assert.equal(after,before.replace('"Follow the link" GO TO quadra','"Follow the link" GO TO windows'));
 el.browse.click();click('Follow the link');assert.match(el.ident.textContent,/windows/);
 el.undo.click();assert.equal(source(),before);el.redo.click();assert.equal(source(),after);
});
test('shared label is updated once and visible on four cards',()=>{
 const {el,source,submit,ctx}=boot();
 el.background.click();assert.match(el.intro.textContent,/4 cards/);
 el.label.value='MUSEUM OF COMPUTING';submit();
 const raw=source();assert.equal(raw.match(/MUSEUM OF COMPUTING/g).length,1);
 assert(vm.runInContext('(()=>{const s=Language.compile('+JSON.stringify(raw)+');return s.cards.every(c=>Editing.objects(s,c).some(d=>d.text==="MUSEUM OF COMPUTING"))})()',ctx));
});
test('add a linked exhibit, edit its title, save, reopen and export the new link',async()=>{
 const {el,source,click,submit,downloads}=boot();el.linked.click();
 assert.equal(el.cards.children.length,5);assert.equal(el.label.value,'New exhibit');
 el.label.value='My exhibit';submit();el.browse.click();click('Back');click('New exhibit');assert.match(el.ident.textContent,/card_5/);
 const raw=source(),s=L.compile(raw);assert.deepEqual(s.warnings,[]);assert.equal(s.cards[4].ops[1].text,'My exhibit');
 el.save.click();
 assert.equal(await downloads[0].text(),raw);
 const fresh=boot();
 fresh.el.file.files=[downloads[0]];
 await fresh.el.file.onchange();
 assert.equal(fresh.source(),raw);
 fresh.click('New exhibit');fresh.click('Back');
 assert.match(fresh.el.ident.textContent,/catalog/);
 const pack=E.cwic(s,raw);
 assert.equal(pack['computer_room.ct'],raw);
 assert.match(pack['Cold War Iron Curtain/common/scripted_guis/ct_computer_room.txt'],/set_country_flag = ct_computer_room_card_card_5/);
 assert.deepEqual([...B.zip(pack).slice(0,4)],[80,75,3,4]);
});
test('dragging changes coordinates in source and preserves everything else',()=>{
 const {el,source}=boot();const before=source();el.edit.click();const b=el.picks.children.find(d=>d.attrs['aria-label']==='Edit Windows 95');
 b.onpointerdown({button:0,pointerId:9,clientX:5,clientY:6});b.onpointermove({pointerId:9,clientX:17,clientY:14});b.onpointerup({pointerId:9});
 assert.equal(source(),before.replace('BUTTON 14 146','BUTTON 20 150'));
});
test('bad object edits and source errors preserve last working state',()=>{
 const {el,source,submit}=boot();const before=source();el.edit.click();el.label.value='x'.repeat(100);submit();assert.equal(el.status.className,'bad');assert.equal(source(),before);
 el.script.click();el.raw.value='INVALID';el.compile.click();assert(el.source.open);assert(!el.problem.hidden);el.cancel.click();assert.equal(source(),before);
});
test('add object, change palette, save and create package',()=>{
 const {el,source}=boot();el.button.click();el.palette.value='workbench';el.palette.onchange();
 assert.equal(L.compile(source()).cards[0].buttons.length,4);assert.equal(L.compile(source()).palette,'workbench');
 el.save.click();el.export.click();assert.match(el.status.textContent,/CWIC package prepared/);
});
test('text escaping and comments survive a patch',()=>{
 const {el,source,submit}=boot();el.script.click();el.raw.value='STACK alpha\nCARD card1\n TEXT 0 1 1 paper "one"  # stays\n BUTTON 5 90 140 20 "back" GO TO card1 # Keep\n';
 el.compile.click();el.edit.click();el.label.value='Say "hi" #1';el.action.value='CLOSE';submit();
 const text=source();assert.match(text,/CLOSE # Keep/);assert.match(text,/  # stays/);
 assert.equal(L.compile(text).cards[0].buttons[0].text,'Say "hi" #1');
});
test('stock stack runs and hands off to Finance',async()=>{
 const {el,click,advance}=boot();el.file.files=[new Blob([read('../examples/market.ct')])];await el.file.onchange();el.replay.click();advance(2500);click('Portfolio');assert.match(el.effects.textContent,/cwic_stock_click_portfolio/);el.return.click();assert(el.handoff.hidden);
});
