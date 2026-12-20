'use strict';
// Shared reader for the custom editor, playback window and offline publication.
const Reader=(()=>{
  function el(tag,parent,text,style={}){
    const node=document.createElement(tag);
    if(text!==undefined)node.textContent=text;
    Object.assign(node.style,style);parent.append(node);return node;
  }
  const btn=(host,label,action)=>{const b=el('button',host,label);b.onclick=action;return b;};
  function pos(n,o){Object.assign(n.style,{position:'absolute',left:o.x+'px',top:o.y+'px',width:o.w+'px',height:o.h+'px'});}
  function mount(host,doc,media,options={}){
    const session=Publication.session(doc,options.saved),stage=el('div',host),parts=new Map();
    stage.className='reader';
    let epoch=0,clock=0,timers=[],comparison,playing=false,slide,reduced=options.saved?.reduced||false;
    function save(){options.save?.({...session.save(),reduced});}
    function reset(){
      epoch++;
      timers.forEach(clearTimeout);timers=[];clearTimeout(slide);
      for(const m of stage.querySelectorAll?.('audio,video')||[]){m.pause();m.removeAttribute('src');m.load();}
      parts.clear();stage.replaceChildren();
    }
    function info(msg){options.status?.(msg);let n=stage.querySelector('.notice')||el('div',stage);n.className='notice';n.textContent=msg;timers.push(setTimeout(()=>n.remove(),3200));}
    function follow(k){
      if(!session.go(k)){info('Visit all required exhibits first.');return;}
      render();
    }
    function compare(k){
      if(!session.unlocked(k)){info('Visit all required exhibits first.');return;}
      comparison?.remove();comparison=el('div',stage);comparison.className='compare';
      const article=doc.index.get(k),bar=el('b',comparison,article.title);
      bar.onpointerdown=e=>{
        const x=comparison.offsetLeft-e.clientX,y=comparison.offsetTop-e.clientY;
        bar.setPointerCapture(e.pointerId);
        bar.onpointermove=v=>{comparison.style.left=Math.max(0,Math.min(380,x+v.clientX))+'px';comparison.style.top=Math.max(0,Math.min(200,y+v.clientY))+'px';};
        bar.onpointerup=()=>bar.onpointermove=null;
      };
      btn(comparison,'Replace page',()=>follow(k));btn(comparison,'Close',()=>comparison.remove());
      for(const o of article.objects){
        if(o.runs)el('p',comparison,Publication.links(o.value).map(r=>r.text).join(''));
        if(doc.cast.get(o.value)?.kind==='PHOTO')el('img',comparison,undefined,{width:'220px'}).src=media[o.value]?.src||'';
      }
    }
    function picture(o,box,a){
      const m=doc.cast.get(o.value);
      if(!a){box.textContent='Missing '+o.value;return;}
      if(m.kind==='PHOTO'){
        const img=el('img',box);img.src=a.src;img.alt=m.credit;
        img.onclick=()=>{
          const frame=el('div',stage);frame.className='loupe';
          btn(frame,'Close',()=>frame.remove());
          const big=el('img',frame);big.src=a.src;big.style.width='100%';
          big.onclick=()=>big.style.width=big.style.width==='100%'?'200%':'100%';
        };return;
      }
      const movie=m.kind==='MOVIE',v=el(movie?'video':'audio',box);
      v.src=a.src;v.controls=true;v.preload='metadata';v.title=m.credit;
      if(a.poster)v.poster=a.poster;
      v.onerror=()=>info('Cannot decode '+m.id+'. Reimport the media.');
      const start=()=>v.play().catch(()=>info('Press Play to start '+m.id));
      v.onended=()=>fire('ENDED');
      if(!movie)return;
      const controls=el('div',box);controls.className='transport';
      btn(controls,'■',()=>{v.pause();v.currentTime=0;});
      btn(controls,'↺',()=>{v.currentTime=0;start();});
      for(const dir of [-1,1])btn(controls,dir<0?'|◀':'▶|',()=>{v.pause();v.currentTime=Math.max(0,v.currentTime+dir/24);});
      for(const [i,ch] of m.chapters.entries()){
        const b=btn(controls,i+1,()=>{v.currentTime=ch.ms/1000;start();});b.title=ch.title;
      }
      const sub=el('span',box);sub.className='sub';
      btn(controls,'CC',()=>sub.hidden=!sub.hidden);
      let previous;
      v.ontimeupdate=()=>{
        const ch=m.chapters.filter(c=>c.ms<=v.currentTime*1000).at(-1);
        sub.textContent=ch?.caption||'';
        if(previous!==ch){previous=ch;fire('CHAPTER');}
      };
    }
    function execute(c,silent=false){
      const target=parts.get(c.target);
      if(c.op==='GO'){if(!silent)follow(c.target);return;}
      if(c.op==='PLAY'){
        if(silent)return;
        let audio=parts.get('@'+c.target)?.querySelector('audio,video');
        if(!audio){audio=el('audio',stage);audio.src=media[c.target]?.src;audio.onended=()=>fire('ENDED');}
        audio.play().catch(()=>info('Press Play to hear the recording.'));return;
      }
      if(!target)return;
      if(['SHOW','HIDE'].includes(c.op)){target.style.visibility=c.op==='SHOW'?'visible':'hidden';return;}
      const [a,b,ms]=c.args;
      target.style.transition=silent||reduced?'none':'all '+(ms??b)+'ms linear';
      if(c.op==='MOVE')Object.assign(target.style,{left:a+'px',top:b+'px'});
      if(c.op==='OPACITY')target.style.opacity=a/100;
    }
    function fire(event){
      const token=epoch;
      for(const c of session.page.cues)if(c.event===event&&token===epoch)execute(c);
    }
    function render(edit=options.edit,at=0){
      reset();const token=epoch,p=session.page;
      clock=performance.now();
      const sheet=el('div',stage);sheet.className='sheet';
      el('div',sheet,doc.title+'   /   '+p.section).className='section';
      el('h1',sheet,p.title);
      if(p.receipt)el('small',sheet,'Campaign data available in CWIC').className='campaign';
      for(const o of p.objects){
        const box=el('div',sheet);pos(box,o);box.dataset.object=o.id;box.className='object '+o.kind;parts.set(o.id,box);
        if(o.kind==='BOX')box.style.background=o.value;
        if(o.runs){
          for(const r of o.runs){
            const word=el(r.to?'button':'span',box,r.text,{position:'absolute',left:r.x-o.x+'px',top:r.y-o.y+'px'});
            if(r.to){word.className='link';word.onclick=()=>{fire('LINK');if(epoch===token)compare(r.to);};}
          }
        }else if(o.to){
          const b=btn(box,o.kind==='HOTSPOT'?'':o.value,()=>{fire('LINK');if(epoch===token)follow(o.to);});
          b.className='target';b.disabled=!session.unlocked(o.to);
        }else if(o.kind==='PLACE'){parts.set('@'+o.value,box);picture(o,box,media[o.value]);}
        if(edit){box.className+=' editable';options.edit?.(box,o);}
      }
      const bottom=el('div',sheet);bottom.className='navigation';
      function nav(name,fn){const b=btn(bottom,name,()=>{if(fn()===false){info('Visit all four exhibits first.');playing=false;return;}render();});b.disabled=!!edit;}
      nav('Home',session.home);nav('Back',session.back);nav('Forward',session.forward);
      nav('◀',()=>session.next(-1));nav('Next ▶',()=>session.next());
      nav(playing?'Pause slides':'Slide show',()=>{playing=!playing;});
      const mark=btn(bottom,session.bookmarks.has(p.id)?'Unmark':'Mark',()=>{session.mark();save();render();});mark.disabled=!!edit;
      const menu=el('select',bottom);menu.disabled=!!edit;menu.title='Contents, tours, bookmarks and credits';
      const addOpt=(label,val)=>{const opt=el('option',menu,label);opt.value=val;};
      addOpt('Contents…','');
      for(const t of doc.tours)addOpt('Tour / '+t.title,'@'+t.id);
      for(const a of doc.articles)addOpt((session.bookmarks.has(a.id)?'★ ':'')+a.title,a.id);
      addOpt('Sources and credits','#');
      menu.onchange=()=>{
        const v=menu.value;menu.value='';
        if(v==='#'){
          const pane=el('div',stage);pane.className='loupe';btn(pane,'Close',()=>pane.remove());
          for(const s of doc.sources)el('p',pane,s.text);
          for(const m of doc.cast.values())el('p',pane,m.credit+' · '+m.rights);
        }else if(v.startsWith('@')){session.start(v.slice(1));render();}else if(v)follow(v);
      };
      btn(bottom,reduced?'FX off':'FX on',()=>{reduced=!reduced;save();render();});
      if(edit){for(const cue of p.cues)if(cue.event==='time'&&cue.at<=at)execute(cue,true);return;}
      const states={wipe:{clipPath:'inset(0 100% 0 0)'},iris:{clipPath:'circle(0%)'},barn:{clipPath:'inset(0 50%)'},
        push:{transform:'translateX(100%)'},slide:{transform:'translateY(-100%)'},zoom:{transform:'scale(.15)'},page:{transform:'perspective(900px) rotateY(-88deg)'},filmstrip:{transform:'translateY(100%)',filter:'blur(4px)'}};
      if(!reduced&&p.visual.effect!=='cut'&&typeof sheet.animate==='function'){
        const {effect,ms}=p.visual;
        if(['blinds','dissolve','checkerboard'].includes(effect)){
          const count=effect==='blinds'?12:80;
          for(let i=0;i<count;i++){
            const tile=el('div',sheet,undefined,{background:'#101b30',pointerEvents:'none'});
            pos(tile,count===12?{x:0,y:i*40,w:800,h:40}:{x:i%10*80,y:Math.floor(i/10)*60,w:80,h:60});
            const delay=effect==='checkerboard'?((i+Math.floor(i/10))%2)*ms/2:effect==='dissolve'?((i*37)%80)*ms/100:0;
            tile.animate([{opacity:1},{opacity:0,transform:effect==='blinds'?'scaleY(0)':'none'}],{duration:ms-delay,delay,fill:'forwards'}).onfinish=()=>tile.remove();
          }
        }else sheet.animate([states[effect]||{opacity:0},{}],{duration:ms,easing:'ease-out'});
      }
      save();options.page?.(p);fire('VISIT');
      for(const cue of p.cues)if(cue.event==='time')timers.push(setTimeout(()=>{if(token===epoch)execute(cue);},cue.at));
      if(playing)slide=setTimeout(()=>{if(token!==epoch)return;if(session.tour?.route.at(-1)===p.id||!session.next())playing=false;render();},8000);
    }
    if(options.article)session.go(options.article);
    render(options.edit,options.at);
    return {session,render,stage,elapsed:()=>performance.now()-clock,destroy(){reset();stage.remove();}};
  }
  return {mount,el,btn,pos};
})();
