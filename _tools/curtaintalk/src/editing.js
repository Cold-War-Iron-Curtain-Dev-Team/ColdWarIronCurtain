'use strict';
// Reparse the selected revision so visual gestures never rely on stale line offsets.
const ScriptEdit=((L,P)=>{
  function objects(c){return c.objects||c.buttons.map(b=>({...b,kind:'button'}));}
  const handler=(c,o)=>o.name&&c.handlers?.find(h=>h.event==='click'&&h.name===o.name);
  function add(source,selection){
    if(selection.source!==source)throw Error('Source changed. Select the object again.');
    const s=L.compile(source),c=s.cards.find(c=>c.name===selection.card);
    const o=c&&objects(c).find(o=>o.line===selection.line);
    if(!o||handler(c,o))throw Error('Select an object without a handler.');
    const eol=source.match(/\r\n?|\n/)?.[0]||'\n';
    const rows=source.split(/\r\n?|\n/);
    let name=o.name;
    const line=o.line-1,raw=rows[line],ts=P.tokens(raw,o.line,L);
    const inherited=s.cards.filter(d=>objects(d).some(x=>x.line===o.line));
    if(!name){
      let i=1;
      while(inherited.some(d=>objects(d).some(b=>b.name==='button_'+i)))i++;
      name='button_'+i;
    }
    let action='';
    if(o.action){
      const start=o.actionStart??ts[6].start;
      action=raw.slice(start,ts.at(-1).end);
      if(o.action.visual){
        const v=o.action.visual.line-1;
        const tokens=P.tokens(rows[v],v+1,L);
        action=rows[v].slice(tokens[0].start,tokens.at(-1).end)+eol+'    '+action;
        rows[v]=rows[v].slice(0,tokens[0].start)+rows[v].slice(tokens.at(-1).end);
      }
      rows[line]=raw.slice(0,ts[o.name?6:5].end)+raw.slice(ts.at(-1).end);
    }
    if(!o.name)rows[line]=rows[line].slice(0,ts[0].end)+' '+name+rows[line].slice(ts[0].end);
    // An inherited inline action belongs to every card. Expand it on each
    // before making the selected card's copy editable.
    for(const d of (action?inherited:[c]).slice().reverse()){
      let at=(d.endLine||s.cards[s.cards.indexOf(d)+1]?.line||rows.length+1)-1;
      while(at>d.line&&!rows[at-1].trim())at--;
      rows.splice(at,0,'  ON CLICK '+name,'    '+(action||'# Write your commands here'),'  END CLICK');
    }
    const result=rows.join(eol);
    const card=L.compile(result).cards.find(d=>d.name===c.name);
    return {source:result,card:c.name,line:handler(card,{name}).line+1};
  }
  // Where an object leads. An inline GO TO also gives the source span of its
  // destination, as offsets into this exact text. Never keep them for a later revision.
  function link(source,selection){
    if(selection.source!==source)throw Error('Source changed. Select the object again.');
    const s=L.compile(source),c=s.cards.find(c=>c.name===selection.card);
    const o=c&&objects(c).find(o=>o.line===selection.line);
    if(!o)throw Error('Select an object on the card.');
    const info={object:o,type:handler(c,o)?'script':o.action?.type||'none',
      cards:s.cards.filter(d=>objects(d).some(x=>x.line===o.line)).map(d=>d.name)};
    if(info.type!=='go')return info;
    const breaks=/\r\n?|\n/g;
    let at=0;
    for(let n=1;n<o.line;n++){breaks.exec(source);at=breaks.lastIndex;}
    const token=P.tokens(source.slice(at).split(/[\r\n]/,1)[0],o.line,L).at(-1);
    return {...info,target:o.action.target,start:at+token.start,end:at+token.end};
  }
  // Point a link at another card. Nothing but the destination token changes.
  // Returns null when the link already goes there.
  function retarget(source,selection,target){
    const at=link(source,selection);
    if(at.type!=='go')throw Error('Select a button with a GO TO link.');
    if(!L.compile(source).cards.some(c=>c.name===target))throw Error('Choose a card in this stack.');
    if(target===at.target)return null;
    const result=source.slice(0,at.start)+target+source.slice(at.end);
    L.compile(result);
    return {source:result,card:selection.card,line:selection.line};
  }
  return {objects,handler,add,link,retarget};
})(typeof module==='undefined'?Language:require('./language'),typeof module==='undefined'?Program:require('./program'));
if(typeof module!=='undefined')module.exports=ScriptEdit;
