"""Generate the normal usa.<year>1/2 conventions and <year>3 election, including the 2000 exception."""
from tickets import *

def vp_text(v):
    return vp_names.get(v,v.replace('_',' ').title())
def joined(k,y):
    return data(k,y)[0]+' and '+vp_text(vice(k,y))
def record(k,y):
    return 'usl_record_'+key(k,y)
def install(k,y):
    return 'usl_install_'+key(k,y)
def nomination(k,y,g):
    return f'set_global_flag = {nominee(k,y)} '+mark('ticket_'+key(k,y))+' '+mark(f'party{g}_{y}')
def historical(y,g):
    return fields[y][g].split()[0]
def bonus(k):
    if k in ['trump_dem','brown','jackson','gephardt','dukakis','biden','iacocca']:return 'labor'
    if k in ['bushsr','dole','reagen','perot','carter']:return 'farms'
    if k in ['kemp','gingrich','robertson','buchanan','trump']:return 'parents'
    return 'libraries'
def candidate_test(k,y):
    return 'usl_can_'+key(k,y)+' = yes'
def condition(k,g,y):
    rule=force(k,y)
    if y not in (1992,1996):return candidate_test(k,y)
    terms=[f'USA90_{y}_'+('democratic' if g==0 else 'republican')+'_primary_unforced = yes','usl_fallback_'+str(y)+' = yes']
    if rule:terms.append(rule)
    return candidate_test(k,y)+' OR = { '+' '.join(terms)+' }'
def elected(k,g,y):
    cond=('has_global_flag = '+nominee(k,y) if g!=2 else candidate_test(k,y))
    if y in (1992,1996):
        cond+=' OR = { '+default(y)+' '+force(k,y)+' usl_fallback_'+str(y)+' = yes }'
    return cond
def candidate_weight(k,g,y,win):
    hist=historical(y,g) if g<2 else ''
    if win:hist=historical(y,int(y in [1980,1984,1988,2000]))
    chance='30' if g!=2 else '8'
    if k==hist: chance+=' modifier = { factor = 200 is_historical_focus_on = yes }'
    elif win:
        chance+=f' modifier = {{ factor = 0 is_historical_focus_on = yes has_global_flag = {nominee(hist,y)} }}'
    else:
        chance+=f' modifier = {{ factor = 0.01 is_historical_focus_on = yes {candidate_test(hist,y)} }}'
    if win and y in (1992,1996):
        chance=chance.replace('factor = 0 is_historical_focus_on = yes','factor = 0 is_historical_focus_on = yes '+default(y))
    if win and y in (1992,1996) and force(k,y):
        chance+=' modifier = { factor = 10 '+force(k,y)+' }'
    if before(k,y):
        chance+=' modifier = { factor = 2 '+served(k,y)+' }'
        incumbent='has_global_flag = '+history(k,y-4)
        if history(k,y-4) in before(k,y):
            chance+=' modifier = { factor = 1.5 '+incumbent+' check_variable = { usl_trust > 55 } }'
            chance+=' modifier = { factor = 0.6 '+incumbent+' check_variable = { usl_trust < 45 } }'
    if y==1988 and k=='dukakis':
        chance+=' modifier = { factor = 2 has_country_flag = usl_law_farm_subsidy_elimination_passed }'
    if y==1988 and k=='bushsr':
        chance+=' modifier = { factor = 0.7 has_country_flag = usl_contra_obstruction }'
    return chance+' modifier = { factor = 1.5 '+flag(bonus(k)+'_backing')+' }'
def vp_hooks():
    path='common/scripted_localisation/USA_congress_gui_localisation.txt'
    text=read(path)
    text=re.sub(r'(?ms)^\t# USL start\n.*?^\t# USL end\n','',text)
    tr=read('common/scripted_triggers/USA_congress_gui_triggers.txt')
    names=sorted({vice(k,y) for y in races for k,g in races[y]})
    gfx=''
    for typ in ('Name','Portrait','Description'):
        line='name = GetUSACongressVP'+typ+'\n'
        assert line in text
        hook='\t# USL start\n'
        for v in names:
            suffix_v='_DESC' if typ=='Description' else ''
            target='USA_CONGRESS_VP_'+v.upper()+suffix_v
            if typ=='Portrait':
                target='GFX_USA_congress_vp_'+v
            if 'USA_congress_vp_'+v+' = {' not in tr:
                if typ=='Portrait':
                    if v in ('cheney','howard_baker'):
                        target='GFX_usl_'+v
                        portrait='Dick_Cheney_00s' if v=='cheney' else 'Howard_Baker_80s'
                        gfx+='\tspriteType = { name = "'+target+'" texturefile = "gfx/leaders/USA/'+portrait+'.dds" }\n'
                    else:target='GFX_USA_congress_vp_unknown'
                else:
                    target=label('usl_vp_'+v+suffix_v, vp_text(v) if not suffix_v else vp_text(v)+' serves as vice president and presides over the Senate. A tie can put the administration on the spot.')
            hook+='\ttext = { trigger = { has_country_flag = usl_vp_'+v+' date < 2004.11.1 } localization_key = '+target+' }\n'
        text=text.replace(line,line+hook+'\t# USL end\n')
    write(path,text)
    cabinet='common/scripted_localisation/USA_Cabinet_Members_Scripted_Localization.txt'
    current=read(cabinet)
    first=blocks(current,'defined_text')[0]
    primary=blocks(text,'defined_text')[0]
    assert 'GetCurrentVP' in first and 'GetUSACongressVPName' in primary
    write(cabinet,current.replace(first,primary.replace('GetUSACongressVPName','GetCurrentVP'),1))
    write('interface/USA_civic.gfx','spriteTypes = {\n'+gfx+'}\n')
    return effect('usl_clear_ticket','\n'.join(clear('vp_'+v) for v in names))
def build(roots):
    eff=vp_hooks()
    tests=''
    us=''
    extra=''
    for y,field in races.items():
        if y in (1992,1996):
            invalid=['AND = { '+force(k,y)+' '+unless(candidate_test(k,y))+' }' for k,g in field if force(k,y)]
            tests+=effect(f'usl_fallback_{y}','OR = {\n'+indent('\n'.join(invalid))+'\n}')
        clear_noms=[]
        for k,g in field:
            name,picture,ideology,_,_,super_event=data(k,y)
            tests+=effect('usl_can_'+key(k,y),eligible(k,y))
            clear_noms.append('clr_global_flag = '+nominee(k,y))
            # Snapshot the winner before the legacy cleanup. Nomination records remain independent.
            prior_term=served(k,y)
            register=['usl_open_books = yes','usl_clear_ticket = yes',mark('vp_'+vice(k,y)),mark('winner_'+key(k,y)),mark('final_'+str(y)),numvar('president','token:usl_'+key(k,y)),numvar('term',1)]
            register.append(when(prior_term,numvar('term',2)))
            register.append('set_global_flag = '+history(k,y))
            if k=='brown':register+=['set_global_flag = president_brown']
            if y<2000:
                tree='load_focus_tree = '+roots[k,y,1]
                if (k,y,2) in roots:tree=when(prior_term,'load_focus_tree = '+roots[k,y,2],tree)
                register+=[tree]
            else:
                register+=['set_country_flag = USA90_2000_election_resolved',mark('inaugurated'),clear('awaiting_handover')]
            if y==1988:register.append(fire(212))
            if y in (1992,1996):register.append('USA90_finish_'+str(y)+'_election = yes')
            register+=[f'usl_close_{y} = yes',f'log = "USL|[GetDateText]|{y}|{k}|installed"']
            eff+=effect(record(k,y),'\n'.join(register))
            commands=[]
            if super_event:
                commands.append(when(unless(prior_term),super_event+' = yes'))
            commands+=['retire_country_leader = yes',f'create_country_leader = {{ name = "{name}" picture = "{portrait_file(picture)}" ideology = {ideology} }}','set_politics = { ruling_party = '+party[g]+' elections_allowed = yes }',record(k,y)+' = yes']
            eff+=effect(install(k,y),'\n'.join(commands))
        eff+=effect(f'usl_close_{y}','\n'.join(clear_noms))
        for g in [0,1]:
            title=['Democratic','Republican'][g]+' National Convention, '+str(y)
            desc='State delegations have brought competing demands to the floor. The nomination sets the ticket. Voters will decide which party governs.'
            people=[k for k,h in field if g==h]
            pages=[people[j:j+3] for j in range(0,len(people),3)]
            def pageid(i):
                return 1000+(y-1980)*10+g*10+i
            start=str(y)+str(g+1)
            for j,opts in enumerate(pages):
                options=[]
                for k in opts:
                    action=nomination(k,y,g)
                    if k=='anderson_gop':action+=' clr_global_flag = anderson_ind_nominee_80'
                    if y==1980 and g==1 and k!='anderson_gop':action+=' set_global_flag = anderson_ind_nominee_80'
                    title_option=joined(k,y)
                    if k in profiles:action+=' custom_effect_tooltip = '+label('usl_pitch_'+k,profiles[k][1]+' — '+profiles[k][3])
                    options.append(choice(title_option,action,candidate_weight(k,g,y,False),condition(k,g,y)))
                if len(pages)>1:
                    nxt=(j+1)%len(pages)
                    # Human delegates can cycle through the list. AI can only advance
                    # when a later page has an eligible nominee, never loop back.
                    more=' '.join('AND = { '+condition(k,g,y)+' }' for p in pages[j+1:] for k in p)
                    allowed='OR = { is_ai = no '+more+' }' if more else 'is_ai = no'
                    action='country_event = '+('uslife.'+str(pageid(nxt)) if nxt else 'uslife.'+str(pageid(0)))
                    weight='3 modifier = { factor = 0.01 is_historical_focus_on = yes }' if more else '0'
                    options.append(choice('Hear the next delegation.' if nxt else 'Return to the opening slate.',action,weight,allowed))
                trig=f'tag = USA {unless(flag(f"party{g}_{y}"))}'
                if j==0:
                    cond=trig+f' date > {y}.7.15 date < {y}.10.1 '+unless(flag('convention_'+start))
                    if y<2000:cond+=f' NOT = {{ cwic80_guided_election_{y} = yes }}'
                    us+=event(start,title,desc,options,trigger=cond,immediate=mark('convention_'+start),namespace='usa')
                if len(pages)>1:
                    extra+=event(pageid(j),title,desc,options,trigger=trig)
        options=[]
        for k,g in field:
            action=install(k,y)+' = yes' if y!=2000 else mark('elect_'+k)+' '+mark('awaiting_handover')+' '+mark('certified')
            if g==2: action=mark('ticket_'+key(k,y))+' '+action
            if y==2000:
                action=when(unless(flag('certified'))+' '+unless(flag('inaugurated')),action)
            weight=candidate_weight(k,g,y,True)
            if y==2000:
                weight+=' modifier = { factor = 0 is_historical_focus_on = yes usl_historic_contest = yes }'
            options.append(choice(joined(k,y),action,weight,elected(k,g,y)))
        cond=f'tag = USA date > {y}.1.1 date < {y+1}.1.1 '+unless(flag('ballot_'+str(y)))+' '+unless(flag('final_'+str(y)))
        if y<2000:cond+=f' NOT = {{ cwic80_guided_election_{y} = yes }}'
        # The four-year engine hook can arrive on November 4. The daily
        # check also dispatches this same ballot from Election Day onward.
        if y==2000:cond+=' NOT = { date < 2000.11.7 }'
        if y>=1992:cond+=f' NOT = {{ has_country_flag = USA90_{y}_election_resolved }}'
        init=f'set_global_flag = us_elections_{y} '+mark('ballot_'+str(y))
        # A missing convention (late save, long event timeout) still gets an eligible ticket.
        for g in [0,1]:
            picks=[k for k,h in field if h==g]
            alternatives=' '.join(('if' if not j else 'else_if')+' = { limit = { '+condition(k,g,y)+' } '+nomination(k,y,g)+' }' for j,k in enumerate(picks))
            none=unless('OR = { '+' '.join('has_global_flag = '+nominee(k,y) for k in picks)+' }')
            init+='\n'+when(none,alternatives)
        if y==2000:
            tests+=effect('usl_historic_contest','has_global_flag = gore_dem_nominee_00\nhas_global_flag = bush_jr_nominee_2000\nNOT = { has_idea = Electoral_College_Abolition_Constitutional_Amendment_idea }')
            options.append(choice('The count is disputed. Withhold the call.',when(unless(flag('certified')),mark('disputed')+' '+fire(200)), '5 modifier = { factor = 1000 is_historical_focus_on = yes usl_historic_contest = yes }'))
        desc='The conventions are over. Which ticket carries the election?'
        if y==1988:desc+=' [USLFarms]'
        if y==2000:desc+=' A clear result settles the race now. In a disputed race the count remains open until the challenges are resolved. The incumbent serves through January 20.'
        us+=event(str(y)+'3','The Presidential Election of '+str(y),desc,options,trigger=cond,immediate=init,namespace='usa')
    path='events/USA.txt'
    orig=read(path)
    first=orig.index('# Election of 1980: Democratic Nomination')
    last=orig.index('# Election of 2004: Democratic Nomination',first)
    write(path,orig[:first]+'# Election of 1980: Democratic Nomination through 2000. Generated by _tools/usa_legacy/build.py\n'+us+orig[last:])
    write('common/scripted_triggers/USA_civic_eligibility.txt',tests)
    write('common/scripted_effects/USA_civic_elections.txt',eff)
    return extra
