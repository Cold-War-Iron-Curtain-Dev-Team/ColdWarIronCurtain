'use strict';
// Slots are stable node IDs. Parent 0 is root. A paste stages every destination
// before writing any node, so full disks and cyclic moves leave the tree intact.
module.exports=function drive({window,fx,defined,loc,set,eq,branch,show,hide,flag,apps}){
  const count=8, nameSize=10, capacity=58;
  const ids=Array.from({length:count},(_,i)=>i+1);
  const chars=Array.from({length:capacity},(_,i)=>i);
  const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .-';
  const all=fn=>ids.map(fn).join('\n');
  const dispatch=(k,fn)=>all(i=>branch(eq(k,i),fn(i)));
  const copy=(a,b,keys)=>keys.map(k=>set(b+k,'hc_'+a+k)).join('');
  const glyphs=chars.map(i=>'ch'+i),fields=['type','parent','pos',...glyphs];
  const zero=keys=>keys.map(k=>set(k,0)).join('');
  const call=k=>'hc_'+k+' = yes ';
  const effect=(key,body)=>fx.push('hc_'+key+' = {\n'+body+'\n}');
  const not=t=>'NOT = { '+t+' } ';
  const add=(k,v)=>'add_to_variable = { hc_'+k+' = '+v+' } ';
  const file=i=>'d'+i+'_';
  const empty=i=>eq(file(i)+'type',0);
  const inside=i=>eq(file(i)+'parent','hc_dir');
  const read=i=>set('slot',i)+copy(file(i),'',['pos',...glyphs])+show('note');
  const close=hide('note')+set('slot',0)+zero(['pos',...glyphs]);
  for(const [i,ch] of [...alphabet].entries())loc.push('hc_glyph_'+i+':0 "'+ch+'"');
  loc.push('hc_blank:0 ""','hc_dir_label:0 "Folder"','hc_doc_label:0 "Note"');
  function letters(prefix,from,to){
    return chars.slice(from,to).map(i=>{
      const key='HCChar'+prefix+i;
      defined.push('defined_text = { name = '+key+'\n'+[...alphabet].map((_,k)=>'text = { trigger = { '+eq(prefix+'ch'+i,k+1)+' } localization_key = hc_glyph_'+k+' }').join('\n')+'\ntext = { localization_key = hc_blank } }');
      return '['+key+']';
    }).join('');
  }
  // Separate persistent volumes and working buffers for exploration and campaign.
  const saved=['kind','dir','slot','pos','pick','clip','move',...glyphs];
  for(const scope of ['x','c']){
    effect('park_'+scope,copy('',scope+'_',saved)+all(i=>copy(file(i),scope+file(i),fields)));
    effect('mount_'+scope,copy(scope+'_','',saved)+all(i=>copy(scope+file(i),file(i),fields)));
  }
  effect('insert',chars.slice().reverse().map(i=>branch(eq('pos',i)+(i>=nameSize?eq('kind',1):''),set('ch'+i,'hc_key')+set('pos',i+1))).join('\n'));
  effect('erase',chars.map(i=>branch(eq('pos',i+1),set('ch'+i,0)+set('pos',i))).join('\n'));
  effect('free',set('free',0)+all(i=>branch(eq('free',0)+empty(i),set('free',i))));
  effect('select',dispatch('pick',i=>read(i)+set('kind','hc_'+file(i)+'type')));
  effect('save',branch(not(eq('ch0',0)),
    branch(eq('slot',0),call('free')+set('slot','hc_free')+dispatch('slot',i=>set(file(i)+'parent','hc_dir')))+
    branch(eq('slot',0),set('status',2),dispatch('slot',i=>copy('',file(i),['pos',...glyphs])+set(file(i)+'type','hc_kind'))+dispatch('slot',i=>branch(inside(i),set('pick',i),set('pick',0)))+set('status',1)),
    set('status',3)));
  // Mark descendants to implement deletion, move validation and deep copies.
  effect('mark',set('need',0)+set('space',0)+all(i=>set('mark'+i,0)+set('target'+i,0)+branch(eq('clip',i),set('mark'+i,1)))+
    ids.map(()=>all(i=>branch(not(empty(i))+not(eq('mark'+i,1))+'OR = { '+all(j=> 'AND = { '+eq(file(i)+'parent',j)+eq('mark'+j,1)+' } ')+' } ',set('mark'+i,1)))).join('\n')+
    all(i=>branch(eq('mark'+i,1),add('need',1))+branch(empty(i),add('space',1))));
  effect('delete',branch(not(eq('pick',0))+eq('confirm','hc_pick'),
    set('clip','hc_pick')+call('mark')+all(i=>branch(eq('mark'+i,1),zero(fields.map(k=>file(i)+k))+branch(eq('slot',i),close)))+
    zero(['clip','pick','confirm','status']),set('confirm','hc_pick')+set('status',4)));
  // Allocate from the old free set, then translate each internal parent ID.
  for(const i of ids){
    effect('clone'+i,call('free')+set('target'+i,'hc_free')+dispatch('free',j=>copy(file(i),file(j),fields)));
    effect('relink'+i,set('parent','hc_dir')+branch(not(eq('clip',i)),all(j=>branch(eq(file(i)+'parent',j),set('parent','hc_target'+j))))+
      dispatch('target'+i,j=>set(file(j)+'parent','hc_parent')));
  }
  effect('paste',branch(not(eq('clip',0)),call('mark')+
    branch('OR = { '+all(i=>'AND = { '+eq('dir',i)+eq('mark'+i,1)+' } ')+' } ',set('status',5),
      branch(eq('move',1),dispatch('clip',i=>set(file(i)+'parent','hc_dir'))+zero(['clip','status','pick']),
        branch('check_variable = { hc_need > hc_space } ',set('status',2),
          all(i=>branch(eq('mark'+i,1),call('clone'+i)))+all(i=>branch(eq('mark'+i,1),call('relink'+i)))+zero(['clip','status','pick'])))),set('status',6)));
  const messages=['Ready','Saved','Drive full','Name required','Press Delete again','Invalid destination','Choose Copy or Move','Clipboard ready'];
  defined.push('defined_text = { name = HCStatus '+messages.map((msg,i)=>{loc.push('hc_status_'+i+':0 "'+msg+'"');return 'text = { trigger = { '+eq('status',i)+' } localization_key = hc_status_'+i+' }'}).join('\n')+' }');
  window('note',50,-202,412,395,'Text Editor',flag('desk')+flag('note'),(button,label)=>{
    label('Name   '+letters('',0,10),12,35,380,24);
    label(letters('',10,34),12,61,390,24);label(letters('',34,58),12,84,390,24);
    [...alphabet].forEach((ch,i)=>button(ch===' '?'_':ch,8+i%10*40,113+Math.floor(i/10)*36,36,32,set('key',i+1)+call('insert')));
    button('Name',8,265,70,30,set('pos',0));button('Text',84,265,70,30,set('pos',10),eq('kind',1));
    button('Erase',160,265,70,30,call('erase'));button('Clear',236,265,72,30,zero(['pos',...glyphs]));
    button('Save',314,265,86,30,call('save'),'','editor:'+apps[1].handlers.save.line);
    button('Files',10,310,100,30,show('drive'));button('New',120,310,90,30,call('new_note'));
    label('ID [?hc_slot|0]    Cursor [?hc_pos|0] / 58',13,352,210,25);label('[HCStatus]',230,352,175,25);
  });
  for(const type of ['note','folder'])effect('new_'+type,close+set('kind',type==='note'?1:2)+show('note')+zero(['confirm','status']));
  window('drive',-210,-184,405,436,'File Manager',flag('desk')+flag('drive'),(button,label)=>{
    label('Folder [?hc_dir|0]    Selected [?hc_pick|0]    Clipboard [?hc_clip|0]',10,36,390,21);
    const navigate=zero(['pick','confirm','status']);
    for(const i of ids){
      const prefix=file(i),visible=inside(i)+not(empty(i)),y=62+(i-1)*32;
      defined.push('defined_text = { name = HCType'+i+' text = { trigger = { '+eq(prefix+'type',2)+' } localization_key = hc_dir_label } text = { localization_key = hc_doc_label } }');
      button('Pick '+i,8,y,72,28,set('pick',i)+zero(['confirm','status']),visible);
      label('[HCType'+i+']   '+letters(prefix,0,10),88,y+5,220,23,visible);
      button('Open',317,y,78,28,branch(eq(prefix+'type',2),set('dir',i)+navigate,set('pick',i)+call('select')),visible);
    }
    const commands=[
      ['New',call('new_note')],['Folder',call('new_folder')],
      ['Up',set('old','hc_dir')+dispatch('old',i=>set('dir','hc_'+file(i)+'parent'))+navigate],
      ['Rename',call('select')+set('pos',0)],['Move',set('clip','hc_pick')+set('move',1)+set('status',7)],
      ['Copy',set('clip','hc_pick')+set('move',0)+set('status',7)],['Delete',call('delete')],['Paste',call('paste')]
    ];
    commands.forEach(([text,action],i)=>button(text,8+(i%4)*98,325+Math.floor(i/4)*37,93,32,action,
      i>=3&&i<=6?not(eq('pick',0)):'','manager:'+(apps[2].handlers['b'+i]?.line||apps[2].line)));
    label('[HCStatus]',10,404,352,24);
  });
};
