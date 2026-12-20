'use strict';
(()=>{
  const api=acquireVsCodeApi(),prefs=api.getState()||{},P=Publication,{el,btn,pos}=Reader;
  const ui=(className,parent=document.body)=>{const n=el('div',parent);n.className=className;return n;};
  const brand=ui('brand'),title=el('span',brand,'▣  HyperCurtain Multimedia Studio'),menus=ui('bar menus'),tools=ui('bar tools');
  const desk=ui('desktop'),status=ui('bar status'),message=el('div',status,'Loading project…'),location=el('div',status),mode=el('div',status);
  const popup=ui('popup');popup.hidden=true;
  const windows={},panes={},state={media:{},article:'',edit:true,scale:1,at:0,preset:'maximum',source:'',version:0};
  let z=1,player,viewer,model,stack,saved,selected,valid=false,mediaKey,sourceBox,legacyTimer,active,playingAt=0;
  const say=text=>message.textContent=text;
  const send=(op,data={})=>api.postMessage({op,version:state.version,...data});
  const current=()=>model?.index.get(state.article);
  const savePrefs=()=>{prefs.layouts=Object.fromEntries(Object.entries(windows).map(([id,w])=>[id,[w.offsetLeft,w.offsetTop,w.offsetWidth,w.offsetHeight,w.hidden]]).filter(([,r])=>r[2]));api.setState(prefs);};
  function dialog(caption,fields,ok,note=''){
    const d=el('dialog',document.body),bar=ui('title',d);el('span',bar,caption);
    const close=()=>{d.close();d.remove();};btn(bar,'×',close);
    const form=el('form',d),controls={};
    if(note)el('p',form,note);
    for(const [name,value] of Object.entries(fields))controls[name]=field(form,name,value);
    const bottom=el('footer',form);
    if(ok){const cancel=btn(bottom,'Cancel',close);cancel.type='button';}
    const accept=btn(bottom,'OK');accept.type='submit';
    form.onsubmit=e=>{e.preventDefault();close();ok?.(Object.fromEntries(Object.entries(controls).map(([k,n])=>[k,n.value])));};
    d.oncancel=close;d.showModal();Object.values(controls)[0]?.focus();
  }
  function field(parent,label,value){
    const row=el('label',parent,label),list=Array.isArray(value),n=el(list?'select':'input',row);
    if(list){for(const item of [...new Set(value)])n.add(new Option(item,item));}
    else n.value=value;return n;
  }
  function menu(x,y,entries){
    popup.replaceChildren();popup.hidden=false;
    for(const [text,fn] of Object.entries(entries))btn(popup,text,()=>{popup.hidden=true;fn();});
    popup.style.left=Math.max(0,Math.min(innerWidth-popup.offsetWidth,x))+'px';
    popup.style.top=Math.max(0,Math.min(innerHeight-popup.offsetHeight,y))+'px';
  }
  document.addEventListener('pointerdown',e=>{if(!popup.contains(e.target))popup.hidden=true;});
  function raise(w){active?.classList.remove('active');active=w;w.classList.add('active');w.style.zIndex=++z;}
  function show(name){
    const w=windows[name];w.hidden=false;w.classList.remove('mini');raise(w);
    if(name==='Script')script();
    if(name==='Player')play();
    savePrefs();
  }
  function hide(name){windows[name].hidden=true;if(name==='Player')player?.destroy();savePrefs();}
  function layout(){
    const w=desk.clientWidth,h=desk.clientHeight,l=Math.max(154,Math.floor(w*.17)),r=Math.max(202,Math.floor(w*.21)),c=w-l-r-6;
    const a=Math.floor(h*.68);
    return {Project:[0,0,l,a*.48],Cast:[0,a*.48,l,h-a*.48],Stage:[l+3,0,c,a],
      Score:[l+3,a+2,c,h-a-2],Inspector:[w-r,0,r,h],
      Script:[w*.14,18,w*.69,h*.83,true],'Card Map':[60,60,w*.6,h*.62,true],
      'Message Box':[20,h*.42,w*.57,h*.48,true],Player:[10,10,Math.min(842,w-20),Math.min(544,h-20),true],
      Publisher:[w*.22,h*.12,w*.56,h*.73,true]};
  }
  function place(w,[x,y,width,height,hidden]){
    pos(w,{x:Math.max(0,Math.min(x,desk.clientWidth-144)),y:Math.max(0,Math.min(y,desk.clientHeight-45)),w:Math.min(width,desk.clientWidth),h:Math.min(height,desk.clientHeight)});
    w.hidden=!!hidden;
  }
  for(const [name,rect] of Object.entries(layout())){
    const w=windows[name]=ui('win',desk);w.dataset.window=name;place(w,prefs.layouts?.[name]||rect);
    const bar=ui('title',w);el('span',bar,'▣  '+name);
    btn(bar,'_',()=>w.classList.toggle('mini'));
    const max=()=>{const prev=w.restore;w.restore=prev?null:[w.offsetLeft,w.offsetTop,w.offsetWidth,w.offsetHeight];place(w,prev||[0,0,desk.clientWidth,desk.clientHeight]);};
    btn(bar,'□',max);btn(bar,'×',()=>hide(name));bar.ondblclick=max;
    w.onpointerdown=()=>raise(w);
    bar.onpointerdown=e=>{
      if(e.target.tagName==='BUTTON')return;
      const x=w.offsetLeft-e.clientX,y=w.offsetTop-e.clientY;
      bar.setPointerCapture(e.pointerId);
      bar.onpointermove=v=>{w.style.left=Math.max(0,Math.min(desk.clientWidth-110,x+v.clientX))+'px';w.style.top=Math.max(0,Math.min(desk.clientHeight-26,y+v.clientY))+'px';};
      bar.onpointerup=()=>{bar.onpointermove=null;savePrefs();};
    };
    panes[name]=ui('pane',w);
  }
  function arrange(cascade=false){
    let n=0;for(const [key,r] of Object.entries(layout())){
      const w=windows[key];w.classList.remove('mini');w.restore=null;
      place(w,cascade?[n*22,n++*22,desk.clientWidth*.68,desk.clientHeight*.62,w.hidden]:r);
    }
    if(!cascade)player?.destroy();
    raise(windows.Stage);savePrefs();
  }
  function edit(text,raw=false){
    if(!raw&&!valid)return say('Fix the script first.');
    try{
      if(!raw)(P.is(text)?P:Language).compile(text);
      if(text!==state.source)send('edit',{source:text});
    }catch(e){dialog('Cannot apply edit',{},null,e.message);}
  }
  const patch=(o,values)=>edit(P.patch(state.source,state.source,o.line,values));
  const eol=()=>state.source.includes('\r\n')?'\r\n':'\n';
  function insert(text,line=current()?.end){
    if(!model)return say('Use Script to edit stack declarations.');
    const rows=state.source.split(/\r\n?|\n/);rows.splice(line-1,0,text);edit(rows.join(eol()));
  }
  const pages=()=>model?.articles.map(p=>p.id)||[];
  function addPage(){
    dialog('New article',{ID:'article_'+(pages().length+1),Title:'New article'},({ID,Title})=>{
      const s=state.source+eol()+['ARTICLE '+ID+' '+JSON.stringify(Title),'TEXT body 30 100 730 120 "Write your article here."','BUTTON home 30 340 140 38 "Home" '+pages()[0],'END ARTICLE',''].join(eol());
      if(model)edit(s);
    });
  }
  function add(kind,value){
    if(!current())return say('Open a publication first.');
    const key='object_'+(state.source.split('\n').length+1);
    const decl={TEXT:'TEXT '+key+' 45 95 460 72 "New text"',BUTTON:'BUTTON '+key+' 42 246 190 38 "Open" '+pages()[0],
      HOTSPOT:'HOTSPOT '+key+' 40 90 112 64 '+pages()[0],BOX:'BOX '+key+' 40 92 200 90 "#008080"',
      PLACE:'PLACE '+key+' 40 96 240 '+(model.cast.get(value)?.kind==='AUDIO'?36:180)+' '+value};
    selected=key;insert(decl[kind]);
  }
  function pick(o){
    selected=o.id;
    for(const n of panes.Stage.querySelectorAll('.editable'))n.classList.toggle('selected',n.dataset.object===selected);
    inspector(o);
  }
  function handles(box,o){
    const grip=el('div',box);grip.className='grip';
    box.classList.toggle('selected',selected===o.id);
    box.oncontextmenu=e=>{e.preventDefault();pick(o);menu(e.clientX,e.clientY,{Script:()=>show('Script'),Inspector:()=>show('Inspector'),Link:link});};
    box.onpointerdown=e=>{
      if(e.button!==0||!valid)return;
      pick(o);
      if(o.auto)return say('Use Script to edit this automatically positioned item.');
      const rev=state.version,resize=e.target===grip,scale=box.parentElement.getBoundingClientRect().width/800||state.scale;
      let changed=false;
      box.setPointerCapture(e.pointerId);
      const snap=v=>Math.round(v/(prefs.snap?8:1))*(prefs.snap?8:1);
      const v={...o};
      box.onpointermove=b=>{
        const dx=(b.clientX-e.clientX)/scale,dy=(b.clientY-e.clientY)/scale;
        if(Math.abs(dx)+Math.abs(dy)<3&&!changed)return;changed=true;
        if(resize){v.w=Math.min(800-o.x,Math.max(12,snap(o.w+dx)));v.h=Math.min(414-o.y,Math.max(12,snap(o.h+dy)));}
        else{v.x=Math.min(800-o.w,Math.max(0,snap(o.x+dx)));v.y=Math.min(414-o.h,Math.max(62,snap(o.y+dy)));}
        pos(box,v);say(o.id+'   '+v.x+', '+v.y+'   '+v.w+' × '+v.h);
      };
      box.onpointercancel=()=>{box.onpointermove=null;pos(box,o);};
      box.onpointerup=()=>{box.onpointermove=null;pos(box,o);if(rev===state.version&&changed)applyObject(o,{2:v.x,3:v.y,4:v.w,5:v.h});};
    };
  }
  function applyObject(o,values){
    const rev=state.version;
    const apply=()=>rev===state.version?patch(o,values):say('Select again after editing the source.');
    if(o.shared)dialog('Edit shared template',{},apply,'This changes '+model.articles.filter(p=>p.objects.some(v=>v.line===o.line)).length+' articles.');else apply();
  }
  function inspector(o){
    const host=panes.Inspector;host.replaceChildren();
    if(!current())return;
    const page=current(),title=field(host,'Article',page.title);
    btn(host,'Rename',()=>patch(page,{2:title.value}));
    const fx=field(host,'Transition',[page.visual.effect,...P.effects]),ms=field(host,'Time (ms)',page.visual.ms);
    btn(host,'Apply transition',()=>{
      const rows=state.source.split(/\r\n?|\n/),v='VISUAL '+fx.value+' '+ms.value;
      const i=rows.findIndex((row,i)=>i>=page.line&&i<page.end-1&&/^\s*VISUAL\s/.test(row));
      if(i>=0)edit(P.patch(state.source,state.source,i+1,{1:fx.value,2:ms.value}));else insert(v,page.line+1);
    });
    const group=el('fieldset',host);el('legend',group,o?o.kind+' · '+o.id:'Objects');
    if(!o){
      for(const obj of page.objects)btn(group,obj.id,()=>pick(obj));
      el('p',host,'Select an object on the Stage to edit it. Drag its corner to resize.');return;
    }
    if(o.auto){btn(group,'Edit Script',()=>show('Script'));return;}
    const values={};
    for(const [key,i] of Object.entries({X:2,Y:3,Width:4,Height:5}))values[i]=field(group,key,o[['x','y','w','h'][i-2]]);
    if(o.kind!=='HOTSPOT')values[6]=field(group,o.kind==='PLACE'?'Cast':'Value',o.kind==='PLACE'?[o.value,...model.cast.keys()]:o.value);
    if(o.to)values[o.kind==='HOTSPOT'?6:7]=field(group,'Target',[o.to,...pages()]);
    btn(group,'Apply',()=>applyObject(o,Object.fromEntries(Object.entries(values).map(([k,v])=>[k,v.value]))));
    btn(group,'Script…',()=>show('Script'));
    if(o.shared)el('p',group,'Shared template');
    if(o.runs)btn(host,'Inline link…',link);
    btn(host,'Add cue…',cue);
  }
  const object=()=>current()?.objects.find(o=>o.id===selected);
  function link(){
    const o=object();if(!o)return say('Select text or a button.');
    if(o.to||o.runs)dialog('Link to article',o.to?{Target:[o.to,...pages()]}:{Target:pages(),Label:'See also'},v=>{
      applyObject(o,o.to?{[o.kind==='HOTSPOT'?6:7]:v.Target}:{6:o.value+' [['+v.Target+'|'+v.Label+']]'});
    });
  }
  function cue(){
    if(!current())return;
    dialog('Score · insert cue',{Time:state.at,Action:['SHOW','HIDE','MOVE','OPACITY','PLAY','GO'],Target:selected||current().id,Arguments:''},v=>
      insert(('AT '+v.Time+' '+v.Action+' '+v.Target+' '+v.Arguments).trim()),'Time in milliseconds. MOVE takes x, y and duration. OPACITY takes a percentage and duration.');
  }
  function viewerPane(host){
    host.replaceChildren();const frame=ui('viewer',host),film=ui('film',frame);
    const fit=()=>{
      const scale=host===panes.Stage&&prefs.zoom?prefs.zoom:Math.min(frame.clientWidth/800,frame.clientHeight/476);
      if(host===panes.Stage)state.scale=scale;
      film.style.transform='scale('+scale+')';film.style.left=Math.max(0,(frame.clientWidth-800*scale)/2)+'px';film.style.top=Math.max(0,(frame.clientHeight-476*scale)/2)+'px';
      frame.style.overflow='auto';
    };
    host.observer?.disconnect();host.observer=new ResizeObserver(fit);host.observer.observe(frame);fit();return film;
  }
  function play(){
    if(!valid)return say('Resolve the script diagnostic before playback.');
    player?.destroy();
    if(stack)return legacy(panes.Player,true);
    player=Reader.mount(viewerPane(panes.Player),model,state.media,{saved,article:state.article,save:s=>saved=s,status:say});
  }
  function stage(){
    viewer?.destroy();clearTimeout(legacyTimer);
    mode.textContent=state.edit?'Edit':'Browse';location.textContent=state.article+'   '+state.at+' ms';
    if(stack)return legacy(panes.Stage,!state.edit);
    viewer=Reader.mount(viewerPane(panes.Stage),model,state.media,{edit:state.edit?handles:null,at:state.at,article:state.article,
      saved:state.edit?{visited:pages()}:saved,save:s=>saved=s,status:say,page:p=>{state.article=p.id;location.textContent=p.id;}});
  }
  function legacy(host,run){
    const node=viewerPane(host),c=el('canvas',node);
    c.width=stack.width;c.height=stack.height;c.style.width='800px';c.style.height='476px';
    const ctx=c.getContext('2d'),v2=stack.version===2;
    const vm=v2?Runtime.create(stack).start(state.article):null;
    function draw(name){
      const path=!v2&&Language.route(stack,name);
      if(vm)vm.finish();
      const frame=vm?vm.picture():Raster.picture(stack,Language.locate(path,path.duration));
      ctx.putImageData(new ImageData(Raster.rgba(frame,Language.palettes[stack.palette]),c.width,c.height),0,0);
      const card=vm?vm.view():path.cards.at(-1).card;
      location.textContent=card.name;
      c.onclick=e=>{
        const b=card.buttons.find(b=>e.offsetX*c.width/800>=b.x&&e.offsetX*c.width/800<b.x+b.w&&e.offsetY*c.height/476>=b.y&&e.offsetY*c.height/476<b.y+b.h);
        if(!b)return;
        if(!run){show('Script');highlight(b.line);return;}
        if(vm){vm.click(b.key);draw();}else if(b.action.type==='go')draw(b.action.target);else say('Host action: '+b.action.type);
      };
    }
    draw(state.article);
  }
  function highlight(line){
    const i=sourceBox.value.split('\n').slice(0,line-1).join('\n').length+(line>1?1:0);
    sourceBox.focus();sourceBox.setSelectionRange(i,sourceBox.value.indexOf('\n',i)<0?sourceBox.value.length:sourceBox.value.indexOf('\n',i));sourceBox.scrollTop=Math.max(0,(line-4)*18);
  }
  function script(){
    const host=panes.Script;
    if(sourceBox&&sourceBox.value!==sourceBox.initial){say('Apply or discard the open script first.');return;}
    host.replaceChildren();const rev=state.version;
    btn(host,'Apply script',()=>{
      if(rev!==state.version)return say('Source changed. Copy your draft, then Reload.');
      const text=sourceBox.value.replace(/\n/g,eol());sourceBox.initial=sourceBox.value;edit(text,true);
    });
    btn(host,'Reload',()=>{sourceBox=null;script();});
    btn(host,'Open in Antigravity',()=>send('source',{line:object()?.line||current()?.line||1}));
    sourceBox=el('textarea',host);sourceBox.className='code';sourceBox.spellcheck=false;sourceBox.value=state.source;sourceBox.initial=sourceBox.value;
    highlight(object()?.line||current()?.line||1);
  }
  function jump(id){state.article=id;selected=null;state.at=0;refresh();}
  function library(){
    const host=panes.Cast;host.replaceChildren();btn(host,'Import…',()=>send('import'));
    const list=ui('list well',host);
    for(const m of model?.cast.values()||[]){
      const b=btn(list,m.id,()=>cast(m));b.title=m.credit+' · double-click to place';b.ondblclick=()=>add('PLACE',m.id);
      const uri=state.media[m.id];
      if(uri?.poster||m.kind==='PHOTO'&&uri){const i=el('img',b);i.src=uri.poster||uri.src;b.prepend(i);}
      else b.textContent='♫  '+m.id;
    }
  }
  function cast(m){
    const host=panes.Inspector;host.replaceChildren();
    const a=state.media[m.id];
    el('b',host,m.kind+' / '+m.id);
    if(a){
      const preview=el(m.kind==='PHOTO'?'img':m.kind==='AUDIO'?'audio':'video',host,undefined,{width:'100%'});preview.src=a.src;preview.controls=true;
      el('p',host,a.duration+' ms · '+a.bytes+' bytes');
    }
    const credit=field(host,'Credit',m.credit),rights=field(host,'Usage',m.rights),start=field(host,'In (ms)',m.start),end=field(host,'Out (ms)',m.end);
    btn(host,'Apply',()=>{
      const text=P.patch(state.source,state.source,m.line,{3:credit.value,4:rights.value});
      const rows=text.split(/\r\n?|\n/),row=rows[m.line-1],t=P.tokens(row,m.line);
      rows[m.line-1]=row.slice(0,t[4].end)+' '+start.value+' '+end.value+row.slice(t.at(-1).end);edit(rows.join(eol()));
    });
    btn(host,'Place on Stage',()=>add('PLACE',m.id));
    if(m.kind==='MOVIE')btn(host,'Chapter…',()=>dialog('New chapter',{Time:m.chapters.length?state.at:0,Title:'Chapter',Caption:''},v=>
      insert('CHAPTER '+m.id+' '+v.Time+' '+JSON.stringify(v.Title)+' '+JSON.stringify(v.Caption),current().line)));
  }
  function score(){
    const host=panes.Score;host.replaceChildren();
    if(!current())return;
    btn(host,'▶',()=>{state.edit=false;stage();});btn(host,'■',()=>{state.edit=true;state.at=0;stage();});
    btn(host,'+ Cue',cue);
    const time=el('input',host);time.type='range';time.min=0;time.max=Math.max(10000,...current().cues.map(c=>c.at+1000));time.step=50;time.value=state.at;
    time.oninput=()=>{state.at=Number(time.value);state.edit=true;stage();};
    for(const [name,items] of Object.entries({Visual:current().objects.filter(o=>o.kind!=='PLACE'),Media:current().objects.filter(o=>o.kind==='PLACE'),Transition:[current().visual],Script:current().cues})){
      const row=ui('track',host);el('b',row,name);
      for(const o of items){
        const b=btn(row,o.id||o.effect||o.at+' '+o.op,()=>{if(o.id)pick(o);else if(o.op){show('Script');highlight(o.line);}else inspector();});
        const a=state.media[o.value];
        if(a?.wave){const c=el('canvas',row);c.width=160;c.height=24;const ctx=c.getContext('2d');ctx.fillStyle='#9bf0ca';a.wave.forEach((h,i)=>ctx.fillRect(i*2,12-h/12,1,h/6));}
      }
    }
  }
  function refresh(){
    const host=panes.Project;host.replaceChildren();
    btn(host,'+ Article',addPage);btn(host,'Map',()=>show('Card Map'));
    const list=ui('list well',host),map=panes['Card Map'];map.replaceChildren();const graph=ui('map',map);
    for(const p of model?.articles||stack.cards){
      const id=p.id||p.name,b=btn(list,p.title||id,()=>jump(id));b.title=id;if(state.article===id)b.className='active';
      const n=el('div',graph);btn(n,id,()=>{jump(id);show('Stage');});
      for(const k of new Set((p.objects||p.buttons||[]).flatMap(o=>[o.to,o.action?.target,...(o.runs||[]).map(r=>r.to)]).filter(Boolean)))btn(n,'→ '+k,()=>jump(k));
    }
    stage();inspector(object());library();score();if(!windows.Script.hidden)script();
    if(!windows.Player.hidden)play();
  }
  function publish(){
    const host=panes.Publisher;host.replaceChildren();
    el('h3',host,'Publish '+(model?.title||'stack'));
    if(!model){el('p',host,'Use the stack CLI for static and motion packages.');show('Publisher');return;}
    const preset=field(host,'Quality',[state.preset,'maximum','balanced','quality']);
    preset.onchange=()=>{state.preset=preset.value;};
    for(const [key,label] of Object.entries({project:'Portable project',offline:'Offline reader',cwic:'CWIC package',test:'Isolated test'}))
      btn(host,label,()=>{if(valid){say('Preparing '+label+'…');send('publish',{target:key,preset:preset.value});}});
    el('p',host,pages().length+' articles · '+model.cast.size+' media · '+Object.values(state.media).reduce((s,m)=>s+m.bytes,0)+' proxy bytes');
    el('pre',host,'Checking native compatibility…');send('check');show('Publisher');
  }
  const consoleHost=panes['Message Box'],command=field(consoleHost,'Command',''),log=el('pre',consoleHost,'GO article, NEXT, BACK, MARK, INSPECT');
  command.onkeydown=e=>{if(e.key==='Enter')try{
    const [op,key]=command.value.split(/\s+/),vm=viewer.session;
    if(!vm)throw Error('Use publication commands in a publication.');
    if(op.toUpperCase()==='GO')vm.go(key);else if(op.toUpperCase()==='NEXT')vm.next();else if(op.toUpperCase()==='BACK')vm.back();else if(op.toUpperCase()==='MARK')vm.mark();else if(op.toUpperCase()!=='INSPECT')throw Error('Unknown command');
    log.textContent=JSON.stringify(vm.save(),null,2);state.article=vm.page.id;viewer.render();command.value='';
  }catch(e){log.textContent=e.message;}};
  const browse=()=>{if(valid){state.edit=false;stage();}},editing=()=>{state.edit=true;stage();};
  const actions={
    File:{'New publication…':()=>send('new'),'Open…':()=>send('open'),Save:()=>send('save'),'Import media…':()=>send('import')},
    Edit:{Undo:()=>send('undo'),Redo:()=>send('redo'),'Edit objects':editing,'Snap to grid':()=>{prefs.snap=!prefs.snap;say('Snap '+(prefs.snap?'on':'off'));savePrefs();}},
    View:{Browse:browse,'Fit stage':()=>{prefs.zoom=0;stage();},'Actual size':()=>{prefs.zoom=1;stage();},'Card map':()=>show('Card Map')},
    Insert:{Article:addPage,Text:()=>add('TEXT'),Button:()=>add('BUTTON'),Hotspot:()=>add('HOTSPOT'),Rectangle:()=>add('BOX'),Hyperlink:link,Media:()=>send('import'),Cue:cue},
    Arrange:{'Align left':()=>object()&&applyObject(object(),{2:24}),'Center horizontally':()=>object()&&applyObject(object(),{2:Math.round((800-object().w)/2)})},
    Control:{Play:()=>show('Player'),Browse:browse,Stop:editing,Score:()=>show('Score')},
    Script:{'Edit script':()=>show('Script'),'Message Box':()=>show('Message Box'),'Open source':()=>send('source',{line:object()?.line||1})},
    Publish:{'Publish…':publish},
    Window:{Tile:()=>arrange(),Cascade:()=>arrange(true),...Object.fromEntries(Object.keys(windows).map(k=>[k,()=>show(k)]))},
    Help:{'About HyperCurtain':()=>dialog('About HyperCurtain',{},null,'HyperCurtain 0.5 • CurtainTalk Studio\n\nEdit selects an object. Browse follows its link. Double-click a cast member to place it. Use Score to add a cue, Script to change the source, and Publish to export.\n\nUses FFmpeg and FFprobe under LGPLv3. See the accompanying distribution notices.')}
  };
  for(const [name,entries] of Object.entries(actions))btn(menus,name,e=>menu(e.target.offsetLeft,48,entries));
  for(const [label,action] of Object.entries({New:actions.File['New publication…'],Open:actions.File['Open…'],Save:actions.File.Save,'|':null,Browse:browse,Edit:editing,Text:actions.Insert.Text,Button:actions.Insert.Button,Link:link,'+ Article':addPage,'||':null,Cast:()=>show('Cast'),Script:()=>show('Script'),'▶ Play':()=>show('Player'),Publish:publish})){
    if(!action)el('i',tools);else btn(tools,label,action);
  }
  document.onkeydown=e=>{if(e.key==='F5'){e.preventDefault();show('Player');}if(e.key==='Escape'){popup.hidden=true;if(active===windows.Player)hide('Player');}};
  window.addEventListener('message',({data:m})=>{
    try{
      if(m.kind==='error'||m.kind==='status')return say(m.message);
      if(m.kind==='report'){panes.Publisher.querySelector('pre').textContent=[...m.report.errors,...m.report.warnings].join('\n')||'Ready';return;}
      if(m.kind==='media'&&m.key===mediaKey){state.media=m.data;refresh();say('Cast loaded · '+Object.keys(m.data).length+' items');return;}
      if(m.kind==='import')return dialog('Import media',{Credit:m.credit,Usage:'Private project'},v=>insert(m.mediaKind+' '+m.id+' "media/'+m.id+m.ext+'" '+JSON.stringify(v.Credit)+' '+JSON.stringify(v.Usage),current().line));
      if(m.kind!=='document')return;
      state.source=m.source;state.version=m.version;
      title.textContent='▣  HyperCurtain Multimedia Studio  —  '+m.file+(m.dirty?' *':'');
      valid=false;
      if(P.is(m.source)){
        model=P.compile(m.source);stack=null;
        if(!current())state.article=pages()[0];
        const key=JSON.stringify([...model.cast.values()].map(a=>[a.file,a.id,a.start,a.end,a.kind]));
        if(m.trusted&&mediaKey!==key){mediaKey=key;send('media',{key,preset:state.preset});}
      }else{
        stack=Language.compile(m.source);model=null;
        if(!stack.cards.some(c=>c.name===state.article))state.article=stack.cards[0].name;
      }
      valid=true;refresh();say(m.trusted?'Ready   ·   '+(model?pages().length+' articles':stack.cards.length+' cards'):'Restricted mode · trust the project for media');
    }catch(e){say((valid?'':'Stale preview · ')+e.message);if(!valid){if(!windows.Script.hidden)script();panes.Stage.inert=true;}console.error(e);}
    if(valid)panes.Stage.inert=false;
  });
  raise(windows.Stage);send('ready');
})();
