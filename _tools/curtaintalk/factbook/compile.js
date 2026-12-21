'use strict';
const fs=require('node:fs'),path=require('node:path'),P=require('../src/publication');
const text=f=>fs.readFileSync(path.join(__dirname,f),'utf8').replace(/\r\n/g,'\n');
const data=f=>JSON.parse(text(f));
const classic=['starts','factions','treaties','comecon','doctrine','museum','budget','taxes','debt','inflation','crises','markets'];
function compile(source=text('world.ct')){
  const p=P.read(source),{countries,museum}=data('records.json'),names=new Map(countries.map(c=>[c.tag,c.title]));
  const link=t=>'[[country.'+t+'|'+names.get(t)+']]';
  p.media=data('media.json');p.atlas=data('assets/atlas/boundaries.json');
  for(const r of countries){
    const id='country.'+r.tag,over=p.articles.find(a=>a.id===id);
    const [a,b]=r.years;
    const related=[...new Set([...a.others,...b.others])].filter(t=>names.has(t));
    const state=(y,x)=>{
      const intro=x.states?x.states+' state records assigned':x.cores?'No assigned states. '+x.cores+' core claims':'No state ownership or cores recorded';
      return y+'  /  '+intro+'.'+(x.seat?' Capital state: '+x.seat+'.':'')+(x.city?' Major city: '+x.city+'.':'')+(x.party?' Government file: '+x.party+'.':'')+
        (x.official&&x.official!==r.title?' Scenario name: '+x.official+'.':'');
    };
    const fields=state(1949,a)+'\n\n'+state(1980,b);
    const area=a.region||b.region,places=[...new Set([...a.places,...b.places])].slice(0,5);
    const intro=r.title+' ('+r.tag+') appears in the '+area+' section of the CWIC catalogue. '+
      (a.states&&b.states?'Both starts assign territory to this record.':a.states?'The 1949 setup assigns territory. The later state files no longer do.':b.states?'This record gains assigned territory by the 1980 start.':'This entry represents a special, dependent or potential country record. It may be absent from the starting map.')+
      (places.length?' Associated state files include '+places.join(', ')+'.':'')+
      (related.length?' The recorded claims overlap territory assigned to '+related.map(link).join(', ')+'.':'');
    const row=over||{id,group:'Countries',title:r.title,body:intro,see:[],source:'CWIC • country and state histories'};

    Object.assign(row,{tag:r.tag,region:area,flag:r.flag,alias:r.file+' '+r.tag+' '+a.official+' '+b.official,
      scenario:fields,record:r.file,flagSource:r.flagSource,see:[...new Set([...row.see,...related.map(t=>'country.'+t),'guide.starts','history.nato'])]});
    if(!over)p.articles.push(row);
  }
  for(const a of museum){
    a.see=['guide.museum','culture.discs'];
    p.articles.push(a);
  }
  const legacy=text('../examples/encyclopedia.ct');
  for(const [i,k] of classic.entries()){
    const card=legacy.split('CARD '+k+' USE article')[1].split('\nCARD ')[0];
    const get=key=>card.match(new RegExp('SET '+key+' "([^"]+)"'))[1];
    const other=classic[(i+1)%classic.length];
    p.articles.push({id:'guide.'+k,group:'Playing CWIC',title:get('heading'),body:get('body')+'\n\nContinue to [[guide.'+other+'|'+other+']].',
      legacy:i+1,source:get('reference'),see:['guide.'+other,i===5?'museum.59':i<5?'history.nato':'country.USA']});
  }
  // Each shelf is circular. Even a one-off event or an unused country has
  // a stable reference from another article and can be reached without search.
  for(const group of new Set(p.articles.map(a=>a.group))){
    const shelf=p.articles.filter(a=>a.group===group).sort((a,b)=>a.title.localeCompare(b.title,'en'));
    shelf.forEach((a,i)=>{a.next=shelf[(i+1)%shelf.length].id;if(!a.see.includes(a.next))a.see.push(a.next)});
  }
  P.validate(p);return p;
}
module.exports={compile,classic};
if(require.main===module){
 const p=compile(),s=JSON.stringify(p);
 const output=path.join(__dirname,'catalogue.js'),bundle='window.FACTBOOK='+s+';\n';
 if(process.argv.includes('--check')){
  if(text('catalogue.js')!==bundle)throw Error('Rebuild catalogue.js');
 }else fs.writeFileSync(output,bundle);
 console.log(p.articles.length,'articles,',p.media.length,'films,',P.validate(p).unreferenced.length,'index-only entries');
}
