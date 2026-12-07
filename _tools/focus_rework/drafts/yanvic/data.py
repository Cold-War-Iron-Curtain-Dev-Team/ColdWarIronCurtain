# YANSA victory draft (YAN, tree YANSA_50s_Victory, file YAN_50s_Victory.txt): loaded by YAN_Victory_In_Yunnan
# (KMT_Burma_50s.txt:966, or KMT_BURMA.2 option a2 after the border war from state 788 into 1326). Off-history throughout.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# hist=1 marks the default path (the AI's likely run), not history: nothing in this tree happened.
# Existing pieces kept: opium_economy_dynamic_modifier and famine_dynamic_modifier (KMT_dynamic_modifiers.txt);
# the Burma struggle still counts YAN as group 11 while it holds Shan states.

# ---------- THE LOST ARMY NO MORE (objectives) ----------
n('A0','The Lost Army No More',4.5,0,0,tag=O,obj=[['Victory in Yunnan',1,1]],fx=['Always bypassed; the army that holds Yunnan'],was=['YAN_The_Lost_Army_No_More (YANSAm.0, undefined)'])
n('AR','Recruits',0.5,1,0,['A0'],tag=O,obj=[['Divisions',8,16]],fx=['Manpower'],was=['YAN_Rally_Former_Republican_Troops'])
n('AW','Arms',2.5,1,0,['A0'],tag=O,obj=[['Infantry equipment in stock',2000,6000]],fx=['Infantry weapons bonus'],was=['YAN_Seize_PLA_Weapon_Caches'])
n('AA','Air',4.5,1,0,['A0'],tag=O,obj=[['Airfields in Yunnan',0,2]],fx=['Air supply'],was=['YAN_Establish_an_Air_Prescense'])
n('AO','Officers',6.5,1,0,['A0'],tag=O,obj=[['Generals with a trait',1,4]],fx=['Command power'],was=['YAN_Integrate_the_Chain_of_Command'])
n('AF','The Salween Forts',8.5,1,0,['A0'],tag=O,obj=[['Forts on the PRC border',0,6]],fx=['Defence on the border states'],was=['YAN_Prepare_Defensive_Measures'])
n('AR1','Former Republican Troops',0,2,0,['AR'],tag=O,obj=[['Prisoners freed (decision)',0,2]],fx=['Veteran units'],was=['YAN_Rally_Former_Republican_Troops'])
n('AR2','Tribal Militias',1,2,0,['AR'],tag=O,obj=[['Lahu, Wa or Akha units',0,2]],fx=['Mountain attack'],was=['YAN_Profesionalize_Tribal_Militia_Fighters'])
n('AW1','PLA Caches',2,2,0,['AW'],tag=O,obj=[['Equipment captured',200,1000]],fx=['Infantry weapons'],was=['YAN_Seize_PLA_Weapon_Caches'])
n('AW2','Arms from Taipei',3,2,0,['AW'],tag=O,obj=[['Equipment from CHI',0,1500]],fx=['Support weapons'],was=['New'],lk=[['Reads','CHI_supply_yansa']])
n('AA1','CAT Pilots',4,2,0,['AA'],tag=O,obj=[['Transport planes',0,10]],fx=['Air supply'],was=['YAN_Seek_American_Aircraft_Acquisition (YANSAm.1, undefined)'])
n('AA2','Chennault\'s Planes',5,2,0,['AA'],tag=O,obj=[['Fighters',0,20]],fx=['Air superiority'],was=['YAN_Purchase_Planes_from_Claire_Chennault (YANSAc.16, undefined)'])
n('AO1','The Chain of Command',6,2,0,['AO'],tag=O,obj=[['Army chief appointed (focus)',0,1]],fx=['Organisation'],was=['YAN_Integrate_the_Chain_of_Command'])
n('AO2','The Ninth Corps',7,2,0,['AO'],tag=O,obj=[['Ninth Corps reorganised (focus)',0,1]],fx=['Experience'],was=['YAN_Reorganize_the_Nineth_Corps'])
n('AF1','Bunkers at Tengchong',8,2,0,['AF'],tag=O,obj=[['Forts in state 1326',0,3]],fx=['Defence'],was=['New'])
n('AF2','The Burma Road',9,2,0,['AF'],tag=O,obj=[['Infrastructure on the Burma Road',0,2]],fx=['Supply'],was=['New'])
n('AZ','An Army Again',4.5,3,0,['AR1','AR2','AW1','AW2','AA1','AA2','AO1','AO2','AF1','AF2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['The PLA counteroffensive event weakens; Project National Glory possible'],was=['New'])
# ---------- THE OPIUM ECONOMY (objectives) ----------
n('O0','The Opium Economy',15.5,0,0,tag=O,obj=[['Victory in Yunnan',1,1]],fx=['Always bypassed; replaces flat money with opium_economy_dynamic_modifier tiers'],was=['YAN_The_Opium_Economy (YANSA_OPIUM.0, undefined)'])
n('OF','Poppy Fields',11.5,1,0,['O0'],tag=O,obj=[['Hill states held',1,4]],fx=['Modifier tier'],was=['YAN_Begin_Mass_Opium_Production'])
n('OR','Routes',13.5,1,0,['O0'],tag=O,obj=[['Trade routes open (decision)',0,3]],fx=['Political power'],was=['YAN_Establish_Drug_Trafficking_Routes'])
n('OT','The Thai Market',15.5,1,0,['O0'],tag=O,obj=[['SIA opinion',0,50]],fx=['Political power'],was=['YAN_Request_to_Purchase_Port_Access_from_Thailand'])
n('OL','The Laos Route',17.5,1,0,['O0'],tag=O,obj=[['LOS opinion',0,50]],fx=['Supply'],was=['YAN_Increase_Ties_with_Laos'])
n('OP','The Price',19.5,1,0,['O0'],tag=O,obj=[['USA opinion kept above',-50,0]],fx=['Stability'],was=['New'])
n('OF1','Yunnan Poppies',11,2,0,['OF'],tag=O,obj=[['State 1326 held',0,1]],fx=['Modifier tier'],was=['YAN_Expand_Opium_Production_in_Yunnan'])
n('OF2','Shan Poppies',12,2,0,['OF'],tag=O,obj=[['Shan states held',0,2]],fx=['Modifier tier'],was=['YAN_Expand_Burmese_Opium_Production'])
n('OR1','Mule Caravans',13,2,0,['OR'],tag=O,obj=[['Caravan decisions',0,3]],fx=['Supply'],was=['New'])
n('OR2','Hong Kong Buyers',14,2,0,['OR'],tag=O,obj=[['Trade with HKG',0,1]],fx=['Political power'],was=['YAN_Contact_Afghani_Dealers'])
n('OT1','Phao\'s Police',15,2,0,['OT'],tag=O,obj=[['SIA airdrop focus done',0,1]],fx=['Equipment'],was=['New'],lk=[['Reads','SIA_Airdrop_Supplies_to_YANSA']])
n('OT2','Chiang Mai Banks',16,2,0,['OT'],tag=O,obj=[['SIA opinion',25,75]],fx=['Political power'],was=['New'])
n('OL1','Pathet Lao Front',17,2,0,['OL'],tag=O,obj=[['Aid against the Pathet Lao (focus)',0,1]],fx=['Opinion'],was=['YAN_Send_Aid_Against_the_Pathet_Lao'])
n('OL2','Luang Prabang Airstrip',18,2,0,['OL'],tag=O,obj=[['LOS military access',0,1]],fx=['Air supply'],was=['New'])
n('OP1','Opium Den Closures',19,2,0,['OP'],tag=O,obj=[['Stability',40,60]],fx=['Stability'],was=['New'])
n('OP2','American Patience',20,2,0,['OP'],tag=O,obj=[['USA opinion',0,50]],fx=['Opinion'],was=['YAN_Plead_for_More_CIA_Funding (YANSA_OPIUM.6, undefined)'])
n('OZ','A Narco-State or Not',15.5,3,0,['OF1','OF2','OR1','OR2','OT1','OT2','OL1','OL2','OP1','OP2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['Raises the opium modifier tier; read by the drought fork'],was=['YAN_Accept_CIA_Drug_Trafficking_Aid'])

# ---------- THE PROVISIONAL REPUBLIC ----------
n('V0','Victory in Yunnan',24,0,35,tag='unlock',hist=1,fx=['YANSAb.0 (to write): Kunming falls or not; PRC, CHI, USA, BRM answer'],was=['YAN_50s_Victory_in_Yunnan (YANSAb.0, undefined)'],lk=[['Sends','event to PRC, CHI, USA, BRM (new)']])
n('V1a','Restore Order to Yunnan',23,1,35,['V0'],tag='lever',hist=1,fx=['Resistance suppression in 1326'],was=['YAN_Restore_Order_to_Yunnan'])
n('V1b','Prepare Defensive Measures',25,1,35,['V0'],tag='lever',hist=1,fx=['Forts objective opens'],was=['YAN_Prepare_Defensive_Measures'])
n('V2','Declare the Provisional Republic',24,2,50,['V1a','V1b'],tag='initiative',hist=1,fx=['Needs both: YANSAb.1; CHI chooses to recognise or subordinate it'],was=['YAN_Declare_the_Provisional_Republic_of_Yunnan'],lk=[['Sends','event to CHI (new)']])
n('V3a','Arm Loyal Yunnan Farmers',22.5,3,35,['V2'],tag='lever',hist=1,fx=['Recruits objective'],was=['YAN_Arm_Loyal_Yunnan_Farmers'])
n('V3','The Manpower Issue',24,3,35,['V2'],tag='lever',hist=1,fx=['YANSAb.2 (to write)'],was=['YAN_The_Manpower_Issue'])
n('V3b','Arm Pro-KMT Burmese Workers',25.5,3,35,['V2'],tag='lever',alt=1,fx=['Group 11 strength in Burma +40'],was=['YAN_Arm_Pro_Kuomintang_Burmese_Workers'])
n('V4a','Purge the Beijing Loyalists',23,4,35,['V3a','V3'],tag='lever',hist=1,fx=['Stability down, resistance down'],was=['YAN_Launch_a_Purge_of_Beijing_Loyalists'])
n('V4b','Burmese in the Party',25,4,35,['V3','V3b'],tag='lever',alt=1,fx=['Burmese wing'],was=['YAN_Increase_Burmese_Participation_in_the_Party'])
n('V2b','The Kunming Arsenal',25.5,2,35,['V1b'],tag='lever',alt=1,fx=['If Kunming is held: arms objective +500'],was=['New'])
n('EVP','The PLA Returns',24,5,0,tag='event',kind='event',fx=['Proposal: after the Korean armistice (27 Jul 1953) the PRC attacks; strength read from AZ and the Salween forts'],was=['New'])
n('V5','Hold the Salween Line',24,6,50,['V4a|V4b','V1b'],ex=['V6'],f='1953.08.15',tag='lever',hist=1,fx=['Defence bonus for a year'],was=['YAN_Increase_Military_Deployment_in_Yunnan (empty reward)'])

n('V6','Into the Hills Again',25.5,6,35,['V4a|V4b'],ex=['V5'],tag='choice',alt=1,fx=['The PLA wins: back to the Shan states; KMT_Burma_50s reloads (proposal)'],was=['New'])
# ---------- LI MI'S REPUBLIC ----------
n('L0','Li Mi\'s Republic',29,0,35,['V2'],tag='unlock',hist=1,fx=['YANSAb.7 (to write): Li Mi governor and commander'],was=['YAN_Li_Mi_Republic'])
n('L0b','The Yunnan Assembly',30.5,0,35,['V2'],tag='lever',hist=1,fx=['Local gentry seated: stability up'],was=['New'])
n('L1a','A Province of the Republic of China',28,1,35,['L0'],ex=['L1b'],tag='choice',hist=1,fx=['Taipei appoints; CHI aid, autonomy lower'],was=['New'],lk=[['Sends','event to CHI (new)']])
n('L1b','The Burmese Wing of the Kuomintang',30,1,35,['L0'],ex=['L1a'],tag='choice',alt=1,fx=['Li Mi\'s own party: aid shrinks, stability up'],was=['YAN_Announce_the_Burmese_Wing_of_the_Kuomintang'])
n('L2','Sun Du Heads the Army',28,2,35,['L1a|L1b'],tag='lever',hist=1,fx=['Officers objective; the drought fork reads it'],was=['YAN_Appoint_Sun_Du_Head_of_the_Army'])
n('L2b','Anti-Communist Propaganda',30,2,35,['L1a|L1b'],tag='lever',hist=1,fx=['Resistance down'],was=['YAN_Produce_Anti_Communist_Propaganda','YAN_Denounce_Atheism'])
n('L3','Purge the Leftists',28,3,35,['L2','L2b'],tag='lever',hist=1,fx=['Needs both: stability up, manpower down'],was=['YAN_Purge_Leftists_within_the_KMT'])
n('L3b','Denounce the Beijing Government',30,3,35,['L2b'],tag='lever',hist=1,fx=['War support'],was=['YAN_Denounce_the_Beijing_Government'])
n('L4','Project National Glory',29,4,50,['L3','L3b'],f='1961.06.01',tag='initiative',hist=1,fx=['Taipei\'s 1961-65 plan to retake the mainland: event to CHI (new); needs AZ'],was=['YAN_Begin_Operations_for_Project_National_Glory'],lk=[['Sends','event to CHI (new)']])

n('L4b','A Mainland Base',30.5,4,35,['L3b'],tag='lever',alt=1,fx=['Taipei\'s raids staged from Yunnan: CHI opinion up'],was=['New'])
# ---------- THE DROUGHT ----------
n('EVD','The Yunnan Drought',34.5,0,0,tag='event',kind='event',fx=['Event, not a focus: famine_dynamic_modifier; fires 1959-60 alongside the Great Leap famine across the border'],was=['YAN_The_Yunnan_Drought (YANSAb.31, YANSAc.0, undefined)'])
n('F1','Launch a Rationing Program',34.5,1,35,tag='lever',hist=1,fx=['Available with the famine modifier; YANSAb.32'],f='1959.06.01',was=['YAN_Launch_a_Rationing_Program'])
n('F2a','Conduct a Census',33,2,35,['F1'],tag='lever',hist=1,fx=['YANSAb.33: rationing exact'],was=['YAN_Conduct_a_Census_in_Yunnan'])
n('F2b','Import Rice from Burma',34.5,2,35,['F1'],tag='initiative',hist=1,fx=['Event to BRM (new): buy or seize'],was=['YAN_Import_Rice_from_Burma'],lk=[['Sends','event to BRM (new)']])
n('F2c','Request Western Relief',36,2,35,['F1'],tag='initiative',alt=1,fx=['YANSAb.34 to USA, ENG, FRA'],was=['YAN_Request_Western_Relief_Funds'],lk=[['Sends','YANSAb.34 (USA, ENG, FRA)']])
n('F3a','Expand Rationing',33.5,3,35,['F2a','F2b'],tag='lever',hist=1,fx=['Needs both: famine modifier weaker'],was=['YAN_Expand_Rationing_Efforts'])
n('F3b','American Corn',35.5,3,35,['F2c','F2b'],tag='lever',alt=1,fx=['YANSAb.37'],was=['YAN_Request_American_Corn'])
n('F4','Declare an End to the Famine',34.5,4,50,['F3a|F3b'],tag='lever',hist=1,fx=['Removes famine_dynamic_modifier'],was=['YAN_Declare_an_End_to_the_Famine','reduce_famine_modifier (stub)'])

n('F4b','Grain from Taiwan',36,4,35,['F3a|F3b'],tag='initiative',alt=1,fx=['Event to CHI (new)'],was=['New'],lk=[['Sends','event to CHI (new)']])
# ---------- THE GENERALS (the drought splits the army) ----------
n('G0a','Sun Du\'s Coup',38,0,50,['F1','L2'],ex=['G0b'],tag='choice',alt=1,fx=['YANSAc.1: Li Mi pushed aside'],was=['YAN_Sun_Du_Coup'])
n('G0b','Arrest Sun Du',40,0,50,['F1','L2'],ex=['G0a'],tag='choice',hist=1,fx=['YANSAc.10'],was=['YAN_Arrest_Sun_Du'])
n('G1a','Exile Li Mi to Taipei',37.5,1,35,['G0a'],tag='lever',alt=1,fx=['YANSAc.2, CHI event YANSAc.3'],was=['YAN_Exile_Li_Mi_to_Taipei'],lk=[['Sends','YANSAc.3 (CHI)']])
n('G1b','A New Kuomintang',38.5,1,35,['G0a'],tag='lever',alt=1,fx=['Party reform'],was=['YAN_A_New_Kuomintang'])
n('G1c','Execute the Traitors',39.5,1,35,['G0b'],tag='lever',hist=1,fx=['YANSAc.13; CHI event YANSAc.14'],was=['YAN_Execute_Sun_Du_and_Other_Traitors'],lk=[['Sends','YANSAc.14 (CHI)']])
n('G1d','Li Wenhuan Commands',40.5,1,35,['G0b'],tag='lever',hist=1,fx=['YANSAc.11: the Third Army\'s commander'],was=['YAN_Appoint_Li_Wenhuan_Head_of_the_Armed_Forces'])
n('G2a','A Legislative Yuan',37.5,2,35,['G1a','G1b'],tag='lever',alt=1,fx=['YANSAc.4'],was=['YAN_Establish_a_Legislative_Branch'])
n('G2b','Denounce Chiang Kai-shek',38.5,3,35,['G2a'],tag='lever',alt=1,fx=['YANSAc.6-8, CHI event YANSAc.7: independence'],was=['YAN_Denounce_Chiang_Kai_Shek','YAN_Follow_Sun_Yet_Sens_Lead','YAN_Appoint_Li_Kuo_hui_as_Head_of_the_Armed_Forces'],lk=[['Sends','YANSAc.7 (CHI)']])
n('G2c','Reorganise the Ninth Corps',40,2,35,['G1c','G1d'],tag='lever',hist=1,fx=['Needs both: YANSAc.12'],was=['YAN_Reorganize_the_Nineth_Corps'])
n('G3','Santikhiri',40,3,35,['G2c'],tag='lever',hist=1,fx=['Mae Salong: the Thai border base; resistance down'],was=['YAN_Choke_Out_the_Santikhiri_Resistance','YAN_Invade_Santikhiri'])

# ---------- BURMA ----------
n('B0','The Invasion of Burma',45,0,50,['V5','L3b'],tag='unlock',alt=1,fx=['YANSAb.13-15: war with BRM (BUR_war_kmt)'],was=['YAN_The_Invasion_of_Burma'])
n('B0b','Maps from the Sawbwas',46.5,0,35,['V5'],tag='lever',alt=1,fx=['Shan friendliness +10 (group 5); attack bonus in Shan states'],was=['New'])
n('B1a','A Deal with the Shan, Karen and Rohingya',44,1,35,['B0'],ex=['B1b'],tag='choice',alt=1,fx=['Front levels with groups 2, 5, 7'],was=['YAN_Propose_a_Deal_with_the_Shan_Rohingya_and_Karen'])
n('B1b','Go It Alone',46,1,35,['B0'],ex=['B1a'],tag='choice',alt=1,fx=['YANSAb.16-18'],was=['YAN_Go_it_Alone'])
n('B2a','Operation Sugarcane',44,2,35,['B1a|B1b'],tag='lever',alt=1,fx=['Attack bonus in Shan states'],was=['YAN_Operation_Sugarcane'])
n('B2b','Crush Bamar Resistance',46,2,35,['B1b'],tag='lever',alt=1,fx=['Resistance down, Burman friendliness down'],was=['YAN_Crush_Bamar_Resistance'])
n('B3','Victory in Burma',45,3,50,['B2a','B2b|B1a'],tag='lever',alt=1,fx=['Orphaned No More taken if not already'],was=['YAN_Victory_in_Burma'])
n('B4','Hold the Shan States',47,3,35,['B2b'],tag='lever',alt=1,fx=['Group 11 states kept'],was=['New'])

# ---------- THE NEIGHBOURS ----------
n('X0','Dealing with the Neighbours',50,0,35,['V2'],tag='unlock',hist=1,fx=['Opens foreign policy'],was=['YAN_Dealing_with_the_Neighbors'])
n('X1a','Ties with Laos',49,1,35,['X0'],tag='initiative',hist=1,fx=['Event to LOS'],was=['YAN_Increase_Ties_with_Laos'],lk=[['Sends','event to LOS (new)']])
n('X1b','Meet American Diplomats',50.5,1,35,['X0'],tag='initiative',hist=1,fx=['Event to USA (new)'],was=['YAN_Meet_American_Diplomats'],lk=[['Sends','event to USA (new)']])
n('X1c','Relations with Bangkok',52,1,35,['X0'],tag='initiative',hist=1,fx=['Event to SIA (new)'],was=['YAN_Increase_Relations_with_Bangkok'],lk=[['Answers','SIA_Intensify_YANSA_Support']])
n('X2a','Aid Against the Pathet Lao',49.5,2,35,['X1a','X1b'],tag='initiative',hist=1,fx=['YANSAb.6 to LOS'],was=['YAN_Send_Aid_Against_the_Pathet_Lao'],lk=[['Sends','YANSAb.6 (LOS)']])
n('X2b','Port Access from Thailand',51.5,2,35,['X1b','X1c'],tag='initiative',hist=1,fx=['YANSAb.3 to SIA'],was=['YAN_Request_to_Purchase_Port_Access_from_Thailand'],lk=[['Sends','YANSAb.3 (SIA)']])
n('X3','Embassies',50.5,3,35,['X2a|X2b'],tag='lever',hist=1,fx=['Opinion with LOS, SIA, CHI'],was=['YAN_Establish_Local_Embassies'])
n('X3b','The CIA\'s Planes',52,3,35,['X2b'],tag='initiative',alt=1,fx=['Event to USA (new): air objective'],was=['YAN_Request_Planes_from_the_CIA (YANSA_OPIUM.3, undefined)'],lk=[['Sends','event to USA (new)']])

START, END = '1951.8.1', '1962.1.1'
ORDER = ('V0 V1a V1b V2 X0 L0 V3a V3 X1a X1b X1c L1a V4a L2 L2b X2a X2b V5 L3 L3b X3 F1 F2a F2b G0b F3a G1c G1d '
         'F4 G2c G3 L4').split()
META = dict(
    out='yanvic_tree_draft.html', title='YANSA Victory Draft',
    hero_h='If the 1951 raid had held: a KMT Yunnan between Beijing, Taipei and Rangoon',
    hero_p='YAN_50s_Victory has 69 focuses with no localisation, and 59 of its events do not exist. The draft keeps its story (the Provisional Republic, Li Mi\'s republic, the drought, Sun Du against the loyalists, the invasion of Burma, the neighbours) in fewer, wider branches, and turns the army and the opium trade into objective plans. All of it is off-history; the default path is the AI\'s likely run.',
    window='Provisional Republic of Yunnan · National Focus', sub='Li Mi · 1951 to 1962 · draft 1 (off-history)',
    nav=[['Plans', 0], ['The Republic', 22], ['Li Mi', 27], ['The Drought', 32], ['The Generals', 37], ['Burma', 43], ['Neighbours', 48]],
    histx=22, first='V0', end_label='Tree end',
    timeline_h='Timeline check: the default path (off-history) against the floors',
    links_p='The victory tree inherits YANSA\'s partners. Events it sends today are named; most do not exist yet.',
    moved_h='Left out', moved_p='The Korean War and Indochina columns, and the Afghan dealers, are cut: they had no partner and no date.',
    note='From a static parse of <code>development-branch</code>, 7 Dec 2026. Everything here is off-history. The PLA counteroffensive event is a proposal. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['The state (clicked)', 22, 31], ['The crisis (clicked)', 32.5, 41], ['Burma and the neighbours (clicked)', 43, 53]],
    branches=[['The Lost Army No More', 0, 9, 1], ['The Opium Economy', 11, 20, 1], ['The Provisional Republic', 22.5, 25.5], ['Li Mi\'s Republic', 28, 31], ['The Drought', 33, 36], ['The Generals', 37.5, 40.5], ['Burma', 44, 47], ['The Neighbours', 49, 52]],
    cols=54, foreign=[[48.5, 53]], inlay=[4.2, 21], rows=7)
