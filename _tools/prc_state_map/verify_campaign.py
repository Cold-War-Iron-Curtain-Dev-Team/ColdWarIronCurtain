"""Offline asset, localisation and script consistency checks. Optional macOS preview."""
import csv
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from build import MOD, HERE, ART

def read(path):
    return (MOD/path).read_text(encoding='utf-8-sig')

gui=read('interface/PRC/PRC_CCW.gui')
script=read('common/scripted_guis/PRC_CCW.txt')
dec=read('common/decisions/PRC_CCW.txt')
setup=read('common/scripted_effects/PRC_CCW_states.txt')
gfx=read('interface/PRC/PRC_CCW.gfx')+read('interface/PRC/PRC_state_map.gfx')
paths=[*MOD.glob('common/*/PRC_CCW*.txt'), *MOD.glob('common/decisions/categories/PRC_CCW.txt'),
       *MOD.glob('interface/PRC/PRC_CCW.*'), MOD/'events/PRC_CCW_ticks.txt']
for p in paths:
    depth=0
    for c in re.sub(r'"(?:\\.|[^"\\])*"|#.*','',read(p)):
        depth+=(c=='{')-(c=='}')
        assert depth>=0, p
    assert depth==0,p
for p in re.findall(r'texturefile = "([^"]+)"',gfx):
    assert (MOD/p).is_file(),p
for name in re.findall(r'spriteType = "(.*?)"',gui):
    assert gfx.count('name = "'+name+'"')==1,name
keys=re.findall(r'^    (PCCW_\w+) = \{',dec,re.M)
assert len(set(keys))==19 and dec.count('days_mission_timeout = 100')==4
assert dec.count('days_mission_timeout = 221')==1
for lang in ('japanese','english'):
    loc=read(f'localisation/{lang}/PRC_CCW_l_{lang}.yml')
    names=read(f'localisation/{lang}/state_names_l_{lang}.yml')
    if lang=="japanese": names+=read("localisation/japanese/cwic_new_map_areas_l_japanese.yml")
    for key in keys+re.findall(r'(?:pdx_tooltip|text) = "(PCCW_\w+)"',gui)+re.findall(r'tooltip = (PCCW_\w+)',dec):
        assert loc.count(' '+key+':')==1,key
    assert '$STATE_' not in loc
    state_ids = set(re.findall(r'\[(\d+)\.GetName\]',loc))
    assert len(state_ids) == 137
    for key in ('STATE_'+i for i in state_ids):
        assert key+':' in names+loc,(lang,key)
    font_path = MOD/'gfx/fonts'/('japanese' if lang=='japanese' else '')/'hoi_18mbs.fnt'
    if font_path.exists():
        metrics=font_path.read_text(errors='ignore')
        widths={chr(int(k)):int(v) for k,v in re.findall(r'char id=\s*(\d+).*?xadvance=\s*(\d+)',metrics)}
        desc=re.search(r'PCCW_info:0 "(.*?)"',loc)[1]
        lines=re.sub('§.', '',desc).split('\\n')
        sizes=[sum(widths.get(c,18) for c in line) for line in lines]
        assert max(sizes)<=476 and len(lines)*int(re.search('lineHeight=(\\d+)',metrics)[1])<=46
        print(lang,sizes)
    for line in loc.splitlines():
        assert len(re.findall('§[RGY]',line))==line.count('§!'),line
for k in ['south','sw','se','nw']:
    ids=set(re.findall(r'^    (\d+) = .*?set_state_flag = PCCW_'+k+r'\b',setup,re.M))
    part=dec.split('PCCW_take_'+k+' = {')[1].split('complete_effect')[0]
    assert ids and ids==set(re.findall(r'controls_state = (\d+)',part))
    assert dec.count('add_ideas = PCCW_loss_'+k)==1
    assert 'remove_ideas = PCCW_loss_'+k in read('common/scripted_effects/PRC_CCW.txt')
for n in [1,2]:
    assert re.findall(r'pccw_tick\.'+str(n)+r' days = (\d+)',dec)==['7','14','21','28']
preview=Image.new('RGBA',(500,552),'#121b1e')
preview.alpha_composite(Image.open(ART.parent/'PRC_CCW_Banner.png'),(35,2))
preview.alpha_composite(Image.open(ART/'ccw_panel.png'),(0,42))
rows=list(csv.DictReader((HERE/'states.csv').open()))
assert len(rows)==gui.count('buttonType =')==137
for r in rows:
    i=r['id']
    x,y,w,h=[int(r[k]) for k in ['x','y','width','height']]
    assert f'PCCW_{i}_click' in script and f'frame = {i}.PCCW_frame' in script
    assert f'PCCW_mark_{i}_visible' in script
    v=int(re.search(r'^    '+i+r' = .*PCCW_support = (\d+)',setup,re.M)[1])
    sheet=Image.open(ART/f'ccw_{i}.png')
    assert sheet.size==(4*w,h)
    for j in range(4):
        tile=sheet.crop((w*j,0,w*(j+1),h))
        assert tile.getchannel('A').tobytes()==Image.open(ART/f'{i}.png').getchannel('A').tobytes()
        if j==sum(v>=t for t in (40,60,80)):
            preview.alpha_composite(tile,(9+x,42+y))
    if i=='615':
        preview.alpha_composite(Image.open(ART/'striped_615.png'),(9+x,42+y))
preview.alpha_composite(Image.open(ART/'borders.png'),(9,42))
print('Checked',len(paths),'scripts,',len(rows),'states, 548 frames, 19 decisions including debug and both languages.')
fonts=list(Path('/System/Library/Fonts').glob('*W4.ttc'))
if fonts:
    d=ImageDraw.Draw(preview)
    def text(x,y,t,size=14,color='#f1ebd9'):
        d.text((x,42+y),t,font=ImageFont.truetype(str(sorted(fonts)[-1]),size),fill=color,anchor='lt')
    text(24,275,'中国共産党支持率',15,'#f7d378')
    for j,t in enumerate(['80–100%','60–79%','40–59%','0–39%']):text(48,302+22*j,t)
    text(85,410,'山西',19,'#f7d378')
    text(291,414,'共産党支持率  90.0%')
    text(157,433,'支配州の平均支持率  —')
    text(54,457,'州を選んで支持を広げよう。支持率100%で中核州になる。',14)
    text(82,477,'北京・上海・長春を同時に国民党に奪われると敗北。',14,'#ff8980')
    preview.save(HERE/'campaign_preview.png')
for lang in ('japanese','english'):
    loc=read(f'localisation/{lang}/PRC_CCW_l_{lang}.yml')
    for key in re.findall(r'localization_key = (\w+)',read('common/scripted_localisation/PRC_CCW.txt')):
        assert ' '+key+':' in loc,key
for template in ('PRC_1949','PRC_1949_nsb'):
    oob=read('history/units/'+template+'.txt')
    for unit in ('Bùbing Shi','Renmin Jundui'):
        assert 'name = "'+unit+'"' in oob
for city,province in [(608,9843),(613,7014),(328,4572)]:
    state=next((MOD/'history/states').glob(f'{city}-*.txt'))
    assert str(province) in re.search(r'\bprovinces\s*=\s*\{([^}]+)',read(state))[1].split()
    assert 'controls_province = '+str(province) in read('common/scripted_triggers/PRC_CCW.txt')
assert setup.count('set_state_flag = PCCW_north ')==8
assert 'ROC_lose_CCW' not in dec+read('common/scripted_effects/PRC_CCW.txt')
print('Checked dynamic labels, both 1949 OOBs, city provinces and northern denominator.')
# Player-only entry, including a change of controller while a timer is running.
for key in keys:
    block = dec.split('    '+key+' = {',1)[1].split('\n    }',1)[0]
    assert 'available = { is_ai = no' in block and 'ai_will_do = { factor = 0 }' in block,key
    if 'days_remove =' in block or 'days_mission_timeout =' in block:
        assert re.search(r'cancel_trigger = .*is_ai = yes',block),key
assert read('events/PRC_CCW_ticks.txt').count('trigger = { is_ai = no')==2
assert 'visible = { is_ai = no' in read('common/decisions/categories/PRC_CCW.txt')
print('Checked AI exclusion for 19 entries, timed cancellations and both weekly events.')
