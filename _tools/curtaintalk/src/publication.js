'use strict';
// CurtainTalk publication target. A publication addresses a catalogue by ID. It does
// not create a VM state for every possible article, history and theme combination.
const Publication=(()=>{
  const link=/\[\[([a-z0-9_.-]+)(?:\|([^\]\n]+))?\]\]/ig;
  const effects=['dissolve','iris','wipe','blinds','zoom','checkerboard','barn','slide','fade'];
  function read(source){
    const p={version:4,articles:[],themes:[],tour:[],sources:{},films:[],transitions:{}};
    let current=null;
    const lines=source.replace(/^\uFEFF/,'').split(/\r?\n/);
    for(const [idx,l] of lines.entries()){
      const s=l.trim(),line=idx+1;
      if(!s||s.startsWith('#'))continue;
      const [op,...fields]=s.split(/\s+/),arg=s.slice(op.length).trim();
      const [a,b,c,d,e,f]=arg.split(/\s*\|\s*/);
      function fail(msg){throw Error('Line '+line+' · '+msg)}
      switch(op){
        case 'PUBLICATION':p.name=arg;break;
        case 'THEME':p.themes.push({id:a,name:b,system:c,boot:d});break;
        case 'SOURCE':p.sources[a]=b;break;
        case 'TOUR':p.tour.push(...fields);break;
        case 'VISUAL':if(!effects.includes(fields[1])||!(+fields[2]>=0&&+fields[2]<=3000))fail('Invalid transition');
          p.transitions[fields[0]]={kind:fields[1],ms:+fields[2]};break;
        case 'ARTICLE':
          if(!/^[\w.-]+$/.test(a)||!b||!c||!p.sources[e])fail('Expected ID, collection, title, year and named source');
          current={id:a,group:b,title:c,year:+d||null,source:p.sources[e],tag:f||'',line,body:'',see:[]};
          p.articles.push(current);break;
        case 'TEXT':if(!current)fail('TEXT requires an article');current.body+=(current.body?'\n\n':'')+arg;break;
        case 'SEE':if(!current)fail('SEE requires an article');current.see.push(...fields);break;
        case 'PLAY':if(!current)fail('PLAY requires an article');current.media=arg;break;
        case 'MOVIE':p.films.push(a);break;
        default:fail('Unknown publication command '+op);
      }
    }
    if(!p.name)throw Error('Missing PUBLICATION');
    return p;
  }
  function spans(text){
    const parts=[];let n=0;
    for(const m of text.matchAll(link)){
      if(n<m.index)parts.push({text:text.slice(n,m.index)});
      parts.push({to:m[1],text:m[2]||m[1]});n=m.index+m[0].length;
    }
    if(n<text.length)parts.push({text:text.slice(n)});
    return parts;
  }
  function validate(p){
    const all=new Map(),incoming={},films=new Set(p.media.map(f=>f.id));
    for(const r of p.articles){
      if(all.has(r.id)||!r.body||!r.title)throw Error('Duplicate or empty article '+r.id+' line '+r.line);
      all.set(r.id,r);
    }
    for(const r of p.articles){
      if(r.media&&!films.has(r.media))throw Error('Missing movie '+r.media+' at '+r.id);
      for(const to of [...(r.see||[]),...spans(r.body).filter(s=>s.to).map(s=>s.to)]){
        if(!all.has(to))throw Error('Unknown link '+to+' in '+r.id+' line '+r.line);
        (incoming[to]??=[]).push(r.id);
      }
      if(spans(r.body).some(s=>!s.to&&/\[\[|\]\]/.test(s.text)))throw Error('Bad link in '+r.id);
    }
    for(const id of [...p.tour,...p.media.map(m=>m.article)])if(!all.has(id))throw Error('Missing tour or film article '+id);
    for(const id of p.films)if(!films.has(id))throw Error('Undeclared film '+id);
    for(const r of p.articles)if(r.tag&&!all.has('country.'+r.tag))throw Error('No country '+r.tag+' on '+r.id);
    return {incoming,unreferenced:[...all.keys()].filter(x=>!incoming[x])};
  }
  function index(p){
    const byId=new Map(p.articles.map(a=>[a.id,a]));
    const norm=s=>s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
    const texts=p.articles.map(r=>norm([r.id,r.title,r.group,r.year,r.body,r.alias].join(' ')));
    return {byId,search(q,category='',region=''){
      const terms=norm(q).trim().split(/\s+/);
      return p.articles.filter((r,i)=>(!category||r.group===category)&&(!region||region===r.region)&&terms.every(t=>texts[i].includes(t)))
        .sort((a,b)=>Number(norm(b.title).startsWith(terms[0]))-Number(norm(a.title).startsWith(terms[0]))||a.title.localeCompare(b.title,'en'));
    }};
  }
  function session(p,saved={}){
    const {byId}=index(p);
    const pane=()=>({id:null,offset:0,back:[],next:[]});
    const s={edition:'win95',booted:[],favorites:[],recent:[],transition:'normal',main:pane(),compare:pane(),...saved};
    if(!p.themes.some(t=>t.id===s.edition))s.edition=p.themes[0].id;
    for(const slot of ['main','compare'])if(!byId.has(s[slot]?.id))s[slot]=pane();
    function open(id,slot='compare'){
      if(!byId.has(id))throw Error('Unknown article '+id);
      const w=s[slot];
      if(w.id&&w.id!==id)w.back=[...w.back.slice(-31),{id:w.id,offset:w.offset}];
      Object.assign(w,{id,offset:0,next:[]});
      s.recent=[id,...s.recent.filter(x=>x!==id)].slice(0,32);
    }
    function history(slot,dir){
      const w=s[slot],to=dir==='back'?'next':'back';
      while(w[dir].length){
        const next=w[dir].pop();if(!byId.has(next.id))continue;
        w[to].push({id:w.id,offset:w.offset});Object.assign(w,next);break;
      }
    }
    return {state:s,open,history,replace(){if(s.compare.id){open(s.compare.id,'main');s.main.offset=s.compare.offset;s.compare=pane()}},
      swap(){if(s.compare.id)[s.main,s.compare]=[s.compare,s.main]},
      closeComparison(){s.compare=pane()},
      boot(edition=s.edition,force=false){
        if(!p.themes.some(e=>e.id===edition))throw Error('Unknown theme '+edition);
        s.edition=edition;const cold=!s.booted.includes(edition);
        if(cold)s.booted.push(edition);return cold||force;
      }};
  }
  return {read,spans,validate,index,session,effects};
})();
if(typeof module!=='undefined')module.exports=Publication;
