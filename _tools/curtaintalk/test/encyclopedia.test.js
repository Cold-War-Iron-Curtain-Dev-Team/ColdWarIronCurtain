'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const L=require('../src/language'),M=require('../src/motion'),app=require('../src/encyclopedia');
const read=f=>fs.readFileSync(path.join(__dirname,'..',f),'utf8');
const source=read('examples/encyclopedia.ct'),stack=L.compile(source);
const {files,report,binding}=app.generate(source);
const {routes}=M.compile(stack,{readyEntry:true});
const prefix='ctm_encyclopedia_',mark='cwic_encyclopedia_bookmark';
const effects=files['common/scripted_effects/CWIC_Encyclopedia.txt'];
const script=files['common/scripted_guis/zz_ctm_encyclopedia.txt'];
const gui=files['interface/ctm_encyclopedia.gui'];

// Exercise the emitted effects themselves. This deliberately small reader only
// accepts the country flag, variable, conditional and sound subset used here.
function parse(text){
  const tokens=text.replace(/#.*/g,'').match(/[^\s{}=]+|[{}=]/g);
  let i=0;
  function block(){
    const entries=[];
    while(i<tokens.length&&tokens[i]!=='}'){
      const key=tokens[i++];assert.equal(tokens[i++],'=');
      let v=tokens[i++];
      if(v==='{'){v=block();assert.equal(tokens[i++],'}');}
      entries.push([key,v]);
    }
    return entries;
  }
  const result=block();assert.equal(i,tokens.length);return result;
}
const code=Object.fromEntries(parse(effects+'\n'+files['common/scripted_effects/ctm_encyclopedia.txt']));
const active=parse(files['common/scripted_triggers/CWIC_Encyclopedia.txt'])[0][1];
const controllers=Object.fromEntries(parse(script)[0][1]);
function player(saved={}){
  const data=structuredClone(saved),sounds=[];
  function condition([op,v]){
    if(op==='NOT')return !condition(v[0]);
    if(op==='OR')return v.some(condition);
    if(op==='has_country_flag')return !!data[v];
    if(op==='cwic_encyclopedia_active')return condition(active[0]);
    assert.equal(op,'check_variable');
    return (data[v[0][0]]||0)===Number(v[0][1]);
  }
  function execute(body){
    let taken=false;
    for(const [op,v] of body){
      if(op==='if'||op==='else_if'){
        if(op==='if')taken=false;
        assert.equal(v[0][0],'limit');
        if(!taken&&condition(v[0][1][0])){taken=true;execute(v.slice(1));}
      }else if(op==='else'){if(!taken)execute(v);}
      else if(op==='clr_country_flag'||op==='clear_variable')delete data[v];
      else if(op==='set_country_flag')data[v]=true;
      else if(op==='set_variable')data[v[0][0]]=Number(v[0][1]);
      else if(op==='scoped_sound_effect')sounds.push(v);
      else {assert.ok(Object.hasOwn(code,op),'Unexpected gameplay effect '+op);execute(code[op]);}
    }
  }
  function current(){
    const shown=routes.filter(r=>data[prefix+r.name]);
    assert.ok(shown.length<=1,'Multiple open routes');
    assert.equal(condition(active[0]),shown.length===1);
    return shown[0]?.name;
  }
  function use(action){
    if(['toggle','open','close','restart'].includes(action))execute(code['cwic_encyclopedia_'+action]);
    else {
      const r=routes.find(r=>r.name===current());
      const i=r.stop.buttons.findIndex(b=>b.key===action);
      assert.notEqual(i,-1,action);
      const controls=Object.fromEntries(controllers[prefix+r.name]).effects;
      execute(Object.fromEntries(controls)['b'+i+'_click']);
    }
    return current();
  }
  return {data,sounds,current,use};
}

test('first power-on, instant empty index, independent saves and physical Restart',()=>{
  const p=player();
  assert.equal(p.use('toggle'),'r0');
  assert.equal(p.use('toggle'),undefined);
  assert.equal(p.use('toggle'),binding.ready);
  p.use('factions');p.use('related');
  const article=p.current();
  assert.equal(p.data[mark],3);
  const open=player(p.data);
  assert.equal(open.current(),article);
  open.use('index');assert.equal(open.use('resume'),article);
  assert.equal(p.use('close'),undefined);
  const resumed=player(p.data);
  assert.equal(resumed.current(),undefined);
  resumed.use('toggle');assert.equal(resumed.use('resume'),article);
  assert.equal(resumed.sounds.length,0);
  assert.equal(resumed.use('restart'),'r0');
  assert.equal(resumed.data[mark],undefined);
  assert.deepEqual(resumed.sounds,['cwic_macintosh_quadra_startup']);
  assert.equal(player().use('toggle'),'r0');
  const invalid=player({...p.data,[mark]:999});
  assert.equal(invalid.use('toggle'),binding.ready);
  assert.equal(invalid.data[mark],undefined);
});

test('every emitted index, related, Next, Quit and Resume control matches the stack',()=>{
  assert.equal(binding.remembered.length,12);
  for(const {id,key,index,article} of binding.remembered){
    const p=player();
    p.use('open');
    assert.equal(p.use(key),article);
    assert.equal(p.data[mark],id);
    assert.equal(p.use('index'),index);
    assert.equal(p.use('quit'),undefined);
    assert.equal(p.use('toggle'),index);
    assert.equal(p.use('resume'),article);
    for(const link of ['related','next']){
      const q=player(p.data),target=q.use(link);
      const dest=binding.remembered.find(b=>b.article===target);
      assert.equal(q.data[mark],dest.id);
      q.use('close');assert.equal(q.use('open'),dest.index);
      assert.equal(q.use('resume'),target);
    }
  }
  const p=player();p.use('open');const first=p.use('starts'),pages=new Set();
  for(let i=0;i<12;i++){pages.add(p.current());p.use('next');}
  assert.equal(pages.size,12);assert.equal(p.current(),first);
});

test('reordering the catalogue preserves existing save IDs and broken Resume fails the build',()=>{
  const changed=source.replace(/(  BUTTON starts [^\r\n]+\r?\n)(  BUTTON factions [^\r\n]+\r?\n)/,'$2$1');
  const other=M.compile(L.compile(changed),{readyEntry:true}).routes;
  const lookup=rows=>Object.fromEntries(rows.map(r=>[r.key,r.id]));
  assert.deepEqual(lookup(app.bind(other).remembered),lookup(binding.remembered));
  assert.notEqual(other[1].stop.name,routes[1].stop.name);
  const index=other.find(r=>r.stop.buttons.some(b=>b.key==='resume'));
  index.links[index.stop.buttons.findIndex(b=>b.key==='resume')]='r0';
  assert.throws(()=>app.bind(other),/bookmark/);
});

test('mounted exports share a settled screen and every route fits the aperture',()=>{
  assert.equal(routes.length,26);
  assert.equal(report.routes[0].duration,8420);
  assert.equal(routes.at(-1).duration,0);
  assert.deepEqual(M.sample(stack,routes[0],8420).pixels,M.sample(stack,routes.at(-1),0).pixels);
  assert.equal((script.match(/parent_scripted_gui = "cwic_encyclopedia_terminal"/g)||[]).length,26);
  assert.equal((gui.match(/position = \{ x = 38 y = 34 \}/g)||[]).length,26);
  assert.doesNotMatch(gui,/name = "footer"/);
  assert.ok(!Object.keys(files).some(f=>/debug|events\/|on_actions\/|\.zip$/.test(f)));
  for(const r of report.routes)for(const b of r.buttons)
    assert.ok(b.x>=0&&b.y>=0&&b.x+b.w<=310&&b.y+b.h<=238);
  for(const f of Object.keys(files).filter(f=>f.endsWith('.gfx')))
    for(const [,name] of files[f].matchAll(/texturefile\s*=\s*"([^"]+)"/ig))assert.ok(files[name],name);
  const mod='../../Cold War Iron Curtain/';
  // The book button opens the rebuilt library in its dates and this one outside them.
  assert.match(read(mod+'common/scripted_guis/CWIC_Opening_Screen_scripted_gui.txt'),/CWIC_encyclopedia_button_click = \{[\s\S]*?limit = \{ cwic_ref_in_service = yes \}[\s\S]*?cwic_ref_toggle = yes[\s\S]*?else = \{ cwic_fb_toggle = yes \}/);
  assert.match(read(mod+'interface/CWIC_opening_screen.gui'),/name = "CWIC_encyclopedia_button"/);
  assert.match(read(mod+'sound/cwic_startup_sounds.asset'),/name = cwic_macintosh_quadra_startup/);
  assert.ok(read(mod+'sound/events/cwic_macintosh_quadra_startup.wav').startsWith('RIFF'));
  assert.deepEqual(app.generate(source).files,files);
});

test('the first index has a transparent margin between each boot image and its blank frame',()=>{
  const {inflateSync}=require('node:zlib');
  const padded=M.compile(stack,{padFilms:true}).routes[0];
  for(const layer of padded.layers.filter(l=>l.kind==='film')){
    assert.equal(layer.x%2,0);
    assert.equal(layer.w%2,0);
    for(const time of [layer.unit-1,layer.unit])
      assert.deepEqual(M.sample(stack,padded,time).pixels,M.sample(stack,routes[0],time).pixels);
  }
  const strips=Object.keys(files).filter(f=>/ctm_encyclopedia_f\d+\.png$/.test(f));
  assert.ok(strips.length>0);
  for(const f of strips){
    // binary.png emits unfiltered RGBA rows in one IDAT chunk.
    const png=Buffer.from(files[f]),width=png.readUInt32BE(16),height=png.readUInt32BE(20);
    const id=png.indexOf('IDAT'),rows=inflateSync(png.subarray(id+4,id+4+png.readUInt32BE(id-4)));
    const stride=width*4+1;
    let visible=false;
    for(let y=0;y<height;y++){
      assert.equal(rows[y*stride],0);
      const edge=y*stride+1+(width/2-4)*4;
      assert.ok(rows.subarray(edge,edge+3).equals(rows.subarray(edge-4,edge-1)),f+' dark fringe');
      for(let x=0;x<width;x++){
        if(!rows[y*stride+4*x+4])continue;
        assert.ok(x<width/2-4,f+' leaks into the transparent frame');
        visible=true;
      }
    }
    assert.ok(visible,f+' lost its startup picture');
  }
});

test('book clears the house buttons and the monitor fits at supported scales',()=>{
  const mod='../../Cold War Iron Curtain/';
  const controls=read(mod+'interface/CWIC_opening_screen.gui');
  const book=Buffer.from(files['gfx/interface/curtaintalk/encyclopedia_terminal/book.png']);
  const monitor=Buffer.from(files['gfx/interface/curtaintalk/encyclopedia_terminal/monitor.png']);
  const size=png=>[png.readUInt32BE(16),png.readUInt32BE(20)];
  assert.deepEqual(size(book),[48,48]);
  assert.deepEqual(size(monitor),[696,596]);
  const button=(name,w)=>{
    const after=controls.split('name = "'+name+'"')[1];
    const [,x,y]=after.match(/position\s*=\s*\{\s*x\s*=\s*(-?\d+)\s+y\s*=\s*(-?\d+)/);
    return [w+Number(x),Number(y),48,48];
  };
  const overlaps=([x,y,w,h],[a,b,p,q])=>x<a+p&&a<x+w&&y<b+q&&b<y+h;
  for(const [width,height,scale] of [[1366,768,1],[1600,900,1],[1920,1080,1],[1920,1080,1.25],[3440,1440,1]]){
    const w=width/scale,h=height/scale;
    const group=['CWIC_encyclopedia_button','CWIC_news_button','CWIC_INTRO_CLICK'].map(name=>button(name,w));
    const origin=[(w-696)/2,(h-596)/2,696,596];
    assert.ok(origin[0]>=0&&origin[1]>=0);
    // The house Intro and News buttons keep their own places (user, 2026-12-19); the book sits
    // beside them. Whether the row clears the top bar and alerts at small sizes is checked in game.
    const occupied=[origin];
    for(const [i,rect] of group.entries()){
      for(const neighbor of [...occupied,...group.slice(0,i)])
        assert.ok(!overlaps(rect,neighbor),width+' '+scale+' '+rect+' vs '+neighbor);
    }
  }
});
