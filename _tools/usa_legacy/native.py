"""Write a fresh, isolated HOI4 profile for a CWIC campaign or accelerated smoke test.

This only writes the profile. It never launches or terminates a game, changes
the installed mod or writes to an existing profile.
"""
import argparse
import json
from pathlib import Path
import re
import sys
sys.dont_write_bytecode=True
from core import MOD, read, when, flag, mark, unless

def verify(check,title):
    return when(check,'log = "USLQA|PASS|'+title+'|[GetDateText]|[GetLeader]"',
                'log = "USLQA|FAIL|'+title+'|[GetDateText]|[GetLeader]"')

def once(date,idx,s):
    return when('date > '+date+' '+unless(flag('probe_'+str(idx))),
                mark('probe_'+str(idx))+'\n'+s+'\n')

def probe():
    # Use the regular CWIC vote queue and timers. Pin counts only in this
    # separate accelerated test so that both political outcomes are repeatable.
    s=once('1980.1.1',1,'\n'.join([
        'usl_install_reagen_80 = yes','usl_install_reagen_84 = yes',
        verify('has_focus_tree = USA_Reagan_1984 check_variable = { usl_term = 2 }','second-term'),
        'set_country_flag = Farm_Subsidy_Elimination_Vote']))
    for bill,votes in [('Farm_Subsidy_Elimination',0),('Farmer_Relief_Act',100)]:
        s+='\n'+when('has_country_flag = law_passing check_variable = { usa_current_legislation = token:'+bill+'_Vote }',
                     'set_variable = { supseat = '+('435' if votes else '0')+' } set_variable = { supseat_sen = '+str(votes)+' }')
    s+='\n'+once('1980.3.12',2,'\n'.join([
        verify(flag('law_farm_subsidy_elimination_failed'),'defeat'),
        'usl_install_dukakis_88 = yes',
        verify('has_focus_tree = USA_Dukakis_1988_First_Term '+flag('vp_lloyd_bentsen'),'first-term'),
        'set_country_flag = Farmer_Relief_Act_Vote']))
    s+='\n'+once('1980.5.25',3,'\n'.join([
        verify(flag('law_farmer_relief_act_passed')+' '+flag('law_farm_subsidy_elimination_failed'),'relief'),
        'usl_install_clinton_92 = yes','usl_install_clinton_96 = yes',
        verify('has_focus_tree = USL_tree_clinton_96_2 '+flag('vp_al_gore'),'reelection'),
        'set_global_flag = gore_dem_nominee_00','set_global_flag = bush_jr_nominee_2000',
        mark('disputed'),'country_event = uslife.200']))
    s+='\n'+once('1980.6.20',4,'\n'.join([
        verify(flag('awaiting_handover')+' '+unless(flag('inaugurated')),'pending'),
        'usl_handover = yes','usl_handover = yes',
        verify(flag('inaugurated')+' has_country_flag = USA90_2000_election_resolved OR = { has_global_flag = bushjr_00 has_global_flag = gore_00 }','handover')]))
    return s

def create(root,mode,*,continue_save=False):
    year=1949 if mode=='1949' else 1980
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=False)
    mod=root/'mod'
    overlay=mod/'usl_probe'
    for d in ['common/bookmarks','common/defines','common/on_actions','tests']:
        (overlay/d).mkdir(parents=True,exist_ok=False)
    def put(p,t):p.write_text(t,encoding='utf-8',newline='\n')
    desc=read('descriptor.mod')
    name=re.search(r'(?m)^name="([^"]+)"',desc)[1]
    desc=re.sub(r'(?m)^path=.*','',desc).strip()+'\npath="'+MOD.as_posix()+'"\n'
    put(mod/'cwic.mod',desc)
    put(mod/'probe.mod','name="USA campaign verification"\npath="'+overlay.as_posix()+'"\ndependencies={ "'+name+'" }\nreplace_path="common/bookmarks"\nreplace_path="tests"\n')
    put(root/'dlc_load.json',json.dumps(dict(disabled_dlcs=[],enabled_mods=['mod/cwic.mod','mod/probe.mod'])))
    interval='MONTHLY' if mode=='1980' else 'YEARLY'
    put(root/'settings.txt','graphics={ size={ x=1280 y=720 } fullScreen=no borderless=no shadows=no multi_sampling=0 vsync=no }\n'
        'mapRenderingOptions={ draw_trees=no draw_hires_terrain=no draw_water_reflections=no draw_units=no draw_buildings=no draw_shadows=no draw_map_full_res=no texture_quality=2 }\n'
        f'autosave="{interval}"\nautosave_tocloud=no\nmusic_volume=0.000000\n')
    book=read('common/bookmarks/'+('1980' if year==1980 else 'the_gathering_storm')+'.txt')
    if 'default = yes' not in book:book=book.replace('default_country = "USA"','default_country = "USA"\n\t\tdefault = yes')
    put(overlay/'common/bookmarks/era.txt',book)
    start='1980.1.1.12' if year==1980 else '1949.5.23.1'
    put(overlay/'common/defines/z_usl.lua','NDefines.NGame.START_DATE = "'+start+'"\nNDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n')
    end='1980.7' if mode=='smoke' else '2001.2'
    put(overlay/'tests/test_AI.txt',f'last_date = {end}.4\ntests = {{ usl_end = {{ success = {{ NOT = {{ date < {end}.1 }} }} fail = {{ date > {end}.2 }} }} }}\n')
    if mode=='smoke':
        body=probe()
    else:
        body=once('1980.1.1',0,'log = "USLQA|opening|[GetLeader]|[?gop_house_caucus]"')
        for j,y in enumerate(range(1980,2001,4),1):
            body+='\n'+once(str(y+1)+'.1.21',j,verify(flag('final_'+str(y)),str(y)))
        body+='\n'+once('2001.1.25',7,verify('has_country_flag = USA90_domestic_epilogue_shown','retrospective'))
    monthly=''
    if mode=='1980':
        body=body.replace('[GetLeader]','[ROOT.GetLeader]')
        monthly='''
    on_monthly_USA = {
        effect = {
            log = "USLPLAY|[GetDateText]|[ROOT.GetLeader]|[GetCurrentVP]|term=[?usl_term]|editions=[?usl_editions]|movements=[?usl_organizers]|trust=[?usl_trust]|laws=[?usl_passed]|defeats=[?usl_failed]"
        }
    }
'''
    put(overlay/'common/on_actions/usl_probe.txt','on_actions = { on_daily_USA = { effect = {\n'+body+'\n} }'+monthly+' }\n')
    print('Profile ready:',root)
    start_arg='-continuelastsave' if continue_save else '-start_tag=USA'
    print('"-userdir='+root.as_posix()+'" -hands_off '+start_arg+' -start_speed=5 -noaudio -force_text_save -skipintro -windowed -width=1280 -height=720')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=['smoke','1949','1980'])
    cli.add_argument('profile',type=Path)
    args=cli.parse_args()
    create(args.profile,args.mode)
