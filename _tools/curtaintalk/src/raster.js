'use strict';
const Raster = (() => {
  // Five columns per glyph, least significant bit at the top. 6x8 cell.
  const letters = {
    A:'7e0909097e',B:'7f49494936',C:'3e41414122',D:'7f4141221c',E:'7f49494941',
    F:'7f09090901',G:'3e41415132',H:'7f0808087f',I:'00417f4100',J:'204040403f',
    K:'7f08142241',L:'7f40404040',M:'7f020c027f',N:'7f0204087f',O:'3e4141413e',
    P:'7f09090906',Q:'3e4151215e',R:'7f09192946',S:'2649494932',T:'01017f0101',
    U:'3f4040403f',V:'1f2040201f',W:'7f2018207f',X:'6314081463',Y:'0304780403',Z:'6151494543',
    a:'2054545478',b:'7f44444438',c:'3844444428',d:'384444447f',e:'3854545418',
    f:'087e090102',g:'0c5252523e',h:'7f04040478',i:'00447d4000',j:'2040443d00',
    k:'7f10284400',l:'00417f4000',m:'7c04180478',n:'7c08040478',o:'3844444438',
    p:'7e1212120c',q:'0c1212127e',r:'7c08040408',s:'4854545424',t:'043f444420',
    u:'3c4040207c',v:'1c2040201c',w:'3c4030403c',x:'4428102844',y:'0e5050503e',z:'4464544c44',
    0:'3e5149453e',1:'00427f4000',2:'6251494946',3:'2241494936',4:'1814127f10',
    5:'2745454539',6:'3e49494930',7:'0161110907',8:'3649494936',9:'064949493e',
    ' ':'0000000000','.':'0060600000',',':'0040300000',':':'0036360000',';':'0046360000',
    '!':'00005f0000','?':'0201510906','+':'08083e0808','-':'0808080808','=':'1414141414',
    '<':'0814224100','>':'0041221408','/':'6010080403','\\':'0304081060','|':'00007f0000',
    '(':'001c224100',')':'0041221c00','[':'007f414100',']':'0041417f00','_':'4040404040',
    '{':'0008364100','}':'0041360800','~':'0804081008','^':'0402010204','*':'14083e0814',
    '"':'0007000700',"'":'0000070000','\x60':'0001020000','@':'3e415d551e','#':'147f147f14',
    '$':'244a7f5224','%':'2313086462','&':'3649592250'
  };
  const glyphs = Object.fromEntries(Object.entries(letters).map(([k,v]) => [k,v.match(/../g).map(x=>parseInt(x,16))]));
  const bayer = [0,8,2,10, 12,4,14,6, 3,11,1,9, 15,7,13,5];
  function surface(width,height) {
    const pixels = new Uint8Array(width*height);
    function box(x,y,w,h,color,density=16) {
      for (let j=y;j<y+h;j++) {
        if (density===16) pixels.fill(color, j*width+x, j*width+x+w);
        else for (let i=x;i<x+w;i++) if (bayer[(j&3)*4+(i&3)]<density) pixels[j*width+i]=color;
      }
    }
    function frame(x,y,w,h,c) {
      box(x,y,w,1,c); box(x,y+h-1,w,1,c);
      box(x,y,1,h,c); box(x+w-1,y,1,h,c);
    }
    function text(x,y,s,c,label) {
      for (const ch of label) {
        const cols = glyphs[ch];
        for (let i=0;i<5;i++) for (let j=0;j<7;j++)
          if (cols[i] & (1<<j)) box(x+i*s,y+j*s,s,s,c);
        x += 6*s;
      }
    }
    function line(x,y,x2,y2,c) {
      const dx=Math.abs(x2-x), sx=x<x2?1:-1, dy=-Math.abs(y2-y), sy=y<y2?1:-1;
      let err=dx+dy;
      for (;;) {
        pixels[y*width+x]=c;
        if (x===x2 && y===y2) break;
        const step=2*err;
        if (step>=dy) { err+=dy; x+=sx; }
        if (step<=dx) { err+=dx; y+=sy; }
      }
    }
    function draw(d) {
      const {x,y,w,h,color:c} = d;
      if (d.op==='picture') pixels.set(d.pixels);
      if (d.op==='disabled') {
        box(x,y,w,h,1);
        frame(x,y,w,h,0);
        text(x+Math.floor((w-d.text.length*6+1)/2),y+Math.floor((h-7)/2),1,0,d.text);
      }
      if (d.op==='box') box(x,y,w,h,c,d.density);
      if (d.op==='frame') frame(x,y,w,h,c);
      if (d.op==='text') text(x,y,d.scale,c,d.text);
      if (d.op==='line') line(x,y,d.x2,d.y2,c);
      if (d.op==='plot') {
        let a,b;
        d.values.forEach((v,i)=>{
          const nx=x+Math.round((w-1)*i/(d.values.length-1)), ny=y+Math.round((h-1)*(100-v)/100);
          if (i) line(a,b,nx,ny,c);
          a=nx; b=ny;
        });
      }
    }
    // A live value as the editor shows it: the sample text, or the sample series as a
    // stepped line, one cell to a value.
    function live(v) {
      if (v.kind==='text') return text(v.x,v.y,v.scale,v.color,v.text);
      const cell=v.w/v.values.length;
      (v.cells||cells(v.values,v.h)).forEach((c,i)=>{
        if (!c) return;
        box(v.x+i*cell,v.y+c.level,cell,1,v.color);
        box(v.x+i*cell,v.y+c.top,1,c.run,v.color);
      });
    }
    function button({x,y,w,h,text:label},hot=false) {
      box(x,y,w,h,hot?3:2);
      frame(x,y,w,h,0);
      box(x+1,y+h-2,w-2,1,1);
      box(x+w-2,y+1,1,h-2,1);
      text(x+Math.floor((w-label.length*6+1)/2), y+Math.floor((h-7)/2),1,0,label);
    }
    return {width,height,pixels,box,frame,text,line,draw,live,button};
  }
  // A stepped line: each value has a level, and a riser that joins it to the level before.
  // Values run from 0 at the bottom row to 100 at the top row.
  function cells(values,h) {
    let last=null;
    return values.map(v=>{
      const level=Math.round((h-1)*(100-v)/100), from=last??level;
      last=level;
      return {level,top:Math.min(from,level),run:Math.abs(from-level)+1};
    });
  }
  function render(stack,card,ms=card.duration,options={}) {
    const s = surface(stack.width,stack.height);
    // Replay into a display list, so HIDE restores all of the underlying artwork.
    let list=[], level=16, activeLine=card.line;
    for (const d of card.ops) {
      if (d.at>ms) continue;
      activeLine=d.line;
      if (d.op==='clear') { list=[]; s.pixels.fill(d.color); }
      else if (d.op==='hide') list=list.filter(i=>i.layer!==d.layer);
      else if (d.op==='show') {
        list=list.filter(i=>i.layer!==d.layer);
        list.push(d);
      } else if (d.op==='fade') {
        const step=Math.min(d.steps,Math.floor((ms-d.at)*d.steps/d.ms));
        const amount=Math.round(16*step/d.steps);
        level=d.direction==='in'?amount:16-amount;
      } else if (d.op!=='wait') list.push(d);
    }
    for (const d of list) {
      if (d.op==='show') stack.layers.find(l=>l.name===d.layer).ops.forEach(s.draw);
      else s.draw(d);
    }
    if (!options.backgroundOnly && !options.noLive) for (const v of card.lives||[]) if (ms>=v.at) s.live(v);
    if (!options.backgroundOnly) for (const b of card.buttons) if (!b.invisible && ms>=b.at) s.button(b, b===options.hover);
    if (level<16 && !options.noFade) s.box(0,0,s.width,s.height,0,16-level);
    s.activeLine=activeLine;
    return s;
  }
  // Index 255 is a hole: nothing is drawn there, so what lies beneath shows.
  const CLEAR=255;
  // A visual effect gives every pixel the step at which the new picture takes it over,
  // from 1 to the number of steps. The fraction below is the moment in the effect, 0 to 1.
  function stages(visual,w,h) {
    const mid=(v,n)=>Math.abs(2*v+1-n);            // distance from the middle, 0 to n-1
    const moment={
      'dissolve':(x,y)=>[4*bayer[(y&3)*4+(x&3)]+[0,2,3,1][(y>>2&1)*2+(x>>2&1)],64],
      'checkerboard':(x,y)=>[(((x>>4)+(y>>4))&1)*16+(y&15),32],
      'venetian blinds':(x,y)=>[y&15,16],
      'wipe right':(x,y)=>[x,w], 'wipe left':(x,y)=>[w-1-x,w],
      'wipe down':(x,y)=>[y,h], 'wipe up':(x,y)=>[h-1-y,h],
      'iris open':(x,y)=>[Math.max(mid(x,w)*h,mid(y,h)*w),w*h],
      'iris close':(x,y)=>[w*h-1-Math.max(mid(x,w)*h,mid(y,h)*w),w*h],
      'barn door open':(x,y)=>[mid(x,w),w], 'barn door close':(x,y)=>[w-1-mid(x,w),w]
    }[visual.effect];
    const map=new Uint8Array(w*h);
    for (let y=0;y<h;y++) for (let x=0;x<w;x++) {
      const [part,whole]=moment(x,y);
      map[y*w+x]=Math.floor(part*visual.steps/whole)+1;
    }
    return map;
  }
  // The old picture with the new one let in up to a step. No new picture: holes.
  function transition(old,fresh,visual,step) {
    const s=surface(old.width,old.height), map=stages(visual,old.width,old.height);
    for (let i=0;i<map.length;i++) s.pixels[i]=map[i]<=step?(fresh?fresh.pixels[i]:CLEAR):old.pixels[i];
    return s;
  }
  // What Language.locate found, as a picture: a card at its time, or an effect under way.
  function picture(stack,state,options) {
    if (!state.transition) return render(stack,state.card,state.ms,options);
    const {from,to,visual,ms}=state.transition;
    // A live value cannot be part of a picture that is cut up: it goes as the effect starts.
    return transition(render(stack,from,from.duration,{noLive:true}),to?render(stack,to,0):null,visual,
      Math.min(visual.steps,Math.floor(ms*visual.steps/visual.ms)));
  }
  // Holes stay transparent unless two backdrop colours are given for a checked ground.
  function rgba(s,palette,scale=1,backdrop=null) {
    const data = new Uint8ClampedArray(s.width*s.height*scale*scale*4);
    const colors=palette.map(c=>c.slice(1).match(/../g).map(h=>parseInt(h,16)));
    for (let y=0,at=0;y<s.height*scale;y++) {
      for (let x=0;x<s.width*scale;x++) {
        const sx=Math.floor(x/scale), sy=Math.floor(y/scale), index=s.pixels[sy*s.width+sx];
        if (index===CLEAR && !backdrop) { at+=4; continue; }
        const rgb=index===CLEAR?backdrop[((sx>>3)+(sy>>3))&1]:colors[index];
        data[at++]=rgb[0]; data[at++]=rgb[1]; data[at++]=rgb[2]; data[at++]=255;
      }
    }
    return data;
  }
  // The bitmap glyphs as a game font: an atlas of white glyphs and its BMFont table.
  // One card pixel is two screen pixels, so type size 1 has a 12 x 16 cell.
  function font(size,file) {
    const unit=2*size, cw=6*unit, ch=8*unit, perRow=16, rows=Math.ceil(95/perRow);
    const pow2=n=>{ let p=1; while (p<n) p*=2; return p; };
    const width=pow2(perRow*(cw+1)+1), height=pow2(rows*(ch+1)+1);
    const data=new Uint8ClampedArray(width*height*4);
    for (let i=0;i<data.length;i+=4) data[i]=data[i+1]=data[i+2]=255;
    const lines=['info face="CurtainTalk 5x7" size='+ch+' bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1 outline=0',
      'common lineHeight='+ch+' base='+7*unit+' scaleW='+width+' scaleH='+height+' pages=1 packed=0 alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0',
      'page id=0 file="'+file+'.dds"','chars count=95'];
    for (let n=0;n<95;n++) {
      const x=1+(n%perRow)*(cw+1), y=1+Math.floor(n/perRow)*(ch+1), cols=glyphs[String.fromCharCode(32+n)];
      for (let i=0;i<5;i++) for (let j=0;j<7;j++) if (cols[i]&(1<<j))
        for (let v=0;v<unit;v++) for (let u=0;u<unit;u++) data[((y+j*unit+v)*width+x+i*unit+u)*4+3]=255;
      lines.push('char id='+(32+n)+' x='+x+' y='+y+' width='+cw+' height='+ch+' xoffset=0 yoffset=0 xadvance='+cw+' page=0 chnl=15');
    }
    return {width,height,data,fnt:lines.join('\n')+'\n',cell:{width:cw,height:ch}};
  }
  return {render,surface,rgba,font,cells,stages,transition,picture,bayer,CLEAR};
})();
if (typeof module !== 'undefined') module.exports = Raster;
