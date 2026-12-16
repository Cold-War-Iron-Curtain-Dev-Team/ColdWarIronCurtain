// The source stays authoritative. Visual gestures modify only the affected tokens.
const Editing = (function(L) {
  const colors=L.colors;
  const quote=s=>'"'+s.replace(/\\/g,'\\\\').replace(/"/g,'\\"')+'"';
  const label=a=>a.type==='go'?'GO TO '+a.target:a.type==='open'?'OPEN '+a.target:'CLOSE';
  function patch(src,line,changes) {
    const rows=src.split('\n');
    const raw=rows[line-1];
    const tokens=[];
    for(const match of raw.matchAll(/"(?:\\.|[^"\\])*"|#[^\n]*|[^\s#]+/g)) {
      if (match[0].startsWith('#')) break;
      tokens.push({start:match.index,end:match.index+match[0].length});
    }
    let row=raw;
    for (const [i,last,value] of changes.sort((a,b)=>b[0]-a[0])) {
      row=row.slice(0,tokens[i].start)+value+row.slice(tokens.at(last).end);
    }
    rows[line-1]=row;
    return rows.join('\n');
  }
  function update(src,d,fields) {
    const edits=[];
    if (fields.text!==undefined && fields.text!==d.text)
      edits.push([5,5,quote(fields.text)]);
    if (fields.action!==undefined && fields.action!==label(d.action))
      edits.push([6,-1,fields.action]);
    if (fields.x!==undefined&&Number(fields.x)!==d.x) edits.push([1,1,fields.x]);
    if (fields.y!==undefined&&Number(fields.y)!==d.y) edits.push([2,2,fields.y]);
    if (fields.color!==undefined&&fields.color!==colors[d.color]) edits.push([4,4,fields.color]);
    return patch(src,d.line,edits);
  }
  function palette(src,p) {
    const n=src.split('\n').findIndex(s=>/^\s*PALETTE\s/i.test(s));
    return n<0?src.replace(/^([ \t]*STACK\b.*)$/im,'$1\nPALETTE '+p):patch(src,n+1,[[1,1,p]]);
  }
  function objects(stack,c) {
    let shown=[];
    for (const d of c.ops) {
      if (d.op==='clear') shown=[];
      if (d.op==='show'||d.op==='hide') {
        shown=shown.filter(o=>o.layer!==d.layer);
        if (d.op==='show') {
          const group=stack.layers.find(l=>l.name===d.layer);
          for(const op of group.ops.filter(o=>o.op==='text'))shown.push({...op,layer:d.layer});
        }
      }
      if (d.op==='text')shown.push(d);
    }
    return shown.map(d=>({...d,w:(6*d.text.length-1)*d.scale,h:7*d.scale})).concat(c.buttons.map(b=>({...b,op:'button'})));
  }
  function insert(src,s,c,cmd) {
    if(c.next) throw Error('This card exits automatically. Edit the exit in Script first.');
    const rows=src.split('\n');
    let at=Math.max(c.line,...c.ops.map(d=>d.line),...c.buttons.map(d=>d.line));
    const last=c.ops.at(-1);
    if (last?.op==='fade' && last.direction==='in' && last.line===at) at--;
    rows.splice(at,0,'  '+cmd);
    return {source:rows.join('\n'),line:at+1};
  }
  function add(src,s,c,kind) {
    const objectsHere=objects(s,c);
    const w=Math.min(104,s.width-20),h=21;
    const free=(x,y)=>!objectsHere.some(d=>x<d.x+d.w+2&&d.x<x+w+2&&y<d.y+d.h+2&&d.y<y+h+2);
    let spot;
    for (const [x,y] of [[161,149],[14,149],[14,90],[14,65]]) {
      if(x+w<s.width && y+h<s.height && free(x,y)){spot=[x,y];break;}
    }
    for(let y=s.height-h-8;y>=5&&!spot;y-=3)for(let x=8;x+w<s.width;x+=5)
      if(free(x,y)){spot=[x,y];break;}
    if (!spot) throw Error('No clear space for a new object. Move a label or use Script.');
    const [x,y]=spot;
    if (kind==='text')return insert(src,s,c,'TEXT '+x+' '+y+' 1 ink "New text"');
    if (kind==='button') {
      const next=s.cards.find(a=>a.name!==c.name);
      return insert(src,s,c,'BUTTON '+x+' '+y+' '+w+' '+h+' "New button" '+(next?'GO TO '+next.name:'CLOSE'));
    }
    let n=s.cards.length+1;
    while (s.cards.some(a=>a.name==='card_'+n))n++;
    const name='card_'+n;
    const b=insert(src,s,c,'BUTTON '+x+' '+y+' '+w+' '+h+' "New exhibit" GO TO '+name);
    const shared=c.ops.some(o=>o.op==='show'&&o.layer==='cabinet') && s.width===310 && s.height===210;
    const cmds=['CARD '+name,shared?'  SHOW cabinet':'  CLEAR paper',
      '  TEXT 14 '+(shared?38:8)+' '+(s.width>160?2:1)+' ink "New exhibit"'];
    if (s.height>=150) cmds.push('  TEXT 14 86 1 ink "Edit this caption."');
    const backY=shared?152:s.height-28;
    cmds.push('  BUTTON 14 '+backY+' 90 20 "Back" GO TO '+c.name,'  FADE IN 240 6');
    const source=b.source+(b.source.endsWith('\n')?'\n':'\n\n')+cmds.join('\n')+'\n';
    const next=L.compile(source).cards.at(-1);
    return {source,card:name,line:next.ops.find(d=>d.op==='text').line};
  }
  return {label,update,palette,objects,add};
})(Language);
