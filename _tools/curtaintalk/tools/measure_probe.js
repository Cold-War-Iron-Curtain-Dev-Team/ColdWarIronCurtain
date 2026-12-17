#!/usr/bin/env node
'use strict';
// Reads a screen recording of one probe window (see make_probe.js) and reports what the
// engine did, frame by frame. The recording must cover exactly the probe window, so a
// pixel in the video is a pixel of the window. Needs ffmpeg and ffprobe on the path.
//
//   node tools/measure_probe.js <probe.json> <w1..w7|w10> <recording> [--png <frame> <file>] [--fps 60] [--only <part of a strip's name>]
const fs = require('node:fs');
const {spawn, spawnSync} = require('node:child_process');
const R = require('../src/raster');
const B = require('../src/binary');

const [layoutFile,which,video,...rest] = process.argv.slice(2);
if (!video) { console.error('Usage: node tools/measure_probe.js <probe.json> <window> <recording> [--png <frame> <file>]'); process.exit(1); }
const option = name => { const i=rest.indexOf(name); return i<0?null:rest.slice(i+1); };
const fps = +(option('--fps')?.[0] ?? 60);
const wanted = option('--png');
const layout = JSON.parse(fs.readFileSync(layoutFile,'utf8')).windows[which];
if (!layout) { console.error('No window '+which+' in '+layoutFile); process.exit(1); }

const size = spawnSync('ffprobe',['-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',video],{encoding:'utf8'});
const [width,height] = size.stdout.trim().split(',').map(Number);
if (!width) { console.error('Cannot read '+video+': '+size.stderr); process.exit(1); }

const near = (c,r,g,b,tol=48) => Math.abs(c[0]-r)<=tol && Math.abs(c[1]-g)<=tol && Math.abs(c[2]-b)<=tol;
const name = c => near(c,255,0,255)?'magenta':near(c,255,0,0)?'red':near(c,0,255,0)?'green':near(c,0,0,255)?'blue':
  near(c,255,255,0)?'yellow':near(c,255,255,255)?'white':near(c,128,128,128)?'grey':near(c,40,40,40,14)?'ground':near(c,0,0,0,14)?'black':c.join(',');
const ms = frames => Math.round(frames*1000/fps);

// Per-frame observations, kept small: the frames themselves are not stored.
const seen = [];
function look(frame,index) {
  const at = (x,y) => { const i=(y*width+x)*3; return [frame[i],frame[i+1],frame[i+2]]; };
  const o = {up: near(at(8,8),255,0,255)};
  const count = s => {                       // the number a counting strip shows, or null
    if (!near(at(s.x+7,s.y+7),255,0,255)) return null;
    let n=0;
    for (let bit=0;bit<8;bit++) if (near(at(s.x+17+bit*10,s.y+7),255,255,255)) n|=1<<bit;
    return n;
  };
  if (layout.strips) o.strips = layout.strips.map(s=>({n:count(s),hole:name(at(s.x+102,s.y+7))}));
  if (layout.switches) o.switches = layout.switches.map(s=>name(at(s.x+24,s.y+24)));
  if (layout.tiles) o.tiles = layout.tiles.map(t=>at(t.x+16,t.y+16)[0]);
  if (layout.points) o.points = layout.points.map(q=>name(at(q.x,q.y)));
  if (layout.order) {
    o.order = name(at(layout.order.x,layout.order.y));
    o.children = layout.children.map(c=>name(at(c.x,c.y)));
    o.keys = layout.keys.map(k=>({cover:name(at(k.x+4,k.y+4)),count:count({x:k.counter.x,y:k.counter.y})}));
  }
  if (layout.reference && index===grab) {
    const ref = layout.reference;
    o.scale = layout.scaled.map(s=>{
      let differ=0, worst=0;
      for (let y=0;y<ref.h;y++) for (let x=0;x<ref.w;x++) {
        const a=at(ref.x+x,ref.y+y), b=at(s.x+x,s.y+y), d=Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]),Math.abs(a[2]-b[2]));
        if (d>8) differ++;
        worst=Math.max(worst,d);
      }
      return {name:s.name,differ,of:ref.w*ref.h,worst};
    });
  }
  if (layout.lines && index===grab) {
    // Where did each line of type land? Slide the expected glyphs over the frame and
    // keep the offset with the fewest wrong pixels (lit where the frame is not ground).
    o.lines = layout.lines.map(line=>{
      const plain = line.text.replace(/§[A-Z!]/g,'').replace(/\[[^\]]*\]/g,'');
      const unit = 2*line.size, s = R.surface(plain.length*6,8);
      s.text(0,0,1,1,plain);
      let best = null;
      for (let dy=-8;dy<=12;dy++) for (let dx=-8;dx<=12;dx++) {
        let wrong=0, lit=0;
        for (let y=0;y<7;y++) for (let x=0;x<plain.length*6;x++) {
          const px=line.x+dx+x*unit+(unit>>1), py=line.y+dy+y*unit+(unit>>1);
          if (px<0||py<0||px>=width||py>=height) { wrong++; continue; }
          const on = !near(at(px,py),40,40,40,20);
          if (s.pixels[y*s.width+x]) lit++;
          if (on !== !!s.pixels[y*s.width+x]) wrong++;
        }
        if (!best || wrong<best.wrong) best={dx,dy,wrong,lit};
      }
      const below = !near(at(line.x+2,line.y+line.size*16+6),40,40,40,20) ? 'ink below the first line' : 'one line';
      return {name:line.name,...best,below,colours:[0,1,2,3,4,5,6,7].map(k=>name(at(line.x+best.dx+k*6*unit*2+unit+(unit>>1),line.y+best.dy+unit+(unit>>1))))};
    });
  }
  return o;
}

let grab = -1;                                // the frame to inspect closely: one second after the window shows
const frameBytes = width*height*3;
const decode = spawn('ffmpeg',['-v','error','-i',video,'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],{stdio:['ignore','pipe','inherit']});
let pending = Buffer.alloc(0), index = 0, shownAt = -1, kept = null;
decode.stdout.on('data',chunk=>{
  pending = pending.length ? Buffer.concat([pending,chunk]) : chunk;
  while (pending.length>=frameBytes) {
    const frame = pending.subarray(0,frameBytes);
    pending = pending.subarray(frameBytes);
    const up = frame[(8*width+8)*3]>200 && frame[(8*width+8)*3+1]<60 && frame[(8*width+8)*3+2]>200;
    if (up && shownAt<0) { shownAt=index; grab=index+fps; }
    seen.push(look(frame,index));
    if (wanted && index===(+wanted[0]<0?grab:+wanted[0])) kept=Buffer.from(frame);
    index++;
  }
});
decode.on('close',()=>{
  const out = [];
  out.push(video+': '+index+' frames of '+width+' x '+height+' at '+fps+' a second');
  if (shownAt<0) { console.log(out.join('\n')+'\nThe window never showed (no magenta signature at 8,8).'); return; }
  out.push('window shows at frame '+shownAt+' ('+ms(shownAt)+' ms into the recording); times below count from there');
  const hidden = seen.slice(shownAt).filter(o=>!o.up).length;
  if (hidden) out.push('WARNING: signature missing in '+hidden+' later frames (window hidden or covered)');
  const runs = values => {                    // [value, first frame, frames]
    const list=[];
    values.forEach((v,i)=>{ const last=list.at(-1); if (last && last[0]===v) last[2]++; else list.push([v,i,1]); });
    return list;
  };
  const live = seen.slice(shownAt);
  const only = option('--only')?.[0];
  if (layout.strips) layout.strips.forEach((s,k)=>{
    if (only && !s.name.includes(only)) return;
    const r = runs(live.map(o=>o.strips[k].n));
    out.push('', s.name+' ('+s.frames+' frames at '+s.fps+' a second'+(s.width?', strip '+s.width+' px wide':'')+')');
    out.push('  hole shows: '+[...new Set(live.map(o=>o.strips[k].hole))].join(' / '));
    if (layout.toggles || layout.story) {
      // A story of the strip: each stretch of counting as "from..to", each hold, each absence.
      const story=[];
      for (const x of r) {
        const last=story.at(-1);
        if (last && x[0]!==null && last.to!==null && x[0]===last.to+1) { last.to=x[0]; last.reached=x[1]; last.end=x[1]+x[2]; }
        else story.push({from:x[0],to:x[0],start:x[1],reached:x[1],end:x[1]+x[2]});
      }
      // "a..b @start-reached" is the counting; "+n" is how long the last number then stayed.
      out.push('  '+story.map(p=>p.from===null?'none @'+ms(p.start)+'-'+ms(p.end):p.from===p.to?'holds '+p.from+' @'+ms(p.start)+'-'+ms(p.end)
        :p.from+'..'+p.to+' @'+ms(p.start)+'-'+ms(p.reached)+(p.end-p.reached>fps/4?' +'+ms(p.end-p.reached):'')).join(' | '));
    } else if (r.length>24) {
      const numbers=r.filter(x=>x[0]!==null);
      const spans=numbers.slice(1,-1).map(x=>x[2]);
      out.push('  '+numbers.length+' runs, numbers '+Math.min(...numbers.map(x=>x[0]))+' to '+Math.max(...numbers.map(x=>x[0]))+
        ', run length '+Math.min(...spans)+' to '+Math.max(...spans)+' video frames (expected '+(fps/s.fps).toFixed(1)+')');
      out.push('  first: '+r.slice(0,6).map(x=>x[0]+'@'+ms(x[1])).join(' ')+'   last: '+r.slice(-3).map(x=>x[0]+'@'+ms(x[1])+' for '+ms(x[2])+' ms').join(' '));
    } else out.push('  '+r.map(x=>(x[0]===null?'none':x[0])+'@'+ms(x[1])+'ms').join(' ')+'   (last held '+ms(r.at(-1)[2])+' ms)');
  });
  if (layout.switches) layout.switches.forEach((s,k)=>{
    const turn = live.findIndex(o=>o.switches[k]==='green');
    const clock = turn<0?null:live[turn].strips?.[0].n;
    out.push('switch at '+s.fps+' fps: expected '+s.expectMs.toFixed(0)+' ms, '+(turn<0?'never turned green (colours: '+[...new Set(live.map(o=>o.switches[k]))].join('/')+')'
      :'turned at '+ms(turn)+' ms (recording clock), game counter read '+clock+' = '+(clock*100)+' to '+(clock*100+100)+' ms'));
  });
  if (layout.tiles) {
    const split = live.filter(o=>new Set(o.tiles).size>1);
    out.push('', layout.tiles.length+' tiles: '+split.length+' of '+live.length+' frames show tiles on different animation frames');
    if (split.length) out.push('  example: '+split[0].tiles.join(' '));
    const levels = runs(live.map(o=>o.tiles[0]));
    if (layout.story) {
      // Each fresh run of the tiles: when the first level came back, and how long the run took to its last level.
      const starts = levels.filter((x,i)=>x[0]===8 && (i===0 || levels[i-1][0]!==8));
      out.push('  runs from the first level begin at: '+starts.map(x=>ms(x[1])+' ms').join(', '));
      out.push('  levels: '+levels.slice(0,80).map(x=>x[0]+'@'+ms(x[1])).join(' '));
    } else out.push('  levels seen: '+levels.slice(0,20).map(x=>x[0]+'x'+x[2]).join(' '));
  }
  if (layout.points) layout.points.forEach((q,k)=>out.push('', 'point "'+q.name+'": '+runs(live.map(o=>o.points[k])).map(x=>x[0]+'@'+ms(x[1])).join(' ')));
  if (layout.order) {
    out.push('', 'declared red, green, blue; on top at the overlap: '+[...new Set(live.map(o=>o.order))].join(' / '));
    layout.children.forEach((c,k)=>out.push('  '+c.candidates.join(' against ')+': '+[...new Set(live.map(o=>o.children[k]))].join(' / ')));
    layout.keys.forEach((key,k)=>out.push('  key "'+key.label+'": cover '+runs(live.map(o=>o.keys[k].cover)).map(x=>x[0]+'@'+ms(x[1])).join(' ')+
      '; counter '+runs(live.map(o=>o.keys[k].count)).map(x=>(x[0]===null?'none':x[0])+'@'+ms(x[1])).join(' ')));
  }
  const close = seen[grab];
  if (close?.scale) for (const s of close.scale) out.push('scale = 2, '+s.name+': '+s.differ+' of '+s.of+' pixels differ from the doubled texture (largest difference '+s.worst+')');
  if (close?.lines) for (const l of close.lines) out.push('text "'+l.name+'": offset '+l.dx+','+l.dy+'; '+l.wrong+' wrong of '+l.lit+' lit glyph pixels; '+l.below+'; first cells: '+l.colours.join(' '));
  console.log(out.join('\n'));
  if (wanted && kept) {
    const rgba = new Uint8ClampedArray(width*height*4);
    for (let i=0;i<width*height;i++) { rgba[i*4]=kept[i*3]; rgba[i*4+1]=kept[i*3+1]; rgba[i*4+2]=kept[i*3+2]; rgba[i*4+3]=255; }
    fs.writeFileSync(wanted[1],B.png({width,height},null,1,rgba,true));
    console.log('wrote '+wanted[1]);
  }
});
