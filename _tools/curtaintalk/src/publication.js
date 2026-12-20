'use strict';
// A publication is indexed by author IDs. Only ordinary stacks use state expansion.
const Publication=(()=>{
  const effects=['cut','dissolve','wipe','iris','blinds','checkerboard','barn','push','slide','crossfade','zoom','page','filmstrip'];
  const kinds=['PHOTO','MOVIE','AUDIO'];
  const id=/^[a-z][a-z0-9_]{0,47}$/;
  const fail=(line,msg)=>{throw Object.assign(new Error('Line '+line+' · '+msg),{line});};
  function tokens(row,line){
    const out=[],re=/\s*(?:("(?:\\.|[^"\\])*")|([^\s"#]+)|(#.*$))/gy;
    while(re.lastIndex<row.trimEnd().length){
      const m=re.exec(row);
      if(!m)fail(line,'Check the quoted string.');
      if(m[3])break;
      let value=m[2];
      if(m[1])try{value=JSON.parse(m[1]);}catch{fail(line,'Use JSON string escapes.');}
      out.push({value,quoted:!!m[1],start:re.lastIndex-(m[1]||m[2]).length,end:re.lastIndex});
    }
    return out;
  }
  function patch(source,expected,line,values){
    if(source!==expected)fail(line,'Document changed. Select the object again.');
    const rows=source.split(/(\r\n|\n|\r)/),n=2*(line-1);
    let row=rows[n];
    const spans=tokens(row,line);
    for(const key of Object.keys(values).map(Number).sort((a,b)=>b-a)){
      const s=spans[key];
      if(!s)fail(line,'No editable token here.');
      row=row.slice(0,s.start)+(s.quoted?JSON.stringify(String(values[key])):values[key])+row.slice(s.end);
    }
    rows[n]=row;
    return rows.join('');
  }
  function links(str){
    const pieces=[];let start=0;
    for(const m of str.matchAll(/\[\[([a-z][a-z0-9_]*)\|([^\]\n]+)\]\]/g)){
      pieces.push({text:str.slice(start,m.index)},{text:m[2],to:m[1]});start=m.index+m[0].length;
    }
    return pieces.concat({text:str.slice(start)});
  }
  // Fixed metrics give the offline reader and native sprites identical link hit areas.
  function wrap(obj){
    const max=Math.floor(obj.w/12),runs=[];
    let x=0,y=0;
    for(const part of links(obj.value))for(let word of part.text.split(/(\s+)/).filter(Boolean)){
      if(/^\s/.test(word)){if(x)x++;continue;}
      if(x&&x+word.length>max){x=0;y++;}
      while(word){
        const chunk=word.slice(0,max);
        runs.push({x:obj.x+x*12,y:obj.y+y*22,text:chunk,to:part.to});
        x+=chunk.length;word=word.slice(max);
        if(word){x=0;y++;}
      }
    }
    return runs;
  }
  function compile(source){
    const doc={articles:[],index:new Map(),cast:new Map(),tours:[],sources:[],templates:new Map()};
    let page,section='',visual={effect:'crossfade',ms:320},template;
    const rows=source.replace(/^\uFEFF/,'').split(/\r\n?|\n/);
    for(let i=0;i<rows.length;i++){
      const line=i+1,t=tokens(rows[i],line),[cmd,...a]=t.map(x=>x.value);
      if(!cmd)continue;
      const check=(ok,msg)=>{if(!ok)fail(line,msg||'Invalid '+cmd+' declaration.');};
      const num=(s,max=86400000)=>{check(/^\d+$/.test(s)&&+s<=max,'Expected an integer up to '+max);return Number(s);};
      const name=s=>{check(id.test(s||''),'Expected a lowercase identifier.');return s;};
      if(!doc.id&&cmd!=='PUBLICATION')fail(line,'Start with PUBLICATION.');
      if(cmd==='PUBLICATION'){
        check(!doc.id&&a.length===2);doc.id=name(a[0]);doc.title=a[1];continue;
      }
      if(cmd==='SOURCE'){check(a.length===2);doc.sources.push({id:name(a[0]),text:a[1],line});continue;}
      if(cmd==='THEME'){check(a.length===1);doc.theme=a[0];continue;}
      if(cmd==='SECTION'){check(a.length===1);section=a[0];continue;}
      if(cmd==='TOUR'){check(a.length>=3);doc.tours.push({id:name(a[0]),title:a[1],route:a.slice(2),line});continue;}
      if(cmd==='VISUAL'){
        check(effects.includes(a[0])&&a.length===2);visual={effect:a[0],ms:num(a[1],10000)};
        if(page)page.visual=visual;
        continue;
      }
      if(kinds.includes(cmd)){
        const [key,file,credit,rights,start='0',end='0']=a;
        check(a.length>=4&&a.length<=6&&!doc.cast.has(name(key))&&credit&&rights);
        check(file&&!/[:\\\x00-\x1f]/.test(file)&&file.split('/').every(s=>s&&s!=='.'&&s!=='..'),'Use a project-relative media path.');
        const media={id:key,file,credit,rights,start:num(start),end:num(end),kind:cmd,line,chapters:[]};
        check(!media.end||media.end>media.start);doc.cast.set(key,media);continue;
      }
      if(cmd==='CHAPTER'){
        const m=doc.cast.get(a[0]);check(m?.kind==='MOVIE'&&a.length===4);
        const ms=num(a[1]);check(m.chapters.length?ms>m.chapters.at(-1).ms:ms===0,'Chapters must increase from 0.');
        m.chapters.push({ms,title:a[2],caption:a[3],line});continue;
      }
      if(cmd==='TEMPLATE'){
        check(!page&&!template&&a.length===1&&!doc.templates.has(name(a[0])));
        template={objects:[],line};doc.templates.set(a[0],template);continue;
      }
      if(cmd==='ARTICLE'){
        check(!page&&!template&&[2,4].includes(a.length)&&!doc.index.has(name(a[0])));
        const base=doc.templates.get(a[3]);if(a.length===4)check(a[2]==='USE'&&base);
        page={id:a[0],title:a[1],section,visual,line,objects:(base?.objects||[]).map(o=>({...o,shared:true})),cues:[],requires:[]};
        doc.articles.push(page);doc.index.set(page.id,page);continue;
      }
      if(cmd==='END'){
        check((page||template)&&a[0]===(page?'ARTICLE':'TEMPLATE'));
        (page||template).end=line;page=template=null;continue;
      }
      check(page||template,'Put this inside an article or template.');
      if(cmd==='REQUIRE'){check(page&&a.length);page.requires=a;continue;}
      if(cmd==='RECEIPT'){check(page&&a.length===1);page.receipt=name(a[0]);continue;}
      if(cmd==='PLAY'||cmd==='AT'||cmd==='ON'){
        check(page);
        const event=cmd==='AT'?'time':cmd==='PLAY'?'time':a[0];
        const [op,target,...args]=cmd==='PLAY'?[cmd,...a]:a.slice(1);
        check(['time','ENDED','CHAPTER','LINK','VISIT'].includes(event)&&['PLAY','GO','SHOW','HIDE','MOVE','OPACITY'].includes(op));
        check(target&&args.length===({MOVE:3,OPACITY:2}[op]||0));
        page.cues.push({event,at:cmd==='AT'?num(a[0]):0,op,target,args:args.map(v=>num(v)),line});continue;
      }
      check(['TEXT','HEADING','CAPTION','BUTTON','HOTSPOT','PLACE','BOX','SEE'].includes(cmd),'Unknown instruction '+cmd);
      const objects=(page||template).objects,auto=a.length===1||cmd==='SEE';
      if(auto){
        check((cmd==='TEXT'&&a.length===1)||(cmd==='SEE'&&a.length===2));
        const y=Math.max(78,...objects.map(o=>o.y+o.h+6));
        a.splice(0,a.length,'item_'+line,'30',String(y),'730',cmd==='SEE'?'32':'66',...(cmd==='SEE'?[a[1],a[0]]:a));
      }
      check(a.length===(['BUTTON','SEE'].includes(cmd)?7:6)&&!objects.some(o=>o.id===name(a[0])));
      const [x,y,w,h]=a.slice(1,5).map(s=>num(s,800));
      check(w>=12&&h>=12&&y>=62&&x+w<=800&&y+h<=414,'Place objects within the 800 x 352 content area at y=62.');
      const o={id:name(a[0]),kind:cmd,x,y,w,h,value:a[5],to:cmd==='HOTSPOT'?a[5]:a[6],line,auto};
      if(cmd==='BOX')check(/^#[a-fA-F0-9]{6}$/.test(o.value));
      if(['TEXT','CAPTION','HEADING'].includes(cmd)){
        o.runs=wrap(o);check(o.runs.every(r=>r.y+14<=y+h),'Text overflows '+o.id+'.');
        check(!links(o.value).some(p=>!p.to&&/\[\[|\]\]/.test(p.text)),'Check inline link syntax.');
      }
      objects.push(o);
    }
    if(page||template)fail((page||template).line,'Missing END.');
    if(!doc.articles.length)fail(1,'Add an article.');
    const dest=(key,line)=>{if(!doc.index.has(key))fail(line,'Missing article '+key);};
    for(const t of doc.tours)for(const key of t.route)dest(key,t.line);
    for(const p of doc.articles){
      p.requires.forEach(k=>dest(k,p.line));
      for(const o of p.objects){
        if(o.to)dest(o.to,o.line);
        if(o.kind==='PLACE'&&!doc.cast.has(o.value))fail(o.line,'Missing media '+o.value);
        for(const r of o.runs||[])if(r.to)dest(r.to,o.line);
      }
      for(const c of p.cues){
        if(c.op==='GO')dest(c.target,c.line);
        else if(c.op==='PLAY'){if(!doc.cast.has(c.target))fail(c.line,'Missing media '+c.target);}
        else if(!p.objects.some(o=>o.id===c.target))fail(c.line,'Unknown object '+c.target);
      }
      p.cues.sort((a,b)=>a.at-b.at);
    }
    // A cycle of automatic page changes would trap the reader.
    const checked=new Set();
    for(const p of doc.articles){
      let q=p;const path=new Set();
      while(q&&!checked.has(q)){
        if(path.has(q))fail(q.line,'Automatic navigation cycle.');
        path.add(q);q=doc.index.get(q.cues.find(c=>c.event==='time'&&c.op==='GO')?.target);
      }
      for(const item of path)checked.add(item);
    }
    return doc;
  }
  function session(doc,saved={}){
    const valid=k=>doc.index.has(k);
    const visited=new Set((saved.visited||[]).filter(valid)),bookmarks=new Set((saved.bookmarks||[]).filter(valid));
    const home=doc.articles[0].id,back=[],forward=[];
    let current=home,tour=doc.tours.find(t=>t.id===saved.tour)||doc.tours[0];
    const unlocked=k=>doc.index.get(k)?.requires.every(id=>visited.has(id));
    if(unlocked(saved.current))current=saved.current;
    visited.add(current);
    function go(key,mode='link'){
      if(!valid(key))throw Error('Unknown article '+key);
      if(!unlocked(key))return false;
      if(key===current)return true;
      (mode==='back'?forward:back).push(current);
      if(mode==='link')forward.length=0;
      current=key;visited.add(key);return true;
    }
    function next(delta=1){
      const route=tour?.route||doc.articles.map(a=>a.id),i=route.indexOf(current);
      return go(route[i+delta]||home);
    }
    return {get page(){return doc.index.get(current);},get tour(){return tour;},visited,bookmarks,go,unlocked,next,
      start(id){tour=doc.tours.find(t=>t.id===id)||doc.tours[0];return go(tour?.route[0]||home);},
      back:()=>back.length&&go(back.pop(),'back'),forward:()=>forward.length&&go(forward.pop(),'forward'),
      home:()=>go(home),mark(){if(!bookmarks.delete(current))bookmarks.add(current);},
      save:()=>({current,visited:[...visited],bookmarks:[...bookmarks],tour:tour?.id})};
  }
  return {compile,session,patch,tokens,links,wrap,effects,kinds,is:s=>/^\uFEFF?(?:\s*(?:#[^\n]*)?\r?\n)*\s*PUBLICATION\s+[a-z][a-z0-9_]{0,47}\s+"/.test(s)};
})();
if(typeof module!=='undefined')module.exports=Publication;
