# Burmese Communist Party 1960s draft (BCP, tree BCP_60s): from the CWIC_focus_tree_transitions swap (1 Jan 1960)
# to the loss of the Pegu Yoma (Mar 1975). No later BCP tree exists.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# Struggle: BCP is still BUR group 1 (the struggle has no date limit). CPB (Thakin Soe's Red Flags) shares index 1.
# Levers: BUR_bcp_action_recruit, _front, _agitate, _raid, _aid; BUR_front_group_N; BCP_Seize_Rangoon.

# ---------- THE PEOPLE'S ARMY (objectives) ----------
n('A0','The People\'s Army',4.5,0,0,tag=O,obj=[['BCP_60s loaded',1,1]],fx=['Always bypassed; the army the party fields, read off the struggle meters and the stockpile'],was=['BCP_60s_Burmese_Peoples_Liberation_Army (empty header) and its three columns (15 focuses)'])
n('AR','Recruits',0.5,1,0,['A0'],tag=O,obj=[['BUR strength of group 1',300,800]],fx=['Manpower; recruit action cooldown shortened'],was=['BCP_60s_Burmese_Peoples_Liberation_Ground_Force'])
n('AW','Chinese Arms',2.5,1,0,['A0'],tag=O,obj=[['Infantry equipment in stock',1000,5000]],fx=['Support weapons bonus'],was=['BCP_60s_Integrate_the_Type_56'])
n('AB','Base Areas',4.5,1,0,['A0'],tag=O,obj=[['States controlled in the Yoma or the northeast',1,4]],fx=['Supply in hills and jungle'],was=['BCP_60s_Fortify_the_Irraddawy_River'])
n('AF','The Fronts',6.5,1,0,['A0'],tag=O,obj=[['Groups at front level 50 or more',0,3]],fx=['Front action cheaper'],was=['BCP_60s_Begin_Talks_with_the_Karan'])
n('AC','The Cadres',8.5,1,0,['A0'],tag=O,obj=[['Party school graduates (Beijing returnees done)',0,1]],fx=['Officer and commander traits'],was=['BCP_60s_Profesionalize_the_PLA'])
n('AR1','Peasant Volunteers',0,2,0,['AR'],tag=O,obj=[['Divisions',4,8]],fx=['Recruit action +10 strength'],was=['BCP_60s_Begin_Re_Armament'])
n('AR2','Hill Levies',1,2,0,['AR'],tag=O,obj=[['Wa or Kokang units (Northeast Command)',0,2]],fx=['Mountain attack'],was=['New'])
n('AW1','Type 56 Rifles',2,2,0,['AW'],tag=O,obj=[['Equipment received from PRC',0,2000]],fx=['Infantry weapons tech bonus'],was=['BCP_60s_Integrate_the_Type_56'])
n('AW2','Mobile Gunsmiths',3,2,0,['AW'],tag=O,obj=[['Support equipment in stock',20,150]],fx=['Support weapons'],was=['BCP_60s_Construct_Mobile_Gunsmith_Stations','BCP_60s_Establish_Hidden_Weapons_Caches'])
n('AB1','The Pegu Yoma',4,2,0,['AB'],tag=O,obj=[['Yoma state controlled',0,1]],fx=['Defence in the Yoma; read by Hold the Pegu Yoma'],was=['BCP_60s_Stiffen_Defenses'])
n('AB2','The Northeast',5,2,0,['AB'],tag=O,obj=[['Shan border states controlled',0,2]],fx=['Supply from Yunnan'],was=['New'])
n('AF1','The Karen Maoists',6,2,0,['AF'],tag=O,obj=[['Karen front level',10,60]],fx=['KNUP friendliness up (group 2)'],was=['BCP_60s_Request_KNLA_Partisan_Demobilization'])
n('AF2','The Kachin',7,2,0,['AF'],tag=O,obj=[['Kachin front level',0,50]],fx=['KIA friendliness up (group 9)'],was=['BCP_60s_Request_PLA_Offensives_into_Kachin'])
n('AC1','Political Commissars',8,2,0,['AC'],tag=O,obj=[['Rectification done (focus)',0,1]],fx=['Division organisation'],was=['BCP_60s_Establish_the_Burmese_Red_Guard'])
n('AC2','Radio from Yunnan',9,2,0,['AC'],tag=O,obj=[['Agitations carried out (action)',0,6]],fx=['Agitate action stronger'],was=['New'])
n('AZ','An Army of the People',4.5,3,0,['AR1','AR2','AW1','AW2','AB1','AB2','AF1','AF2','AC1','AC2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['War of liberation focuses cheaper; Hold the Pegu Yoma possible'],was=['BCP_60s_Ensure_Burmese_National_Security'])
# ---------- THE LIBERATED AREAS (objectives) ----------
n('L0','The Liberated Areas',15.5,0,0,tag=O,obj=[['BCP_60s loaded',1,1]],fx=['Always bypassed; what the party runs where it holds ground'],was=['BCP_60s_Make_Room_for_New_Agricultural_Plots'])
n('LL','Land',11.5,1,0,['L0'],tag=O,obj=[['Land reform level in held states',0,2]],fx=['Group 1 friendliness'],was=['BCP_60s_Commence_Agrarian_Reform'])
n('LR','The Levy',13.5,1,0,['L0'],tag=O,obj=[['Rice or opium levy decisions',0,4]],fx=['Political power and supply'],was=['BCP_60s_Loosen_Restrictions_on_the_Opium_Trade'])
n('LC','People\'s Courts',15.5,1,0,['L0'],tag=O,obj=[['Policing level',1,2]],fx=['Stability'],was=['BCP_60s_Create_a_National_Criminal_Code'])
n('LS','Schools',17.5,1,0,['L0'],tag=O,obj=[['Education level',1,2]],fx=['Research'],was=['BCP_60s_Draft_a_New_Constitution'])
n('LH','Clinics',19.5,1,0,['L0'],tag=O,obj=[['Healthcare level',1,2]],fx=['Attrition'],was=['New'])
n('LL1','Collective Plots',11,2,0,['LL'],tag=O,obj=[['Agriculture buildings in held states',0,3]],fx=['Food'],was=['BCP_60s_Launch_Collectivization_Efforts'])
n('LL2','Against the Landlords',12,2,0,['LL'],tag=O,obj=[['Landlords tried (decision)',0,2]],fx=['Group 1 friendliness up, stability down'],was=['BCP_60s_Execute_the_Hated_Landlords'])
n('LR1','The Rice Levy',13,2,0,['LR'],tag=O,obj=[['Rice levy decisions',0,2]],fx=['Supply'],was=['New'])
n('LR2','The Caravan Tax',14,2,0,['LR'],tag=O,obj=[['Opium tax decisions (Tax the Caravans)',0,2]],fx=['Political power; US opinion down'],was=['BCP_60s_Loosen_Restrictions_on_the_Opium_Trade'])
n('LC1','Village Councils',15,2,0,['LC'],tag=O,obj=[['States with a council',0,3]],fx=['Resistance suppression'],was=['New'])
n('LC2','Self-Criticism Meetings',16,2,0,['LC'],tag=O,obj=[['Rectification done (focus)',0,1]],fx=['Party unity'],was=['BCP_60s_Encourage_Self_Criticism'])
n('LS1','Literacy Teams',17,2,0,['LS'],tag=O,obj=[['Education level',1,2]],fx=['Education gain'],was=['BCP_60s_Expand_the_National_Peoples_Youth_Organization'])
n('LS2','Women in the Party',18,2,0,['LS'],tag=O,obj=[['Women\'s rights level',0,1]],fx=['Manpower'],was=['BCP_60s_Ensure_Gender_Equality'])
n('LH1','Barefoot Medics',19,2,0,['LH'],tag=O,obj=[['Healthcare level',1,2]],fx=['Attrition'],was=['New'])
n('LH2','Electric Light for the Hills',20,2,0,['LH'],tag=O,obj=[['Infrastructure in held states',0,2]],fx=['Supply'],was=['BCP_60s_Provide_Electricity_to_the_Kachin_People'])
n('LZ','A Red Base',15.5,3,0,['LL1','LL2','LR1','LR2','LC1','LC2','LS1','LS2','LH1','LH2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['The People\'s Republic starts with these laws in place'],was=['BCP_60s_Subsidize_Urban_Housing'])

# ---------- THE LINE ----------
n('EV60','U Nu Wins Again',25.5,0,0,tag='event',kind='event',fx=['Feb 1960: the Union Party wins; the BCP is still outlawed'],was=['None'])
n('R0','After the Caretakers',24,0,35,f='1960.01.01',tag='unlock',hist=1,fx=['Opens the party, the fronts and abroad'],was=['BCP_60s_The_Ne_Win_Military_Dictatorship'])
n('R1a','Against the Pyidaungsu Government',23,1,35,['R0'],tag='lever',hist=1,fx=['Agitate action stronger while U Nu governs; state religion read: Buddhist friendliness down'],was=['BCP_60s_Attempt_to_Rally_U_Nu_Supporters'])
n('R1b','Back the Federal Movement',25,1,35,['R0'],tag='lever',hist=1,fx=['The Shan and Kachin federal proposals of 1961: groups 5 and 9 friendliness up'],was=['New'])
n('R2','Denounce the Burmese Way',23,2,35,['R1a','R1b'],ex=['R2b'],f='1962.04.30',tag='choice',hist=1,fx=['Answers burma.1: the Revolutionary Council is bourgeois nationalism; escalation +50'],was=['BCP_60s_Denounce_the_Burmese_Path_to_Socialism','BCP_60s_Criticize_Bourgeois_Nationalization'],lk=[['Answers','burma.1 (Ne Win\'s coup)']])
n('R2b','Endorse the Burmese Way',25,2,35,['R1a','R1b'],ex=['R2'],tag='choice',alt=1,fx=['The NUF line: back the nationalisations, de-escalation +80, cadres uneasy'],was=['BCP_60s_Escalate_Anti_Junta_Sentiment (inverse)'])
n('R3b','The Students\' Union',22.5,3,35,['R2'],f='1962.07.07',tag='lever',hist=1,fx=['The Rangoon University union building dynamited: students go to the Yoma; recruits +40'],was=['New'])
n('R3','The Peace Parley',24,3,50,['R2|R2b'],f='1963.07.01',tag='initiative',hist=1,fx=['The Revolutionary Council\'s amnesty offer: delegation to Rangoon; event to BRM (new)'],was=['BCP_60s_Fight_Calls_For_Demobilization'],lk=[['Sends','event to BRM (new)']])
n('R3c','Ne Win\'s Prisons',25.5,3,35,['R2b'],tag='lever',alt=1,fx=['NUF leaders arrested anyway (1963): above-ground cadres flee; reads A Red Base'],was=['New'])
n('R4a','Demand Our Terms',23,4,35,['R3'],ex=['R4b'],f='1963.11.14',tag='choice',hist=1,fx=['Talks collapse on 14 Nov 1963: arrests of the NUF follow; escalation +100'],was=['BCP_60s_The_Liberation_Of_Burma'])
n('R4b','Accept the Council\'s Terms',25,4,50,['R3','R3c|R3b'],ex=['R4a'],tag='choice',alt=1,fx=['Proposal: a legal party under the Council (BUR_resolve_integrate for group 1 when friendliness allows); ends the war branch'],was=['New'])
n('R5','The Beijing Returnees',23,5,35,['R4a'],f='1964.01.01',tag='lever',hist=1,fx=['Ba Thein Tin\'s cadres stay in the Yoma after the talks: cadre objective opens'],was=['New'])
n('R5b','The Lanzin Party\'s Allies',25,5,35,['R4b'],tag='lever',alt=1,fx=['Work inside the Council\'s mass organisations'],was=['New'])
n('R6','The Rectification Campaign',23.5,6,50,['R5','R3b'],f='1965.06.01',tag='unlock',hist=1,fx=['Opens the Cultural Revolution branch'],was=['New'])
n('R6b','Union with the Council',25,6,50,['R5b'],tag='lever',alt=1,fx=['The struggle\'s group 1 dissolves (proposal); BCP stays as a cosmetic party'],was=['New'])

# ---------- THE CULTURAL REVOLUTION ----------
n('C0','The Cultural Revolution in the Yoma',29,7,50,['R6'],f='1966.09.01',tag='unlock',hist=1,fx=['Fires BCP.8; PRC opinion up'],was=['BCP_60s_The_Burmese_Cultural_Revolution'])
n('C1a','Intensify the Red Terror',27.5,8,35,['C0'],ex=['C1b'],tag='choice',hist=1,fx=['Stability down, party unity up, desertions'],was=['BCP_60s_Intensify_the_Red_Terror'])
n('C1c','Than Tun Thought',29,8,35,['C0'],tag='lever',hist=1,fx=['Leader popularity'],was=['BCP_60s_Intensify_the_Personality_Cult'])
n('C1b','Loosen Political Repression',30.5,8,35,['C0'],ex=['C1a'],tag='choice',alt=1,fx=['Front levels kept; Beijing cooler'],was=['BCP_60s_Loosen_Political_Repression'])
n('C2','Try the Revisionists',27.5,9,35,['C1a'],f='1967.06.01',tag='lever',hist=1,fx=['Goshal and Yebaw Htay executed: Moscow-line cadres removed'],was=['BCP_60s_Begin_the_Anti_Intellectual_Crusade'])
n('C2c','The Burmese Red Guards',29,9,35,['C1c','C1a|C1b'],tag='lever',hist=1,fx=['Needs Than Tun Thought and a line: recruits +60, stability down'],was=['BCP_60s_Establish_the_Burmese_Red_Guard','BCP_60s_Burn_Religious_Texts'])
n('C2b','Self-Criticism Instead',30.5,9,35,['C1b'],tag='lever',alt=1,fx=['Party unity without executions'],was=['BCP_60s_Substitute_Repression_For_Self_Criticism'])
n('C3','Purge the Army',28,10,35,['C2','C2c'],ex=['C3b'],tag='choice',hist=1,fx=['Officers purged: army experience down, loyalty up'],was=['BCP_60s_Begin_Military_Purges'])
n('C3b','Turn a Blind Eye',30,10,35,['C2c|C2b'],ex=['C3'],tag='choice',alt=1,fx=['Officers kept; the assassination chance falls'],was=['BCP_60s_Turn_a_Blind_Eye_to_PLA_Disillusionment'])
n('EVT','Than Tun Is Killed',29,4,0,tag='event',kind='event',fx=['24 Sep 1968, by a defector in his camp: BCP.9; chance and outcome read C3 or C3b'],was=['BCP_60s_The_Assassination_of_Thakin_Than_Tun (BCP.9 from a focus)'])
n('C5','Thakin Zin Takes the Chair',28,11,35,['C3|C3b'],f='1968.10.01',tag='lever',hist=1,fx=['After BCP.9: new leader traits'],was=['New'])
n('C5b','Avenge the Chairman',30,11,35,['C3|C3b'],tag='lever',hist=1,fx=['Raid action stronger for a year'],was=['New'])
n('C6a','Amnesty to the Red Flags',28,12,35,['C5','C5b'],ex=['C6b'],tag='choice',alt=1,fx=['CPB absorbed: strength +60'],was=['BCP_60s_Amnesty_to_the_Red_Flag_Faction','BCP_60s_Incorporate_the_Red_Flag_Faction'])
n('C6b','Leave Thakin Soe to His Fate',30,12,35,['C5','C5b'],ex=['C6a'],f='1970.11.08',tag='choice',hist=1,fx=['Thakin Soe captured (Nov 1970): CPB weakens'],was=['BCP_60s_Purge_Thakin_Soe'])

# ---------- THE FRONTS (the Burma struggle) ----------
n('D0','The NDUF Holds',35.5,0,35,tag='unlock',hist=1,fx=['The National Democratic United Front of 1959 carries over: front levels kept'],was=['BCP_60s_Consolidate_the_Southern_Rebelions'])
n('D1','The Karen Maoists',34,1,35,['D0'],tag='lever',hist=1,fx=['KNUP: Karen front +20 (group 2)'],was=['BCP_60s_Endorse_the_Karan_Maoist_Faction','BCP_60s_Begin_Talks_with_the_Karan'])
n('D2','Talks with the Mon',35.5,1,35,['D0'],tag='lever',hist=1,fx=['NMSP: Mon front +20 (group 4)'],was=['BCP_60s_Enter_Negotiations_with_the_Mon'])
n('D3','The Kachin Rising',37,1,35,['D0'],f='1961.02.05',tag='initiative',hist=1,fx=['The KIA is founded: Kachin front opens (group 9); event to KAC (new)'],was=['New'],lk=[['Sends','event to KAC (new)']])
n('D4','Karen Officers in the Army',33.5,2,35,['D1'],tag='lever',alt=1,fx=['Karen front +15, Karen burmanization down'],was=['BCP_60s_Appoint_Karan_Officers_to_lead_the_PLA'])
n('D5','A Karen Autonomous Region',35,2,35,['D1'],tag='lever',hist=1,fx=['Karen friendliness +15'],was=['BCP_60s_Agree_to_an_Autonomous_Region'])
n('D6','Mon Officials in the Party',36.5,2,35,['D2'],tag='lever',hist=1,fx=['Mon friendliness +15'],was=['BCP_60s_Promote_Mon_Officials_in_the_BCP','BCP_60s_Allow_for_Local_Rule'])
n('D7','Arms for the KIA',38,2,35,['D3'],tag='lever',alt=1,fx=['Kachin front +20, PRC opinion check'],was=['New'])
n('D8','After Bo Mya\'s Split',34,3,35,['D4|D5'],tag='lever',hist=1,fx=['The KNU breaks from the KNUP (1966-68): Karen front -20 or kept with D4'],was=['BCP_60s_Request_KNLA_Partisan_Demobilization'])
n('D9','The NDUF Programme',36.5,3,50,['D5','D6'],tag='lever',hist=1,fx=['Needs both: front levels +10 for every group in the NDUF'],was=['BCP_60s_Accept_Minority_Representation'])
n('D10','Consolidate the Southern Rebellions',35,4,50,['D8','D9'],tag='unlock',alt=1,fx=['Needs both: opens the war of liberation'],was=['BCP_60s_Consolidate_the_Southern_Rebelions'])
n('D11','Settle with the Kachin',37.5,4,35,['D9','D7'],tag='lever',alt=1,fx=['Kachin front to 60'],was=['New'])
n('D12','The National People\'s Liberation Army',34.5,5,50,['D10'],tag='lever',alt=1,fx=['BCP.10; KNUP and NMSP units join (BUR_resolve_integrate when friendliness allows)'],was=['BCP_60s_Found_the_National_Peoples_Liberation_Army','BCP_60s_Integrate_the_MNLA','BCP_60s_Integrate_the_KNLA'])
n('D13','Move into Tanintharyi',36,5,35,['D10'],tag='lever',alt=1,fx=['Base area in the south'],was=['BCP_60s_Call_the_Karan_People_to_Arms'])
n('D14','Ignite the Civil War',35,6,50,['D12','D13'],tag='lever',alt=1,fx=['BCP.14; opens BCP_Seize_Rangoon'],was=['BCP_60s_Ignite_the_Burmese_Civil_War'])

# ---------- THE NORTHEAST COMMAND ----------
n('N0','Beijing\'s Voice',42,2,35,['X1a'],f='1967.06.28',tag='initiative',hist=1,fx=['Answers the Rangoon anti-Chinese riots (new PRC event): Beijing radio backs the party openly'],was=['New'],lk=[['Answers','event from PRC (new)']])
n('N1','The Northeast Command',41,3,50,['N0'],f='1968.01.01',tag='initiative',hist=1,fx=['Forces from Yunnan cross at Mong Ko: event to PRC (new); Shan border states'],was=['BCP_60s_Request_Chinese_Supply_Airlifts'],lk=[['Sends','event to PRC (new)']])
n('N1b','Naw Seng\'s Kachin',43,3,35,['N0'],tag='lever',hist=1,fx=['The 1949 rebel commander returns: Kachin front +15'],was=['New'])
n('N2','Kokang Joins',40.5,4,35,['N1'],f='1968.03.01',tag='lever',hist=1,fx=['Pheung Kya-shin: Kokang strength to the party (group 8)'],was=['New'])
n('N3','Mong Ko',42,4,35,['N1','N1b'],tag='lever',hist=1,fx=['Needs both: base area objective +1'],was=['New'])
n('N4','The Wa Hills',43.5,4,50,['N1b'],f='1970.06.01',tag='lever',hist=1,fx=['Wa levies'],was=['New'])
n('N5','Tax the Caravans',41.5,5,35,['N2|N3'],ex=['N5b'],tag='choice',hist=1,fx=['Opium levy decisions; KMT and SIA opinion down'],was=['BCP_60s_Loosen_Restrictions_on_the_Opium_Trade'])
n('N5b','Ban the Poppy',43,5,35,['N3|N4'],ex=['N5'],tag='choice',alt=1,fx=['Clinics objective, levy smaller'],was=['BCP_60s_Establish_the_Anti_Narcotics_Desk'])
n('N7','Panghsang',42,6,50,['N3','N4','N5|N5b'],f='1973.01.01',tag='lever',hist=1,fx=['The headquarters moves to the Wa hills'],was=['New'])
n('N6','The Chinese Volunteers',40.5,5,35,['N2'],tag='lever',hist=1,fx=['Red Guards from Yunnan join, Lin Mingxian among them: recruits +40, PRC opinion up'],was=['New'])
n('N8','The Yoma Falls',41,7,35,['N7'],ex=['N9'],f='1975.03.15',tag='choice',hist=1,fx=['Thakin Zin and Thakin Chit killed; Ba Thein Tin leads from Panghsang'],was=['New'])
n('N9','Hold the Pegu Yoma',43,7,50,['N7'],ex=['N8'],tag='choice',alt=1,fx=['Needs the Pegu Yoma objective: the old base survives'],was=['New'])

# ---------- ABROAD ----------
n('X0','Comrades Abroad',48,0,35,tag='unlock',hist=1,fx=['Opens the split choice'],was=['New'])
n('X1a','Choose Beijing',47,1,35,['X0'],ex=['X1b'],f='1964.01.01',tag='choice',hist=1,fx=['The Sino-Soviet split: PRC aid, SOV opinion down; opens the Northeast Command'],was=['BCP_60s_Endorse_Anti_Soviet_Aggression'],lk=[['Reads','PRC_SOV_Aid_Moderates_in_the_White_Flag_Faction']])
n('X1b','Stay with Moscow',49,1,35,['X0'],ex=['X1a'],tag='choice',alt=1,fx=['Soviet line: talks easier, no Northeast Command'],was=['New'])
n('X2','Hanoi\'s Road',46.5,2,35,['X0'],tag='lever',hist=1,fx=['Viet Minh advisers: raid action stronger'],was=['New'])
n('X3','The Thai Comrades',48,2,35,['X1a|X1b'],f='1965.08.07',tag='lever',hist=1,fx=['The CPT takes up arms: TTM opinion; border couriers'],was=['New'],lk=[['Reads','TTM_Capture_Stray_Burmese_Weapons_Caches']])
n('X4','Malayan Couriers',49.5,2,35,['X1a|X1b'],tag='lever',hist=1,fx=['MLA opinion'],was=['BCP_60s_Aid_Malaysian_Communists'],lk=[['Answers','MLA_Establish_New_White_Flag_Faction_Cells']])
n('X5','The Naxalite Example',47,3,35,['X2','X3'],tag='lever',alt=1,fx=['Answers India: border with Manipur and Nagaland'],was=['New'],lk=[['Answers','IND_60s_Export_The_Revolution']])
n('X6','Asian Proletarian Solidarity',49,3,35,['X3','X4'],tag='lever',hist=1,fx=['Needs both: KMP, LAO, MLA, TTM opinion'],was=['BCP_60s_Promote_Asian_Proletarian_Solidarity','BCP_60s_Support_the_Khmer_Rouge'])

# ---------- THE PEOPLE'S REPUBLIC (off-history: BRM gone or Land to the Tillers) ----------
n('V0','Found the Democratic Republic',55,0,35,tag='unlock',alt=1,fx=['Available when BRM no longer exists; bypassed on BUR_COM_electoral_win or ending 4; BCP.11'],was=['BCP_60s_Found_the_Democratic_Republic_of_Burma'])
n('V1a','Join the Beijing Pact',53.5,1,35,['V0'],ex=['V1b'],tag='choice',alt=1,fx=['BCP.12: PRC sphere'],was=['BCP_60s_Join_the_Beijing_Pact'])
n('V1b','Self-Reliance',55,1,35,['V0'],ex=['V1a'],tag='choice',alt=1,fx=['Neutral like U Nu, communist at home'],was=['New'])
n('V1c','Secure Our Hold on Power',56.5,1,35,['V0'],tag='lever',alt=1,fx=['Stability'],was=['BCP_60s_Secure_our_Hold_on_Power'])
n('V2','Absorb the Red Flags',53,2,35,['V1a|V1b'],tag='lever',alt=1,fx=['CPB annexed'],was=['BCP_60s_Incorporate_the_Red_Flag_Faction'])
n('V3','Try Ne Win',54.5,2,35,['V1c'],ex=['V3b'],tag='choice',alt=1,fx=['Army purged'],was=['BCP_60s_Execute_Ne_Win'])
n('V3b','Exile Ne Win',56,2,35,['V1c'],ex=['V3'],tag='choice',alt=1,fx=['The officers kept, watched'],was=['New'])
n('V4','Minority Autonomy',57.5,2,35,['V1c'],tag='lever',alt=1,fx=['Karen and Mon regions'],was=['BCP_60s_Ensure_Minority_Protection','BCP_60s_Grant_Regional_Autonomy_to_Karan'])
n('V5','The Burmese Leap',54,3,50,['V2','V1a|V1b'],tag='lever',alt=1,fx=['BCP.13: factories and famine risk'],was=['BCP_60s_Launch_the_Burmese_Great_Leap_Forward','BCP_60s_Request_Chinese_Industrial_Aid'])
n('V6','Land to the Communes',56,3,50,['V3|V3b','V4'],tag='lever',alt=1,fx=['Collective farms'],was=['BCP_60s_Combine_Family_Farms','BCP_60s_Launch_Collectivization_Efforts'])
n('V7','Industrial Rehabilitation',55,4,50,['V5','V6'],tag='lever',alt=1,fx=['Needs both: civilian factories, Mandalay arms complex'],was=['BCP_60s_Commence_Industrial_Rehabilitation','BCP_60s_Establish_the_Mandalay_Arms_Complex'])
n('V8','A Sino-Burmese Pact',57,4,35,['V1a','V6'],tag='lever',alt=1,fx=['Defensive pact with PRC'],was=['BCP_60s_Propose_a_Sino_Burmese_Mutual_Defense_Pact'])

START, END = '1960.1.1', '1975.6.1'
ORDER = ('R0 D0 X0 D1 D2 D3 R1a R1b X2 D5 D6 D9 R2 R3b R3 R4a X1a R5 R6 X3 X4 X6 C0 C1a C1c C2 N0 C2c N1 N1b N2 N6 '
         'N3 C3 C5 C5b D8 N4 C6b N5 N7 N8').split()
META = dict(
    out='bcp60_tree_draft.html', title='Burmese Communist Party 1960s Draft',
    hero_h='The White Flag party 1960 to 1975: the peace parley, the Cultural Revolution, the Northeast Command',
    hero_p='BCP_60s has 122 focuses at 35 days, none weighted, and a People\'s Republic half that most players never see. The draft keeps the party a struggle side: the clicked tree is the line (the coup, the 1963 peace parley), the Cultural Revolution in the Yoma up to Than Tun\'s death, the fronts, the Northeast Command from Yunnan and comrades abroad. A war of liberation and the People\'s Republic stay off-history. Army and liberated areas are objective plans, as in the 1950s draft.',
    window='Burmese Communist Party · National Focus', sub='Thakin Than Tun, then Thakin Zin · January 1960 to 1975 · draft 1',
    nav=[['Plans', 0], ['The Line', 22], ['Cultural Revolution', 27], ['The Fronts', 33], ['Northeast', 40], ['Abroad', 46], ['People\'s Republic', 52]],
    histx=22, first='R0', end_label='The Yoma falls',
    timeline_h='Timeline check: the historical path against the dates',
    links_p='These trees and events touch the 1960s party; the answering focus is in the last column.',
    moved_h='Left for later content', moved_p='The 1976 alliance with the KIA, the 1989 Wa and Kokang mutiny and the party\'s collapse fall after this tree.',
    note='From a static parse of <code>development-branch</code> and <code>_tools/focus_rework/sea/hooks.md</code>, 7 Dec 2026. Group 1 is the BCP (and CPB) in BUR_set_idx_from_tag. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['The party (clicked)', 22, 31], ['The fronts: the Burma struggle (clicked)', 33, 38.5], ['Northeast and abroad (clicked)', 40, 50], ['After victory (off-history)', 52.5, 58]],
    branches=[['The People\'s Army', 0, 9, 1], ['The Liberated Areas', 11, 20, 1], ['The Line', 22.5, 25.5], ['The Cultural Revolution', 27.5, 30.5], ['The Fronts', 33.5, 38], ['The Northeast Command', 40.5, 43.5], ['Abroad', 46.5, 49.5], ['The People\'s Republic', 53, 57.5]],
    cols=59, foreign=[[46, 50]], inlay=[4.2, 21], rows=13)
