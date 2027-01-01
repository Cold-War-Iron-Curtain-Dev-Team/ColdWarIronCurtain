'use strict';
const current=()=>$('project').value;
function inspect(c){
  if(!c||aside.hidden)return;
  const watched=$('watch').value.split(',').map(s=>s.trim()).filter(Boolean);
  const data=Object.fromEntries(Object.entries(c.vm.data).filter(([k])=>!watched.length||watched.includes(k)));
  const frames=c.vm.stack.map(f=>f.unit+':'+f.line+' '+f.key+' '+JSON.stringify(f.local));
  $('state').textContent=[c.vm.paused?'Paused':'Ready',c.key,'·',c.vm.trace.slice(-8).join(' → ')].join(' ')+'\n'+
    'Breakpoints '+[...breaks].join(', ')+'\n'+frames.join('\n')+'\n'+JSON.stringify(data)+'\n'+JSON.stringify(c.vm.props);
  if(c.vm.paused&&current()===c.vm.paused.unit){
    const line=c.vm.paused.line,rows=$('code').value.split('\n');
    const pos=rows.slice(0,line-1).reduce((n,s)=>n+s.length+1,0);
    $('code').focus();$('code').setSelectionRange(pos,pos+rows[line-1].length);
    $('code').scrollTop=Math.max(0,(line-4)*20);
  }
}
function inspector(){
  const box=$('inspector');box.replaceChildren();
  if(!design)return;
  const c=running.get(current());if(!c)return;
  const v=c.controls.find(v=>v.id===selected);
  btn(box,override?'Override · '+os:'Shared',()=>{override=!override;inspector()});
  for(const n of Object.values(c.nodes))n.classList.toggle('selected',n.dataset.id===selected);
  if(!v){el('span',box,'Select a control on the desktop');return}
  el('strong',box,v.id);
  for(const prop of ['x','y','width','height','text']){
    const inherited=doc[c.key].overrides.filter(o=>o.key===v.id&&o.profile===os&&o.prop===prop).at(-1);
    const label=el('label',box,prop+(inherited?' *':''));
    const input=el('input',label);input.value=override?v[prop]:doc[c.key].controls.find(a=>a.id===v.id)[prop];
    input.onchange=()=>modify({[prop]:prop==='text'?input.value:Number(input.value)});
    if(inherited)btn(label,'Reset',()=>applySource(doc[c.key].source.split('\n').filter((_,i)=>i!==inherited.line-1).join('\n')));
  }
}
function choose(key){
  $('project').value=key;$('code').value=source[key];$('code').classList.toggle('error',source[key]!==doc[key].source);
  inspector();inspect(running.get(key));
}
function modify(patch){
  attempt(()=>applySource(A.edit(doc[current()],selected,patch,override?os:null).source));
}
function applySource(text,remember=true){
  const key=current(),old=doc[key],c=running.get(key),hist=historyMap.get(key);
  try{
    const next=A.compile(text);
    if(next.id!==key||old.kind!==next.kind)throw Error('Keep the current project ID and type');
    const signature=d=>JSON.stringify([Object.entries(d.globals).map(([k,v])=>[k,typeof v]).sort(),d.controls.map(x=>[x.id,x.type]).sort()]);
    if([...running.values()].some(app=>app.vm.paused&&(app.key===key||doc[app.key].imports.includes(key))))throw Error('Resume the paused event before applying changes.');
    const restart=c&&signature(next)!==signature(old);
    if(restart&&!confirm('Control or variable structure changed. Restart '+title(key)+'?'))throw Error('Restart required');
    if(remember&&text!==old.source){hist.past.push(old.source);hist.future=[]}
    doc[key]=next;source[key]=text;$('code').classList.remove('error');
    if($('code').value!==text)$('code').value=text;
    if(restart){closeApp(c);launch(key)}
    else if(c){
      const vm=A.machine(next,doc,services,c);
      Object.assign(vm.data,c.vm.data);Object.assign(vm.props,c.vm.props);vm.trace.push(...c.vm.trace);
      c.vm=vm;render(c);
    }
    inspector();return true;
  }catch(e){$('code').classList.add('error');$('state').textContent=e.message;return false}
}
function travel(back){
  const key=current(),hist=historyMap.get(key),from=back?hist.past:hist.future,to=back?hist.future:hist.past;
  const old=doc[key].source;if(from.length&&applySource(from.at(-1),false)){to.push(old);from.pop()}
}
function addProject(text){
  const d=A.compile(text);if(Object.hasOwn(doc,d.id))throw Error('Project already open');
  doc[d.id]=d;source[d.id]=text;historyMap.set(d.id,{past:[],future:[]});
  const option=el('option',$('project'),d.title||d.id);option.value=d.id;
}
function panel(mode){
  const key=focused?.key||current();
  aside.hidden=!aside.hidden&&aside.dataset.mode===mode;aside.dataset.mode=mode;
  design=!aside.hidden&&mode==='design';
  for(const id of ['design','source','debug'])$(id).classList.toggle('active',!aside.hidden&&mode===id);
  for(const c of running.values())render(c);
  choose(key);
}
for(const id of ['design','source','debug'])$(id).onclick=()=>panel(id);
$('project').onchange=()=>{const key=current();selected=null;if(doc[key].kind==='APPLICATION')launch(key);choose(key)};
$('code').oninput=()=>{source[current()]=$('code').value;applySource($('code').value)};
$('code').onselect=$('code').onclick=()=>{$('line').value=$('code').value.slice(0,$('code').selectionStart).split('\n').length};
$('toggle').onclick=()=>{
  const id=current()+':'+$('line').value;if(breaks.has(id))breaks.delete(id);else breaks.add(id);
  inspect(focused);
};
for(const key of ['go','into','out','over'])$(key).onclick=()=>attempt(()=>{
  const c=[...running.values()].find(c=>c.vm.paused);if(!c)return;
  c.vm.resume(key==='go'?'continue':key,breaks);sync(c);
  if(!c.vm.paused&&source[current()]!==doc[current()].source)applySource(source[current()]);
});
$('watch').oninput=()=>inspect(focused);
$('undo').onclick=()=>travel(true);$('redo').onclick=()=>travel(false);
$('save').onclick=()=>{
  const link=el('a');link.href=URL.createObjectURL(new Blob([source[current()]],{type:'text/plain'}));link.download=current()+'.ct';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000);
};
$('load').onclick=()=>$('file').click();
$('file').onchange=async e=>{
  const file=e.target.files[0];if(!file)return;
  const text=await file.text();attempt(()=>{
    const d=A.compile(text);
    if(Object.hasOwn(doc,d.id)){choose(d.id);if(!applySource(text))return}
    else addProject(text);
    if(d.kind==='APPLICATION')launch(d.id);choose(d.id);
  });
};
$('profile').onchange=()=>{
  os=$('profile').value;localStorage.setItem('hc.profile',os);
  for(const c of running.values())render(c);
  layout();inspector();
};
$('keyboard').onclick=keyboard;
for(const row of ['1234567890','QWERTYUIOP','ASDFGHJKL','ZXCVBNM-./',' ']){
  const line=el('div',$('keys'));
  for(const k of row)btn(line,k===' '?'Space':k,()=>type(k));
}
function type(key){
  if(!field?.isConnected)throw Error('Click a text field first');
  const start=field.selectionStart,end=field.selectionEnd;
  field.setRangeText(key??'',key===null&&start===end?Math.max(0,start-1):start,end,'end');
  field.dispatchEvent(new Event('input'));field.focus();
}
btn($('keys'),'Backspace',()=>type(null));btn($('keys'),'Enter',()=>type('\n'));btn($('keys'),'Close',keyboard);
for(const text of Object.values(projects))addProject(text);
layout();launch('calculator');choose('calculator');
