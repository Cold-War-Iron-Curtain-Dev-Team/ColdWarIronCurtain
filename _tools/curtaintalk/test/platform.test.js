'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const A=require('../platform/language'),Drive=require('../platform/disk'),native=require('../platform/native');
const read=id=>A.compile(fs.readFileSync(path.resolve(__dirname,'../platform/apps/'+id+'.ct'),'utf8'));
test('All seven app projects load on four desktops',()=>{
  for(const id of ['manager','factbook','media','atlas','control','calculator','editor']){
    const doc=read(id);
    for(const profile of A.profiles)for(const c of A.controls(doc,profile)){
      assert.ok(c.x>=0&&c.y>=0&&c.x+c.width<=doc.width&&c.y+c.height<=doc.height);
      if(c.type==='button')assert.ok(doc.handlers[c.id]);
    }
  }
});
test('A property override remains independent while source comments and other properties follow the shared edit',()=>{
  const d=A.compile('APPLICATION demo "Test" 170 120\n BUTTON b 8 5 70 20 "A" # hello\n');
  const o=A.edit(d,'b',{x:20},'win95'),changed=A.edit(o,'b',{text:'B',x:30,width:90});
  assert.match(changed.source,/ BUTTON b 30 5 90 20 "B" # hello/);
  assert.equal(A.controls(changed,'win95')[0].x,20);
  assert.equal(A.controls(changed,'win95')[0].width,90);
  assert.equal(A.controls(changed,'mac8')[0].x,30);
});
test('Calculator steps into a command, returns and exceeds 32 distinct values',()=>{
  const doc=read('calculator'),vm=A.machine(doc,{},{});
  const press=d=>vm.send(doc.controls.find(x=>x.type==='button'&&x.text===String(d)).id);
  vm.send('key0',[],new Set(['calculator:'+doc.handlers.key0.body[0].line]));
  assert.equal(vm.stack.length,1);vm.resume('into');assert.equal(vm.stack.length,2);
  vm.resume('out');assert.equal(vm.data.entry,'7');
  for(let i=0;i<52;i++){
    press('C');for(const n of String(i))press(n);
    press('+');press('1');press('=');
    assert.equal(vm.props.display.text,i+1);
  }
});
test('A reusable module can loop over records and return through nested branches',()=>{
  const mod=A.compile('MODULE stats\nCOMMAND pick rows\nFOR row IN rows\nIF equal(row.id,2)\nRETURN row.name\nEND\nEND\nRETURN "missing"\nEND');
  const app=A.compile('APPLICATION find "Find" 140 100\nUSE stats\nGLOBAL found = ""\nON search\nPUT stats.pick(list(record("id",1), record("id",2,"name","Two"))) INTO found\nEND');
  const vm=A.machine(app,{stats:mod},{});vm.send('search');assert.equal(vm.data.found,'Two');
  assert.throws(()=>A.compile('APPLICATION x "Test" 140 100\nON a\nCALL alert(1);'),/Unexpected character/);
});
test('Document exchange, recursive copy and rename, independent session storage and atomic quota failure',()=>{
  const saved=new Map(),store={getItem:k=>saved.get(k),setItem:(k,v)=>saved.set(k,v)};
  const d=new Drive(store),vm=A.machine(read('editor'),{files:read('files')},{'disk.write':(_,p,t)=>d.change('write',p,t),property:()=>({})});
  vm.send('document',['/Notes/a','42']);vm.send('save');
  d.change('Folder','/B');d.change('Copy','/Notes','/B/Research');d.change('Rename','/B/Research/a','/B/Research/b');
  d.change('Move','/B/Research','/Research');d.change('Delete','/B');d.change('write','/Research/b','99');
  assert.equal(new Drive(store).read('/Notes/a'),'42');assert.equal(d.read('/Research/b'),'99');
  assert.throws(()=>d.change('Copy','/Research','/Research/sub'));assert.throws(()=>d.change('Delete','/'));
  assert.throws(()=>new Drive(store,'campaign').read('/Notes/a'));
  store.setItem=()=>{throw Error('Quota')};assert.throws(()=>d.change('Delete','/Notes'));assert.equal(d.read('/Notes/a'),'42');
});
test('Native release and debug builds have independent windows, safe routing and optional diagnostics',()=>{
  for(const debug of [true,false]){
    const {output}=native.build({debug});
    const gui=output['common/scripted_guis/hc_platform.txt'];
    assert.equal(gui.includes('HC_EVENT calculator:'),debug);
    for(const key of ['book','media','atlas','drive','prefs','note','calc']){
      assert.match(gui,new RegExp('window_name = "hc_'+key+'"'));
      assert.match(output['interface/hc_platform.gui'],new RegExp('name = "hc_'+key+'" orientation = CENTER moveable = yes click_to_front = yes'));
    }
    assert.doesNotMatch(gui,/cwic_fb_open/);
    assert.equal(Object.keys(output).some(key=>key.includes('on_actions')),false);
    assert.match(gui,/hardware_XI/);assert.match(gui,/hc_evaluate = yes/);
    for(const data of Object.values(output))if(typeof data==='string')assert.equal(data.split('{').length,data.split('}').length);
  }
});
