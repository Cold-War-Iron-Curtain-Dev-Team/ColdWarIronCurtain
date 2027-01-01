'use strict';
// CWIC native target for the seven bundled application projects.
const fs=require('node:fs'),path=require('node:path'),A=require('./language'),R=require('../src/raster'),B=require('../src/binary');
const names=['calculator','editor','manager','control','factbook','atlas','media'];
const load=id=>A.compile(fs.readFileSync(path.join(__dirname,'apps',id+'.ct'),'utf8'));
function build({debug=false}={}){
  const output={},gui=[],script=[],gfx=[],fx=[],loc=[],defined=[],diagnostics=[];
  const apps=names.map(load),actions={};
  const palette=['#d6d5cd','#072e57','#ffffff','#182234','#b5c8d5'];
  function image(name,w,h,text,background=false){
    const s=R.surface(w,h);s.box(0,0,w,h,0);s.frame(0,0,w,h,3);
    if(background){s.box(2,2,w-4,25,1);s.text(9,8,2,2,text)}
    else{const scale=text.length*12+6<w&&h>21?2:1;s.text(Math.max(2,Math.floor((w-text.length*6*scale)/2)),Math.floor((h-scale*7)/2),scale,3,text)}
    const file='gfx/interface/hc_platform/'+name+'.png';
    output[file]=B.png(s,palette,1,R.rgba(s,palette),true);
    gfx.push('spriteType = { name = "GFX_'+name+'" texturefile = "'+file+'"'+(background?'':' effectFile = "gfx/FX/buttonstate.lua"')+' }');
    return 'GFX_'+name;
  }
  const set=(k,v)=>'set_variable = { hc_'+k+' = '+v+' } ';
  const eq=(k,v)=>'check_variable = { hc_'+k+' = '+v+' } ';
  const branch=(test,yes,no='')=>'if = { limit = { '+test+' } '+yes+' } '+(no?'else = { '+no+' } ':'');
  const flag=k=>'has_country_flag = hc_'+k+' ';
  const show=k=>'set_country_flag = hc_'+k+' ';
  const hide=k=>'clr_country_flag = hc_'+k+' ';
  function window(key,x,y,w,h,title,visible,fill,top=false){
    const id='hc_'+key,widgets=[],effects=[],triggers=[],props=[];
    if(!top)widgets.push('background = { name = "back" quadTextureSprite = "'+image(id,w,h,title,true)+'" }');
    function button(text,x,y,w,h,effect,when='',origin=''){
      const k='b'+effects.length,sprite=image(id+'_'+k,w,h,text);
      widgets.push('buttonType = { name = "'+k+'" spriteType = "'+sprite+'" position = { x = '+x+' y = '+y+' } clicksound = click_default }');
      if(when)triggers.push(k+'_visible = { '+when+' }');
      actions[key]??=[];actions[key].push({text,k,effect,when,visible});
      const event=origin||id+'.'+k;
      effects.push(k+'_click = { '+(debug?'log = "HC_EVENT '+event+'" '+set('line',Number(event.split(':')[1])||0):'')+effect+' }');
    }
    function label(text,x,y,w,h,when=''){
      const k='hc_text_'+loc.length;if(when)triggers.push(k+'_visible = { '+when+' }');loc.push(k+':0 "'+text+'"');
      widgets.push('instantTextboxType = { name = "'+k+'" position = { x = '+x+' y = '+y+' } font = "Main_14_black" text = "'+k+'" maxWidth = '+w+' maxHeight = '+h+' alwaystransparent = yes }');
    }
    function icon(k,x,y,sprite,when='',property=''){
      widgets.push('iconType = { name = "'+k+'" position = { x = '+x+' y = '+y+' } spriteType = "'+sprite+'" alwaystransparent = yes }');
      if(when)triggers.push(k+'_visible = { '+when+' }');
      if(property)props.push(k+' = { '+property+' }');
    }
    function hit(k,sprite,prop,when,effect){
      widgets.push('buttonType = { name = "'+k+'" position = { x = 0 y = 0 } spriteType = "'+sprite+'" }');
      props.push(k+' = { '+prop+' }');triggers.push(k+'_visible = { '+when+' }');
      effects.push(k+'_click = { '+effect+' }');
      actions[key]??=[];actions[key].push({text:k,k,effect,when,visible});
    }
    fill(button,label,icon,hit);
    if(!top)button('X',w-25,3,21,20,hide(key)+(key==='media'?set('playing',0):''));
    gui.push('containerWindowType = { name = "'+id+'" '+(top?'':'orientation = CENTER moveable = yes click_to_front = yes ')+'position = { x = '+x+' y = '+y+' } size = { width = '+w+' height = '+h+' }\n'+widgets.join('\n')+'\n}');
    script.push(id+' = { context_type = player_context window_name = "'+id+'" '+(top?'parent_window_token = top_bar ':'')+'ai_enabled = { always = no } visible = { is_ai = no '+visible+' } '+(props.length?'properties = { '+props.join(' ')+' } ':'')+(triggers.length?'triggers = {\n'+triggers.join('\n')+'\n}':'')+' effects = {\n'+effects.join('\n')+'\n} }');
  }
  const profiles=[['System 7','1991.5.13','hardware_IX'],['Mac OS 8','1997.7.26','hardware_XI'],['Mac OS 9','1999.10.23','hardware_XI'],['Windows 95','1995.8.24','hardware_XI']];
  const available=i=>'NOT = { date < '+profiles[i][1]+' } has_tech = '+profiles[i][2]+' ';
  const mode=key=>branch(flag('explore'),key('x'),key('c'));
  const reset=set('total',0)+set('entry',0)+set('operation',0)+set('fresh',1);
  const closeAll=['calc','note','drive','prefs','book','atlas','media'].map(hide).join('')+reset+
    ['os','error','color','mute','page','year','film','playing','previous','kind'].map(k=>set(k,0)).join('');
  const switchTo=(from,to)=>'hc_park_'+from+' = yes '+closeAll+'hc_mount_'+to+' = yes '+(to==='x'?show('explore'):hide('explore'));
  const preference=(name,index)=>mode(s=>set(name,'hc_'+s+name+index));
  const active='check_variable = { hc_os > 0 } ';
  const shell=flag('desk');
  window('launcher',1012,44,48,28,'','',button=>button('HC',0,0,48,28,branch(shell,hide('desk'),show('desk'))),true);
  window('desk',-535,-260,288,debug?412:369,'HyperCurtain',shell,(button,label,icon)=>{
    button('Campaign',10,38,130,28,branch(flag('explore'),switchTo('x','c')));
    button('Explore',146,38,130,28,branch('NOT = { '+flag('explore')+' } ',switchTo('c','x')));
    profiles.forEach(([name],i)=>button(name,10+i%2*136,75+Math.floor(i/2)*33,130,28,set('os',i+1)+preference('color',i)+preference('mute',i),'OR = { '+flag('explore')+available(i)+' }'));
    label('Exploration',12,144,114,22,flag('explore'));
    label('Campaign',12,144,114,22,'NOT = { '+flag('explore')+' }');
    profiles.forEach(([name],i)=>label(name,138,144,136,22,eq('os',i+1)));
    label('Select a machine',129,144,148,22,eq('os',0));
    label('Explore to use later computers.',12,191,260,36,eq('os',0));
    const launch=[show('calc'),branch(eq('kind',0),'hc_new_note = yes ',show('note')),show('drive'),show('prefs'),'hc_book_open = yes ','hc_atlas_open = yes ',show('media')];
    apps.forEach((app,i)=>button(app.title,10+i%2*136,173+Math.floor(i/2)*37,130,32,launch[i],active,app.id+':'+app.line));
    ['#147d83','#52667b','#265949'].forEach((color,i)=>{
      palette[4]=color;
      const name='hc_color'+i,s=R.surface(264,14);s.box(0,0,264,14,4);
      const file='gfx/interface/hc_platform/'+name+'.png';
      output[file]=B.png(s,palette,1,R.rgba(s,palette),true);
      gfx.push('spriteType = { name = "GFX_'+name+'" texturefile = "'+file+'" }');
      icon(name,12,335,'GFX_'+name,eq('color',i+1));
    });
    if(debug)label('DEBUG   Line [?hc_line|0]   Input [?hc_entry|0]',10,368,268,35);
  });
  const math=['add_to_variable','subtract_from_variable','multiply_variable','divide_variable'];
  const compute=branch(eq('fresh',0),branch(eq('operation',0),set('total','hc_entry'))+
    math.map((op,i)=>branch(eq('operation',i+1),i===3?branch('NOT = { '+eq('entry',0)+' }',op+' = { hc_total = hc_entry }',set('error',1)):op+' = { hc_total = hc_entry }')).join(''))+set('fresh',1)+set('entry','hc_total');
  fx.push('hc_evaluate = { '+compute+' }');
  window('calc',-180,-234,268,372,'Calculator',flag('desk')+flag('calc'),(button,label)=>{
    label('[?hc_entry]    Error [?hc_error|0]',12,44,245,30);
    const app=apps[0];
    for(const v of app.controls.filter(v=>v.type==='button')){
      const statement=app.handlers[v.id]?.body[0],call=statement?.expr,value=call?.args[0]?.literal;
      let action;
      if(call?.fn==='number'&&/^\d$/.test(value))action=branch(eq('fresh',1),set('entry',0)+set('fresh',0))+
        branch('check_variable = { hc_entry < 10000 }','multiply_variable = { hc_entry = 10 } add_to_variable = { hc_entry = '+value+' }');
      else if(call?.fn==='compute'&&['+','-','*','/','='].includes(value))action='hc_evaluate = yes '+set('operation','+-*/'.indexOf(value)+1);
      else if(call?.fn==='clear')action=reset+set('error',0);
      else throw Error('Unsupported calculator handler '+v.id);
      button(v.text,v.x,v.y+24,v.width,v.height,action,'','calculator:'+statement.line);
    }
    if(debug)label('Total [?hc_total]   Operator [?hc_operation|0]',12,338,244,26);
  });
  const api={window,fx,defined,loc,set,eq,branch,show,hide,flag,apps};
  require('./native-drive')(api);
  require('./native-library')(api);
  window('prefs',-100,30,330,176,'Control Panel',shell+flag('prefs'),(button,label)=>{
    for(const [i,c] of apps[3].controls.filter(v=>v.type==='button').entries()){
      const name=i<3?'color':'mute',value=i<3?i+1:Number(c.id==='mute');
      const action=mode(s=>profiles.map((_,j)=>branch(eq('os',j+1),set(s+name+j,value))).join(''))+set(name,value);
      button(c.text,i<3?10+i*104:10+(i-3)*156,i<3?42:87,i<3?99:150,32,action,'','control:'+apps[3].handlers[c.id].line);
    }
    label('Accent [?hc_color|0]     Mute [?hc_mute|0]',12,138,304,22);
  });
  diagnostics.push('Native limits: eight nodes per volume, ten name and 48 text characters, numeric game precision.','Use the on-screen keyboard. Playback uses three-second chapters. Audio already started plays to completion.');
  for(const [file,lines] of Object.entries({'interface/hc_platform.gui':['guiTypes = {',...gui,'}'],'interface/hc_platform.gfx':['spriteTypes = {',...gfx,'}'],'common/scripted_guis/hc_platform.txt':['scripted_gui = {',...script,'}'],'common/scripted_effects/hc_platform.txt':fx,'common/scripted_localisation/hc_platform.txt':defined,'localisation/english/hc_platform_l_english.yml':['\ufeffl_english:',...loc.map(l=>' '+l)]}))output[file]=lines.join('\n').replace(/[ \t]+$/gm,'').replace(/\r?\n/g,'\r\n')+'\r\n';
  return {output,diagnostics,actions};
}
module.exports={build};
if(require.main===module){
  const debug=process.argv.includes('--debug');
  const {output,diagnostics,actions}=build({debug});
  if(process.argv.includes('--smoke')){
    if(!debug)throw Error('Use --debug in an isolated test profile');
    output['common/on_actions/hc_probe.txt']=require('./native-qa')(actions);
  }
  const dir=process.argv[2];if(!dir||dir.startsWith('-'))throw Error('Pass an empty output directory');
  if(fs.existsSync(dir)&&fs.readdirSync(dir).length)throw Error('Use an empty directory');
  for(const [name,data] of Object.entries(output)){
    const file=path.join(dir,name);fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,data);
  }
  console.warn(diagnostics.join('\n'));console.log(Object.keys(output).length+' files');
}
