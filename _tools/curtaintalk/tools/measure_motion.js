#!/usr/bin/env node
'use strict';
// Holds a screen recording of a motion package playing in the game against the simulator
// (src/motion.js). Every recorded frame must be one of the pictures the route passes
// through, whole and not a mixture, and the pictures must come at their times.
// The recording must start at the card's top left, one card pixel to two video pixels.
// It may stop short of the card's bottom: the rows it has are compared. Needs ffmpeg and
// ffprobe on the path.
//
//   node tools/measure_motion.js <stack.ct> <route> <recording> [--fps 60] [--sheet <file.png>] [--frames] [--buttons]
//        [--live source=text]... [--series name=v1,v2,...]...
//
// <route> is a route's name (r3) or its key in quotes ("go iris from home iris_open_480_16").
// --sheet writes the first video frame of every picture side by side, at card size.
// --buttons compares the stopping card's buttons as well (keep the pointer off them).
// --live and --series say what the game should be showing in the card's live values: the
// text a source prints, the numbers a series holds. A live value not named is left out
// of the comparison.
const fs = require('node:fs');
const {spawn, spawnSync} = require('node:child_process');
const L = require('../src/language');
const R = require('../src/raster');
const B = require('../src/binary');
const M = require('../src/motion');

const [source,which,video,...rest] = process.argv.slice(2);
if (!video) { console.error('Usage: node tools/measure_motion.js <stack.ct> <route> <recording> [--fps 60] [--sheet <file.png>] [--frames]'); process.exit(1); }
const option = name => { const i=rest.indexOf(name); return i<0?null:rest[i+1]; };
const fps = +(option('--fps') ?? 60), sheet = option('--sheet');
const stack = L.compile(fs.readFileSync(source,'utf8'));
const told = name => rest.flatMap((a,i)=>a===name?[rest[i+1]]:[]).map(s=>[s.slice(0,s.indexOf('=')),s.slice(s.indexOf('=')+1)]);
const texts = new Map(told('--live')), runs = new Map(told('--series'));
const unknown = [];
for (const card of stack.cards) for (const v of card.lives||[]) {
  if (v.kind==='text' && texts.has(v.source)) v.text = texts.get(v.source);
  else if (v.kind==='plot' && runs.has(v.series)) v.cells = M.plot(runs.get(v.series).split(',').map(Number),v.values.length,v.h);
  else unknown.push(v);
}
const program = M.compile(stack);
const route = program.routes.find(r=>r.name===which || r.key===which);
if (!route) { console.error('No route '+which+'. Routes: '+program.routes.map(r=>r.name+' "'+r.key+'"').join(', ')); process.exit(1); }
const W = stack.width, H = stack.height;
const size = spawnSync('ffprobe',['-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',video],{encoding:'utf8'});
const [width,height] = size.stdout.trim().split(',').map(Number);
if (!width) { console.error('Cannot read '+video+': '+size.stderr); process.exit(1); }
if (width<W*2 || height<64) { console.error('The recording is '+width+' x '+height+'; the card is '+W*2+' x '+H*2+'.'); process.exit(1); }
const ROWS = Math.min(H,height>>1);              // card rows the recording shows

// The pictures of the route, each from its cue to the next. A hovered button is drawn
// lighter by the game, so the stopping card's buttons are left out of the comparison,
// and so is every hole: what shows there is the game behind the panel.
const colors = L.palettes[stack.palette].map(c=>c.slice(1).match(/../g).map(h=>parseInt(h,16)));
const skip = new Uint8Array(W*H);
skip.fill(1,ROWS*W);
if (!rest.includes('--buttons')) for (const b of route.stop?.buttons||[]) for (let y=b.y;y<b.y+b.h;y++) skip.fill(1,y*W+b.x,y*W+b.x+b.w);
for (const v of unknown) for (let y=v.y;y<v.y+v.h;y++) skip.fill(1,y*W+v.x,y*W+v.x+v.w);
const states = [];
let unseen = 0;                                  // cues that change nothing the recording can show
for (const at of M.cues(route.path)) {
  const pixels = M.sample(stack,route,at).pixels, last = states.at(-1);
  if (last && last.pixels.every((v,i)=>skip[i] || v===pixels[i])) { if (!last.pixels.every((v,i)=>v===pixels[i])) unseen++; continue; }
  states.push({at,pixels,known:pixels.reduce((n,v,i)=>n+(v!==R.CLEAR && !skip[i]?1:0),0)});
}
const TOLERANCE = 30;
// Pixels of the frame that are not the state's, counted in card pixels (all four video
// pixels of each must agree). Gives up once past `limit`.
function wrong(frame,state,limit) {
  let n=0;
  for (let y=0;y<ROWS;y++) for (let x=0;x<W;x++) {
    const v=state.pixels[y*W+x];
    if (v===R.CLEAR || skip[y*W+x]) continue;
    const c=colors[v];
    for (const [dx,dy] of [[0,0],[1,0],[0,1],[1,1]]) {
      const i=((2*y+dy)*width+2*x+dx)*3;
      if (Math.abs(frame[i]-c[0])>TOLERANCE || Math.abs(frame[i+1]-c[1])>TOLERANCE || Math.abs(frame[i+2]-c[2])>TOLERANCE) { n++; break; }
    }
    if (n>limit) return n;
  }
  return n;
}
const seen = [], firsts = new Map();
// What stood there before the press. A closing route ends on it again, and where the
// game screen beneath shares the card's colors that is the only way to tell it apart.
let before = null;
function changed(frame) {
  let n=0;
  for (let y=0;y<ROWS;y++) for (let x=0;x<W;x++) {
    const i=(2*y*width+2*x)*3;
    if (Math.abs(frame[i]-before[i])>TOLERANCE || Math.abs(frame[i+1]-before[i+1])>TOLERANCE || Math.abs(frame[i+2]-before[i+2])>TOLERANCE) n++;
  }
  return n;
}
let place = -1;                                  // the picture the play has reached
const frameBytes = width*height*3;
const decode = spawn('ffmpeg',['-v','error','-i',video,'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],{stdio:['ignore','pipe','inherit']});
let pending = Buffer.alloc(0), index = 0;
decode.stdout.on('data',chunk=>{
  pending = pending.length ? Buffer.concat([pending,chunk]) : chunk;
  while (pending.length>=frameBytes) {
    const frame = pending.subarray(0,frameBytes);
    pending = pending.subarray(frameBytes);
    // The picture this frame is: one it matches with no pixel wrong. Of several, the one
    // with the fewest holes; of pictures that look alike (a card met twice on a route),
    // the next one the play can have reached. If none matches, the nearest, with its
    // count of wrong pixels.
    let best = null;
    const exact = [];
    states.forEach((state,k)=>{
      if (!state.known) return;
      const n = wrong(frame,state,best ? best.wrong : W*H);
      if (n===0) exact.push(k);
      if (!best || n<best.wrong) best = {k,wrong:n,known:state.known};
    });
    if (exact.length) {
      const most = Math.max(...exact.map(k=>states[k].known)), alike = exact.filter(k=>states[k].known===most);
      const k = alike.find(k=>k>=place) ?? alike[0];
      best = {k,wrong:0,known:most};
      place = k;
    }
    if (!before) before = Buffer.from(frame);
    best.backdrop = best.wrong>0 && changed(frame)<W*ROWS/200;
    seen.push(best);
    if (best.wrong===0 && !firsts.has(best.k)) firsts.set(best.k,Buffer.from(frame));
    index++;
  }
});
decode.on('close',()=>{
  const ms = frames => Math.round(frames*1000/fps);
  console.log(video+': '+index+' frames of '+width+' x '+height+' at '+fps+' a second'+(ROWS<H?' (the top '+ROWS+' of '+H+' card rows)':''));
  console.log(stack.name+' '+route.name+' "'+route.key+'": '+route.duration+' ms, '+states.length+' pictures'+(route.stop?', stops on '+route.stop.name:', ends closed')+
    (unseen?' ('+unseen+' more change only buttons, which are not compared)':''));
  // Stretches of frames that show the same picture.
  const runs = [];
  seen.forEach((o,i)=>{
    const key = o.wrong===0 ? o.k : -1, last = runs.at(-1);
    if (last && last.key===key) { last.frames++; last.worst=Math.max(last.worst,o.wrong); last.backdrop&&=o.backdrop; }
    else runs.push({key,first:i,frames:1,worst:o.wrong,near:o.k,backdrop:o.backdrop});
  });
  if (rest.includes('--frames')) for (const r of runs)
    console.log('  frame '+String(r.first).padStart(4)+' +'+String(r.frames).padStart(3)+'  '+(r.key<0?(r.backdrop?'what was there before the press':'no picture (nearest '+r.near+', '+r.worst+' card pixels wrong)'):'picture '+r.key+' (from '+states[r.key].at+' ms)'));
  // The play: the last time the pictures are met in rising order. The first picture can
  // be what stood there before the press, so the play counts from the first later one
  // that shows (a very brief second picture may be passed over).
  const order = runs.filter(r=>r.key>=0);
  let start = -1, rising = false;
  order.forEach((r,i)=>{
    if (r.key===0) { rising = false; return; }
    if (!rising || r.key<order[i-1].key) start = i;
    rising = true;
  });
  if (start>=0 && order[start].key===states.length-1 && states.length>2) start = -1;   // only the end was seen: no play
  if (states.length<2 || start<0) {
    const still = order.filter(r=>r.key===states.length-1).reduce((n,r)=>n+r.frames,0);
    console.log(states.length<2 ? 'The route is one still picture: '+still+' of '+index+' frames show it exactly.' : 'No picture after the first showed in order: the route did not play in this recording.');
    process.exitCode = states.length<2 && still ? 0 : 1;
    return;
  }
  const zero = order[start].first, from = runs.indexOf(order[start]), base = states[order[start].key].at;
  const closes = !states.at(-1).known;              // the last picture is nothing at all
  // The game draws a frame when it can, so a picture comes up to a frame late and one due
  // for less than a few frames may be passed over. Neither is a fault. Times are judged
  // against the play as a whole: the middle one of the differences is taken as its start.
  const BRIEF = 50, rows = [];
  let missed = 0, passed = 0, mixed = 0;
  for (let k=1;k<states.length;k++) {
    const due = states[k].at-base, lasts = k+1<states.length ? states[k+1].at-states[k].at : Infinity;
    if (!states[k].known) { rows.push({k,due,note:'nothing left to compare: the panel is gone'}); continue; }
    const run = runs.slice(from).find(r=>r.key===k);
    if (!run) {
      if (lasts<BRIEF) passed++; else missed++;
      rows.push({k,due,note:lasts<BRIEF?'passed over (due for '+lasts+' ms)':'NOT SEEN'});
    } else rows.push({k,due,at:ms(run.first-zero),frames:run.frames});
  }
  const offsets = rows.filter(r=>'at' in r).map(r=>r.at-r.due).sort((a,b)=>a-b);
  const middle = offsets.length ? Math.round((offsets[(offsets.length-1)>>1]+offsets[offsets.length>>1])/2) : 0;
  let off = 0;
  console.log('picture   due (ms)   seen (ms)   off (ms)   frames');
  for (const r of rows) {
    if (r.note) { console.log(String(r.k).padStart(7)+String(r.due).padStart(11)+'   '+r.note); continue; }
    const d = r.at-r.due-middle;
    off = Math.max(off,Math.abs(d));
    console.log(String(r.k).padStart(7)+String(r.due).padStart(11)+String(r.at-middle).padStart(12)+String(d).padStart(11)+String(r.frames).padStart(9));
  }
  // Between the first and the last picture every frame must be a whole picture, and the
  // pictures must not go backwards.
  // A closing route's play ends with its last picture: after it the panel is gone and what
  // shows is whatever lies beneath, which may be another window of the same colors.
  const last = closes ? runs.findLastIndex(r=>r.key>=0)+1 : runs.findLastIndex(r=>r.key===states.length-1)+1;
  let reached = 0, back = 0;
  for (const r of runs.slice(from,last)) {
    if (r.key<0) { if (!closes || (r.worst<states[r.near].known/2 && !r.backdrop)) mixed+=r.frames; }
    else { if (r.key<reached) back++; reached=r.key; }
  }
  const whole = runs.slice(from,last).filter(r=>r.key>=0).reduce((n,r)=>n+r.frames,0);
  const seenRows = rows.filter(r=>'at' in r), span = seenRows.length>1 ? seenRows.at(-1).at-seenRows[0].at : 0,
    dueSpan = seenRows.length>1 ? seenRows.at(-1).due-seenRows[0].due : 0;
  console.log(whole+' frames of the play are whole pictures; '+mixed+' mix two pictures or show a wrong one; '+back+' steps backwards; '+
    missed+' pictures missing; '+passed+' passed over (each due for under '+BRIEF+' ms)');
  console.log('first to last picture seen: '+span+' ms, due '+dueSpan+' ms; a picture is at most '+off+' ms from its time (one video frame is '+ms(1)+' ms)');
  const ok = !mixed && !missed && !back && off<=BRIEF && Math.abs(span-dueSpan)<=BRIEF;
  console.log(ok?'PASS':'FAIL');
  process.exitCode = ok?0:1;
  if (sheet) {
    // The first frame of each picture, at card size, four to a row.
    const list = [...firsts].sort((a,b)=>a[0]-b[0]), cols = Math.min(4,list.length), rows = Math.ceil(list.length/cols);
    const sw = cols*(W+4)+4, sh = rows*(ROWS+4)+4, data = new Uint8ClampedArray(sw*sh*4);
    for (let i=0;i<data.length;i+=4) { data[i]=data[i+1]=data[i+2]=40; data[i+3]=255; }
    list.forEach(([,frame],n)=>{
      const ox=4+(n%cols)*(W+4), oy=4+Math.floor(n/cols)*(ROWS+4);
      for (let y=0;y<ROWS;y++) for (let x=0;x<W;x++) {
        const i=((2*y)*width+2*x)*3, o=((oy+y)*sw+ox+x)*4;
        data[o]=frame[i]; data[o+1]=frame[i+1]; data[o+2]=frame[i+2];
      }
    });
    fs.writeFileSync(sheet,B.png({width:sw,height:sh},null,1,data,true));
    console.log('sheet: '+sheet+' ('+list.length+' pictures, numbers '+list.map(([k])=>k).join(' ')+')');
  }
});
