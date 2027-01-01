'use strict';
const layout=require('../factbook/layout.json');
const keys=Object.keys(layout),ids=new Map(keys.map((key,i)=>[key,i+1]));
const page=key=>{if(!ids.has(key))throw Error('Unknown publication page '+key);return ids.get(key)};
const sheet=n=>Math.floor((n-1)/8)+1,frame=n=>(n-1)%8+1;
module.exports=function library({window,fx,defined,set,eq,branch,show,hide,flag,apps}){
  const call=k=>'hc_'+k+' = yes ';
  const years=apps[5].controls.filter(v=>v.id.startsWith('y')).map(v=>Number(apps[5].handlers[v.id].body[0].expr.args[0].literal));
  const films=apps[6].controls.filter(v=>v.type==='button').map(v=>({...v,key:apps[6].handlers[v.id].body[0].expr.args[0].literal}));
  const not=t=>'NOT = { '+t+' } ';
  function effect(name,body){fx.push('hc_'+name+' = {\n'+body+'\n}')}
  function choose(rows){
    if(rows.length===1)return rows[0][1]+'\n';
    const mid=rows.length>>1;
    return branch('check_variable = { hc_page < '+rows[mid][0]+' } ',choose(rows.slice(0,mid)),choose(rows.slice(mid)));
  }
  function imageKey(target){
    const sheets=target==='atlas'?[...new Set(years.map(y=>sheet(page('atlas.'+y))))]:Array.from({length:sheet(keys.length)},(_,i)=>i+1);
    defined.push('defined_text = { name = HCPage'+target+'\n'+sheets.map(n=>
      'text = { trigger = { '+eq(target+'sheet',n)+' } localization_key = GFX_fb_page'+n+' }').join('\n')+'\ntext = { localization_key = GFX_fb_page1 } }');
  }
  const link=target=>{
    const key=target.replace(/^\+/,'');
    if(key.startsWith('live.'))return ids.get('country.'+key.slice(5))||page('index');
    if(key.startsWith('!'))return page('index');
    return page(key);
  };
  const sizes={};
  const paint=keys.map((key,i)=>{
    const n=i+1;
    let s=set('booksheet',sheet(n))+set('bookframe',frame(n));
    for(const [kind,hits] of Object.entries(layout[key])){
      sizes[kind]=Math.max(sizes[kind]||0,hits.length);
      s+=set('hits_'+kind,hits.length);
      hits.forEach(([x,y,dest],j)=>{
        const b='hits_'+kind+j;
        s+=set(b+'x',x+5)+set(b+'y',y+31)+set(b,link(dest));
      });
    }
    return [n,s];
  });
  imageKey('book');imageKey('atlas');
  effect('paint',Object.keys(sizes).map(k=>set('hits_'+k,0)).join('')+choose(paint));
  effect('book_open',branch(eq('page',0),set('page',page('index')))+call('paint')+show('book'));
  years.forEach(y=>{
    const n=page('atlas.'+y);
    effect('year_'+y,set('year',y)+set('atlassheet',sheet(n))+set('atlasframe',frame(n))+show('atlas'));
  });
  effect('atlas_open',branch(eq('year',0),call('year_1949'))+show('atlas'));
  const go=k=>set('to',page(k))+call('goto');
  const routes=[
    ...years.map(y=>[page('atlas.'+y),call('year_'+y)]),
    [page('media'),show('media')],
    ...films.flatMap((f,i)=>['film.','audio.'].filter(p=>ids.has(p+f.key)).map(p=>[page(p+f.key),set('film',i+1)+set('playing',0)+show('media')])),
    [page('preferences'),show('prefs')]
  ];
  effect('goto',routes.reduceRight((no,[n,action])=>branch(eq('to',n),action,no),
    set('previous','hc_page')+set('page','hc_to')+call('book_open')));
  window('book',-311,-278,630,555,'World Factbook',flag('desk')+flag('book'),(button,label,icon,hit)=>{
    icon('paper',5,31,'GFX_fb_page1','','image = "[HCPagebook]" frame = hc_bookframe');
    for(const [kind,count] of Object.entries(sizes))for(let i=0;i<count;i++){
      const b='hits_'+kind+i;
      hit(b,'GFX_fb_'+kind,'x = hc_'+b+'x y = hc_'+b+'y','check_variable = { hc_hits_'+kind+' > '+i+' } ',set('to','hc_'+b)+call('goto'));
    }
    [['Index',go('index')],['Countries',go('list.Countries')],['USA',go('country.USA')],['Atlas',call('atlas_open')],['Back',branch('check_variable = { hc_previous > 0 } ',set('to','hc_previous')+call('goto'))]].forEach(([s,a],i)=>button(s,6+124*i,515,118,31,a));
  });
  window('atlas',-282,-252,630,555,'World Atlas',flag('desk')+flag('atlas'),(button,label,icon)=>{
    icon('atlas',5,31,'GFX_fb_page1','','image = "[HCPageatlas]" frame = hc_atlasframe');
    years.forEach((y,i)=>{
      button(String(y),20+100*i,416,90,30,call('year_'+y),'','atlas:'+apps[5].handlers['y'+y].line);
      button('Map directory',440,470,177,30,go('areas.'+y),eq('year',y));
    });
    button('Countries',13,470,178,30,go('list.Countries'));button('Factbook',228,470,174,30,call('book_open'));
    label('Atlas year [?hc_year|0]     Open the directory to choose a country.',18,522,580,24);
  });
  window('media',-110,-176,420,360,'Media Player',flag('desk')+flag('media'),(button,label,icon)=>{
    films.forEach((film,i)=>{
      button(film.text,8+135*i,34,131,30,set('film',i+1)+set('playing',0),'','media:'+apps[6].handlers[film.id].line);
      for(const j of [1,2]){
        for(const alt of ['a','b']){
          const key=film.key+j+alt;
          icon(key,90,72,'GFX_fb_'+key,eq('film',i+1)+eq('playing',j)+(alt==='a'?flag('turn'):not(flag('turn'))));
        }
      }
    });
    for(const chapter of [1,2]){
      const sound=films.map((film,i)=>branch(eq('film',i+1),'scoped_sound_effect = cwic_fb_'+film.key+chapter+' ')).join('');
      effect('play'+chapter,branch(eq('film',0),set('film',1))+branch(flag('turn'),hide('turn'),show('turn'))+set('playing',chapter)+branch(eq('mute',0),sound));
      button('Chapter '+chapter,10+(chapter-1)*136,264,129,33,call('play'+chapter));
    }
    button('Stop',282,264,128,33,set('playing',0));
    label('Film [?hc_film|0]   Chapter [?hc_playing|0]   Muted [?hc_mute|0]',15,311,392,22);
    label('Started audio finishes its three-second segment.',15,334,392,22);
  });
};
module.exports.page=page;
