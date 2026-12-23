# YANSA draft (YAN, tree KMT_Burma_50s; off-history follow-up YANSA_50s_Victory): the Kuomintang remnants in the
# Shan hills, from the bookmark to the second evacuation (spring 1961).
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# Struggle: YANSA is BUR group 11 (BUR_kmt_pulse spawns it, BUR_war_kmt, BUR_ending_orphaned_no_more needs
# YAN holding states 787 and 788 after June 1954 with strength 500+).

# ---------- THE LOST ARMY (objectives) ----------
n('A0','The Lost Army',4.5,0,0,tag=O,obj=[['YAN exists in the Shan hills',1,1]],fx=['Always bypassed; Li Mi\'s army measured by what it holds'],was=['YAN_The_Restoration_Army (empty header)'])
n('AR','Recruits',0.5,1,0,['A0'],tag=O,obj=[['BUR strength of group 11',150,600]],fx=['Manpower'],was=['YAN_Establish_the_Overseas_Chinese_161st_Division'])
n('AW','Arms',2.5,1,0,['A0'],tag=O,obj=[['Infantry equipment in stock',500,3000]],fx=['Infantry weapons'],was=['YAN_CIA_Weapon_Shipments'])
n('AH','Mong Hsat',4.5,1,0,['A0'],tag=O,obj=[['Airfield at Mong Hsat',0,1]],fx=['Air supply'],was=['YAN_Develop_Mong_Hsat'])
n('AT','The Officer Corps',6.5,1,0,['A0'],tag=O,obj=[['Army experience',10,50]],fx=['Doctrine cost'],was=['YAN_Reorganize_the_Officer_Corps'])
n('AS','Hill Fortresses',8.5,1,0,['A0'],tag=O,obj=[['Forts in Kengtung',0,4]],fx=['Defence in hills'],was=['New'])
n('AR1','Overseas Chinese',0,2,0,['AR'],tag=O,obj=[['Recruits from Thailand and Malaya',0,2]],fx=['Divisions'],was=['YAN_Recruit_More_Overseas_Chinese'])
n('AR2','Lahu and Wa Levies',1,2,0,['AR'],tag=O,obj=[['Local levies raised',0,2]],fx=['Militia template'],was=['YAN_Recruit_Wa_Christians','YAN_Rally_Anti_Communist_Militias'])
n('AW1','Airdrops',2,2,0,['AW'],tag=O,obj=[['Air drops received',0,4]],fx=['Support weapons'],was=['YAN_Light_Artillery_Shipments'])
n('AW2','Black Market Weapons',3,2,0,['AW'],tag=O,obj=[['Equipment bought',0,500]],fx=['Infantry weapons'],was=['YAN_Black_Market_Weapons'])
n('AH1','The Airstrip',4,2,0,['AH'],tag=O,obj=[['Air base level',0,2]],fx=['Transport range'],was=['YAN_Develop_Mong_Hsat'])
n('AH2','Radio Station',5,2,0,['AH'],tag=O,obj=[['Radio built',0,1]],fx=['Coordination'],was=['New'])
n('AT1','The University',6,2,0,['AT'],tag=O,obj=[['Anti-Communist University (focus)',0,1]],fx=['Officer experience'],was=['YAN_Establish_the_Yunnan_Anti_Communist_University'])
n('AT2','Thai Instructors',7,2,0,['AT'],tag=O,obj=[['Thai police instructors',0,1]],fx=['Training time'],was=['YAN_Thai_Officers'])
n('AS1','Kengtung Posts',8,2,0,['AS'],tag=O,obj=[['Forts',0,2]],fx=['Entrenchment'],was=['New'])
n('AS2','The Salween Crossings',9,2,0,['AS'],tag=O,obj=[['Infrastructure in state 787',1,3]],fx=['Supply'],was=['New'])
n('AZ','An Army without a Country',4.5,3,0,['AR1','AR2','AW1','AW2','AH1','AH2','AT1','AT2','AS1','AS2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['Read by the evacuation fork and by BUR_ending_orphaned_no_more'],was=['YAN_The_Twenty_Sixth_Army'])
# ---------- THE OPIUM ECONOMY (objectives) ----------
n('O0','The Opium Economy',15.5,0,0,tag=O,obj=[['Caravans taxed',1,1]],fx=['Always bypassed; income as modifiers with a stability and opinion price, never cash'],was=['YAN_Utilize_Opium_Commerce (flat money)'])
n('OC','The Caravans',11.5,1,0,['O0'],tag=O,obj=[['Opium routes held',1,3]],fx=['Tax efficiency; Shan friendliness down'],was=['YAN_Trade_Opium_for_Weaponry'])
n('OP','The Thai Police',13.5,1,0,['O0'],tag=O,obj=[['Phao\'s police deal (focus)',0,1]],fx=['Imports through Chiang Mai'],was=['YAN_Strike_A_Deal_with_the_Thai_Police'])
n('OH','Hong Kong Money',15.5,1,0,['O0'],tag=O,obj=[['Hong Kong financing (focus)',0,1]],fx=['Production efficiency'],was=['YAN_Hong_Kong_Aid (flat money)','YAN_Recruit_Private_Financing (flat money)'])
n('OL','The Laos Route',17.5,1,0,['O0'],tag=O,obj=[['LOS opinion',0,50]],fx=['Supply from Laos'],was=['YAN_Build_Ties_with_Laos'])
n('OR','The Refineries',19.5,1,0,['O0'],tag=O,obj=[['Refineries in Kengtung',0,2]],fx=['Income modifier; USA opinion down'],was=['YAN_Commerical_Opium_Centers'])
n('OC1','Tax the Mule Trains',11,2,0,['OC'],tag=O,obj=[['Caravans taxed (decision)',0,3]],fx=['Tax modifier'],was=['YAN_Extort_Taxes_From_Locals'])
n('OC2','Golden Triangle Posts',12,2,0,['OC'],tag=O,obj=[['Border states held',1,2]],fx=['Opium route'],was=['YAN_Occupy_the_Golden_Triangle'])
n('OP1','Chiang Mai Brokers',13,2,0,['OP'],tag=O,obj=[['SIA opinion',10,50]],fx=['Imports'],was=['YAN_Opium_for_Thai_Weaponry'])
n('OP2','Police Escorts',14,2,0,['OP'],tag=O,obj=[['Thai escorts arranged',0,1]],fx=['Supply'],was=['YAN_Friends_in_the_Thai_Police'])
n('OH1','Overseas Chinese Merchants',15,2,0,['OH'],tag=O,obj=[['Merchants recruited',0,2]],fx=['Consumer goods'],was=['YAN_Recruit_Private_Financing'])
n('OH2','Taipei\'s Accounts',16,2,0,['OH'],tag=O,obj=[['CHI opinion',30,75]],fx=['Production'],was=['YAN_Further_Aid_From_Taipei'])
n('OL1','Mekong Landings',17,2,0,['OL'],tag=O,obj=[['Lao border posts',0,2]],fx=['Supply'],was=['YAN_Laotian_Cooperation'])
n('OL2','Vientiane Contacts',18,2,0,['OL'],tag=O,obj=[['LOS opinion',0,25]],fx=['Opinion'],was=['YAN_Increase_Ties_with_Laos'])
n('OR1','Morphine Base',19,2,0,['OR'],tag=O,obj=[['Refinery built',0,1]],fx=['Income; stability down'],was=['YAN_Embrace_The_Opium_Trade'])
n('OR2','Hide It from Washington',20,2,0,['OR'],tag=O,obj=[['USA opinion above',0,10]],fx=['USA opinion floor'],was=['New'])
n('OZ','A Narco-Army',15.5,3,0,['OC1','OC2','OP1','OP2','OH1','OH2','OL1','OL2','OR1','OR2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['Read by Washington and Bangkok\'s events; feeds the 1960s Golden Triangle'],was=['New'])

# ---------- THE COMMAND ----------
n('EV0','The 93rd Division Crosses',24,0,0,tag='event',kind='event',fx=['Jan 1950: Lu Han has gone over in Kunming, the 8th and 26th Armies\' remnants enter Kengtung; BUR_kmt_pulse spawns group 11'],was=['MYR_The_Kuomintang_Invasion'])
n('K1','Gather the Stragglers',24,1,35,tag='unlock',hist=1,fx=['Opens the command, the Yunnan raids, the hills and the outside world'],was=['YAN_The_Restoration_Army'])
n('K2','The 93rd and the 26th',22.5,2,50,['K1'],tag='lever',hist=1,fx=['Divisions re-formed from the Yunnan disaster: group 11 strength +80'],was=['YAN_Reorganizing_from_the_Yunnan_Diaster','YAN_Remnants_from_the_Eighth_Army'])
n('K3','The Battle of Tachileik',24,2,35,['K1'],f='1950.06.15',tag='choice',hist=1,fx=['The Tatmadaw attacks and is thrown back: BUR_war_kmt, BRM strength loss, YAN escalation +50'],was=['YAN_Clashes_with_Burma'],lk=[['Answers','BRM D-front: the struggle\'s KMT war']])
n('K4','Local Support from Kengtung',25.5,2,35,['K1'],tag='lever',hist=1,fx=['The sawbwa\'s men and the Lahu: Shan friendliness toward YAN up'],was=['YAN_Local_Support_from_Kengtung'])
n('K5','Li Mi Returns',23,3,35,['K2'],f='1951.02.01',tag='unlock',hist=1,fx=['General Li Mi takes command: country leader'],was=['YAN_General_Li_Mi_Returns'])
n('K6','Relocate to Mong Hsat',25,3,50,['K3','K4'],tag='lever',hist=1,fx=['Needs the battle and the sawbwa: the headquarters and airstrip; opens AH'],was=['YAN_Relocate_to_Mong_Hsat'])
n('K7','The National Salvation Army',23.5,4,50,['K5','K6'],tag='unlock',hist=1,fx=['Needs Li Mi and the base: YANSA founded (YANSA.101)'],was=['YAN_Establish_the_Yunnan_Anticommunist_National_Salvation'])
n('K8','The Anti-Communist University',25.5,4,35,['K6'],tag='lever',hist=1,fx=['Officers trained at Mong Hsat; AT1'],was=['YAN_Establish_the_Yunnan_Anti_Communist_University'])
n('K9a','Obey Taipei',23,5,35,['K7'],ex=['K9b'],f='1953.06.01',tag='choice',hist=1,fx=['Li Mi follows the Generalissimo: the evacuation is negotiated'],was=['YAN_Stay_the_Course'])
n('K9b','Resist Taipei\'s Orders',24,5,35,['K7'],ex=['K9a'],tag='choice',alt=1,fx=['The army goes its own way: CHI opinion down, opens the Shan State'],was=['YAN_Resist_Taipeis_Orders'])
n('K10','Reorganise the Officer Corps',25.5,5,35,['K8'],tag='lever',hist=1,fx=['Experience; AT objectives'],was=['YAN_Reorganize_the_Officer_Corps'])
n('K11','Liu Yuan-lin\'s Volunteers',23.5,6,50,['K9a|K9b'],f='1954.08.01',tag='choice',hist=1,fx=['After Li Mi\'s dissolution: the Anti-Communist Volunteer Army under Liu Yuan-lin; leader swap'],was=['YAN_Liu_Yuan_lins_Anticommunist_Volunteer_Army'])
n('K12','Mong Pa Liao',25,6,50,['K11','K10'],tag='lever',hist=1,fx=['Needs the new command and its officers: headquarters moved toward Laos'],was=['YAN_Expand_Our_Base_of_Operations'])
# ---------- BACK TO YUNNAN ----------
n('Y1','Operation Paper',29,1,35,f='1951.01.01',tag='initiative',hist=1,fx=['CIA arms through Thailand: event to USA; reads korean_war'],was=['YAN_Operation_Paper (KMT_BURMA.1)','YAN_CIA_Weapon_Shipments'],lk=[['Answers','Korean_War_Yan.1 / .5'],['Sends','event to USA (new)'],['Reads','korean_war']])
n('Y2','Recruit Wa Christians',28,2,35,['Y1'],tag='lever',hist=1,fx=['Wa levies: AR2'],was=['YAN_Recruit_Wa_Christians'])
n('Y3','Bribe Yunnan Officials',29.5,2,35,['Y1'],tag='lever',alt=1,fx=['Contacts inside Yunnan: invasion result event weighted'],was=['YAN_Bribe_Local_Yunnan_Officials'])
n('Y4','A Second Front for Korea',31,2,35,['Y1'],tag='initiative',hist=1,fx=['Pitch to Washington: draw the PLA south; USA event'],was=['New'],lk=[['Sends','event to USA (new)']])
n('Y5','Strike Yunnan',28.5,3,50,['Y2','Y3|Y4'],f='1951.05.01',tag='choice',hist=1,fx=['Needs levies and a reason to go: start_border_war with PRC; the result event can fire Victory in Yunnan'],was=['YAN_Strike_Yunnan'])
n('Y6','Overseas Chinese Recruits',30.5,3,35,['Y3|Y4'],tag='lever',hist=1,fx=['AR1 objective'],was=['YAN_Recruit_More_Overseas_Chinese'])
n('Y8','The Yunnan Underground',31.5,3,35,['Y4'],tag='lever',alt=1,fx=['Agents across the border; second incursion stronger'],was=['New'])
n('Y7','The Second Incursion',29.5,4,50,['Y5','Y6|Y8'],f='1952.07.15',tag='choice',hist=1,fx=['Needs the first raid and new men: second border war; fails historically'],was=['YAN_Operation_Monsoon'])
n('EVV','Victory in Yunnan',31.5,4,0,tag='event',kind='event',fx=['Off-history result of Y5 or Y7: loads YANSA_50s_Victory (69 focuses, 59 undefined events today)'],was=['YAN_Victory_In_Yunnan'])
# ---------- THE SHAN HILLS (the struggle) ----------
n('S0','Guests in the Shan Hills',37,1,35,tag='unlock',hist=1,fx=['Opens relations with the hill peoples; moves Shan, Kokang, Karen and Wa meters through BUR_apply_group_delta'],was=['New'])
n('S1','Recruit Local Warlords',34.5,2,35,['S0'],tag='lever',hist=1,fx=['Kokang friendliness toward YAN up (group 8)'],was=['YAN_Recruit_Local_Warlords'])
n('S2','Lahu and Akha Levies',36,2,35,['S0'],tag='lever',hist=1,fx=['Strength +40'],was=['YAN_Recruit_Local_Mapang'])
n('S3','Tax the Caravans',37.5,2,35,['S0'],tag='lever',hist=1,fx=['OC objective; Shan friendliness -5'],was=['YAN_Utilize_Opium_Commerce'])
n('S5a','Pay for Rice',35.5,3,35,['S1|S2'],ex=['S5b'],tag='choice',alt=1,fx=['Shan friendliness +10'],was=['New'])
n('S5b','Seize the Rice',36.5,3,35,['S1|S2'],ex=['S5a'],tag='choice',hist=1,fx=['Shan friendliness -15, strength +30'],was=['YAN_Seize_Rice_Production','YAN_Forced_Labor'])
n('S6','Ally with the Karen',38.5,3,50,['S2','S3'],tag='initiative',hist=1,fx=['Needs levies and money: event to KAY, KNDO alliance; BRM escalation +50'],was=['YAN_Ally_with_the_Karen'],lk=[['Sends','event to KAY (new)']])
n('S7','Arms for the KNDO',38,4,35,['S6'],tag='lever',hist=1,fx=['Karen strength +40; read by BRM\'s UN case'],was=['YAN_Operation_Earth'])
n('S8','The Shan Sawbwas',36,4,50,['S5a|S5b','S1'],tag='choice',hist=1,fx=['Needs a rice policy and the warlords: the chiefs tolerate or resent the army'],was=['YAN_Recruit_Shan_Allies'])
n('S9a','Declare a Shan State',35.5,5,50,['S8'],ex=['S9b'],tag='choice',alt=1,fx=['YANSA.100: CHI autonomy cut, Shan status to allied'],was=['YAN_Declare_an_Indpendent_Shan_State'])
n('S9b','Stay Guests',36.5,5,35,['S8'],ex=['S9a'],tag='choice',hist=1,fx=['No state: the hills\' friendliness holds'],was=['New'])
n('S10','The Partition of Burma',38.5,5,50,['S9a','S7'],tag='choice',alt=1,fx=['Needs a Shan State and the Karen: Collapse_Burma.1; BUR_ending_orphaned_no_more pursued'],was=['YAN_The_Partition_of_Burma'])
# ---------- THE UN AND THE EVACUATIONS ----------
n('EVU','Burma Goes to the UN',44.5,0,0,tag='event',kind='event',fx=['BRM F2 (Mar 1953) and UNGA 707: the Four-Nation committee opens in Bangkok'],was=['BURMA_KMT_UN.1 (BRM side)'])
n('E1','Answer the Four Nations',44.5,1,35,f='1953.05.22',tag='unlock',hist=1,fx=['YAN delegates in Bangkok with the USA, CHI, SIA and BRM'],was=['CHI_reaction_to_burmese_un_complaint (ROC side)'],lk=[['Answers','CHI_reaction_to_burmese_un_complaint']])
n('E2a','Comply in Name',43,2,35,['E1'],ex=['E2b','E2c'],tag='choice',hist=1,fx=['Old men and families flown out, the best units stay'],was=['YAN_Fake_Evacuations_to_the_UN (KMT_BURMA.10)'])
n('E2b','Comply in Full',44,2,35,['E1'],ex=['E2a','E2c'],tag='choice',alt=1,fx=['BUR_resolve_integrate for group 11 is impossible: YAN evacuates and is annexed by CHI; tree ends'],was=['New'])
n('E2c','Refuse Outright',45,2,35,['E1'],ex=['E2a','E2b'],tag='choice',alt=1,fx=['USA and SIA opinion down sharply; Burma\'s offensives stronger'],was=['New'])
n('E3','The Evacuation Flights',43,3,50,['E2a'],f='1953.11.07',tag='lever',hist=1,fx=['About 7,000 flown from Chiang Rai: group 11 strength -250'],was=['New'])
n('E4','Hide the Best Units',44.5,3,35,['E2a|E2c'],tag='lever',hist=1,fx=['Strength floor 200; BRM opinion down'],was=['New'])
n('E5','Operation Heaven',46,3,35,['E2a|E2b'],tag='choice',alt=1,fx=['Taipei\'s order to go home in full: Operation_Heaven.2'],was=['YAN_Give_into_Operation_Heaven'])
n('E6','Dissolve in Name',43.5,4,35,['E3','E4'],f='1954.05.30',tag='choice',hist=1,fx=['Needs the flights and the hidden units: Li Mi announces the army dissolved'],was=['New'])
n('E8','Rebuild after the Flights',43.5,5,50,['E6'],tag='lever',hist=1,fx=['Strength +100 over a year; BUR_kmt_pulse resumes'],was=['YAN_Regroup_in_Burma'])
n('E9','The Air Bridge Resumes',45.5,5,35,['E6|E5'],tag='lever',hist=1,fx=['Taiwanese aerial resupply: AW1'],was=['YAN_Taiwanese_Resumption_of_Aeriel_Resupply','YAN_Establish_an_Air_Bridge_Between_Mong_Hsat_and_Taipei'])
n('EVM','Operation Mekong',46,4,0,tag='event',kind='event',fx=['BRM F7 (Nov 1960 to Jan 1961): Burmese and PLA columns take Mong Pa Liao'],was=['None'])
n('E7a','The Second Evacuation',43.5,6,35,['E8','E9|K12'],ex=['E7b'],f='1961.03.17',tag='choice',hist=1,fx=['Needs the rebuilt army: flights to Taiwan; group 11 resolved, the struggle\'s KMT front closes'],was=['New'])
n('E7b','Across the Mekong',44.5,6,35,['E8','E9|K12'],ex=['E7a'],tag='choice',alt=1,fx=['The 3rd and 5th Armies move to Thailand and Laos: hooks for SIA and LOS in the 1960s'],was=['YAN_Stay_the_Course'],lk=[['Feeds','SIA_Complete_Collapse_of_YANSA']])

# ---------- ABROAD ----------
n('W0','Friends of Free China',52.5,1,35,tag='unlock',hist=1,fx=['Opens Taipei, Bangkok, Washington and Vientiane'],was=['YAN_YANSA (empty header)'])
n('W1','Supply from Taipei',49.5,2,35,['W0'],tag='initiative',hist=1,fx=['Event to CHI; answers CHI_supply_yansa'],was=['YAN_Further_Aid_From_Taipei'],lk=[['Answers','CHI_supply_yansa (KMT_Taiwan50s.50)'],['Sends','event to CHI (new)']])
n('W2','The Taipei Air Bridge',49.5,3,35,['W1'],tag='lever',hist=1,fx=['AH1 objective'],was=['YAN_Establish_an_Air_Bridge_Between_Mong_Hsat_and_Taipei'])
n('W3','Phao\'s Police',51,2,35,['W0'],tag='initiative',hist=1,fx=['Event to SIA: Police General Phao\'s deal; OP objectives'],was=['YAN_Strike_A_Deal_with_the_Thai_Police','YAN_Friends_in_the_Thai_Police'],lk=[['Answers','SIA_Intensify_YANSA_Support'],['Sends','event to SIA (new)']])
n('W4','Thai Military Access',51,3,35,['W3'],tag='lever',hist=1,fx=['Transit through Chiang Rai'],was=['YAN_Thai_Military_Access','YAN_Solidify_Thai_Support'],lk=[['Answers','SIA_Airdrop_Supplies_to_YANSA']])
n('W5','The Sea Supply Company',52.5,2,35,['W0'],tag='lever',hist=1,fx=['The CIA\'s Bangkok front; AW1'],was=['YAN_CIA_Advisors','YAN_Secure_CIA_Support'])
n('W6','Washington Disowns Us',53,3,35,['W5'],f='1953.04.23',tag='choice',hist=1,fx=['After UNGA 707: USA opinion down; aid stops unless SEATO flag'],was=['YAN_Continue_Negotiations_with_America'],lk=[['Reads','SEATO_Founded']])
n('W7','Ties with Vientiane',54.5,2,35,['W0'],tag='lever',hist=1,fx=['OL objectives'],was=['YAN_Build_Ties_with_Laos'])
n('W8','Against the Pathet Lao',55,3,35,['W7'],f='1960.09.01',tag='initiative',hist=1,fx=['Irregulars for Phoumi Nosavan: LOS event'],was=['YAN_Laotian_Cooperation'],lk=[['Sends','event to LOS (new)'],['Reads','Laos civil war content']])
n('W9','Hong Kong Money',50,4,35,['W2','W4'],tag='lever',hist=1,fx=['Needs Taipei\'s planes and Thai transit: OH objectives'],was=['YAN_Hong_Kong_Aid'])
n('W10','The Asian Anti-Communist League',54,4,35,['W6','W7'],f='1954.06.15',tag='lever',hist=1,fx=['Needs Washington\'s answer and Laos: APACL founded in Jinhae'],was=['YAN_Regional_Anti_Communist_Propaganda'],lk=[['Reads','KOR Syngman Rhee content']])

START, END = '1949.5.23', '1961.5.1'
ORDER = ('K1 W0 K2 S0 K4 K3 S1 S2 S3 W3 Y1 K5 Y4 Y2 Y5 K6 W1 W5 S5b K7 K8 S6 Y6 Y7 S7 W4 W2 W7 W6 E1 K9a E2a E4 '
         'E3 S8 S9b K10 E6 W10 K11 W9 E8 E9 K12 W8 E7a').split()
META = dict(
    out='yansa_tree_draft.html', title='YANSA Tree Draft',
    hero_h='The Lost Army 1949 to 1961: an army without a country, played between Taipei, Bangkok and the UN',
    hero_p='YANSA is the Burma struggle\'s group 11. Its army and its opium economy become objective plans; the clicked tree is the command (Li Mi, Mong Hsat, the National Salvation Army, Liu Yuan-lin), the raids into Yunnan, the hills it lives off, the UN and the two evacuations, and its patrons. Victory in Yunnan stays the off-history door into YANSA_50s_Victory.',
    window='Yunnan Anti-Communist National Salvation Army · National Focus', sub='Li Mi · May 1949 to spring 1961 · draft 1',
    nav=[['Plans', 0], ['Command', 22], ['Yunnan', 28], ['The Hills', 34], ['The UN', 42], ['Abroad', 49]],
    histx=22, first='K1', end_label='Second evacuation',
    timeline_h='Timeline check: the historical path against the dates',
    links_p='YANSA is the most talked-to actor in Burma: Taipei, Bangkok, Washington and Tibet send it events and supply it. The answering focus is in the last column.',
    moved_h='Left for other content', moved_p='YANSA_50s_Victory (off-history Yunnan) and the 1960s Golden Triangle in Thailand and Laos.',
    note='From a static parse of <code>development-branch</code> and <code>_tools/focus_rework/sea/hooks.md</code>, 7 Dec 2026. KMT_Burma_50s has no localisation for any of its 99 focuses today. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Command and Yunnan (clicked)', 22, 32], ['The hills: the Burma struggle (clicked)', 34, 39], ['The UN and the evacuations (clicked)', 42, 46], ['Abroad (clicked)', 49, 55]],
    branches=[['The Lost Army', 0, 9, 1], ['The Opium Economy', 11, 20, 1], ['The Command', 22.5, 25.5], ['Back to Yunnan', 28, 31.5], ['The Shan Hills', 34.5, 38.5], ['The Evacuations', 43, 46], ['Abroad', 49.5, 55]],
    cols=57, foreign=[[49, 56]], inlay=[4.2, 21], rows=8)
