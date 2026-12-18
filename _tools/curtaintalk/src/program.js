'use strict';
// Extended source shares the original drawing parser. Keep the source lines in
// place when extracting handlers so legacy diagnostics still point at the author.
const Program = (() => {
  const extended = /^[ \t\uFEFF]*(?:(?:background|field|hotspot|set|global|cardvar|command|function|on)\b|button[ \t]+[a-z]|card[ \t]+\w+[ \t]+use\b|end[ \t]+card\b)/im;
  function tokens(raw, line, L) {
    const ts=[];
    const lexer=/\s+|#.*|"(?:\\["\\]|[^"\\])*"|[a-zA-Z][a-zA-Z0-9_]*|\d+|<>|<=|>=|[(),+*/&=<>-]/y;
    for(let pos=0;pos<raw.length;) {
      lexer.lastIndex=pos;
      const m=lexer.exec(raw);
      if(!m) throw new L.Diagnostic(line,'Invalid character or string at column '+(pos+1)+'.');
      const s=m[0];
      if(s[0]==='#') break;
      if(!/^\s/.test(s)) ts.push({v:s[0]==='"'?s:s.toLowerCase(),start:pos,end:lexer.lastIndex});
      pos=lexer.lastIndex;
    }
    return ts;
  }
  const prec={or:1,and:2,'=':3,'<>':3,'<':3,'>':3,'<=':3,'>=':3,'&':4,'+':5,'-':5,'*':6,'/':6,mod:6};
  const primitives=['text','frame','box','plot','line','clear'];
  const objectKinds=['field','button','hotspot'];
  function wrap(o,L){
    const width=Math.floor((o.w/o.scale+1)/6),out=[];
    let rest=o.text;
    while(rest){
      let end=rest.length<=width?rest.length:rest.lastIndexOf(' ',width);
      if(end<=0)end=width;
      out.push(rest.slice(0,end));
      if((out.length*8-1)*o.scale>o.h)throw new L.Diagnostic(o.valueLine||o.line,'Text overflows field '+o.name+'.');
      rest=rest.slice(end).replace(/^ +/,'');
    }
    const pitch=Math.min(10*o.scale,Math.floor((o.h-7*o.scale)/Math.max(1,out.length-1)));
    return out.map((text,i)=>({op:'text',at:0,text,line:o.line,x:o.x,y:o.y+i*pitch,scale:o.scale,color:o.color}));
  }
  function compile(source,L) {
    const rows=source.replace(/^\uFEFF/,'').split(/\r\n?|\n/);
    const base=rows.map(()=>''), sourceLines=[];
    function fail(line,msg){throw new L.Diagnostic(line,msg);}
    if(new TextEncoder().encode(source).length>131072) fail(1,'The source limit is 128 KiB of text.');
    rows.forEach((raw,i)=>{
      const ts=tokens(raw,i+1,L);
      if(ts.length) sourceLines.push({line:i+1,raw,ts});
    });
    if(sourceLines.length>1500) fail(sourceLines[1500].line,'A stack can contain up to 1500 instructions.');
    if(sourceLines[0]?.ts[0].v!=='stack') fail(1,'Start with STACK followed by a name.');
    let line, raw, ts, pos, n=0, depth=0, terms=0;
    const next=()=>{({line,raw,ts}=sourceLines[n++]); pos=terms=0;};
    const error=msg=>fail(line,msg);
    const peek=()=>ts[pos]?.v;
    const take=()=>ts[pos++]?.v??error('Missing argument.');
    const eat=v=>peek()===v?(pos++,true):false;
    function need(v){if(!eat(v)) error('Expected '+v.toUpperCase()+'.');}
    function done(){if(peek())error('Unexpected argument '+peek()+'.');}
    function id(){
      const v=take();
      if(!/^[a-z][a-z0-9_]{0,31}$/.test(v)) error('Expected a name of 1–32 letters, digits or underscores.');
      return v;
    }
    function variable(){
      const v=id();
      if(['yes','no','field','not'].includes(v))error('Reserved variable name '+v+'.');
      return v;
    }
    function str(){
      const s=take();
      if(!s.startsWith('"')) error('Expected quoted text.');
      const v=JSON.parse(s);
      if(/[^\x20-\x7e]/.test(v))error('Use printable ASCII for the bitmap font.');
      return v;
    }
    function num(min=0,max=2147483647){
      const v=take();
      if(!/^\d+$/.test(v)||+v<min||+v>max) error('Expected an integer from '+min+' to '+max+'.');
      return +v;
    }
    function args(read){
      need('(');
      const list=[];
      if(!eat(')')){
        do {list.push(read());} while(eat(','));
        need(')');
      }
      return list;
    }
    function expr(min=1){
      if(++terms>128)error('Split the expression into smaller parts.');
      let a;
      if(eat('(')){a=expr(); need(')');}
      else if(peek()==='-'||peek()==='not') {
        const op=take();
        if(op==='-'&&eat('2147483648')) a={value:-2147483648};
        else a={op,arg:expr(op==='not'?3:7)};
      }
      else if(eat('yes')) a={value:true};
      else if(eat('no')) a={value:false};
      else if(eat('field')) a={field:id()};
      else if(peek()?.startsWith('"')) a={value:str()};
      else if(/^\d/.test(peek())) a={value:num()};
      else {
        const name=id();
        a=peek()==='('?{fn:name,args:args(expr)}:{name};
      }
      while(Object.hasOwn(prec,peek())&&prec[peek()]>=min){
        const op=take();
        a={op,left:a,right:expr(prec[op]+1)};
      }
      return a;
    }
    function declaration(){
      const name=variable();
      need('=');
      return {name,expr:expr(),line};
    }
    function block(kind,at,loop=0,inElse=false){
      if(++depth>48)error('Too many nested blocks.');
      const body=[];
      while(n<sourceLines.length){
        next();
        const op=take(), d={op,line};
        if(op==='end'){
          // Bare END also accepts the short form used in the card study.
          if(peek())need(kind);
          done(); depth--;return body;
        }
        if(op==='else'&&kind==='if'){
          if(inElse)error('Duplicate ELSE.');
          done();depth--;
          body.otherwise=block('if',line,loop,true);
          return body;
        }
        if(op==='if'){
          d.expr=expr();need('then');done();
          d.body=block('if',line,loop);d.other=d.body.otherwise||[];
          delete d.body.otherwise;
        }else if(op==='repeat'){
          if(eat('with')){d.index=variable();need('=');d.from=expr();need('to');d.to=expr();}
          else {d.count=expr();need('times');}
          done();d.body=block('repeat',line,loop+1);
        }else if(op==='next'||op==='exit'){
          need('repeat');if(!loop)error('Use '+op.toUpperCase()+' REPEAT inside a loop.');
        }else if(op==='local') Object.assign(d,declaration());
        else if(op==='put'){
          d.expr=expr();need('into');
          if(['field','button'].includes(peek()))d.kind=take();
          d.name=d.kind?id():variable();
        }else if(op==='call'){d.name=id();d.args=args(expr);}
        else if(op==='return')d.expr=expr();
        else if(['hide','show','enable','disable','move'].includes(op)){
          d.kind=objectKinds.includes(peek())?take():(eat('layer'),'layer');
          if(d.kind==='layer'&&!['hide','show'].includes(op))error('Specify a FIELD, BUTTON or HOTSPOT.');
          d.name=id();
          if(op==='move'){need('to');d.x=expr();eat(',');d.y=expr();}
        }else if(op==='go'){need('to');d.target=id();}
        else if(op==='open'){d.target=id();if(!L.destinations.includes(d.target))error('Unknown host action '+d.target+'.');}
        else if(op==='wait')d.ms=expr();
        else if(op==='fade'){
          d.direction=take();if(!['in','out'].includes(d.direction))error('Expected IN or OUT.');
          d.ms=expr();d.steps=expr();
        }else if(op==='visual'){
          try{d.visual=L.legacy('STACK a\nCARD a\n'+raw+'\nCLOSE').cards[0].next.visual;}
          catch(e){error(e.message.replace(/^Line \d+ · /,''));}
          d.visual.line=line;pos=ts.length;
        }else if(primitives.includes(op)){
          d.coords=Array.from({length:op==='clear'?0:op==='text'?3:4},()=>expr());
          d.color=take();if(!L.colors.includes(d.color))error('Unknown color '+d.color+'.');
          d.args=[];while(peek())d.args.push(expr());
          if(op==='text'?d.args.length!==1:op==='box'?d.args.length>1:op==='plot'?d.args.length<2:d.args.length)error('Wrong number of arguments for '+op+'.');
        }else if(op!=='close')error('Unknown script instruction '+op+'.');
        done();body.push(d);
      }
      fail(at,'Missing END '+kind.toUpperCase()+'.');
    }

    const globals=[],routines=[],handlers=[],cards=[],backgrounds=[];
    let card,bg,layer=false;
    const keep=()=>{base[line-1]=raw;pos=ts.length;};
    function unique(list,item,label){
      if(list.some(d=>d.name===item.name))fail(item.line,'Duplicate '+label+' '+item.name+'.');
      list.push(item);
    }
    while(n<sourceLines.length){
      next();const op=take(),owner=bg||card;
      if(layer){keep();if(op==='end')layer=false;}
      else if(op==='layer'&&!owner){keep();layer=true;}
      else if(op==='background'&&!owner&&!cards.length){
        bg={name:id(),line,objects:[]};
        unique(backgrounds,bg,'background');
        base[line-1]='LAYER '+bg.name;
      }else if(op==='card'&&!bg){
        if(card)card.endLine=line;
        card={name:id(),line,objects:[],values:[],vars:[],handlers:[],use:eat('use')?id():null};
        base[line-1]='CARD '+card.name;
        cards.push(card);
      }else if(op==='end'&&owner){
        if(peek())need(bg?'background':'card');
        if(bg){base[line-1]='END';bg=null;}
        else{card.endLine=line;card=null;}
      }else if(op==='global'&&!owner)unique(globals,declaration(),'global');
      else if(op==='cardvar'&&card)unique(card.vars,declaration(),'card variable');
      else if(['command','function'].includes(op)&&!owner){
        const r={name:id(),line,kind:op,params:args(variable)};
        if(new Set(r.params).size!==r.params.length)error('Duplicate parameter.');
        done();r.body=block(op,line);unique(routines,r,'routine');
      }else if(op==='on'&&!bg){
        const event=take();
        if(!(card?['enter','leave','click']:['start','close']).includes(event))
          error('Unknown or misplaced event '+event+'.');
        const name=event==='click'?id():event;
        const h={event,name,line};done();
        h.body=block(event,line);h.endLine=line;
        const list=card?card.handlers:handlers;
        if(list.some(x=>x.event===event&&x.name===name))fail(h.line,'Duplicate handler '+event+' '+name+'.');
        list.push(h);
      }else if(op==='set'&&card){
        unique(card.values,{line,name:id(),text:str()},'field value');
      }else if(owner&&objectKinds.includes(op)){
        const named=op!=='button'||!/^\d/.test(peek());
        const obj={kind:op,line,name:named?id():null,x:num(),y:num(),w:num(1),h:num(1)};
        if(op==='field'){
          obj.scale=peek()?num(1,4):1;
          obj.color=peek()?L.colors.indexOf(take()):2;
          if(obj.color<0||obj.h<7*obj.scale||obj.w<5*obj.scale)error('Invalid field color or size.');
          obj.text='';
        }else{
          if(op==='button'){
            obj.text=str();
            if(!obj.text||obj.text.length*6+4>obj.w||obj.h<11||obj.w<10)error('Invalid button size for "'+obj.text+'".');
          }
          if(peek()){
            obj.actionStart=ts[pos].start;
            const type=take(),a={type,line};
            if(type==='go'){need('to');a.target=id();}
            else if(type==='open'){a.target=id();if(!L.destinations.includes(a.target))error('Unknown host action.');}
            else if(type!=='close')error('Expected GO TO, OPEN or CLOSE.');
            obj.actionEnd=ts[pos-1].end;obj.action=a;
          }else if(!named)error('Anonymous buttons need an action.');
          if(card&&op==='button'){
            const start=ts[named?2:1].start;
            base[line-1]='BUTTON '+raw.slice(start,ts[pos-1].end)+(obj.action?'':' CLOSE');
          }
        }
        owner.objects.push(obj);
      }else if(bg&&!primitives.includes(op))error('Invalid background instruction '+op+'.');
      else if(!owner&&!['stack','size','palette'].includes(op))error('Expected a stack declaration or CARD.');
      else keep();
      done();
    }
    if(bg)fail(bg.line,'Missing END BACKGROUND.');
    if(card)card.endLine=rows.length+1;
    const s=L.legacy(base.join('\n'));
    s.version=2;s.warnings=[];
    Object.assign(s,{globals,routines,handlers,backgrounds});
    const cardNames=new Set(cards.map(c=>c.name));
    for(const [i,c] of s.cards.entries()){
      const meta=cards[i],bg=backgrounds.find(b=>b.name===meta.use);
      if(meta.use&&!bg)fail(c.line,'Unknown background '+meta.use+'.');
      if(bg)c.ops.unshift({op:'show',layer:bg.name,line:bg.line,at:0});
      const objects=[...(bg?.objects||[]),...meta.objects].map(o=>({...o,at:0}));
      for(const obj of objects){
        const b=c.buttons.find(b=>b.line===obj.line);
        if(b){obj.at=b.at;if(obj.action)obj.action=b.action;else if(b.action.visual)fail(b.line,'Put VISUAL in the click handler.');}
        if(obj.name&&objects.some(o=>o!==obj&&o.name===obj.name))fail(obj.line,'Duplicate object '+obj.name+' on '+c.name+'.');
        if(obj.x+obj.w>s.width||obj.y+obj.h>s.height)fail(obj.line,'Object exceeds the card bounds.');
        if(obj.action?.type==='go'&&!cardNames.has(obj.action.target))fail(obj.line,'Unknown card '+obj.action.target+'.');
      }
      for(const v of meta.values){
        const o=objects.find(o=>o.name===v.name&&o.kind==='field');
        if(!o)fail(v.line,'Unknown field '+v.name+' on '+c.name+'.');
        o.text=v.text;o.valueLine=v.line;
        wrap(o,L);
      }
      for(const h of meta.handlers.filter(h=>h.event==='click')){
        const o=objects.find(o=>o.name===h.name);
        if(!o)fail(h.line,'Unknown click target '+h.name+' on '+c.name+'.');
        if(o.action)fail(h.line,'Choose an inline action or a click handler for '+o.name+'.');
      }
      const controls=objects.filter(o=>o.kind!=='field'||meta.handlers.some(h=>h.event==='click'&&h.name===o.name));
      if(controls.length>16||objects.length>64)fail(c.line,'Limit each card to 16 controls and 64 objects.');
      if(controls.length&&c.next)fail(c.line,'Use either controls or an automatic exit.');
      for(const [j,b] of controls.entries()){
        if(controls.slice(0,j).some(o=>b.x<o.x+o.w&&o.x<b.x+b.w&&b.y<o.y+o.h&&o.y<b.y+b.h))
          fail(b.line,'Overlapping controls on '+c.name+'.');
      }
      Object.assign(c,meta,{objects});
      c.buttons=objects.filter(o=>o.kind==='button');
    }
    validate(s,L,fail);
    return s;
  }

  function validate(s,L,fail){
    const globals=s.globals.map(d=>d.name);
    function check(ctx,body,names,kind){
      const scopes=new Set(names);
      for(const d of body){
        const bad=msg=>fail(d.line,(ctx?ctx.name+' · ':'')+msg);
        function object(name,kind){
          if(kind==='layer'){
            if(!s.layers.some(o=>o.name===name))bad('Unknown layer '+name+'.');
          }else if(!(ctx?[ctx]:s.cards).some(c=>c.objects.some(o=>o.name===name&&o.kind===kind)))bad('Unknown '+kind+' '+name+'.');
        }
        function routine(type,name,args){
          const r=s.routines.find(r=>r.name===name&&r.kind===type);
          if(!r)bad('Unknown '+type+' '+name+'.');
          if(r.params.length!==args.length)bad(name+' expects '+r.params.length+' arguments.');
          args.forEach(expression);
        }
        function expression(a){
          if(!a)return;
          if(a.name&&!scopes.has(a.name))bad('Unknown variable '+a.name+'.');
          if(a.field)object(a.field,'field');
          if(a.fn)routine('function',a.fn,a.args);
          expression(a.arg);expression(a.left);expression(a.right);
        }
        if(kind==='function'&&(!['if','repeat','exit','next','local','return','put'].includes(d.op)||
          (d.op==='put'&&(d.kind||globals.includes(d.name)))))bad('Functions can only change local values.');
        if(d.op==='return'&&kind!=='function')bad('RETURN belongs in a function.');
        if(d.op==='go'&&!s.cards.some(c=>c.name===d.target))bad('Unknown card '+d.target+'.');
        if(d.op==='call')routine('command',d.name,d.args);
        if(d.kind)object(d.name,d.kind);
        if(d.op==='put'&&!d.kind&&!scopes.has(d.name))bad('Unknown variable '+d.name+'.');
        for(const a of [d.expr,d.x,d.y,d.ms,d.steps,d.count,d.from,d.to,...(d.coords||[]),...(d.args||[])])expression(a);
        if(d.op==='local'){
          if(scopes.has(d.name))bad('Duplicate local '+d.name+'.');
          scopes.add(d.name);
        }
        if(d.index&&scopes.has(d.index))bad('Loop variable already declared.');
        if(d.body)check(ctx,d.body,d.index?[...scopes,d.index]:scopes,kind);
        if(d.other)check(ctx,d.other,scopes,kind);
      }
    }
    const returns=body=>body.some(d=>d.op==='return'||(d.op==='if'&&returns(d.body)&&returns(d.other)));
    check(null,s.globals.map(d=>({...d,op:'local'})),[],'init');
    for(const r of s.routines){
      if(r.params.some(p=>globals.includes(p)))fail(r.line,'Parameter shadows a global.');
      if(r.kind==='function'&&!returns(r.body))fail(r.line,'Function '+r.name+' must RETURN on every path.');
      check(null,r.body,[...globals,...r.params],r.kind);
    }
    for(const h of s.handlers)check(null,h.body,globals,h.event);
    for(const c of s.cards){
      check(c,c.vars.map(d=>({...d,op:'local'})),globals,'init');
      for(const h of c.handlers)check(c,h.body,[...globals,...c.vars.map(v=>v.name)],h.event);
    }
  }
  return {extended,compile,tokens,wrap};
})();
if(typeof module!=='undefined')module.exports=Program;
