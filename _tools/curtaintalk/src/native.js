'use strict';
const R=require('./raster'),B=require('./binary'),M=require('./media');
const palette=['#121f35','#1e3955','#f9eed1','#ffc767','#73d2ca','#132435'];
const ascii=s=>s.replace(/[–—]/g,'-').replace(/[’‘]/g,"'").replace(/[“”]/g,'"').replace(/[^\x20-\x7e]/g,'?');
function canvas(w,h,bg=0){
  const s=R.surface(w,h),pal=palette.slice();
  s.box(0,0,w,h,bg);
  s.label=(x,y,str,c=2,z=2)=>s.text(x,y,z,c,ascii(str));
  s.fill=(o)=>s.box(o.x,o.y,o.w,o.h,pal.push(o.value)-1);
  s.png=()=>B.png(s,pal,1,R.rgba(s,pal),true);
  return s;
}
const receipt=/^cwic_museum_seen_(macintosh_1984|quadra_1993|windows_95_1995|windows_98_1998)$/;
function preflight(doc){
  const warnings=[],errors=[],numbers=new Map(),used=new Set();
  // Resolve collisions in lexical order so sorting the publication never renumbers a save.
  for(const p of [...doc.articles].sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0)){
    let code=parseInt(M.hash(p.id).slice(0,7),16)%1900000+1;
    while(used.has(code))code=code%1900000+1;
    used.add(code);numbers.set(p.id,code);
    if(p.receipt&&!receipt.test(p.receipt))errors.push('Line '+p.line+' · unsupported receipt '+p.receipt);
    if(p.visual.effect!=='cut')warnings.push('Line '+p.line+' · '+p.visual.effect+' becomes a cut in the native reader.');
    for(const c of p.cues)if(c.op!=='PLAY'||c.event!=='time'||c.at||doc.cast.get(c.target).kind!=='AUDIO')
      errors.push('Line '+c.line+' · native publication cannot schedule '+c.op+'. Use an explicit chapter or button.');
    for(const o of p.objects){
      if(o.kind==='PLACE'&&doc.cast.get(o.value).kind==='MOVIE'&&o.y+o.h+40>416)errors.push('Line '+o.line+' · leave 40 px under the movie for controls.');
      if(o.kind==='PLACE'&&doc.cast.get(o.value).kind==='MOVIE'&&p.objects.some(b=>b!==o&&b.kind==='PLACE'&&doc.cast.get(b.value).kind==='MOVIE'))
        errors.push('Line '+o.line+' · use one movie per native article.');
    }
  }
  if(doc.tours.length>1)warnings.push('The first guided tour supplies the native Next and Previous buttons.');
  return {errors,warnings,numbers};
}
function build(doc,base,debug=false){
  const {errors,warnings,numbers}=preflight(doc);
  if(errors.length)throw Error(errors.join('\n'));
  const files={},id='hcp_'+doc.id,gui=['guiTypes = {'],gfx=['spriteTypes = {'],script=['scripted_gui = {'],fx=[],sounds=[],choices=[];
  const directory='gfx/interface/'+id+'/', assets=new Map(), pics=new Map(),audio=new Map();
  const report={publication:doc.id,articles:doc.articles.length,ids:Object.fromEntries(numbers),warnings,media:[],textureBytes:0};
  const write=(file,body)=>{files['Cold War Iron Curtain/'+file]=Array.isArray(body)?body.join('\r\n')+'\r\n':body;};
  const get=key=>{if(!assets.has(key))assets.set(key,M.load(base,doc.cast.get(key)));return assets.get(key);};
  function sprite(bytes,w,h,film,button=false){
    const hash=M.hash(bytes)+'/'+JSON.stringify(film)+'/'+button;
    if(pics.has(hash))return pics.get(hash);
    const name='GFX_'+id+'_s'+pics.size,loc=directory+'s'+pics.size+'.png';
    write(loc,bytes);pics.set(hash,name);
    report.textureBytes+=w*h*(film?.count||1)*4;
    for(const suffix of film?['a','b']:['']){
      gfx.push('  '+(film?'frameAnimatedSpriteType':'spriteType')+' = {','    name = "'+name+suffix+'"','    texturefile = "'+loc+'"');
      if(film)gfx.push('    noOfFrames = '+film.count,'    animation_rate_fps = '+film.rate+'.0','    looping = no','    play_on_show = yes','    pause_on_loop = 0.0');
      if(button)gfx.push('    effectFile = "gfx/FX/buttonstate.lua"');
      gfx.push('  }');
    }
    return name;
  }
  function cue(a,from=0,ms=0){
    if(!a.audio)return '';
    const bytes=M.sound(a,from,ms),hash=M.hash(bytes);
    if(!audio.has(hash)){
      const name=id+'_a'+audio.size,file='events/'+name+'.wav';
      audio.set(hash,name);write('sound/'+file,bytes);
      sounds.push('soundeffect = { name = '+name+' sounds = { sound = '+name+' } volume = 1.0 }','sound = { name = "'+name+'" file = "'+file+'" }');
    }
    return 'scoped_sound_effect = '+audio.get(hash);
  }
  const val=(k,v)=>'set_variable = { '+id+'_'+k+' = '+v+' }';
  const is=(k,v)=>'check_variable = { '+id+'_'+k+' = '+v+' }';
  const visited=key=>'has_country_flag = '+id+'_seen_'+key;
  const allowed=key=>doc.index.get(key).requires.map(visited).join(' ');
  const open=key=>id+'_open_'+key+' = yes';
  const home=doc.articles[0].id,route=doc.tours[0]?.route||doc.articles.map(p=>p.id);
  const close=val('page',0)+' '+val('clip',0);
  const pos=(x,y)=>'position = { x = '+x+' y = '+y+' }';
  function window(name,visible,top=false){
    const clicks=[],props=[],triggers=[],body=[];
    function icon(key,image,x,y,show){
      body.push('    iconType = { name = "'+key+'" spriteType = "'+image+'" '+pos(x,y)+' alwaystransparent = yes }');
      if(show)triggers.push(key+'_visible = { '+show+' }');
    }
    function button(x,y,w,h,text,effect,enable='',show=''){
      const key='b'+clicks.length,s=canvas(w,h,1);
      if(text){
        s.frame(0,0,w,h,4);
        const z=text.length*12+8<=w&&h>=20?2:1;
        s.label(Math.floor((w-text.length*6*z)/2),Math.floor((h-7*z)/2),text,2,z);
      }else s.pixels.fill(R.CLEAR);
      const image=sprite(s.png(),w,h,null,true);
      body.push('    buttonType = { name = "'+key+'" spriteType = "'+image+'" '+pos(x,y)+' clicksound = click_default }');
      clicks.push(key+'_click = { '+effect+' }');
      if(enable)triggers.push(key+'_click_enabled = { '+enable+' }');
      if(show)triggers.push(key+'_visible = { '+show+' }');
    }
    function end(){
      gui.push('  containerWindowType = {','    name = "'+name+'"',top?'    '+pos(956,44)+' size = { width = 54 height = 28 }':
        '    '+pos(132,104)+' size = { width = 800 height = 476 } moveable = yes',...body,'  }');
      script.push('  '+name+' = {','    context_type = player_context','    window_name = "'+name+'"',
        ...(top?['    parent_window_token = top_bar']:[]),'    ai_enabled = { always = no }','    visible = { is_ai = no '+visible+' }');
      for(const [kind,list] of Object.entries({triggers,effects:clicks,properties:props}))if(list.length)
        script.push('    '+kind+' = {',...list.map(s=>'      '+s),'    }');
      script.push('  }');
    }
    return {icon,button,props,end};
  }
  const launcher=window(id+'_launcher','',true);
  launcher.button(0,0,54,28,'Museum',open(home));launcher.end();
  // Restore saved IDs through the current index. Reordered pages keep the same code.
  for(const kind of ['back','mark']){
    fx.push(id+'_restore_'+kind+' = {');
    for(const [i,p] of doc.articles.entries())fx.push('  '+(i?'else_if':'if')+' = { limit = { '+is(kind,numbers.get(p.id))+' '+allowed(p.id)+' } '+open(p.id)+' }');
    fx.push('  else = { '+open(home)+' }','}');
  }
  for(const page of doc.articles){
    const key=page.id,n=numbers.get(key),idx=route.indexOf(key),win=window(id+'_'+key,is('page',n));
    const {button,icon}=win,s=canvas(800,476);
    s.frame(0,0,800,476,4);s.box(2,2,796,56,1);s.label(20,9,doc.title+'   /   '+page.section,4,1);
    s.label(20,30,page.title,3);s.box(2,416,796,58,1);
    const links=[];
    for(const o of page.objects){
      if(o.kind==='BOX')s.fill(o);
      for(const r of o.runs||[]){
        s.label(r.x,r.y,r.text,r.to?4:o.kind==='HEADING'?3:2);
        if(r.to){s.box(r.x,r.y+16,r.text.length*12,1,4);links.push([r.x,r.y,r.text.length*12,19,r.to]);}
      }
    }
    icon('paper',sprite(s.png(),800,476),0,0);
    for(const [x,y,w,h,to] of links)button(x,y,w,h,'',open(to),allowed(to));
    for(const o of page.objects){
      const {x,y,w,h,value}=o;
      if(o.to)button(x,y,w,h,o.kind==='HOTSPOT'?'':value,open(o.to),allowed(o.to));
      if(o.kind!=='PLACE')continue;
      const a=get(value);
      if(a.m.kind==='PHOTO')icon(o.id,sprite(M.image(a,w,h),w,h),x,y);
      if(a.m.kind==='AUDIO')button(x,y,w,h,'> Play recording',cue(a));
      if(a.m.kind!=='MOVIE')continue;
      icon('poster',sprite(M.image(a,w,h),w,h),x,y);
      const chapters=a.m.chapters.length?a.m.chapters:[{ms:0,title:'Play',caption:''}];
      const bw=Math.floor(w/chapters.length);
      if(bw<38)throw Error('Line '+o.line+' · chapters do not fit.');
      for(const [i,ch] of chapters.entries()){
        const duration=(chapters[i+1]?.ms||Math.round(a.duration/100)*100)-ch.ms;
        const film=M.strip(a,ch.ms,duration,w,h);
        const name=sprite(film.data,w,h,film),tag='movie'+i,prop=id+'_'+key+'_'+tag;
        const show=is('clip',i+1);
        icon(tag,name+'a',x,y,show);
        choices.push('defined_text = { name = '+prop+' text = { trigger = { '+is('turn',1)+' } localization_key = '+name+'b } text = { localization_key = '+name+'a } }');
        win.props.push(tag+' = { image = "['+prop+']" }');
        const sub=canvas(w,17,1);sub.label(3,5,ch.caption,2,1);icon('sub'+i,sprite(sub.png(),w,17),x,y+h,show);
        button(x+i*bw,y+h+18,bw-2,22,'> '+ch.title,val('clip',i+1)+' if = { limit = { '+is('turn',1)+' } '+val('turn',0)+' } else = { '+val('turn',1)+' } '+cue(a,ch.ms,duration));
        report.media.push({id:value,chapter:ch.title,frames:film.count,bytes:film.data.length});
      }
    }
    if(page.receipt){
      for(const seen of [true,false]){
        const tag=canvas(282,20,1);tag.label(4,6,seen?'Campaign: host report received':'Campaign: no verified host receipt',4,1);
        icon(seen?'received':'unknown',sprite(tag.png(),282,20),468,24,(seen?'':'NOT = { ')+'has_country_flag = '+page.receipt+(seen?'':' }'));
      }
    }
    button(758,12,30,30,'X',close);
    const nav=(x,w,label,target)=>button(x,430,w,30,label,open(target),allowed(target));
    nav(14,94,'Home',home);
    button(116,430,88,30,'Back',id+'_restore_back = yes');
    nav(212,116,'< Prev',route[idx-1]||home);
    nav(336,116,'Next >',route[idx+1]||home);
    button(460,430,94,30,'Mark',val('mark',n));
    button(562,430,110,30,'Resume',id+'_restore_mark = yes');
    button(680,430,104,30,'Close',close);win.end();
    fx.push(id+'_open_'+key+' = {','  '+val('back',id+'_page'),'  '+val('page',n),'  '+val('clip',0),'  set_country_flag = '+id+'_seen_'+key,
      ...page.cues.map(c=>'  '+cue(get(c.target))),'}');
  }
  write('interface/'+id+'.gui',[...gui,'}']);write('interface/'+id+'.gfx',[...gfx,'}']);
  write('common/scripted_guis/'+id+'.txt',[...script,'}']);write('common/scripted_effects/'+id+'.txt',fx);
  if(choices.length)write('common/scripted_localisation/'+id+'.txt',choices);
  if(sounds.length)write('sound/'+id+'.asset',['category = { name = "Effects" soundeffects = { '+[...audio.values()].join(' ')+' } }',...sounds]);
  if(debug)write('events/'+id+'_debug.txt',['add_namespace = '+id+'_debug',...[open(home),close].map((action,i)=>
    'country_event = { id = '+id+'_debug.'+(i+1)+' hidden = yes is_triggered_only = yes immediate = { '+action+' log = "'+id+' test '+(i+1)+'" } }')]);
  report.bytes=Object.values(files).reduce((sum,b)=>sum+Buffer.byteLength(b),0);
  return {files,report};
}
module.exports={preflight,build};
