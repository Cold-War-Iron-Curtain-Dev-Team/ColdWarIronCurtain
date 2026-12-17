'use strict';
(() => {
  const $=id=>document.getElementById(id);
  const code=$('code'), screen=$('screen'), stage=document.querySelector('.stage');
  const ctx=screen.getContext('2d',{alpha:false});
  let stack,path,now=0,state,playing=false,base=0,raf=0,valid=true,issue,dirty=false,debounce,toastTimer;
  const clocks=v=>(v/1000).toFixed(2);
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
    $('playSymbol').setAttribute('href',playing?'#pauseIcon':'#playIcon');
    $('playText').textContent=playing?'Pause':now<path.duration?'Play':'Run';
    $('play').title=playing?'Pause playback':now<path.duration?'Play current path':'Run stack from first card';
    $('time').max=path.duration||1;
    $('time').disabled=!path.duration;
    $('time').value=now;
    $('clock').textContent=clocks(now)+' / '+clocks(path.duration)+' s';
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
      if (done && !transition) for (const b of card.buttons) {
        const el=document.createElement('button');
        el.setAttribute('aria-label',b.text);
        el.title=b.text;
        Object.assign(el.style,{left:100*b.x/stack.width+'%',top:100*b.y/stack.height+'%',
          width:100*b.w/stack.width+'%',height:100*b.h/stack.height+'%'});
        el.onclick=()=>navigate(b.action);
        $('actions').append(el);
      }
    }
    playUI();
  }
  function stop() {cancelAnimationFrame(raf); playing=false;}
  function hideExit() {
    $('handoff').hidden=true;
    $('actions').inert=false;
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
    if (valid) selectCard(stack.cards[0].name,true);
  }
  $('play').onclick=()=>{
    if (debounce) compile();
    if (!valid) return;
    if (playing) {stop();playUI();}
    else if (now===path.duration) restart();
    else resume();
  };
  $('restart').onclick=restart;
  $('return').onclick=hideExit;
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
      draw(canvas,Raster.render(stack,c,c.duration,{noFade:true}));
      b.onclick=()=>{selectCard(c.name);goLine(c.line,false);};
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
      const result=esc(row).replace(/"(?:\\.|[^"\\])*"?|#.*|\b\d+\b|\b(?:stack|size|palette|layer|end|card|text|line|box|frame|plot|show|hide|wait|clear|fade|in|out|button|go|to|open|close|live|visual|dissolve|checkerboard|venetian|blinds|wipe|iris|barn|door|left|right|up|down)\b/gi, token=>{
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
      stack=Language.compile(code.value);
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
    if (!valid) {playUI();return;}
    state=null;
    screen.width=stack.width;screen.height=stack.height;
    $('dimensions').textContent=stack.width+' × '+stack.height;
    $('palette').value=stack.palette;
    $('swatches').innerHTML=Language.palettes[stack.palette].map(c=>'<i style="background:'+c+'"></i>').join('');
    thumbs(); fit();
    path=Language.route(stack);
    if (old && stack.cards.some(c=>c.name===old) && old!==path.cards.at(-1).card.name) selectCard(old);
    else {now=path.duration;paint();}
  }
  $('feedback').onclick=()=>issue?goLine(issue.line):compile();
  code.onscroll=sync;
  code.oninput=()=>{dirty=true;stop();highlight();clearTimeout(debounce);debounce=setTimeout(()=>compile(),140);};
  document.addEventListener('selectionchange',cursor);
  code.addEventListener('keydown',e=>{
    if (e.key==='Tab'&&!e.shiftKey) {
      e.preventDefault();code.setRangeText('  ',code.selectionStart,code.selectionEnd,'end');code.oninput();
    }
  });
  $('palette').onchange=()=>{
    const re=/^[ \t]*PALETTE[ \t]+\w+/im;
    const command='PALETTE '+$('palette').value;
    const top=code.scrollTop;
    code.value=re.test(code.value)?code.value.replace(re,command):code.value.replace(/^[ \t]*STACK\b.*/im,s=>s+'\n'+command);
    code.scrollTop=top;
    dirty=true;compile();
  };
  function loadSource(s) {
    if (dirty&&!confirm('Replace unsaved source? Save a copy first if you want to keep it.')) return;
    code.value=s.replace(/^\uFEFF/,''); code.scrollTop=0; code.scrollLeft=0;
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
    download(filename(),code.value,'text/plain;charset=utf-8');
    dirty=false;$('filename').textContent=filename();
  };
  $('open').onclick=()=>$('picker').click();
  $('picker').onchange=async()=>{
    const file=$('picker').files[0];
    $('picker').value='';
    if (!file) return;
    if (file.size>131072) return notify('Choose a .ct file under 128 KiB.');
    try {loadSource(await file.text());} catch(e) {notify(e.message);}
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
        else download(stack.name+'-'+kind+'.zip',Binary.zip(Exporter[kind](stack,code.value)),'application/zip');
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
  loadSource(demos.market);
})();
