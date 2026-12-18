'use strict';
// One generator per interaction. Only the driver owns the clock. Neither
// rendering a frame nor inspecting a variable advances a script.
const Runtime = ((L,R)=>{
  const clone=v=>JSON.parse(JSON.stringify(v));
  const display=v=>typeof v==='boolean'?(v?'YES':'NO'):String(v);
  const key=o=>o.name||'@'+o.line;

  function lines(o){
    return (typeof module==='undefined'?Program:require('./program')).wrap(o,L);
  }

  // Materialize ordinary raster commands, leaving clickable hit areas separate.
  function view(card){
    const ops=card.ops.slice(), buttons=[];
    for(const o of card.objects){
      if(o.hidden)continue;
      if(o.kind==='field')ops.push(...lines(o));
      const clickable=o.action||card.handlers.some(h=>h.event==='click'&&h.name===o.name);
      if(o.disabled||!clickable){
        if(o.kind==='button')ops.push({...o,op:'disabled'});
      }else buttons.push({...o,key:key(o),invisible:o.kind!=='button'});
    }
    return {...card,ops,buttons};
  }
  function create(stack){
    if(stack.version===1)stack={...stack,handlers:[],globals:[],routines:[],cards:stack.cards.map(c=>({
      ...c,handlers:[],vars:[],objects:c.buttons.map(b=>({...b,kind:'button'}))}))};
    let state,task,pending,sourceLine,frames,budget,steps,trace,queued;
    const current=()=>state.card;
    const cardFor=name=>stack.cards.find(c=>c.name===name);
    const log=(event,line=sourceLine)=>{
      if(trace.length>=500)trace.shift();
      trace.push({at:state.time,card:current().name,line,event});
    };
    function fail(msg,line=sourceLine){
      throw new L.Diagnostic(line,[current().name,...frames.slice(-8).map(f=>f.name),msg].join(' · '));
    }
    function step(line){
      sourceLine=line;
      if(++budget>10000)fail('More than 10000 instructions without a wait.');
      if(++steps>100000)fail('Interaction exceeds 100000 instructions.');
    }
    function integer(v){
      if(!Number.isInteger(v))fail('Expected an integer.');
      if(v< -2147483648||v>2147483647)fail('Integer overflow.');
      return v;
    }
    function bool(v){if(typeof v!=='boolean')fail('Expected YES or NO.');return v;}
    function variable(name,env){
      const scope=env.find(t=>Object.hasOwn(t,name));
      if(!scope)fail('Unknown variable '+name+'.');
      return scope;
    }
    function object(name,kind){
      const o=current().objects.find(o=>o.name===name&&o.kind===kind);
      if(!o)fail('Unknown '+kind+' '+name+'.');
      return o;
    }
    function value(a,env){
      const val=b=>value(b,env);
      if(Object.hasOwn(a,'value'))return a.value;
      if(a.name)return variable(a.name,env)[a.name];
      if(a.field)return object(a.field,'field').text;
      if(a.fn){
        const r=stack.routines.find(r=>r.name===a.fn);
        const line=sourceLine;
        const result=invoke(r,a.args.map(val)).next();
        sourceLine=line;
        if(!result.done||result.value?.type!=='return')fail('Missing function result.');
        return result.value.value;
      }
      if(a.arg)return a.op==='not'?!bool(val(a.arg)):integer(-integer(val(a.arg)));
      const l=val(a.left);
      if(a.op==='and')return bool(l)&&bool(val(a.right));
      if(a.op==='or')return bool(l)||bool(val(a.right));
      const r=val(a.right);
      if(a.op==='&'){
        const text=display(l)+display(r);
        if(text.length>4096)fail('Text exceeds 4096 characters.');
        return text;
      }
      if(typeof l!==typeof r)fail('Incompatible operands.');
      if(a.op==='=')return l===r;
      if(a.op==='<>')return l!==r;
      integer(l);integer(r);
      switch(a.op){
        case '<':return l<r;
        case '>':return l>r;
        case '<=':return l<=r;
        case '>=':return l>=r;
        case '+':return integer(l+r);
        case '-':return integer(l-r);
        case '*':return integer(l*r);
        case '/':case 'mod':
          if(!r)fail('Division by zero.');
          return integer(a.op==='mod'?l%r:Math.trunc(l/r));
      }
    }
    function* invoke(r,args=[]){
      if(!r)return;
      if(frames.length>=64)fail('Call depth exceeds 64.');
      const locals=Object.fromEntries((r.params||[]).map((p,i)=>[p,args[i]]));
      const name=r.event==='click'?'click '+r.name:r.event||r.name;
      const scope=[locals];
      if(['enter','leave','click'].includes(r.event))scope.push(state.vars[current().name]);
      scope.push(state.globals);
      frames.push({name,locals});
      log(name,r.line);
      const result=yield* execute(r.body,scope);
      frames.pop();
      return result;
    }
    function draw(d,val){
      const args=d.args.map(val);
      if(d.op==='text')args[0]=JSON.stringify(display(args[0]));
      else args.forEach(integer);
      const command=[d.op,...d.coords.map(c=>integer(val(c))),d.color,...args].join(' ');
      let op;
      try{op=L.legacy('STACK sample\nSIZE '+stack.width+' '+stack.height+'\nCARD c\n'+command).cards[0].ops[0];}
      catch(e){fail(e.message.replace(/^Line \d+ · /,''));}
      append({...op,line:d.line});
    }
    function append(d){
      const c=current();
      if(d.op==='clear')c.ops=[];
      if(d.op==='show'||d.op==='hide')c.ops=c.ops.filter(o=>o.layer!==d.layer);
      if(c.ops.length>=1500)fail('Too many drawing operations. Use CLEAR.');
      c.ops.push({...d,at:c.duration});
    }
    function* execute(body,env){
      const val=a=>value(a,env);
      for(const d of body){
        step(d.line);
        const op=d.op;
        if(op==='local')env[0][d.name]=val(d.expr);
        else if(op==='put'){
          const v=val(d.expr);
          if(!d.kind)variable(d.name,env)[d.name]=v;
          else{
            const o=object(d.name,d.kind),text=display(v);
            if(o.kind==='button'&&(!text||text.length*6+4>o.w))fail('Button label does not fit '+o.name+'.');
            if(o.kind==='field'){
              try{lines({...o,text});}catch{fail('Text overflows field '+o.name+'.');}
            }
            o.text=text;
          }
        }else if(op==='if'){
          const result=yield* execute(bool(val(d.expr))?d.body:d.other,[{},...env]);
          if(result)return result;
        }else if(op==='repeat'){
          const from=d.index?integer(val(d.from)):1,to=integer(val(d.to||d.count));
          if(to-from+1>10000||(!d.index&&to<0))fail('REPEAT allows 0–10000 iterations.');
          for(let i=from;i<=to;i++){
            step(d.line);
            const result=yield* execute(d.body,[d.index?{[d.index]:i}:{},...env]);
            if(result?.type==='exit')break;
            if(result&&result.type!=='next')return result;
          }
        }else if(op==='exit'||op==='next')return {type:op};
        else if(op==='return')return {type:'return',value:val(d.expr)};
        else if(op==='call'){
          const result=yield* invoke(stack.routines.find(r=>r.name===d.name),d.args.map(val));
          if(result)return result;
        }else if(['go','open','close'].includes(op)){
          if(op==='open'&&queued)fail('OPEN cannot use VISUAL.');
          const action={type:op,target:d.target,line:d.line,visual:queued};
          queued=null;return action;
        }else if(op==='visual'){
          if(queued)fail('A VISUAL is already pending.');
          queued=d.visual;
        }else if(op==='wait'||op==='fade'){
          const ms=integer(val(d.ms)),count=d.steps?integer(val(d.steps)):0;
          if(ms<1||ms>60000||d.steps&&(count<1||count>Math.min(ms,16)))fail('Invalid duration or fade steps.');
          const c=current();
          if(c.duration+ms>120000)fail('Card duration exceeds two minutes.');
          if(op==='fade')append({op,line:d.line,direction:d.direction,ms,steps:count});
          const start=c.duration;
          c.duration+=ms;
          log(op+' '+ms);
          yield {ms,start,kind:op};
          state.ms=c.duration;
        }else if(d.kind==='layer')append({op,line:d.line,layer:d.name});
        else if(d.kind){
          const o=object(d.name,d.kind);
          if(op==='move'){
            const x=integer(val(d.x)),y=integer(val(d.y));
            if(x<0||y<0||x+o.w>stack.width||y+o.h>stack.height)fail('Move exceeds card bounds.');
            if(o.kind!=='field'&&current().objects.some(b=>b!==o&&b.kind!=='field'&&!b.hidden&&
              x<b.x+b.w&&b.x<x+o.w&&y<b.y+b.h&&b.y<y+o.h))fail('Move overlaps another control.');
            o.x=x;o.y=y;
          }else if(op==='show'||op==='hide')o.hidden=op==='hide';
          else o.disabled=op==='disable';
        }else draw(d,val);
      }
    }
    function* event(name){
      const list=['start','close'].includes(name)?stack.handlers:current().handlers;
      const result=yield* invoke(list.find(h=>h.event===name));
      if(queued)fail('VISUAL needs GO TO or CLOSE.',queued.line);
      return result;
    }
    function enter(name){
      const c=cardFor(name);
      if(!c)fail('Unknown card '+name+'.');
      state.card=clone(c);state.ms=0;
      if(!Object.hasOwn(state.vars,name)){
        const scope=state.vars[name]={};
        for(const v of c.vars){step(v.line);scope[v.name]=value(v.expr,[scope,state.globals]);}
      }
    }
    function* interact(click){
      let action;
      if(click){
        log('press '+key(click),click.line);
        action=click.action|| (yield* invoke(current().handlers.find(h=>h.event==='click'&&h.name===click.name)));
        if(queued)fail('VISUAL needs GO TO or CLOSE.',queued.line);
      }else action=yield* event('start');
      for(let jumps=0;;jumps++){
        if(jumps>64)fail('Automatic navigation exceeds 64 cards.');
        if(action){
          if(yield* event('leave'))fail('Cannot navigate from ON LEAVE.');
          const from=view(current());
          log(action.type+(action.target?' '+action.target:''),action.line);
          if(action.type==='go')enter(action.target);
          if(action.visual)yield {kind:'visual',ms:action.visual.ms,from,visual:action.visual,to:action.type==='go'?view(current()):null};
          if(action.type!=='go'){
            if(yield* event('close'))fail('Cannot navigate from ON CLOSE.');
            state.action=action;
            return;
          }
        }else if(click)return;
        if(current().duration>state.ms){
          yield {kind:'timeline',ms:current().duration-state.ms,start:state.ms};
          state.ms=current().duration;
        }
        action=(yield* event('enter'))||current().next;
        if(!action)return;
      }
    }
    function advance(ms=0){
      if(!Number.isSafeInteger(ms)||ms<0)fail('Advance requires nonnegative milliseconds.');
      try{
        while(task){
          if(!pending){
            const result=task.next();
            if(result.done){task=null;break;}
            pending={...result.value,elapsed:0};budget=0;
          }
          const delta=Math.min(ms,pending.ms-pending.elapsed);
          state.time+=delta;ms-=delta;pending.elapsed+=delta;
          if(pending.kind!=='visual')state.ms=pending.start+pending.elapsed;
          if(pending.elapsed<pending.ms)break;
          pending=null;
        }
      }catch(e){task=pending=null;throw e;}
      return api;
    }
    function reset(snapshot){
      state=snapshot?clone(snapshot):{time:0,vars:{},globals:{},action:null};
      pending=task=queued=null;trace=[];frames=[];budget=steps=0;sourceLine=1;
    }
    function start(name=stack.cards[0].name){
      reset();
      state.card=clone(cardFor(name)||stack.cards[0]);
      for(const d of stack.globals){step(d.line);state.globals[d.name]=value(d.expr,[state.globals]);}
      enter(name);
      task=interact();
      return advance();
    }
    function click(name){
      if(task||state.action)fail('Controls are inactive.');
      const o=view(current()).buttons.find(o=>o.key===name.toLowerCase());
      if(!o)fail('Unavailable control '+name+'.',current().line);
      settle(state);
      budget=steps=0;task=interact(o);return advance();
    }
    function finish(){
      let yields=0;
      while(pending){
        if(++yields>10000)fail('Too many timed steps.');
        advance(pending.ms-pending.elapsed);
      }
      return api;
    }
    function inspect(){
      const c=current();
      return {card:c.name,time:state.time,ms:state.ms,busy:!!task,globals:state.globals,vars:state.vars,
        locals:frames.map(f=>({...f})),fields:Object.fromEntries(c.objects.filter(o=>o.kind==='field').map(o=>[o.name,o.text])),
        controls:task||state.action?[]:view(c).buttons.map(key),action:state.action,line:sourceLine,trace};
    }
    function picture(){
      if(pending?.kind==='visual')return R.picture(stack,{transition:{...pending,ms:pending.elapsed}});
      return R.render(stack,view(current()),state.ms);
    }
    const api={start,advance,finish,click,inspect,picture,view:()=>view(current()),snapshot:()=>clone(state),
      restore:s=>{reset(s);return api;},get busy(){return !!task;},get pending(){return pending;},
      stop(){task=pending=queued=null;frames=[];}};
    return api;
  }
  // Start each click with the resting picture and a fresh interaction clock.
  function settle(state){
    const c=state.card;
    state.ms=c.duration=0;
    const last=c.ops.filter(o=>o.op==='fade').at(-1);
    c.ops=c.ops.filter(d=>!['fade','wait'].includes(d.op)).map(d=>({...d,at:0}));
    if(last?.direction==='out')c.ops.push({...last,at:-last.ms});
    for(const o of [...c.objects,...(c.lives||[])])o.at=0;
  }
  return {create,view,lines,key,settle};
})(typeof module==='undefined'?Language:require('./language'),typeof module==='undefined'?Raster:require('./raster'));
if(typeof module!=='undefined')module.exports=Runtime;
