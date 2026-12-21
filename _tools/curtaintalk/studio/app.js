'use strict';
(() => {
  const $=id=>document.getElementById(id);
  const code=$('code'), screen=$('screen'), stage=document.querySelector('.stage');
  const ctx=screen.getContext('2d',{alpha:false});
  let stack,path,now=0,state,playing=false,base=0,raf=0,valid=true,issue,dirty=false,debounce,toastTimer;
  const clocks=v=>(v/1000).toFixed(2);
  let vm,scriptMode=false,selection,lastTick,undo=[],redo=[],eol='\n',bom='';
  function picks(){
    selection=null;$('addHandler').disabled=true;
    $('browse').setAttribute('aria-pressed',String(!scriptMode));
    $('scriptMode').setAttribute('aria-pressed',String(scriptMode));
    $('undoEdit').disabled=!valid||!undo.length;
    $('redoEdit').disabled=!valid||!redo.length;
    if(!scriptMode||!valid||!state)return;
    $('actions').replaceChildren();
    const c=state.card;
    for(const o of ScriptEdit.objects(c)){
      const h=ScriptEdit.handler(c,o);
      hit(o,()=>{
        if(debounce||!valid)return;
        selection={source:code.value,card:c.name,line:o.line};
        $('addHandler').disabled=!!h;
        goLine(h?.line||o.line);
        $('cardInfo').textContent=c.name+' · '+(o.name||o.text)+' · line '+(h?.line||o.line);
      },true);
    }
  }
  function hit(o,handler,pick=false){
    const el=document.createElement('button');
    const label=(pick?'Script · ':'')+(o.text||o.name||o.key);
    el.setAttribute('aria-label',label);el.title=label;
    if(pick)el.className='pick';
    Object.assign(el.style,{left:100*o.x/stack.width+'%',top:100*o.y/stack.height+'%',
      width:100*o.w/stack.width+'%',height:100*o.h/stack.height+'%'});
    el.onclick=()=>{if(valid&&!debounce)handler();};
    $('actions').append(el);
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
      else if(!scriptMode)navigate(info.action,true);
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
    if(!valid)return;
    stop();hideExit();scriptMode=value;
    if(vm)attempt(displayProgram);
    else{state=null;paint();picks();}
  }
  $('browse').onclick=()=>setMode(false);
  $('scriptMode').onclick=()=>setMode(true);
  $('stopRun').onclick=()=>{
    stop();vm?.stop();hideExit();scriptMode=true;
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
    picks();goLine(point.line);
  }
  $('addHandler').onclick=()=>{
    if(!valid||!selection||debounce)return;
    try{
      const change=ScriptEdit.add(code.value,selection);
      undo.push(savePoint());redo=[];applyPoint(change);
    }catch(e){notify(e.message);}
  };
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
    if(run)scriptMode=false;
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
    scriptMode=false;
    if (valid) selectCard(stack.cards[0].name,true);
  }
  $('play').onclick=()=>{
    if (debounce) compile();
    if (!valid) return;
    if (playing) {stop();playUI();}
    else if(vm?.busy){scriptMode=false;attempt(playProgram);}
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
      const result=esc(row).replace(/"(?:\\.|[^"\\])*"?|#.*|\b\d+\b|\b(?:background|use|field|hotspot|set|on|start|enter|leave|click|put|into|if|then|else|repeat|times|with|exit|next|command|function|return|call|local|global|cardvar|yes|no|enable|disable|move|not|and|or|mod|stack|size|palette|layer|end|card|text|line|box|frame|plot|show|hide|wait|clear|fade|in|out|button|go|to|open|close|live|visual|dissolve|checkerboard|venetian|blinds|wipe|iris|barn|door|left|right|up|down)\b/gi, token=>{
        const cls=token[0]==='#'?'comment':token[0]==='"'?'lit':/^\d/.test(token)?'num':'cmd';
        return '<span class="'+cls+'">'+token+'</span>';
      });
      return !valid&&issue?.line===i+1?'<span class="err">'+(result||' ')+'</span>':result;
    }).join('\n')+'\n';
    sync();cursor();
  }
  function filename() {return (stack?.name||'draft')+'.ct';}
  function compile(reset=false) {
    clearTimeout(debounce); debounce=0;
    stop();hideExit();
    const old=reset?null:state?.card.name;
    try {
      const compiled=Language.compile(code.value);
      if(compiled.version===2)compiled.cards.forEach(Runtime.view);
      stack=compiled;
      issue=stack.warnings[0];
      valid=true;
    } catch (e) {
      if (!(e instanceof Language.Diagnostic)) throw e;
      issue=e; valid=false;
    }
    $('feedback').textContent=issue?(valid?'Line '+issue.line+' · '+issue.message:issue.message):'Compiled';
    $('feedback').className=valid?(issue?'warning':''):'error';
    $('feedback').title=issue?'Jump to source line':'Click to compile again';
    $('filename').textContent=filename()+(dirty?' *':'');
    $('stale').hidden=valid;
    $('actions').inert=!valid;
    for (const id of ['export','palette','restart','play']) $(id).disabled=!valid;
    highlight();
    if (!valid) {selection=null;$('addHandler').disabled=true;playUI();return;}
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
  code.oninput=()=>{undo=[];redo=[];selection=null;$('addHandler').disabled=true;dirty=true;stop();highlight();clearTimeout(debounce);debounce=setTimeout(()=>compile(),140);};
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
    undo=[];redo=[];scriptMode=false;eol=s.match(/\r\n?|\n/)?.[0]||'\n';bom=s.startsWith('\uFEFF')?'\uFEFF':'';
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
    if (file.size>131072) return notify('Choose a .ct file under 128 KiB.');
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
        if (kind==='json') download(stack.name+'.json',JSON.stringify(stack,null,2)+'\n','application/json');
        else {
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
    if (e.key==='Escape') {menus();hideExit();}
    if (e.ctrlKey||e.metaKey) {
      if (e.key==='Enter') { e.preventDefault();restart(); }
      if (e.key.toLowerCase()==='s') {e.preventDefault();$('save').click();}
    }
  });
  window.addEventListener('beforeunload',e=>{ if(dirty) {e.preventDefault();e.returnValue='';} });
  loadSource(demos.encyclopedia);
})();
