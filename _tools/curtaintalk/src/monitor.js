'use strict';
// Original control-panel artwork. Coordinates are native GUI pixels, independent
// of the four-colour framebuffer. Render rounded edges at twice native resolution.
const R=require('./raster'),B=require('./binary');
const ivory=[242,239,225], taupe=[180,177,162], shadow=[85,83,76], white=[255,255,247];
const navy=[52,61,116], ink=[48,47,43];
const mix=(a,b,t)=>a.map((v,i)=>Math.round(v+(b[i]-v)*Math.min(1,Math.max(0,t))));
function canvas(width,height) {
  const W=2*width,H=2*height,raw=new Uint8ClampedArray(W*H*4);
  function box(x,y,w,h,r,fill) {
    for(let j=2*y;j<2*(y+h);j++)for(let i=2*x;i<2*(x+w);i++){
      const u=(i+0.5)/2-x,v=(j+0.5)/2-y;
      const dx=Math.max(0,r-u,u-w+r),dy=Math.max(0,r-v,v-h+r);
      if(dx*dx+dy*dy>r*r)continue;
      const p=(j*W+i)*4,c=typeof fill==='function'?fill(u/w,v/h):fill;
      raw[p]=c[0];raw[p+1]=c[1];raw[p+2]=c[2];raw[p+3]=c[3]??255;
    }
  }
  function label(x,y,scale,text,color){
    const s=R.surface(6*text.length,8);
    s.text(0,0,1,1,text);
    for(let i=0;i<s.pixels.length;i++)if(s.pixels[i])box(x+i%s.width*scale,y+Math.floor(i/s.width)*scale,scale,scale,0,color);
  }
  function png(){
    const data=new Uint8ClampedArray(width*height*4);
    for(let j=0;j<height;j++)for(let i=0;i<width;i++){
      const p=4*(2*j*W+2*i),out=4*(j*width+i);
      for(let c=0;c<4;c++)data[out+c]=(raw[p+c]+raw[p+c+4]+raw[p+c+W*4]+raw[p+c+4+W*4])/4;
    }
    return B.png({width,height},null,1,data,true);
  }
  return {box,label,png};
}

function monitor(){
  const {box,label,png}=canvas(696,596);
  box(72,563,552,33,10,shadow);
  box(73,564,550,29,9,(u,v)=>mix(shadow,taupe,v));
  box(0,0,696,580,24,ink);
  box(1,1,694,578,23,(u,v)=>mix(white,shadow,(u+v)*0.53));
  box(5,5,685,568,19,(u,v)=>mix(ivory,taupe,0.12+u*0.35+v*0.46));
  box(18,15,660,514,20,(u,v)=>mix(shadow,white,u*0.3+v*0.83));
  box(21,18,654,508,18,(u,v)=>mix(shadow,ivory,u*0.28+v*0.65));
  box(29,25,638,494,12,[40,39,38]);
  box(34,30,628,484,7,[20,21,26]);
  // Display aperture is 620 x 476 at (38,34). The dark glass blocks map clicks.
  for(let i=0;i<3;i++)box(34+7*i,546-(i===1?4:0),5,14+(i===1?4:0),1,navy);
  label(66,546,2,'CWIC',ink);
  label(126,546,2,'Reference Library',[76,74,66]);
  for(let i=0;i<15;i++){
    box(358+i*6,546,3,14,1,ivory);
    box(357+i*6,545,3,14,1,shadow);
  }
  box(464,547,12,12,6,shadow);
  box(465,548,9,9,5,[122,198,88]);
  box(467,549,4,3,2,[209,250,165]);
  return png();
}
function key(text,w){
  const {box,label,png}=canvas(w,32);
  box(0,0,w,32,7,shadow);
  box(1,1,w-3,29,6,white);
  box(3,3,w-6,25,5,(u,v)=>mix(ivory,taupe,v*0.68));
  label(Math.floor((w-text.length*12+2)/2),9,2,text,ink);
  return png();
}
function book(){
  const {box,png}=canvas(48,48);
  box(1,1,46,46,8,[23,27,31]);
  box(2,2,44,44,7,(u,v)=>mix([156,162,161],[54,61,65],v));
  box(4,4,40,40,6,(u,v)=>mix([62,73,83],[34,41,51],v));
  box(6,13,36,25,2,ink);
  box(6,12,36,24,2,navy);
  for(let i=0;i<32;i++){
    const dy=Math.round(3*((i-15.5)/15.5)**2);
    box(8+i,10+dy,1,21,0,i<16?ivory:[217,211,191]);
  }
  box(23,11,2,22,0,shadow);
  for(const x of [11,28])for(let j=0;j<4;j++)box(x,16+j*4,j===3?6:9,1,0,[123,118,98]);
  box(34,12,3,12,0,[161,59,40]);
  return png();
}
module.exports=()=>({monitor:monitor(),book:book(),restart:key('Restart',102),close:key('Close',80)});
