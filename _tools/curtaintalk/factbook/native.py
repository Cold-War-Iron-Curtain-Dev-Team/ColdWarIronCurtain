"""Lower the publication into HOI4's player-context scripted GUI runtime."""
from pages import *
import sys,hashlib,packard_bell
# The window has room for the largest machine. The Macintosh art is placed so every card shares one spot.
SCREEN=packard_bell.SCREEN
MAC=(SCREEN[0]-120,SCREEN[1]-34)
layout=json.loads((HERE/'layout.json').read_text(encoding='utf8'))
ids={key:i+1 for i,key in enumerate(layout)}
themes=['win95','mac8','mac9']
actions=['desktop','restart','resume','mode','play1','play2','cc','replay',*themes]
tags=['self']+[r['tag'] for r in ART.values() if r['id'].startswith('country.')]
filmkeys=list(FILMS)
sizes={k:max(len(row.get(k,[])) for row in layout.values()) for k in SIZES}
def dest(s):
    if s.startswith('!'):return -1-actions.index(s[1:])
    if s.startswith('+'):return 10000+ids[s[1:]]
    if s.startswith('live.'):return 20000+tags.index(s[5:])
    return ids[s]
def setv(k,v):return 'set_variable = { fb_'+k+' = '+str(v)+' } '
def get(k):return 'fb_'+k
def check(k,v,op='='):return 'check_variable = { fb_'+k+' '+op+' '+str(v)+' } '
def cond(test,yes,no=''):
    return 'if = { limit = { '+test+'} '+yes+'} '+('else = { '+no+'} ' if no else '')
def choose(opts,default=''):
    return ' '.join(('else_' if i else '')+cond(test,op) for i,(test,op) in enumerate(opts))+('else = { '+default+'} ' if default else '')
def tree(data,key):
    if len(data)==1:return data[0][1]+'\n'
    mid=len(data)//2
    return cond(check(key,data[mid][0],'<'),tree(data[:mid],key),tree(data[mid:],key))
def call(f,p):return 'cwic_fb_'+f+'_'+p+' = yes '
def flag(s):return 'has_country_flag = cwic_fb_'+s+' '
def raised(s):return 'set_country_flag = cwic_fb_'+s+' '
def clear(s):return 'clr_country_flag = cwic_fb_'+s+' '
def toggle(s):return cond(flag(s),clear(s),raised(s))
fx=[];gfx=[];loc=[];keys={};gui=[];sg=[];assets=[]
def effect(name,body):
    if '$P$' in body:
        for pane in ('m','c'):effect(name+'_'+pane,body.replace('$P$',pane))
        return
    fx.append('cwic_fb_'+name+' = {\n  '+body+'\n}\n')
def defined(key,cases,fallback):
    loc.append('defined_text = {\n  name = '+key+'\n'+''.join('  text = { trigger = { '+cond+'} localization_key = '+value+' }\n' for cond,value in cases)+'  text = { localization_key = '+fallback+' }\n}')
def sprite(s,file,n=1,fps=None):
    typ='spriteType' if not fps else 'frameAnimatedSpriteType'
    opts=' noOfFrames = '+str(n) if n>1 else ''
    if fps:opts+=' animation_rate_fps = '+str(fps)+' looping = no play_on_show = yes pause_on_loop = 0.0 transparencecheck = yes'
    gfx.append('  '+typ+' = { name = "GFX_fb_'+s+'" texturefile = "gfx/interface/cwic_factbook/'+file+'.png"'+opts+' }')
def emit_effects():
    # Storing the IDs of the links on the displayed page avoids a full-text scan per click.
    p='$P$';z=p+'_';cur=z+'id';lines=[]
    for id,row in layout.items():
        i=ids[id]-1
        s=setv(z+'fx',list(BOOK['transitions']).index(transition_type(id))+1)+setv(z+'sheet',i//8+1)+setv(z+'frame',i%8+1)
        for kind,spots in row.items():
            for j,(x,y,t) in enumerate(spots):
                k=z+kind+str(j)
                s+=setv(k+'x',x+SCREEN[0])+setv(k+'y',y+SCREEN[1])+setv(k,dest(t))
        for kind in SIZES:
            if row.get(kind):s+=setv(z+kind,len(row[kind]))
        if id.startswith(('film.','audio.')):
            s+=setv(z+'film',filmkeys.index(id.split('.')[1])+1)+setv(z+'sound',int(id.startswith('audio.')))
        if id.startswith('guide.'):s+='set_variable = { cwic_encyclopedia_bookmark = '+str(ART[id.split(':')[0]]['legacy'])+' } '
        if id in ART:s+=setv(z+'resume',ids[id])
        lines.append((i+1,s))
    effect('paint',toggle(z+'reveal')+setv(z+'playing',0)+setv(z+'film',0)+''.join(setv(z+k,0) for k in SIZES)+'\n'+tree(lines,cur))
    effect('back_push',''.join(setv(z+'b'+str(i),get(z+'b'+str(i-1))) for i in range(6,1,-1))+setv(z+'b1',get(cur)))
    for d,o in [('b','f'),('f','b')]:
        body=''.join(setv(z+o+str(i),get(z+o+str(i-1))) for i in range(6,1,-1))+setv(z+o+'1',get(cur))
        body+=setv(cur,get(z+d+'1'))+''.join(setv(z+d+str(i),get(z+d+str(i+1))) for i in range(1,6))+setv(z+d+'6',0)+call('paint',p)
        effect(d,clear('boot')+cond(check(z+d+'1',0,'>'),body))
    effect('go',cond(check(cur,'fb_to','='),'# already displayed\n',cond(check(cur,0,'>'),call('back_push',p))+''.join(setv(z+'f'+str(i),0) for i in range(1,7))+setv(cur,'fb_to'))+call('paint',p))
    effect('reset_comparison',clear('compare')+setv('c_id',0)+setv('c_playing',0)+''.join(setv('c_'+d+str(i),0) for d in 'bf' for i in range(1,7)))
    effect('replace',setv('to','fb_c_id')+setv('m_target','fb_c_target')+call('go','m')+'cwic_fb_reset_comparison = yes ')
    effect('swap',''.join(setv('tmp','fb_c_'+k)+setv('c_'+k,'fb_m_'+k)+setv('m_'+k,'fb_tmp') for k in ['id','resume','target']+[d+str(i) for d in 'bf' for i in range(1,7)])+call('paint','m')+call('paint','c'))
    effect('start',toggle('alt')+raised('boot')+choose([(check('os',i),raised(t)+'scoped_sound_effect = '+BOOK['themes'][i]['boot']+' ') for i,t in enumerate(themes)]))
    effect('first',choose([(check('os',i)+'NOT = { '+flag(t)+'} ','cwic_fb_start = yes ') for i,t in enumerate(themes)]))
    effect('open',raised('open')+cond('NOT = { '+flag('installed')+'} ',raised('installed')+setv('os',0)+cond('has_country_flag = cwic_encyclopedia_seen ',raised('mac8'))+
        choose([('check_variable = { cwic_encyclopedia_bookmark = '+str(a['legacy'])+' } ',setv('m_id',ids[a['id']])) for a in ART.values() if a.get('legacy')],setv('m_id',ids['home'])))+
        call('paint','m')+cond(flag('compare'),call('paint','c'))+'cwic_fb_first = yes ')
    effect('close',clear('open')+clear('boot')+setv('m_playing',0)+setv('c_playing',0))
    effect('toggle',cond('cwic_encyclopedia_active = yes ','cwic_encyclopedia_close = yes ')+cond(flag('open'),'cwic_fb_close = yes ','cwic_fb_open = yes '))
    effect('resume',cond(check('m_resume',0,'>'),setv('to','fb_m_resume'),setv('to',ids['home']))+call('go','m'))
    effect('play',toggle(z+'turn')+setv(z+'playing',get(z+'chapter'))+choose([(check(z+'film',i+1)+check(z+'chapter',j),'scoped_sound_effect = cwic_fb_'+key+str(j)+' ') for i,key in enumerate(filmkeys) for j in [1,2]]))
    nav=[(check('to',19999,'>'),setv(z+'target','fb_to')+setv('to',ids['live'])+call('go',p)),
         (check('to',10000,'>'),'subtract_from_variable = { fb_to = 10000 } '+cond(flag('same'),call('go',p),raised('compare')+call('go','c'))),
         (check('to',0,'>'),call('go',p))]
    def action(k,v):nav.append((check('to',dest('!'+k)),v))
    for i,t in enumerate(themes):action(t,setv('os',i)+'cwic_fb_resume = yes cwic_fb_first = yes ')
    action('desktop',choose([(check('os',i),setv('to',ids['desk.'+t])) for i,t in enumerate(themes)])+call('go',p))
    action('mode',toggle('same'))
    action('resume','cwic_fb_resume = yes ')
    action('restart','cwic_fb_resume = yes cwic_fb_start = yes ')
    for j in [1,2]:action('play'+str(j),setv(z+'chapter',j)+call('play',p))
    action('replay',cond(check(z+'chapter',0),setv(z+'chapter',1))+call('play',p))
    action('cc',toggle('no_cc'))
    effect('route',clear('boot')+choose(nav))
    effect('budget','cwic_fb_open = yes '+setv('to',ids['guide.budget'])+call('go','m'))
    effect('museum','clr_country_flag = CWIC_News_Open cwic_fb_open = yes '+setv('to',ids['list.Museum'])+call('go','m'))
    effect('country',choose([('original_tag = '+t+' ','ROOT = { cwic_fb_open = yes '+setv('to',ids['country.'+t])+call('go','m')+'} ') for t in tags[1:]],'ROOT = { cwic_fb_open = yes } '))

# Encode the transition as an animated overlay. Every strip ends fully transparent.
def transition_type(id):
    if id in TOUR:return 'tour'
    if id.startswith('desk.'):return 'desktop'
    if id.startswith(('atlas.','areas.')):return 'atlas'
    if id.startswith(('film.','photo.','audio.')):return 'media'
    return id if id in BOOK['transitions'] else 'article'
def transitions():
    y,x=np.mgrid[:476,:620]
    for name,info in BOOK['transitions'].items():
        if not info['ms']:continue
        n=7
        strip=Image.new('RGBA',(620*n,476))
        kind=info['kind']
        masks={'blinds':(y%28)/28,'wipe':x/620,'slide':x/620,'iris':np.hypot(x-310,y-238)/391,
               'zoom':np.maximum(abs(x-310)/310,abs(y-238)/238),'barn':abs(x-310)/310,
               'checkerboard':((x//31+y//28)%2+(y%28)/28)/2,
               'dissolve':((x//5*3147+y//5*9403+(x//5)*(y//5)*59)%991)/991}
        for i in range(n-1):
            alpha=Image.fromarray((masks[kind]>=i/(n-1)).astype('uint8')*255) if kind in masks else Image.new('L',(620,476),int(255*(1-i/(n-1))))
            cover=Image.new('RGB',(620,476),'#14151a')
            cover.putalpha(alpha);strip.paste(cover,(620*i,0))
        strip.save(UI/('fx_'+name+'.png'),optimize=True)
        sprite('fx_'+name,'ui/fx_'+name,n,round(6000/info['ms'],3))
def resources():
    transitions()
    # The shell takes hold of the mouse for whichever machine is drawn over it. Only the part that
    # all three cover is opaque.
    solid=np.asarray(Image.open(UI/'case_win95.png').convert('RGBA'))[:,:,3]>0
    solid[MAC[1]:MAC[1]+594,MAC[0]:MAC[0]+860]=True
    shell=np.zeros((packard_bell.H,packard_bell.W,4),'uint8');shell[solid]=(190,184,172,1)
    shell[40:580,140:812,3]=255
    Image.fromarray(shell).save(UI/'monitor.png',optimize=True);sprite('monitor','ui/monitor')
    for i in range((len(layout)+7)//8):
        for suffix in ['','c']:sprite('page'+str(i+1)+suffix,'pages/%03d'%i+suffix,8)
    for k,size in SIZES.items():
        Image.new('RGBA',size,(244,238,210,1)).save(UI/(k+'.png'))
        sprite(k,'ui/'+k)
    for k,name in dict(home='Home',desk='Desktop',back='‹ Back',forward='Next ›',index='Index',media='Media',preferences='Settings',close='Close',swap='Swap',replace='Replace',restart='Restart',finance='Budget',country='Dossier',museum='Museum',same='Replace',new='Compare',tour='Tour',atlas='Atlas',timeline='Timeline',nations='Nations',live='Live',resume='Resume',pin='Pin page',pinned='Pinned').items():
        im=Image.new('RGB',(72,30));d=ImageDraw.Draw(im)
        bevel(d,0,0,72,30,'#dddcd6');label(d,36,14,name,12,INK,'b','mm')
        im.save(UI/('button_'+k+'.png'))
        sprite('button_'+k,'ui/button_'+k)
        if k in ('finance','country'):continue
        packard_bell.key(name).save(UI/('key_'+k+'.png'),optimize=True)
        sprite('key_'+k,'ui/key_'+k)
    for os in ['win95','mac9']:
        sprite(os,'ui/case_'+os)
        for alt in ['a','b']:sprite('startup_'+os+alt,'ui/startup_'+os,19,2)
    for key in FILMS:
        for j in ['1','2']:
            name=key+j
            for alt in ['a','b']:
                for suffix in ['','_classic']:sprite(name+alt+suffix,'film/'+name+suffix,36,12)
            sound='cwic_fb_'+name
            assets.append('soundeffect = { name = '+sound+' sounds = { sound = '+sound+' } volume = 1.0 }\nsound = { name = "'+sound+'" file = "cwic_factbook/'+name+'.wav" }')
    assets.insert(0,'category = { name = "Effects" soundeffects = { '+' '.join('cwic_fb_'+k+str(i) for k in filmkeys for i in (1,2))+' } }')
    for t in tags:
        scope='ROOT' if t=='self' else t
        keys['FB_Live_'+t]='§Y'+('Player' if t=='self' else t)+'§!     ['+scope+'.GetName]\\n\\nLeader     ['+scope+'.GetLeader]\\n\\nAlliance     ['+scope+'.GetFactionName]\\n\\n[GetDateText]'
        keys['FB_Absent_'+t]=t+'   /   This country is absent from the current campaign.\\n\\nUse the historical atlas or the scenario records to continue.'
    keys['FB_Empty']=' '
    for key,m in FILMS.items():
        for i,caption in enumerate(m['captions']):keys['FB_'+key+str(i+1)]=caption
def widget(k,name,x,y,art,more=''):
    return '    '+k+'Type = { name = "'+name+'" position = { x = '+str(x)+' y = '+str(y)+' } spriteType = "GFX_'+art+'" '+more+' }'
def window(p):
    z=p+'_';primary=p=='m'
    name='cwic_fb_'+p;body=[];props=[];triggers=[];clicks=[]
    def show(id,test):triggers.append('      '+id+'_visible = { '+test+'}')
    def click(id,effect):clicks.append('      '+id+'_click = { '+effect+'}')
    def prop(id,s):props.append('      '+id+' = { '+s+' }')
    # Positions are given on the 696 x 596 Quadra. Its card starts at 38,34.
    ox,oy=SCREEN[0]-38,SCREEN[1]-34
    def icon(id,x,y,key,test=None):
        body.append(widget('icon',id,x+ox,y+oy,key,'alwaystransparent = yes'))
        if test:show(id,test)
    def textbox(id,x,y,w,h,key,test):
        body.append('    instantTextBoxType = { name = "'+id+'" position = { x = '+str(x+ox)+' y = '+str(y+oy)+' } font = "hoi_16mbs" maxWidth = '+str(w)+' maxHeight = '+str(h)+' text = "['+key+']" format = left }')
        show(id,test)
    def button(id,x,y,slot,act,test='',quadra=False):
        """A Macintosh button and its key on the Packard Bell's bar. The Quadra has only the first row."""
        body.append(widget('button',id,x+ox,y+oy,'fb_button_'+id))
        click(id,act)
        show(id,('NOT = { '+check('os',0)+'} ' if quadra else check('os',2))+test)
        row,j=slot
        body.append(widget('button','key_'+id,packard_bell.ROWS[row][0]+packard_bell.KEY[0]*j,packard_bell.ROWS[row][1],'fb_key_'+id))
        click('key_'+id,act)
        show('key_'+id,check('os',0)+test)
    for i,(x,y,art) in enumerate([(0,0,'fb_win95'),(MAC[0]+82,MAC[1],'cwic_encyclopedia_monitor'),(*MAC,'fb_mac9')]):
        icon(themes[i],x-ox,y-oy,art,check('os',i))
    cases=[(check(z+'sheet',i+1)+(check('os',1) if suffix else ''),'GFX_fb_page'+str(i+1)+suffix) for i in range((len(layout)+7)//8) for suffix in ['c','']]
    defined('FBPage'+p,cases,'GFX_fb_page1')
    icon('paper',38,34,'fb_page1')
    prop('paper','image = "[FBPage'+p+']" frame = fb_'+z+'frame')
    for k,n in sizes.items():
        for i in range(n):
            id=k+str(i);v=z+id
            body.append(widget('button',id,0,0,'fb_'+k))
            prop(id,'x = fb_'+v+'x y = fb_'+v+'y')
            show(id,check(z+k,i,'>'))
            click(id,setv('to',get(v))+call('route',p))
    live=[]
    for i,t in enumerate(tags):
        test=check(z+'target',20000+i)
        if i:live.append((test+t+' = { exists = no } ','FB_Absent_'+t))
        live.append((test,'FB_Live_'+t))
    defined('FBLive'+p,live,'FB_Live_self')
    textbox('live_details',76,212,540,190,'FBLive'+p,check(z+'id',ids['live']))
    sub=[]
    for i,key in enumerate(filmkeys):
        for j in (1,2):
            test=check(z+'film',i+1)+check(z+'playing',j)
            sub.append((test,'FB_'+key+str(j)))
            for alt in ['a','b']:
                for suffix in ['','_classic']:
                    nm=key+str(j)+alt+suffix
                    icon(nm,64,126,'fb_'+nm,test+check(z+'sound',0)+(flag(z+'turn') if alt=='b' else 'NOT = { '+flag(z+'turn')+'} ')+(check('os',1) if suffix else 'NOT = { '+check('os',1)+'} '))
    defined('FBSubtitle'+p,sub,'FB_Empty')
    textbox('subtitles',66,403,553,47,'FBSubtitle'+p,check(z+'playing',0,'>')+'NOT = { '+flag('no_cc')+'} ')
    for j,(key,info) in enumerate(BOOK['transitions'].items()):
        if not info['ms']:continue
        for i in [0,1]:
            test=flag(z+'reveal') if i else 'NOT = { '+flag(z+'reveal')+'} '
            icon('reveal'+key+str(i),38,34,'fb_fx_'+key,test+check(z+'fx',j+1)+'NOT = { '+flag('boot')+'} ')
    if primary:
        # Each element of the 310x238 CurtainTalk sequence is already compiled in the legacy target.
        motion=(MOD/'interface/ctm_encyclopedia.gui').read_text().split('name = "ctm_encyclopedia_r1"')[0]
        layers=re.findall(r'iconType\s*=\s*\{\s*name = "l\d+"\s*position = \{ x = (\d+) y = (\d+) \}\s*spriteType = "GFX_ctm_encyclopedia_f(\d+)a"',motion)
        assert len(layers)==33
        for alt in ['a','b']:
            test=flag('boot')+(flag('alt') if alt=='b' else 'NOT = { '+flag('alt')+'} ')
            for x,y,f in layers:icon('startup'+alt+f,38+int(x),34+int(y),'ctm_encyclopedia_f'+f+alt,test+check('os',1))
            for i in (0,2):icon('startup'+alt+str(i),38,34,'fb_startup_'+themes[i]+alt,test+check('os',i))
    def route(t):return setv('to',dest(t))+call('route',p)
    bar=[('desk',route('!desktop')),('home',route('home')),('back',call('b',p)),('forward',call('f',p)),('index',route('index'))]
    if primary:bar.extend([('media',route('media')),('preferences',route('preferences')),('restart',route('!restart')),('close','cwic_fb_close = yes ')])
    else:bar.extend([('swap','cwic_fb_swap = yes '),('replace','cwic_fb_replace = yes '),('close','cwic_fb_reset_comparison = yes ')])
    for i,(id,act) in enumerate(bar):button(id,12+i*75,535,(0,i),act,quadra=True)
    for j,(id,target) in enumerate([('nations','list.Countries'),('tour','tour'),('timeline','timeline'),('atlas','atlas.1949'),('museum','list.Museum'),('live','live.self')]):
        button(id,668,67+j*62,(1,j),route(target))
    j=7 if primary else 6
    button('pin',-44,218,(1,j),setv('pinned',get(z+'id'))+setv('pinned_target',get(z+'target')))
    button('pinned',-44,259,(1,j+1),setv(z+'target','fb_pinned_target')+setv('to','fb_pinned')+call('go',p),check('pinned',0,'>'))
    button('resume',-44,350,(1,j+2),route('!resume'))
    if primary:
        for same,id in enumerate(['new','same']):
            button(id,-44,123,(1,6),route('!mode'),flag('same') if same else 'NOT = { '+flag('same')+'} ')
    gui.append('  containerWindowType = {\n    name = "'+name+'"\n    orientation = CENTER\n    position = { x = '+('-476 y = -384' if primary else '-224 y = -332')+' }\n    size = { width = '+str(packard_bell.W)+' height = '+str(packard_bell.H)+' }\n    moveable = yes\n    click_to_front = yes\n    background = { name = "shell" quadTextureSprite = "GFX_fb_monitor" }\n'+'\n'.join(body)+'\n  }')
    sg.append('  '+name+' = {\n    context_type = player_context\n    window_name = "'+name+'"\n    ai_enabled = { always = no }\n    visible = { is_ai = no '+flag('open')+('' if primary else flag('compare'))+'}\n    properties = {\n'+'\n'.join(props)+'\n    }\n    triggers = {\n'+'\n'.join(triggers)+'\n    }\n    effects = {\n'+'\n'.join(clicks)+'\n    }\n  }')

def context(k,ctx,x,y,action):
    name='cwic_fb_link_'+k
    gui.append('  containerWindowType = { name = "'+name+'" position = { x = '+str(x)+' y = '+str(y)+' } size = { width = 72 height = 30 }\n'+widget('button','book',0,0,'fb_button_'+k)+'\n  }')
    sg.append('  '+name+' = { context_type = '+ctx+' window_name = "'+name+'" ai_enabled = { always = no } effects = { book_click = { cwic_fb_'+action+' = yes } } }')
def main():
    resources()
    emit_effects()
    for p in ['m','c']:window(p)
    context('finance','player_context visible = { check_variable = { show_finance = 1 } NOT = { has_country_flag = cwic_bank_screen_open } }',615,86,'budget')
    context('country','selected_country_context parent_window_token = selected_country_view_diplomacy visible = { always = yes }',432,168,'country')
    context('museum','player_context parent_scripted_gui = "CWIC_News_Window" visible = { has_country_flag = CWIC_News_Open }',10,13,'museum')
    def put(f,buf,wrap='',bom=False):
        target=MOD/f;target.parent.mkdir(parents=True,exist_ok=True)
        s='\n'.join(buf)+'\n'
        if wrap:s=wrap+' = {\n'+s+'}\n'
        assert s.count('{')==s.count('}'),f
        s='\n'.join(line.rstrip() for line in s.split('\n')).rstrip()+'\n'
        target.write_text(s,encoding='utf-8-sig' if bom else 'utf8',newline='\n')
    put('interface/CWIC_Factbook.gui',gui,'guiTypes')
    put('interface/CWIC_Factbook.gfx',gfx,'spriteTypes')
    put('common/scripted_guis/zz_CWIC_Factbook.txt',sg,'scripted_gui')
    put('common/scripted_effects/CWIC_Factbook.txt',fx)
    put('common/scripted_localisation/CWIC_Factbook.txt',loc)
    put('sound/cwic_factbook.asset',assets)
    put('localisation/english/CWIC_Factbook_l_english.yml',['l_english:']+[' '+k+':0 "'+v.replace('"',"'")+'"' for k,v in keys.items()],bom=True)
    (ROOT/'NOTICE.md').write_bytes((ASSETS/'atlas/NOTICE.md').read_bytes())
    print(len(ids),'pages',len(gfx),'sprites',len(keys),'strings',len(fx),'effects')
if __name__=='__main__':main()
