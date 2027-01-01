'use strict';
class Drive{
  constructor(store,scope='explore'){
    if(!/^[\w-]+$/.test(scope))throw Error('Invalid session');
    this.store=store;this.key='hc.disk.1.'+scope;
    this.files=JSON.parse(store.getItem(this.key)||'null')||{'/':null,'/Notes':null,'/Notes/Welcome.txt':'Welcome to HyperCurtain.\nOpen a folder, choose a file, or create a note.'};
  }
  path(raw){
    const path=String(raw).trim().replace(/\/+/g,'/').replace(/\/$/,'')||'/';
    if(!path.startsWith('/')||path.split('/').some(p=>p==='.'||p==='..'||/[\x00-\x1f\\]/.test(p)))throw Error('Use an absolute path with valid names');
    return path;
  }
  parent(p){return p.slice(0,p.lastIndexOf('/'))||'/'}
  read(p){p=this.path(p);if(!Object.hasOwn(this.files,p))throw Error('Missing '+p);return this.files[p]}
  list(p){
    p=this.path(p);if(this.read(p)!==null)throw Error('Expected a folder');
    return Object.keys(this.files).filter(k=>k!=='/'&&this.parent(k)===p).sort().map(path=>({path,name:path.split('/').pop(),folder:this.files[path]===null}));
  }
  change(op,path,dest){
    path=this.path(path);const out={...this.files};
    if(path==='/')throw Error('Cannot modify root');
    const check=p=>{if(out[this.parent(p)]!==null)throw Error('Missing destination folder');if(Object.hasOwn(out,p))throw Error('Name in use')};
    if(op==='write'){
      if(out[path]===null||out[this.parent(path)]!==null)throw Error('Invalid destination');
      out[path]=String(dest);
    }else if(op==='Folder'||op==='New'){check(path);out[path]=op==='Folder'?null:''}
    else{
      if(!['Delete','Move','Rename','Copy'].includes(op))throw Error('Invalid file operation');
      this.read(path);
      if(op!=='Delete'){
        dest=this.path(dest);check(dest);
        if(dest.startsWith(path+'/'))throw Error('Cannot move or copy a folder inside itself');
      }
      for(const k of Object.keys(this.files))if(k===path||k.startsWith(path+'/')){
        if(op!=='Delete')out[dest+k.slice(path.length)]=out[k];
        if(op!=='Copy')delete out[k];
      }
    }
    this.store.setItem(this.key,JSON.stringify(out));this.files=out;
  }
}
if(typeof module!=='undefined')module.exports=Drive;
