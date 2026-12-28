'use strict';
const Reader=(()=>{
 const $=id=>document.getElementById(id),el=$('screen'),other=$('other'),P=Publication;
 const p=window.FACTBOOK;let ix=P.index(p);const get=id=>ix.byId.get(id),groups=[...new Set(p.articles.map(a=>a.group))];
 const photos=p.articles.filter(a=>a.image),path='../../Cold War Iron Curtain/',ui=path+'gfx/interface/cwic_factbook/ui/',asset='factbook/assets/';
 const params=new URLSearchParams(location.search),store='CWIC.Factbook.v4';
 let saved={};try{saved=JSON.parse(localStorage.getItem(store)||'{}')}catch{}
 const session=P.session(p,saved),s=session.state;
 let page=s.main.id?'article':'home',year=1980,zoom=1,query='',group='',region='',decade='',film=p.media[0],audioOnly=false,photo=0,timer=0,booting=false,chime,scale=1,focusTag='';
 const esc=t=>String(t??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 const btn=(a,t,x='',d=false)=>'<button data-a="'+a+'" '+x+(d?' disabled':'')+'>'+esc(t)+'</button>';
 const link=(id,t)=>'<a href="#'+id+'" data-a="link:'+id+'">'+esc(t||get(id).title)+'</a>';
 const source=s=>/^https?:\/\//.test(s)?'<a target="_blank" rel="noopener" href="'+esc(s)+'">'+esc(s)+'</a>':esc(s);
 const rich=t=>P.spans(t).map(z=>z.to?link(z.to,z.text):esc(z.text)).join('').split('\n\n').map(t=>'<p>'+t+'</p>').join('');
 const banner=(label,head)=>'<div class="banner"><div class="eyebrow">'+esc(label)+'</div><h1 title="'+esc(head)+'">'+esc(head)+'</h1></div>';
 const options=(arr,val)=>arr.map(x=>'<option '+(String(val)===String(x)?'selected':'')+'>'+esc(x)+'</option>').join('');
 const picture=(file,more='')=>'<img alt="" src="'+esc(file)+'" '+more+'>';
 const hit=(a,x,y,w,h,name)=>btn(a,'','class="hit" title="'+esc(name)+'" aria-label="'+esc(name)+'" style="left:'+x+'px;top:'+y+'px;width:'+w+'px;height:'+h+'px"');
 function save(){try{localStorage.setItem(store,JSON.stringify(s))}catch{}}
 function fit(){
   scale=Math.min(1,(innerWidth-8)/($('case').offsetWidth),(innerHeight-10)/$('case').offsetHeight);
   $('stage').style.zoom=scale;
   for(const node of [$('case'),other])if(node.style.left&&!node.hidden)place(node,parseFloat(node.style.left),parseFloat(node.style.top));
 }
 function place(node,x,y){
   node.style.left=Math.max(0,Math.min(x,innerWidth/scale-node.offsetWidth))+'px';
   node.style.top=Math.max(0,Math.min(y,innerHeight/scale-node.offsetHeight))+'px';
 }
 document.addEventListener('pointerdown',e=>{
   const grip=e.target.closest('.grip');if(!grip||e.target.closest('button'))return;
   const node=grip.parentNode,l=node.offsetLeft-e.clientX/scale,t=node.offsetTop-e.clientY/scale;
   grip.setPointerCapture(e.pointerId);grip.onpointermove=e=>place(node,l+e.clientX/scale,t+e.clientY/scale);
   grip.onlostpointercapture=()=>grip.onpointermove=null;
 });
 function animate(node,key){
   const fx=p.transitions[key]||p.transitions.article;
   if(s.transition==='off'||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
   const start={iris:{clipPath:'circle(0 at center)'},wipe:{clipPath:'inset(0 100% 0 0)'},zoom:{transform:'scale(.38)',opacity:.1},barn:{clipPath:'inset(0 50%)'},slide:{transform:'translateX(50px)',opacity:.3},dissolve:{opacity:0},fade:{opacity:0}};
   const end={clipPath:'inset(0)',transform:'none',opacity:1};
   if(fx.kind==='iris')end.clipPath='circle(80% at center)';
   let frames=[start[fx.kind],end];
   if(['checkerboard','blinds'].includes(fx.kind)){
     const checker=fx.kind==='checkerboard';
     frames=Array.from({length:12},(_,i)=>({maskImage:checker?'repeating-conic-gradient(black 0 '+(15*i)+'deg,transparent '+(15*i)+'deg 180deg)':'repeating-linear-gradient(black 0 '+(2*i)+'px,transparent '+(2*i)+'px 22px)',maskSize:'44px 44px'}));
   }
   node.animate(frames,{duration:fx.ms*(s.transition==='fast'?.4:1),easing:'ease-out'});
 }
 function chrome(){
   document.body.className=s.edition;
   const rail=(a,t,i)=>'<button data-a="'+a+'"><b>'+i+'</b>'+t+'</button>';
   $('left').innerHTML=[['home','Home','⌂'],['back','Back','◀'],['next','Forward','▶'],['index','Find','⚲'],['favorites','Favorites','★'],['recent','History','◷']].map(x=>rail(...x)).join('');
   $('right').innerHTML=[['atlas','Atlas','◎'],['media','Media','▷'],['tour','Tours','⚑'],['timeline','Timeline','↣'],['desktop','Desktop','▣'],['preferences','Settings','⚙']].map(x=>rail(...x)).join('');
   const classic=s.edition==='mac8';
   $('controls').innerHTML=(classic?[['desktop','Desktop'],['home','Home'],['back','◀'],['next','▶'],['index','Find'],['media','Media'],['preferences','Settings']]:[['resume','Resume']]).map(x=>btn(...x)).join('')+btn('restart','Restart')+btn('studio','Studio');
   fit();
 }
 function cover(){
   return picture(ui+(s.edition==='mac8'?'home_mac8':'home')+'.png','class="cover" alt="World Factbook 98"')+
   ['index','atlas','media','tour','timeline','museum'].map((a,i)=>hit(a,75,49+49*i,235,45,['Encyclopedia','World Atlas','Media Library','Guided Tours','Timeline','Museum'][i])).join('')+
   [50,76,63,3,79,93,99].map((n,i)=>hit('open:museum.'+n,0,28+57*i,58,56,get('museum.'+n).title)).join('');
 }
 function desktop(){
   const win=s.edition==='win95',icons=win?[['preferences','My Computer',2],['countries','Network Neighborhood',75],['home','World Factbook',221],['atlas','World Atlas',294],['media','Media Library',367]]:[['home','Factbook',36],['atlas','World Atlas',128],['media','Media',220],['preferences','Preferences',312]];
   return picture(ui+'desktop_'+s.edition+'.png','class="cover"')+icons.map(([a,name,y])=>hit(a,win?0:511,y,win?98:108,70,name)).join('')+(win?hit('preferences',2,452,55,22,'Start')+hit('resume',61,452,160,22,'World Factbook'):'');
 }
 function preferences(){
   return banner('Control panel','Preferences')+'<div class="panel"><h2>Computer</h2><p>'+p.themes.map(t=>btn('os:'+t.id,t.system,'',s.edition===t.id)).join(' ')+'</p><p>Switching computers keeps both articles open. Each computer starts up on its first visit.</p><hr><p>Open article links in &nbsp;'+btn('mode',s.same?'This window':'A comparison window')+'</p><p>Transitions &nbsp;'+['normal','fast','off'].map(x=>btn('speed:'+x,x,'',s.transition===x)).join(' ')+'</p><p>'+btn('restart','Restart computer')+' '+btn('resume','Resume reading')+' '+btn('studio','Publication Studio')+'</p><hr><p>'+btn('favorites','Favorites')+' '+btn('recent','Reading history')+' '+btn('home','Home')+'</p><p>HyperCurtain 0.4 &nbsp; • &nbsp; '+p.articles.length+' entries &nbsp; • &nbsp; offline edition</p></div>';
 }
 function sheet(slot){
   const a=get(s[slot].id),t=p.tour.indexOf(a.id),isCountry=a.group==='Countries';
   const info=a.group+(a.year?'    /    '+a.year:'')+(t>=0?'    /    World tour '+(t+1)+' of '+p.tour.length:'');
   let side='';
   if(isCountry)side+='<span class="flag" style="background-position:-'+a.flag%24*60+'px -'+Math.floor(a.flag/24)*40+'px"></span> <b>'+a.tag+'</b><p>'+esc(a.region)+'</p>'+btn('map:'+a.tag,'Historical atlas')+btn('live:'+a.tag,'Live campaign');
   if(a.image)side+=picture(path+a.image,'data-a="photo:'+a.id+'"')+btn('photo:'+a.id,'View photograph');
   if(a.media)side+=picture(asset+a.media+'.jpg','data-a="film:'+a.media+'"')+btn('film:'+a.media,'▶  Play film');
   if(t>=0)side+=btn('open:'+p.tour[t-1],'‹ Previous stop','',!t)+btn('open:'+p.tour[t+1],'Next stop ›','',t===p.tour.length-1)+btn('live:'+a.tag,'Campaign comparison');
   side+=btn('star:'+a.id,s.favorites.includes(a.id)?'★  Saved':'☆  Add favorite')+'<h4>SEE ALSO</h4>'+a.see.map(id=>link(id)).join('');
   return banner(info,a.title)+'<div class="sheet"><article>'+rich(a.body)+(a.scenario?'<h3>Scenario records</h3>'+rich(a.scenario):'')+'<div class="byline">'+source(a.source)+(a.record?'<br>'+esc(a.record)+' · '+esc(a.flagSource):'')+(a.credit?.length?'<br>'+a.credit.map(source).join(' · '):'')+'</div></article><aside>'+side+'</aside></div>';
 }
 function restore(node,slot){
   const a=node.querySelector('article');if(!a)return;
   a.scrollTop=s[slot].offset;
   a.onscroll=()=>{if(a.isConnected){s[slot].offset=a.scrollTop;save()}};
 }
 function compare(animateIt=true){
   other.hidden=!s.compare.id||booting||page==='preferences';
   if(!other.hidden&&innerWidth/scale>=1180&&!$('case').style.top)$('case').style.left='12px';
   if(other.hidden&&!$('case').style.top)$('case').style.left='';
   if(other.hidden){other.innerHTML='';return}
   other.innerHTML='<header class="grip">Comparison &nbsp; '+btn('back','◀')+btn('next','▶')+btn('swap','Swap')+btn('replace','Replace')+btn('dismiss','×','aria-label="Close comparison"')+'</header>'+sheet('compare');
   if(!other.style.left)place(other,innerWidth/scale-566,innerHeight/scale*.2);
   restore(other,'compare');if(animateIt)animate(other,'compare');
 }
 function index(){
   return banner('World Factbook',({favorites:'Favorites',recent:'Recently viewed',timeline:'Timeline',tour:'The Cold War  •  1949–1991'})[page]||'Encyclopedia')+
   '<div class="menubar"><input id="search" type="search" placeholder="Find articles, places or tags" value="'+esc(query)+'">'+
   (page==='index'?'<select id="group">'+options(['All sections',...groups],group)+'</select>':'')+
   (page==='timeline'?'<select id="decade">'+options(['All years','1940s','1950s','1960s','1970s','1980s','1990s','2000s'],decade)+'</select>':'')+
   (group==='Countries'?'<select id="region">'+options(['All regions',...new Set(p.articles.filter(a=>a.group==='Countries').map(a=>a.region))],region)+'</select>':'')+
   '<small id="count"></small></div><div class="list" id="results"></div><div class="menubar">'+
   btn('index','All sections')+btn('countries','Countries')+btn('favorites','Favorites')+btn('recent','History')+btn('timeline','Timeline')+btn('tour','Tour')+'</div>';
 }
 function results(){
   let rows=ix.search(query,group,region);
   if(page==='timeline')rows=rows.filter(a=>a.year&&(!decade||Math.floor(a.year/10)===parseInt(decade)/10)).sort((a,b)=>a.year-b.year);
   if(['tour','favorites','recent'].includes(page)){
     const order=page==='tour'?p.tour:s[page];rows=order.map(get).filter(x=>rows.includes(x));
   }
   $('count').textContent=rows.length+' found';
   $('results').innerHTML=rows.map(a=>'<button data-a="open:'+a.id+'"><b>'+esc(a.title)+'</b><small>'+esc(a.group)+' &nbsp; '+esc(a.year||a.tag)+'</small></button>').join('')||'<p class="panel">No entries here. Try All sections or another term.</p>';
   $('results').scrollTop=0;
 }
 function atlas(){
   return banner('Historical boundaries    /    '+p.atlas[year].date,'World Atlas')+
     '<div class="menubar">'+Object.keys(p.atlas).map(y=>btn('year:'+y,y,'',year==y)).join('')+' '+btn('zoom','Zoom ×'+zoom)+btn('live:'+focusTag,'Campaign')+'</div>'+
     '<div class="pan"><canvas id="atlas"></canvas></div><div id="mapTitle"></div><small class="source">Adapted from <a href="https://icr.ethz.ch/data/cshapes/" target="_blank" rel="noopener">CShapes 2.0</a> · Schvitz et al. · <a href="factbook/assets/atlas/NOTICE.md" target="_blank">CC BY-NC-SA 4.0</a> · Click land for its entry.</small>';
 }
 function paintMap(){
   const map=$('atlas'),g=map.getContext('2d'),img=new Image(),areas=p.atlas[year].areas;
   map.width=1440;map.height=720;map.style.width=620*zoom+'px';
   img.onload=()=>{
     if(!map.isConnected)return;
     g.drawImage(img,0,0);
     const im=g.getImageData(0,0,1440,720),ids=new Uint8Array(1440*720);
     const colors=['345f8a','99b282','eac186','d9937d','f5e0a6','87b9ae','ac9ec2','c4bd84'].map(x=>parseInt(x,16));
     for(let i=0;i<ids.length;i++){
       const v=ids[i]=im.data[4*i],c=colors[v?(v-1)%7+1:0],edge=v&&(ids[i-1]!==v||ids[i-1440]!==v);
       for(let j=0;j<3;j++)im.data[4*i+j]=(c>>(16-j*8)&255)*(edge?.6:1);
     }
     g.putImageData(im,0,0);
     const locate=e=>{const b=map.getBoundingClientRect();return areas[ids[Math.floor((e.clientY-b.top)*720/b.height)*1440+Math.floor((e.clientX-b.left)*1440/b.width)]-1]};
     function info(a){
       $('mapTitle').innerHTML=a?'<b>'+esc(a[0])+' &nbsp; / &nbsp; '+esc(a[1])+'</b>'+(a[2]?link('country.'+a[2],'Dossier · '+a[2]):'No exact CWIC match'):'Point to a territory to see its name and capital.';
     }
     const point=areas.find(a=>a[2]&&a[2]===focusTag);
     if(point){
       g.strokeStyle='#b71914';g.lineWidth=5;g.beginPath();g.arc(point[3],point[4],15,0,Math.PI*2);g.stroke();
       map.parentNode.scrollTo(point[3]*620*zoom/1440-310,point[4]*620*zoom/1440-155);
     }
     info(point);map.onmousemove=e=>info(locate(e));
     map.onclick=e=>{const a=locate(e);if(a?.[2]){focusTag=a[2];go('link:country.'+a[2])}};
   };
   img.src=Disc.layers[year];
 }
 function media(){
   return banner('Multimedia    /    Sound and vision','Media Library')+'<div class="mosaic">'+p.media.map(m=>'<section>'+picture(asset+m.id+'.jpg','data-a="film:'+m.id+'"')+'<h2>'+esc(m.title)+'</h2><p>'+m.year+' &nbsp; • &nbsp; 00:06</p>'+btn('film:'+m.id,'▶  Play movie')+btn('audio:'+m.id,'♪  Audio only')+link(m.article,'Related article')+'</section>').join('')+'</div><div class="panel">'+btn('photo:'+photos[0].id,'Photo album · '+photos.length)+btn('museum','Museum')+btn('tour','Guided tour')+'<p>Two chapters per film. Select a picture to play, or use Audio only to listen to the original soundtrack.</p></div>';
 }
 function player(){
   return banner((audioOnly?'Audio':'Movie')+'   /   '+film.year+'   /   '+film.author,film.title)+
    '<div class="player"><main><div><video id="movie" preload="auto" poster="'+asset+film.id+'.jpg" src="'+asset+film.id+'.webm" style="'+(audioOnly?'visibility:hidden':'')+'"></video><div id="subs" style="width:355px"></div></div>'+
    '<section><b>Chapters</b><p>'+btn('seek:0','1 · 00:00')+' '+btn('seek:3','2 · 00:03')+'</p><p>'+esc(film.note)+'</p>'+link(film.article)+'<p><a target="_blank" rel="noopener" href="'+esc(film.source)+'">'+esc(film.credit)+'</a></p>'+btn('media','Library')+' '+btn('picture',audioOnly?'Show picture':'Audio only')+'</section></main>'+
    '<input type="range" id="seek" aria-label="Position" min="0" max="6" step=".01" value="0"><div class="menubar">'+
    btn('play','▶','id="play" title="Play / pause"')+btn('stop','■')+btn('replay','↻')+btn('step:-1','◀|')+btn('step:1','|▶')+'<span id="time"></span>'+btn('cc','CC')+btn('mute','♪')+'<input aria-label="Volume" id="volume" type="range" step=".01" min="0" max="1" value="1" style="width:75px"><select id="rate">'+options(['0.5×','1×','1.5×','2×'],'1×')+'</select>'+btn('full','⛶')+'</div></div>';
 }
 function controls(){
   const v=$('movie');
   function tick(){
     if(!v.isConnected)return;
     const t=v.currentTime;$('play').textContent=v.paused?'▶':'Ⅱ';$('seek').value=t;
     $('time').textContent='0:'+t.toFixed(2).padStart(5,'0')+' / 0:06';
     $('subs').textContent=s.noCC?'':film.captions[+(t>=3)];
   }
   for(const e of ['play','pause','timeupdate','seeked','loadedmetadata','ended'])v.addEventListener(e,tick);
   v.onclick=()=>go('play');$('seek').oninput=e=>v.currentTime=+e.target.value;
   $('volume').oninput=e=>{v.volume=+e.target.value;v.muted=false};
   $('rate').onchange=e=>v.playbackRate=parseFloat(e.target.value);tick();
 }
 function slide(){
   const a=photos[photo];return banner('Museum    /    '+(photo+1)+' of '+photos.length,a.title)+picture(path+a.image,'class="photo"')+
    '<div class="menubar">'+btn('slide:-1','◀ Previous')+btn('auto',timer?'Pause':'Slideshow')+btn('slide:1','Next ▶')+btn('link:'+a.id,'Read article')+btn('media','Library')+'</div><div class="source">'+(a.credit?.length?a.credit.map(source).join(' · '):esc(a.source))+'</div>';
 }
 function live(){
   const a=get('country.'+focusTag);
   return banner('Campaign comparison    /    Offline','Live campaign')+'<div class="panel"><h2>'+esc(a?.title||'Your country')+'</h2><p>Live government and alliance details are available inside CWIC. This offline reader has no connection to a running save.</p><hr><h3>Historical reference</h3><p>Map date &nbsp; '+p.atlas[year].date+'</p>'+(a?rich(a.scenario):'')+btn('atlas','Dated atlas')+btn('resume','Resume')+'</div>';
 }
 function render(key=page){
   if(page!=='photo'){clearInterval(timer);timer=0}
   $('movie')?.pause();chrome();
   el.innerHTML=({home:cover,desktop,preferences,article:()=>sheet('main'),atlas,media,player,photo:slide,live})[page]?.()??index();
   if(page==='article')restore(el,'main');
   if(page==='atlas')paintMap();
   if(page==='player')controls();
   if($('search')){
     results();$('search').oninput=e=>{query=e.target.value;results()};
     if($('group'))$('group').onchange=e=>{group=e.target.selectedIndex?e.target.value:'';region='';render()};
     if($('region'))$('region').onchange=e=>{region=e.target.selectedIndex?e.target.value:'';results()};
     if($('decade'))$('decade').onchange=e=>{decade=e.target.selectedIndex?e.target.value:'';results()};
   }
   compare(false);save();animate(el,key);
 }
 function boot(os,force=false){
   const cold=session.boot(os,force);page=s.main.id?'article':'home';
   if(!cold||params.has('skip')&&!force){render('switch');return}
   booting=true;chrome();other.hidden=true;$('movie')?.pause();
   el.innerHTML='<div id="boot" role="button" tabindex="0" title="Click to skip startup"></div>';
   chime=new Audio(path+'sound/events/'+p.themes.find(t=>t.id===os).boot+'.wav');
   chime.play().catch(()=>{});
   const target=$('boot');
   function done(){
     if(!target.isConnected)return;
     chime.pause();booting=false;render('switch');
   }
   target.onclick=done;target.onkeydown=e=>{if(e.key==='Enter')done()};
   if(os==='mac8'){
     target.innerHTML='<canvas width="310" height="238"></canvas>';
     const stack=Language.compile(Disc.stack),vm=Runtime.create(stack),g=target.firstChild.getContext('2d');
     vm.start();let last=performance.now();
     function paint(now){
       if(!target.isConnected)return;
       const ms=Math.max(0,Math.floor(now-last));last+=ms;if(ms)vm.advance(ms);
       g.putImageData(new ImageData(Raster.rgba(vm.picture(),Language.palettes[stack.palette]),310,238),0,0);
       if(vm.busy)requestAnimationFrame(paint);else setTimeout(done,420);
     }
     paint(last);
   }else{
     const strip=new Image();
     strip.onload=()=>{
       target.append(strip);const t=performance.now();
       function paint(now){
         if(!target.isConnected)return;
         const i=Math.floor((now-t)/500);
         if(i>=18)return done();
         strip.style.left=(-624*i)+'px';requestAnimationFrame(paint);
       }
       paint(t);
     };
     strip.onerror=done;strip.src=ui+'startup_'+os+'.png';
   }
 }
 function go(command,slot='main'){
   if(booting){$('boot')?.click();return}
   const [a,v]=command.split(':'),movie=$('movie');
   const change=(id,where)=>{
     session.open(id,where);
     if(where==='compare'){compare();save();return}
     page='article';render();
   };
   if(movie){
     switch(a){
       case 'play':return movie.paused?movie.play():movie.pause();
       case 'stop':movie.pause();movie.currentTime=0;return;
       case 'seek':case 'replay':movie.currentTime=+(v||0);return movie.play();
       case 'step':movie.pause();movie.currentTime=Math.min(movie.duration,Math.max(0,movie.currentTime+Number(v)/24));return;
       case 'mute':movie.muted=!movie.muted;return;
       case 'picture':audioOnly=!audioOnly;movie.style.visibility=audioOnly?'hidden':'visible';el.querySelector('[data-a="picture"]').textContent=audioOnly?'Show picture':'Audio only';return;
       case 'cc':s.noCC=!s.noCC;movie.dispatchEvent(new Event('timeupdate'));save();return;
       case 'full':return document.fullscreenElement?document.exitFullscreen():el.requestFullscreen();
     }
   }
   switch(a){
     case 'open':return change(v,slot);
     case 'link':return change(v,s.same?slot:'compare');
     case 'back':case 'next':
       if(slot==='main'&&page!=='article'){page=s.main.id?'article':'home';break}
       session.history(slot,a);if(slot==='compare'){compare();save();return}break;
     case 'dismiss':session.closeComparison();compare();save();return;
     case 'replace':session.replace();page='article';break;
     case 'swap':if(!s.main.id)session.replace();else session.swap();page='article';break;
     case 'resume':page=s.main.id?'article':'home';break;
     case 'star':s.favorites=s.favorites.includes(v)?s.favorites.filter(x=>x!==v):[v,...s.favorites];break;
     case 'year':year=+v;break;
     case 'zoom':zoom=zoom===4?1:zoom*2;break;
     case 'map':case 'live':focusTag=v;page=a==='map'?'atlas':'live';break;
     case 'restart':return boot(s.edition,true);
     case 'os':return boot(v);
     case 'mode':s.same=!s.same;break;
     case 'speed':s.transition=v;break;
     case 'index':case 'countries':case 'museum':case 'timeline':case 'tour':case 'favorites':case 'recent':
       query=region=decade='';group=a==='countries'?'Countries':a==='museum'?'Museum':'';
       page=group?'index':a;break;
     case 'audio':case 'film':film=p.media.find(x=>x.id===v);audioOnly=a==='audio';page='player';break;
     case 'photo':photo=photos.findIndex(a=>a.id===v);page='photo';break;
     case 'slide':photo=(photo+Number(v)+photos.length)%photos.length;break;
     case 'auto':if(timer){clearInterval(timer);timer=0}else timer=setInterval(()=>go('slide:1'),4000);break;
     case 'studio':return openStudio();
     default:page=a;
   }
   render();
 }
 document.addEventListener('click',e=>{
   const node=e.target.closest('[data-a]');if(!node)return;
   e.preventDefault();go(node.dataset.a,other.contains(node)?'compare':'main');
 });
 document.addEventListener('keydown',e=>{
   if($('studio').open||e.target.matches('input,button,select,textarea'))return;
   if(e.key==='Escape'&&s.compare.id)go('dismiss');
   if(e.key===' '&&$('movie')){e.preventDefault();go('play')}
   if((e.ctrlKey||e.metaKey)&&e.key==='f'){e.preventDefault();go('index');$('search')?.focus()}
 });
 window.addEventListener('resize',fit);
 window.addEventListener('pagehide',save);
 // Quantise luminance to the exact four Platinum colours, including movie frames.
 document.body.insertAdjacentHTML('beforeend','<svg width="0" height="0"><filter id="platinum" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncR type="discrete" tableValues=".078 .255 .643 .992"/><feFuncG type="discrete" tableValues=".082 .306 .647 .992"/><feFuncB type="discrete" tableValues=".102 .58 .667 .984"/></feComponentTransfer></filter></svg>');
 const requested=params.get('edition');
 boot(p.themes.some(t=>t.id===requested)?requested:s.edition);
 return {go,state:s,session,render,get,refresh(){ix=P.index(p);render()},get page(){return page}};
})();
