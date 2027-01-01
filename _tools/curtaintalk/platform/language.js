'use strict';
// Application documents use a closed expression grammar. No host code evaluation.
const Applications=(()=>{
const own=(obj,k)=>Object.hasOwn(obj,k);
const id=/^[a-z][a-z0-9_]*$/i;
const types='button label input editor list map media'.split(' ');
const profiles=['system7','mac8','mac9','win95'];
function read(line){
  const parts=[];const lexer=/\s+|#[^\n]*|"(?:\\.|[^"\\])*"|-?\d+(?:\.\d+)?|[a-zA-Z_][\w.]*|[(),=]/gy;
  let pos=0;
  while(pos<line.length){
    const m=lexer.exec(line);
    if(!m)throw Error('Unexpected character at column '+(pos+1));
    pos=lexer.lastIndex;
    if(!/^[\s#]/.test(m[0]))parts.push({v:m[0],start:m.index,end:pos});
  }
  return parts;
}
function parseExpr(t){
  const word=t.shift();
  if(word===undefined)throw Error('Expected a value');
  if(/^["\d-]/.test(word))return {literal:JSON.parse(word)};
  if(!id.test(word.replaceAll('.','_')))throw Error('Expected a name');
  if(t[0]!=='(')return {name:word};
  t.shift();const args=[];
  if(t[0]!==')')for(;;){
    args.push(parseExpr(t));if(t[0]!==',')break;t.shift();
  }
  if(t.shift()!==')')throw Error('Expected )');
  return {fn:word,args};
}
function compile(source){
  const doc={source,controls:[],handlers:Object.create(null),globals:Object.create(null),imports:[],overrides:[],commands:Object.create(null)};
  let body=null,line=0;
  const blocks=[];
  const fail=msg=>{throw Error('Line '+line+' · '+msg)};
  function name(w){if(!id.test(w||'')||['constructor','prototype','__proto__'].includes(w))fail('Invalid name');return w}
  function num(w){if(!/^-?\d+$/.test(w)||Math.abs(+w)>4096)fail('Expected bounded integer');return +w}
  function str(w){if(!w?.startsWith('"'))fail('Expected quoted text');return JSON.parse(w)}
  for(const raw of source.split(/\r?\n/)){
    line++;
    try{
      const tokens=read(raw),t=tokens.map(x=>x.v);
      if(!t.length)continue;
      const op=t.shift().toUpperCase();
      if(body){
        if(op==='END')body=blocks.pop()||null;
        else if(op==='IF'||op==='FOR'){
          const stmt={op,line,body:[],otherwise:[]};
          if(op==='FOR'){stmt.item=name(t.shift());if(t.shift()?.toUpperCase()!=='IN')fail('Expected IN')}
          stmt.expr=parseExpr(t);
          blocks.push(body);body.push(stmt);body=stmt.body;
        }else if(op==='ELSE'){
          const stmt=blocks.at(-1)?.at(-1);
          if(stmt?.op!=='IF'||stmt.otherwise===body)fail('Unexpected ELSE');
          body=stmt.otherwise;
        }
        else if(op==='PUT'||op==='CALL'||op==='RETURN'){
          const expr=parseExpr(t);let dest;
          if(op==='PUT'){
            if(t.shift()?.toUpperCase()!=='INTO')fail('Expected INTO');
            dest=t.shift();if(!dest||dest.split('.').length>2||!dest.split('.').every(x=>id.test(x)))fail('Invalid destination');
          }
          body.push({line,op,expr,dest});
        }else fail('Expected PUT, CALL, RETURN or END');
      }else if(!doc.id){
        if(!['APPLICATION','MODULE'].includes(op))fail('Expected APPLICATION or MODULE');
        doc.kind=op;doc.id=name(t.shift());doc.line=line;
        if(op==='APPLICATION'){
          doc.title=str(t.shift());doc.width=num(t.shift());doc.height=num(t.shift());
          if(doc.width<100||doc.height<60)fail('Window too small');
        }
      }else if(op==='USE')doc.imports.push(name(t.shift()));
      else if(op==='GLOBAL'){
        const key=name(t.shift());if(t.shift()!=='=')fail('Expected =');
        const value=parseExpr(t);if(!own(value,'literal'))fail('Globals require literals');
        doc.globals[key]=value.literal;
      }else if(types.includes(op.toLowerCase())){
        const key=name(t.shift());if(doc.controls.some(c=>c.id===key))fail('Duplicate control '+key);
        const c={id:key,type:op.toLowerCase(),line,x:num(t.shift()),y:num(t.shift()),width:num(t.shift()),height:num(t.shift()),text:str(t.shift())};
        if(c.width<1||c.height<1)fail('Invalid size');doc.controls.push(c);
      }else if(op==='OVERRIDE'){
        const [profile,key,prop,value]=t.splice(0,4);
        if(!profiles.includes(profile)||!['x','y','width','height','text'].includes(prop))fail('Invalid override');
        doc.overrides.push({profile,key,prop,value:prop==='text'?str(value):num(value),line});
      }else if(op==='ON'||op==='COMMAND'){
        const key=name(t.shift()),table=op==='ON'?doc.handlers:doc.commands;
        if(own(table,key))fail('Duplicate handler');
        body=[];table[key]={line,body,params:t.splice(0).map(name)};
      }else fail('Unknown statement '+op);
      if(t.length)fail('Unexpected '+t[0]);
    }catch(e){if(e.message.startsWith('Line '))throw e;fail(e.message)}
  }
  if(body||!doc.id)fail('Incomplete document');
  for(const o of doc.overrides)if(!doc.controls.some(c=>c.id===o.key))throw Error('Line '+o.line+' · Unknown control '+o.key);
  return doc;
}
function controls(doc,profile){
  const result=doc.controls.map(c=>({...c}));
  for(const o of doc.overrides)if(o.profile===profile)result.find(c=>c.id===o.key)[o.prop]=o.value;
  return result;
}
function edit(doc,key,patch,profile){
  const c=doc.controls.find(c=>c.id===key),rows=doc.source.split('\n');
  for(const [prop,value] of Object.entries(patch)){
    const index=['x','y','width','height','text'].indexOf(prop)+2;
    if(!c||index<2)throw Error('Unknown property');
    const encoded=JSON.stringify(value);
    if(profile){
      const prev=doc.overrides.filter(o=>o.key===key&&o.prop===prop&&o.profile===profile).at(-1);
      const override='OVERRIDE '+profile+' '+key+' '+prop+' '+encoded;
      if(prev)rows[prev.line-1]=override;
      else rows.push(override);
    }else{
      const raw=rows[c.line-1],token=read(raw)[index];
      rows[c.line-1]=raw.slice(0,token.start)+encoded+raw.slice(token.end);
    }
  }
  return compile(rows.join('\n'));
}
function machine(doc,modules,services,context){
  const data={...doc.globals},props=Object.create(null),trace=[],stack=[];
  let task=null,stop=null,budget=0;
  const builtins={
    equal:(a,b)=>a===b,less:(a,b)=>a<b,not:a=>!a,
    list:(...args)=>args,record:(...args)=>{if(args.length%2)throw Error('Expected key/value pairs');const rec={};for(let i=0;i<args.length;i+=2){if(!id.test(args[i]))throw Error('Invalid record key');rec[args[i]]=args[i+1]}return rec},
    get:(o,k)=>{if(o==null||!own(o,k))throw Error('Missing '+k);return o[k]},
    append:(a,v)=>[...a,v],length:a=>a.length,concat:(...a)=>a.join(''),
    add:(a,b)=>Number(a)+Number(b),sub:(a,b)=>a-b,mul:(a,b)=>a*b,div:(a,b)=>{if(!Number(b))throw Error('Division by zero');return a/b}
  };
  function* invoke(unit,key,routine,args){
    if(stack.length>=32)throw Error('Call depth exceeded');
    const local=Object.create(null);
    routine.params.forEach((p,i)=>local[p]=args[i]??'');
    const frame={unit:unit.id,key,local,line:routine.line};stack.push(frame);
    function* evaluate(e){
      if(own(e,'literal'))return e.literal;
      if(e.name){
        const [base,...path]=e.name.split('.');
        let v=own(local,base)?local[base]:own(data,base)?data[base]:own(props,base)?{...services.property(context,base),...props[base]}:services.property(context,base);
        for(const p of path)v=builtins.get(v,p);
        return v;
      }
      const args=[];for(const child of e.args)args.push(yield* evaluate(child));
      const [first,second]=e.fn.split('.');
      if(second&&unit.imports.includes(first)){
        const mod=modules[first],fn=mod?.commands[second];
        if(!fn)throw Error('Missing module command '+e.fn);
        return yield* invoke(mod,second,fn,args);
      }
      if(unit.commands[e.fn])return yield* invoke(unit,e.fn,unit.commands[e.fn],args);
      if(own(builtins,e.fn))return builtins[e.fn](...args);
      if(!own(services,e.fn)||e.fn==='property')throw Error('Unknown command '+e.fn);
      return services[e.fn](context,...args);
    }
    function* execute(statements){
      for(const stmt of statements){
        if(++budget>10000)throw Error('Execution limit');
        frame.line=stmt.line;yield {...frame,depth:stack.length};
        const v=yield* evaluate(stmt.expr);
        if(stmt.op==='RETURN')return {value:v};
        if(stmt.op==='IF'){
          const ret=yield* execute(v?stmt.body:stmt.otherwise);if(ret)return ret;
        }
        if(stmt.op==='FOR'){
          if(!Array.isArray(v)||v.length>10000)throw Error('Expected a bounded list');
          for(const item of v){
            local[stmt.item]=item;
            const ret=yield* execute(stmt.body);if(ret)return ret;
          }
        }
        if(stmt.dest){
          const [a,b]=stmt.dest.split('.');
          if(b){
            if(!doc.controls.some(c=>c.id===a)||!['text','x','y','width','height'].includes(b))throw Error('Unknown property '+stmt.dest);
            (props[a]??=Object.create(null))[b]=v;
          }else if(own(data,a))data[a]=v;
          else local[a]=v;
        }
      }
     }
    try{return (yield* execute(routine.body))?.value}finally{stack.pop()}
  }
  function resume(mode='continue',breaks=new Set()){
    const depth=stack.length;
    while(task){
      let tick;
      try{tick=task.next()}catch(e){task=null;const at=stop;stop=null;throw Error((at?at.unit+':'+at.line+' · ':'')+e.message)}
      if(tick.done){task=null;stop=null;break}
      stop=tick.value;
      if(mode==='into'||(mode==='over'&&stop.depth<=depth)||(mode==='out'&&stop.depth<depth)||breaks.has(stop.unit+':'+stop.line))break;
    }
    return stop;
  }
  function send(key,args=[],breaks=new Set()){
    if(task)throw Error('Resume the paused event first');
    const fn=doc.handlers[key];if(!fn)return;
    trace.push(key);if(trace.length>64)trace.shift();budget=0;
    task=invoke(doc,key,fn,args);
    return resume('continue',breaks);
  }
  return {send,resume,data,props,trace,stack,get paused(){return stop}};
}
return {compile,controls,edit,machine,profiles};
})();
if(typeof module!=='undefined')module.exports=Applications;
