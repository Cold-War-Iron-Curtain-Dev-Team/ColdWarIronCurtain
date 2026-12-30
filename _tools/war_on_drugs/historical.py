"""Policy decisions suggested by historical records, with alternate outcomes.
IDs are permanent. Each archive entry stores its event and choice in one integer.
See SOURCES.md for the distinction between the record and each invented dilemma.
"""
from dataclasses import dataclass
from datetime import date, timedelta

@dataclass(frozen=True)
class Episode:
    number: int
    tag: str
    month: str
    title: str
    issue: str
    first: tuple[str,str]
    second: tuple[str,str]
    guard: str = ''
    weight: int = 60

    def window(self):
        y,m=map(int,self.month.split('-'))
        start=date(y,m,1)
        prior=start-timedelta(days=1)
        # A new country or late save should not receive fifty years of old proposals.
        return f"date > {prior.year}.{prior.month}.{prior.day} date < {y+1}.{m}.1"

EPISODES=[
    Episode(200,'USA','1949-06','Letters from Lexington',
        'At the Public Health Service hospitals in Lexington and Fort Worth, people seeking voluntary care share a system built partly for federal prisoners. A physician has enclosed two letters from patients who went home before their treatment ended. Neither has a doctor at home who knows the case.',
        ('Pay for follow-up visits in the community','set_country_flag = wod_aftercare add_to_variable = { wod_prevent = 1 } add_to_variable = { wod_clinics = 1 }'),
        ('Keep the teams at the two hospitals','add_to_variable = { wod_staff = 2 }')),
    Episode(201,'USA','1951-11','The Boggs hearings',
        'A proposal for minimum sentences has reached the Justice Department. A prosecutor wants the same penalty in every district. The probation service says a judge should be able to send a first offender back to a local physician. [WODAftercare]',
        ('Back the minimum sentence proposal','set_country_flag = wod_boggs add_to_variable = { wod_enforce = 1 }'),
        ('Make the case for judicial discretion','add_to_variable = { wod_clinics = 1 } add_political_power = -5')),
    Episode(202,'USA','1956-07','A warden before the committee',
        '[WODBoggs] The debate on the Narcotic Control Act has brought the Bureau of Prisons back to the witness table. A warden asks who will look after the people released from his institution. The committee can hear him or give the remaining time to federal investigators.',
        ('Put the warden on the record','add_to_variable = { wod_prevent = 1 } set_country_flag = wod_aftercare'),
        ('Hear the investigators','add_to_variable = { wod_intel = 1 } add_to_variable = { wod_network^wod_chief = 1 }')),
    Episode(230,'USA','1960-05','A county hospital\'s estimate',
        'The Narcotics Manufacturing Act puts licensed producers under quotas. A county hospital says its annual estimate leaves no allowance for a new surgical ward. Treasury\'s examiners can check the hospital orders first or reconcile the factory returns first, but not both. The delegation to New York will need those figures next year.',
        ('Hear the hospitals first','set_country_flag = wod_hospital_register add_to_variable = { wod_clinics = 1 }'),
        ('Reconcile factory returns','set_country_flag = wod_quota_registry add_to_variable = { wod_intel = 1 }'),
        'has_idea = Narcotics_Manufacturing_Act NOT = { has_country_flag = wod_act }'),
    Episode(203,'USA','1961-04','A common return for New York',
        'Negotiators in New York have agreed on the Single Convention on Narcotic Drugs. [WODQuota] A common hospital return would make the national figures comparable, but the smaller hospitals want help paying for clerks.',
        ('Pay for a common hospital return','set_country_flag = wod_hospital_register add_to_variable = { wod_research = 1 } if = { limit = { has_country_flag = wod_quota_registry } add_to_variable = { wod_staff = 1 } }'),
        ('Expand the federal statistics desk','add_to_variable = { wod_staff = 1 } add_to_variable = { wod_intel = 1 }')),
    Episode(204,'USA','1968-04','Two bureaus, one filing room',
        'The new Bureau of Narcotics and Dangerous Drugs in the Justice Department joins the Treasury\'s narcotics agents with the drug abuse agents of the Food and Drug Administration. A regional supervisor wants one chain of command. Health officials want a separate channel for reports from physicians.',
        ('Protect the medical reporting channel','set_country_flag = wod_hospital_register add_to_variable = { wod_research = 1 }'),
        ('Put the regional supervisors in charge','add_to_variable = { wod_staff = 2 } add_to_variable = { wod_network^wod_chief = 1 }')),
    Episode(205,'USA','1969-09','Operation Intercept',
        'Extra inspections at the Mexican border threaten to bring ordinary traffic to a standstill. The embassy warns that the operation could cost us the cooperation of the very officials we need. Mexico City is asking for a meeting.',
        ('Invite Mexico to negotiate a joint program','set_country_flag = wod_border_invitation add_to_variable = { wod_partner_trust = 1 }'),
        ('Keep the inspection order in place','set_country_flag = wod_border_inspections add_to_variable = { wod_enforce = 1 } subtract_from_variable = { wod_partner_trust = 2 }'),
        'country_exists = MEX NOT = { has_war_with = MEX }',35),
    Episode(206,'MEX','1969-10','A reply to Washington',
        '[WODBorder] In the border towns, shopkeepers and families who cross for work want to know when the inspections will end. The foreign ministry has drafted a proposal for Operation Cooperation. State officials insist that Mexican personnel retain control of the records.',
        ('Exchange summaries under Mexican supervision','set_country_flag = wod_border_accord set_country_flag = { flag = wod_sharing days = 365 } USA = { set_country_flag = wod_border_accord set_country_flag = { flag = wod_sharing days = 365 } } add_to_variable = { wod_partner_trust = 1 }'),
        ('Keep the files in the states','set_country_flag = wod_local_files add_to_variable = { wod_clinics = 1 } USA = { subtract_from_variable = { wod_partner_trust = 1 } }'),
        'country_exists = USA NOT = { has_war_with = USA } USA = { OR = { has_country_flag = wod_border_invitation has_country_flag = wod_border_inspections } }'),
    Episode(207,'USA','1971-06','A desk in the White House',
        'The President has a proposal for a Special Action Office for Drug Abuse Prevention. Several departments claim responsibility for treatment. A returning serviceman can still find that none of them has arranged his first appointment at home. [WODGrantStatus]',
        ('Coordinate treatment and follow-up care','set_country_flag = wod_special_office add_to_variable = { wod_staff = 2 } add_to_variable = { wod_prevent = 1 }'),
        ('Give federal enforcement the lead','USA_War_on_Drugs_Setup = yes add_to_variable = { wod_enforce = 1 }')),
    Episode(208,'USA','1972-11','The first DAWN returns',
        'The Drug Abuse Warning Network would ask emergency rooms and medical examiners to report the substances they encounter. [WODRegisters] One hospital may report several substances for the same visit. The newspapers want a national figure by Friday.',
        ('Recruit hospitals and explain the limits','set_country_flag = wod_dawn add_to_variable = { wod_research = 1 }'),
        ('Keep a smaller research panel','add_to_variable = { wod_staff = 1 }')),
    Episode(209,'USA','1980-02','Who is missing from the hospital count?',
        '[WODPanel] Analysts can compare returns from participating emergency rooms and medical examiners. Counties outside the metropolitan panel want to know why their patients hardly appear in the tables. A wider sample could change the trend even if drug use itself stood still.',
        ('Invite hospitals outside the panel','set_country_flag = wod_dawn set_country_flag = wod_rural_panel add_to_variable = { wod_research = 1 }'),
        ('Keep the existing series comparable','add_to_variable = { wod_staff = 1 } set_country_flag = wod_fixed_panel')),
    Episode(210,'MEX','1985-03','The Guadalajara investigation',
        'The killing of DEA agent Enrique Camarena has put the Guadalajara investigation at the center of relations with Washington. Officials disagree over who should see the case files. [WODAccord]',
        ('Authorize a joint review of the evidence','set_country_flag = wod_joint_review set_variable = { wod_control = 2 } USA = { set_country_flag = wod_joint_review }'),
        ('Send the file to a Mexican prosecutor','set_country_flag = wod_local_files add_to_variable = { wod_staff = 1 } subtract_from_variable = { wod_partner_trust = 1 }'),
        'country_exists = USA NOT = { has_war_with = USA } USA = { has_country_flag = wod_dea }'),
    Episode(211,'USA','1985-10','Red ribbons',
        'Families and schools are tying red ribbons in memory of Enrique Camarena. A parent group in California wants a prevention campaign. [WODGuadalajara] The administration has time for one announcement before the next meeting with Mexican officials.',
        ('Support school and family programs','add_to_variable = { wod_prevent = 1 } set_country_flag = wod_red_ribbon'),
        ('Concentrate on the bilateral inquiry','add_to_variable = { wod_intel = 1 } add_to_variable = { wod_partner_trust = 1 }'),
        'has_country_flag = wod_dea country_exists = MEX MEX = { has_country_flag = wod_chapter_210 }'),
    Episode(212,'USA','1986-10','Two forms of cocaine',
        'The anti-drug debate turns on a question of weight. One draft sets the same minimum sentence for five grams of crack as for five hundred grams of powder cocaine. A second treats both forms alike, and either must still pass Congress. [WODCocaineEvidence]',
        ('Draft the hundred-to-one provision','wod_propose_disparity = yes'),
        ('Draft equal thresholds','wod_propose_parity = yes'),
        'has_country_flag = wod_act NOT = { has_country_flag = wod_pending }'),
    Episode(213,'USA','1988-11','Who signs the national strategy?',
        'A proposed Office of National Drug Control Policy would review agency budgets and present a single national strategy. A committee chair asks whether the new director could send back a spending plan. The departments want the last word on their own budgets.',
        ('Require a central budget review','set_country_flag = wod_ondcp set_variable = { wod_control = 2 } add_to_variable = { wod_staff = 1 }'),
        ('Leave the departments their discretion','set_variable = { wod_control = 0 } add_to_variable = { wod_network^wod_chief = 2 }')),
    Episode(214,'USA','1995-03','The Commission reports to Congress',
        'The Sentencing Commission has examined how federal sentences differ for powder and crack cocaine. [WODThresholdRecord] Public defenders want a hearing on the sentences their clients are serving. Prosecutors want Congress to wait for better case records.',
        ('Send an equal-threshold amendment to Congress','wod_propose_parity = yes'),
        ('Commission a review of case records','add_to_variable = { wod_research = 1 } set_country_flag = wod_case_study'),
        'has_country_flag = wod_act NOT = { has_country_flag = wod_pending }'),
    Episode(215,'USA','2000-07','The Plan Colombia appropriation',
        'Bogota is seeking support for Plan Colombia. Members of Congress disagree over how much should buy helicopters and train army battalions, and how much should go to courts and civilian programs. A grant for treatment would need Colombian consent and money in every budget. [WODStrategy]',
        ('Offer Colombia a treatment partnership','set_variable = { wod_partner = COL } wod_propose_aid = yes'),
        ('Keep the appropriation at home','add_to_variable = { wod_prevent = 1 }'),
        'country_exists = COL NOT = { has_war_with = COL } NOT = { has_country_flag = wod_offer_sent } NOT = { has_country_flag = wod_aid_donor } COL = { NOT = { has_country_flag = wod_offer_received } NOT = { has_country_flag = wod_aid_recipient } }'),
Episode(216,'TUR','1971-07','The last permitted planting',
        'The government has been negotiating over the end of licensed poppy growing. A district officer brings the cabinet a list of tenant farmers. The land register gives the name of the owner, but the loss of a harvest falls on the families working the plots.',
        ('Include tenant families in the guarantees','set_country_flag = wod_tenant_guarantees add_to_variable = { wod_prevent = 1 } add_stability = 0.004'),
        ('Process claims through the land register','add_to_variable = { wod_staff = 1 } subtract_from_variable = { wod_partner_trust = 1 }')),
    Episode(217,'BOL','1988-08','The map attached to Law 1008',
        'The coca law distinguishes traditional cultivation from other production. A growers association disputes the line drawn on the provincial map. Several families cross that line on the way from their homes to their fields.',
        ('Seat growers on the appeals board','set_country_flag = wod_grower_board add_stability = 0.005 add_political_power = -5'),
        ('Send a ministry survey team','add_to_variable = { wod_research = 1 } add_to_variable = { wod_staff = 1 }')),
    Episode(218,'NGA','1990-02','Who will run the new agency?',
        'Decree 48 of 1989 provides for a National Drug Law Enforcement Agency. A short list of candidates has reached the presidency. The attorney general asks for a written record of appointments. The new field offices want a director now.',
        ('Publish the appointment register','set_country_flag = wod_public_register set_variable = { wod_control = 2 } add_to_variable = { wod_integrity^wod_chief = 1 }'),
        ('Fill the regional posts immediately','add_to_variable = { wod_staff = 2 } add_to_variable = { wod_network^wod_chief = 1 }')),
    Episode(219,'BRM','1993-05','The Mekong memorandum',
        'Regional negotiators want comparable district returns from both sides of the border. The ministry has a form in the national language. In Shan State, clinic staff say they need interpreters before any of the figures will mean the same thing.',
        ('Fund local interpreters','set_country_flag = wod_mekong add_to_variable = { wod_staff = 1 } add_to_variable = { wod_research = 1 }'),
        ('Keep a central register','add_to_variable = { wod_intel = 1 } set_variable = { wod_control = 2 }')),
    Episode(220,'LAO','1993-07','A register for the Mekong partners',
        'A provincial medical officer has crossed out the names on a proposed regional return. The totals can go to the neighboring governments, she says. The patient register must stay in the village. [WODMekong]',
        ('Share totals only','set_country_flag = wod_mekong set_country_flag = { flag = wod_sharing days = 365 } add_to_variable = { wod_partner_trust = 1 }'),
        ('Keep the survey local','add_to_variable = { wod_clinics = 2 }')),
    Episode(221,'SIA','1993-09','The northern offices compare notes',
        'A regional meeting on the Mekong has run into a problem of definitions. One office counts visits and another counts patients. [WODMekong] The delegation from Chiang Mai asks that the next grant pay for a joint survey.',
        ('Pay for the joint survey','set_country_flag = wod_mekong add_to_variable = { wod_research = 1 } add_to_variable = { wod_partner_trust = 1 }'),
        ('Spend the grant in local clinics','add_to_variable = { wod_clinics = 1 } add_to_variable = { wod_staff = 1 }')),
    Episode(222,'SWI','1994-02','The first heroin prescription trial',
        'A canton has offered to host a trial in which doctors prescribe heroin to patients whom existing services have repeatedly failed. A neighborhood committee wants an evaluation before another center opens. The cantonal physician asks for a follow-up budget.',
        ('Authorize a closely evaluated pilot','set_country_flag = wod_swiss_trial add_to_variable = { wod_research = 1 } add_to_variable = { wod_clinics = 1 }'),
        ('Expand the existing treatment service','add_to_variable = { wod_staff = 2 }')),
    Episode(223,'HOL','1995-10','Two lists and a municipal permit',
        'The Opium Act puts cannabis on a separate list from drugs judged to carry greater risks. A mayor wants to use local permits to keep the two markets apart. Prosecutors warn that a permit in one town may conflict with the rules of the next.',
        ('Leave the permits with the mayors','set_country_flag = wod_local_permits set_variable = { wod_schedule^0 = 6 } add_to_variable = { wod_research = 1 }'),
        ('Apply one national inspection standard','set_variable = { wod_control = 2 } add_to_variable = { wod_staff = 1 }')),
    Episode(224,'PRU','1998-07','The road before the harvest',
        'At the UN special session, governments have endorsed a plan for alternative development. Back in the valleys a cooperative asks how it will get a legal crop to market. A grant for next year leaves the families without income this season.',
        ('Finance the cooperative through the gap','set_country_flag = wod_valley_compact add_to_variable = { wod_prevent = 1 } add_stability = 0.004'),
        ('Wait for an independent district survey','add_to_variable = { wod_research = 1 } set_variable = { wod_control = 2 }')),
    Episode(225,'CUB','1999-04','A message from the coast',
        'A vessel has been reported in distress. The patrol service wants a dependable channel to exchange maritime warnings with its neighbors. A ministry lawyer asks who will keep the incident logs. [WODConcessions]',
        ('Authorize a narrow maritime exchange','set_country_flag = { flag = wod_sharing days = 365 } add_to_variable = { wod_partner_trust = 1 }'),
        ('Put the logs under independent inspection','clr_country_flag = wod_unreliable_returns set_variable = { wod_control = 2 } add_political_power = -5')),
    Episode(226,'PAN','1999-10','The Canal handover files',
        'As the end of the year approaches, the port authorities and the customs service must agree who will receive the Canal records. An outside adviser offers technical help. The magistrates want a Panamanian signature on every transfer.',
        ('Require a Panamanian signature','set_country_flag = wod_port_register set_variable = { wod_control = 2 } add_to_variable = { wod_staff = 1 }'),
        ('Accept a joint records office','add_to_variable = { wod_partner_trust = 1 } add_to_variable = { wod_intel = 1 }'),
        'country_exists = USA'),
    Episode(227,'AFG','1999-05','An unsigned district return',
        'A provincial hospital has sent a return with no signature. Its staff say the official who issued their appointment papers can no longer travel to the district. The ministry can renew the appointments locally or insist that the form go through the capital.',
        ('Recognize the local appointments','set_country_flag = wod_district_compact add_to_variable = { wod_staff = 2 }'),
        ('Send a central inspector','set_variable = { wod_control = 2 } add_to_variable = { wod_intel = 1 }')),
    Episode(228,'PAK','1999-07','A provincial ledger for the frontier',
        'The anti-narcotics service has brought the cabinet new figures on cultivation. The provincial delegation asks the minister to publish the cost of keeping district clinics open alongside the enforcement totals. [WODFrontier]',
        ('Pay provincial staff to prepare both returns','add_to_variable = { wod_research = 1 } add_to_variable = { wod_staff = 1 }'),
        ('Use the national service figures','add_to_variable = { wod_intel = 1 } add_to_variable = { wod_network^wod_chief = 1 }')),
    Episode(229,'COL','2000-10','What will Plan Colombia protect?',
        'The cabinet has received proposals to protect the courts, develop the rural districts and equip the security forces. [WODColombiaAid] The mayors want a commitment that civilian programs will still have staff when the foreign delegations go home.',
        ('Guarantee local health and development staff','set_country_flag = wod_civilian_plan add_to_variable = { wod_prevent = 1 } add_to_variable = { wod_staff = 2 }'),
        ('Reserve personnel for the courts','set_variable = { wod_control = 2 } add_to_variable = { wod_enforce = 1 } add_to_variable = { wod_integrity^wod_chief = 1 }')),
]
CONTEXT={
    'Aftercare':('has_country_flag = wod_aftercare','The community program has agreed to accept referrals.','The two federal hospitals have few local partners.'),
    'Quota':('has_country_flag = wod_quota_registry','The factory returns are in order. Linking them to the hospital figures would free an examiner for field work.','The hospital figures cannot yet be reconciled with national production estimates.'),
    'Boggs':('has_country_flag = wod_boggs','The administration supported minimum terms in the Boggs debate.','The administration\'s earlier defense of judicial discretion is back under scrutiny.'),
    'Border':('USA = { has_country_flag = wod_border_invitation }','Washington is asking for joint talks.','The American inspection order has left the crossings in disarray.'),
    'GrantStatus':('check_variable = { wod_cap > 0 }','Congress has left room for treatment grants under the current ceiling.','A coordinating office cannot spend a grant Congress has yet to authorize.'),
    'Registers':('has_country_flag = wod_hospital_register','Our existing hospital registers give the pilot a head start.','The hospitals still use incompatible forms.'),
    'Panel':('has_country_flag = wod_dawn','The Drug Abuse Warning Network has submitted its tables.','A proposal to broaden hospital reporting has reached the cabinet.'),
    'Accord':('has_country_flag = wod_border_accord','The earlier border accord offers a precedent for sharing summaries.','The investigators lack a standing arrangement for this exchange.'),
    'Guadalajara':('has_country_flag = wod_joint_review','Mexico has agreed to a joint review.','Mexico has put its own prosecutor in charge.'),
    'CocaineEvidence':('check_variable = { wod_seen^3 = 1 }','The staff have hospital estimates, but no complete count.','The committee has no verified local estimate for crack.'),
    'ThresholdRecord':('check_variable = { wod_ratio = 1 }','Federal law still counts one gram of crack as a hundred grams of powder.','Federal law already sets the same weight threshold for both forms.'),
    'Strategy':('has_country_flag = wod_ondcp','The Office of National Drug Control Policy wants the cost recorded in its strategy.','Departments disagree over who would monitor the grant.'),
    'Mekong':('BRM = { has_country_flag = wod_mekong }','Burma has offered district interpreters.','No common translation service is available.'),
    'Concessions':('has_country_flag = wod_unreliable_returns','The Havana concessions still cast doubt on official figures.','Inspectors have access to the concession accounts.'),
    'Frontier':('AFG = { has_country_flag = wod_district_compact }','Across the border, local appointments have been recognized.','Across the border, the district returns remain difficult to compare.'),
    'ColombiaAid':('has_country_flag = wod_aid_recipient var:wod_aid_source = { tag = USA }','The American treatment grant is already on the books.','There is no American treatment grant in the current budget.'),
}
# The final review uses a local unresolved question instead of a shared cabinet speech.
CLOSINGS={
    'USA':('The national strategy goes to committee','The Appropriations Committee wants a single page reconciling treatment grants with local waiting lists. The director would prefer to submit the national average. [WODStrategy]'),
    'MEX':('A new government asks for the files','State investigators are preparing the files a successor administration will inherit. A state governor wants the limits on foreign access written into the handover. [WODAccord]'),
    'COL':('A judge asks for another year','The appropriation for the guards who protect the courts is about to run out. The justice minister wants it renewed. The mayors want the guards released to their own towns.'),
    'PRU':('The valley council brings its accounts','The valley council has arrived with its first set of accounts. A national auditor wants to see receipts before authorizing another installment. [WODValley]'),
    'BOL':('An appeal from the growers','Two villages dispute which council should decide a cultivation appeal. [WODGrowers] The ministry can keep the current procedure or call representatives back to the capital.'),
    'CUB':('An audit of the Havana concessions','A revenue delegation is asking the cabinet to ratify the concession accounts. [WODConcessions] An independent inquiry could cost the administration the support of its original sponsors.'),
    'PAN':('The signatures on the port ledger','The port authority wants to transfer its witness files to a permanent archive. The magistrates say a seal on the envelope is no substitute for a chain of signed receipts.'),
    'BRM':('The district payroll','A clinic in Shan State has submitted two payrolls for the same staff, one from a district council and one from the ministry. Only one appointment system can survive the next budget.'),
    'LAO':('The village keeps a copy','A provincial official asks whether local staff may keep the register after the next regional review. [WODMekong] The cabinet must decide whether the names are safe enough where they are.'),
    'SIA':('The next Chiang Mai survey','The regional office wants to keep its survey team after the current report goes to press. The district councils ask whether that money would do more good in the clinics. [WODMekong]'),
    'AFG':('A district hospital changes hands','The hospital has kept its patient records through a change of local administrators. The new officials dispute the appointments made under the last district agreement.'),
    'PAK':('The liaison returns to the province','The frontier liaison has completed a term in the capital. Provincial officials want their approval rights renewed before a successor is sent. [WODFrontier]'),
    'TUR':('Who inherited the harvest claims?','Several farmers have died since their original applications. Their heirs want the ministry to recognize the old promises. [WODTenant]'),
    'HOL':('When a permit crosses the city line','The council across the river has adopted different cannabis rules. The mayors want a common licensing agreement. Prosecutors want a fresh national decision.'),
    'SWI':('The cantons compare follow-up records','The cantonal health officers have brought their follow-up figures to the capital. [WODSwiss] The pilot budget is about to expire.'),
    'NGA':('A director comes up for renewal','Regional offices want to retain the agency director through the next funding round. [WODRegister] The cabinet may reopen the appointment and the terms of outside review together.'),
}
CONTEXT.update({
    'Valley':('has_country_flag = wod_valley_compact','The cooperative has already received bridging funds.','Only the district survey has been commissioned.'),
    'Growers':('has_country_flag = wod_grower_board','The appeals board already includes growers.','The original ministry survey has no local signatories.'),
    'Tenant':('has_country_flag = wod_tenant_guarantees','The old guarantees included tenants.','The old guarantees followed the land register.'),
    'Swiss':('has_country_flag = wod_swiss_trial','They have results from the heroin prescription trial.','They can report on conventional services alone.'),
    'Register':('has_country_flag = wod_public_register','The original appointment is in the public record.','The original appointment was made without a public register.'),
})

def install(event,effect,define,history):
    effect('propose_disparity',['if = { limit = { has_country_flag = wod_act NOT = { has_country_flag = wod_pending } } wod_open_draft = yes set_variable = { wod_offer = wod_cap } set_variable = { wod_substance = 2 } set_variable = { wod_ratio_draft = 1 } wod_count_support = yes }'])
    effect('propose_parity',['if = { limit = { has_country_flag = wod_act NOT = { has_country_flag = wod_pending } } wod_open_draft = yes set_variable = { wod_offer = wod_cap } set_variable = { wod_substance = 2 } set_variable = { wod_ratio_draft = 0 } wod_count_support = yes }'])
    for name,(test,yes,no) in CONTEXT.items():
        define(name,[(test,yes)],no)
    assert len({e.number for e in EPISODES})==len(EPISODES)
    titles,orders=[],[]
    dispatch={}
    for ep in EPISODES:
        options=[]
        for idx,((choice,action),weight) in enumerate(zip((ep.first,ep.second),(ep.weight,100-ep.weight))):
            code=ep.number*10+idx
            options.append((choice,action+' wod_rebalance = yes add_to_array = { wod_archive = '+str(code)+' } wod_record_choice = yes',weight))
            orders.append(('check_variable = { wod_file = '+str(code)+' }',choice))
        titles.append((f'OR = {{ check_variable = {{ wod_file = {ep.number*10} }} check_variable = {{ wod_file = {ep.number*10+1} }} }}',
                       ep.month+'    /    '+ep.title))
        event(ep.number,ep.title,ep.issue,options,trigger='tag = '+ep.tag)
        dispatch.setdefault(ep.tag,[]).append(f'''if = {{
            limit = {{ {ep.window()} NOT = {{ has_country_flag = wod_chapter_{ep.number} }} {ep.guard} }}
            set_country_flag = wod_chapter_{ep.number}
            country_event = {{ id = cwicdrugs.{ep.number} }}
        }}''')
    for tag,items in dispatch.items():
        history.append('if = { limit = { tag = '+tag+' }\n        '+'\n        '.join(items)+'\n    }')
    define('FileTitle',titles,'No historical decisions on file')
    define('FileOrder',orders,'')
    effect('record_choice',[
        'set_variable = { wod_cursor = wod_archive^num }',
        'subtract_from_variable = { wod_cursor = 1 }',
        'wod_read_file = yes'])
    effect('read_file',[
        'set_variable = { wod_file = wod_archive^wod_cursor }',
        'set_variable = { wod_record_num = wod_cursor }',
        'add_to_variable = { wod_record_num = 1 }'])
