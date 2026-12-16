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
    function button({x,y,w,h,text:label},hot=false) {
      box(x,y,w,h,hot?3:2);
      frame(x,y,w,h,0);
      box(x+1,y+h-2,w-2,1,1);
      box(x+w-2,y+1,1,h-2,1);
      text(x+Math.floor((w-label.length*6+1)/2), y+Math.floor((h-7)/2),1,0,label);
    }
    return {width,height,pixels,box,frame,text,line,draw,button};
  }
  function render(stack,card,ms=card.duration,options={}) {
    const s = surface(stack.width,stack.height);
    // Replay into a display list, so HIDE restores all of the underlying artwork.
    let list=[], level=16, activeLine=card.line;
    for (const d of card.ops) {
      if (d.at>ms) break;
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
    if (!options.backgroundOnly) for (const b of card.buttons) if (ms>=b.at) s.button(b, b===options.hover);
    if (level<16 && !options.noFade) s.box(0,0,s.width,s.height,0,16-level);
    s.activeLine=activeLine;
    return s;
  }
  function rgba(s,palette,scale=1) {
    const data = new Uint8ClampedArray(s.width*s.height*scale*scale*4);
    const colors=palette.map(c=>c.slice(1).match(/../g).map(h=>parseInt(h,16)));
    for (let y=0,at=0;y<s.height*scale;y++) {
      for (let x=0;x<s.width*scale;x++) {
        const rgb=colors[s.pixels[Math.floor(y/scale)*s.width+Math.floor(x/scale)]];
        data[at++]=rgb[0]; data[at++]=rgb[1]; data[at++]=rgb[2]; data[at++]=255;
      }
    }
    return data;
  }
  return {render,surface,rgba};
})();
if (typeof module !== 'undefined') module.exports = Raster;
