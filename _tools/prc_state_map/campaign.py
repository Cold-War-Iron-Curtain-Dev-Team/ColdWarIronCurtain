"""Generate the PRC civil war panel, regional missions and localisation. Run after build.py."""
from build import ART, MOD, HERE, REL, SIZE
from PIL import Image, ImageDraw
import csv
import re

rows = list(csv.DictReader((HERE/'states.csv').open()))
def write(path, data):
    (MOD/path).write_text(data.strip()+'\n', encoding='utf-8')

# Gameplay estimates in percentage points, not survey data. Old rural bases
# have higher organisation than recently taken ports and frontier districts.
tiers = {
    90: [622,614,615,1556,1788],
    85: [597,1580,607,1572,1791,606],
    80: [328,714,716,1325,1789,2103,2110,2111],
    75: [608,609,715,1573,620,1570,1790],
    68: [598,1571,1785,1792,611,1884,621],
    58: [596,1574,600,1579,2014,1576,1786,1787,1575,1793],
    50: [613,602,591,595,283,2035,592,1577,610,616,1557],
    44: [1569,594,1578,2031,601,603,605,1978,2015,2033,2034,1989],
    35: [325,1326,1988,1994,612,604,1995,618,1864,1878,1865,617],
    25: [287,619,1866,1867,1868,1869,1870,1871,2029,2030,2104,
         1359,1990,1991,1992,1883,1885,1926,1927,1928,1929,1930,1963,1964,1985],
    18: [326,729,524,593,1006,1547,1648,1666,2032,997,1855],
    12: [322,867,873,1132,1361,1548,1549,1857,1877,1889,*range(2016,2029)]
}
support = {i:v for v,group in tiers.items() for i in group}
assert set(support)=={int(r['id']) for r in rows} and sum(map(len,tiers.values()))==len(rows)
regions = {
    'south': ('華南','South China',[602,1575,592,1569,1577,2031,594,1578]),
    'sw': ('西南','Southwest China',[1793,603,601,605,1978,2015,1557,325,1326,1988]),
    'se': ('東南','Southeast China',[596,1574,600,1579,2014,595,1576]),
    'nw': ('西北','Northwest China',[1786,1787,283,616,2035,2034,2033,1994,617,1865,1866,287,619])
}
north = [608,609,614,1556,615,611,621,1790]
loc = {}
def L(k,ja,en):
    loc[k]=(ja,en)
    return k

def gui():
    gfx, widgets, props, clicks, triggers, init = [],[],[],[],[],[]
    def sprite(key, img, frames=1):
        img.save(ART/f'ccw_{key}.png')
        gfx.append(f'    spriteType = {{ name = "GFX_PCCW_{key}" texturefile = "{REL}/ccw_{key}.png" noOfFrames = {frames} transparencecheck = yes }}')
    def icon(k,g,x,y):
        widgets.append(f'    iconType = {{ name = "{k}" position = {{ x = {x} y = {y} }} spriteType = "GFX_{g}" alwaystransparent = yes }}')
    def label(k,x,y,w,h=23,font='hoi_18mbs',align='left'):
        widgets.append(f'    instantTextboxType = {{ name = "{k}" position = {{ x = {x} y = {y} }} font = "{font}" text = "{k}" maxWidth = {w} maxHeight = {h} format = {align} alwaystransparent = yes }}')
    colors=['#a9c456','#f1ce58','#ed873a','#c83730']
    panel=Image.new('RGBA',(500,510),'#182529')
    draw=ImageDraw.Draw(panel)
    draw.rectangle((2,2,497,507),outline='#897754')
    draw.rectangle((10,405,489,449),fill='#27383a')
    draw.line((12,402,487,402),fill='#897754')
    for j,c in enumerate(reversed(colors)):
        draw.rectangle((27,302+j*22,39,314+j*22),fill=c)
    sprite('panel',panel)
    gfx.append('    spriteType = { name = "GFX_PCCW_banner" texturefile = "gfx/Scripted_GUI_Special/PRC/PRC_CCW_GUI/PRC_CCW_Banner.png" }')
    icon('PCCW_banner','PCCW_banner',35,2)
    icon('PCCW_bg' ,'PCCW_panel',0,0)
    stripes=[]
    for r in rows:
        i=int(r['id'])
        x,y=int(r['x'])+9,int(r['y'])
        mask=Image.open(ART/f'{i}.png').getchannel('A')
        w,h=mask.size
        sheet=Image.new('RGBA',(w*4,h))
        for j,c in enumerate(colors):
            tile=Image.new('RGBA',(w,h),c)
            tile.putalpha(mask)
            sheet.paste(tile,(w*j,0))
        sprite(i,sheet,4)
        widgets.append(f'    buttonType = {{ name = "PCCW_{i}" position = {{ x = {x} y = {y} }} spriteType = "GFX_PCCW_{i}" pdx_tooltip = "PCCW_tt_{i}" }}')
        props.append(f'            PCCW_{i} = {{ frame = {i}.PCCW_frame }}')
        clicks.append(f'            PCCW_{i}_click = {{ {i} = {{ PRC = {{ set_variable = {{ PCCW_selected = PREV }} set_variable = {{ PCCW_id = {i} }} }} }} PCCW_read_selection = yes }}')
        triggers.append(f'            PCCW_mark_{i}_visible = {{ check_variable = {{ PCCW_id = {i} }} }}')
        stripes.append((f'PCCW_mark_{i}',f'PRC_state_map_striped_{i}',x,y))
        name=f'§Y[{i}.GetName]§!\\n'
        value=f'§Y[?{i}.PCCW_support|2]%§!'
        L(f'PCCW_tt_{i}',name+'共産党支持率 '+value+'\\nクリックして選択',name+'CCP support '+value+'\\nClick to select')
        flags=' '.join(f'set_state_flag = PCCW_{key}' for key,(_,_,ids) in regions.items() if i in ids)
        if i in north: flags+=' set_state_flag = PCCW_north'
        init.append(f'    {i} = {{ set_state_flag = PCCW_map {flags} set_variable = {{ PCCW_support = {support[i]} }} PCCW_update_state = yes }} # {r["name"]}')
    for args in stripes: icon(*args)
    icon('PCCW_lines','PRC_state_map_borders',9,0)
    label(L('PCCW_key','§Y中国共産党支持率§!','§YCCP support§!'),24,273,174)
    for j,t in enumerate(['80–100%','60–79%','40–59%','0–39%']):
        label(L(f'PCCW_range_{j}',t,t),48,299+22*j,115)
    label(L('PCCW_selection','[PCCWSelected]','[PCCWSelected]'),14,409,225,26,'hoi_24header','center')
    label(L('PCCW_local','[PCCWLocal]','[PCCWLocal]'),242,412,244,21,'hoi_18mbs','center')
    label(L('PCCW_avg','支配州の平均支持率  §Y[?PCCW_average|2]%§!','Average support in controlled states  §Y[?PCCW_average|2]%§!'),12,432,476,21,'hoi_18mbs','center')
    label(L('PCCW_info','州を選んで支持を広げよう。支持率§G100%§!で中核州になる。\\n§R北京・上海・長春を同時に国民党に奪われると敗北。§!','Select a state to build support. At §G100%§!, it becomes a core.\\n§RYou lose if the KMT holds Beijing, Shanghai and Changchun.§!'),12,456,476,46,'hoi_18mbs','center')
    def offset(m):
        return ' y = '+str(int(m[1])+42)
    widgets[1:] = [re.sub(r' y = (\d+)',offset,w) for w in widgets[1:]]
    for path,head,body in [('interface/PRC/PRC_CCW.gfx','spriteTypes',gfx),('interface/PRC/PRC_CCW.gui','guiTypes = {\n  containerWindowType', ['    name = "PCCW_window"','    size = { width = 500 height = 552 }','    position = { x = 0 y = 0 }',*widgets,'  }'])]:
        write(path,head+' = {\n'+'\n'.join(body)+'\n}')
    write('common/scripted_guis/PRC_CCW.txt','''scripted_gui = {
    PCCW_panel = {
        context_type = decision_category
        window_name = "PCCW_window"
        visible = { is_ai = no has_country_flag = PCCW_started }
        ai_enabled = { always = no }
''' + ''.join('        '+k+' = {\n'+'\n'.join(v)+'\n        }\n' for k,v in [('properties',props),('triggers',triggers),('effects',clicks)])+'    }\n}')
    write('common/scripted_effects/PRC_CCW_states.txt','PCCW_setup_states = {\n'+'\n'.join(init)+'\n}')
gui()

L('PCCW_name','§Y[?PCCW_selected.GetName]§!','§Y[?PCCW_selected.GetName]§!')
L('PCCW_none','州を選択','Select a state')
L('PCCW_support_text','共産党支持率 §Y[?PCCW_local_value|2]%§!','CCP support §Y[?PCCW_local_value|2]%§!')
L('PCCW_hint','地図上の州をクリック','Click a state on the map')
L('PCCW_category','国共内戦 - 人民解放戦争','Chinese Civil War - People’s Liberation War')
L('PCCW_start','§YDEBUG§! 国共内戦マップを開く','§YDEBUG§! Open the Chinese Civil War map')
L('PCCW_start_desc','§Y221日§!の内戦ミッションと4方面の§Y100日§!ミッションを開始する。§R失敗時は各方面で人口が減少する。§!','Launch the §Y221-day§! campaign and four §Y100-day§! missions. §RFailure costs population in the affected region.§!')
L('PCCW_watch','国共内戦の終了','End of the Chinese Civil War')
L('PCCW_watch_desc','§Y221日§!以内に国民党が§R北京、上海、長春§!を同時に支配すると敗北する。期限到来だけでは講和しない。','§RDefeat§! if the Nationalists hold §YBeijing, Shanghai and Changchun§! simultaneously within 221 days. Expiration alone does not end the war.')
L('PCCW_defeat_tt','§R国民党が北京・上海・長春の全てを支配§!','§RNationalists control Beijing, Shanghai and Changchun§!')
L('PCCW_congress','中国人民政治協商会議を開催','Convene the Political Consultative Conference')
L('PCCW_congress_desc','§Y北京と上海§!を支配し、新政権の樹立を協議する。','Control §YBeijing and Shanghai§! to discuss the new government.')
L('PCCW_found','中華人民共和国建国宣言','Proclaim the People’s Republic of China')
L('PCCW_found_desc','政治協商会議の開催後、華北の平均支持率が§G60%以上§!で建国を宣言できる。','After the conference, proclaim the republic with §Gat least 60%§! average support in North China.')
L('PCCW_met','§Y中国人民政治協商会議§!を開催済み','The §YPolitical Consultative Conference§! has met')
L('PCCW_north_tt','華北平均 §Y[?PCCW_north_avg|2]%§!（必要値 §G60%§!）','North China average §Y[?PCCW_north_avg|2]%§! (requires §G60%§!)')
L('PCCW_win','§G陸軍経験値 +25、方面全州の支持率 +10ポイント、歩兵2個師団§!','§G+25 army XP, +10 support points across the front and two infantry divisions§!')
L('PCCW_fail','§R方面全州の支持率 −10ポイント、各州人口 −10%、内戦ミッション終了まで指揮統制率 −5%§!','§R−10 support points and −10% population in each state of this front. −5% army organization until the campaign timer ends.§!')
L('PCCW_rise_tt','§Y30日後§!にこの方面の国民党支配州を無作為に1つ獲得し、§G民兵2個師団§!を配置する。','After §Y30 days§!, gain one random Nationalist state on this front and deploy §Gtwo militia divisions§!.')
L('PCCW_control_tt','選択した州を§Y自軍が支配§!している','The selected state is §Yunder our control§!')
decisions = ['''debug_decisions = {
    PCCW_start = {
        icon = china_map_emblem
        allowed = { tag = PRC }
        available = { is_ai = no }
        visible = { is_ai = no is_debug = yes NOT = { has_country_flag = PCCW_started } }
        cost = 0
        fire_only_once = yes
        ai_will_do = { factor = 0 }
        complete_effect = {
            hidden_effect = {
                set_country_flag = PCCW_started
                set_country_flag = PCCW_watching
                PCCW_setup_states = yes
                PCCW_refresh = yes
                activate_mission = PCCW_watch
                activate_mission = PCCW_take_south
                activate_mission = PCCW_take_sw
                activate_mission = PCCW_take_se
                activate_mission = PCCW_take_nw
            }
        }
    }
}

PCCW_category = {''']
ideas=[]
def decision(k,body,icon='generic_prepare_civil_war'):
    # Check the current controller even when the player changes countries mid-game.
    body = body.replace('available = {', 'available = { is_ai = no', 1)
    if 'days_remove =' in body and 'cancel_trigger =' not in body:
        body += '\ncancel_trigger = { is_ai = yes }'
    decisions.append('    '+k+' = {\n        icon = '+icon+'\n        allowed = { tag = PRC }\n        ai_will_do = { factor = 0 }\n'+
                     '\n'.join('        '+line for line in body.strip().splitlines())+'\n    }')

mission='''activation = { always = no }
selectable_mission = no
fire_only_once = yes
'''
decision('PCCW_watch',mission+'''priority = 20
days_mission_timeout = 221
cancel_trigger = { is_ai = yes }
cancel_effect = { hidden_effect = { PCCW_clear_watch = yes } }
available = { custom_trigger_tooltip = { tooltip = PCCW_defeat_tt PCCW_three_lost = yes } }
complete_effect = { hidden_effect = { PCCW_end_watch = yes } }
timeout_effect = { hidden_effect = { PCCW_end_watch = yes } }''','china_map_emblem')
for key,(ja,en,ids) in regions.items():
    flag='PCCW_'+key
    loss='PCCW_loss_'+key
    L(loss,ja+'戦線の混乱',en+' front in disarray')
    ideas.append('        '+loss+' = { allowed = { always = no } removal_cost = -1 modifier = { army_org_factor = -0.05 } }')
    take=L('PCCW_take_'+key,ja+'の占領','Occupy '+en)
    states=' / '.join(f'[{i}.GetName]' for i in ids)
    L(take+'_desc','§Y100日§!以内に全対象州を支配する。\\n'+states,'Control every listed state within §Y100 days§!.\\n'+states)
    control='\n'.join('    controls_state = '+str(i) for i in ids)
    decision(take,mission+'''priority = 15
days_mission_timeout = 100
cancel_trigger = { OR = { is_ai = yes NOT = { has_country_flag = PCCW_watching } } }
available = {
'''+control+'''
}
complete_effect = {
    custom_effect_tooltip = PCCW_win
    hidden_effect = {
        army_experience = 25
        every_state = {
            limit = { has_state_flag = FLAG }
            add_to_variable = { PCCW_support = 10 }
            PCCW_update_state = yes
        }
        random_state = { limit = { has_state_flag = FLAG is_controlled_by = PRC } PCCW_infantry = yes }
        PCCW_refresh = yes
    }
}
timeout_effect = {
    custom_effect_tooltip = PCCW_fail
    hidden_effect = {
        add_ideas = LOSS
        every_state = {
            limit = { has_state_flag = FLAG }
            subtract_from_variable = { PCCW_support = 10 }
            PCCW_population_loss = yes
            PCCW_update_state = yes
        }
        PCCW_refresh = yes
    }
}'''.replace('FLAG',flag).replace('LOSS',loss))
    rise=L('PCCW_rise_'+key,ja+('の蜂起' if key=='south' else 'の占領作戦'),'Organize an uprising in '+en)
    L(rise+'_desc',*loc['PCCW_rise_tt'])
    target='has_state_flag = '+flag+' is_owned_by = CHI is_controlled_by = CHI'
    decision(rise,'''cost = 0
days_remove = 30
visible = { has_country_flag = PCCW_watching }
available = { any_state = { TARGET } }
cancel_trigger = { OR = { is_ai = yes NOT = { any_state = { TARGET } } } }
complete_effect = { custom_effect_tooltip = PCCW_rise_tt }
remove_effect = {
    hidden_effect = {
        random_state = {
            limit = { TARGET }
            set_state_owner_to = PRC
            set_state_controller_to = PRC
            PCCW_militia = yes
        }
        PCCW_refresh = yes
    }
}'''.replace('TARGET',target))
write('common/ideas/PRC_CCW.txt','ideas = {\n    country = {\n'+'\n'.join(ideas)+'\n    }\n}')
decision('PCCW_congress','''cost = 0
fire_only_once = yes
visible = { NOT = { has_country_flag = PRC_Founding_of_New_China_flag } }
available = { controls_province = 9843 controls_province = 7014 }
complete_effect = {
    set_country_flag = PCCW_convened
    PRC_Increase_War_Without_Bloodshed = yes
}''')
decision('PCCW_found','''cost = 0
fire_only_once = yes
visible = { NOT = { has_country_flag = PRC_Founding_of_New_China_flag } }
available = {
    custom_trigger_tooltip = { tooltip = PCCW_met has_country_flag = PCCW_convened }
    custom_trigger_tooltip = { tooltip = PCCW_north_tt check_variable = { var = PCCW_north_avg value = 60 compare = greater_than_or_equals } }
}
complete_effect = {
    if = {
        limit = { has_focus_tree = PRC_50s_Interim }
        complete_national_focus = PRC_50s_Foundation_of_the_Peoples_Republic_of_China
    }
    else = { complete_national_focus = PRC_50s_Foundation_of_the_People_s_Republic_of_China }
    if = { limit = { NOT = { has_country_flag = PRC_Founding_of_New_China_flag } } PCCW_proclaim = yes }
    set_country_flag = PRC_Declare_PRC
}''','china_map_emblem')
events=['add_namespace = pccw_tick']
for n,(key,ja,en,ja_desc,en_desc) in enumerate([
    ('farm','農民に共産党の思想を広める','Organize the peasantry','§G民兵2個師団§!を配置。','Deploy §Gtwo militia divisions§!.'),
    ('rules','三大紀律八項注意を徹底する','Enforce the Three Rules and Eight Points','期間中の指揮統制 §G+0.05§!。','§G+0.05§! army organization during the campaign.'),
    ('defect','国民党軍に離反を促す','Encourage Nationalist defections','§Y7日後§!に§G人的資源 +1,000§!。支持率§Y80%以上§!で§G歩兵2個師団§!を追加。','After §Y7 days§!, gain §G1,000 manpower§! and, at §Y80%§! support or higher, §Gtwo infantry divisions§!.')
],1):
    display='PCCWTarget'+str(n)
    k=L('PCCW_'+key,'['+display+']：'+ja,en+' • ['+display+']')
    L(k+'_name','§Y[?'+k+'_target.GetName]§!','§Y[?'+k+'_target.GetName]§!')
    if n<3:
        ja_desc+=' §Y30日間§!、開始時の州で毎週§G支持率 +0.1ポイント§!。'
        en_desc+=' §G+0.1 support points§! weekly for §Y30 days§! in the original state.'
    L(k+'_desc',ja_desc,en_desc)
    target=k+'_target'
    body='''visible = { has_variable = PCCW_selected }
available = { custom_trigger_tooltip = { tooltip = PCCW_control_tt PCCW_can_campaign = yes } }
cost = COST
days_remove = DAYS
complete_effect = {
    hidden_effect = {
        set_variable = { TARGET = PCCW_selected }
'''.replace('COST','20' if n==3 else '5').replace('DAYS','7' if n==3 else '30').replace('TARGET',target)
    if n==1: body+='        var:PCCW_farm_target = { PCCW_militia = yes }\n'
    if n<3:
        for day in (7,14,21,28):
            body+='        country_event = { id = pccw_tick.%d days = %d }\n'%(n,day)
        events.append('''country_event = {
    id = pccw_tick.NUM
    trigger = { is_ai = no has_variable = TARGET }
    hidden = yes
    is_triggered_only = yes
    immediate = {
        var:TARGET = {
            add_to_variable = { PCCW_support = 0.1 }
            PCCW_update_state = yes
        }
        PCCW_refresh = yes
    }
}'''.replace('NUM',str(n)).replace('TARGET',target))
    body+='    }\n}\n'
    if n==2: body+='modifier = { army_org = 0.05 }\n'
    if n==3:
        body+='''remove_effect = {
    add_manpower = 1000
    var:PCCW_defect_target = {
        if = {
            limit = {
                is_controlled_by = PRC
                check_variable = { var = PCCW_support value = 80 compare = greater_than_or_equals }
            }
            PCCW_infantry = yes
        }
    }
}'''
    if n==3:
        body=body.rstrip()[:-1]+'    clear_variable = '+target+'\n}'
    else:
        body+='remove_effect = { clear_variable = '+target+' }'
    body += '\ncancel_effect = { clear_variable = '+target+' }'
    decision(k,body)
write('events/PRC_CCW_ticks.txt','\n\n'.join(events))
for key,ja,en,equip,num,cost in [
    ('guns','歩兵銃','Rifles','infantry_equipment_1',1000,50),
    ('apc','兵員輸送車（第1便）','Personnel carriers I','mechanized_equipment_1',100,100),
    ('apc2','兵員輸送車（第2便）','Personnel carriers II','mechanized_equipment_1',100,50),
    ('arty','野戦砲','Field guns','artillery_equipment_1',30,50)]:
    k=L('PCCW_aid_'+key,'ソ連の軍需援助：'+ja,'Soviet aid • '+en)
    L(k+'_desc',f'§Y30日後§!に{ja}を§G{num}§!受領する。',f'Receive §G{num}§! units of equipment after §Y30 days§!.')
    decision(k,f'''cost = {cost}
days_remove = 30
visible = {{ has_country_flag = PCCW_watching }}
available = {{ country_exists = SOV }}
remove_effect = {{
    add_equipment_to_stockpile = {{ type = {equip} amount = {num} producer = SOV }}
}}''','generic_industry')
write('common/decisions/PRC_CCW.txt','\n\n'.join(decisions)+'\n}')
for j,lang in enumerate(('japanese','english')):
    if lang == 'english':
        loc = {k: (ja, en.replace('’', "'").replace('•', '-').replace('−', '-').replace('–', '-')) for k,(ja,en) in loc.items()}
    if lang=="japanese":
        loc = dict(loc)
        for i,name in [(2103,"安東"),(2110,"チチハル"),(2111,"鶏西")]:
            L(f"STATE_{i}",name,"")
    write(f'localisation/{lang}/PRC_CCW_l_{lang}.yml','\ufeffl_'+lang+':\n'+'\n'.join(f' {k}:0 "{v[j]}"' for k,v in loc.items() if v[j]))
