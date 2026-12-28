'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const mod=path.join(__dirname,'../../../Cold War Iron Curtain/');
const read=f=>fs.readFileSync(mod+f,'utf8').replace(/\r\n/g,'\n');
const gui=read('interface/CWIC_Factbook.gui'),gfx=read('interface/CWIC_Factbook.gfx'),script=read('common/scripted_guis/zz_CWIC_Factbook.txt');
const size=f=>{const b=fs.readFileSync(mod+f);return [b.readUInt32BE(16),b.readUInt32BE(20)]};
const texture=name=>gfx.match(new RegExp('name = "'+name+'" texturefile = "([^"]+)"'))[1];

test('every control has a key on the Packard Bell and none of them overlap',()=>{
  for(const pane of ['cwic_fb_m','cwic_fb_c']){
    const window=gui.split('containerWindowType = {').find(b=>b.includes('name = "'+pane+'"'));
    const code=script.split('\n  '+pane+' = {')[1].split('\n  }')[0];
    const [,w,h]=window.match(/size = \{ width = (\d+) height = (\d+) \}/).map(Number);
    assert.deepEqual(size(texture('GFX_fb_win95')),[w,h]);
    const rule=(id,kind)=>code.match(new RegExp('\\n      '+id+'_'+kind+' = \\{(.*)\\}'))[1].trim();
    const buttons=[...window.matchAll(/buttonType = \{ name = "(\w+)" position = \{ x = (\d+) y = (\d+) \} spriteType = "(GFX_fb_(?:button|key)_\w+)"/g)];
    const keys=buttons.filter(b=>b[1].startsWith('key_')),old=buttons.filter(b=>!b[1].startsWith('key_'));
    assert.deepEqual(keys.map(b=>b[1]).sort(),old.map(b=>'key_'+b[1]).sort());
    const boxes=[];
    for(const [,id,x,y,sprite] of keys){
      const [kw,kh]=size(texture(sprite)),box=[+x,+y,+x+kw,+y+kh];
      assert.equal(rule(id,'click'),rule(id.slice(4),'click'),id);
      assert.ok(rule(id,'visible').startsWith('check_variable = { fb_os = 0 }'),id);
      // Below the card, inside the window.
      assert.ok(box[0]>=0&&box[1]>=56+476&&box[2]<=w&&box[3]<=h,id);
      // Compare and Replace take turns in one place.
      if(id!=='key_same')for(const [other,b] of boxes)
        assert.ok(box[2]<=b[0]||box[0]>=b[2]||box[3]<=b[1]||box[1]>=b[3],id+' on '+other);
      boxes.push([id,box]);
    }
  }
});
