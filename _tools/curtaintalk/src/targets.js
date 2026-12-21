'use strict';
// Explore one complete click at a time. Only settled states can accept input.
// Timed edges are ordinary, noninteractive cards for the existing exporters.
const Targets=((L,VM)=>{
  function lower(stack,target){
    if(stack.version===1)return stack;
    const nodes=[],cards=[],known=new Map(),warnings=[];
    let sheets=0,edges=0,work=0;
    const timed=target!=='cwic';
    const warn=(line,message)=>{
      if(!warnings.some(w=>w.message===message))warnings.push({line,message});
    };
    const fail=(line,msg)=>{throw new L.Diagnostic(line,target+' · '+msg);};
    function capture(vm){
      const info=vm.inspect(),c=vm.view(),line=info.line||c.line;
      if(c.lives?.length)fail(c.lives[0].line,'Use a 0.1 LIVE card. A scripted state cannot freeze host values.');
      if(!timed)return;
      if(++sheets>512)fail(line,'More than 512 timed pictures. Shorten this sequence.');
      return vm.picture().pixels;
    }
    function link(vm,line,origin){
      const shots=[];
      let duration=0;
      while(vm.busy){
        if(++work>8192)fail(line,origin+' exceeds the export timing budget.');
        const p=vm.pending;
        if(!timed)warn(line,'Static CWIC uses the final frame. Waits, fades and transitions are omitted.');
        if(!p.elapsed){
          p.points=[p.ms];
          if(p.kind==='visual'||p.kind==='fade'){
            const count=p.visual?.steps||vm.view().ops.filter(d=>d.op==='fade').at(-1).steps;
            p.points=Array.from({length:count},(_,i)=>Math.ceil((i+1)*p.ms/count));
          }else if(p.kind==='timeline'){
            const c=vm.view(),times=new Set([p.ms]);
            for(const d of [...c.ops,...c.buttons]){
              if(d.at>0)times.add(d.at);
              if(d.op==='fade')for(let i=1;i<=d.steps;i++)times.add(d.at+Math.ceil(i*d.ms/d.steps));
            }
            p.points=[...times].sort((a,b)=>a-b);
          }
        }
        if(timed){
          if(p.kind==='visual'&&!p.to)fail(line,origin+' uses a closing transition with transparent pixels. Use a direct CLOSE.');
          shots.push({op:'picture',at:duration,pixels:capture(vm),line});
        }
        const dt=p.points.shift()-p.elapsed;
        vm.advance(dt);duration+=dt;
        if(timed&&duration>120000)fail(line,origin+' exceeds two minutes between stops.');
      }
      const info=vm.inspect();
      if(vm.view().lives?.length)fail(vm.view().lives[0].line,'Scripted LIVE values require host state. Keep this card in a 0.1 stack.');
      let action=info.action?{type:info.action.type,target:info.action.target,line}:null;
      if(!action){
        const snapshot=vm.snapshot(),c=snapshot.card;
        snapshot.time=0;
        VM.settle(snapshot);
        if(c.ops.some(d=>d.op==='fade'))fail(line,origin+' ends on a fade out. Add a fade in or a destination.');
        for(const k of Object.keys(snapshot.vars))if(!Object.keys(snapshot.vars[k]).length&&k!==c.name)delete snapshot.vars[k];
        const signature=JSON.stringify(snapshot,(_,v)=>v&&typeof v==='object'&&!Array.isArray(v)?
          Object.fromEntries(Object.entries(v).sort(([a],[b])=>a<b?-1:a>b?1:0)):v);
        let node=known.get(signature);
        if(!node){
          if(nodes.length>=32)fail(line,origin+' reaches more than 32 interactive states. Bound counters or split the stack.');
          const view=VM.view(c),name='s'+nodes.length+'_'+c.name.slice(0,26);
          const card={name,line:c.line,duration:0,ops:view.ops,buttons:view.buttons,next:null};
          for(const b of card.buttons)if(b.invisible)fail(b.line,c.name+' · '+b.name+' needs an invisible hit area. Use a visible button for export.');
          node={snapshot,card};
          known.set(signature,node);nodes.push(node);cards.push(card);
        }
        action={type:'go',target:node.card.name,line};
      }
      if(shots.length||(!cards.length&&action.type!=='go')){
        const name='cue_'+edges++;
        if(action.type==='open'&&shots.length)warn(line,'Timed OPEN waits for Continue in CWIC.');
        cards.push({name,line,duration,ops:shots,buttons:[],next:action});
        action={type:'go',target:name,line};
      }
      return action;
    }
    const start=link(VM.create(stack).start(),stack.cards[0].line,'Start');
    for(const {snapshot,card} of nodes){
      for(const b of card.buttons){
        const vm=VM.create(stack).restore(snapshot).click(b.key);
        b.action=link(vm,b.line,snapshot.card.name+' · '+b.key);
      }
    }
    const entry=cards.findIndex(c=>c.name===start.target);
    cards.unshift(...cards.splice(entry,1));
    return {...stack,version:1,cards,warnings,stateCount:nodes.length};
  }
  return {lower};
})(typeof module==='undefined'?Language:require('./language'),
  typeof module==='undefined'?Runtime:require('./runtime'));
if(typeof module!=='undefined')module.exports=Targets;
