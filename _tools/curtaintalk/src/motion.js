'use strict';
// Plays a stack in a host that has no script timers.
//
// What the host can do on a clock is one thing: a strip of frames starts when its window
// is shown, steps at one fixed rate and rests on its last frame (measured in HOI4 1.20.1,
// see CWIC_TESTING.md). A frame can be a hole. So a picture cannot be made to appear at a
// chosen moment, but it can be made to vanish at one: two frames, the picture and a hole,
// at a rate of one frame per that many milliseconds.
//
// Every way into a stopping card is therefore compiled into a pile: all its pictures lie
// there from the start, the earliest on top, and each vanishes when its time is over and
// uncovers the next. The last picture stays, with the real buttons on it. Fades are a
// tiled strip of ink patterns above their card. A visual effect is the old card cut into
// the parts that leave at each step.
//
// `sample` plays a pile offline. The tests hold it to Raster's own pictures, pixel for
// pixel, at every moment something changes.
const Motion = ((L,R,B,E) => {
  const CLEAR=R.CLEAR, WIDEST=16384;              // the host's widest texture, in its pixels
  const gcd=(a,b)=>{ while (b) [a,b]=[b,a%b]; return a; };

  // A block is a rectangle of pixels placed on the card: {x,y,w,h,pixels}.
  const whole=s=>({x:0,y:0,w:s.width,h:s.height,pixels:s.pixels});
  function take(block,r) {
    const pixels=new Uint8Array(r.w*r.h);
    for (let y=0;y<r.h;y++) {
      const from=(r.y-block.y+y)*block.w+r.x-block.x;
      pixels.set(block.pixels.subarray(from,from+r.w),y*r.w);
    }
    return {...r,pixels};
  }
  function box(block,keep) {                      // the smallest rectangle around the pixels to keep
    let x0=block.w,y0=block.h,x1=-1,y1=-1;
    for (let y=0,i=0;y<block.h;y++) for (let x=0;x<block.w;x++,i++) if (keep(i)) {
      if (x<x0) x0=x; if (x>x1) x1=x; if (y<y0) y0=y; if (y>y1) y1=y;
    }
    return x1<0?null:{x:block.x+x0,y:block.y+y0,w:x1-x0+1,h:y1-y0+1};
  }
  const solid=block=>box(block,i=>block.pixels[i]!==CLEAR);
  const differing=(a,b)=>box(whole(a),i=>a.pixels[i]!==b.pixels[i]);
  function around(a,b) {
    if (!a) return b;
    const x=Math.min(a.x,b.x), y=Math.min(a.y,b.y);
    return {x,y,w:Math.max(a.x+a.w,b.x+b.w)-x,h:Math.max(a.y+a.h,b.y+b.h)-y};
  }
  function punch(block,r) {                       // a hole where the rectangle meets the block
    for (let y=Math.max(r.y,block.y);y<Math.min(r.y+r.h,block.y+block.h);y++)
      for (let x=Math.max(r.x,block.x);x<Math.min(r.x+r.w,block.x+block.w);x++)
        block.pixels[(y-block.y)*block.w+x-block.x]=CLEAR;
  }
  // A film shows frame n from n units on and rests on the last. A missing frame is a hole.
  const film=(block,frames,unit)=>({kind:'film',x:block.x,y:block.y,w:block.w,h:block.h,frames,unit});
  // One more sprite is worth it when it saves this many card pixels of texture.
  const WORTH=8192;
  // A block as bars. Rows that hold the same stretches of picture make a band, and each
  // stretch of a band is a bar: a ring is four, two doors are two, a set of slats one
  // each. Nothing if the picture is spread about in more pieces than that is good for.
  function bars(block) {
    const {w,h,pixels}=block, out=[];
    let open=[], sign='';
    for (let y=0;y<=h;y++) {
      const runs=[];
      if (y<h) for (let x=0;x<w;) {
        if (pixels[y*w+x]===CLEAR) { x++; continue; }
        const from=x;
        while (x<w && pixels[y*w+x]!==CLEAR) x++;
        runs.push(from+'-'+x);
      }
      const now=y<h?runs.join():null;
      if (now===sign) continue;
      for (const b of open) out.push(take(block,{x:block.x+b.x,y:block.y+b.y,w:b.w,h:y-b.y}));
      if (out.length+runs.length>64) return null;
      open=runs.map(r=>r.split('-').map(Number)).map(([from,to])=>({x:from,w:to-from,y}));
      sign=now;
    }
    return out;
  }
  // A block that is there until a moment, cut close, and into bars where they leave
  // enough empty texture out to be worth their number.
  function until(block,moment) {
    const r=solid(block);
    if (!r || moment<=0) return [];
    const cut=take(block,r), parts=bars(cut);
    const fewer=parts && parts.reduce((n,p)=>n+p.w*p.h+WORTH,0)<cut.w*cut.h+WORTH;
    return (fewer?parts:[cut]).map(p=>film(p,[p.pixels,null],moment));
  }

  // The unfaded pictures of a card and the card times they begin at.
  function pictures(stack,card,stays) {
    const times=new Set([0]);
    for (const d of card.ops) if (d.op!=='wait' && d.op!=='fade') times.add(d.at);
    for (const b of [...card.buttons,...(card.lives||[])]) times.add(b.at);
    const shots=[];
    for (const at of [...times].sort((a,b)=>a-b)) {
      if (!stays && at>=card.duration) continue;  // the card is over before this is seen
      // A live value is the host's to draw and is in no picture. The moment it comes is
      // kept even if nothing else changes then, so that something uncovers it.
      const s=R.render(stack,card,at,{noFade:true,noLive:true});
      if (!shots.length || differing(shots.at(-1).s,s) || card.lives?.some(v=>v.at===at)) shots.push({at,s});
    }
    return shots;
  }
  // The ink a card's fades lay over it, as one strip from the start of the route. The
  // strip's unit is the largest that every change falls on. `end` is when the card goes;
  // none if it stays.
  function fade(card,offset,end) {
    const marks=new Map([[0,0]]);
    for (const d of card.ops) if (d.op==='fade') for (let i=0;i<=d.steps;i++) {
      const amount=Math.round(16*i/d.steps);
      marks.set(d.at+Math.ceil(i*d.ms/d.steps),d.direction==='in'?16-amount:amount);
    }
    const list=[...marks].sort((a,b)=>a[0]-b[0]);
    if (list.every(([,ink])=>!ink)) return null;
    const moments=list.map(([at])=>offset+at).concat(end===null?[]:[end]).filter(Boolean);
    const unit=moments.reduce(gcd,0), count=unit?Math.max(...moments)/unit+1:1;
    if (count>256) throw new Error('Card '+card.name+': its fades need '+count+' frames of '+unit+
      ' ms. The game takes up to 256. Use times that share a larger unit, such as multiples of 50 ms.');
    const frames=Array.from({length:count},(_,i)=>{
      const t=i*(unit||1);
      if (end!==null && t>=end) return 0;
      let ink=0;
      for (const [at,value] of list) if (offset+at<=Math.max(t,offset)) ink=value;
      return ink;
    });
    return {kind:'mask',frames,unit:unit||1,tile:count<=128?64:32};
  }
  // A visual effect that starts at a moment: the old card as it stood, in the parts that
  // leave at each step. What lies under the pile shows through as they go.
  function leave(stack,{from,visual},at) {
    const old=R.render(stack,from,from.duration,{noLive:true}), map=R.stages(visual,old.width,old.height);
    const unit=visual.ms/visual.steps, parts=[];
    for (let k=1;k<=visual.steps;k++) {
      const pixels=new Uint8Array(map.length).fill(CLEAR);
      for (let i=0;i<map.length;i++) if (map[i]===k) pixels[i]=old.pixels[i];
      parts.push(...until({...whole(old),pixels},at+k*unit));
    }
    // At the very start one strip does the same, the old card a step emptier per frame.
    // It is the better choice when the parts are spread all over the card.
    const strip=(visual.steps+1)*old.width*old.height+WORTH;
    if (!at && parts.reduce((n,p)=>n+2*p.w*p.h+WORTH,0)>strip && (visual.steps+1)*old.width*2<=WIDEST) {
      const frames=Array.from({length:visual.steps},(_,k)=>R.transition(old,null,visual,k).pixels);
      return [film(whole(old),[...frames,null],unit)];
    }
    return parts;
  }
  // One route's pile, bottom first.
  function build(stack,path,padFilms) {
    const top=[], last=path.cards.at(-1);
    let stop=null;
    for (const entry of path.then?[]:path.cards) {
      const {card,offset}=entry, end=offset+card.duration;
      // The last card stays unless the panel closes after it.
      const stays=entry===last && !path.tail && card.next?.type!=='close';
      if (entry.lead) top.push(...leave(stack,entry.lead,entry.begins));
      const mask=fade(card,offset,stays?null:end);
      if (mask) top.push(mask);
      const shots=pictures(stack,card,stays);
      shots.forEach(({at,s},i)=>{
        const next=shots[i+1];
        if (!next) {
          if (!stays) top.push(...until(whole(s),end));
          return;
        }
        // Only what differs from the next picture needs to be here. A button that comes
        // with the next picture is covered whole, so it cannot be pressed before it shows.
        let r=differing(s,next.s);
        const lives=card.lives||[];
        for (const b of [...card.buttons,...lives]) if (b.at===next.at) r=around(r,b);
        if (padFilms) {
          // Keep a column shared with the next image at a moving edge.
          // Even card coordinates also land on whole pixels at 125% scale.
          const x=Math.max(0,Math.floor((r.x-1)/2)*2);
          const right=Math.min(s.width,Math.ceil((r.x+r.w+1)/2)*2);
          r={...r,x,w:right-x};
        }
        const block=take(whole(s),r);
        // A button already in the picture is the real one underneath: leave it in sight.
        // So is a live value, and the card beneath it must already be as it will stay.
        if (stays) for (const b of card.buttons) if (b.at<=at) punch(block,b);
        for (const v of lives) if (v.at<=at) {
          if (box(take(whole(s),v),i=>take(whole(s),v).pixels[i]!==take(whole(next.s),v).pixels[i]))
            throw new Error('Card '+card.name+': the picture changes under a live value after it shows (line '+v.line+'). Put the LIVE line after the last change there.');
          punch(block,v);
        }
        top.push(...until(block,offset+next.at));
      });
      if (stays) {
        stop=card;
        top.push({kind:'buttons',buttons:card.buttons},...(card.lives?[{kind:'live',lives:card.lives}]:[]),
          {kind:'still',...whole(R.render(stack,card,card.duration,{backgroundOnly:true,noFade:true}))});
      }
    }
    if (path.tail) top.push(...leave(stack,path.tail,path.tail.offset));
    return {layers:top.reverse(),stop};
  }

  // Every route of a stack: the start, and what each button of a stopping card leads to.
  function compile(stack,{readyEntry=false,padFilms=false}={}) {
    if(stack.version===2)stack=require('./targets').lower(stack,'motion');
    const routes=[], known=new Map();
    const sign=v=>v.effect.replace(/ /g,'_')+'_'+v.ms+'_'+v.steps;
    function add(key,path) {
      if (!known.has(key)) {
        const route={name:'r'+routes.length,key,path,duration:path.duration};
        known.set(key,route);
        routes.push(route);
      }
      return known.get(key);
    }
    function enter(action,from) {                 // the route an action starts, if it starts one
      if (action.type==='go') return add('go '+action.target+(action.visual?' from '+from.name+' '+sign(action.visual):''),
        L.route(stack,action.target,action.visual?{from,visual:action.visual}:null));
      if (action.type==='close' && action.visual) return add('close '+from.name+' '+sign(action.visual),L.exit(stack,from,action));
      return null;
    }
    add('go '+stack.cards[0].name,L.route(stack));
    for (let i=0;i<routes.length;i++) {           // the list grows as buttons are followed
      const route=routes[i];
      Object.assign(route,build(stack,route.path,padFilms));
      route.links=route.stop?route.stop.buttons.map(b=>enter(b.action,route.stop)?.name??null):[];
    }
    // Reopen the first interactive card immediately, with the same links and
    // controls as the timed route. This adds a route, never a new VM state.
    if (readyEntry) {
      const first=routes[0];
      if (!first.stop) throw Error('A ready entry requires an interactive first stop.');
      const ready=add('ready',L.route(stack,first.stop.name));
      Object.assign(ready,build(stack,ready.path,padFilms));
      ready.links=first.links.slice();
    }
    return {width:stack.width,height:stack.height,routes};
  }

  // The pile at a moment, as the host would draw it. Nothing is a hole.
  function sample(stack,route,t) {
    const s=R.surface(stack.width,stack.height);
    s.pixels.fill(CLEAR);
    const put=(layer,pixels)=>{
      for (let y=0,i=0;y<layer.h;y++) for (let x=0;x<layer.w;x++,i++)
        if (pixels[i]!==CLEAR) s.pixels[(layer.y+y)*s.width+layer.x+x]=pixels[i];
    };
    for (const layer of route.layers) {
      const frame=layer.frames?.[Math.min(layer.frames.length-1,Math.floor(t/layer.unit))];
      if (layer.kind==='still') put(layer,layer.pixels);
      else if (layer.kind==='buttons') for (const b of layer.buttons) s.button(b);
      else if (layer.kind==='live') for (const v of layer.lives) s.live(v);
      else if (layer.kind==='film' && frame) put(layer,frame);
      else if (layer.kind==='mask' && frame) s.box(0,0,s.width,s.height,0,frame);
    }
    return s;
  }
  // What the editor shows at the same moment. A panel that has closed shows nothing.
  function truth(stack,path,t) {
    const state=L.locate(path,t), exit=path.then||path.cards.at(-1).card.next;
    if (state.done && !state.transition && exit?.type==='close') {
      const s=R.surface(stack.width,stack.height);
      s.pixels.fill(CLEAR);
      return s;
    }
    // A closing effect takes the card as the press found it, less its live values.
    return R.picture(stack,state,path.then?{noLive:true}:{});
  }
  // Every moment a route's picture can change.
  function cues(path) {
    const times=new Set([0,path.duration]);
    const steps=({visual},at)=>{ for (let k=0;k<=visual.steps;k++) times.add(at+k*visual.ms/visual.steps); };
    for (const entry of path.cards) {
      if (entry.lead) steps(entry.lead,entry.begins);
      if (entry.offset>=0) for (const at of E.times(entry.card)) times.add(entry.offset+at);
    }
    if (path.tail) steps(path.tail,path.tail.offset);
    return [...times].filter(t=>t>=0 && t<=path.duration).sort((a,b)=>a-b);
  }

  // A host's series as the package's script lays it out in a LIVE PLOT of `count` cells
  // and `h` rows: the last `count` values, the lowest on the bottom row and the highest
  // on the top row. A value of zero or less is a gap. Follows the script step for step,
  // with the game's five decimals.
  function plot(values,count,h) {
    const shown=values.slice(Math.max(0,values.length-count)), good=shown.filter(v=>v>0);
    const lo=Math.min(...good), span=Math.max(...good)-lo;
    let last=null;
    return Array.from({length:count},(_,j)=>{
      const v=shown[j];
      if (!(v>0)) return null;
      const level=span>0?h-1-Math.round(Math.floor((v-lo)*(h-1)*1e5/span)/1e5):Math.floor((h-1)/2);
      const from=last??level;
      last=level;
      return {level,top:Math.min(from,level),run:Math.abs(from-level)+1};
    });
  }

  // The package for CWIC. `mount` places the windows: {x,y} on the screen, or with
  // `parent` inside another scripted GUI, where there is no footer and no Close button.
  // Every sprite is loaded with the game, so that no strip waits for its texture at the
  // first show; `lazy` leaves the textures to the first draw. Measured in HOI4 1.20.1 the
  // two play alike and start-up takes as long (see CWIC_TESTING.md).
  function cwic(stack,source,mount={}) {
    if(stack.version===2)stack=require('./targets').lower(stack,'motion');
    const {x=5,y=78,parent=null,lazy=false,host=E.profile}=mount, footer=!parent;
    const program=compile(stack,mount), W=stack.width, H=stack.height, palette=L.palettes[stack.palette];
    const id='ctm_'+stack.name, root='Cold War Iron Curtain/', art='gfx/interface/curtaintalk/'+stack.name+'_motion/';
    const files={}, gui=['guiTypes = {'], gfx=['spriteTypes = {'], script=['scripted_gui = {'], choices=[], used=new Set();
    const report={stack:stack.name,width:W,height:H,origin:{x,y},routes:[]};
    const fonts=new Map(), loc=new Map(), refreshed=new Map(), bound=new Map();
    let megapixels=0, sprites=0, serial=0;
    // Frames side by side, doubled: one card pixel is two screen pixels.
    function texture(name,w,h,frames) {
      // At fractional UI scales the left edge of a transparent final frame
      // can sample the preceding frame. Leave a clear column on the right
      // of each frame without moving the artwork or changing its timing.
      const stride=w+(mount.padFilms && frames.at(-1)===null ? 2 : 0);
      const s=R.surface(stride*frames.length,h);
      s.pixels.fill(CLEAR);
      frames.forEach((pixels,n)=>{ if (pixels) for (let row=0;row<h;row++) s.pixels.set(pixels.subarray(row*w,row*w+w),row*s.width+n*stride); });
      if (s.width*2>WIDEST) throw new Error('A strip of '+frames.length+' frames is '+s.width*2+' pixels wide. The game takes '+WIDEST+'.');
      const rgba=R.rgba(s,palette,2);
      if (stride>w) {
        // Linear filtering blends RGB before alpha. Extend the edge colour
        // one texel into the gutter, keeping its alpha zero.
        for (let row=0;row<h*2;row++) for (let i=0;i<frames.length;i++) {
          const at=(row*s.width*2+(i*stride+w)*2)*4;
          rgba.copyWithin(at,at-4,at-1);
        }
      }
      files[root+art+name+'.png']=B.png(s,palette,2,rgba,true);
      megapixels+=s.width*s.height*4/1e6;
      return art+name+'.png';
    }
    // One texture and one definition for the same frames, however many places show them:
    // the card a visitor keeps coming back to is in the package once.
    const made=new Map();
    const alike=(a,b)=>a.length===b.length && a.every((f,i)=>f===b[i] || (!!f && !!b[i] && f.length===b[i].length && f.every((v,j)=>v===b[i][j])));
    function sprite(letter,w,h,frames,type,lines,names=['']) {
      let sum=2166136261;
      for (const f of frames) {
        sum=Math.imul(sum^(f?1:2),16777619);
        if (f) for (const v of f) sum=Math.imul(sum^v,16777619);
      }
      const key=[letter,w,h,type,lines.join(';'),sum>>>0].join(' '), known=made.get(key)||[];
      made.set(key,known);
      let hit=known.find(k=>alike(k.frames,frames));
      if (!hit) {
        hit={name:id+'_'+letter+serial++,frames};
        known.push(hit);
        const file=texture(hit.name,w,h,frames);
        for (const v of names) gfx.push('  '+type+' = {','    name = "GFX_'+hit.name+v+'"','    texturefile = "'+file+'"',...lines.map(l=>'    '+l),
          ...(lazy?[]:['    legacy_lazy_load = no']),'  }');
        sprites+=names.length;
      }
      return hit.name;
    }
    const still=(w,h,pixels,lines=[])=>sprite('s',w,h,[pixels],'spriteType',lines);
    // A strip is defined twice. Naming the other definition starts it again at frame 0,
    // which is the only way the host replays one. A rate is rounded so that a picture
    // goes a hair early and ink a hair late: where both are due together, the picture
    // changes under the ink.
    function strip(w,h,frames,unit,ink) {
      const rate=1e9/unit;
      return sprite(ink?'m':'f',w,h,frames,'frameAnimatedSpriteType',['noOfFrames = '+frames.length,
        'animation_rate_fps = '+((ink?Math.floor(rate):Math.ceil(rate))/1e6).toFixed(6),
        'looping = no','play_on_show = yes','pause_on_loop = 0.0',...(ink?[]:['transparencecheck = yes'])],['a','b']);
    }
    // Which of the two definitions a route's strips show: the other one at every start.
    const chosen=new Set();
    function choice(name,route) {
      const key=name+'_'+route;
      if (!chosen.has(key)) choices.push('defined_text = {','  name = '+key,'  text = {','    trigger = { check_variable = { '+id+'_turn_'+route+' = 1 } }',
        '    localization_key = GFX_'+name+'b','  }','  text = {','    localization_key = GFX_'+name+'a','  }','}');
      chosen.add(key);
      return key;
    }
    const flag=route=>id+'_'+route, show=route=>id+'_show_'+route, stop=id+'_stop', start=id+'_start';
    // A mounted application may record a durable host bookmark on route entry.
    // Binding sees named controls before rendering loses their source identities.
    const enter=mount.bindRoutes?.(program.routes) ?? {};
    const effects=[stop+' = {',...program.routes.map(r=>'  clr_country_flag = '+flag(r.name)),'}','',
      start+' = {','  '+show('r0')+' = yes','}'];
    // Live values. The host draws them: text in the card's own type, cut as a game font,
    // and a series as bars that a script moves. Their names are the card's, so every
    // route that stops there shows the same ones.
    const mark=(card,n)=>id+'_c'+stack.cards.indexOf(card)+'v'+n;
    function font(scale) {
      const name=id+'_font'+scale;
      if (!fonts.has(name)) {
        const f=R.font(scale,name);
        files[root+'gfx/fonts/'+name+'.fnt']=f.fnt;
        files[root+'gfx/fonts/'+name+'.dds']=B.dds(f.width,f.height,f.data);
        fonts.set(name,['  bitmapfont = {','    name = "'+name+'"','    path = "gfx/fonts/'+name+'"','    color = 0xffffffff','    textcolors = {',
          ...palette.map((c,i)=>'      '+'IMPA'[i]+' = { '+c.slice(1).match(/../g).map(h=>parseInt(h,16)).join(' ')+' }'),'    }','  }']);
      }
      return name;
    }
    function binding(v) {
      const from=v.kind==='text'?host.sources?.[v.source]:host.series?.[v.series];
      if (!from) throw new Error('This host has no '+(v.kind==='text'?'text "'+v.source:'series "'+v.series)+'" (line '+v.line+').');
      bound.set(v.kind==='text'?v.source:v.series,v.kind==='text'?from.text.replace(/%/g,id):from.array);
      return from;
    }
    // The levels of one plot, from the host's array into the bars' variables. Whole
    // numbers throughout: card rows first, screen pixels inside the window at the end.
    function plotting(card,v,n,array) {
      const p=mark(card,n), rows=v.h-1, top=v.y*2;
      effects.push('',p+'_cell = {','  set_temp_variable = { ctm_y = -1 }','  set_temp_variable = { ctm_t = 0 }','  set_temp_variable = { ctm_run = 1 }',
        '  if = {','    limit = { check_variable = { ctm_at < ctm_n } }','    if = {','      limit = { check_variable = { '+array+'^ctm_at > 0 } }',
        '      set_temp_variable = { ctm_y = '+Math.floor(rows/2)+' }',
        '      if = {','        limit = { check_variable = { ctm_span > 0 } }','        set_temp_variable = { ctm_y = '+array+'^ctm_at }',
        '        subtract_from_temp_variable = { ctm_y = ctm_lo }','        multiply_temp_variable = { ctm_y = '+rows+' }',
        '        divide_temp_variable = { ctm_y = ctm_span }','        round_temp_variable = ctm_y',
        '        multiply_temp_variable = { ctm_y = -1 }','        add_to_temp_variable = { ctm_y = '+rows+' }','      }',
        '      if = {','        limit = { check_variable = { ctm_last < 0 } }','        set_temp_variable = { ctm_last = ctm_y }','      }',
        '      set_temp_variable = { ctm_t = ctm_last }',
        '      if = {','        limit = { check_variable = { ctm_y < ctm_last } }','        set_temp_variable = { ctm_t = ctm_y }','      }',
        '      set_temp_variable = { ctm_run = ctm_last }','      subtract_from_temp_variable = { ctm_run = ctm_y }',
        '      if = {','        limit = { check_variable = { ctm_run < 0 } }','        multiply_temp_variable = { ctm_run = -1 }','      }',
        '      add_to_temp_variable = { ctm_run = 1 }','      set_temp_variable = { ctm_last = ctm_y }',
        '      multiply_temp_variable = { ctm_y = 2 }','      add_to_temp_variable = { ctm_y = '+top+' }',
        '      multiply_temp_variable = { ctm_t = 2 }','      add_to_temp_variable = { ctm_t = '+top+' }','    }','  }',
        '  add_to_temp_variable = { ctm_at = 1 }','}',
        '',p+'_plot = {','  set_temp_variable = { ctm_n = '+array+'^num }','  set_temp_variable = { ctm_at = ctm_n }',
        '  subtract_from_temp_variable = { ctm_at = '+v.values.length+' }',
        '  if = {','    limit = { check_variable = { ctm_at < 0 } }','    set_temp_variable = { ctm_at = 0 }','  }',
        '  set_temp_variable = { ctm_lo = 0 }','  set_temp_variable = { ctm_hi = 0 }','  set_temp_variable = { ctm_any = 0 }',
        '  for_loop_effect = {','    start = ctm_at','    end = ctm_n','    value = ctm_k',
        '    if = {','      limit = { check_variable = { '+array+'^ctm_k > 0 } }',
        '      if = {','        limit = { OR = { check_variable = { ctm_any = 0 } check_variable = { '+array+'^ctm_k < ctm_lo } } }',
        '        set_temp_variable = { ctm_lo = '+array+'^ctm_k }','      }',
        '      if = {','        limit = { OR = { check_variable = { ctm_any = 0 } check_variable = { '+array+'^ctm_k > ctm_hi } } }',
        '        set_temp_variable = { ctm_hi = '+array+'^ctm_k }','      }','      set_temp_variable = { ctm_any = 1 }','    }','  }',
        '  set_temp_variable = { ctm_span = ctm_hi }','  subtract_from_temp_variable = { ctm_span = ctm_lo }','  set_temp_variable = { ctm_last = -1 }',
        ...v.values.flatMap((_,j)=>['  '+p+'_cell = yes','  set_variable = { '+p+'_y'+j+' = ctm_y }','  set_variable = { '+p+'_t'+j+' = ctm_t }',
          '  set_variable = { '+p+'_n'+j+' = ctm_run }']),'}');
      return p+'_plot';
    }
    // One effect per card brings its live values up to date. A route runs it as it
    // shows the card; the host may run it again whenever its figures change.
    function refresh(card) {
      if (!refreshed.has(card)) {
        const name=id+'_refresh_'+card.name, first=new Set(), plots=[];
        card.lives.forEach((v,n)=>{
          const from=binding(v);
          for (const l of from.prepare||[]) first.add('  '+l.replace(/%/g,id));
          if (v.kind==='plot') plots.push('  '+plotting(card,v,n,from.array)+' = yes');
        });
        effects.push('',name+' = {',...first,...plots,'}');
        refreshed.set(card,name);
      }
      return refreshed.get(card);
    }
    const bar=R.surface(W,20);
    bar.box(0,0,W,20,1);
    for (const route of program.routes) {
      const name=flag(route.name), turn=id+'_turn_'+route.name, body=[], images=[], clicks=[], triggers=[];
      const icon=(element,sprite,px,py,extra=[])=>body.push('    iconType = {','      name = "'+element+'"',
        '      position = { x = '+px*2+' y = '+py*2+' }','      spriteType = "GFX_'+sprite+'"',...extra.map(e=>'      '+e),'    }');
      function moving(element,sprite,px,py,extra) {  // an icon whose strip starts again with the route
        icon(element,sprite+'a',px,py,extra);
        images.push('      '+element+' = { image = "['+choice(sprite,route.name)+']" }');
      }
      function button(element,b) {
        const tile=R.surface(b.w,b.h), a=b.action;
        tile.button({...b,x:0,y:0});
        body.push('    buttonType = {','      name = "'+element+'"','      position = { x = '+b.x*2+' y = '+b.y*2+' }',
          '      spriteType = "GFX_'+still(b.w,b.h,tile.pixels,['effectFile = "gfx/FX/buttonstate.lua"'])+'"','      clicksound = click_default','    }');
        clicks.push('      '+element+'_click = {','        '+(b.route?show(b.route):stop)+' = yes');
        if (a.type==='open') {
          used.add(a.target);
          triggers.push('      '+element+'_click_enabled = { '+E.profile.enabled+' = yes has_global_flag = '+E.profile.ready+' }');
          for (const effect of E.effectsFor(a.target)) clicks.push('        '+effect+' = yes');
        }
        clicks.push('      }');
      }
      const count={films:0,tiles:0};
      route.layers.forEach((layer,n)=>{
        const element='l'+n;
        if (layer.kind==='still') icon(element,still(layer.w,layer.h,layer.pixels),layer.x,layer.y);
        else if (layer.kind==='buttons') layer.buttons.forEach((b,i)=>button('b'+i,{...b,route:route.links[i]}));
        else if (layer.kind==='live') layer.lives.forEach((v,i)=>{
          const from=binding(v), p=mark(route.stop,i);
          if (v.kind==='text') {
            // Glyphs land where the box is put (measured), and a box no wider than its
            // text wraps it, so the box has a spare cell.
            loc.set(p,' '+p+':0 "§'+'IMPA'[v.color]+from.text.replace(/%/g,id)+'§!"');
            body.push('    instantTextboxType = {','      name = "v'+i+'"','      position = { x = '+v.x*2+' y = '+v.y*2+' }',
              '      font = "'+font(v.scale)+'"','      text = "'+p+'"','      maxWidth = '+(v.chars+1)*12*v.scale,'      maxHeight = '+(16*v.scale+4),
              '      format = left','      alwaystransparent = yes','    }');
            return;
          }
          // A level is a bar one cell wide, a riser a column one pixel wide whose frame
          // is its length. A script gives each its place; a gap in the series hides both.
          const cell=v.w/v.values.length, dash=still(cell,1,new Uint8Array(cell).fill(v.color));
          const riser=sprite('p',1,v.h,Array.from({length:v.h},(_,j)=>new Uint8Array(v.h).fill(CLEAR).fill(v.color,0,j+1)),'spriteType',['noOfFrames = '+v.h]);
          v.values.forEach((_,j)=>{
            icon('v'+i+'d'+j,dash,v.x+j*cell,v.y,['alwaystransparent = yes']);
            icon('v'+i+'r'+j,riser,v.x+j*cell,v.y,['frame = 1','alwaystransparent = yes']);
            images.push('      v'+i+'d'+j+' = { y = '+p+'_y'+j+' }','      v'+i+'r'+j+' = { y = '+p+'_t'+j+' frame = '+p+'_n'+j+' }');
            for (const part of 'dr') triggers.push('      v'+i+part+j+'_visible = { check_variable = { '+p+'_y'+j+' > -1 } }');
          });
        });
        else if (layer.kind==='film') {
          moving(element,strip(layer.w,layer.h,layer.frames,layer.unit,false),layer.x,layer.y);
          count.films++;
        } else {
          // Ink patterns repeat every four pixels, so one small tile covers the card.
          // The tiles at the right and bottom edges are cut to fit.
          const size=layer.tile;
          for (let ty=0;ty<H;ty+=size) for (let tx=0;tx<W;tx+=size) {
            const w=Math.min(size,W-tx), h=Math.min(size,H-ty);
            const frames=layer.frames.map(ink=>{
              if (!ink) return null;
              const pixels=new Uint8Array(w*h).fill(CLEAR);
              for (let py=0;py<h;py++) for (let px=0;px<w;px++) if (R.bayer[(py&3)*4+(px&3)]<ink) pixels[py*w+px]=0;
              return pixels;
            });
            moving(element+'_'+tx/size+'_'+ty/size,strip(w,h,frames,layer.unit,true),tx,ty,['alwaystransparent = yes']);
            count.tiles++;
          }
        }
      });
      // A panel that stays has a footer to close it. A hand-over to the host needs a
      // press as well: no effect can run on a clock.
      const next=route.path.cards.at(-1).card.next;
      if (route.stop && footer) {
        body.unshift('    iconType = {','      name = "footer"','      position = { x = 0 y = '+H*2+' }','      spriteType = "GFX_'+still(W,20,bar.pixels)+'"','    }');
        if (next?.type==='open') button('continue',{x:2,y:H+2,w:68,h:16,text:'Continue >',action:next});
        button('close',{x:W-48,y:H+2,w:46,h:16,text:'Close',action:{type:'close'}});
      } else if (next?.type==='open') throw new Error('Card '+route.stop.name+' ends in OPEN. Inside another window that needs a button on the card.');
      gui.push('  containerWindowType = {','    name = "'+name+'"','    position = { x = '+x+' y = '+y+' }',
        '    size = { width = '+W*2+' height = '+(H*2+(route.stop && footer?40:0))+' }',...body,'  }');
      script.push('  '+name+' = {','    ai_enabled = { always = no }','    context_type = player_context',
        ...(parent?['    parent_scripted_gui = "'+parent+'"']:[]),'    window_name = "'+name+'"',
        '    visible = { has_country_flag = '+name+' }');
      if (triggers.length) script.push('    triggers = {',...triggers,'    }');
      if (clicks.length) script.push('    effects = {',...clicks,'    }');
      if (images.length) script.push('    properties = {',...images,'    }');
      script.push('  }');
      effects.push('',show(route.name)+' = {','  '+stop+' = yes',...(route.stop?.lives?['  '+refresh(route.stop)+' = yes']:[]),'  set_country_flag = '+name,
        ...(enter[route.name]||[]),
        '  if = {','    limit = { check_variable = { '+turn+' = 1 } }','    set_variable = { '+turn+' = 0 }','  }',
        '  else = {','    set_variable = { '+turn+' = 1 }','  }','}');
      report.routes.push({name:route.name,key:route.key,duration:route.duration,cues:cues(route.path),stays:!!route.stop,
        films:count.films,tiles:count.tiles,...(route.stop?.lives?{live:route.stop.lives.map(v=>({kind:v.kind,x:v.x,y:v.y,w:v.w,h:v.h,at:v.at,from:v.source||v.series}))}:{}),buttons:route.stop?route.stop.buttons.map((b,i)=>({x:b.x,y:b.y,w:b.w,h:b.h,text:b.text,to:route.links[i]})):[]});
    }
    report.sprites=sprites;
    report.megapixels=Math.round(megapixels*10)/10;
    const write=(path,lines)=>{ files[root+path]=lines.join('\r\n')+'\r\n'; };
    write('interface/'+id+'.gui',[...gui,'}']);
    write('interface/'+id+'.gfx',[...(fonts.size?['bitmapfonts = {',...[...fonts.values()].flat(),'}']:[]),...gfx,'}']);
    if (loc.size) files[root+'localisation/english/'+id+'_l_english.yml']='\uFEFFl_english:\r\n'+[...loc.values()].join('\r\n')+'\r\n';
    // A window inside another must be read after it, and the game reads these files by
    // name: a mounted package's file goes to the end.
    write('common/scripted_guis/'+(parent?'zz_':'')+id+'.txt',[...script,'}']);
    write('common/scripted_effects/'+id+'.txt',effects);
    write('common/scripted_localisation/'+id+'.txt',choices);
    const ns=id+'_debug';
    const events=['add_namespace = '+ns];
    for (const [i,action] of [start,stop].entries()) events.push('','country_event = {','  id = '+ns+'.'+(i+1),'  hidden = yes',
      '  is_triggered_only = yes','  immediate = { '+action+' = yes }','}');
    write('events/'+ns+'.txt',events);
    files[stack.name+'.ct']=source;
    files['motion.json']=JSON.stringify(report,null,1)+'\n';
    files['README.txt']=[
      'CurtainTalk   /   '+stack.name+'   /   CWIC motion package',
      '',
      'WAIT, FADE and VISUAL play in the game, in real time, whatever the game speed and while paused.',
      program.routes.length+' ways into a card, '+sprites+' sprite definitions, about '+report.megapixels+' megapixels of texture.',
      '',
      'Use an isolated test checkout. No automatic launcher or on-action is installed.',
      'Copy the contents of Cold War Iron Curtain into the mod of the same name on a disposable branch.',
      'In the game console use event '+ns+'.1 to open and event '+ns+'.2 to close. Remove events/'+ns+'.txt before shipping.',
      'From script: '+start+' = yes and '+stop+' = yes, in a country scope.',
      'A button can be pressed as soon as it shows. A timed OPEN waits for a Continue button.',
      ...(bound.size?['Text and art are baked into the pictures, except the live values: the game draws those.',
        '','Live values, from the host as the card is shown:',...[...bound].map(([k,from])=>'  '+k+' <- '+from),
        'To bring them up to date while a card is open: '+[...refreshed.values()].map(n=>n+' = yes').join(', ')+'.']
        :['Text is baked into the art. This sample has no localization.']),
      ...(used.size?['','Requires '+E.profile.repo+' / '+E.profile.branch+' at '+E.profile.ref+' or compatible.',
        'OPEN requires '+E.profile.enabled+' and global flag '+E.profile.ready+'.',
        ...[...used].map(t=>t+' -> '+E.effectsFor(t).join(' -> '))]:['No stock market effects are required.'])
    ].join('\r\n')+'\r\n';
    return files;
  }
  return {compile,sample,truth,cues,plot,cwic};
})(typeof module === 'undefined' ? Language : require('./language'),
   typeof module === 'undefined' ? Raster : require('./raster'),
   typeof module === 'undefined' ? Binary : require('./binary'),
   typeof module === 'undefined' ? Exporter : require('./export'));
if (typeof module !== 'undefined') module.exports = Motion;
