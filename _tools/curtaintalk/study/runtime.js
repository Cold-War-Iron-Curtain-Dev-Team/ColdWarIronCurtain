'use strict';
(()=>{
 const $=id=>document.getElementById(id);
 const q=Editing;
 let src=example,s=Language.compile(src),current=s.cards[0].name,mode='browse',chosen=0,selected=null;
 let undo=[],redo=[],saved=src,raf=0,busy=false;
 const card=()=>s.cards.find(d=>d.name===current)||s.cards[0];
 const say=(message,err=false)=>{$('status').textContent=message;$('status').className=err?'bad':'';};
 const pretty=str=>str.replace(/_/g,' ').replace(/^./,x=>x.toUpperCase());
 const snap=()=>({src,current,mode,chosen});
 const options=(id,entries)=>{
   $(id).replaceChildren();
   for(const [value,label] of entries){
     const el=document.createElement('option');
     el.value=String(value);el.textContent=label;$(id).append(el);
   }
 };
 function commit(text,msg,where={}){
   const next=Language.compile(text);
  if(next.version!==1)throw Error('Open programmable stacks in HyperCurtain. This study edits 0.1 files only.');
   if(src!==text){undo.push(snap());if(undo.length>60)undo.shift();redo=[];}
   src=text;s=next;
   current=where.card||current; current=card().name;
   mode=where.mode||mode;chosen=where.line??chosen;
   refresh(msg);
 }
 function restore(from,to){
   if(!from.length)return;
   to.push(snap());
   const item=from.pop();
   src=item.src;s=Language.compile(src);current=item.current;mode=item.mode;chosen=item.chosen;
   refresh(from===undo?'Change undone.':'Change restored.');
 }
 function attempt(fn){
   try{fn();}catch(e){say(e.message,true);}
 }
 function draw(canvas,c,at=c.duration,lit=true){
   const frame=Raster.render(s,c,at,{noFade:lit});
   if(canvas.width!==s.width)canvas.width=s.width;
   if(canvas.height!==s.height)canvas.height=s.height;
   canvas.getContext('2d').putImageData(new ImageData(Raster.rgba(frame,Language.palettes[s.palette]),s.width,s.height),0,0);
 }
 function stop(){
   cancelAnimationFrame(raf);busy=false;
   $('handoff').hidden=true;
   $('surface').inert=false;
 }
 function browseAction(a){
   if(a.type==='go'){current=a.target;chosen=0;refresh(undefined,true);return;}
   stop();$('surface').inert=true;
   $('exitLabel').textContent=a.type==='close'?'Stack closed':'Finance / '+a.target;
   $('effects').textContent=a.type==='open'?'Preview only. '+Exporter.effectsFor(a.target).join(' → '):'No game actions were run.';
   $('handoff').hidden=false;$('return').focus();
 }
 function play(){
   stop();busy=true;$('picks').replaceChildren();
   const path=Language.route(s,current),start=performance.now();
   function tick(t){
     if(!busy)return;
     const state=Language.locate(path,Math.max(0,Math.floor(t-start)));
     if(state.card.name!==current){current=state.card.name;sidebar();}
     draw($('screen'),state.card,state.ms,false);
     if(!state.done)raf=requestAnimationFrame(tick);
     else{
       busy=false;
       refresh();
       if(state.action)browseAction(state.action);
     }
   }
   tick(start);
 }
 function sidebar(){
   $('cards').replaceChildren();
   $('count').textContent=String(s.cards.length);
   $('ident').textContent=card().name+'  ·  '+card().duration+' ms';
   s.cards.forEach((c,i)=>{
     const b=document.createElement('button');
     b.className='tile';b.setAttribute('aria-pressed',String(c.name===current));
     const thumb=document.createElement('canvas');
     draw(thumb,c);
     const line=document.createElement('div'),num=document.createElement('small'),title=document.createElement('span');
     num.textContent=String(i+1).padStart(2,'0');title.textContent=pretty(c.name);
     line.append(num,title);b.append(thumb,line);
     b.onclick=()=>{current=c.name;chosen=0;refresh();};
     $('cards').append(b);
   });
 }
 function position(el,x,y,w,h){
   Object.assign(el.style,{left:(x*100/s.width)+'%',top:(y*100/s.height)+'%',width:(w*100/s.width)+'%',height:(h*100/s.height)+'%'});
 }
 function select(d){
   selected=d;chosen=d?.line||0;
   $('selectFields').hidden=!d;$('codeBlock').hidden=!d;
   if(!d)return;
   $('which').value=String(chosen);
   $('label').value=d.text;
   $('x').value=d.x;$('y').value=d.y;
   $('x').max=s.width-1;$('y').max=s.height-1;
   $('colorLabel').hidden=!!d.action;
   $('actionLabel').hidden=!d.action;
   if(d.action){
     options('action',s.cards.map(c=>['GO TO '+c.name,'Go to · '+c.name])
       .concat(Object.keys(Exporter.profile.tabs).map(t=>['OPEN '+t,'Finance · '+t]),[['CLOSE','Close stack']]));
     $('action').value=q.label(d.action);
   }else $('color').value=Language.colors[d.color];
   $('sourceLine').textContent=src.split('\n')[d.line-1].trim();
   if(d.layer){
     const count=s.cards.filter(c=>q.objects(s,c).some(o=>o.line===d.line)).length;
     $('intro').textContent='Shared layer “'+d.layer+'” appears on '+count+' card'+(count===1?'':'s')+'. Changes affect every use.';
   }
   for(const el of $('picks').children)el.className='hit select'+(+el.dataset.line===d.line?' chosen':'');
 }
 function makeHit(d,editing){
   const el=document.createElement('button');
   el.className=editing?'hit select':'hit';el.dataset.line=d.line;
   el.setAttribute('aria-label',(editing?'Edit ':'')+d.text);
   el.title=editing?'Select or drag '+d.text:d.text;
   position(el,d.x,d.y,d.w,d.h);
   if(!editing){el.onclick=()=>browseAction(d.action);return el;}
   el.onclick=()=>select(d);
   let drag=null;
   el.onpointerdown=e=>{
     if(e.button!==0)return;
     select(d);
     const r=$('surface').getBoundingClientRect();
     drag={pointer:e.pointerId,sx:e.clientX,sy:e.clientY,fx:s.width/r.width,fy:s.height/r.height,x:d.x,y:d.y};
     el.setPointerCapture(e.pointerId);
   };
   el.onpointermove=e=>{
     if(!drag||drag.pointer!==e.pointerId)return;
     drag.x=Math.min(s.width-d.w,Math.max(0,d.x+Math.round((e.clientX-drag.sx)*drag.fx)));
     drag.y=Math.min(s.height-d.h,Math.max(0,d.y+Math.round((e.clientY-drag.sy)*drag.fy)));
     position(el,drag.x,drag.y,d.w,d.h);
     $('x').value=drag.x;$('y').value=drag.y;
   };
   el.onpointerup=e=>{
     if(!drag||e.pointerId!==drag.pointer)return;
     const {x,y}=drag;drag=null;
     if(x!==d.x||y!==d.y){
       position(el,d.x,d.y,d.w,d.h);
       select(d);
       attempt(()=>commit(q.update(src,d,{x,y}),'Moved to '+x+', '+y+'.'));
     }
   };
   el.onpointercancel=()=>{drag=null;position(el,d.x,d.y,d.w,d.h);select(d);};
   return el;
 }
 function inspect(){
   const c=card(), browsing=mode==='browse',shared=mode==='background';
   $('editor').hidden=browsing;$('browsePanel').hidden=!browsing;
   $('addControls').hidden=shared;
   $('panelTitle').textContent=browsing?'Browse the stack':shared?'Shared background':'Edit this card';
   $('picks').replaceChildren();
   if(browsing){
     selected=null;
     $('intro').textContent='Click a card button to follow its link. Edit works on the card in front of you.';
     $('info').textContent=[s.width+' × '+s.height+' pixels',c.buttons.length+' buttons',c.next?'Ends with '+q.label(c.next):'Holds for input'].join('\n');
     $('browseHint').hidden=!(s.name==='computer_room'&&s.cards.some(a=>a.name==='hypercard'));
     for(const b of c.buttons)$('picks').append(makeHit(b,false));
   }else{
     const objs=q.objects(s,c).filter(d=>!!d.layer===shared);
     $('intro').textContent=objs.length?'Select a label or button. Drag its outline to move it, or change the fields and apply.':shared?'This card has no visible layer text. Add a layer in Script.':'Add text or a button to get started.';
     options('which',objs.map(d=>[d.line,(d.action?'Button · ':'Text · ')+d.text]));
     $('which').onchange=()=>select(objs.find(o=>o.line===+$('which').value));
     for(const d of objs)$('picks').append(makeHit(d,true));
     select(objs.find(o=>o.line===chosen)||objs.find(o=>o.action)||objs[0]);
   }
 }
 function refresh(message,run=false){
   stop();
   $('name').textContent=s.name+'.ct'+(src!==saved?' *':'');
   for(const id of ['browse','edit','background'])$(id).setAttribute('aria-pressed',String(id===mode));
   $('undo').disabled=!undo.length;$('redo').disabled=!redo.length;
   $('palette').value=s.palette;
   $('linked').disabled=!!card().next||s.cards.length>=32;
   $('linked').title=card().next?'This card exits automatically. Remove the exit in Script first.':'Add a card, a link to it and a Back button';
   $('button').disabled=!!card().next;
   $('text').disabled=!!card().next;
   sidebar();draw($('screen'),card());inspect();
   const warning=s.warnings[0];
   say((message||(mode==='browse'?'Browse · Links are active.':mode==='edit'?'Edit · Changes apply to this card.':'Background · Changes apply to every use of the selected layer.'))+(warning?'  /  '+warning.message:''));
   if(run)play();
 }
 function add(kind){
   attempt(()=>{
     const r=q.add(src,s,card(),kind);
     commit(r.source,kind==='linked'?'Added an exhibit, its incoming link and a Back button. Edit the new title.':'New object added. Change its label or drag it into position.',{mode:'edit',card:r.card,line:r.line});
   });
 }
 $('selectFields').onsubmit=e=>{
   e.preventDefault();if(!selected)return;
   const values={text:$('label').value,x:$('x').value,y:$('y').value};
   if(selected.action)values.action=$('action').value;
   else values.color=$('color').value;
   attempt(()=>commit(q.update(src,selected,values),'Source updated. Switch to Browse to try it.'));
 };
 for(const id of ['browse','edit','background'])$(id).onclick=()=>{mode=id;refresh();};
 for(const id of ['button','text','linked'])$(id).onclick=()=>add(id);
 $('return').onclick=()=>refresh();
 $('replay').onclick=()=>{mode='browse';refresh('Replaying this card.',true);};
 $('undo').onclick=()=>restore(undo,redo);$('redo').onclick=()=>restore(redo,undo);
 $('palette').onchange=()=>attempt(()=>commit(q.palette(src,$('palette').value),'Stack palette changed.'));
 $('help').onclick=()=>$('guide').showModal();$('gotIt').onclick=()=>$('guide').close();
 $('script').onclick=()=>{
   stop();refresh();$('raw').value=src;$('problem').hidden=true;$('source').showModal();
   const n=mode==='browse'?card().line:chosen||card().line;
   const lines=src.split('\n'),i=lines.slice(0,n-1).reduce((v,l)=>v+l.length+1,0);
   $('raw').focus();$('raw').setSelectionRange(i,i+lines[n-1].length);$('raw').scrollTop=Math.max(0,n-5)*21;
 };
 $('cancel').onclick=()=>$('source').close();
 $('compile').onclick=()=>{
   try{
     commit($('raw').value,'Script compiled.',{line:0});
     $('source').close();
   }catch(e){$('problem').hidden=false;$('problem').textContent=e.message;}
 };
 function download(filename,content,type){
   const a=document.createElement('a');
   const url=URL.createObjectURL(new Blob([content],{type}));
   a.href=url;a.download=filename;
   document.body.append(a);a.click();a.remove();
   setTimeout(()=>URL.revokeObjectURL(url),30000);
 }
 $('save').onclick=()=>{
   download(s.name+'.ct',src,'text/plain;charset=utf-8');
   saved=src;refresh('Download requested for '+s.name+'.ct. Only applied edits are included.');
 };
 $('export').onclick=()=>attempt(()=>{
   download(s.name+'-cwic.zip',Binary.zip(Exporter.cwic(s,src)),'application/zip');
   say('CWIC package prepared. Cards are static and manually advanced. See README.txt in the ZIP.');
 });
 $('open').onclick=()=>$('file').click();
 $('file').onchange=async()=>{
   const file=$('file').files[0];$('file').value='';
   if(!file)return;
   if(file.size>131072)return say('Choose a .ct stack up to 128 KiB.',true);
   try{
     const text=(await file.text()).replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
     const next=Language.compile(text);
     if(src!==saved&&!confirm('Replace unsaved changes with this stack?'))return;
     src=saved=text;s=next;current=cardFirst();undo=[];redo=[];mode='browse';chosen=0;
     refresh('Stack loaded.');
   }catch(e){say(e.message,true);}
 };
 function cardFirst(){return s.cards[0].name;}
 window.addEventListener('beforeunload',e=>{if(saved!==src){e.preventDefault();e.returnValue='';}});
 refresh('Computer room · Choose HyperCard to try changing a link.');
})();
