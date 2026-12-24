'use strict';
(() => {
  const $=id=>document.getElementById(id);
  const code=$('code'), screen=$('screen'), stage=document.querySelector('.stage');
  const ctx=screen.getContext('2d',{alpha:false});
  let stack,path,now=0,state,playing=false,base=0,raf=0,valid=true,issue,dirty=false,debounce,toastTimer;
  let docKind='stack',refDoc=null,pubDoc=null,pubMount=null,refState={date:null,bloc:'west'};
  const clocks=v=>(v/1000).toFixed(2);
  let vm,mode='browse',selection,lastTick,undo=[],redo=[],eol='\n',bom='';
  function modes(){
    for(const [id,name] of [['browse','browse'],['editMode','edit'],['scriptMode','script']])
      $(id).setAttribute('aria-pressed',String(mode===name));
    // The link controls stand in for the transport, so the card keeps its place.
    $('transport').hidden=mode==='edit';
    $('linkBar').hidden=mode!=='edit';
  }
  function leads(type,target){
    return {go:'goes to '+target,open:'opens Finance / '+target,close:'closes the stack',
      script:'runs a script'}[type]||'has no action yet';
  }
  // Edit offers whatever a reader can press. Only an inline GO TO can be changed here.
  function links(c){
    return ScriptEdit.objects(c).map(o=>({o,type:ScriptEdit.handler(c,o)?'script':o.action?.type||'none'}))
      .filter(({o,type})=>o.kind!=='field'||type==='script');
  }
  function linkBar(info){
    const c=state?.card,go=info?.type==='go';
    $('linkName').textContent=info?info.object.text||info.object.name:'';
    $('linkNote').textContent=!valid?'Fix the source to go on editing.'
      :go?(info.cards.length>1?'on '+info.cards.length+' cards ':'')+'goes to'
      :info?leads(info.type,info.object.action?.target)+'. Change that in Script.'
      :c?.next?c.name+' '+leads(c.next.type,c.next.target)+' by itself. Change that in Script.'
      :c&&links(c).length?'Select an outlined button to change where it goes.':'This card has no buttons.';
    $('linkTo').hidden=$('linkApply').hidden=!go;
    $('linkName').hidden=$('linkCancel').hidden=!info;
    $('linkApply').disabled=true;
    if(!go)return;
    $('linkTo').replaceChildren();
    for(const {name} of stack.cards){
      const option=document.createElement('option');
      option.value=name;option.textContent=name===c.name?name+' (this card)':name;
      $('linkTo').append(option);
    }
    $('linkTo').value=info.target;
    $('linkTo').onchange=()=>{$('linkApply').disabled=$('linkTo').value===info.target;};
  }
  function pickLink(line){
    const chosen={source:code.value,card:state.card.name,line};
    let info;
    try{info=ScriptEdit.link(code.value,chosen);}
    catch(e){return notify(e.message);}
    selection=chosen;
    for(const b of $('actions').children)b.setAttribute('aria-pressed',String(+b.dataset.line===line));
    linkBar(info);goLine(line,false);
    $(info.type==='go'?'linkTo':'linkCancel').focus({preventScroll:true});
  }
  function cancelLink(){
    const line=selection?.line;
    selection=null;linkBar();
    for(const b of $('actions').children){
      b.setAttribute('aria-pressed','false');
      if(+b.dataset.line===line)b.focus({preventScroll:true});
    }
  }
  function picks(){
    selection=null;$('addHandler').disabled=true;
    modes();linkBar();
    $('undoEdit').disabled=!valid||!undo.length;
    $('redoEdit').disabled=!valid||!redo.length;
    if(mode==='browse'||!valid||!state)return;
    $('actions').replaceChildren();
    const c=state.card;
    if(mode==='edit'){
      for(const {o,type} of links(c)){
        const el=hit(o,()=>pickLink(o.line),'Edit · ',' · '+leads(type,o.action?.target));
        el.dataset.line=o.line;
        if(type!=='go')el.className+=' fixed';
      }
      return;
    }
    for(const o of ScriptEdit.objects(c)){
      const h=ScriptEdit.handler(c,o);
      hit(o,()=>{
        if(debounce||!valid)return;
        selection={source:code.value,card:c.name,line:o.line};
        $('addHandler').disabled=!!h;
        goLine(h?.line||o.line);
        $('cardInfo').textContent=c.name+' · '+(o.name||o.text)+' · line '+(h?.line||o.line);
      },'Script · ');
    }
  }
  function hit(o,handler,pick='',note=''){
    const el=document.createElement('button');
    const label=pick+(o.text||o.name||o.key)+note;
    el.setAttribute('aria-label',label);el.title=label;
    if(pick)el.className='pick';
    Object.assign(el.style,{left:100*o.x/stack.width+'%',top:100*o.y/stack.height+'%',
      width:100*o.w/stack.width+'%',height:100*o.h/stack.height+'%'});
    el.onclick=()=>{if(valid&&!debounce)handler();};
    $('actions').append(el);
    return el;
  }
  function attempt(fn){
    try{fn();}
    catch(e){
      stop();vm?.stop();$('actions').inert=true;
      issue=e;$('feedback').textContent=e.message;$('feedback').className='error';
      $('export').disabled=true;
      if(e.line)goLine(e.line,false);
      playUI();
    }
  }
  function displayProgram(){
    const c=vm.view(),info=vm.inspect();
    state={card:c,done:!vm.busy,ms:info.ms};now=info.time;
    path={duration:now+(vm.pending?vm.pending.ms-vm.pending.elapsed:0)};
    draw(screen,vm.picture());
    $('cardInfo').textContent=c.name+' · '+(vm.busy?'timed':info.action?'end':'interactive');
    for(const b of $('strip').children)b.setAttribute('aria-pressed',String(b.dataset.name===c.name));
    $('actions').replaceChildren();
    if(!vm.busy){
      stop();
      if(!info.action)for(const o of c.buttons)hit(o,()=>attempt(()=>{
        vm.click(o.key);playProgram();
      }));
      else if(mode==='browse')navigate(info.action,true);
    }
    playUI();picks();
  }
  function playProgram(){
    stop();lastTick=performance.now();playing=vm.busy;
    displayProgram();
    function frame(t){
      if(!playing)return;
      attempt(()=>{
        const dt=Math.max(0,Math.floor(t-lastTick));lastTick+=dt;
        vm.advance(dt);displayProgram();
        if(playing)raf=requestAnimationFrame(frame);
      });
    }
    if(playing)raf=requestAnimationFrame(frame);
  }
  function setMode(value){
    if(debounce)compile();
    if(!valid||docKind!=='stack')return;
    stop();hideExit();mode=value;
    if(mode==='edit'&&(vm?vm.busy:!state.done)){
      // Settle a card caught mid-sequence. Its buttons are only drawn at the end.
      const {name}=state.card;
      if(!vm)state=null;
      return selectCard(name);
    }
    if(vm)attempt(displayProgram);
    else{state=null;paint();picks();}
  }
  $('browse').onclick=()=>setMode('browse');
  $('editMode').onclick=()=>setMode('edit');
  $('scriptMode').onclick=()=>setMode('script');
  $('stopRun').onclick=()=>{
    stop();vm?.stop();hideExit();mode='script';
    if(valid){playUI();picks();}
  };
  $('inspect').onclick=()=>{
    if(playing){stop();playUI();}
    const {trace,...info}=vm?vm.inspect():{card:state?.card.name,time:now,trace:[]};
    $('variables').textContent=JSON.stringify(info,null,2);
    $('events').textContent=trace.map(t=>t.at+' ms   '+t.card+'   L'+t.line+'   '+t.event).join('\n')||'No events yet.';
    $('debug').showModal();
  };
  $('dismissDebug').onclick=()=>$('debug').close();
  function savePoint(){return {source:code.value,card:state.card.name,line:selection?.line||state.card.line};}
  function applyPoint(point){
    code.value=point.source;dirty=true;compile();
    if(valid&&state.card.name!==point.card)selectCard(point.card);
    picks();
    if(mode!=='edit')return goLine(point.line);
    if(links(state.card).some(({o})=>o.line===point.line))pickLink(point.line);
    else goLine(point.line,false);
  }
  $('addHandler').onclick=()=>{
    if(!valid||!selection||debounce)return;
    try{
      const change=ScriptEdit.add(code.value,selection);
      undo.push(savePoint());redo=[];applyPoint(change);
    }catch(e){notify(e.message);}
  };
  $('linkApply').onclick=()=>{
    if(!valid||!selection||debounce)return;
    try{
      const change=ScriptEdit.retarget(code.value,selection,$('linkTo').value);
      if(!change)return;
      undo.push(savePoint());redo=[];applyPoint(change);
    }catch(e){notify(e.message);}
  };
  $('linkCancel').onclick=cancelLink;
  function restore(from,to){
    if(!valid||!from.length||debounce)return;
    to.push(savePoint());applyPoint(from.pop());
  }
  $('undoEdit').onclick=()=>restore(undo,redo);
  $('redoEdit').onclick=()=>restore(redo,undo);
  function notify(s) {
    $('toast').textContent=s;
    $('toast').hidden=false;
    clearTimeout(toastTimer);
    toastTimer=setTimeout(()=>$('toast').hidden=true,3500);
  }
  function fit() {
    const pad=parseFloat(getComputedStyle(stage).padding)*2;
    const ratio=Math.min((stage.clientWidth-pad)/screen.width,(stage.clientHeight-pad)/screen.height,3);
    $('screenWrap').style.width=Math.floor(screen.width*ratio)+'px';
    $('screenWrap').style.height=Math.floor(screen.height*ratio)+'px';
  }
  new ResizeObserver(fit).observe(stage);
  function draw(canvas,frame) {
    // A closing effect lets the host show through. Here that is a checked ground.
    const data=Raster.rgba(frame,Language.palettes[stack.palette],1,[[62,66,63],[46,49,47]]);
    const context=canvas===screen?ctx:canvas.getContext('2d');
    context.putImageData(new ImageData(data,frame.width,frame.height),0,0);
  }
  function playUI() {
    if(!path)path={duration:0};
    $('playSymbol').setAttribute('href',playing?'#pauseIcon':'#playIcon');
    $('playText').textContent=playing?'Pause':now<path.duration?'Play':'Run';
    $('play').title=playing?'Pause playback':now<path.duration?'Play current path':'Run stack from first card';
    $('time').max=path.duration||1;
    $('time').disabled=!!vm||!path.duration;
    $('time').value=now;
    $('clock').textContent=clocks(now)+(vm?'':' / '+clocks(path.duration))+' s';
  }
  function paint() {
    const previous=state;
    state=Language.locate(path,now);
    const {card,done,transition}=state;
    draw(screen,Raster.picture(stack,state));
    $('cardInfo').textContent=transition?card.name+' > '+(transition.to?.name||'close')+' · '+transition.visual.effect
      :card.name+' · '+(done?(card.buttons.length?'interactive':'end'):'timed');
    if (previous?.card!==card || previous.done!==done || !previous.transition!==!transition) {
      for (const b of $('strip').children) b.setAttribute('aria-pressed',String(b.dataset.name===card.name));
      $('actions').replaceChildren();
      if (done && !transition)for(const b of card.buttons)hit(b,()=>navigate(b.action));
      picks();
    }
    playUI();
  }
  function stop() {cancelAnimationFrame(raf); playing=false;}
  function hideExit() {
    $('handoff').hidden=true;
    $('actions').inert=!valid;
  }
  function tick(t) {
    if (!playing) return;
    now=Math.max(0,Math.min(path.duration,Math.floor(t-base)));
    if (now===path.duration) stop();
    paint();
    if (playing) raf=requestAnimationFrame(tick);
    else if (state.action) navigate(state.action,true);
  }
  function resume() {
    stop(); hideExit();
    playing=true;
    base=performance.now()-now;
    tick(performance.now());
  }
  function selectCard(name,run=false,lead=null) {
    stop(); hideExit();
    if(run)mode='browse';
    if(stack.version===2){
      return attempt(()=>{
        vm=Runtime.create(stack).start(name);
        if(run)playProgram();
        else{vm.finish();displayProgram();}
      });
    }
    path=Language.route(stack,name,run?lead:null);
    if (!run) {
      // Inspect a single card, even if it normally advances automatically.
      const first=path.cards[0];
      path={cards:[first],duration:first.card.duration};
      const out=first.card.ops.findLast(d=>d.op==='fade' && d.direction==='out');
      now=out?out.at:path.duration;
      paint();
    } else {
      now=0;
      resume();
    }
  }
  // `played` is true once a path has run to its end: its visual effects are behind us.
  function navigate(a,played=false) {
    if (!valid) return;
    if (a.type==='go') return selectCard(a.target,true,a.visual?{from:state.card,visual:a.visual}:null);
    if (a.visual && !played) {
      stop(); hideExit();
      path=Language.exit(stack,state.card,a);
      now=0;
      return resume();
    }
    stop();
    $('actions').inert=true;
    $('target').textContent=a.type==='open'?'Finance / '+a.target:'Stack closed';
    $('explain').textContent=a.type==='open'?'Preview only. In CWIC this button calls these effects after closing the stack.':'The CWIC panel closes here.';
    $('effect').textContent=a.type==='open'?Exporter.effectsFor(a.target).map(e=>e+' = yes').join('\n'):'ct_'+stack.name+'_stop = yes';
    $('handoff').hidden=false;
    $('return').focus({preventScroll:true});
  }
  function restart() {
    if (debounce) compile();
    if (docKind!=='stack') { if (valid && pubMount) pubMount.render(); return; }
    mode='browse';
    if (valid) selectCard(stack.cards[0].name,true);
  }
  $('play').onclick=()=>{
    if (debounce) compile();
    if (!valid || docKind!=='stack') return;
    if (playing) {stop();playUI();}
    else if(vm?.busy){mode='browse';attempt(playProgram);}
    else if (now===path.duration) restart();
    else resume();
  };
  $('restart').onclick=restart;
  $('return').onclick=()=>{hideExit();if(vm?.inspect().action)selectCard(stack.cards[0].name);};
  $('time').oninput=()=>{stop();hideExit();now=+$('time').value;paint();};
  function goLine(n,focus=true) {
    const idx=code.value.split('\n').slice(0,n-1).reduce((k,v)=>k+v.length+1,0);
    if (focus) {code.focus({preventScroll:true});code.setSelectionRange(idx,idx);}
    code.scrollTop=(n-1)*23; code.scrollLeft=0;
    sync(); cursor();
  }
  function thumbs() {
    $('strip').replaceChildren();
    $('count').textContent=stack.cards.length;
    stack.cards.forEach((c,i)=>{
      const b=document.createElement('button');
      b.className='card'; b.dataset.name=c.name;
      b.title='Inspect '+c.name+' · '+c.duration+' ms';
      b.innerHTML='<div class="mini"><canvas></canvas></div><span><em></em><b></b></span>';
      b.querySelector('b').textContent=c.name;
      b.querySelector('em').textContent=String(i+1).padStart(2,'0');
      const canvas=b.querySelector('canvas');
      canvas.width=stack.width; canvas.height=stack.height;
      draw(canvas,Raster.render(stack,vm?Runtime.view(c):c,c.duration,{noFade:true}));
      b.onclick=()=>{if(!valid||debounce)return;selectCard(c.name);goLine(c.line,false);};
      $('strip').append(b);
    });
  }
  function sync() {
    $('highlight').style.transform='translate('+-code.scrollLeft+'px,'+-code.scrollTop+'px)';
    $('numbers').style.transform='translateY('+-code.scrollTop+'px)';
  }
  function cursor() {
    const before=code.value.slice(0,code.selectionStart);
    $('position').textContent='Ln '+before.split('\n').length+'  Col '+(before.length-before.lastIndexOf('\n'));
  }
  function highlight() {
    const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    const rows=code.value.split('\n');
    $('numbers').textContent=rows.map((_,i)=>i+1).join('\n');
    $('highlight').innerHTML=rows.map((row,i)=>{
      const result=esc(row).replace(/"(?:\\.|[^"\\])*"?|#.*|\^[a-z][a-z0-9_]*|\b\d{4}-\d{2}-\d{2}\b|\b\d+\b|\b(?:publication|edition|from|until|bloc|source|retired|article|section|tag|revision|include|see|tour|template|photo|audio|movie|chapter|place|heading|caption|require|receipt|theme|at|play|media|background|use|field|hotspot|set|on|start|enter|leave|click|put|into|if|then|else|repeat|times|with|exit|next|command|function|return|call|local|global|cardvar|yes|no|enable|disable|move|not|and|or|mod|stack|size|palette|layer|end|card|text|line|box|frame|plot|show|hide|wait|clear|fade|in|out|button|go|to|open|close|live|visual|dissolve|checkerboard|venetian|blinds|wipe|iris|barn|door|left|right|up|down)\b/gi, token=>{
        const cls=token[0]==='#'?'comment':token[0]==='"'?'lit':/^[\^\d]/.test(token)?'num':'cmd';
        return '<span class="'+cls+'">'+token+'</span>';
      });
      return !valid&&issue?.line===i+1?'<span class="err">'+(result||' ')+'</span>':result;
    }).join('\n')+'\n';
    sync();cursor();
  }
  function filename() {
    if (docKind==='reference') return (refDoc?.name||'reference')+'.ctp';
    if (docKind==='publication') return (pubDoc?.id||'publication')+'.ct';
    return (stack?.name||'draft')+'.ct';
  }
  function clearPubStage() {
    pubMount?.destroy?.();
    pubMount=null;
    $('pubStage').replaceChildren();
    $('pubStage').hidden=true;
    $('screenWrap').hidden=false;
  }
  function pubThumbs(items,onPick) {
    $('strip').replaceChildren();
    $('count').textContent=items.length;
    items.forEach((item,i)=>{
      const b=document.createElement('button');
      b.className='card'; b.dataset.name=item.id;
      b.title=item.title;
      const mini=document.createElement('div');mini.className='pub-mini';
      const head=document.createElement('div');head.textContent=item.badge;
      const sub=document.createElement('small');sub.textContent=item.sub;
      mini.append(head);mini.append(sub);
      const span=document.createElement('span');
      const em=document.createElement('em');em.textContent=String(i+1).padStart(2,'0');
      const label=document.createElement('b');label.textContent=item.title;
      span.append(em);span.append(label);
      b.append(mini);b.append(span);
      b.onclick=()=>{if(!valid||debounce)return;onPick(item);};
      $('strip').append(b);
    });
  }
  function compile(reset=false) {
    clearTimeout(debounce); debounce=0;
    stop();hideExit();
    const old=reset?null:state?.card.name;
    const isRef=typeof Reference!=='undefined'&&Reference.is(code.value);
    const isPub=!isRef&&typeof Publication!=='undefined'&&Publication.is(code.value);
    try {
      if (isRef) {
        const compiled=Reference.compile(code.value,{file:'studio.ctp'});
        docKind='reference';refDoc=compiled;pubDoc=null;stack=null;vm=null;
        issue=compiled.unusedSources.length?{line:1,message:'Unused sources: '+compiled.unusedSources.join(', ')}:null;
        valid=true;
      } else if (isPub) {
        const compiled=Publication.compile(code.value);
        docKind='publication';pubDoc=compiled;refDoc=null;stack=null;vm=null;
        issue=null;valid=true;
      } else {
        const compiled=Language.compile(code.value);
        if(compiled.version===2)compiled.cards.forEach(Runtime.view);
        docKind='stack';stack=compiled;refDoc=null;pubDoc=null;
        issue=stack.warnings[0];
        valid=true;
      }
    } catch (e) {
      const isDiag=e instanceof Language.Diagnostic||(typeof Reference!=='undefined'&&e instanceof Reference.Diagnostic)||(isPub&&e instanceof Error);
      if (!isDiag) throw e;
      issue=e; valid=false;
    }
    $('feedback').textContent=issue?(valid?'Line '+issue.line+' · '+issue.message:issue.message):'Compiled';
    $('feedback').className=valid?(issue?'warning':''):'error';
    $('feedback').title=issue?'Jump to source line':'Click to compile again';
    $('filename').textContent=filename()+(dirty?' *':'');
    $('stale').hidden=valid;
    $('actions').inert=!valid;
    $('export').disabled=!valid;
    $('exportCwic').hidden=docKind!=='stack';
    $('exportFrames').hidden=docKind!=='stack';
    $('exportOffline').hidden=docKind==='stack';
    for (const id of ['palette','restart','play','browse','editMode','scriptMode','inspect']) $(id).disabled=!valid||docKind!=='stack';
    $('time').disabled=true;
    highlight();
    if (!valid) {selection=null;$('addHandler').disabled=true;linkBar();if(docKind==='stack')playUI();return;}
    if (docKind!=='stack') {mode='browse';selection=null;modes();}

    if (docKind==='reference') {
      clearPubStage();
      $('screenWrap').hidden=true;
      $('pubStage').hidden=false;
      $('dimensions').textContent=refDoc.editions.length+' ed · '+refDoc.articles.length+' art';
      $('cardInfo').textContent=refDoc.name+' · reference';
      $('swatches').innerHTML='';
      $('clock').textContent=refState.date||Reference.dateText(Reference.dates(refDoc,refState.bloc)[0]||0);
      pubMount=ReferenceReader.mount($('pubStage'),refDoc,{
        date:refState.date,bloc:refState.bloc,
        onState:s=>{refState={date:s.dateText,bloc:s.bloc};$('clock').textContent=s.dateText;},
        onSelectArticle:a=>{goLine(a.line,false);},
        onJumpLine:ln=>{goLine(ln,true);},
      });
      pubThumbs(refDoc.articles.map(a=>({
        id:a.name,title:a.title,line:a.line,
        badge:'#'+a.id+(a.tag?' · '+a.tag:''),
        sub:a.revisions.length+' rev'+(a.section?' · '+a.section:''),
      })),item=>{
        goLine(item.line,false);
        pubMount?.open(item.id);
      });
      return;
    }

    if (docKind==='publication') {
      clearPubStage();
      $('screenWrap').hidden=true;
      $('pubStage').hidden=false;
      $('dimensions').textContent='800 × 476';
      $('cardInfo').textContent=pubDoc.id+' · publication';
      $('swatches').innerHTML='';
      $('clock').textContent=pubDoc.articles.length+' articles';
      pubMount=Reader.mount($('pubStage'),pubDoc,{},{
        page:p=>{$('cardInfo').textContent=p.id+' · '+p.section;},
      });
      pubThumbs(pubDoc.articles.map(a=>({
        id:a.id,title:a.title,line:a.line,
        badge:a.id,sub:a.section||'Article',
      })),item=>{
        goLine(item.line,false);
        pubMount?.session?.go(item.id);
        pubMount?.render?.();
      });
      return;
    }

    clearPubStage();
    state=null;
    screen.width=stack.width;screen.height=stack.height;
    $('dimensions').textContent=stack.width+' × '+stack.height;
    $('palette').value=stack.palette;
    $('swatches').innerHTML=Language.palettes[stack.palette].map(c=>'<i style="background:'+c+'"></i>').join('');
    vm=stack.version===2?Runtime.create(stack):null;
    thumbs(); fit();
    if(vm)return selectCard(stack.cards.find(c=>c.name===old)?.name||stack.cards[0].name);
    path=Language.route(stack);
    if (old && stack.cards.some(c=>c.name===old) && old!==path.cards.at(-1).card.name) selectCard(old);
    else {now=path.duration;paint();}
  }
  $('feedback').onclick=()=>issue?goLine(issue.line):compile();
  code.onscroll=sync;
  code.oninput=()=>{undo=[];redo=[];selection=null;$('addHandler').disabled=true;linkBar();dirty=true;stop();highlight();clearTimeout(debounce);debounce=setTimeout(()=>compile(),140);};
  document.addEventListener('selectionchange',cursor);
  code.addEventListener('keydown',e=>{
    if (e.key==='Tab'&&!e.shiftKey) {
      e.preventDefault();code.setRangeText('  ',code.selectionStart,code.selectionEnd,'end');code.oninput();
    }
  });
  $('palette').onchange=()=>{
    undo=[];redo=[];
    const re=/^[ \t]*PALETTE[ \t]+\w+/im;
    const command='PALETTE '+$('palette').value;
    const top=code.scrollTop;
    code.value=re.test(code.value)?code.value.replace(re,command):code.value.replace(/^[ \t]*STACK\b.*/im,s=>s+'\n'+command);
    code.scrollTop=top;
    dirty=true;compile();
  };
  function loadSource(s) {
    if (dirty&&!confirm('Replace unsaved source? Save a copy first if you want to keep it.')) return;
    undo=[];redo=[];mode='browse';eol=s.match(/\r\n?|\n/)?.[0]||'\n';bom=s.startsWith('\uFEFF')?'\uFEFF':'';
    code.value=s.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n'); code.scrollTop=0; code.scrollLeft=0;
    code.setSelectionRange(0,0);
    dirty=false;compile(true);
  }
  function download(name,content,kind) {
    const url=URL.createObjectURL(new Blob([content],{type:kind}));
    const a=document.createElement('a');
    a.href=url;a.download=name;document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  }
  $('save').onclick=()=>{
    if (debounce) compile();
    download(filename(),bom+code.value.replace(/\n/g,eol),'text/plain;charset=utf-8');
    dirty=false;$('filename').textContent=filename();
  };
  $('open').onclick=()=>$('picker').click();
  $('picker').onchange=async()=>{
    const file=$('picker').files[0];
    $('picker').value='';
    if (!file) return;
    if (file.size>524288) return notify('Choose a .ct or .ctp file under 512 KiB.');
    try {loadSource(new TextDecoder('utf-8',{ignoreBOM:true}).decode(await file.arrayBuffer()));} catch(e) {notify(e.message);}
  };
  function menus() {
    for (const [id,panel] of [['export','choices'],['file','stacks']]) {
      $(panel).hidden=true; $(id).setAttribute('aria-expanded','false');
    }
  }
  document.addEventListener('click',e=>{
    const button=e.target.closest('button');
    const panel=button===$('file')?'stacks':button===$('export')?'choices':null;
    const show=panel&&$(panel).hidden;
    menus();
    if (show) {
      $(panel).hidden=false;button.setAttribute('aria-expanded','true');
    }
    if (button?.dataset.example) loadSource(demos[button.dataset.example]);
    const kind=button?.dataset.kind;
    if (kind) {
      if (debounce) compile();
      if (!valid) return;
      try {
        if (kind==='json') {
          if (docKind==='reference') {
            download(refDoc.name+'.json',JSON.stringify({...refDoc,retired:[...refDoc.retired].sort((a,b)=>a-b)},null,2)+'\n','application/json');
          } else if (docKind==='publication') {
            download(pubDoc.id+'.json',JSON.stringify({...pubDoc,index:Object.fromEntries(pubDoc.index),cast:Object.fromEntries(pubDoc.cast),templates:Object.fromEntries(pubDoc.templates)},null,2)+'\n','application/json');
          } else {
            download(stack.name+'.json',JSON.stringify(stack,null,2)+'\n','application/json');
          }
        } else if (kind==='offline') {
          if (docKind==='reference') {
            const html=ReferenceReader.offlineHtml(code.value,{file:filename(),referenceJs:OFFLINE_CORE.ref,readerJs:OFFLINE_CORE.refReader});
            download(refDoc.name+'-reader.html',html,'text/html;charset=utf-8');
          } else if (docKind==='publication') {
            const safe=v=>JSON.stringify(v).replace(/</g,'\\u003c');
            const html='<!doctype html><html><meta charset="utf-8"><title>'+pubDoc.title.replace(/</g,'&lt;')+'</title><style>'+OFFLINE_CORE.playerCss+'body{margin:0;display:grid;place-content:center;min-height:100vh;background:#091221}</style><main></main><script>'+OFFLINE_CORE.pub+'\n'+OFFLINE_CORE.player+'\nconst doc=Publication.compile('+safe(code.value)+');Reader.mount(document.querySelector("main"),doc,{});<'+'/script></html>';
            download(pubDoc.id+'-reader.html',html,'text/html;charset=utf-8');
          }
        } else {
          const compiled=Targets.lower(stack,kind);
          if(stack.version===2&&compiled.warnings.length&&!confirm(compiled.warnings.map(w=>w.message).join('\n')+'\nContinue?'))return;
          download(stack.name+'-'+kind+'.zip',Binary.zip(Exporter[kind](compiled,code.value)),'application/zip');
        }
      } catch(e) {notify(e.message);}
    }
  });
  $('guide').onclick=()=>$('help').showModal();
  $('dismiss').onclick=()=>$('help').close();
  document.addEventListener('keydown',e=>{
    if ($('help').open) return;
    if (e.key==='Escape') {menus();hideExit();if(mode==='edit'&&selection)cancelLink();}
    if (e.ctrlKey||e.metaKey) {
      if (e.key==='Enter') { e.preventDefault();restart(); }
      if (e.key.toLowerCase()==='s') {e.preventDefault();$('save').click();}
    }
  });
  window.addEventListener('beforeunload',e=>{ if(dirty) {e.preventDefault();e.returnValue='';} });
  loadSource(demos.encyclopedia);
})();
