"""Offline regression tests against the actual CWIC effects and button conditions.

This intentionally covers a subset of Clausewitz. Unrecognized executed commands fail.
The shared economy refresh, event queue, mandates and game calendar are test boundaries.
"""
from pathlib import Path
from copy import deepcopy
import math
import re
import sys
import unittest
import build
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'gui_preview'))
from guirender import parse, get

M=build.MOD
def script(path):
    raw=(M/path).read_text(encoding='utf-8-sig')
    clean=re.sub(r'"[^"]*"|#[^\n]*','',raw)
    assert clean.count('{')==clean.count('}'),path
    return parse(raw)

EFFECTS={k:v for p in (M/'common/scripted_effects').glob('CWIC_drug*.txt') for k,_,v in script(p)}
EFFECTS.update({k:v for k,_,v in script('common/scripted_effects/USA_congress_vote_effects.txt')})
EFFECTS.update({k:v for k,_,v in script('common/scripted_effects/IC_Econ_2024.txt')
                if k in ('calc_healthcare_expenditure','calc_policing_expenditure')})
GUI=get(get(script('common/scripted_guis/CWIC_drug_policy.txt'),'scripted_gui'),'wod_policy_interface')
TEXT={get(v,'name'):v for k,_,v in script('common/scripted_localisation/CWIC_drug_policy.txt') if k=='defined_text'}
EVENTS={get(v,'id'):v for k,_,v in script('events/CWIC_drug_policy.txt') if k=='country_event'}

class Session:
    def __init__(self):
        self.v={'US_HOUSE_SIZE':435,'dem_house_caucus':225,'moderate_dem':24,'moderate_gop':16,
                'wod_era':2,'cwic_gdp_monthly':10,'wod_location':1638,'wod_tab':2,'wod_staff':8,'wod_clinics':8,'wod_health':44,'wod_substance':0,
                'healthcare_expenditure':0.020,'wod_miami_queue':600,'wod_rest_queue':400,'wod_fl_queue':1000}
        self.flags={'wod_initialized','ak_hi_state','USA90_initialized','wod_reform_open'}
        self.ideas=set()
        self.signals=[]
        self.pp=500
        self.v['modifier@healthcare_spending_modifier']=.020/(10*.033)
        self.v['modifier@policing_spending_modifier']=.25
        self.world={}
        self.alive=True
        self.ai=False
        self.rolls=False
        self.bookmark=False
        self.tag='USA'
        self.date=(1971,1,1)
        self.economy=True
        self.params={}
        self.area=None
        self.run('wod_seed_schedules')
    def key(self,name):
        if '^' not in name: return name
        arr,i=name.split('^')
        return arr+'^'+(str(int(self.val(i))) if i!='num' else i)
    def val(self,name):
        if isinstance(name,(int,float)):return name
        if name.startswith('$'):return self.val(self.params[name.strip('$')])
        if self.area and name in ('state_population_k','wod_local_report','wod_local_harm'):return self.v.get(self.area+'.'+name,0)
        if name in self.world:return name
        if name.startswith('token:'):return name[6:]
        try:return float(name)
        except ValueError:return self.v.get(self.key(name),0)
    def test(self,nodes):
        def one(k,op,v):
            if k.isdigit() and isinstance(v,list):
                previous=self.area
                self.area=k
                allowed=self.test(v)
                self.area=previous
                return allowed
            if k=='always':return v=='yes'
            if k=='country_exists':return v in self.world and self.world[v].alive
            if k=='has_war_with':return False
            if k in self.world:return self.world[k].test(v)
            if k.startswith('var:'):
                other=self.world[self.val(k[4:])]
                other.v['PREV']=self.tag
                return other.test(v)
            if k=='exists':return self.alive==(v=='yes')
            if k=='has_elections':return v=='yes'
            if k=='has_civil_war':return v=='no'
            if k=='OR':return any(one(*n) for n in v)
            if k=='AND':return self.test(v)
            if k=='NOT':return not any(one(*n) for n in v)
            if k=='check_variable':
                a,s,b=v[0]
                x,y=self.val(a),self.val(b)
                return {'=':x==y,'>':x>y,'<':x<y}[s]
            if k=='has_idea':return v in self.ideas
            if k=='has_country_flag':return v in self.flags
            if k=='has_variable':return self.key(v) in self.v
            if k=='is_ai':return (v=='yes')==self.ai
            if k=='controls_state':return self.val(v.removeprefix('var:')) in build.usa_ids
            if k=='tag':return self.tag==(self.val(v) if v=='PREV' else v)
            if k=='has_political_power':return self.pp>float(v)
            if k=='cwic_economy_enabled':return self.economy==(v=='yes')
            if k=='cwic_economy_disabled':return self.economy==(v=='no')
            if k=='cwic_started_from_1980_bookmark':return self.bookmark
            if k=='date':return self.date>tuple(map(int,v.split('.'))) if op=='>' else self.date<tuple(map(int,v.split('.')))
            raise AssertionError((k,v))
        return all(one(*n) for n in nodes)
    def run(self,name):
        self.exec(EFFECTS[name])
    def exec(self,block):
        taken=False
        for k,_,v in block:
            if k in ('if','else_if','else'):
                if k=='if':taken=False
                if not taken and self.test(get(v,'limit',[])):
                    taken=True
                    self.exec([n for n in v if n[0]!='limit'])
                continue
            if k=='while_loop_effect':
                for _ in range(100):
                    if not self.test(get(v,'limit')):break
                    self.exec([a for a in v if a[0]!='limit'])
                else:raise AssertionError('Runaway market loop')
            elif k=='random_list':self.exec(v[1][2])
            elif k=='random':
                if self.rolls:self.exec([a for a in v if a[0]!='chance'])
            elif k=='add_stability':self.signals.append(k)
            elif k in ('capital_scope','wod_seed_regions','USA_War_on_Drugs_Setup','random_neighbor_country'):
                self.signals.append(k)
            elif k in ('USA90_apply_congress_result','clear_support_types','cwic_refresh_finance_display'):
                self.signals.append(k)
                if k=='cwic_refresh_finance_display':
                    self.run('calc_healthcare_expenditure')
                    self.run('calc_policing_expenditure')
            elif k in EFFECTS:
                saved=self.params
                self.params={a:b for a,_,b in v} if isinstance(v,list) else {}
                self.run(k)
                self.params=saved
            elif k.isdigit() and isinstance(v,list):
                previous=self.area
                self.area=k
                self.exec(v)
                self.area=previous
            elif k in self.world:self.world[k].exec(v)
            elif k=='var:wod_location':
                assert self.val('wod_location')==1638
                self.exec(get(v,'PREV'))
            elif k.startswith('var:'):
                other=self.world[self.val(k[4:])]
                other.v['PREV']=self.tag
                other.exec(v)
            elif k=='country_event':self.signals.append(get(v,'id'))
            elif k=='set_country_flag':self.flags.add(get(v,'flag') if isinstance(v,list) else v)
            elif k=='clr_country_flag':self.flags.discard(v)
            elif k=='add_political_power':self.pp+=int(v)
            elif k=='add_timed_idea':self.signals.append(get(v,'idea'))
            elif k=='clear_variable':self.v.pop(v,None)
            elif k=='add_to_array':
                key,_,value=v[0]
                i=int(self.val(key+'^num'))
                self.v[f'{key}^{i}']=self.val(value)
                self.v[key+'^num']=i+1
            elif k=='resize_array':
                name=get(v,'array')
                self.v[name+'^num']=int(get(v,'size'))
                for i in range(self.v[name+'^num']):self.v[f'{name}^{i}']=float(get(v,'value'))
            elif k in ('clamp_variable','clamp_temp_variable'):
                key=self.key(get(v,'var'))
                self.v[key]=min(self.val(get(v,'max',1e9)),max(self.val(get(v,'min',-1e9)),self.val(key)))
            elif k in ('round_variable','round_temp_variable'):
                self.v[self.key(v)]=math.floor(self.val(v)+.5)
            elif k in ('name','ai_chance'):continue
            elif k.endswith('_variable'):
                key,_,value=v[0]
                if key=='var':
                    key,value=get(v,'var'),get(v,'value')
                a,b=self.val(key),self.val(value)
                key=self.key(key)
                action=k.replace('_temp','').replace('_variable','')
                self.v[key]={'set':lambda:b,'add_to':lambda:a+b,'subtract_from':lambda:a-b,
                             'multiply':lambda:a*b,'divide':lambda:a/b,'modulo':lambda:a%b}[action]()
            else:raise AssertionError((k,v))
    def text(self,name):
        for k,_,entry in TEXT[name]:
            if k=='text' and self.test(get(entry,'trigger')):
                return build.LOC[get(entry,'localization_key')]
        raise AssertionError('No matching text for '+name)
    def click(self,button):
        key='wod_ui_'+button
        triggers=get(GUI,'triggers')
        for suffix in ('_visible','_click_enabled'):
            if not self.test(get(triggers,key+suffix,[])):raise ValueError(button+' unavailable')
        self.exec(get(get(GUI,'effects'),key+'_click'))
    def days(self,count):
        for _ in range(count):
            self.v['global.num_days']=self.val('global.num_days')+1
            if 'wod_pending' in self.flags:self.run('wod_daily_congress')
    def choose(self,event,option=0):
        body=EVENTS['cwicdrugs.'+str(event)]
        assert self.test(get(body,'trigger',[]))
        self.exec([v for k,_,v in body if k=='option'][option])
    def committee(self,cap=True):
        self.click('draft')
        self.click('committee')
        if cap:self.click('cap')
        self.click('house')
        self.days(16)
    def grant(self):
        self.committee()
        self.days(16)
        self.choose(2)
        self.click('tab3')
        for _ in range(10):self.click('fund')
        for _ in range(6):self.click('move')
        for _ in range(6):self.click('south')

class Policy(unittest.TestCase):
    def test_interruption(self):
        x=Session()
        x.committee()
        self.assertEqual(x.v['wod_phase'],5)
        self.assertNotIn('law_passing',x.flags)
        x.flags.add('law_passing')
        x.v['usa_current_legislation']='OtherBill'
        x.days(50)
        x=deepcopy(x)
        self.assertEqual(x.v['usa_current_legislation'],'OtherBill')
        x.flags.remove('law_passing')
        x.days(1)
        self.assertEqual(x.v['wod_days'],15)
        with self.assertRaises(ValueError):x.click('lobby_h')
        x.days(15)
        self.assertNotIn('wod_act',x.flags)
        x.choose(2)
        self.assertIn('wod_act',x.flags)
        x.exec([('wod_finish_bill','=','yes')])
        self.assertEqual(x.signals.count('USA90_apply_congress_result'),1)
        self.assertEqual(x.signals.count('Controlled_Substances_Act'),1)
    def test_shared_congress_lifecycle(self):
        x=Session()
        x.click('draft')
        x.click('committee')
        x.click('cap')
        x.click('lobby_h')
        x.click('house')
        x.days(16)
        self.assertEqual(x.pp,475)
        x.v.update(usa_current_legislation='Postal_Reorganization_Act',usa_vote_house_required=218,
                   usa_vote_senate_required=0,supseat=225,supseat_sen=51)
        x.run('USA_begin_congress_vote')
        x.days(25)
        x=deepcopy(x)
        x.days(25)
        x.run('USA_record_congress_vote')
        self.assertEqual(x.val('usa_last_bill'),'Postal_Reorganization_Act')
        self.assertEqual(x.val('usa_last_bill_result'),1)
        x.run('USA_finish_congress_vote')
        x.days(1)
        self.assertEqual(x.val('wod_days'),15)
        self.assertEqual(x.val('wod_house_lobby'),22)
        self.assertEqual(x.pp,475)
        self.assertEqual(x.val('usa_vote_senate_required'),50)
        x.days(15)
        x.choose(2)
        self.assertEqual(x.val('usa_introduced_congress_bills^num'),1)
        self.assertEqual(x.val('usa_last_bill'),'Controlled_Substances_Act')
        self.assertEqual(x.signals.count('USA90_apply_congress_result'),2)
        self.assertEqual(x.pp,505)
    def test_failure_and_separate_law(self):
        x=Session()
        x.committee(False)
        self.assertEqual(x.v['wod_phase'],11)
        self.assertEqual(x.val('wod_cap'),0)
        x.click('grant')
        with self.assertRaises(ValueError):x.click('edit1')
        x.click('committee')
        x.click('house')
        x.days(32)
        x.choose(2)
        self.assertEqual(x.v['wod_cap'],8)
        self.assertNotIn('wod_act',x.flags)
        self.assertEqual(x.val('wod_authority'),0)
        self.assertEqual(x.signals.count('USA90_apply_congress_result'),2)
    def test_legislative_clock(self):
        x=Session()
        self.assertIn('[WODClock]',build.LOC['wod_ui_bill'])
        for phase in range(16):
            x.v.update(wod_phase=phase,wod_days=15)
            self.assertEqual('[?wod_days|0]' in x.text('WODClock'),phase in (4,6,7,9,10,13),phase)
            x.v['wod_days']=0
            self.assertEqual(x.text('WODClock'),'')

    def test_conference_display(self):
        self.assertIn('[WODVoteText]',build.LOC['wod_ui_votes'])
        self.assertNotIn('_text|',build.LOC['wod_ui_votes'])
        x=Session()
        x.committee()
        x.click('amend')
        x.click('lobby_s')
        x.days(16)
        self.assertIn('[?wod_house_text|0]',x.text('WODVoteText'))
        self.assertIn('[?wod_senate_text|0]',x.text('WODVoteText'))
        for choice,amount in [('house_conf',10),('middle',11),('sen_conf',12)]:
            bill=deepcopy(x)
            bill.click(choice)
            def check(phase,days):
                self.assertEqual(bill.val('wod_phase'),phase)
                self.assertEqual(bill.val('wod_offer'),amount)
                self.assertEqual(bill.text('WODVoteText').count('[?wod_offer|0]'),1)
                self.assertNotIn('_text|',bill.text('WODVoteText'))
                self.assertEqual(bool(bill.text('WODClock')),bool(days))
                if days:self.assertEqual(bill.val('wod_days'),days)
            for queued,active,duration in [(15,13,5),(14,10,10)]:
                bill.flags.add('law_passing')
                bill.days(3)
                check(queued,0)
                bill.flags.remove('law_passing')
                bill.days(1)
                check(active,duration)
                if active==13:
                    if amount>10:bill.click('lobby_h')
                    bill.days(5)
                    check(8,0)
                    bill.choose(2,1)
                    check(9,10)
                    bill.click('override')

    def test_enrolled_text_and_failure(self):
        for override in (False,True):
            x=Session()
            x.committee()
            x.click('amend')
            x.click('lobby_s')
            x.days(16)
            self.assertEqual((x.v['wod_phase'],x.v['wod_house_text'],x.v['wod_senate_text']),(7,10,12))
            x.click('middle')
            x.days(1)
            x.click('lobby_h')
            x.days(5)
            self.assertEqual(x.v['wod_phase'],8)
            x.choose(2,1)
            x.click('override')
            x.days(1)
            self.assertEqual((x.v['wod_h_need'],x.v['wod_s_need']),(290,67))
            if override:
                for _ in range(4):
                    x.click('lobby_h')
                    x.click('lobby_s')
            x.days(10)
            self.assertEqual(x.val('wod_cap'),11 if override else 0)
            self.assertEqual(x.signals.count('USA90_apply_congress_result'),1)
    def test_budget_and_local_queues(self):
        x=Session()
        x.grant()
        self.assertEqual([x.v['wod_'+v] for v in ('funded','transfer','added','miami','rest')],[10,6,4,6,4])
        for _ in range(2):x.run('wod_rebalance')
        self.assertAlmostEqual(x.v['healthcare_expenditure'],.024)
        y=deepcopy(x)
        for _ in range(4):y.click('north')
        for game in (x,y):
            game.run('wod_update_services')
            game.run('wod_florida_month')
            self.assertEqual(game.v['wod_fl_queue'],game.v['wod_miami_queue']+game.v['wod_rest_queue'])
        self.assertLess(x.v['wod_miami_queue'],y.v['wod_miami_queue'])
        self.assertGreater(x.v['wod_rest_queue'],y.v['wod_rest_queue'])
        x.click('endgrant')
        self.assertEqual(x.val('wod_health_cost'),0)
        self.assertAlmostEqual(x.v['healthcare_expenditure'],.020)
    def test_frozen_budget(self):
        x=Session()
        x.economy=False
        x.grant()
        x.v['wod_staff']=1
        x.run('wod_update_services')
        self.assertEqual(x.v['wod_served'],2)
        self.assertEqual(x.v['wod_health_cost'],0)
        self.assertNotIn('cwic_refresh_finance_display',x.signals)
    def test_chamber_sizes_and_tie(self):
        x=Session()
        x.v.update(moderate_dem=6,moderate_gop=7)
        x.committee()
        self.assertEqual((x.v['wod_senate'],x.v['wod_s_need']),(50,50))
        x.days(16)
        self.assertEqual(x.v['wod_phase'],8)
        x.choose(2)
        x.v.update(moderate_dem=0,moderate_gop=0)
        x.click('draft')
        x.click('committee')
        x.click('cap')
        x.click('house')
        x.days(32)
        self.assertEqual((x.v['wod_senate'],x.v['wod_phase']),(48,11))
        x.v.update(moderate_dem=12,moderate_gop=15)
        x.click('grant')
        x.click('committee')
        x.click('house')
        x.days(32)
        self.assertEqual((x.v['wod_senate'],x.v['wod_s_need'],x.v['wod_phase']),(50,51,11))
        x.flags.update({'pr_statehood','dc_statehood'})
        x.click('grant')
        self.assertEqual(x.v['wod_s_need'],53)
        x.click('committee')
        x.click('cap')
        x.click('house')
        x.days(16)
        x.click('lobby_s')
        x.days(16)
        x.choose(2,1)
        x.days(10)
        self.assertEqual(x.v['wod_phase'],11)
        self.assertEqual(x.val('wod_cap'),10)
        with self.assertRaises(ValueError):x.click('override')
    def test_director_records(self):
        for coverage in (4,10):
            x=Session()
            x.grant()
            x.flags.add('wod_delegate_grants')
            x.v.update(wod_chief=0,wod_reserved=4,wod_miami=8,wod_expertise=coverage)
            x.v.update({'wod_network^0':6,'wod_network^1':1,'wod_tenure^0':7,'wod_tenure^1':8})
            x.run('wod_rebalance')
            x.run('wod_update_services')
            x.run('wod_florida_month')
            x.click('file')
            x.click('audit')
            with self.assertRaises(ValueError):x.click('audit')
            x.click('tab3')
            x.click('replace')
            x.click('file')
            x.click('audit')
            x=deepcopy(x)
            self.assertEqual(x.val('wod_case_chief'),0)
            self.assertEqual(x.val('wod_second_chief'),1)
            x.exec(get(EVENTS['cwicdrugs.4'],'immediate'))
            self.assertEqual(x.val('wod_audit_result'),3 if coverage==10 else 4)
            self.assertEqual(x.val('wod_network^0'),3 if coverage==10 else 6)
            x.exec(get(EVENTS['cwicdrugs.11'],'immediate'))
            self.assertEqual(x.val('wod_previous_paid'),2)
            self.assertEqual(x.val('wod_previous_due'),4)
            self.assertEqual(x.val('wod_audit_result'),2)
            self.assertEqual(x.val('wod_contacts'),1)
            self.assertEqual(x.val('wod_shortfalls'),1)
    def test_1980_opening_and_continuity(self):
        for fresh in (True,False):
            x=Session()
            x.date=(1980,1,1)
            x.bookmark=fresh
            x.flags.discard('wod_initialized')
            x.run('wod_ensure_country')
            self.assertEqual('wod_act' in x.flags,fresh)
            self.assertEqual('wod_dea' in x.flags,fresh)
            self.assertEqual(x.val('wod_schedule^0'),1 if fresh else 0)
            self.assertEqual(x.val('wod_cap'),10 if fresh else 0)
            self.assertEqual(x.pp,500)
            x.v['wod_cap']=8
            x.run('wod_ensure_country')
            self.assertEqual(x.val('wod_cap'),8)
            x.click('tab2')
            x.click('draft')
            self.assertEqual(x.val('wod_draft^0'),1)
    def test_clinic_demand(self):
        x=Session()
        x.grant()
        x.v.update(wod_miami_queue=1,wod_rest_queue=0,wod_health=4)
        x.run('wod_update_services')
        x.run('wod_florida_month')
        self.assertEqual((x.val('wod_admit_south'),x.val('wod_admit_north')),(2,1))
        self.assertEqual(x.val('wod_fl_queue'),0)
    def test_surveillance_and_market_isolation(self):
        x=Session()
        x.v.update({'wod_market^2':25,'wod_market^3':0,'wod_coverage':3})
        y=deepcopy(x)
        y.v['wod_coverage']=15
        for case in (x,y):
            case.rolls=True
            for _ in range(12):case.run('wod_market_month')
            self.assertEqual(case.val('wod_market^3'),0)
            self.assertEqual(case.val('wod_seen^3'),0)
            self.assertGreater(case.val('wod_market^2'),25)
        self.assertEqual(x.val('wod_market^2'),y.val('wod_market^2'))
        x.date=(1985,1,1)
        x.v['wod_cycle']=3
        x.run('wod_update_availability')
        x.run('wod_market_month')
        self.assertGreater(x.val('wod_market^3'),0)
        for year in range(1986,2004):
            x.date=(year,1,1)
            x.run('wod_update_availability')
            for _ in range(12):x.run('wod_market_month')
        self.assertTrue(all(0<=x.val('wod_market^'+str(i))<=100 for i in range(build.N)))
    def test_cabinet_reviews(self):
        for i,(tag,*_) in enumerate(build.CAMPAIGNS):
            x=Session()
            x.tag=tag
            x.v['wod_path']=1
            x.run('wod_cabinet_review')
            self.assertEqual(x.signals,[f'cwicdrugs.{101+i*3}'])
            for choice in (0,1):
                y=deepcopy(x)
                y.choose(101+i*3,choice)
                self.assertEqual(y.val('wod_path'),choice+1,tag)
    def test_bilateral_choices(self):
        for donor,recipient in [('USA','MEX'),('MEX','USA'),('CAN','MEX')]:
            for choice in (0,1,2):
                x,y=Session(),Session()
                x.tag,y.tag=donor,recipient
                x.world=y.world={donor:x,recipient:y}
                x.v.update(wod_tab=5,wod_partner=recipient)
                x.click('propose')
                self.assertEqual(y.signals,['cwicdrugs.6'])
                with self.assertRaises(ValueError):x.click('propose')
                x.v['wod_partner']=donor
                y.choose(6,choice)
                self.assertNotIn('wod_offer_sent',x.flags)
                self.assertNotIn('wod_offer_received',y.flags)
                self.assertEqual(x.val('wod_talks'),(3,2,4)[choice])
                self.assertEqual(x.val('wod_aid_out'),2 if choice==0 else 0)
                self.assertEqual(y.val('wod_aid_in'),x.val('wod_aid_out'))
                self.assertEqual('wod_sharing' in x.flags,choice!=2)
                if choice==0:
                    self.assertEqual(x.val('wod_aid_target'),recipient)
                    self.assertAlmostEqual(x.val('policing_expenditure'),.0295)
                    x.click('stop')
                    self.assertAlmostEqual(x.val('policing_expenditure'),.0275)
                    self.assertEqual(y.val('wod_aid_in'),0)
                    self.assertNotIn('wod_aid_recipient',y.flags)
    def test_deals_and_revisions(self):
        x=Session()
        x.v['wod_penalty']=1
        x.click('draft')
        x.click('committee')
        x.click('federalism')
        x.click('judiciary')
        self.assertEqual((x.val('wod_authority_draft'),x.val('wod_penalty_draft')),(0,0))
        self.assertEqual(x.val('wod_penalty'),1)
        x.click('redraft')
        self.assertEqual(x.val('wod_states_deal')+x.val('wod_courts_deal'),0)
        x.click('withdraw')
        self.assertEqual(x.val('wod_schedule^0'),0)
    def test_local_reporting(self):
        x=Session()
        x.v.update(wod_item=2,wod_eligible=1,wod_base=50,wod_local_monitor=4,wod_local_beds=2)
        y=deepcopy(x)
        y.v['wod_local_monitor']=12
        for case in (x,y):
            case.run('wod_local_month')
            self.assertEqual(case.val('wod_local_seen^2'),1)
            self.assertEqual(case.val('wod_local_seen^3'),0)
        self.assertLess(x.val('wod_local_sample^2'),y.val('wod_local_sample^2'))
        self.assertEqual(x.val('wod_local_market^2'),y.val('wod_local_market^2'))
    def test_annual_and_delayed_evidence(self):
        x=Session()
        x.date=(2000,12,26)
        x.v.update(wod_tab=4,wod_substance=5)
        x.v['wod_market^5']=70
        x.click('inquire')
        x.click('subnext')
        with self.assertRaises(ValueError):x.click('inquire')
        x=deepcopy(x)
        x.date=(2001,1,2)
        x.exec(get(EVENTS['cwicdrugs.5'],'immediate'))
        self.assertEqual(x.val('wod_inquiry_item'),5)
        self.assertEqual(x.val('wod_substance'),6)
        self.assertGreater(x.val('wod_review'),60)
        self.assertNotIn('wod_inquiry',x.flags)
        self.assertFalse(x.test(get(EVENTS['cwicdrugs.5'],'trigger')))
    def test_missing_review_names_original_subject_only(self):
        x=Session()
        x.v.update(wod_tab=4,wod_substance=3)
        x.v['wod_available^3']=0
        x.click('inquire')
        x.click('subback')
        x.exec(get(EVENTS['cwicdrugs.5'],'immediate'))
        self.assertEqual(x.val('wod_substance'),2)
        self.assertEqual(x.text('WODReview'),'Insufficient evidence')
        self.assertEqual(x.text('WODFinding'),'[WODReviewItem]')
        self.assertEqual(x.text('WODReviewItem'),build.SUB[3][0])
        self.assertEqual(x.val('wod_seen^3'),0)

    def test_funding_limits(self):
        x=Session()
        x.grant()
        x.v.update(wod_funded=6,wod_transfer=6,healthcare_expenditure=.006,wod_health_cost=.004)
        x.run('wod_rebalance')
        self.assertEqual(x.val('wod_transfer'),2)
        self.assertEqual(x.val('wod_added'),4)
        x.v.update(wod_cap=3)
        x.run('wod_rebalance')
        self.assertEqual(x.val('wod_funded'),3)
        self.assertEqual(x.val('wod_miami')+x.val('wod_rest'),3)
    def test_crosswalk(self):
        x=Session()
        for area in build.usa_ids:x.v[f'{area}.state_population_k']=1000
        for i in range(len(build.METROS)):x.v[f'wod_listed^{i}']=1
        x.v['1683.state_population_k']=800
        for year in (1949,1990,2000):
            for i,(_,_,start) in enumerate(build.METROS):x.v[f'wod_listed^{i}']=int(year>=start)
            x.run('wod_count_residents')
            residual=[x.val(f'wod_residual^{i}') for i in range(51)]
            self.assertGreaterEqual(min(residual),0)
            self.assertAlmostEqual(sum(residual)+x.val('wod_urban_pop'),x.val('wod_national_pop'))
        self.assertEqual(x.val('wod_kc_mo'),480)
        self.assertEqual(x.val('wod_kc_ks'),320)
        self.assertEqual(x.val('wod_residents^18'),800)
        x.run('wod_locate_office')
        self.assertEqual(list(build.US)[int(x.val('wod_office'))],'FL')
    def test_institutions(self):
        x=Session()
        x.v.update(wod_era=0,wod_staff=6,wod_research=2)
        x.date=(1955,1,1)
        x.run('wod_update_era')
        self.assertEqual(x.val('wod_era'),1)
        x.date=(1967,6,1)
        x.v.update(wod_staff=8,wod_coverage=9)
        x.run('wod_update_era')
        x.v.update(wod_staff=1,wod_coverage=1)
        x.run('wod_update_era')
        self.assertEqual(x.val('wod_era'),2)
        x.v.update(wod_chief=0,wod_control=2)
        x.flags.add('wod_delegate_ops')
        x.run('wod_director_month')
        self.assertNotIn('wod_delegate_ops',x.flags)
        self.assertIn('wod_resignation',x.flags)
    def test_all_historical_orders(self):
        for ep in build.historical.EPISODES:
            for choice in (0,1):
                world={tag:Session() for tag in ('USA','MEX','COL',ep.tag)}
                for tag,nation in world.items():
                    nation.tag=tag
                    nation.world=world
                x=world[ep.tag]
                x.date=tuple(map(int,ep.month.split('-')))+(1,)
                if x.tag=='USA':x.flags.add('wod_act')
                x.choose(ep.number,choice)
                self.assertEqual(x.val('wod_archive^num'),1)
                self.assertEqual(x.val('wod_file'),ep.number*10+choice)
                self.assertEqual(x.val('wod_record_num'),1)

    def test_manufacturing_act(self):
        bills=get(script('common/decisions/US_HOUSE.txt'),'CONGRESS_US')
        for name,idea in (('Legislation_to_Ban_the_Sale_of_Switchblades','Switchblades_Banned'),
                          ('The_Narcotics_Manufacturing_Act','Narcotics_Manufacturing_Act')):
            result=get(get(bills,name),'remove_effect')
            self.assertEqual(get(get(result,'effect_tooltip'),'add_ideas'),idea)
            self.assertEqual(get(get(get(result,'hidden_effect'),'if'),'add_ideas'),idea)
        x=Session()
        x.date=(1960,5,1)
        x.ideas.add('Switchblades_Banned')
        x.flags.add('Narcotics_Manufacturing_Act_vote')
        x.run('wod_history')
        self.assertNotIn('cwicdrugs.230',x.signals)
        x.ideas.add('Narcotics_Manufacturing_Act')
        x.run('wod_history')
        x.run('wod_history')
        self.assertEqual(x.signals.count('cwicdrugs.230'),1)
        for option in (0,1):
            y=deepcopy(x)
            y.choose(230,option)
            y.date=(1961,4,1)
            y.run('wod_history')
            self.assertIn('cwicdrugs.203',y.signals)
            y.choose(203,0)
            self.assertEqual(y.val('wod_staff'),8+option)
            self.assertEqual(y.val('wod_clinics'),9-option)
            self.assertEqual(y.val('wod_archive^num'),2)

    def test_dispatch_and_journal(self):
        for y,m,event in [(1949,6,200),(1980,2,209)]:
            x=Session()
            x.bookmark=(y==1980)
            x.date=(y,m-1,15)
            x.run('wod_history')
            self.assertNotIn(f'cwicdrugs.{event}',x.signals)
            x.date=(y,m,1)
            x.run('wod_history')
            x.run('wod_history')
            self.assertEqual(x.signals.count(f'cwicdrugs.{event}'),1)
            x.choose(event,0)
            self.assertEqual(x.val('wod_file'),event*10)
            if y==1980:
                self.assertNotIn('cwicdrugs.200',x.signals)
                self.assertNotIn('cwicdrugs.100',x.signals)
            else:
                x.date=(1951,11,1)
                x.run('wod_history')
                self.assertIn('cwicdrugs.201',x.signals)
                x.choose(201,1)
                x=deepcopy(x)
                x.click('tab6')
                x.click('older')
                self.assertEqual(x.val('wod_file'),2000)
                with self.assertRaises(ValueError):x.click('older')
                x.click('newer')
                self.assertEqual(x.val('wod_file'),2011)
                with self.assertRaises(ValueError):x.click('newer')

    def test_crossborder_historical_consent(self):
        us,mx=Session(),Session()
        mx.tag='MEX'
        us.world=mx.world={'USA':us,'MEX':mx}
        us.date=mx.date=(1969,10,1)
        mx.run('wod_history')
        self.assertNotIn('cwicdrugs.206',mx.signals)
        us.run('wod_history')
        self.assertIn('cwicdrugs.205',us.signals)
        us.choose(205,0)
        mx.run('wod_history')
        self.assertIn('cwicdrugs.206',mx.signals)
        mx.choose(206,0)
        for partner in (us,mx):
            self.assertIn('wod_border_accord',partner.flags)
            self.assertIn('wod_sharing',partner.flags)
        mx.date=(1985,3,1)
        mx.run('wod_history')
        self.assertNotIn('cwicdrugs.210',mx.signals)
        us.flags.add('wod_dea')
        mx.run('wod_history')
        self.assertIn('cwicdrugs.210',mx.signals)
        mx.choose(210,0)
        self.assertIn('wod_joint_review',us.flags)
        us.date=(1985,10,1)
        us.run('wod_history')
        self.assertIn('cwicdrugs.211',us.signals)

    def test_threshold_vote_and_review(self):
        x=Session()
        x.date=(1986,10,1)
        x.run('wod_history')
        self.assertNotIn('cwicdrugs.212',x.signals)
        x.flags.add('wod_act')
        x.v.update(wod_cap=10,wod_authority=1,wod_penalty=1,wod_ratio=0)
        x.run('wod_history')
        self.assertIn('cwicdrugs.212',x.signals)
        x.choose(212)
        self.assertEqual(x.val('wod_ratio_draft'),1)
        self.assertEqual(x.val('wod_ratio'),0)
        y=deepcopy(x)
        y.click('withdraw')
        self.assertEqual(y.val('wod_ratio'),0)
        x.click('committee')
        x.click('cap')
        x.click('house')
        x.days(32)
        x.choose(2)
        self.assertEqual(x.val('wod_ratio'),1)
        self.assertNotIn('Controlled_Substances_Act',x.signals)
        x.date=(1995,3,1)
        x.run('wod_history')
        self.assertIn('cwicdrugs.214',x.signals)
        x.choose(214)
        self.assertEqual(x.val('wod_ratio_draft'),0)
        self.assertEqual(x.val('wod_ratio'),1)
        x.click('ratio')
        self.assertEqual(x.val('wod_ratio_draft'),1)
        x.click('withdraw')
        self.assertEqual(x.val('wod_ratio'),1)

    def test_cocaine_custody_only(self):
        x=Session()
        x.date=(1990,1,1)
        x.run('wod_update_availability')
        x.v.update(wod_penalty=1,wod_effective=3,wod_ratio=0)
        for slot in (2,3):
            x.v[f'wod_schedule^{slot}']=2
            x.v[f'wod_market^{slot}']=30
        y=deepcopy(x)
        y.v['wod_ratio']=1
        for case in (x,y):case.run('wod_market_month')
        self.assertGreater(y.val('wod_custody'),x.val('wod_custody'))
        self.assertAlmostEqual(y.val('wod_custody')-x.val('wod_custody'),y.val('wod_threshold_load'))
        for slot in (2,3):
            self.assertEqual(x.val(f'wod_market^{slot}'),y.val(f'wod_market^{slot}'))

    def test_live_pledges_and_closed_chamber(self):
        x=Session()
        x.committee()
        x.days(1)
        x.click('amend')
        self.assertEqual((x.val('wod_house'),x.val('wod_senate'),x.val('wod_fiscal_backing')),(239,49,0))
        self.assertEqual((x.val('supseat'),x.val('supseat_sen'),x.val('usa_vote_senate_needed')),(239,49,1))
        with self.assertRaises(ValueError):x.click('lobby_h')
        x.click('provisions')
        self.assertIn('Withdrawn',x.text('WODPledgeFiscal'))
        x.click('change_senate_cap')
        self.assertEqual((x.val('wod_amended'),x.val('wod_fiscal_backing'),x.val('wod_senate')),(0,1,54))
        self.assertEqual(x.val('wod_house_text'),10)
        x.click('change_senate_cap')
        x.days(15)
        self.assertEqual((x.val('wod_phase'),x.val('wod_fiscal_trust'),x.val('wod_laws')),(11,-2,0))
        x.run('wod_reject_bill')
        self.assertEqual(x.val('wod_fiscal_trust'),-2)
        x.click('tab2')
        x.committee()
        self.assertEqual((x.val('wod_house'),x.val('wod_senate')),(237,53))

    def test_conference_mix_and_statute_book(self):
        x=Session()
        x.v['global.year']=1971
        x.committee()
        x.click('amend')
        x.click('lobby_s')
        x.click('provisions')
        for key in ('sentence','powers','schedule'): x.click('change_'+key)
        self.assertEqual(x.val('wod_house_schedule^0'),1)
        self.assertEqual(x.val('wod_senate_schedule^0'),2)
        x.days(16)
        x=deepcopy(x)
        self.assertEqual(x.val('wod_house'),201)
        expired=deepcopy(x)
        expired.days(15)
        self.assertEqual((expired.val('wod_phase'),expired.val('wod_book_kind^num')),(11,0))
        x.click('take_housecap')
        x.click('take_housepowers')
        self.assertEqual(x.val('wod_senate_powers^0'),1)
        self.assertEqual(x.val('wod_fiscal_backing'),1)
        x.click('tab2')
        x.click('mix')
        x.days(6)
        self.assertEqual(x.val('wod_schedule^0'),0)
        x.choose(2)
        self.assertEqual((x.val('wod_cap'),x.val('wod_schedule^0'),x.val('wod_sentence^0'),x.val('wod_powers^0')),(10,2,1,0))
        self.assertEqual((x.val('wod_fiscal_trust'),x.val('wod_book_kind^num')),(1,1))
        x.click('register')
        self.assertEqual(x.text('WODCodeBookSentence'),'Diversion')
        x.click('only1')
        x.click('committee')
        x.click('house')
        x.days(32)
        x.choose(2)
        x.click('register')
        self.assertEqual((x.val('wod_book_cap^wod_entry'),x.val('wod_article')),(8,23))
        x.click('previous_law')
        self.assertEqual((x.val('wod_book_cap^wod_entry'),x.val('wod_article')),(10,0))
        x.click('next8')
        self.assertEqual(x.val('wod_article'),1)
        self.assertEqual(x.text('WODCodeBookSentence'),'Default')
        x.click('later_law')
        self.assertEqual(x.val('wod_article'),24)
        self.assertEqual(x.signals.count('Controlled_Substances_Act'),1)

    def test_separate_bills_limit_enactment(self):
        for kind,key,field in [(2,'schedule','schedule'),(3,'sentence','sentence'),(4,'powers','powers')]:
            x=Session()
            x.v.update(wod_cap=12,wod_penalty=1,wod_authority=1)
            x.click('register')
            x.click('only'+str(kind))
            with self.assertRaises(ValueError):x.click('limit')
            x.click('provisions')
            for other in {'schedule','sentence','powers'}-{key}:
                with self.assertRaises(ValueError):x.click('change_'+other)
            x.click('change_'+key)
            x.click('tab2')
            x.click('committee')
            with self.assertRaises(ValueError):x.click('cap')
            x.click('house')
            x.days(32)
            self.assertEqual(x.val('wod_s_need'),51)
            self.assertEqual(x.val('wod_'+field+'^0'),0)
            x.choose(2)
            self.assertNotIn('wod_act',x.flags)
            self.assertEqual(x.val('wod_'+field+'^0'),2 if kind==2 else 1)
            self.assertEqual(x.val('wod_cap'),12)
            self.assertEqual(x.val('wod_book_kind^0'),kind)
            self.assertEqual(x.val('wod_schedule^0'),2 if kind==2 else 0)
            self.assertNotEqual(x.val('usa_last_bill'),'Controlled_Substances_Act')
            x.click('draft')
            self.assertEqual(x.val('wod_draft^0'),2 if kind==2 else 1)
            self.assertEqual(x.val('wod_offer'),12)

    def test_exceptions_break_and_restore_coalition(self):
        x=Session()
        x.click('draft')
        x.click('committee')
        x.click('cap')
        x.click('federalism')
        x.click('judiciary')
        x.click('provisions')
        x.click('rights')
        x.click('tab2')
        x.click('house')
        x.days(16)
        x.click('provisions')
        for clause,bloc in [('powers','states'),('sentence','courts'),('schedule','rights')]:
            self.assertEqual(x.val('wod_'+bloc+'_backing'),1)
            for _ in range(1 if clause=='schedule' else 2):x.click('change_'+clause)
            self.assertEqual(x.val('wod_'+bloc+'_backing'),0)
            for _ in range(7 if clause=='schedule' else 2):x.click('change_'+clause)
            self.assertEqual(x.val('wod_'+bloc+'_backing'),1)
        self.assertEqual(x.val('wod_amended'),0)
        x.days(16)
        self.assertEqual(x.val('wod_phase'),8)
        x.choose(2)
        self.assertEqual(x.val('wod_schedule^0'),6)
        self.assertEqual(x.val('wod_rights_trust'),1)

    def test_reports_never_use_hidden_activity(self):
        x=Session()
        x.date=(1990,1,1)
        x.run('wod_update_availability')
        x.v.update(wod_ratio=1,wod_effective=3,wod_penalty=1,wod_substance=3)
        x.v['wod_schedule^3']=2
        for seen,estimate in [(0,0),(1,0),(1,12)]:
            x.v['wod_seen^3']=seen
            x.v['wod_estimate^3']=estimate
            empty,active=deepcopy(x),deepcopy(x)
            active.v['wod_market^3']=22
            for case in (empty,active):case.run('wod_market_month')
            self.assertGreater(active.val('wod_threshold_load'),empty.val('wod_threshold_load'))
            for key in ('wod_reported_custody','wod_reported_threshold'):
                self.assertEqual(active.val(key),empty.val(key))
                self.assertEqual(active.val(key)>0,estimate>0)
            self.assertEqual('Awaiting' in active.text('WODThresholdEstimate'),not seen)
        self.assertNotRegex(' '.join(build.LOC.values()),r'\[\?wod_(custody|threshold_load)\b')
        body=(M/'common/scripted_effects/CWIC_drug_markets.txt').read_text().split('wod_place_month = {')[1]
        self.assertNotIn('wod_threshold_load',body)
        self.assertIn('wod_court_load = wod_local_sample^3',body)

    def test_enacted_exceptions_drive_enforcement(self):
        x=Session()
        x.run('wod_ensure_country')
        x.v.update(wod_enforce=8,wod_effective=7,wod_penalty=1)
        x.v['wod_schedule^0']=1
        x.v['wod_market^0']=50
        y,z=deepcopy(x),deepcopy(x)
        y.v['wod_powers^0']=1
        z.v['wod_sentence^0']=1
        for case in (x,y,z):case.run('wod_market_month')
        self.assertEqual([case.val('wod_custody') for case in (x,y,z)],[7,3,0])
        self.assertGreater(y.val('wod_market^0'),x.val('wod_market^0'))
        self.assertEqual(z.val('wod_market^0'),x.val('wod_market^0'))

    def test_orders_share_cooldown_and_leave_law_alone(self):
        for key in ('survey','clinic'):
            x=Session()
            x.click('register')
            x.click('order_'+key)
            x.run('wod_update_services')
            self.assertEqual(x.pp,490)
            self.assertEqual(x.val('wod_served' if key=='clinic' else 'wod_coverage'),1 if key=='clinic' else 2)
            for other in ('clinic','survey'):
                with self.assertRaises(ValueError):x.click('order_'+other)
            self.assertEqual(x.val('wod_cap'),0)
            self.assertNotIn('wod_act',x.flags)

    def test_order_expiry_and_status(self):
        for kind,button,active in [(1,'early','Staff reassigned'), (2,'order_survey','Survey team assigned'), (3,'order_clinic','Clinic team assigned')]:
            x=Session()
            x.v.update({'global.num_days':12735,'wod_intel':3})
            if kind!=1:x.click('register')
            self.assertEqual(x.text('WODDetail'),'Available')
            x.click(button)
            self.assertEqual(x.text('WODDetail'),active)
            self.assertEqual(x.val('wod_order_until'),12915)
            x.days(179)
            for other,tab in [('early',2),('order_survey',8),('order_clinic',8)]:
                x.v['wod_tab']=tab
                with self.assertRaises(ValueError):x.click(other)
            self.assertEqual(x.pp,490)
            self.assertEqual(x.text('WODDetail'),active)
            x.run('wod_update_services')
            self.assertEqual((x.val('wod_coverage'),x.val('wod_served')),(5 if kind==2 else 3,1 if kind==3 else 0))
            x.days(1)
            x.run('wod_update_services')
            self.assertEqual((x.val('wod_coverage'),x.val('wod_served')),(3,0))
            self.assertEqual(x.text('WODDetail'),'Available')
            x.click('order_survey')
            self.assertEqual(x.val('wod_order_until'),13095)
            self.assertEqual(x.pp,480)
        x=Session()
        x.flags.add('wod_relief')
        with self.assertRaises(ValueError):x.click('early')
        self.assertEqual(x.text('WODDetail'),'Staff reassigned')
        x.flags.discard('wod_relief')
        x.pp=2
        self.assertEqual(x.text('WODDetail'),'Requires 10 political power')
        x.v['wod_staff']=0
        self.assertEqual(x.text('WODDetail'),'No team available')

    def test_ordinary_statute_between_votes(self):
        x=Session()
        x.committee()
        x.v.update(wod_ordinary=7,wod_cap=6,usa_last_house_support=222,usa_last_senate_support=63)
        x.run('wod_record_ordinary')
        self.assertEqual((x.val('wod_book_kind^0'),x.val('wod_book_house^0'),x.val('wod_book_cap^0')),(7,222,6))
        self.assertEqual((x.val('wod_phase'),x.val('wod_house_text'),x.val('wod_offer')),(5,10,10))
        self.assertNotIn('USA90_apply_congress_result',x.signals)
        x.days(16)
        x.choose(2)
        self.assertEqual((x.val('wod_book_kind^1'),x.val('wod_book_house^1'),x.val('wod_book_cap^1')),(0,239,10))

    def test_legacy_conference_upgrade(self):
        x=Session()
        x.flags.update({'wod_pending','wod_act'})
        x.v.update(wod_phase=7,wod_laws=2,wod_offer=10,wod_house_text=10,wod_senate_text=12,
                   wod_amended=1,wod_concession=1,wod_cap=8,wod_penalty_draft=1)
        x.run('wod_ensure_country')
        x.run('wod_ensure_country')
        self.assertEqual((x.val('wod_book_kind^num'),x.val('wod_book_cap^0')),(1,8))
        self.assertEqual((x.val('wod_offer'),x.val('wod_house_text')),(12,10))
        x.click('house_conf')
        self.assertEqual((x.val('wod_fiscal_backing'),x.val('wod_amended')),(1,0))

    def test_briefing_tracks_live_floor(self):
        x=Session()
        x.committee()
        self.assertIn('floor is free',x.text('WODNeedBill'))
        x.days(1)
        self.assertIn('[?wod_days|0]',x.text('WODNeedBill'))
        self.assertNotIn('can wait',x.text('WODNeedBill'))
        x.days(15)
        self.assertIn('awaiting a decision',x.text('WODNeedBill'))
        x.choose(2,1)
        x.click('override')
        x.days(1)
        self.assertIn('[?wod_days|0]',x.text('WODNeedBill'))
        self.assertIn('[WODCustodyEstimate]',build.LOC['wod_ui_reported_load'])
        x.days(10)
        self.assertEqual('No bill is pending.',x.text('WODNeedBill'))

    def test_engine_identifiers(self):
        registered=(M/'common/synchronized_dynamic_tokens/CWIC_drug_policy.txt').read_text().split()
        body=(M/'common/scripted_effects/CWIC_drug_legislation.txt').read_text()
        self.assertEqual(set(re.findall(r'token:(wod_\w+)',body)),set(registered))
        self.assertTrue(set(registered).issubset(build.LOC))
        for effect in (M/'common/scripted_effects').glob('CWIC_drug*.txt'):
            self.assertNotRegex(effect.read_text(),r'\$\w+\$')

    def test_kansas_city_report_visibility(self):
        show=get(get(GUI,'triggers'),'wod_ui_crossborder_visible')
        kc=next(i for i,(name,_,_) in enumerate(build.METROS) if name=='Kansas City')
        for date in ((1949,5,23),(1980,1,1)):
            x=Session()
            x.date=date
            x.run('wod_open_metros')
            x.v.update(wod_tab=1,wod_city_view=1,wod_metro=kc,wod_location=build.METROS[kc][1])
            # The city line alone explains missing or pending returns.
            status='awaiting city returns' if date[0]==1980 else 'no permanent report yet'
            self.assertIn(status,x.text('WODMetroLine'))
            self.assertFalse(x.test(show),date)
            # An early hotspot can open Kansas City before its census year.
            x.v.update({'1700.wod_local_report':61,'wod_coverage':8})
            x.run('wod_metro_month')
            for i,(name,_,_) in enumerate(build.METROS):
                x.v['wod_metro']=i
                self.assertEqual(x.test(show),i==kc,(date,name))
            x.v['wod_metro']=kc
            self.assertIn('Reported strain',x.text('WODMetroLine'))
            self.assertEqual(x.val('wod_mo_share')+x.val('wod_ks_share'),x.val(f'wod_reported^{kc}'))
            # Regional offices retain the previous city index.
            x.v['wod_city_view']=0
            self.assertFalse(x.test(show))
            x.v.update(wod_city_view=1,wod_metro=15)
            self.assertFalse(x.test(show))
        self.assertIn('[?wod_mo_share|0]',build.LOC['wod_ui_crossborder'])
        self.assertIn('[?wod_ks_share|0]',build.LOC['wod_ui_crossborder'])

    def test_metro_scope(self):
        x=Session()
        x.v.update({'1638.wod_local_harm':52,'1638.wod_local_report':61,'wod_coverage':8})
        x.run('wod_metro_month')
        self.assertEqual(x.val('wod_listed^15'),1)
        self.assertEqual(x.val('wod_cases^15'),53)
        self.assertEqual(x.val('wod_reported^15'),62)
        self.assertEqual(x.val('wod_listed^0'),0)
        self.assertNotRegex((M/'common/scripted_effects/CWIC_drug_data.txt').read_text(),r'\b\d+\.(?:wod_|state_population_k)')
    def test_early_controls_and_cabinet(self):
        x=Session()
        x.date=(1949,5,23)
        x.flags.difference_update({'wod_reform_open','ak_hi_state'})
        x.v['wod_era']=0
        for key in ('draft','grant'):
            with self.assertRaises(ValueError): x.click(key)
        self.assertFalse(x.val('wod_phase'))
        x.click('tab6')
        for key in ('cabinet_title','publicreview'):
            show=get(get(GUI,'triggers'),'wod_ui_'+key+'_visible')
            self.assertFalse(x.test(show))
            x.flags.add('wod_story_1')
            self.assertTrue(x.test(show))
            x.flags.remove('wod_story_1')
        x.date=(1968,1,1)
        x.click('tab2')
        x.click('draft')
        self.assertEqual(x.val('wod_phase'),1)

    def test_interface_regressions(self):
        for key,txt in build.LOC.items():
            self.assertLess(txt.count('$[?'),2,key)
        tips=[s for k,s in build.LOC.items() if k.startswith('wod_ui_state_') and k.endswith('_tt')]
        self.assertEqual(len(tips),51)
        for tip in tips: self.assertRegex(tip,r'\[\d+\.GetName\]')
        jump=get(get(script('common/scripted_guis/CWIC_drug_policy.txt'),'scripted_gui'),'wod_jump_return_gui')
        self.assertIsNone(get(jump,'parent_window_token'))
        self.assertIn('usa_congress_expanded',repr(get(get(GUI,'effects'),'wod_ui_congress_click')))

    def test_bookmark_congress(self):
        # Each historical focus that requests a bill must be settled before the 1980 queue starts.
        history=(M/'history/countries/USA - United States.txt').read_text(encoding='utf-8-sig')
        early,late=history.split('\n1980.1.1 = {',1)
        self.assertNotIn('set_country_flag = ak_hi_state',early)
        setup=late.split('\n}',1)[0]
        self.assertIn('set_country_flag = ak_hi_state',setup)
        self.assertIn('USA_refresh_congress_senate_size = yes',setup)
        for state,seats in ((463,{'senator^1':'2','senator^2':'1'}),(629,{'senator^0':'1','senator^2':'1'})):
            block=get(parse(setup),str(state))
            self.assertEqual({k:v for effect,_,args in block if effect=='set_variable' for k,_,v in args},seats)
        completed=set(re.findall(r'complete_national_focus = (\w+)',early))
        requests=set()
        for key,_,focus in get(script('common/national_focus/USA_Eisenhower_1956.txt'),'focus_tree'):
            if key=='focus' and get(focus,'id') in completed:
                requests.update(v for k,_,v in get(focus,'completion_reward',[]) if k=='set_country_flag')
        queue=(M/'common/scripted_effects/USA_congress_bill_queue.txt').read_text()
        requests.intersection_update(re.findall(r'has_country_flag = (\w+)',queue))
        self.assertIn('Admission_of_Alaska_and_Hawaii_vote',requests)
        self.assertIn('Narcotics_Manufacturing_Act_vote',requests)
        self.assertTrue(requests.issubset(set(re.findall(r'clr_country_flag = (\w+)',setup))))

    def test_shapes(self):
        import native_probe
        for year in (1949,1980):
            raw=native_probe.probe(year)
            self.assertEqual(raw.count('{'),raw.count('}'))
            self.assertEqual(raw.count('CWIC_WOD|PASS'),12)
            self.assertEqual(raw.count('CWIC_WOD|FAIL'),12)
            self.assertLess(raw.index('CWIC_WOD|PASS|history'),raw.index('CWIC_WOD|MONTH|PASS'))
            self.assertLess(raw.index('CWIC_WOD|MONTH|PASS'),raw.index('USA_finish_congress_vote'))
            self.assertLess(raw.index('USA_finish_congress_vote'),raw.index('wod_open_draft'))
        self.assertEqual(len(build.US),51)
        self.assertEqual(len({t[0] for t in build.CAMPAIGNS}),16)
        self.assertEqual(len(build.SUB),23)
        self.assertEqual(len(build.METROS),60)
        self.assertEqual(len(set(build.US.values())),51)
        self.assertEqual(len(EVENTS),len(build.EVENTS)-1)
        texts=[p for p in build.OUT if p.suffix!='.png']
        all_scripts=' '.join(p.read_text(encoding='utf-8-sig') for p in texts +
                             list((M/'common/scripted_effects').glob('CWIC_drug*.txt')))
        for name in set(re.findall(r'\b(wod_\w+)\s*=\s*yes\b',all_scripts)):
            self.assertIn(name,EFFECTS)
        for event_id in re.findall(r'\bid = (cwicdrugs\.\d+)',all_scripts):
            self.assertIn(event_id,EVENTS)
        for name in re.findall(r'\[(WOD\w+)\]',all_scripts):
            self.assertIn('name = '+name+'\n',all_scripts)
        for button in re.findall(r'buttonType = \{ name = "(wod_\w+)"',all_scripts):
            self.assertIn(button+'_click = {',all_scripts)
            self.assertIn(button,build.LOC)
        self.assertNotRegex(' '.join(build.LOC.values()),r'\[\?wod_(market|local_harm|local_market|cases|integrity)\b')
        self.assertTrue(all((p.read_bytes() if p.suffix=='.png' else p.read_bytes().replace(b'\r\n',b'\n'))==b for p,b in build.OUT.items()))
        # Every picture the window names is drawn by the generator, and every drawn picture is a real PNG.
        for sprite in set(re.findall(r'(?:spriteType|quadTextureSprite) = "(GFX_wod_\w+)"',all_scripts)):
            self.assertIn('name = "'+sprite+'"',all_scripts)
        for texture in set(re.findall(r'texturefile = "(gfx/interface/drug_policy/[^"]+)"',all_scripts)):
            self.assertTrue(build.OUT[M/texture].startswith(b'\x89PNG'))
        for p in texts:
            if p.suffix!='.yml':script(p)
        states={int(re.match(r'\d+',p.stem)[0]) for p in (M/'history/states').glob('*.txt') if re.match(r'\d+',p.stem)}
        self.assertFalse(set(build.usa_ids).difference(states))
        self.assertFalse(set(sum(build.REGIONS.values(),[])).difference(states))
        for e in re.findall(r'\bid = (cwicdrugs\.\d+)', '\n'.join(p.read_text(encoding='utf-8-sig') for p in (M/'common/scripted_effects').glob('CWIC_drug*.txt'))):
            self.assertIn(e,EVENTS)
        for _,key,x,y,w,h,_ in build.BOXES:
            self.assertTrue(0<=x<=build.WIDTH-w and 0<=y<=build.HEIGHT-h,key)
    def test_withdrawal_is_not_a_defeat(self):
        x=Session()
        x.click('draft')
        x.click('committee')
        x.click('withdraw')
        self.assertNotIn('wod_pending',x.flags)
        self.assertEqual((x.val('wod_phase'),x.val('wod_defeats')),(0,0))
        self.assertNotIn('USA90_apply_congress_result',x.signals)
        self.assertNotIn('cwicdrugs.3',x.signals)
        x.click('draft')
        self.assertEqual(x.val('wod_phase'),1)
    def test_costs_return_after_insurgency(self):
        x=Session()
        x.v.update(wod_cap=10,wod_funded=6,wod_enforce=4)
        x.run('wod_rebalance')
        cost=(x.val('wod_health_cost'),x.val('wod_police_cost'))
        self.assertGreater(min(cost),0)
        x.flags.add('active_insurgency')
        x.run('wod_rebalance')
        self.assertEqual((x.val('wod_health_cost'),x.val('wod_police_cost')),(0,0))
        restore=[n for n in EFFECTS['wod_monthly'] if n[0]=='if' and 'wod_costs_suspended' in str(n)]
        self.assertEqual(len(restore),1)
        x.exec(restore)
        self.assertEqual(x.val('wod_police_cost'),0)
        x.flags.discard('active_insurgency')
        x.exec(restore)
        self.assertEqual((x.val('wod_health_cost'),x.val('wod_police_cost')),cost)
        self.assertNotIn('wod_costs_suspended',x.flags)

if __name__=='__main__':
    unittest.main(verbosity=2)
