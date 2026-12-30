"""Test the checked-in CWIC scripts with a small deterministic interpreter.

Unsupported triggers fail loudly. This never starts HOI4, simulates combat or
attempts to predict how long AI convention choices take.
"""
import sys
sys.dont_write_bytecode=True
import copy
from collections import Counter
from elections import *
from agendas import bill_token, read_trees
sys.path.insert(0,str(HERE.parent/'bug_crawl'))
from xref_check import parse

def tree(path):
    r,issues=parse(read(path))
    assert not issues,(path,issues[:5])
    return r

def load(folder,filenames):
    return [n for f in filenames for n in tree('common/'+folder+'/'+f+'.txt').children]

effects={n.key:n for n in load('scripted_effects',['USA_civic_legacy','USA_civic_elections','USA_congress_vote_effects','CWIC_1980_calendar_USA'])}
triggers={n.key:n for n in load('scripted_triggers',['USA_civic_eligibility','CWIC_1990s_triggers'])}
extra=tree('events/USA_civic.txt').getall('country_event')
normal=[n for n in tree('events/USA.txt').getall('country_event') if re.fullmatch(r'usa\.(1980|1984|1988|1992|1996|2000)[123]',n.scalar('id'))]
events={n.scalar('id'):n for n in normal+extra}
assert len(normal)==18 and len(events)==len(extra)+18
def days(s):
    y,m,d=map(int,s.split('.'))
    return (y*12+m)*31+d
def compare(a,op,b):
    if op=='=':return a==b
    if op=='>':return a>b
    if op=='<':return a<b
    raise ValueError(op)

class Run:
    def __init__(self):
        self.flags=set()
        self.globals=set()
        self.vars={'US_HOUSE_SIZE':435,'gop_house_caucus':220,'global.num_days':0}
        self.arrays=defaultdict(list)
        self.date='1980.1.1'
        self.tree=None
        self.party='Social_Democratic'
        self.rule='DEFAULT'
        self.guided=False
        self.ideas=set()
        self.queue=[]
        self.loads=[]
        self.leader='Jimmy Carter'
        self.actions=Counter()
    def var(self,v):
        if v.startswith('token:'):return v
        if re.match(r'^-?\d',v):return float(v)
        return self.vars.get(v,0)
    def test(self,n):
        k,v=n.key,n.value
        if k in ('limit','trigger','AND'):return all(self.test(c) for c in n.children)
        if k=='OR':return any(self.test(c) for c in n.children)
        if k=='NOT':return not any(self.test(c) for c in n.children)
        if k=='always':return v=='yes'
        if k=='is_ai':return v=='no'
        if k=='tag':return v=='USA'
        if k=='has_capitulated':return v=='no'
        if k=='has_government':return self.party==v
        if k=='is_in_array':return self.var(n.scalar('value')) in self.arrays[n.scalar('array')]
        if k=='has_variable':return v in self.vars
        if k=='has_country_flag':return v in self.flags
        if k=='has_global_flag':return v in self.globals
        if k=='has_idea':return v in self.ideas
        if k=='country_exists':return True
        if k=='has_completed_focus':return False
        if k=='date':return compare(days(self.date),n.op,days(v))
        if k=='has_country_leader':return self.leader==n.scalar('name').strip('"')
        if k=='has_game_rule':return self.rule==n.scalar('option')
        if k=='count_triggers':return sum(self.test(c) for c in n.children if c.key!='amount')>=int(n.scalar('amount'))
        if k=='check_variable':
            x=n.children[0]
            return compare(self.var(x.key),x.op,self.var(x.value))
        if k.startswith('cwic80_guided_election_') or k=='cwic80_us_electoral_government':return self.guided
        if k in triggers:return all(self.test(c) for c in triggers[k].children)==(v=='yes')
        raise AssertionError(('unknown trigger',k,v))
    def execute(self,n):
        taken=False
        for c in n.children:
            k,v=c.key,c.value
            if k in ('if','else_if','else'):
                if k=='if':taken=False
                if not taken and (k=='else' or self.test(c.get('limit'))):
                    self.execute(c)
                    taken=True
            elif k in ('limit','name','trigger','ai_chance','custom_effect_tooltip','log'):continue
            elif k=='set_country_flag':self.flags.add(v)
            elif k=='set_global_flag':self.globals.add(v)
            elif k=='clr_country_flag':self.flags.discard(v)
            elif k=='clr_global_flag':self.globals.discard(v)
            elif k=='add_to_array':
                x=c.children[0]
                self.arrays[x.key].append(self.var(x.value))
            elif k in ('set_variable','add_to_variable','subtract_from_variable','set_temp_variable'):
                x=c.children[0]
                self.vars[x.key]=self.var(x.value) if k.startswith('set_') else self.var(x.key)+(-1 if k=='subtract_from_variable' else 1)*self.var(x.value)
            elif k in ('multiply_variable','divide_variable'):
                x=c.children[0]
                self.vars[x.key]=self.var(x.key)*(self.var(x.value) if k=='multiply_variable' else 1/self.var(x.value))
            elif k=='round_variable':self.vars[v]=round(self.var(v))
            elif k=='clear_variable':self.vars.pop(v,None)
            elif k=='clamp_variable':
                var=c.scalar('var')
                self.vars[var]=min(self.var(c.scalar('max')),max(self.var(c.scalar('min')),self.var(var)))
            elif k=='country_event':self.queue.append(v or c.scalar('id'))
            elif k=='load_focus_tree':
                self.tree=v
                self.loads.append(v)
            elif k=='create_country_leader':self.leader=c.scalar('name').strip('"')
            elif k=='set_politics':self.party=c.scalar('ruling_party')
            elif k in effects:self.execute(effects[k])
            elif k.startswith('USA90_finish_'):self.flags.add('USA90_'+k.split('_')[2]+'_election_resolved')
            elif k in ('retire_country_leader','add_political_power','add_stability') or k.endswith('_super_event'):self.actions[k]+=1
            else:raise AssertionError(('unknown effect',k,v))
    def allowed(self,n):
        return not n.get('trigger') or self.test(n.get('trigger'))
    def options(self,id):
        n=events[id]
        assert self.allowed(n),id
        if n.get('immediate'):self.execute(n.get('immediate'))
        return [c for c in n.getall('option') if self.allowed(c)]
    def pick(self,id,index=0):
        self.execute(self.options(id)[index])
    def use(self,id):self.execute(effects[id])

def verify_sources():
    loc=read('localisation/english/USA_civic_l_english.yml')
    keys=re.findall(r'(?m)^ (\S+):0 ".+"$',loc)
    assert len(set(keys))==len(keys)==len(loc.splitlines())-1
    keys=set(keys)
    for n in events.values():
        for c in n.iter():
            if c.key in ('title','desc','text','name') and c.value and c.value.startswith(('usl_','uslife.')):
                assert c.value in keys,c.value
            if c.key=='country_event':
                i=c.value or c.scalar('id')
                if i.startswith('uslife.'):assert i in events,i
    focus=load('national_focus',['USA_civic_terms','USA_1990s_Administrations','USA_1990s_Shared'])
    ids=[n.scalar('id') for n in focus if n.key in ('focus_tree','shared_focus')]
    assert len(set(ids))==len(ids)
    files=read_trees()
    shared=set(ids)
    for path in sorted((MOD/'common/national_focus').glob('USA*.txt')):
        if path.name=='USA_civic_terms.txt':continue
        shared.update(re.findall(r'\bid\s*=\s*(\w+)',read(path)))
    for n in focus:
        for c in n.iter():
            if c.key in ('focus','shared_focus') and c.value:assert c.value in shared,c.value
        if n.key=='shared_focus' and n.scalar('id').startswith('USL_'):
            assert n.scalar('id') in keys and n.scalar('id')+'_desc' in keys
    # Each seven-step agenda needs distinct art for alternatives and outcomes.
    sprites=dict(re.findall(r'name\s*=\s*"([^"]+)"\s+texturefile\s*=\s*"([^"]+)"',
                            read('interface/CWIC_Generic_Icons.gfx')))
    icons={n.scalar('id'):n.scalar('icon') for n in focus
           if n.key=='shared_focus' and n.scalar('id').startswith('USL_')}
    for k in set(icons.values()):
        assert k in sprites and (MOD/sprites[k]).is_file(),k
    labels=dict(re.findall(r'(?m)^ (USL_\w+):0 "(.+)"$',loc))
    for k in icons:
        if k.endswith('_bill'):
            root=k.removesuffix('_bill')
            art=[icons[root+s] for s in ('','_floor','_deal','_bill','_won','_lost','_record')]
            assert len(set(art))==7,root
            assert len(labels[k])<=32 and not re.search(r'Act\d+|_',labels[k]),labels[k]
    for n in effects.values():
        for c in n.iter():
            if c.key=='load_focus_tree':assert c.value in files or c.value in ids,c.value
    # Both the existing and the generated trees open on the domestic agenda.
    anchored=set()
    for path in set(files.values())|{MOD/'common/national_focus/USA_civic_terms.txt'}:
        for t in blocks(read(path),'focus_tree'):
            for f in re.findall(r'shared_focus = (USL_\w+)',t):
                assert f in ids,(path,f)
                if f.startswith('USL_session_'):continue
                assert 'initial_show_position = { focus = '+f+' }' in t,(path,f)
                anchored.add(f)
    assert anchored=={k.removesuffix('_bill') for k in icons if k.endswith('_bill')}
    for path in ['common/decisions/categories/USA_civic.txt','common/decisions/USA_civic.txt','common/on_actions/USA_civic.txt','common/scripted_localisation/USA_civic.txt','interface/USA_civic.gfx','common/scripted_effects/CWIC_1980_calendar_USA.txt']:
        tree(path)
    for key in stock:assert 'usl_install_'+key in effects,key
    q=read('common/scripted_effects/USA_congress_bill_queue.txt')
    # Direct-start history completes old focuses, which normally queue bills.
    # Every inherited trigger must be retired before the first daily vote.
    hist=read('history/countries/USA - United States.txt')
    old=blocks(hist,r'1960\.1\.1')[0]
    opening=next(b for b in blocks(hist,r'1980\.1\.1') if 'USA_1980s_crises_start_1980' in b)
    done=set(re.findall(r'complete_national_focus = (\w+)',old))
    inherited={k for f in blocks(read('common/national_focus/USA_Eisenhower_1956.txt'),'focus')
               if re.search(r'\bid = (\w+)',f)[1] in done for k in re.findall(r'set_country_flag = (\w+)',f)}
    queued=inherited & set(re.findall(r'has_country_flag = (\w+).*?activate_decision = \w+',q))
    assert queued and queued==set(re.findall(r'clr_country_flag = (\w+)',opening))
    assert 'set_country_flag = ak_hi_state' in opening and 'USA_refresh_congress_senate_size = yes' in opening
    assert 'senate_pvi_set_1980 = yes' in opening and 'senate_caucus_calc = yes' in opening
    init=read('common/scripted_effects/Initialization.txt')
    house=blocks(init,'american_house_election')[0]
    assert house.index('american_house_pvi_set = yes') < house.index('base_dem_performance = 0.50')
    years=blocks(init,'american_house_pvi_set')[0]
    for y in range(1980,2001,2):
        row,=[r for r in blocks(years,'else_if') if f'date > {y-1}.12.31' in r]
        cohort=min(1996,y-y%4)
        assert f'date < {y+1}.1.1' in row and f'senate_pvi_set_{cohort} = yes' in row
        assert 'national_d_pvi_enviroment =' in row and 'gerrymandering_d_bias =' in row
        assert blocks(init,f'senate_pvi_set_{cohort}')
    for state,seats in [('463',{'1':'2','2':'1'}),('629',{'0':'1','2':'1'})]:
        assert dict(re.findall(r'senator\^(\d) = (\d)',blocks(opening,state)[0]))==seats
    for cls in ('I','II','III'):
        vote=blocks(init,'senate_election_state_'+cls+'_effect')[0]
        assert 'USA.base_dem_performance' in vote and 'USA.gerrymandering_d_bias' in vote
        assert 'ROOT.' not in vote
    for v in profiles.values():
        for b in (v[2],v[5]):
            assert 'has_country_flag = '+b+'_Vote' in q and 'activate_decision = '+bill_token(b) in q,b
    generated=read('common/national_focus/USA_civic_terms.txt')+read('events/USA_civic.txt')
    for name in set(re.findall(r'set_country_flag = (\w+_Vote)\b',generated)):
        assert 'has_country_flag = '+name in q,name
    # The native engine resolves these names before any on-action runs.
    used=set()
    for path in (MOD/'common/scripted_effects').glob('USA_civic*.txt'):
        used.update(re.findall(r'\btoken:(usl_\w+)',read(path)))
    registrations=Counter()
    for path in (MOD/'common/synchronized_dynamic_tokens').glob('*.txt'):
        registrations.update(line.split('#',1)[0].strip() for line in read(path).splitlines())
    assert used and all(registrations[k]==1 for k in used),sorted(k for k in used if registrations[k]!=1)
    print(len(used),'presidential tokens registered exactly once.')
    ideology=''.join(read(p) for p in (MOD/'common/ideologies').glob('*.txt'))
    for name in {data(k,y)[2] for y in races for k,g in races[y]}:
        assert re.search(r'\b'+name+r'\s*=',ideology),name
    gfx=read('interface/eventpictures.gfx')+read('interface/CWIC_Generic_Icons.gfx')
    art=set(re.findall(r'(?:icon|picture) = (GFX_\w+)',generated))
    for name in art:
        texture=re.search(r'name = "'+name+r'"\s*texturefile = "([^"]+)"',gfx)
        assert texture,name
        if not name.startswith('GFX_report_event_'):assert (MOD/texture[1]).exists(),texture[1]
    # Positions within each elective agenda must be unique.
    for root in [i for i in ids if re.fullmatch(r'USL_(?!tree_).+_\d\d_[12]',i)]:
        group=[a for a in focus if a.scalar('id')==root or a.scalar('id').startswith(root+'_')]
        assert len(group)==len({(n.scalar('x'),n.scalar('y')) for n in group})==7,root
    print('Source checks passed.',len(keys),'keys,',len(events),'events,',len(stock),'original outcomes.')

def nominate(r,k,g,y):
    for n in triggers['usl_can_'+key(k,y)].children:
        if n.key=='has_country_flag':r.flags.add(n.value)
        if n.key=='has_global_flag':r.globals.add(n.value)
        if n.key=='has_country_leader':r.leader=n.scalar('name').strip('"')
        if n.key=='OR' and n.get('has_global_flag') and not r.test(n):
            r.globals.add(n.scalar('has_global_flag'))
    assert all(r.test(n) for n in triggers['usl_can_'+key(k,y)].children),(k,y,r.globals,r.flags)
    if g==2:return
    r.date=f'{y}.8.1'
    page=f'usa.{y}{g+1}'
    visited=set()
    while page not in visited:
        visited.add(page)
        choices=r.options(page)
        pick=next((n for n in choices if n.scalar('set_global_flag')==nominee(k,y)),None)
        if pick:
            r.execute(pick)
            assert 'usl_ticket_'+key(k,y) in r.flags
            return
        more=next(n for n in choices if n.get('country_event'))
        r.execute(more)
        page=r.queue.pop()
    raise AssertionError(('unreachable nominee',k,y,visited))

def tickets_check():
    count=0
    agenda_refs={k:read(path) for k,path in read_trees().items()}
    for b in blocks(read('common/national_focus/USA_civic_terms.txt'),'focus_tree'):
        agenda_refs[re.search(r'id = (\w+)',b)[1]]=b
    for y,field in races.items():
        for k,g in field:
            name,pic,*_=data(k,y)
            assert (MOD/portrait_file(pic)).is_file(),pic
            r=Run()
            nominate(r,k,g,y)
            r.date='2000.11.7' if y==2000 else f'{y}.11.4'
            options=r.options('usa.'+str(y)+'3')
            opt=events['usa.'+str(y)+'3'].getall('option')[field.index((k,g))]
            assert opt in options,(k,y)
            r.execute(opt)
            if y==2000:
                assert not r.loads and not r.actions['retire_country_leader']
                r.use('usl_handover')
            assert r.leader==name and r.party==party[g],(k,y,r.leader)
            assert history(k,y) in r.globals and 'usl_winner_'+key(k,y) in r.flags
            assert [s for s in r.flags if s.startswith('usl_vp_')]==['usl_vp_'+vice(k,y)]
            assert not any(nominee(k2,y) in r.globals for k2,g2 in field)
            assert len(r.loads)==int(y<2000)
            if y<2000:
                assert r.vars['usl_term']==(2 if any(v in r.globals for v in before(k,y)) else 1)
                assert 'shared_focus = USL_'+key(k,y)+'_'+str(int(r.vars['usl_term'])) in agenda_refs[r.tree],(k,y,r.tree)
            count+=1
    print('Installed all',count,'tickets and checked leaders, running mates, cleanup and term loads.')

def elections_check():
    r=Run()
    def can(k,y):
        return all(r.test(c) for c in triggers['usl_can_'+key(k,y)].children)
    assert not can('biden',1988)
    r.pick('uslife.12',1)
    assert can('biden',1988) and can('trump',1992) and not can('trump_dem',1992)
    r.pick('uslife.13',1)
    assert can('trump_dem',1988) and not can('trump',1988)
    r.globals.update(['trump_88','trump_92'])
    assert not can('trump_dem',1996) and not can('trump',1996)
    r.globals.add('anderson_gop_nominee_1980')
    assert not can('anderson_ind',1980)
    for y in (1992,1996):
        for k,g in races[y]:
            if not force(k,y):continue
            r=Run()
            r.date=str(y)+'.8.1'
            r.rule=force(k,y).split('option = ')[1].split()[0]
            r.globals.add('jfk_60')
            for party_id in [0,1]:
                page=f'usa.{y}{party_id+1}'
                for step in range(12):
                    opts=r.options(page)
                    assert opts,(page,k)
                    r.execute(opts[0])
                    if f'usl_party{party_id}_{y}' in r.flags:break
                    page=r.queue.pop()
                else:raise AssertionError(('loop',page,k))
            r.date='2000.11.7' if y==2000 else f'{y}.11.4'
            opts=r.options('usa.'+str(y)+'3')
            assert len(opts)==1,(k,len(opts),r.globals)
            r.execute(opts[0])
            assert history(k,y) in r.globals,k
    for origin in ('1949','1980'):
        r=Run()
        r.globals.add('carter_76' if origin=='1980' else 'ford_76')
        for y in races:
            r.date=str(y)+'.8.1'
            for g in (1,2):r.pick('usa.'+str(y)+str(g))
            r.date='2000.11.7' if y==2000 else f'{y}.11.4'
            opt=r.options('usa.'+str(y)+'3')
            assert len(opt)>=2,(y,len(opt))
            r.execute(opt[int(y<=1988)])
            if y==2000:r.use('usl_handover')
            if y in [1984,1996]:assert r.vars['usl_term']==2,(y,r.globals)
        assert len(r.loads)==5 and 'usl_inaugurated' in r.flags
    for final in ('halt','remand','review','decline'):
        r=Run()
        r.date='2000.11.4'
        assert not r.allowed(events['usa.20003'])
        r.date='2000.11.7'
        r.pick('usa.20003',-1)
        assert r.queue==['uslife.200'] and 'usl_inaugurated' not in r.flags
        r=copy.deepcopy(r)
        r.pick(r.queue.pop(),int(final=='decline'))
        if final!='decline':
            r.pick(r.queue.pop(),int(final=='review'))
            if final!='review':r.pick(r.queue.pop(),int(final=='remand'))
            if final!='halt':r.pick(r.queue.pop(),0)
        assert not r.actions['retire_country_leader'] and 'usl_certified' in r.flags
        daily=tree('common/on_actions/USA_civic.txt').get('on_actions').get('on_daily_USA').get('effect')
        # The daily pulse can run at 22:00, later than midnight on Jan 19.
        assert 'NOT = { date < 2001.1.20 }' in read('common/on_actions/USA_civic.txt')
        r.date='2001.1.19'
        r.execute(daily)
        assert 'usl_inaugurated' not in r.flags
        r.date='2001.1.20'
        r.execute(daily)
        r.date='2001.1.21'
        r.execute(daily)
        r.use('usl_handover')
        assert r.actions['retire_country_leader']==1 and not r.loads and r.queue==['USA90.30']
        assert r.leader==('George W. Bush' if final in ('halt','decline') else 'Al Gore')
    print('Both campaign histories, party rules, term limits, normal contests and four recount paths passed.')

def policy_check():
    # The presidency that opens a vote and the presidency that receives the
    # result must both survive even when an election intervenes.
    r=Run()
    r.date='1988.10.20'
    r.use('usl_install_reagen_84')
    r.vars.update(usa_current_legislation='token:Farm_Subsidy_Elimination_Vote',usa_vote_house_required=217,usa_vote_senate_required=51,supseat=230,supseat_sen=51)
    r.use('USA_begin_congress_vote')
    r.use('usl_install_bushsr_88')
    r.use('USA_record_congress_vote')
    assert r.arrays['usl_sponsors']==['token:usl_reagen_84']
    assert r.arrays['usl_executives']==['token:usl_bushsr_88']
    assert r.arrays['usl_house']==[230] and r.arrays['usl_senate']==[51]
    for passed in (False,True):
        r=Run()
        r.date='1994.10.1'
        for b in ('Crime_Control_Act','Personal_Responsibility_and_Work_Act','Gambling_and_Telecommunication_Deregulation_Act'):
            r.vars.update(usa_current_legislation='token:'+bill_token(b),usa_vote_house_required=217,usa_vote_senate_required=51,supseat=217 if passed else 216,supseat_sen=51)
            r.use('USA_begin_congress_vote')
            r.use('USA_record_congress_vote')
            r.flags.discard('law_passing')
        for key in ('crime_bill','welfare_reform','telecom_act'):
            assert ('USA90_'+key+'_passed' in r.flags)==passed
        assert r.vars['usl_passed' if passed else 'usl_failed']==3
    r=Run()
    r.globals.update(['clinton_92','clinton_96'])
    r.date='2000.8.1'
    assert all(c.scalar('set_global_flag')!=nominee('clinton',2000) for c in r.options('usa.20001'))
    r.date='2000.11.7'
    r.ideas.add('Electoral_College_Abolition_Constitutional_Amendment_idea')
    r.pick('usa.20003',-1)
    assert not all(r.test(t) for t in triggers['usl_historic_contest'].children)
    r.use('usl_handover')
    assert 'usl_deadline' in r.flags and 'usl_inaugurated' in r.flags
    print('Cross-term sponsorship, paired legislative outcomes, term limits and alternate counting rules passed.')

def calendar_check():
    for alternate in (False,True):
        r=Run()
        r.guided=True
        r.globals.add('carter_76')
        for y,day,primary,challenger in [(1980,4,'reagen','carter'),(1984,6,'reagen','mondale'),(1988,8,'bushsr','dukakis'),(1992,3,'clinton','clinton'),(1996,5,'clinton','clinton')]:
            r.rule='CHALLENGER' if alternate and y<1992 else 'DEFAULT'
            r.date=f'{y}.11.{day}'
            assert not r.allowed(events[f'usa.{y}3'])
            r.use('cwic80_calendar_USA')
            count=len(r.loads)
            r.date=f'{y+1}.1.20'
            r.use('cwic80_calendar_USA')
            r.use('cwic80_calendar_USA')
            who=challenger if alternate else primary
            assert len(r.loads)==count+1 and history(who,y) in r.globals,(r.date,r.globals,r.flags)
            assert r.vars['usl_term']==(2 if (y==1996 or (y==1984 and not alternate) or (y==1980 and alternate)) else 1)
    print('Guided historical and challenger calendars passed with one inauguration per cycle.')

def farm_check():
    for k in ('dukakis','bushsr'):
        for passed in (True,False):
            for relief in (True,False):
                r=Run()
                r.use('usl_install_reagen_80')
                r.use('usl_install_reagen_84')
                assert r.tree=='USA_Reagan_1984'
                def vote(b,won):
                    r.flags.add('ak_hi_state')
                    r.vars.update(usa_current_legislation='token:'+bill_token(b),usa_vote_house_required=217,usa_vote_senate_required=0,supseat=217,supseat_sen=51 if won else 50)
                    r.use('USA_begin_congress_vote')
                    assert 'usl_law_'+b.lower()+'_passed' not in r.flags
                    r.use('USA_record_congress_vote')
                    assert r.vars['usa_last_senate_required']==51
                    r.flags.discard('law_passing')
                    result='usl_law_'+b.lower()
                    assert (result+'_passed' in r.flags)==won and (result+'_failed' in r.flags)!=won
                vote('Farm_Subsidy_Elimination',passed)
                r.use('usl_install_'+k+'_88')
                r=copy.deepcopy(r)
                vote('Farmer_Relief_Act',relief)
                assert r.arrays['usl_sponsors']==['token:usl_reagen_84','token:usl_'+k+'_88']
                assert r.arrays['usl_results']==[2-int(passed),2-int(relief)]
                assert r.vars['usl_passed']==int(passed)+int(relief)
    for n in range(300,342):
        assert len(events[f'uslife.{n}'].getall('option'))==(1 if n==341 else 2)
    decisions=read('common/decisions/USA_civic.txt')
    for mode in ('silent','resume'):
        assert 'NOT = { has_country_flag = usl_seen_341 }' in blocks(decisions,'usl_'+mode)[0]
    for quiet in (True,False):
        r=Run()
        if quiet:r.flags.add('usl_quiet')
        for y in range(1980,2001):
            for m in range(1,13):
                r.date=f'{y}.{m}.1'
                r.use('usl_monthly')
                r.use('usl_monthly')
        assert r.vars['usl_editions']==42
        assert len([id for id in r.queue if 300<=int(id.split('.')[1])<342])==(0 if quiet else 42)
        assert 'usl_farms_organizing' not in r.flags and 'usl_seen_farms_report' in r.flags
        assert 'uslife.11' not in r.queue
    print('Eight farm vote/transfer outcomes and both 252-month newspaper schedules passed.')

if __name__=='__main__':
    verify_sources()
    tickets_check()
    elections_check()
    calendar_check()
    policy_check()
    farm_check()
