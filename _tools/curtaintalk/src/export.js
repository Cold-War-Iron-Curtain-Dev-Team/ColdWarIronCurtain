'use strict';
const Exporter = ((L,R,B) => {
  const profile = {
    repo:'Cold-War-Iron-Curtain-Dev-Team/ColdWarIronCurtain', branch:'stock-market-dev',
    ref:'a878b4b9d3ff5a5adb9d951d784fa04e260ee206',
    open:'cwic_stock_open_finance_screen', enabled:'cwic_stock_enabled', ready:'cwic_stock_ready',
    tabs:{quotes:null, portfolio:'cwic_stock_click_portfolio', history:'cwic_stock_click_history'},
    // What LIVE TEXT prints and LIVE PLOT draws. `prepare` runs when the card is shown;
    // a % stands for the package's own prefix.
    sources:{
      date:{text:'[GetDateText]'},
      treasury:{text:'[?currentMoney|1]'},
      issues:{text:'[?global.cwic_stock_listed_slots^num|0]'},
      weeks:{text:'[?global.cwic_stock_history_count|0]'},
      asset:{text:'[GetCWICScreenSelected]'},
      quote:{text:'[?%_quote|3]',prepare:['set_variable = { %_quote = global.cwic_stock_quote^cwic_stock_screen_slot }']}
    },
    series:{selected:{array:'cwic_stock_chart_samples',prepare:['cwic_stock_screen_build_chart = yes']}}
  };
  function effectsFor(target) {
    if (!Object.hasOwn(profile.tabs,target)) throw new Error('Unknown CWIC target.');
    return [profile.open,profile.tabs[target]].filter(Boolean);
  }
  function times(card) {
    const points=new Set([0,card.duration]);
    for (const d of [...card.ops,...card.buttons,...(card.lives||[])]) {
      points.add(d.at);
      if (d.op==='fade') for (let i=1;i<=d.steps;i++) points.add(d.at+Math.ceil(i*d.ms/d.steps));
    }
    return [...points].sort((a,b)=>a-b);
  }
  function frames(stack,source) {
    if(stack.version===2)stack=(typeof module==='undefined'?Targets:require('./targets')).lower(stack,'frames');
    const files={[stack.name+'.ct']:source};
    const manifest={version:1,units:'ms',width:stack.width,height:stack.height,entry:stack.cards[0].name,cards:[]};
    const size=stack.cards.reduce((sum,c)=>sum+times(c).length,0);
    if (size>512) throw new Error('Frame export allows up to 512 cue points. Split this stack first.');
    for (const card of stack.cards) {
      const frames=times(card).map(at=>{
        const file=card.name+'/'+String(at).padStart(6,'0')+'.png';
        files[file]=B.png(R.render(stack,card,at),L.palettes[stack.palette]);
        return {at,file};
      });
      manifest.cards.push({name:card.name,duration:card.duration,frames,buttons:card.buttons,next:card.next});
    }
    files['timeline.json']=JSON.stringify(manifest,null,2)+'\n';
    return files;
  }

  // CWIC consumes static, clickable cards. Millisecond cues are deliberately
  // absent from native scripts and remain available in the independent frame pack.
  function cwic(stack,source) {
    if(stack.version===2)stack=(typeof module==='undefined'?Targets:require('./targets')).lower(stack,'cwic');
    const id='ct_'+stack.name, root='Cold War Iron Curtain/', art='gfx/interface/curtaintalk/'+stack.name+'/';
    const files={}, palette=L.palettes[stack.palette], used=new Set();
    const gui=['guiTypes = {'], gfx=['spriteTypes = {'], script=['scripted_gui = {'], effects=[];
    const prefix=c=>id+'_card_'+c.name;
    const clear=id+'_stop', start=id+'_start';
    const flags=stack.cards.map(c=>'  clr_country_flag = '+prefix(c));
    effects.push(clear+' = {',...flags,'}', '',start+' = {','  '+clear+' = yes','  set_country_flag = '+prefix(stack.cards[0]),'}');
    function sprite(name,s,button=false) {
      const file=art+name+'.png';
      files[root+file]=B.png(s,palette,2,R.rgba(s,palette,2));
      gfx.push('  spriteType = {','    name = "GFX_'+name+'"','    textureFile = "'+file+'"');
      if (button) gfx.push('    effectFile = "gfx/FX/buttonstate.lua"');
      gfx.push('  }');
    }
    for (const c of stack.cards) {
      const name=prefix(c);
      // The final fully lit composition, before any fade to black.
      const artboard=R.render(stack,c,c.duration,{backgroundOnly:true,noFade:true});
      const panel=R.surface(stack.width,stack.height+20);
      panel.pixels.set(artboard.pixels);
      panel.box(0,stack.height,stack.width,20,1);
      sprite(name,panel);
      gui.push('  containerWindowType = {','    name = "'+name+'"','    position = { x = 5 y = 78 }',
        '    size = { width = '+panel.width*2+' height = '+panel.height*2+' }',
        '    background = { name = "Background" quadTextureSprite = "GFX_'+name+'" }');
      const controls=[...c.buttons];
      if (c.next && c.next.type!=='close') controls.push({x:2,y:stack.height+2,w:68,h:16,text:'Continue >',action:c.next});
      controls.push({x:stack.width-48,y:stack.height+2,w:46,h:16,text:'Close',action:{type:'close'}});
      const triggers=[],clicks=[];
      controls.forEach((b,i)=>{
        const key=id+'_btn_'+i+'_'+c.name, a=b.action, tile=R.surface(b.w,b.h);
        tile.button({...b,x:0,y:0});
        sprite(key,tile,true);
        gui.push('    buttonType = {','      name = "'+key+'"','      position = { x = '+b.x*2+' y = '+b.y*2+' }',
          '      spriteType = "GFX_'+key+'"','      clicksound = click_default','    }');
        clicks.push('      '+key+'_click = {','        '+clear+' = yes');
        if (a.type==='go') clicks.push('        set_country_flag = '+id+'_card_'+a.target);
        if (a.type==='open') {
          used.add(a.target);
          triggers.push('      '+key+'_click_enabled = { '+profile.enabled+' = yes has_global_flag = '+profile.ready+' }');
          for(const effect of effectsFor(a.target)) clicks.push('        '+effect+' = yes');
        }
        clicks.push('      }');
      });
      gui.push('  }');
      script.push('  '+name+' = {','    ai_enabled = { always = no }','    context_type = player_context',
        '    window_name = "'+name+'"','    visible = { has_country_flag = '+name+' }');
      if (triggers.length) script.push('    triggers = {',...triggers,'    }');
      script.push('    effects = {',...clicks,'    }','  }');
    }
    const write=(path,lines)=>{ files[root+path]=lines.join('\r\n')+'\r\n'; };
    write('interface/'+id+'.gui',[...gui,'}']);
    write('interface/'+id+'.gfx',[...gfx,'}']);
    write('common/scripted_guis/'+id+'.txt',[...script,'}']);
    write('common/scripted_effects/'+id+'.txt',effects);
    // No automatic on-action or edits to the host Finance GUI. Test with the console.
    const ns=id+'_debug';
    const events=['add_namespace = '+ns];
    for (const [i,action] of [start,clear].entries()) {
      events.push('', 'country_event = {', '  id = '+ns+'.'+(i+1), '  hidden = yes',
        '  is_triggered_only = yes', '  immediate = { '+action+' = yes }', '}');
    }
    write('events/'+ns+'.txt',events);
    files[stack.name+'.ct']=source;
    files['README.txt']=[
      'CurtainTalk '+(stack.stateCount!==undefined?'0.3':'0.1')+'   /   '+stack.name+'   /   CWIC click-through prototype',
      ...(stack.stateCount!==undefined?stack.warnings.map(w=>'Line '+w.line+' - '+w.message):[]),
      '',
      'Use an isolated test checkout. No automatic launcher or on-action is installed.',
      'Copy the contents of Cold War Iron Curtain into the mod of the same name on a disposable branch.',
      'After starting a test campaign, close Finance. In the game console use event '+ns+'.1 to open.',
      'Use event '+ns+'.2 to reset. Remove events/'+ns+'.txt before shipping.',
      'For an alternative country-scoped test decision, call '+start+' = yes',
      'Close with the footer or call '+clear+' = yes before switching to another interface.',
      'Check error.log, card order, each button, close and reopen, saved flags and the appearance at your UI scale.',
      'Each card is a still. Continue replaces automatic exits. WAIT and FADE play only in HyperCurtain and the frame data.',
      'The panel uses the Finance origin (5, 78). Do not launch on top of an already open Finance window.',
      'Text is baked into the art. This sample has no localization.',
      ...(used.size ? ['','Requires '+profile.repo+' / '+profile.branch+' at '+profile.ref+' or compatible.',
        'OPEN requires '+profile.enabled+' and global flag '+profile.ready+'.',
        ...[...used].map(t=>t+' -> '+effectsFor(t).join(' -> '))] : ['No stock market effects are required.']),
      '', 'Generated for review. No in-game validation has been performed.'
    ].join('\r\n')+'\r\n';
    return files;
  }
  return {cwic,frames,times,profile,effectsFor};
})(typeof module === 'undefined' ? Language : require('./language'),
   typeof module === 'undefined' ? Raster : require('./raster'),
   typeof module === 'undefined' ? Binary : require('./binary'));
if (typeof module !== 'undefined') module.exports = Exporter;
