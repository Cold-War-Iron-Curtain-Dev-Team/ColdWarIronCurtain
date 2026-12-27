'use strict';
(()=>{
  const api=acquireVsCodeApi(),prefs=api.getState()||{},P=Publication,{el,btn,pos}=Reader;
  const Ref=typeof Reference!=='undefined'?Reference:null;
  const RefR=typeof ReferenceReader!=='undefined'?ReferenceReader:null;
  const RECEIPTS=[
    'cwic_museum_seen_macintosh_1984',
    'cwic_museum_seen_quadra_1993',
    'cwic_museum_seen_windows_95_1995',
    'cwic_museum_seen_windows_98_1998',
  ];
  const ui=(className,parent=document.body)=>{const n=el('div',parent);n.className=className;return n;};
  const brand=ui('brand'),title=el('span',brand,'▣  HyperCurtain Multimedia Studio'),menus=ui('bar menus'),tools=ui('bar tools');
  const desk=ui('desktop'),status=ui('bar status'),message=el('div',status,'Loading project…'),location=el('div',status),mode=el('div',status);
  const popup=ui('popup');popup.hidden=true;
  const windows={},panes={},state={media:{},article:'',edit:true,scale:1,at:0,preset:'maximum',source:'',version:0,file:'',includes:{},refDate:null,refBloc:'west'};
  let z=1,player,viewer,refViewer,model,refDoc,stack,saved,selected,selectedTemplate=null,valid=false,mediaKey,sourceBox,legacyTimer,active;
  const say=text=>message.textContent=text;
  const send=(op,data={})=>api.postMessage({op,version:state.version,...data});
  const current=()=>model?.index.get(state.article);
  const currentRef=()=>refDoc?.articles.find(a=>a.name===state.article)||refDoc?.articles[0];
  const isRefFile=()=>!!Ref&&(Ref.is(state.source)||state.file.toLowerCase().endsWith('.ctp'));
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
      if(!raw){
        if(refDoc||isRefFile())Ref.compile(text,{file:state.file,read:f=>state.includes?.[f]});
        else (P.is(text)?P:Language).compile(text);
      }
      if(text!==state.source)send('edit',{source:text});
    }catch(e){dialog('Cannot apply edit',{},null,e.message);}
  }
  const patch=(o,values)=>edit(P.patch(state.source,state.source,o.line,values));
  const eol=()=>state.source.includes('\r\n')?'\r\n':'\n';
  function insert(text,line=current()?.end){
    if(!model)return say('Use Script to edit stack declarations.');
    const rows=state.source.split(/\r\n?|\n/);rows.splice(line-1,0,text);edit(rows.join(eol()));
  }
  function deleteLine(line){
    const rows=state.source.split(/\r\n?|\n/);
    if(line<1||line>rows.length)return;
    rows.splice(line-1,1);
    selected=null;
    edit(rows.join(eol()));
  }
  const pages=()=>model?.articles.map(p=>p.id)||[];

  // Reference publication (.ctp) edit helpers
  function addRefArticle(){
    if(!refDoc)return;
    const nextId=Ref.nextArticleId(refDoc);
    const defaultDate=state.refDate||Ref.dateText(refDoc.editions[0]?.from||Ref.day('1949-01-01'));
    const firstSource=Object.keys(refDoc.sources)[0]||'src';
    dialog('New reference article',{ID:nextId,Name:'history.entry_'+nextId,Title:'New Entry',Section:'History',Tag:'',Date:defaultDate,Source:[firstSource,...Object.keys(refDoc.sources)]},v=>{
      const lines=['','ARTICLE '+v.ID+' '+v.Name+' '+JSON.stringify(v.Title)];
      if(v.Section.trim())lines.push('  SECTION '+v.Section.trim());
      if(v.Tag.trim())lines.push('  TAG '+v.Tag.trim().toUpperCase());
      lines.push('  REVISION '+v.Date,'    TEXT Write the article text here. ^'+v.Source,'END ARTICLE');
      const sep=state.source.endsWith('\n')||state.source.endsWith('\r')?'':eol();
      edit(state.source+sep+lines.join(eol())+eol());
    });
  }
  function addRefRevision(a){
    if(!refDoc||!a)return;
    const firstSource=Object.keys(refDoc.sources)[0]||'src';
    const nextDay=Ref.dateText((a.revisions.at(-1)?.from||Ref.day('1949-01-01'))+365);
    dialog('Add revision to '+a.name,{Date:nextDay,Source:[firstSource,...Object.keys(refDoc.sources)],Text:'Updated text.'},v=>{
      const lines=['  REVISION '+v.Date,'    TEXT '+v.Text+' ^'+v.Source];
      edit(Ref.insertLines(state.source,a.end,lines));
    });
  }
  function addRefSource(){
    if(!refDoc)return;
    dialog('Add source',{Key:'src_'+(Object.keys(refDoc.sources).length+1),Title:'Source Title',Where:'https://example.org/',Detail:''},v=>{
      const line='SOURCE '+v.Key+' '+JSON.stringify(v.Title)+' | '+v.Where+(v.Detail?' | '+v.Detail:'');
      const firstArt=refDoc.articles[0]?.line;
      if(firstArt)edit(Ref.insertLines(state.source,firstArt,[line]));
      else edit(state.source+eol()+line+eol());
    });
  }
  function addRefEdition(){
    if(!refDoc)return;
    dialog('Add edition',{Key:'edition_'+(refDoc.editions.length+1),From:'1990-01-01',Until:'1999-12-31',Machine:'desktop',Bloc:['west','east']},v=>{
      const line='EDITION '+v.Key+' FROM '+v.From+' UNTIL '+v.Until+' ON '+v.Machine+' BLOC '+v.Bloc;
      const firstArt=refDoc.articles[0]?.line;
      if(firstArt)edit(Ref.insertLines(state.source,firstArt,[line]));
      else edit(state.source+eol()+line+eol());
    });
  }

  function addPage(){
    if(refDoc)return addRefArticle();
    dialog('New article',{ID:'article_'+(pages().length+1),Title:'New article'},({ID,Title})=>{
      const s=state.source+eol()+['ARTICLE '+ID+' '+JSON.stringify(Title),'TEXT body 30 100 730 120 "Write your article here."','BUTTON home 30 340 140 38 "Home" '+pages()[0],'END ARTICLE',''].join(eol());
      if(model)edit(s);
    });
  }
  function addTemplate(){
    if(!model)return say('Open a multimedia publication first.');
    dialog('New template',{Name:'tpl_'+(model.templates.size+1)},({Name})=>{
      const firstArt=model.articles[0]?.line||state.source.split(/\r\n?|\n/).length;
      insert(['TEMPLATE '+Name,'BOX rule 28 300 744 6 "#ca9040"','END TEMPLATE'].join(eol()),firstArt);
    });
  }
  function add(kind,value){
    if(refDoc)return show('Script');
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
    box.oncontextmenu=e=>{e.preventDefault();pick(o);menu(e.clientX,e.clientY,{Script:()=>show('Script'),Inspector:()=>show('Inspector'),Link:link,Delete:()=>removeObject(o)});};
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
  function removeObject(o){
    if(!o)return;
    const go=()=>deleteLine(o.line);
    if(o.shared){
      const count=model.articles.filter(p=>p.objects.some(v=>v.line===o.line)).length;
      dialog('Delete shared template object',{},go,'Removes '+o.id+' from '+count+' articles.');
    }else go();
  }
  function applyObject(o,values){
    const rev=state.version;
    const apply=()=>rev===state.version?patch(o,values):say('Select again after editing the source.');
    if(o.shared)dialog('Edit shared template',{},apply,'This changes '+model.articles.filter(p=>p.objects.some(v=>v.line===o.line)).length+' articles.');else apply();
  }
  function inspectRef(){
    const host=panes.Inspector;host.replaceChildren();
    if(!refDoc)return;
    const a=currentRef();
    const pubGroup=el('fieldset',host);el('legend',pubGroup,'Publication · '+refDoc.name);
    el('p',pubGroup,refDoc.editions.length+' editions · '+refDoc.articles.length+' articles · '+Object.keys(refDoc.sources).length+' sources');
    if(refDoc.unusedSources.length)el('p',pubGroup,'Unused sources: '+refDoc.unusedSources.join(', '));
    btn(pubGroup,'+ Source',addRefSource);
    btn(pubGroup,'+ Edition',addRefEdition);
    if(!a)return;
    const artGroup=el('fieldset',host);el('legend',artGroup,'Article #'+a.id+' · '+a.name);
    const tIn=field(artGroup,'Title',a.title);
    const sIn=field(artGroup,'Section',a.section);
    const tagIn=field(artGroup,'Tag',a.tag);
    btn(artGroup,'Update article',()=>{
      let next=Ref.replaceLine(state.source,a.line,'ARTICLE '+a.id+' '+a.name+' '+JSON.stringify(tIn.value));
      const rows=next.split(/\r\n?|\n/);
      const secIdx=rows.findIndex((r,i)=>i>=a.line&&i<a.revisions[0].line-1&&/^\s*SECTION\s/.test(r));
      const tagIdx=rows.findIndex((r,i)=>i>=a.line&&i<a.revisions[0].line-1&&/^\s*TAG\s/.test(r));
      if(sIn.value.trim()){
        if(secIdx>=0)next=Ref.replaceLine(next,secIdx+1,'  SECTION '+sIn.value.trim());
        else next=Ref.insertLines(next,a.line+1,['  SECTION '+sIn.value.trim()]);
      }
      if(tagIn.value.trim()){
        const rows2=next.split(/\r\n?|\n/);
        const ti=rows2.findIndex((r,i)=>i>=a.line&&i<a.revisions[0].line&&/^\s*TAG\s/.test(r));
        if(ti>=0)next=Ref.replaceLine(next,ti+1,'  TAG '+tagIn.value.trim().toUpperCase());
        else next=Ref.insertLines(next,a.line+1,['  TAG '+tagIn.value.trim().toUpperCase()]);
      }
      edit(next);
    });
    btn(artGroup,'+ Revision',()=>addRefRevision(a));
    btn(artGroup,'Script…',()=>{show('Script');highlight(a.line);});
    const revGroup=el('fieldset',host);el('legend',revGroup,'Revisions ('+a.revisions.length+')');
    const activeDay=state.refDate?Ref.day(state.refDate):null;
    const rev=activeDay!==null?(a.revisions.filter(r=>r.from<=activeDay).at(-1)||a.revisions[0]):a.revisions.at(-1);
    for(const r of a.revisions){
      const b=btn(revGroup,Ref.dateText(r.from)+(r===rev?' *':''),()=>{state.refDate=Ref.dateText(r.from);refViewer?.setDate(state.refDate,state.refBloc);score();});
      if(r===rev)b.className='active';
    }
    if(rev){
      const firstSource=Object.keys(refDoc.sources)[0]||'src';
      btn(revGroup,'+ Paragraph',()=>dialog('Add paragraph',{Source:[firstSource,...Object.keys(refDoc.sources)],Text:'Additional context.'},v=>{
        edit(Ref.insertLines(state.source,rev.end+1,['    TEXT '+v.Text+' ^'+v.Source]));
      }));
      btn(revGroup,'+ SEE',()=>dialog('Add SEE link',{Target:refDoc.articles.filter(x=>x.name!==a.name).map(x=>x.name)},v=>{
        edit(Ref.insertLines(state.source,rev.end+1,['    SEE '+v.Target]));
      }));
      if(Object.keys(refDoc.media).length){
        btn(revGroup,'+ Media',()=>dialog('Attach media',{Media:Object.keys(refDoc.media),Caption:''},v=>{
          edit(Ref.insertLines(state.source,rev.end+1,['    MEDIA '+v.Media+(v.Caption?' '+JSON.stringify(v.Caption):'')]));
        }));
      }
    }
  }
  function inspectTemplate(tplName){
    const host=panes.Inspector;host.replaceChildren();
    const tpl=model?.templates.get(tplName);
    if(!tpl)return;
    const users=model.articles.filter(a=>a.objects.some(o=>o.shared&&tpl.objects.some(t=>t.line===o.line)));
    const group=el('fieldset',host);el('legend',group,'Template · '+tplName);
    el('p',group,'Used by '+users.length+' article(s).');
    for(const o of tpl.objects){
      btn(group,o.kind+' · '+o.id,()=>{selected=o.id;inspector(o);});
    }
    btn(group,'+ Box',()=>{
      const key='tpl_'+Date.now().toString(36).slice(-4);
      insert('BOX '+key+' 28 300 744 6 "#ca9040"',tpl.end);
    });
    btn(group,'Script…',()=>{show('Script');highlight(tpl.line);});
  }
  function inspector(o){
    if(refDoc)return inspectRef();
    const host=panes.Inspector;host.replaceChildren();
    if(!current())return;
    const page=current();
    const pubGroup=el('fieldset',host);el('legend',pubGroup,'Publication');
    const themeIn=field(pubGroup,'Theme',model.theme||'catalog');
    btn(pubGroup,'Apply theme',()=>{
      const rows=state.source.split(/\r\n?|\n/);
      const i=rows.findIndex(r=>/^\s*THEME\s/.test(r));
      if(i>=0)edit(P.patch(state.source,state.source,i+1,{1:themeIn.value}));
      else insert('THEME '+themeIn.value,2);
    });

    const titleIn=field(host,'Article',page.title);
    btn(host,'Rename',()=>patch(page,{2:titleIn.value}));
    const receiptVal=field(host,'Receipt',['(none)',...RECEIPTS]);
    receiptVal.value=page.receipt||'(none)';
    btn(host,'Apply receipt',()=>{
      const rows=state.source.split(/\r\n?|\n/);
      const i=rows.findIndex((row,idx)=>idx>=page.line&&idx<page.end-1&&/^\s*RECEIPT\s/.test(row));
      if(receiptVal.value==='(none)'){if(i>=0)deleteLine(i+1);}
      else if(i>=0)edit(P.patch(state.source,state.source,i+1,{1:receiptVal.value}));
      else insert('RECEIPT '+receiptVal.value,page.line+1);
    });
    const reqIn=field(host,'Require',(page.requires||[]).join(' '));
    btn(host,'Apply require',()=>{
      const rows=state.source.split(/\r\n?|\n/);
      const i=rows.findIndex((row,idx)=>idx>=page.line&&idx<page.end-1&&/^\s*REQUIRE\s/.test(row));
      const clean=reqIn.value.trim();
      if(!clean){if(i>=0)deleteLine(i+1);}
      else if(i>=0){rows[i]='REQUIRE '+clean;edit(rows.join(eol()));}
      else insert('REQUIRE '+clean,page.line+1);
    });

    const fx=field(host,'Transition',[page.visual.effect,...P.effects]),ms=field(host,'Time (ms)',page.visual.ms);
    btn(host,'Apply transition',()=>{
      const rows=state.source.split(/\r\n?|\n/),v='VISUAL '+fx.value+' '+ms.value;
      const i=rows.findIndex((row,i)=>i>=page.line&&i<page.end-1&&/^\s*VISUAL\s/.test(row));
      if(i>=0)edit(P.patch(state.source,state.source,i+1,{1:fx.value,2:ms.value}));else insert(v,page.line+1);
    });
    const group=el('fieldset',host);el('legend',group,o?o.kind+' · '+o.id:'Objects');
    if(!o){
      for(const obj of page.objects)btn(group,obj.id,()=>pick(obj));
      el('p',host,'Select an object on the Stage to edit it. Arrow keys nudge; Shift moves 8 px.');return;
    }
    if(o.auto){btn(group,'Edit Script',()=>show('Script'));return;}
    const values={};
    for(const [key,i] of Object.entries({X:2,Y:3,Width:4,Height:5}))values[i]=field(group,key,o[['x','y','w','h'][i-2]]);
    if(o.kind!=='HOTSPOT')values[6]=field(group,o.kind==='PLACE'?'Cast':'Value',o.kind==='PLACE'?[o.value,...model.cast.keys()]:o.value);
    if(o.to)values[o.kind==='HOTSPOT'?6:7]=field(group,'Target',[o.to,...pages()]);
    btn(group,'Apply',()=>applyObject(o,Object.fromEntries(Object.entries(values).map(([k,v])=>[k,v.value]))));
    btn(group,'Delete',()=>removeObject(o));
    btn(group,'Script…',()=>show('Script'));
    if(o.shared)el('p',group,'Shared template');
    if(o.runs)btn(host,'Inline link…',link);
    btn(host,'Add cue…',cue);
  }
  const object=()=>current()?.objects.find(o=>o.id===selected);
  function link(){
    if(refDoc)return show('Script');
    const o=object();if(!o)return say('Select text or a button.');
    if(o.to||o.runs)dialog('Link to article',o.to?{Target:[o.to,...pages()]}:{Target:pages(),Label:'See also'},v=>{
      applyObject(o,o.to?{[o.kind==='HOTSPOT'?6:7]:v.Target}:{6:o.value+' [['+v.Target+'|'+v.Label+']]'});
    });
  }
  function cue(){
    if(refDoc)return addRefRevision(currentRef());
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
    if(refDoc){
      const film=viewerPane(panes.Player);
      RefR.mount(film,refDoc,{date:state.refDate,bloc:state.refBloc,onState:s=>{state.refDate=s.dateText;state.refBloc=s.bloc;}});
      return;
    }
    if(stack)return legacy(panes.Player,true);
    player=Reader.mount(viewerPane(panes.Player),model,state.media,{saved,article:state.article,save:s=>saved=s,status:say});
  }
  function stage(){
    viewer?.destroy();refViewer?.destroy();refViewer=null;clearTimeout(legacyTimer);
    if(refDoc){
      mode.textContent='Reference ('+state.refBloc+')';
      location.textContent=(state.refDate||'')+'   ·   '+state.article;
      const film=viewerPane(panes.Stage);
      film.style.width='800px';film.style.height='476px';
      refViewer=RefR.mount(film,refDoc,{
        date:state.refDate,bloc:state.refBloc,
        onState:s=>{state.refDate=s.dateText;state.refBloc=s.bloc;location.textContent=s.dateText+'   ·   '+(currentRef()?.name||'index');score();},
        onSelectArticle:a=>{state.article=a.name;inspectRef();score();},
        onJumpLine:ln=>{show('Script');highlight(ln);},
      });
      if(state.article&&refDoc.articles.some(a=>a.name===state.article))refViewer.open(state.article);
      return;
    }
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
    if(!sourceBox)return;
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
    btn(host,'Open in Antigravity',()=>send('source',{line:object()?.line||currentRef()?.line||current()?.line||1}));
    sourceBox=el('textarea',host);sourceBox.className='code';sourceBox.spellcheck=false;sourceBox.value=state.source;sourceBox.initial=sourceBox.value;
    highlight(object()?.line||currentRef()?.line||current()?.line||1);
  }
  function jump(id){state.article=id;selected=null;selectedTemplate=null;state.at=0;refresh();}
  function library(){
    const host=panes.Cast;host.replaceChildren();btn(host,'Import…',()=>send('import'));
    const list=ui('list well',host);
    if(refDoc){
      for(const m of Object.values(refDoc.media||{})){
        const uses=refDoc.articles.reduce((n,a)=>n+a.revisions.reduce((k,r)=>k+(r.media||[]).filter(s=>s.key===m.key).length,0),0);
        btn(list,'['+m.kind+'] '+m.key+' ('+uses+')',()=>dialog(m.kind+' · '+m.key,{},null,m.file+'\n'+m.credit+'\n'+m.rights));
      }
      return;
    }
    for(const m of model?.cast.values()||[]){
      const uses=model.articles.reduce((n,a)=>n+a.objects.filter(o=>o.kind==='PLACE'&&o.value===m.id).length,0);
      const b=btn(list,'['+m.kind+'] '+m.id+' ('+uses+')',()=>cast(m));b.title=m.credit+' · double-click to place';b.ondblclick=()=>add('PLACE',m.id);
      const uri=state.media[m.id];
      if(uri?.poster||m.kind==='PHOTO'&&uri){const i=el('img',b);i.src=uri.poster||uri.src;b.prepend(i);}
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
    if(m.kind==='MOVIE'){
      if(m.chapters.length){
        const cg=el('fieldset',host);el('legend',cg,'Chapters');
        for(const ch of m.chapters)el('p',cg,ch.ms+' ms · '+ch.title+' — '+ch.caption);
      }
      btn(host,'Chapter…',()=>dialog('New chapter',{Time:m.chapters.length?state.at:0,Title:'Chapter',Caption:''},v=>
        insert('CHAPTER '+m.id+' '+v.Time+' '+JSON.stringify(v.Title)+' '+JSON.stringify(v.Caption),current().line)));
    }
  }
  function score(){
    const host=panes.Score;host.replaceChildren();
    if(refDoc){
      const eds=refDoc.editions.filter(e=>e.bloc===state.refBloc);
      const edRow=ui('track',host);el('b',edRow,'Editions ('+state.refBloc+')');
      for(const e of eds){
        const d=Ref.dateText(e.from);
        const b=btn(edRow,e.key+' ('+d.slice(0,4)+')',()=>{state.refDate=d;refViewer?.setDate(d,state.refBloc);score();});
        if(state.refDate===d)b.className='active';
      }
      const a=currentRef();
      if(a){
        const rRow=ui('track',host);el('b',rRow,'Revisions');
        for(const r of a.revisions){
          const d=Ref.dateText(r.from);
          const b=btn(rRow,d,()=>{state.refDate=d;refViewer?.setDate(d,state.refBloc);score();});
          if(state.refDate===d)b.className='active';
        }
        btn(host,'+ Revision',()=>addRefRevision(a));
      }
      return;
    }
    if(!current())return;
    btn(host,'▶',()=>{state.edit=false;stage();});btn(host,'■',()=>{state.edit=true;state.at=0;stage();});
    btn(host,'+ Cue',cue);
    const maxAt=Math.max(10000,...current().cues.map(c=>c.at+1000));
    const time=el('input',host);time.type='range';time.min=0;time.max=maxAt;time.step=50;time.value=state.at;
    el('span',host,' '+state.at+' ms','playhead-label');
    time.oninput=()=>{state.at=Number(time.value);state.edit=true;stage();};
    for(const [name,items] of Object.entries({Visual:current().objects.filter(o=>o.kind!=='PLACE'),Media:current().objects.filter(o=>o.kind==='PLACE'),Transition:[current().visual],Script:current().cues})){
      const row=ui('track',host);el('b',row,name);
      for(const o of items){
        const b=btn(row,o.id||o.effect||o.at+' '+o.op,()=>{
          if(o.id)pick(o);
          else if(o.op)dialog('Cue · '+o.at+' ms '+o.op,{},()=>deleteLine(o.line),'Click OK to delete this cue, or Cancel to keep it.');
          else inspector();
        });
        const a=state.media[o.value];
        if(a?.wave){const c=el('canvas',row);c.width=160;c.height=24;const ctx=c.getContext('2d');ctx.fillStyle='#9bf0ca';a.wave.forEach((h,i)=>ctx.fillRect(i*2,12-h/12,1,h/6));}
      }
    }
  }
  function refresh(){
    const host=panes.Project;host.replaceChildren();
    if(refDoc){
      btn(host,'+ Article',addRefArticle);btn(host,'+ Edition',addRefEdition);btn(host,'Map',()=>show('Card Map'));
      const list=ui('list well',host),map=panes['Card Map'];map.replaceChildren();const graph=ui('map',map);
      const dayNow=state.refDate?Ref.day(state.refDate):Ref.dates(refDoc,state.refBloc)[0];
      el('div',list,'Editions ('+state.refBloc+')','list-head');
      for(const e of refDoc.editions.filter(e=>e.bloc===state.refBloc)){
        btn(list,e.key+' · '+Ref.dateText(e.from).slice(0,4)+'-'+Ref.dateText(e.until).slice(0,4),()=>{state.refDate=Ref.dateText(e.from);refViewer?.setDate(state.refDate,state.refBloc);score();});
      }
      el('div',list,'Articles ('+refDoc.articles.length+')','list-head');
      for(const a of refDoc.articles){
        const exists=a.revisions[0].from<=dayNow;
        const b=btn(list,'#'+a.id+' '+a.title+' ('+a.revisions.length+')',()=>{state.article=a.name;if(exists)refViewer?.open(a.name);inspectRef();score();});
        if(!exists)b.className='future';
        if(state.article===a.name)b.className+=' active';
        const n=el('div',graph);btn(n,'#'+a.id+' '+a.name,()=>{state.article=a.name;refViewer?.open(a.name);show('Stage');});
        const targets=new Set(a.revisions.flatMap(r=>[...r.paragraphs.flatMap(p=>p.parts.filter(x=>x.to).map(x=>x.to)),...r.see.map(s=>s.to)]));
        for(const k of targets)btn(n,'→ '+k,()=>{state.article=k;refViewer?.open(k);});
      }
      stage();inspectRef();library();score();if(!windows.Script.hidden)script();
      if(!windows.Player.hidden)play();
      return;
    }
    btn(host,'+ Article',addPage);btn(host,'+ Template',addTemplate);btn(host,'Map',()=>show('Card Map'));
    const list=ui('list well',host),map=panes['Card Map'];map.replaceChildren();const graph=ui('map',map);
    if(model?.templates.size){
      el('div',list,'Templates','list-head');
      for(const tplName of model.templates.keys()){
        const b=btn(list,'[T] '+tplName,()=>{selectedTemplate=tplName;inspectTemplate(tplName);});
        if(selectedTemplate===tplName)b.className='active';
      }
      el('div',list,'Articles','list-head');
    }
    for(const p of model?.articles||stack.cards){
      const id=p.id||p.name,b=btn(list,p.title||id,()=>jump(id));b.title=id;if(state.article===id&&!selectedTemplate)b.className='active';
      const n=el('div',graph);btn(n,id,()=>{jump(id);show('Stage');});
      for(const k of new Set((p.objects||p.buttons||[]).flatMap(o=>[o.to,o.action?.target,...(o.runs||[]).map(r=>r.to)]).filter(Boolean)))btn(n,'→ '+k,()=>jump(k));
    }
    stage();
    if(selectedTemplate&&model?.templates.has(selectedTemplate))inspectTemplate(selectedTemplate);else inspector(object());
    library();score();if(!windows.Script.hidden)script();
    if(!windows.Player.hidden)play();
  }
  function publish(){
    const host=panes.Publisher;host.replaceChildren();
    if(refDoc){
      el('h3',host,'Publish '+refDoc.name+' (.ctp)');
      btn(host,'Offline HTML reader',()=>{if(valid){say('Exporting offline reader…');send('publishRef',{target:'offline'});}});
      btn(host,'Compiled JSON',()=>{if(valid){say('Exporting JSON…');send('publishRef',{target:'json'});}});
      const revs=refDoc.articles.reduce((n,a)=>n+a.revisions.length,0);
      el('p',host,refDoc.articles.length+' articles · '+revs+' revisions · '+refDoc.editions.length+' editions · '+Object.keys(refDoc.sources).length+' sources · '+Object.keys(refDoc.tours).length+' tours');
      el('pre',host,'Checking reference publication…');send('checkRef');show('Publisher');
      return;
    }
    el('h3',host,'Publish '+(model?.title||'stack'));
    if(!model){el('p',host,'Use the stack CLI for static and motion packages.');show('Publisher');return;}
    const preset=field(host,'Quality',[state.preset,'maximum','balanced','quality']);
    preset.onchange=()=>{state.preset=preset.value;};
    for(const [key,label] of Object.entries({project:'Portable project',offline:'Offline reader',cwic:'CWIC package',test:'Isolated test'}))
      btn(host,label,()=>{if(valid){say('Preparing '+label+'…');send('publish',{target:key,preset:preset.value});}});
    el('p',host,pages().length+' articles · '+model.cast.size+' media · '+Object.values(state.media).reduce((s,m)=>s+m.bytes,0)+' proxy bytes');
    el('pre',host,'Checking native compatibility…');send('check');show('Publisher');
  }
  const consoleHost=panes['Message Box'],command=field(consoleHost,'Command',''),log=el('pre',consoleHost,'GO article, NEXT, BACK, MARK, INSPECT (or DATE, BLOC, OPEN, TOUR for .ctp)');
  command.onkeydown=e=>{if(e.key==='Enter')try{
    const [op,key]=command.value.trim().split(/\s+/);
    const upper=(op||'').toUpperCase();
    if(refDoc&&refViewer){
      const vm=refViewer.session;
      if(upper==='DATE')vm.setDate(key,vm.bloc);
      else if(upper==='BLOC')vm.setDate(vm.dateText,key);
      else if(upper==='OPEN')vm.open(key);
      else if(upper==='INDEX')vm.goIndex();
      else if(upper==='BACK')vm.back();
      else if(upper==='NEXT')vm.stepTour(1);
      else if(upper==='PREV')vm.stepTour(-1);
      else if(upper==='TOUR')vm.startTour(key);
      else if(upper!=='INSPECT')throw Error('Unknown .ctp command');
      state.refDate=vm.dateText;state.refBloc=vm.bloc;refViewer.render();score();
      log.textContent=JSON.stringify(vm.save(),null,2);command.value='';return;
    }
    const vm=viewer.session;
    if(!vm)throw Error('Use publication commands in a publication.');
    if(upper==='GO')vm.go(key);else if(upper==='NEXT')vm.next();else if(upper==='BACK')vm.back();else if(upper==='MARK')vm.mark();else if(upper!=='INSPECT')throw Error('Unknown command');
    log.textContent=JSON.stringify(vm.save(),null,2);state.article=vm.page.id;viewer.render();command.value='';
  }catch(e){log.textContent=e.message;}};
  const browse=()=>{if(valid){state.edit=false;stage();}},editing=()=>{state.edit=true;stage();};
  const actions={
    File:{'New publication…':()=>send('new'),'New reference (.ctp)…':()=>send('newRef'),'Open…':()=>send('open'),Save:()=>send('save'),'Import media…':()=>send('import')},
    Edit:{Undo:()=>send('undo'),Redo:()=>send('redo'),'Edit objects':editing,'Snap to grid':()=>{prefs.snap=!prefs.snap;say('Snap '+(prefs.snap?'on':'off'));savePrefs();}},
    View:{Browse:browse,'Fit stage':()=>{prefs.zoom=0;stage();},'Actual size':()=>{prefs.zoom=1;stage();},'Card map':()=>show('Card Map')},
    Insert:{Article:addPage,Template:addTemplate,Revision:()=>addRefRevision(currentRef()),Source:addRefSource,Text:()=>add('TEXT'),Button:()=>add('BUTTON'),Hotspot:()=>add('HOTSPOT'),Rectangle:()=>add('BOX'),Hyperlink:link,Media:()=>send('import'),Cue:cue},
    Arrange:{'Align left':()=>object()&&applyObject(object(),{2:24}),'Center horizontally':()=>object()&&applyObject(object(),{2:Math.round((800-object().w)/2)})},
    Control:{Play:()=>show('Player'),Browse:browse,Stop:editing,Score:()=>show('Score')},
    Script:{'Edit script':()=>show('Script'),'Message Box':()=>show('Message Box'),'Open source':()=>send('source',{line:object()?.line||currentRef()?.line||1})},
    Publish:{'Publish…':publish},
    Window:{Tile:()=>arrange(),Cascade:()=>arrange(true),...Object.fromEntries(Object.keys(windows).map(k=>[k,()=>show(k)]))},
    Help:{'About HyperCurtain':()=>dialog('About HyperCurtain',{},null,'HyperCurtain 0.6 • CurtainTalk Studio\n\nSupports Stacks (.ct), Multimedia Publications (.ct), and Dated Reference Publications (.ctp).\n\nEdit selects an object; Arrow keys nudge (Shift=8 px). Browse follows links. Double-click a cast member to place it. Use Score for cues or revision timelines, Script to edit source, and Publish to export.')}
  };
  for(const [name,entries] of Object.entries(actions))btn(menus,name,e=>menu(e.target.offsetLeft,48,entries));
  for(const [label,action] of Object.entries({New:actions.File['New publication…'],Open:actions.File['Open…'],Save:actions.File.Save,'|':null,Browse:browse,Edit:editing,Text:actions.Insert.Text,Button:actions.Insert.Button,Link:link,'+ Article':addPage,'||':null,Cast:()=>show('Cast'),Script:()=>show('Script'),'▶ Play':()=>show('Player'),Publish:publish})){
    if(!action)el('i',tools);else btn(tools,label,action);
  }
  document.onkeydown=e=>{
    if(e.key==='F5'){e.preventDefault();show('Player');return;}
    if(e.key==='Escape'){popup.hidden=true;if(active===windows.Player)hide('Player');return;}
    const tag=document.activeElement?.tagName;
    if(['INPUT','TEXTAREA','SELECT'].includes(tag))return;
    if(model&&state.edit&&active===windows.Stage&&object()){
      const o=object();
      if(!o.auto){
        const step=e.shiftKey||prefs.snap?8:1;
        if(e.key==='ArrowLeft'){e.preventDefault();applyObject(o,{2:Math.max(0,o.x-step)});}
        else if(e.key==='ArrowRight'){e.preventDefault();applyObject(o,{2:Math.min(800-o.w,o.x+step)});}
        else if(e.key==='ArrowUp'){e.preventDefault();applyObject(o,{3:Math.max(62,o.y-step)});}
        else if(e.key==='ArrowDown'){e.preventDefault();applyObject(o,{3:Math.min(414-o.h,o.y+step)});}
        else if(e.key==='Delete'||e.key==='Backspace'){e.preventDefault();removeObject(o);}
      }
    }
  };
  window.addEventListener('message',({data:m})=>{
    try{
      if(m.kind==='error'||m.kind==='status')return say(m.message);
      if(m.kind==='report'){
        const lines=[...(m.report.summary?[m.report.summary]:[]),...(m.report.errors||[]),...(m.report.warnings||[])];
        panes.Publisher.querySelector('pre').textContent=lines.join('\n')||'Ready';
        return;
      }
      if(m.kind==='media'&&m.key===mediaKey){state.media=m.data;refresh();say('Cast loaded · '+Object.keys(m.data).length+' items');return;}
      if(m.kind==='import')return dialog('Import media',{Credit:m.credit,Usage:'Private project'},v=>insert(m.mediaKind+' '+m.id+' "media/'+m.id+m.ext+'" '+JSON.stringify(v.Credit)+' '+JSON.stringify(v.Usage),current().line));
      if(m.kind!=='document')return;
      state.source=m.source;state.version=m.version;state.file=m.file||'';state.includes=m.includes||{};
      title.textContent='▣  HyperCurtain Multimedia Studio  —  '+m.file+(m.dirty?' *':'');
      valid=false;
      if(isRefFile()){
        refDoc=Ref.compile(m.source,{file:state.file,read:f=>state.includes?.[f]});
        model=null;stack=null;
        if(!state.refDate){
          const d0=Ref.dates(refDoc,state.refBloc)[0];
          if(d0!==undefined)state.refDate=Ref.dateText(d0);
        }
        if(!refDoc.articles.some(a=>a.name===state.article))state.article=refDoc.articles[0]?.name||'';
      }else if(P.is(m.source)){
        model=P.compile(m.source);refDoc=null;stack=null;
        if(!current())state.article=pages()[0];
        const key=JSON.stringify([...model.cast.values()].map(a=>[a.file,a.id,a.start,a.end,a.kind]));
        if(m.trusted&&mediaKey!==key){mediaKey=key;send('media',{key,preset:state.preset});}
      }else{
        stack=Language.compile(m.source);model=null;refDoc=null;
        if(!stack.cards.some(c=>c.name===state.article))state.article=stack.cards[0].name;
      }
      valid=true;refresh();
      say(m.trusted?'Ready   ·   '+(refDoc?refDoc.articles.length+' reference articles':model?pages().length+' articles':stack.cards.length+' cards'):'Restricted mode · trust the project for media');
    }catch(e){say((valid?'':'Stale preview · ')+e.message);if(!valid){if(!windows.Script.hidden)script();panes.Stage.inert=true;}console.error(e);}
    if(valid)panes.Stage.inert=false;
  });
  raise(windows.Stage);send('ready');
})();
