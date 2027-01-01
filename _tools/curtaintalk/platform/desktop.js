'use strict';
const $=id=>document.getElementById(id),book=window.FACTBOOK,A=Applications;
const doc=Object.create(null),running=new Map(),disk=new Drive(localStorage),breaks=new Set();
const source=Object.create(null),historyMap=new Map(),aside=document.querySelector('aside');
let os=localStorage.getItem('hc.profile')||'win95',z=1,focused,selected,design=false,override=false,field,tag='USA',timer;
const icons={manager:'▤',editor:'✎',calculator:'±',control:'⚙',factbook:'▥',atlas:'◎',media:'▶'};
const pref=()=>JSON.parse(localStorage.getItem('hc.settings.'+os)||'{}');
function el(tag,parent,text,cls){
  const node=document.createElement(tag);if(text!=null)node.textContent=text;
  if(cls)node.className=cls;if(parent)parent.append(node);return node;
}
function notify(msg){$('notice').textContent=msg;clearTimeout(timer);timer=setTimeout(()=>$('notice').textContent='',5000)}
function attempt(fn){try{return fn()}catch(e){notify(e.message);console.warn(e.message)}}
function btn(parent,label,fn,cls){const b=el('button',parent,label,cls);b.onclick=()=>attempt(fn);return b}
function title(key){return ({manager:os==='win95'?'Explorer':'Finder',editor:os==='win95'?'Notepad':'SimpleText'})[key]||doc[key].title}
function layout(){
  $('profile').value=os;$('desk').className=os;
  $('desk').style.background=({ocean:'#147d83',slate:'#52667b',pine:'#265949'})[pref().color]||(os==='win95'?'#008080':'#697fa1');
  $('icons').replaceChildren();
  for(const key of Object.keys(icons)){
    const b=btn($('icons'),'',()=>launch(key),'shortcut');b.dataset.app=key;
    el('b',b,icons[key]);b.append(title(key));
  }
  tasks();
}
function tasks(){
  $('tasks').replaceChildren();$('menu').textContent=os==='win95'?'Windows 95    •    Unrestricted': '◆    '+$('profile').selectedOptions[0].text+'    /    '+(focused?title(focused.key):'Finder');
  for(const c of running.values())btn($('tasks'),title(c.key),()=>focus(c));
}
function focus(c){
  if(focused)focused.win.classList.remove('front');
  c.win.hidden=false;focused=c;c.win.classList.add('front');c.win.style.zIndex=++z;tasks();
}
function closeApp(c){
  c.nodes.film?.pause();c.win.remove();running.delete(c.key);
  if(c===focused)focused=null;tasks();
}
function drag(node,move,finish){
  node.onpointerdown=e=>{
    if(e.button||e.target.closest('.title button'))return;
    e.preventDefault();node.setPointerCapture(e.pointerId);
    const x=e.clientX,y=e.clientY;
    node.onpointermove=m=>move(m.clientX-x,m.clientY-y);
    node.onpointerup=node.onpointercancel=()=>{node.onpointermove=node.onpointerup=node.onpointercancel=null;finish()};
  };
}
function list(c,key,items){
  const root=c.nodes[key];root.replaceChildren();
  for(const [text,value] of items){
    const item=el('div',root,text);item.tabIndex=0;
    item.onclick=()=>{if(design)return;root.querySelector('.chosen')?.classList.remove('chosen');item.className='chosen';send(c,key,[value])};
    item.onkeydown=e=>{if(e.key==='Enter')item.click()};
  }
}
function folder(c,path){
  const p=disk.path(path),items=disk.list(p);c.nodes.folder.value=p;c.path=p;c.pick=null;
  services['view.folder'](c,items);
}
function readArticle(c,key){
  const a=book.articles.find(a=>a.id===key);if(!a)throw Error('Unknown article '+key);
  c.article=key;if(a.tag)tag=a.tag;
  const n=c.nodes.article;n.replaceChildren();el('strong',n,a.title);el('p',n,String(a.year||''));
  for(const part of a.body.split(/(\[\[.*?\]\])/g)){
    if(!part.startsWith('[['))n.append(part);
    else{
      const [target,label]=part.slice(2,-2).split('|');
      const link=el('a',n,label||target);link.href='#';link.onclick=e=>{e.preventDefault();send(c,'articles',[target])};
    }
  }
  n.scrollTop=0;
}
function map(c,year){
  c.year=year;const n=c.nodes.world;n.replaceChildren();const canvas=el('canvas',n);canvas.width=1440;canvas.height=720;
  canvas.style.cssText='width:100%;height:100%;display:block';
  const image=new Image();
  image.onload=()=>{
    const g=canvas.getContext('2d');g.drawImage(image,0,0);
    const pixels=g.getImageData(0,0,1440,720),rgb=pixels.data,ids=new Uint8Array(1440*720);
    const colors=[0x365f86,0x99b282,0xeac186,0xd9937d,0xf5e0a6,0x87b9ae,0xac9ec2,0xc4bd84];
    for(let i=0;i<ids.length;i++){
      const v=ids[i]=rgb[4*i],color=colors[v?(v-1)%7+1:0];
      const edge=v&&(ids[i-1]!==v||ids[i-1440]!==v);
      for(let j=0;j<3;j++)rgb[4*i+j]=(color>>(16-j*8)&255)*(edge?.6:1);
    }
    g.putImageData(pixels,0,0);
    canvas.onclick=e=>{
      const i=Math.floor(e.offsetY*720/canvas.clientHeight)*1440+Math.floor(e.offsetX*1440/canvas.clientWidth);
      const region=book.atlas[year].areas[ids[i]-1];if(region)send(c,'world',[region[2]]);
    };
  };
  image.src=layers[year];
  for(const [country,capital,key,x,y] of book.atlas[year].areas){
    if(!key)continue;
    const b=btn(n,'',()=>send(c,'world',[key]));b.dataset.country=key;b.title=country+' · '+capital;b.setAttribute('aria-label',country);
    b.style.left=(x/14.4)+'%';b.style.top=(y/7.2)+'%';
  }
  services['atlas.select'](c,tag);
}
function keyboard(){ $('keys').hidden=!$('keys').hidden }
const services={
  property(c,key){
    const n=c.nodes[key];if(!n)throw Error('Unknown object '+key);
    return {...c.controls.find(v=>v.id===key),text:n.value??n.textContent};
  },
  'system.launch'(c,key){return launch(key).key},
  'system.keyboard':keyboard,
  'system.open'(c,path){
    const value=disk.read(path);
    if(c.key==='editor'&&value===null)throw Error('Choose a document, not a folder');
    if(c.key==='manager')c.pick=path;
    if(value===null){folder(launch('manager'),path);return}
    if(c.key==='editor'){if(c.dirty&&!confirm('Discard unsaved edits?'))return;loadText(c,path,value);return}
    const ed=launch('editor');if(send(ed,'document',[path,value]))ed.dirty=false;
  },
  'disk.list'(c,p){return disk.list(p)},
  'view.folder'(c,items){
    c.path=c.nodes.folder.value;c.pick=null;
    list(c,'items',items.map(v=>[(v.folder?'▣  ':'▤  ')+v.name,v.path]));
    for(const row of c.nodes.items.children){
      const click=row.onclick;row.onclick=()=>{if(design)return;const i=Array.from(row.parentElement.children).indexOf(row);
        c.pick=items[i].path;c.nodes.name.value=items[i].name;
        c.nodes.items.querySelector('.chosen')?.classList.remove('chosen');row.className='chosen'};
      row.ondblclick=click;row.onkeydown=e=>{if(e.key==='Enter')click()};
    }
  },
  'disk.write'(c,p,v){disk.change('write',p,v);c.dirty=false;const m=running.get('manager');if(m)folder(m,m.path)},
  'disk.action'(c,op,p,name){
    if(op==='Up')return folder(c,disk.parent(c.path));
    if(op!=='Delete'&&!name.trim())throw Error('Enter a name or destination first');
    const target=disk.path(name.startsWith('/')?name:p+'/'+name);
    if(op==='Folder'||op==='New')disk.change(op,target);
    else{
      if(!c.pick)throw Error('Select an item first');
      if(op==='Delete'&&!confirm('Delete '+c.pick+' and its contents?'))return;
      disk.change(op,c.pick,target);
    }
    folder(c,c.path);c.nodes.name.value='';
  },
  'settings.apply'(c,key){
    const prefs=pref();if(['mute','unmute'].includes(key))prefs.mute=key==='mute';else prefs.color=key;
    localStorage.setItem('hc.settings.'+os,JSON.stringify(prefs));layout();
    const film=running.get('media')?.nodes.film;if(film)film.muted=!!prefs.mute;
  },
  'book.search'(c,q){
    const needle=q.toLowerCase();list(c,'articles',book.articles.filter(a=>(a.title+' '+a.id).toLowerCase().includes(needle)).map(a=>[a.title,a.id]));
  },
  'book.read':readArticle,
  'book.country'(){const a=launch('factbook');readArticle(a,'country.'+tag)},
  'atlas.show':map,
  'atlas.select'(c,key){
    tag=key;
    const hit=book.atlas[c.year].areas.find(a=>a[2]===key);
    c.nodes.location.textContent=hit?hit[0]+' · '+hit[1]:key+' · Select a location';
    c.nodes.read.disabled=!key||!book.articles.some(a=>a.id==='country.'+key);
    for(const dot of c.nodes.world.querySelectorAll('button'))dot.classList.toggle('current',dot.dataset.country===key);
  },
  'media.play'(c,id){
    const item=book.media.find(m=>m.id===id);if(!item)throw Error('Unknown media');
    c.nodes.title.textContent=item.title;c.nodes.film.src='../factbook/assets/'+item.id+'.webm';
    c.nodes.film.play().catch(e=>notify(e.message));
  }
};
function loadText(c,path,value){
  c.nodes.path.value=path;c.nodes.body.value=value;c.dirty=false;
  for(const key of ['path','body'])delete c.vm.props[key];
}
function sync(c){
  for(const [k,p] of Object.entries(c.vm.props)){
    const n=c.nodes[k];if(!n)continue;
    if('text' in p){if('value' in n)n.value=p.text;else n.textContent=p.text;}
    for(const key of ['width','height','x','y'])if(key in p)n.style[({x:'left',y:'top'})[key]||key]=p[key]+'px';
  }
  inspect(c);
}
function send(c,key,args=[]){
  if(design||source[c.key]!==doc[c.key].source||doc[c.key].imports.some(id=>source[id]!==doc[id].source))return;
  if(key==='document'&&c.dirty&&!confirm('Discard unsaved edits?'))return;
  const ok=attempt(()=>{c.vm.send(key,args,breaks);return true});sync(c);return ok;
}
function render(c){
  const project=doc[c.key],old=c.nodes;
  if(c.win.offsetLeft+project.width+8>$('desk').clientWidth)c.win.style.left=Math.max(0,$('desk').clientWidth-project.width-12)+'px';
  c.controls=A.controls(project,os);c.nodes=Object.create(null);
  c.win.style.width=(project.width+6)+'px';c.pane.style.height=project.height+'px';c.caption.textContent=title(c.key);
  const live=new Set();
  for(const v of c.controls){
    const type=v.type,element=({input:'input',editor:'textarea',button:'button',media:'video'})[type]||'div';
    const n=old[v.id]?.dataset.type===type?old[v.id]:el(element,c.pane);
    live.add(n);c.nodes[v.id]=n;n.dataset.type=type;n.dataset.id=v.id;n.className='control '+type+' '+v.id;
    Object.assign(n.style,{left:v.x+'px',top:v.y+'px',width:v.width+'px',height:v.height+'px'});
    if(type==='input'||type==='editor'){
      if(!old[v.id]){if(['name','query'].includes(v.id))n.placeholder=v.text;else n.value=v.text}
      n.onfocus=()=>field=n;n.oninput=()=>{delete c.vm.props[v.id];if(c.key==='editor')c.dirty=true};n.readOnly=design;
    }else if(type==='media'){n.controls=true;n.muted=!!pref().mute}
    else if(type==='button'||type==='label'){if(type==='button'||!old[v.id]||!['article','location','title'].includes(v.id))n.textContent=v.text}
    n.onclick=design?null:()=>{if(type==='button')send(c,v.id)};
    n.onpointerdown=null;
    if(design){
      drag(n,(dx,dy)=>{n.style.left=v.x+dx+'px';n.style.top=v.y+dy+'px'},()=>{
        choose(c.key);selected=v.id;const patch={};
        if(n.offsetLeft!==v.x)patch.x=n.offsetLeft;if(n.offsetTop!==v.y)patch.y=n.offsetTop;
        if(Object.keys(patch).length)modify(patch);else inspector();
      });
    }
  }
  for(const n of Object.values(old))if(!live.has(n))n.remove();
  sync(c);
}
function launch(key){
  if(!doc[key]||doc[key].kind!=='APPLICATION')throw Error('Unknown app');
  if(!aside.hidden&&key!==current()){selected=null;choose(key)}
  if(running.has(key)){const c=running.get(key);focus(c);return c}
  const win=el('div',$('windows'),null,'window'),bar=el('div',win,null,'title');
  win.dataset.app=key;win.style.left=Math.max(0,Math.min(118+running.size*31,$('desk').clientWidth-doc[key].width-12))+'px';
  win.style.top=48+(running.size%6)*33+'px';
  const c={win,key,nodes:Object.create(null),caption:el('span',bar),pane:el('div',win,null,'pane')};
  const restore=()=>{if(win.hidden)win.hidden=false;focus(c)};
  win.addEventListener('focusin',()=>{if(focused!==c)restore()});
  c.vm=A.machine(doc[key],doc,services,c);running.set(key,c);
  btn(bar,'–',()=>{win.hidden=true;focused=null;tasks()});btn(bar,'×',()=>{if(!c.dirty||confirm('Discard unsaved edits?'))closeApp(c)});
  win.onpointerdown=()=>focus(c);
  let left=win.offsetLeft,top=win.offsetTop;
  drag(bar,(dx,dy)=>{win.style.left=Math.max(0,Math.min($('desk').clientWidth-75,left+dx))+'px';win.style.top=Math.max(30,Math.min($('desk').clientHeight-64,top+dy))+'px'},()=>{left=win.offsetLeft;top=win.offsetTop});
  render(c);focus(c);
  if(key==='manager')folder(c,'/');
  if(key==='factbook'){services['book.search'](c,'');readArticle(c,book.articles[0].id)}
  if(key==='atlas')map(c,1980);
  return c;
}
