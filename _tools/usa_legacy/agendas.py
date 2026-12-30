"""Add individual domestic agendas, keeping the mod's existing national branches."""
from tickets import *

NF="common/national_focus/"
pic="GFX_generic_focus_usa_capitol_accord"
# The congressional decision uses the original token. Short labels fit the tree.
BILL_LABELS = {
    'Alternative_Energy_Development_Fund_Act': 'Alternative Energy Fund',
    'Alternative_Energy_Tax_Incentives_Act': 'Clean Energy Tax Credits',
    'American_Manufacturing_Modernization_Act': 'Modernize American Factories',
    'American_Millenium_Rail_Act': 'American Millennium Rail Act',
    'Childhood_Healthcare_Access_Expansion_Act': 'Health Coverage for Children',
    'Congressional_Term_Limits_Constitutional_Amendment': 'Term Limits Amendment',
    'Consumer_Protection_Act84': 'Consumer Protection Act',
    'Federal_Housing_Authority_Reform_Act': 'Federal Housing Reform',
    'Fostercare_and_Adoption_Reform_Act': 'Foster Care and Adoption',
    'Kennedy_Gephardt_Medicare_Reform_Act': 'Medicare Reform',
    'Manufacturing_Modernization_and_Re_Training_Act': 'Factory Jobs and Retraining',
    'Minimum_Wage_Increase_Act84': 'Minimum Wage Increase Act',
    'Peace_Corp_Expansion_Act': 'Peace Corps Expansion Act',
    'Safeguarding_American_Manufacturing_Act': 'Protect American Manufacturing',
    'Urban_Corporate_Investment_Incentive_Act': 'Urban Investment Incentives',
    'Water_Resources_Modernization_Act': 'Modernize Water Systems',
}

def bill_name(bill):
    name=re.sub(r'Act\d{2}$','Act',bill.replace('_',' '))
    for raw,display in [('Peace Corp ', 'Peace Corps '),('Millenium','Millennium'),
                        ('Fostercare','Foster Care'),('Re Training','Retraining')]:
        name=name.replace(raw,display)
    return name

def focus(id,title,desc,x,y,cost,reward,parents='',extra='',icon=pic):
    label(id,title)
    label(id+'_desc',desc)
    text=f'id = {id}\nicon = {icon}\nx = {x}\ny = {y}\ncost = {cost}\n'
    if parents:text+='prerequisite = { '+' '.join('focus = '+a for a in parents.split())+' }\n'
    if extra:text+=extra+'\n'
    return effect('shared_focus',text+'ai_will_do = { base = 5 }\ncompletion_reward = {\n'+indent(reward)+'\n}')
def bill_token(bill):
    return bill+('_Decision' if bill=='Defense_Modernization_Act' else '_Vote')
def introduced(b):
    return 'is_in_array = { array = usa_introduced_congress_bills value = token:'+bill_token(b)+' }'
def bill_action(b):
    return when(introduced(b),'add_political_power = 15','set_country_flag = '+b+'_Vote custom_effect_tooltip = usl_queue_tt')
def bill_key(b):
    return 'usl_law_'+b.lower()
def national(year):
    if year<1990:return [f'USA_FP{suffix(year)}_The_State_Department','USA80MIL_American_Armed_Forces','USA80_The_CIA','USA80_Latin_America_Desk']
    return ['USA90_FP93_state_department','USA90_MIL93_force_posture_review','USA90_INT93_emerging_networks'] if year==1992 else ['USA90_FP97_global_engagement','USA90_MIL97_network_centric_force','USA90_INT97_pursue_al_qaeda']
def agenda(k,term):
    offset=1 if term==1 else 4
    return profiles[k][offset:offset+3]
def shared_agenda(k,term,y,standalone):
    title,b,conflict=agenda(k,term)
    holder=data(k,y)[0]
    use=key(k,y)+'_'+str(term)
    root='USL_'+use
    x=5 if y<1990 or standalone else 19
    row=11 if y<1990 and not standalone else 0
    entry='A second term' if term==2 else 'The first term'
    # Each term has a different issue, constituency and vote. Never presume passage.
    s=focus(root,title,conflict,x,row,4,mark('agenda_'+use)+'\n'+fire(500+2*list(profiles).index(k)+term),icon="GFX_generic_focus_usa_the_administration")
    a,bargain=root+'_floor',root+'_deal'
    s+=focus(a,'Take the case to the country',f'{holder} can take the dispute to local television and radio. A public pledge will rally supporters but makes a defeat harder to explain.',x-2,row+1,4,mark('public_'+use)+' add_political_power = 30',root,'mutually_exclusive = { focus = '+bargain+' }',icon='GFX_generic_focus_usa_presidential_broadcast')
    s+=focus(bargain,'A place at the table',f'{entry} in office gives {holder} a window to bargain with committee chairs. Bring the opposition into the room and share the credit.',x+2,row+1,4,mark('bargain_'+use)+' '+inc('floor_work')+' add_stability = 0.005 add_political_power = -10',root,'mutually_exclusive = { focus = '+a+' }')
    result=bill_key(b)
    s+=focus(root+'_bill',BILL_LABELS.get(b,bill_name(b)),f'The administration must steer the {bill_name(b)} through both chambers. If Congress has already considered this measure, review the recorded vote instead of introducing it twice.',x,row+2,6,bill_action(b),a+' '+bargain,icon="GFX_generic_focus_usa_capitol_papers")
    s+=focus(root+'_won','Deliver the appropriation',f'The bill passed. {holder} must see that the money and the implementing orders reach the people who made passage possible.',x-2,row+3,5,'add_stability = 0.01 '+inc('delivered')+' '+mark('delivery_'+use),root+'_bill','available = { has_country_flag = '+result+'_passed }',icon='GFX_generic_focus_usa_bill_passed')
    s+=focus(root+'_lost','Return to the districts','The original measure failed in Congress. Hold hearings outside Washington to preserve part of the coalition without claiming the bill became law.',x+2,row+3,5,'add_political_power = 25 '+mark('repair_'+use)+' '+inc('compromises'),root+'_bill','available = { has_country_flag = '+result+'_failed }',icon='GFX_generic_focus_usa_bill_rejected')
    s+=focus(root+'_record','Publish the roll call',f'Publish the vote on the {bill_name(b)} and explain its consequences while local organizers can still challenge the account. Earlier action without a surviving roll call stays unverified.',x,row+4,5,'add_political_power = 25 '+inc('hearings'),root+'_won '+root+'_lost',icon='GFX_generic_focus_politics_newspaper')
    return root,s
def agenda_events():
    script=''
    for j,k in enumerate(profiles):
        for term in [1,2]:
            title,b,conflict=agenda(k,term)
            script+=event(500+j*2+term,title,conflict+' The first meeting has ended without agreement. The committee will hear one delegation before the bill is drafted.',[
                choice('Give local witnesses the first hearing.',inc('outreach')+' '+inc('trust',2)+' add_political_power = -10 add_stability = 0.005',55),
                choice('Keep the committee chairs on side.',inc('floor_work')+' add_political_power = 15',45)])
    return script
def read_trees():
    out={}
    for path in sorted((MOD/NF).glob('USA_*198*.txt')):
        text=path.read_text(encoding='utf-8-sig')
        tree=re.search(r'focus_tree\s*=\s*\{\s*id\s*=\s*(\w+)',text)
        if tree:out[tree[1]]=path
    return out
def oldtree(k,y,t,trees):
    if y>1988 or k=='trump_dem':return None
    years={'bushsr':'bush','reagen':'reagan','ted_kennedy':'kennedy','anderson_ind':'anderson','inouye':'inoyue','dupont':'du_pont'}
    word=years.get(k,k)
    if k=='mcdonald' and y==1988:return 'USA_McDonald_1988' if t==2 else None
    if k=='mcgovern' and y==1988:return 'USA_McGovern_1988' if t==2 else None
    if k=='mondale' and t==1 and y==1984:return 'USA_Mondale_1984_First_Term_Alternative'
    if k=='mondale' and t==2 and y==1988:return 'USA_Mondale_1988_Second_Term'
    for tree in trees:
        a=tree.lower()
        if str(y) not in a or not a.startswith('usa_'+word):continue
        if k=='anderson_ind' and 'gop' in a:continue
        stage=2 if 'second' in a or (k,y) in [('reagen',1984),('bushsr',1984),('carter',1980),('wallace',1980)] and 'first' not in a else 1
        if stage==t:return tree
    return None
def build():
    label('usl_queue_tt','Send the proposal to the existing congressional queue. Both chambers must approve it before it takes effect.')
    trees=read_trees()
    additions={}
    generated=''
    roots={}
    for y,field in races.items():
        if y==2000:continue
        for k,g in field:
            for t in [1,2] if before(k,y) else [1]:
                old=oldtree(k,y,t,trees)
                stock_party=bool(y>=1992 and key(k,y) in stock)
                if old:
                    assert old not in additions,old
                root,s=shared_agenda(k,t,y,not (old or stock_party))
                generated+=s
                if old:
                    additions[old]=root
                    roots[k,y,t]=old
                    continue
                name='USL_tree_'+key(k,y)+'_'+str(t)
                group='D' if g==0 else 'R'
                party_root={'D92':'new_democratic_administration','R92':'republican_administration','D96':'democratic_second_term','R96':'republican_mandate'}
                shared=national(y)+[root]
                if stock_party:
                    short=group+suffix(y)
                    shared.append('USA90'+short+'_'+party_root[short])
                else:
                    shared.append('USL_session_'+suffix(y))
                generated+=effect('focus_tree','id = '+name+'\ncountry = { factor = 0 }\ndefault = no\ninitial_show_position = { focus = '+root+' }\n'+'\n'.join('shared_focus = '+f for f in shared))
                roots[k,y,t]=name
    # A common legislative calendar fills the space alongside new alternatives.
    sessions={1980:[('Dependence on imported oil','Energy_Independence_Act'),('Rebuild the safety net','Minimum_Wage_Increase_Act80')],
              1984:[('The farm credit squeeze','Farmer_Relief_Act'),('The tax base','Tax_Reform_and_Jobs_Act')],
              1988:[('Accessible public services','Judicial_Improvement_Act'),('The industrial transition','Safeguarding_American_Manufacturing_Act')],
              1992:[('The deficit debate','Budget_Deficit_Reduction_Act'),('Families without coverage','Access_to_Affordable_Quality_Accountable_Health_Care_Act')],
              1996:[('School connections','American_Internet_Access_Act'),('State responsibilities','State_Welfare_Devolution_Act')]}
    for y,options in sessions.items():
        r='USL_session_'+suffix(y)
        # In new 1980s trees the common branch sits below the domestic agenda.
        x,row=(5,6) if y<1990 else (14,0)
        generated+=focus(r,'The '+str(y+1)+' legislative session','Committee assignments have changed. Meet the whips before the new Congress puts the White House program to a vote.',x,row,5,'add_political_power = 40')
        for i,(title,b) in enumerate(options):
            generated+=focus(r+str(i),title,'Ask the leadership to introduce the '+bill_name(b)+'. A prior roll call remains part of the public record.',x-2+i*4,row+1,7,bill_action(b),r)
        generated+=focus(r+'_midterms','The midterm districts','Listen to both delegations. Members who backed the White House need a reason to face their constituents.',x,row+2,5,'add_political_power = 25 '+inc('outreach'),r+'0 '+r+'1')
        if y>=1992:
            generated+=focus(r+'_trade','Revisit North American trade','Decide whether to pursue a continental agreement in light of earlier negotiations.',x,row+3,6,'USA90_nafta_push = yes',r+'_midterms','bypass = { USA90_nafta_closed = yes }')
            generated+=focus(r+'_budget','The last appropriation','Reach an agreement with the opposition or accept the cost of an interruption to government services.',x,row+4,5,'country_event = USA90.2',r+'_trade')
    for tree,path in trees.items():
        p=path.relative_to(MOD)
        old=read(p)
        src=re.sub(r'(?m)^[ \t]*shared_focus = USL_\w+\n','',old)
        src=re.sub(r'(?m)^[ \t]*initial_show_position = \{ focus = USL_\w+ \}\n','',src)
        if tree in additions:
            # Without an anchor these wide trees open on an empty stretch of the CIA branch.
            anchor='initial_show_position = { focus = '+additions[tree]+' }'
            src=src.replace('default = no','default = no\n\t'+anchor+'\n\tshared_focus = '+additions[tree],1)
            assert 'shared_focus = '+additions[tree] in src,tree
        if src!=old:write(p,src)
    write(NF+'USA_civic_terms.txt',generated)
    return roots
