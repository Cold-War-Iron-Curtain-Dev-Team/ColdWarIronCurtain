'use strict';
// The test mod reuses generated click guards and effects. No desktop input.
const {page}=require('./native-library');
module.exports=function scenario(actions,reload=false){
  const events=[];
  function click(win,text,index=0){
    const entry=actions[win].filter(b=>b.text===text)[index];
    if(!entry)throw Error(win+' '+text);
    const guard=entry.visible+' '+entry.when;
    events.push(guard.trim()?'if = { limit = { '+guard+' } '+entry.effect+' } else = { log = "HCQA|BLOCKED|'+win+'.'+entry.k+'" }':entry.effect);
  }
  const windows=(...keys)=>keys.map(k=>'has_country_flag = hc_'+k+' ').join('');
  const check=values=>Object.entries(values).map(([k,v])=>'check_variable = { hc_'+k+' = '+v+' } ').join('');
  function test(key,values,extra=''){
    events.push('if = { limit = { '+check(values)+extra+' } log = "HCQA|PASS|'+key+'" } else = { log = "HCQA|FAIL|'+key+'|os=[?hc_os]|dir=[?hc_dir]|slot=[?hc_slot]|cursor=[?hc_pos]|status=[?hc_status]|page=[?hc_page]|entry=[?hc_entry]|chapter=[?hc_playing]" }');
  }
  const launch=name=>click('desk',name);
  const file=(name,index=0)=>click('drive',name,index);
  const note=(...chars)=>chars.forEach(ch=>click('note',ch));
  const calc=s=>[...s].forEach(ch=>click('calc',ch));
  const active=windows('desk','calc','book','atlas','media','drive','note','prefs');
  const saved={os:4,entry:42,page:page('country.USA'),year:1980,film:3,playing:2,mute:1,color:3,d1_type:2,d2_ch0:1,d2_ch10:2,d2_parent:1,d3_type:1,d3_ch0:3,d3_ch10:4,d3_parent:0,slot:2,ch0:1,ch10:2};
  if(!reload){
    click('launcher','HC');
    test('historical_lock',{os:0},'NOT = { '+actions.desk.find(a=>a.text==='Windows 95').when+' }');
    // Seed only the machine selection. Do not grant tech or change the date.
    events.push('set_variable = { hc_os = 4 }');
    launch('File Manager');file('Folder');note('F','Save');file('Open');
    file('New');note('A','Text','B','Save');
    test('created',{dir:1,d1_type:2,d2_type:1,d2_parent:1,d2_ch0:1,d2_ch10:2});
    file('Pick 2');file('Copy');file('Paste');file('Pick 3');file('Rename');note('C','Text','D','Save');
    test('copy_independent',{d2_ch10:2,d3_ch10:4,d3_ch0:3});
    file('Pick 3');file('Move');file('Up');file('Paste');
    test('move',{d3_parent:0,d2_parent:1});
    file('Pick 1');file('Move');file('Open');file('Paste');test('cycle_blocked',{status:5,d1_parent:0});
    file('Up');file('Pick 1');file('Copy');file('Paste');
    test('deep_copy',{d4_type:2,d5_parent:4,d5_ch10:2});
    for(let i=0;i<2;i++){file('Pick 1');file('Copy');file('Paste')}
    test('atomic_full',{status:2,d8_type:0,d7_parent:6});
    for(const i of [4,6]){file('Pick '+i);file('Delete');file('Delete')}
    test('recursive_delete',{d4_type:0,d5_type:0,d6_type:0,d7_type:0,d2_ch10:2});
    launch('Explore');launch('Mac OS 8');launch('File Manager');file('New');note('X','Text','Y','Save');
    test('exploration',{d1_ch0:24,d1_ch10:25,d2_type:0,os:2});
    launch('Control Panel');click('prefs','Ocean');launch('System 7');test('profile_change',{os:1,color:0});
    launch('Mac OS 8');test('profile_resume',{os:2,color:1});
    launch('Mac OS 9');test('mac9',{os:3,d1_ch10:25});
    launch('Windows 95');test('win95',{os:4,d1_ch10:25});
    launch('Campaign');test('mount_campaign',{os:0,d2_ch0:1,d2_ch10:2,d1_type:2});
    events.push('set_variable = { hc_os = 4 }');
    launch('File Manager');file('Open');file('Open',1);
    launch('Text Editor');launch('Calculator');calc('C12+');
    launch('World Factbook');click('book','USA');
    launch('World Atlas');click('atlas','1980');
    launch('Control Panel');click('prefs','Pine');click('prefs','Mute');
    launch('Media Player');click('media','Apollo 11');click('media','Chapter 2');
    test('seven_windows',{entry:12,total:12,operation:1,playing:2,year:1980},active);
    calc('30=');
    test('before_save',saved,active);
    events.push('set_country_flag = hc_qa_complete');
  }else{
    test('restored',saved,active+'has_country_flag = hc_qa_complete');
    click('book','X');test('independent_close',{year:1980,playing:2,entry:42},windows('calc','media','atlas')+'NOT = { has_country_flag = hc_book }');
    launch('World Factbook');test('book_resume',{page:page('country.USA')});
    click('atlas','1991');click('atlas','Map directory',5);
    test('atlas_to_factbook',{page:page('areas.1991'),year:1991,film:3,entry:42});
    click('media','Stop');test('media_stop',{playing:0,entry:42});
    click('media','Chapter 1');test('replay',{playing:1,film:3});
    calc('+8=');test('resume_calculation',{entry:50});
    note('E','Save');test('edit_after_reload',{d2_ch11:5,d3_ch10:4});
    launch('Explore');launch('Mac OS 8');launch('File Manager');file('Open');
    test('explore_restored',{ch0:24,ch10:25,color:1,d2_type:0});
    launch('Campaign');test('campaign_restored',{d2_ch10:2,d2_ch11:5,d3_ch10:4});
  }
  const phase=reload?'reload':'fresh';
  const guard=reload?'has_country_flag = hc_qa_complete NOT = { has_country_flag = hc_qa_reloaded }':'NOT = { has_country_flag = hc_qa_complete }';
  return 'on_actions = { on_daily_USA = { effect = { if = { limit = { '+guard+' } log = "HCQA|BEGIN|'+phase+'|[GetDateText]"\n'+events.join('\n')+'\n'+(reload?'set_country_flag = hc_qa_reloaded':'')+' log = "HCQA|END|'+phase+'|[GetDateText]" } } } }\n';
};
