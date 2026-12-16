'use strict';
// Dependency-free encoders shared by the browser and Node. Indexed PNG keeps a
// full-size CWIC frame to two bits per pixel even with stored DEFLATE blocks.
const Binary = (() => {
  const utf8 = s => new TextEncoder().encode(s);
  const le16 = n => Uint8Array.of(n,n>>>8);
  const le32 = n => Uint8Array.of(n,n>>>8,n>>>16,n>>>24);
  const be32 = n => le32(n).reverse();
  function join(...parts) {
    const data = new Uint8Array(parts.reduce((n,a)=>n+a.length,0));
    let i=0;
    for (const p of parts) {data.set(p,i); i+=p.length;}
    return data;
  }
  const table = Uint32Array.from({length:256},(_,n)=>{
    for (let i=0;i<8;i++) n=(n>>>1)^((n&1)?0xedb88320:0);
    return n;
  });
  function crc(data) {
    let c=0xffffffff;
    for (const b of data) c=table[(c^b)&255]^(c>>>8);
    return ~c;
  }
  function zlib(data) {
    const parts=[Uint8Array.of(0x78,1)];
    let a=1,b=0;
    for (const n of data) { a=(a+n)%65521; b=(b+a)%65521; }
    for (let i=0;i<data.length;i+=65535) {
      const block=data.subarray(i,i+65535);
      parts.push(Uint8Array.of(i+block.length===data.length?1:0),le16(block.length),le16(~block.length),block);
    }
    return join(...parts,be32((b<<16)|a));
  }
  function png(s,palette,scale=1,rgba=null) {
    const w=s.width*scale, h=s.height*scale, stride=1+(rgba?w*4:Math.ceil(w/4));
    const data=new Uint8Array(h*stride);
    if (rgba) {
      if (rgba.length!==w*h*4) throw new Error('RGBA buffer has wrong dimensions.');
      for(let y=0;y<h;y++) data.set(rgba.subarray(y*w*4,(y+1)*w*4),y*stride+1);
    } else for (let y=0;y<h;y++) for(let x=0;x<w;x++) {
      const index=s.pixels[Math.floor(y/scale)*s.width+Math.floor(x/scale)];
      data[y*stride+1+(x>>2)]|=index<<(6-2*(x&3));
    }
    function chunk(tag,payload) {
      const value=join(utf8(tag),payload);
      return join(be32(payload.length),value,be32(crc(value)));
    }
    const colors=rgba ? new Uint8Array(0) :
      chunk('PLTE',Uint8Array.from(palette.flatMap(c=>c.slice(1).match(/../g).map(v=>parseInt(v,16)))));
    return join(Uint8Array.of(137,80,78,71,13,10,26,10),
      chunk('IHDR',join(be32(w),be32(h),rgba?Uint8Array.of(8,6,0,0,0):Uint8Array.of(2,3,0,0,0))),
      colors,
      chunk('IDAT',zlib(data)),chunk('IEND',new Uint8Array(0)));
  }
  function zip(files) {
    const local=[], central=[];
    let offset=0;
    for (const [path,content] of Object.entries(files)) {
      const name=utf8(path), data=typeof content==='string'?utf8(content):content;
      const common=join(le16(20),le16(2048),le16(0),le16(0),le16(33),le32(crc(data)),
        le32(data.length),le32(data.length),le16(name.length),le16(0));
      const head=join(le32(0x04034b50),common,name);
      local.push(head,data);
      central.push(join(le32(0x02014b50),le16(20),common,new Uint8Array(10),le32(offset),name));
      offset+=head.length+data.length;
    }
    const directory=join(...central);
    return join(...local,directory,le32(0x06054b50),le16(0),le16(0),
      le16(central.length),le16(central.length),le32(directory.length),le32(offset),le16(0));
  }
  return {png,zip};
})();
if (typeof module !== 'undefined') module.exports = Binary;
