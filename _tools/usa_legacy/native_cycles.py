"""Run a short U.S. election campaign inside either real HOI4 bookmark.

Use a disposable, last-loaded submod. Its clock advances only the dates in
the specified US scripts. Country history, leaders, trees, flags and actual
event options are those of the game. Keep this out of the playable mod.
"""
import argparse
import json
import shutil
from datetime import date
from pathlib import Path
import re
import sys
sys.dont_write_bytecode=True
from core import read, mark, flag, unless, when, effect, blocks
from native import create, verify
from tickets import races, history, vice, key, data
from elections import record

def clock(s):
    """Represent a date as days after 1979-01-01, within HOI4 variable bounds."""
    def replace(m):
        return 'check_variable = { uslqa_day '+m[1]+' '+str(day(m[2]))+' }'
    return re.sub(r'\bdate\s*([<>])\s*((?:19[78-9]\d|200[0-1])\.\d+\.\d+)\b',replace,s)

def day(d):
    return (date(*map(int,d.split('.')))-date(1979,1,1)).days

def set_day(d):
    return 'set_variable = { uslqa_day = '+str(day(d))+' }\n'

def log(text):
    return 'log = "USLQA|'+text+'|[GetDateText]|[ROOT.GetLeader]"'

def vote(bill,yes):
    seats=435 if yes else 0
    return '\n'.join([
        'set_variable = { usa_current_legislation = token:'+bill+'_Vote }',
        'set_variable = { usa_vote_house_required = 217 }',
        'set_variable = { usa_vote_senate_required = 0 }',
        'set_variable = { supseat = '+str(seats)+' }',
        'set_variable = { supseat_sen = '+('96' if yes else '0')+' }',
        'USA_begin_congress_vote = yes',
        verify(unless(flag('law_'+bill.lower()+'_passed')),bill+'-proposal'),
        'USA_record_congress_vote = yes',
        'USA_finish_congress_vote = yes',
        verify(flag('law_'+bill.lower()+('_passed' if yes else '_failed')),bill+'-outcome')])

def build(root,origin,*,continue_save=False):
    assert origin in (1949,1980)
    create(root,str(origin),continue_save=continue_save)
    probe=root/'mod/usl_probe'
    def put(path,s):
        p=probe/path
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(s.rstrip()+'\n',encoding='utf-8',newline='\n')
    # Same filename in this test profile only. Keep every option and non-date gate.
    path='events/USA.txt'
    base=read(path)
    start=base.index('# Election of 1980: Democratic Nomination')
    end=base.index('# Election of 2004: Democratic Nomination')
    put(path,base[:start]+clock(base[start:end])+base[end:])
    path='common/scripted_effects/USA_congress_vote_effects.txt'
    put(path,clock(read(path)))
    legacy=read('common/scripted_effects/USA_civic_legacy.txt')
    monthly=blocks(legacy,'usl_monthly')[0].replace('usl_monthly = {','uslqa_monthly = {',1)
    calendar=read('common/scripted_effects/CWIC_1980_calendar_USA.txt').replace('cwic80_calendar_USA = {','uslqa_calendar = {',1)
    daily=blocks(read('common/on_actions/USA_civic.txt'),'on_daily_USA')[0]
    daily=blocks(daily,'effect')[0].strip().replace('effect = {','uslqa_daily = {',1)
    put('common/scripted_effects/uslqa_clock.txt',clock(monthly+'\n'+calendar+'\n'+daily))
    # The national calendar and regular conventions both see the original AI and rules.
    guided='cwic_started_from_1980_bookmark = yes'
    opening=guided if origin==1980 else unless(guided)
    leader='Jimmy Carter' if origin==1980 else 'Harry S. Truman'
    stages=[]
    def step(*lines):
        stages.append('\n'.join(lines))
    step(log('OPEN|'+str(origin)+'|house=[?gop_house_caucus]'),
         verify(opening,'origin-'+str(origin)),verify('is_ai = yes','observer'),
         verify('has_country_leader = { name = "'+leader+'" ruling_only = yes }','opening-leader'),
         verify(unless(flag('inaugurated'))+' '+unless(flag('final_1980')),'fresh'),
         when('is_historical_focus_on = yes',log('HISTORICAL'),log('OPEN_RULES')),
         mark('quiet'),set_day('1980.1.2'),'usl_open_books = yes')
    installs=read('common/scripted_effects/USA_civic_elections.txt')
    prior=1980
    def seasons(year,months):
        return '\n'.join(set_day(str(year)+'.'+str(m)+'.1')+'uslqa_monthly = yes' for m in months)
    for year,d in zip(races,[4,6,8,3,5,7]):
        for y in range(prior,year):
            step(seasons(y,range(1,13)))
        prior=year+1
        g='cwic80_guided_election_'+str(year)+' = yes' if year<2000 else 'always = no'
        step(seasons(year,range(1,8)),set_day(f'{year}.8.1'),
             when(g,log('GUIDED|'+str(year)),log('REGULAR|'+str(year))+' country_event = usa.'+str(year)+'1 country_event = usa.'+str(year)+'2'))
        step(when(unless(g),verify(flag('party0_'+str(year))+' '+flag('party1_'+str(year)),str(year)+'-conventions')),
             seasons(year,range(8,12)),set_day(f'{year}.11.{d}'),
             when(g,'uslqa_calendar = yes','country_event = usa.'+str(year)+'3'))
        if year<2000:
            step(seasons(year,[12]),set_day(f'{year+1}.1.20'),
                 when(g,'uslqa_calendar = yes'))
            opts=[]
            for k,_ in races[year]:
                cfg=blocks(installs,record(k,year))[0]
                names=re.findall(r'load_focus_tree = (\w+)',cfg)
                checks=['AND = { has_focus_tree = '+name+' check_variable = { usl_term = '+str(len(names)-i)+' } }' for i,name in enumerate(names)]
                opts.append('AND = { has_country_leader = { name = "'+data(k,year)[0]+'" ruling_only = yes } '+flag('winner_'+key(k,year))+' has_global_flag = '+history(k,year)+' '+flag('vp_'+vice(k,year))+' OR = { '+' '.join(checks)+' } }')
            step(verify(flag('final_'+str(year)),str(year)+'-winner'),
                 verify('OR = { '+' '.join(opts)+' }',str(year)+'-tree-term-vp'),
                 log('RESULT|'+str(year)+'|term=[?usl_term]|vice=[GetCurrentVP]'))
            if year==1984:step(vote('Farm_Subsidy_Elimination',origin==1949))
            if year==1988:step(vote('Farmer_Relief_Act',origin==1980))
            if year==1992:step(vote('Crime_Control_Act',origin==1949))
            if year==1996:step(vote('Gambling_and_Telecommunication_Deregulation_Act',origin==1980))
    # Native token registration matters here. A missing token may leave
    # every variable holding the same invalid value even if the bill passed.
    records=[]
    for y in (1984,1988,1992,1996):
        terms=[]
        for name,_ in races[y]:
            k=key(name,y)
            terms.append('AND = { '+flag('winner_'+k)+' is_in_array = { array = usl_sponsors value = token:usl_'+k+' } is_in_array = { array = usl_executives value = token:usl_'+k+' } }')
        records.append(verify('OR = { '+' '.join(terms)+' }',f'{y}-sponsor-and-executive'))
    step(*records,verify(unless('is_in_array = { array = usl_sponsors value = token:usl_inherited }'),'distinct-sponsors'))
    step(verify(flag('ballot_2000')+' '+unless(flag('inaugurated')),'2000-ballot'),
         seasons(2000,[12]),verify('check_variable = { usl_editions = 42 }','editions'),
         verify(flag('seen_farms_report')+' '+unless(flag('farms_organizing')),'expired-intervention'),
         log('LEDGER|passed=[?usl_passed]|failed=[?usl_failed]|editions=[?usl_editions]|trust=[?usl_trust]'))
    # Give the normal one-day recount events time to resolve. Never bypass a
    # failed certification with the deadline fallback in the success check.
    step(set_day('2001.1.19'),'uslqa_daily = yes',verify(unless(flag('inaugurated'))+' '+flag('certified'),'certified-before-handover'),
         when(flag('disputed'),log('DISPUTED'),log('CLEAR')),set_day('2001.1.20'),'uslqa_daily = yes','uslqa_daily = yes')
    winner='OR = { '+' '.join('AND = { '+flag('winner_'+key(k,2000))+' '+flag('vp_'+vice(k,2000))+' has_country_leader = { name = "'+data(k,2000)[0]+'" ruling_only = yes } }' for k,_ in races[2000])+' }'
    step(verify(winner,'2001-leader-vp'),verify(flag('inaugurated')+' '+flag('final_2000')+' '+unless(flag('deadline')),'2001-inauguration'),
         verify('has_country_flag = USA90_domestic_epilogue_shown','retrospective'),
         verify('check_variable = { usl_passed > 1 } check_variable = { usl_failed > 1 }','vote-history'),
         log('END|'+str(origin)+'|vice=[GetCurrentVP]'),mark('qa_done'))
    # Chain in engine hours. The recount uses unmodified production delays.
    script='add_namespace = uslqa\n'
    for i,body in enumerate(stages,1):
        if i<len(stages):
            delay='days = 6' if i==len(stages)-2 else 'hours = 3'
            body+='\ncountry_event = { id = uslqa.'+str(i+1)+' '+delay+' }'
        script+=effect('country_event','id = uslqa.'+str(i)+'\nhidden = yes\nis_triggered_only = yes\n'+effect('immediate',body))
    put('events/uslqa.txt',script)
    on=when(unless(flag('qa_started')),mark('qa_started')+' country_event = uslqa.1')
    put('common/on_actions/usl_probe.txt',effect('on_actions',effect('on_daily_USA',effect('effect',on))))
    until='1949.6.20' if origin==1949 else '1980.1.29'
    # HOI4 writes a TEST_FAIL text save when this separate snapshot sentinel
    # trips. It records a checkpoint, independently of the usl_complete test.
    put('tests/test_AI.txt','last_date = '+until+'\ntests = {\n'
        '  usl_capture_save_only = { success = { always = no } fail = { USA = { '+flag('qa_done')+' } } }\n'
        '  usl_complete = { success = { USA = { '+flag('qa_done')+' } } fail = { date > '+until+' } }\n}')
    settings=root/'settings.txt'
    settings.write_text(settings.read_text().replace('YEARLY','MONTHLY')+'pause_on_popups=no\n')
    return len(stages)

def resume(root,source):
    """Start a fresh profile from the earlier run's June 1 autosave."""
    src=source/'save games/autosave.hoi4'
    if not src.is_file():
        raise FileNotFoundError(f'No transition autosave at {src}')
    from native_report import civic_fields
    prior=civic_fields(src)
    if not ('usl_awaiting_handover' in prior and 'usl_certified' in prior and 'usl_inaugurated' not in prior):
        raise ValueError('Expected the June 1 autosave after certification and before the transfer of power.')
    build(root,1949,continue_save=True)
    folder=root/'save games'
    folder.mkdir()
    dest=folder/'USL_transition.hoi4'
    shutil.copyfile(src,dest)
    info=json.loads((source/'continue_game.json').read_text(encoding='utf-8-sig'))
    info.update(title='USL pending handover',filename=dest.name,is_remote=False)
    (root/'continue_game.json').write_text(json.dumps(info),encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origin',type=int,choices=[1949,1980])
    parser.add_argument('root',type=Path)
    parser.add_argument('--resume-from',type=Path,help='1949 profile containing the pending transition autosave')
    args=parser.parse_args()
    if args.resume_from:
        if args.origin!=1949:parser.error('The June checkpoint is in the 1949 campaign.')
        resume(args.root,args.resume_from)
    else:
        print('Native stages:',build(args.root,args.origin))
