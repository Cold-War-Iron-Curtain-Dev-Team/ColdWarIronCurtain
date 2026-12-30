"""Outcome ledger, ticket-specific transition and shared campaign dispatch."""
from elections import *
from agendas import bill_token,bill_key,agenda

def law(bill,result='passed'):
    return 'has_country_flag = '+bill_key(bill)+'_'+result

def ledger():
    setup=when(unless('has_variable = usl_president'),numvar('president','token:usl_inherited')+' '+when('has_global_flag = carter_76',numvar('president','token:usl_carter_76')))
    for k in ('ford','brown','mcgovern','muskie','reagen','wallace'):
        setup+='\n'+when(unless(flag('books'))+' has_global_flag = '+k+'_76 '+unless(flag('final_1980')),numvar('president','token:usl_'+k+'_76'))
    setup+='\n'+when(unless(flag('books')),mark('books')+' '+numvar('passed',0)+' '+numvar('failed',0)+' '+numvar('trust',50))
    s=effect('usl_open_books',setup)
    s+=effect('usl_begin_vote','usl_open_books = yes\n'+numvar('sponsor','usl_president')+'\n'+
        when('check_variable = { usl_floor_work > 0 }','add_to_variable = { supseat = 3 } clamp_variable = { var = supseat min = 0 max = US_HOUSE_SIZE } '+inc('floor_work',-1)))
    # The queue has only one live vote. Its sponsor can differ from the executive at the close.
    close=['usl_open_books = yes',when(unless('has_variable = usl_sponsor'),numvar('sponsor','token:usl_inherited'))]
    for dest,src in [('bills','usa_last_bill'),('sponsors','usl_sponsor'),('executives','usl_president'),('results','usa_last_bill_result'),('house','usa_last_house_support'),('senate','usa_last_senate_support'),('vote_dates','global.num_days')]:
        close+=['add_to_array = { usl_'+dest+' = '+src+' }']
    won='check_variable = { usa_last_bill_result = 1 }'
    close+=[when(won,inc('passed')+' '+inc('trust'),inc('failed')+' '+inc('trust',-1))]
    keys={agenda(k,t)[1] for k in profiles for t in (1,2)}
    keys.update('AIDS_Relief_and_Research_Act Anti_Drug_Abuse_Act Drug_Addiction_Treatment_Act Civil_Rights_Restoration_Act Immigration_Reform_and_Control_Act Consumer_Protection_Act84 Enviromental_Protection_Act88 Personal_Responsibility_and_Work_Act State_Welfare_Devolution_Act Crime_Control_Act Comprehensive_Crime_Control_Act Gambling_and_Telecommunication_Deregulation_Act Farm_Subsidy_Elimination Farmer_Relief_Act American_Internet_Access_Act'.split())
    for b in sorted(keys):
        condition='check_variable = { usa_last_bill = token:'+bill_token(b)+' }'
        result='set_country_flag = '+bill_key(b)
        extra=''
        if b in ('Farm_Subsidy_Elimination','Farmer_Relief_Act'):
            extra=' '+fire(211 if b=='Farm_Subsidy_Elimination' else 213)
        if b in ('State_Welfare_Devolution_Act','Personal_Responsibility_and_Work_Act'):
            extra+=' '+when(won,'set_country_flag = USA90_welfare_reform_passed')
        if b=='Gambling_and_Telecommunication_Deregulation_Act':
            extra+=' '+when(won,'set_country_flag = USA90_telecom_act_passed')
        if b in ('Crime_Control_Act','Comprehensive_Crime_Control_Act'):
            extra+=' '+when(won,'set_country_flag = USA90_crime_bill_passed')
        close+=[when(condition,when(won,result+'_passed',result+'_failed')+extra)]
    close+=['clear_variable = usl_sponsor','clamp_variable = { var = usl_trust min = 0 max = 100 }']
    return s+effect('usl_finish_vote','\n'.join(close))

def election_end():
    e=''
    pending=flag('disputed')+' '+unless(flag('awaiting_handover'))+' '+unless(flag('inaugurated'))
    initial='Election desks have withdrawn their projection. The leading ticket wants certification. The other campaigns are gathering challenges to rejected ballots.'
    historic='Florida could decide the presidency. The Bush campaign holds a narrow lead. The Gore campaign is considering requests for manual recounts in several counties.'
    pop='The national popular vote is exceptionally close. Both campaigns want a review of rejected ballots in several jurisdictions. The count across the country will decide the presidency.'
    def certify(k):
        return when(unless(flag('certified'))+' '+unless(flag('inaugurated')),mark('elect_'+k)+' '+mark('awaiting_handover')+' '+mark('ticket_'+key(k,2000))+' '+clear('challenge')+' '+mark('certified'))
    def lead(g):
        return ' '.join(when(elected(k,h,2000),certify(k)) for k,h in races[2000] if h==g)
    e+=event(200,'Too Close to Call',[('usl_historic_contest = yes',historic),('has_idea = Electoral_College_Abolition_Constitutional_Amendment_idea',pop),('NOT = { usl_historic_contest = yes } NOT = { has_idea = Electoral_College_Abolition_Constitutional_Amendment_idea }',initial)],[
        choice('Review rejected ballots by hand.',mark('recount')+' '+fire(201),90),
        choice('Accept the initial Republican lead.',lead(1),'10 modifier = { factor = 0 is_historical_focus_on = yes usl_historic_contest = yes }')],trigger=pending)
    e+=event(201,'What Counts as a Vote?','Review teams have uncovered ballots on which the voter’s intention is difficult to determine. Different standards could change the margin. A challenge to the count has reached the courts.',[
        choice('Ask the courts to halt the count.',mark('challenge')+' '+fire(202),80),
        choice('Use one standard for the recount.',mark('standard')+' '+fire(203),'20 modifier = { factor = 0 is_historical_focus_on = yes usl_historic_contest = yes }')],trigger=pending)
    e+=event(202,'A Decision on the Count',[('usl_historic_contest = yes','In Bush v. Gore the justices face a question about equal treatment of ballots. Halting the recount leaves the existing Florida certification in place. A remand could give the state time to conduct a uniform review.'),('NOT = { usl_historic_contest = yes }','The court must decide whether the review can proceed under a single standard before the deadline for certification.')],[
        choice('Halt the count. Republicans win.',mark('court_halt')+' '+inc('trust',-4)+' '+lead(1),80),
        choice('Allow a uniform review.',mark('remand')+' '+fire(203),'20 modifier = { factor = 0 is_historical_focus_on = yes usl_historic_contest = yes }')],trigger=pending)
    e+=event(203,'The Final Tally','The canvassing boards have submitted their corrected totals. Election officials can now certify the ticket that emerged ahead after the review.',[choice(joined(k,2000),certify(k),45 if g!=2 else 5,elected(k,g,2000)) for k,g in races[2000]],trigger=pending)
    # An outstanding event may be left open across the deadline. The provisional
    # lead stands in that case. Only this effect can install the 2000 winner.
    last=when(unless(flag('awaiting_handover')),mark('deadline')+' '+lead(1))
    last+='\n'+when(unless(flag('awaiting_handover')),lead(0))
    last+='\n'+numvar('outgoing','usl_president')+'\n'
    last+='\n'.join(when(flag('elect_'+k)+' '+unless(flag('inaugurated')),install(k,2000)+' = yes') for k,g in races[2000])
    last+='\n'+when(flag('inaugurated'),'country_event = USA90.30')
    return e,effect('usl_handover',when(unless(flag('inaugurated')),'\n'+indent(last)+'\n'))

def dynamic(name,items):
    text='name = '+name
    for i,(c,d) in enumerate(items):
        txt=label('usl_text_'+name+'_'+str(i),d)
        text+='\ntext = { '+('trigger = { '+c+' } ' if c else '')+'localization_key = '+txt+' }'
    return effect('defined_text',text)

def legacy_text():
    label('usl_hold_bill','Leave the proposal in committee.')
    label('usl_handover_title','January 20, 2001')
    label('usl_handover_desc',r'[ROOT.GetLeader] takes the oath of office. [USLCount] [USLOutgoing]\n\nSince 1980 Congress has recorded [?usl_passed|0] successful votes and [?usl_failed|0] defeats. Public trust stands at [?usl_trust|0] out of 100. [USLInquiry]\n\n[USLFarms] [USLTrade]\n\n[USLAccess] [USLHealth]')
    s=dynamic('USLCount',[(flag('deadline'),'The deadline passed with the provisional return still in place.'),(flag('court_halt'),'The court stopped the count. Arguments over the result continue.'),(flag('recount'),'The final margin came down to the review of rejected ballots.'),('','The losing campaigns have accepted the certified result.')])
    s+=dynamic('USLOutgoing',[(flag('winner_'+key(k,1996)),data(k,1996)[0]+' leaves the following record for the new term.') for k,g in races[1996]]+[('','The transition team has delivered its final report.')])
    s+=dynamic('USLInquiry',[(flag('acquitted'),'An acquittal ended the trial, but the fight over the donor log continues.'),(flag('censured'),'The reprimand after impeachment left the office weaker.'),(flag('inquiry_defeated'),'The House declined to approve articles over the donor records.'),('has_country_flag = USA90_budget_compromise '+flag('cooperation'),'A budget truce and the release of records cooled the fight with Congress.'),(flag('inquiry')+' '+unless(flag('cooperation')),'The fight over executive records has outlasted the campaign.'),(flag('contra_obstruction'),'Questions about covert funding have followed former officials into retirement.'),('','Committee chairs have turned to the next budget.')])
    s+=dynamic('USLFarms',[(law('Farmer_Relief_Act'),'The relief vote gave borrowers another chance to keep their land.'),(law('Farmer_Relief_Act','failed'),'The relief bill failed. Farm families are still pressing lenders for new terms.'),(law('Farm_Subsidy_Elimination'),'With price supports removed, the county bank has tightened its lending rules.'),(law('Farm_Subsidy_Elimination','failed'),'Congress voted down the attempt to end farm subsidies.'),(flag('farms_backing'),'Farm organizers still have a seat at the table in Washington.'),('','The county paper follows the auctions and the families moving away.')])
    s+=dynamic('USLTrade',[('has_idea = NAFTA_USA','Factories on both sides of the border now share supply contracts.'),('has_country_flag = No_NAFTA88','A promise to block continental trade talks still shapes factory politics.'),('','Workers and manufacturers continue to argue about trade rules.')])
    s+=dynamic('USLAccess',[(law('American_Internet_Access_Act'),'Federal access funding has brought more schools online.'),(flag('libraries_backing'),'The library stays open late for families without a modem.'),(law('Gambling_and_Telecommunication_Deregulation_Act'),'New communications rules have changed the competition for local subscribers.'),(unless(flag('seen_4')),'A few schools have bought computers for their classrooms.'),('date < 1993.1.1','School boards are weighing the cost of computer labs.'),('','A home connection is still beyond the reach of many households.')])
    s+=dynamic('USLHealth',[(unless(flag('seen_clinics')),'Local clinics are looking for staff and space to treat uninsured families.'),(unless(flag('seen_3')),'Volunteer clinics are arranging meals and visits for patients.'),(law('AIDS_Relief_and_Research_Act'),'Federal relief and research grants now reach the clinics that began with volunteer shifts.'),(law('AIDS_Relief_and_Research_Act','failed'),'After the failure of the relief bill, AIDS clinics returned to fundraising for basic supplies.'),(flag('clinics_backing'),'Local AIDS organizations now help write public health guidance.'),('','Volunteer networks still carry much of the burden of AIDS outreach.')])
    s+=dynamic('USLRecords',[(flag('voluntary'),'The voluntary code is still in use. Skeptics question who decides which records get a warning.'),(flag('label_hearing')+' '+law('Consumer_Protection_Act84'),'A consumer protection bill passed after the hearings, but stores disagree about how far warnings should go.'),(flag('label_hearing')+' '+law('Consumer_Protection_Act84','failed'),'The consumer protection proposal failed in Congress. Local groups are now negotiating store by store.'),('','Some stores still write their own warnings.')])
    s+=dynamic('USLJustice',[(law('Drug_Addiction_Treatment_Act'),'A local treatment center has opened a second intake desk with federal support.'),(law('Anti_Drug_Abuse_Act'),'New enforcement funds reach the city. The public defender wants to know who will pay for more attorneys.'),('','Local organizers want treatment beds and a review of sentencing rules.')])
    s+=dynamic('USLCity',[('has_country_flag = USA90_la_riots_federal_force','Residents ask how long emergency deployments will last and who will hear their complaints.'),('has_country_flag = USA90_la_riots_reconciliation','Mediators bring shopkeepers and tenants into the same room. The rebuilding plans are still far apart.'),('','A Los Angeles neighborhood coalition wants a public accounting of police complaints.')])
    return s

def transfers():
    s=event(211,'The Farm Vote',[(law('Farm_Subsidy_Elimination'),'Congress has voted to end price supports. The first letters from lenders arrived before the new rules reached the county office.'),('','The proposal to end price supports failed. Farm organizers have kept their coalition together for the next fight over credit.')],[choice('Send the roll call to the county papers.',inc('outreach'))])
    s+=event(212,'A New President in Farm Country',[(flag('winner_dukakis_88'),'The Dukakis team has promised to take the farm delegations seriously. A relief bill still needs votes in both chambers. [USLFarms]'),(flag('winner_bushsr_88'),'The Bush team is under pressure to explain what it will keep from the last administration. [USLFarms]'),('','The new administration faces a familiar delegation of borrowers and bankers. [USLFarms]')],[choice('Receive the farm delegation.',mark('farms_backing')+' add_political_power = -12 '+inc('trust',2)),choice('Rely on the existing arrangements.',mark('farm_continuity')+' add_political_power = 10')])
    s+=event(213,'A Letter from the County Bank','[USLFarms] The school board wants to know how many pupils to expect when classes resume.',[choice('Send the figures to the county.',when(law('Farmer_Relief_Act'),inc('trust',2),inc('trust',-2)))])
    s+=event(220,'The Promise to Stay Out','The previous administration opposed a North American agreement. Reopening talks would cost political capital and require new answers from our neighbors.',[choice('Respect the commitment.',mark('trade_closed')+' '+mark('labor_backing')),choice('Seek fresh terms with Canada and Mexico.','add_political_power = -45 clr_country_flag = No_NAFTA88 '+mark('trade_reversed')+' set_variable = { NAFTA_Support_International = 0 } usl_resume_trade = yes')])
    return s

def build(roots,pulse):
    path='common/scripted_triggers/CWIC_1990s_triggers.txt'
    s=read(path)
    s=re.sub(r'(?m)^\t\thas_focus_tree = USL_tree_.*\n','',s)
    anchor='cwic_kuwait_1990_us_has_focus_path = {\n\tOR = {\n'
    assert anchor in s
    s=s.replace(anchor,anchor+''.join('\t\thas_focus_tree = '+v+'\n' for (k,y,t),v in roots.items() if y==1988 and v.startswith('USL_tree_')))
    if flag('trade_closed') not in s:s=s.replace('tooltip = USA90_tt_nafta_closed\n\t\tOR = {','tooltip = USA90_tt_nafta_closed\n\t\tOR = {\n\t\t\t'+flag('trade_closed'))
    write(path,s)
    e,hand=election_end()
    daily=when('NOT = { date < 2000.11.7 } date < 2001.1.1 '+unless(flag('ballot_2000'))+' NOT = { has_country_flag = USA90_2000_election_resolved } has_capitulated = no OR = { has_government = conservative has_government = Social_Democratic has_government = centrist }','country_event = usa.20003')
    daily+='\n'+when('NOT = { date < 2001.1.20 } date < 2001.2.1 '+flag('ballot_2000')+' '+unless(flag('inaugurated')),'usl_handover = yes')
    monthly=when('date > 1979.12.31 date < 2001.1.20','usl_monthly = yes')
    write('common/on_actions/USA_civic.txt',effect('on_actions',effect('on_monthly_USA',effect('effect',monthly))+effect('on_daily_USA',effect('effect',daily))))
    write('common/scripted_effects/USA_civic_legacy.txt',ledger()+hand+effect('usl_monthly','usl_open_books = yes\n'+pulse+'\nclamp_variable = { var = usl_trust min = 0 max = 100 }'))
    write('common/scripted_localisation/USA_civic.txt',legacy_text())
    return e+transfers()
