# Burmese Communist Party draft (BCP, tree BCP_50s): Thakin Than Tun's White Flag party from the 1949 bookmark
# to the BCP_60s swap (CWIC_focus_tree_transitions, 1 Jan 1960).
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# Struggle: BCP is BUR group 1. Its levers already exist: BUR_bcp_action_recruit, _front, _agitate, _raid, _aid
# (struggle GUI) and the BUR_front_group_N decisions; BCP_Seize_Rangoon ends the struggle (Land to the Tillers).

# ---------- THE PEOPLE'S ARMY (objectives) ----------
n('A0','The People\'s Army',4.5,0,0,tag=O,obj=[['Party underground (since Mar 1948)',1,1]],fx=['Always bypassed; the army the party can field, measured on the struggle meters'],was=['BCP_50s_Burmese_Peoples_Liberation_Army (empty header) and its three columns'])
n('AR','Recruits',0.5,1,0,['A0'],tag=O,obj=[['BUR strength of group 1',300,600]],fx=['Manpower; a recruit action cooldown shortened'],was=['BCP_50s_Introduce_Local_Conscription'])
n('AW','Arms',2.5,1,0,['A0'],tag=O,obj=[['Infantry equipment in stock',800,3000]],fx=['Support weapons bonus'],was=['BCP_50s_Unearth_Japanese_Weapon_Caches','BCP_50s_Smuggle_Support_Weapons'])
n('AB','Base Areas',4.5,1,0,['A0'],tag=O,obj=[['States controlled in the Pegu Yoma and the delta',1,3]],fx=['Supply in jungle and hills'],was=['BCP_50s_Fortify_Payay'])
n('AF','The Fronts',6.5,1,0,['A0'],tag=O,obj=[['Groups at front level 50 or more',0,3]],fx=['Front recruit action cheaper'],was=['BCP_50s_Introduce_Extensive_Military_Coordination'])
n('AC','The Cells',8.5,1,0,['A0'],tag=O,obj=[['BUR escalation meter',50,300]],fx=['Agitate and raid actions stronger'],was=['BCP_50s_Construct_the_Burmese_Partisan_Web'])
n('AR1','Peasant Volunteers',0,2,0,['AR'],tag=O,obj=[['Divisions',3,6]],fx=['Recruit action +10 strength'],was=['BCP_50s_Introduce_Local_Conscription'])
n('AR2','The Students\' Battalion',1,2,0,['AR'],tag=O,obj=[['Above-ground recruits (A3 done)',0,1]],fx=['Officer experience'],was=['BCP_50s_Appeal_to_Students'])
n('AW1','Japanese Caches',2,2,0,['AW'],tag=O,obj=[['Captured equipment',200,800]],fx=['Infantry weapons'],was=['BCP_50s_Unearth_Japanese_Weapon_Caches'])
n('AW2','Smugglers\' Roads',3,2,0,['AW'],tag=O,obj=[['Support equipment in stock',20,100]],fx=['Support weapons'],was=['BCP_50s_Smuggle_Support_Weapons'])
n('AB1','The Pegu Yoma',4,2,0,['AB'],tag=O,obj=[['Forts in the Yoma',0,5]],fx=['Defence in the Yoma'],was=['BCP_50s_Build_Improvised_Entrenchment_Tools'])
n('AB2','The Delta Villages',5,2,0,['AB'],tag=O,obj=[['Delta state controlled',0,1]],fx=['Rice levy objective progress'],was=['BCP_50s_Construct_New_Plots_in_Pyay'])
n('AF1','Karen Liaison Officers',6,2,0,['AF'],tag=O,obj=[['Karen front level',5,50]],fx=['KNUP friendliness up (group 2)'],was=['BCP_50s_Ensure_Karani_Rights_in_the_PLA'])
n('AF2','Mon Liaison Officers',7,2,0,['AF'],tag=O,obj=[['Mon front level',25,50]],fx=['NMSP friendliness up (group 4)'],was=['BCP_50s_Exchange_Tactical_Information'])
n('AC1','Rangoon Cells',8,2,0,['AC'],tag=O,obj=[['Raids carried out (action)',0,4]],fx=['Raid action cheaper'],was=['BCP_50s_Establish_Cells_in_Rangoon'])
n('AC2','Radio and Print',9,2,0,['AC'],tag=O,obj=[['Agitations carried out (action)',0,4]],fx=['Agitate action stronger'],was=['BCP_50s_Steal_Radios_From_the_Government'])
n('AZ','An Army of the People',4.5,3,0,['AR1','AR2','AW1','AW2','AB1','AB2','AF1','AF2','AC1','AC2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['Read by the BCP_60s swap: a strong army opens the 1963 peace talks from strength'],was=['BCP_50s_Embrace_Protracted_Peoples_War'])
# ---------- THE LIBERATED AREAS (objectives) ----------
n('L0','The Liberated Areas',15.5,0,0,tag=O,obj=[['Villages under party administration',1,1]],fx=['Always bypassed; what the party governs where it holds ground'],was=['BCP_50s_Begin_Elementary_Land_Reform'])
n('LL','Land to the Tillers',11.5,1,0,['L0'],tag=O,obj=[['Land redistributed (decision uses)',0,3]],fx=['Communist friendliness up across groups'],was=['BCP_50s_Begin_Elementary_Land_Reform'])
n('LR','The Rice Levy',13.5,1,0,['L0'],tag=O,obj=[['Agriculture in held states',1,3]],fx=['Food; recruits'],was=['BCP_50s_Begin_Peasant_Taxation_Programs'])
n('LC','People\'s Courts',15.5,1,0,['L0'],tag=O,obj=[['Policing level',1,3]],fx=['Stability'],was=['BCP_50s_Establish_Peoples_Courts'])
n('LS','Cadre Schools',17.5,1,0,['L0'],tag=O,obj=[['Education level',1,3]],fx=['Party loyalty; experience'],was=['BCP_50s_Increase_Funding_to_Local_Schools'])
n('LH','Jungle Clinics',19.5,1,0,['L0'],tag=O,obj=[['Healthcare level',1,3]],fx=['Attrition down'],was=['BCP_50s_Construct_Local_Clinics'])
n('LL1','Abolish Rent',11,2,0,['LL'],tag=O,obj=[['Rent abolished (focus)',0,1]],fx=['Group 1 friendliness +5'],was=['BCP_50s_Abolish_Rent'])
n('LL2','Cooperatives, Not Collectives',12,2,0,['LL'],tag=O,obj=[['Cooperatives founded',0,2]],fx=['Agriculture'],was=['BCP_50s_Organize_Worker_Coopratives','BCP_50s_Collectivize_Family_Farms'])
n('LR1','Paddy Committees',13,2,0,['LR'],tag=O,obj=[['Rice in held states',0,2]],fx=['Food'],was=['BCP_50s_Establish_the_Pyay_Collective_Farm'])
n('LR2','Taxing the Traders',14,2,0,['LR'],tag=O,obj=[['Lower tax level',2,4]],fx=['Trade from the delta'],was=['BCP_50s_Begin_Peasant_Taxation_Programs'])
n('LC1','Courts of the Village',15,2,0,['LC'],tag=O,obj=[['Policing level',1,2]],fx=['Order in held areas'],was=['BCP_50s_Establish_Peoples_Courts'])
n('LC2','Against the Landlords',16,2,0,['LC'],tag=O,obj=[['Landlords tried (decision)',0,1]],fx=['Group 1 friendliness up, stability down'],was=['BCP_50s_Execute_Wealthy_Landowners'])
n('LS1','Literacy Teams',17,2,0,['LS'],tag=O,obj=[['Education level',1,2]],fx=['Education gain'],was=['BCP_50s_Increase_Funding_to_Local_Schools'])
n('LS2','The Party School',18,2,0,['LS'],tag=O,obj=[['Beijing returnees (focus)',0,1]],fx=['Leader traits'],was=['BCP_50s_Officially_Endorse_Orthodox_Marxism_Leninism'])
n('LH1','Barefoot Medics',19,2,0,['LH'],tag=O,obj=[['Healthcare level',1,2]],fx=['Attrition'],was=['BCP_50s_Launch_Vaccination_Programs'])
n('LH2','Against Opium',20,2,0,['LH'],tag=O,obj=[['KMT strength below',600,300]],fx=['Shan friendliness up'],was=['BCP_50s_Tackle_Rising_Opium_Use'])
n('LZ','A Red Base',15.5,3,0,['LL1','LL2','LR1','LR2','LC1','LC2','LS1','LS2','LH1','LH2'],tag=O,obj=[['Objectives fulfilled',2,10]],fx=['Read by BCP_60s and by Arms for Democracy\'s choice'],was=['BCP_50s_Emphasize_Communal_Living'])

# ---------- THE PARTY ----------
n('EV0','Underground since 1948',24,0,0,tag='event',kind='event',fx=['Bookmark: the White Flag party in revolt since 28 Mar 1948, the Red Flags apart, Pyay and the Yoma held with the PVO'],was=['history BCP'])
n('P0','Aftermath of the Fracture',24,1,35,tag='unlock',hist=1,fx=['Opens the party, the above-ground front and the fronts'],was=['BCP_50s_Aftermath_of_the_BCP_Fracture'])
n('P1a','Hold Pyay',22.5,2,50,['P0'],ex=['P1b'],tag='choice',alt=1,fx=['Fight for the town: strength -60 or a garrison; escalation +50'],was=['BCP_50s_Fortify_Payay'])
n('P1b','Into the Pegu Yoma',23.5,2,35,['P0'],ex=['P1a'],f='1950.05.19',tag='choice',hist=1,fx=['Pyay falls (19 May 1950): the party withdraws to the hills, strength kept, base area objective opens'],was=['New'])
n('P2','Reinforce Party Loyalty',25.5,2,35,['P0'],tag='lever',hist=1,fx=['Group 1 burmanization unchanged, friendliness -5 with the government; desertions stop'],was=['BCP_50s_Reinforce_Party_Loyalty'])
n('P3a','Condemn the Red Flags',24.5,3,35,['P2'],ex=['P3b'],tag='choice',hist=1,fx=['Thakin Soe\'s Trotskyists denounced'],was=['BCP_50s_Denounce_Red_Flag_Faction_Violence'])
n('P3b','Mend with the Red Flags',25.5,3,35,['P2'],ex=['P3a'],tag='choice',alt=1,fx=['Strength +40, the party\'s line hardens'],was=['BCP_50s_Mend_Relations_With_the_Red_Flag_Faction'])
n('P4','The Future of the Revolution',23.5,4,50,['P1a|P1b','P3a|P3b'],tag='unlock',hist=1,fx=['BCP.3: the line debate; opens the three-way fork'],was=['BCP_50s_The_Future_of_the_Revolution'])
n('P5a','Peace and Unity',22.5,5,50,['P4'],ex=['P5b','P5c'],f='1955.03.01',tag='choice',hist=1,fx=['The party offers talks while keeping its arms: de-escalation +50, the above-ground front grows'],was=['BCP_50s_Attempt_to_Coexist_with_the_U_Nu_Administration'])
n('P5b','Protracted People\'s War',23.5,5,50,['P4'],ex=['P5a','P5c'],tag='choice',alt=1,fx=['Mao\'s line: the People\'s Army objectives pay double, peace talks closed'],was=['BCP_50s_Embrace_Protracted_Peoples_War'])
n('P5c','The War of Liberation',24.5,5,50,['P4'],ex=['P5a','P5b'],tag='choice',alt=1,fx=['Opens the Liberation branch and BCP_Seize_Rangoon; escalation +100'],was=['BCP_50s_Prepare_for_a_War_of_Liberation'])
n('P6','Answer the Secret Speech',25.5,4,35,['P3a|P3b'],f='1956.04.01',tag='choice',hist=1,fx=['Khrushchev\'s parliamentary road read in the Yoma: Moscow-leaning cadres up'],was=['BCP_50s_Begin_Soviet_Oriented_Diplomacy'],lk=[['Reads','SOV 20th Congress content']])
n('P7a','Refuse Arms for Democracy',22.5,6,35,['P5a|P5b|P5c'],ex=['P7b'],f='1958.08.15',tag='choice',hist=1,fx=['The PVO and others surrender; the party stays out: group 1 strength -50, the fronts weaken'],was=['New'],lk=[['Answers','BRM D8 Arms for Democracy']])
n('P7b','Lay Down Arms',23.5,6,50,['P5a'],ex=['P7a'],tag='choice',alt=1,fx=['BUR_resolve_integrate for group 1: the party goes legal and joins the NUF'],was=['New'],lk=[['Answers','BRM D8 Arms for Democracy']])
n('P8','The Yoma Bases',25,6,50,['P6','P5a|P5b|P5c'],tag='lever',hist=1,fx=['Needs the line settled and the Soviet question answered: base area objective progress, strength +30'],was=['BCP_50s_Promote_the_Legacy_of_Anti_Japanese_Resistance'])
n('P9','A Party of Cadres',24,7,50,['P7a','P8'],tag='lever',hist=1,fx=['Read by BCP_60s: the cadre core that the 1967 purges will tear apart'],was=['BCP_50s_Promote_Party_Stability'])
# ---------- ABOVE GROUND (the NUF) ----------
n('U1','Cooperate with the NUF',28,5,35,['P4'],tag='unlock',hist=1,fx=['The front with the BWPP, students and unions; read by BRM\'s 1956 election'],was=['BCP_50s_Cooperate_with_the_National_United_Front'])
n('U2','The Workers and Peasants Party',27.5,6,35,['U1'],tag='lever',hist=1,fx=['Thakin Chit Maung\'s BWPP as the legal arm: NUF popularity up'],was=['BCP_50s_Attempt_to_Co_opt_the_Burmese_Workers_Party'])
n('U3','Students and Unions',29,6,35,['U1'],tag='lever',hist=1,fx=['RUSU and the TUC(B): Rangoon cells objective progress'],was=['BCP_50s_Appeal_to_Students'])
n('U9','The Peace Movement',29.5,5,35,['P4'],tag='lever',hist=1,fx=['The Burma Peace Committee and the World Peace Council: de-escalation +25, NUF popularity up'],was=['New'],lk=[['Reads','World Peace Council content (SOV)']])
n('U4a','A Clean Campaign',27.5,7,35,['U2','U3'],ex=['U4b'],f='1956.02.01',tag='choice',hist=1,fx=['Needs the party and the unions: NUF vote share up in Burma_Elect.2'],was=['BCP_50s_Rehabilitate_Party_Reputation'])
n('U4b','Intimidate the Voters',28.5,7,35,['U2','U3'],ex=['U4a'],f='1956.02.01',tag='choice',alt=1,fx=['NUF wins likelier, Tatmadaw irritated; BRM coup record +1'],was=['BCP_50s_Promote_Voter_Intimidation','BCP_50s_Tamper_with_Booths'])
n('U5','Than Tun\'s Peace Letter',29.5,7,35,['U3'],tag='initiative',hist=1,fx=['Sends BRM an event: talks, refusal or an amnesty offer'],was=['BCP_50s_Denounce_Violent_Outbursts'],lk=[['Sends','event to BRM (new)']])
n('U6','Prop Up U Nu',28.5,8,35,['U4a|U4b','U5'],f='1958.06.01',tag='choice',hist=1,fx=['Needs the vote and the letter: NUF deputies save U Nu on 9 Jun 1958; BRM A10a reads it'],was=['New'],lk=[['Feeds','BRM A10a Govern with the NUF\'s Votes']])
n('U7','Combat Militarist Influence',27.5,9,35,['U6'],tag='lever',alt=1,fx=['Campaign against the caretakers: BRM coup record -1, group 1 escalation +25'],was=['BCP_50s_Combat_Growing_Military_Influence'])
n('U8','The 1960 Election Boycott',29.5,9,35,['U6'],tag='choice',hist=1,fx=['The front\'s vote collapses; the Clean AFPFL wins'],was=['BCP_50s_The_1958_Elections'])
# ---------- PEOPLE'S BURMA (off-history) ----------
n('EVN','The NUF Wins',32,4,0,tag='event',kind='event',fx=['Burma_Elect.2 option b then NUF_1958.0: completes BCP_50s_NUF_Victory'],was=['BCP_50s_NUF_Victory'])
n('N1','Prime Minister Thakin Than Tun',32,5,50,tag='unlock',alt=1,fx=['Coalition government; BUR_ending_land_to_the_tillers path opens'],was=['BCP_50s_Prime_Minister_Thakin_Than_Tun'])
n('N2','A New Constitution',31,6,50,['N1'],tag='choice',alt=1,fx=['Constitutional people\'s democracy'],was=['BCP_50s_Draft_a_New_Constitution'])
n('N3','Merge the Front',33,6,50,['N1'],tag='lever',alt=1,fx=['The NUF parties fold into the BCP'],was=['BCP_50s_Merge_the_National_United_Front'])
n('N4a','Outlaw the Opposition',31,7,50,['N2','N3'],ex=['N4b'],tag='choice',alt=1,fx=['One-party state: stability down, policing step'],was=['BCP_50s_Outlaw_Opposition_Parties','BCP_50s_Silence_Reactionary_Press'])
n('N4b','A Workers\' Democracy',32,7,50,['N2','N3'],ex=['N4a'],tag='choice',alt=1,fx=['Front parties kept'],was=['BCP_50s_Create_a_Workers_Democracy'])
n('N5','Found the Democratic Republic',32.5,8,50,['N4a|N4b','N3'],tag='lever',alt=1,fx=['BCP.6; sphere with Beijing or Moscow by P6 and the foreign stance'],was=['BCP_50s_Found_the_Democratic_Republic_of_Burma'])
n('N6','Peasant Relief',33,7,35,['N3'],tag='lever',alt=1,fx=['Healthcare and services steps'],was=['BCP_50s_Begin_Peasant_Relief_Efforts'])
n('N7','The People\'s Militia',31.5,8,35,['N4a|N4b'],tag='lever',alt=1,fx=['The PVO and the party\'s army fused: army step, Tatmadaw irritated'],was=['BCP_50s_Promote_Leftist_Para_militarism'])

# ---------- THE FRONTS (the struggle) ----------
n('F0','The Democratic Front',40,1,35,tag='unlock',hist=1,fx=['Opens the alliances; each focus raises a group\'s front level (BUR_front_recruit) or friendliness'],was=['New'])
n('FK1','Talks with the KNDO',36,2,35,['F0'],tag='initiative',hist=1,fx=['Event to KAY: alliance or refusal; Karen front +20'],was=['BCP_50s_Re-Establish_Relations_with_the_KNLA'],lk=[['Sends','event to KAY (new)']])
n('FK2a','Karen Independence',35.5,3,35,['FK1'],ex=['FK2b'],tag='choice',alt=1,fx=['Karen friendliness +20; Bamar recruits down'],was=['BCP_50s_Endorse_Karan_Independence'])
n('FK2b','Karen Rights in a People\'s Burma',36.5,3,35,['FK1'],ex=['FK2a'],tag='choice',hist=1,fx=['Karen front +10, friendliness +10'],was=['BCP_50s_Ensure_Karani_Rights_in_the_PLA'])
n('FM1','Talks with the Mon',38,2,35,['F0'],tag='initiative',hist=1,fx=['Event to MNL: Nai Shwe Kyin answers'],was=['BCP_50s_Open_Talks_with_the_MNLA','BCP_50s_Meet_with_Nai_Shwe_Kyin'],lk=[['Sends','event to MNL (new)']])
n('FM2','Bamar-Mon Solidarity',38.5,3,35,['FM1','FK1'],tag='lever',hist=1,fx=['Needs both talks: Mon and Karen friendliness +10'],was=['BCP_50s_Promote_Bamar_Mon_Solidarity'])
n('FP1','The White Band PVO',40,2,35,['F0'],tag='lever',hist=1,fx=['The PVO\'s rebels as allies: strength +40 until they surrender in 1958'],was=['New'])
n('FP2','The Karenni Hills',41.5,2,35,['F0'],tag='initiative',alt=1,fx=['Event to KNN: front +15'],was=['New'],lk=[['Sends','event to KNN (new)']])
n('FS','Bago Supply Line',40.5,3,50,['FP1','FP2|FM1'],tag='lever',hist=1,alt=0,fx=['Needs the PVO and a second ally: raid action stronger'],was=['BCP_50s_Establish_the_Bago_Supply_Line'])
n('FZ','The National Democratic United Front',38,4,50,['FK2a|FK2b','FM2','FS'],f='1959.05.01',tag='lever',hist=1,fx=['Needs the Karen, the Mon and a supply route: the NDUF with the KNUP, NMSP and KNPP; fronts persist into BCP_60s'],was=['BCP_50s_Ensure_Sovereignty_for_Minority_Groups','BCP_50s_Introduce_Extensive_Military_Coordination'])
n('FL1','Attempt to Take Bago',43,6,50,['P5c'],tag='lever',alt=1,fx=['BUR_war_full_civil_war against BRM if strength > 700'],was=['BCP_50s_Attempt_to_Take_Bago'])
n('FL2','Probe the Tatmadaw',44,6,35,['P5c'],tag='lever',alt=1,fx=['Raid action twice; escalation +50'],was=['BCP_50s_Run_Probing_Attacks_on_Burmese_Posions'])
n('FL3','The March on Rangoon',43.5,7,50,['FL1','FL2'],tag='choice',alt=1,fx=['Unlocks BCP_Seize_Rangoon early'],was=['BCP_50s_Start_The_Liberation_War'])
n('FL4','Fight the KMT First',44.5,7,35,['FL2'],tag='choice',alt=1,fx=['Truce offer to BRM against YAN; KMT strength -60'],was=['New'],lk=[['Reads','BUR_kmt_spawned']])

# ---------- FOREIGN ----------
n('W0','Comrades Abroad',51,1,35,tag='unlock',hist=1,fx=['Opens contacts with Beijing, Moscow and the parties of the region'],was=['New'])
n('WB1','Send Cadres to Beijing',48,2,35,['W0'],f='1953.01.01',tag='initiative',hist=1,fx=['Ba Thein Tin and others trained in China: event to PRC; LS2 objective'],was=['BCP_50s_Continue_Beijing_Oriented_Diplomacy'],lk=[['Sends','event to PRC (new)']])
n('WB2','Request PLA Help in the North',47.5,3,50,['WB1'],tag='initiative',alt=1,fx=['PRC event: refuse (historical) or open a northern front; reads BRM_five_principles'],was=['BCP_50s_Request_PLA_Military_Action_in_Northern_Burma','BCP_50s_Call_Chinese_Volunteers_to_the_Conflict'],lk=[['Sends','event to PRC (new)'],['Reads','BRM_five_principles']])
n('WB3','Small Arms from Yunnan',48.5,3,35,['WB1'],tag='lever',hist=1,fx=['BUR_bcp_action_aid cooldown halved'],was=['BCP_50s_Request_Small_Arms_Shipmants','BCP_50s_Secure_Chinese_Support_in_Northern_Burma'])
n('WB4','Beijing Chooses Rangoon',48,4,35,['WB2|WB3'],f='1959.10.01',tag='choice',hist=1,fx=['The border talks with Ne Win: the party learns China will not help; reads BRM_PRC_border_treaty'],was=['BCP_50s_Outreach_to_Bejing'],lk=[['Reads','BRM F5 The Boundary Treaty']])
n('WM1','Moscow\'s Line',50,2,35,['W0'],tag='choice',alt=1,fx=['Soviet advisers asked for; Moscow answers with a refusal or token aid'],was=['BCP_50s_Request_Soviet_Military_Advisors','BCP_50s_Purchase_Mig_15s'],lk=[['Sends','event to SOV (new)'],['Answers','SOV_Integrate_Asia_into_the_Eastern_Bloc']])
n('WM2','Orthodox Marxism-Leninism',50,5,35,['WM1','P6'],tag='lever',alt=1,fx=['Needs Moscow and the Secret Speech answered: the Soviet line in the Yoma'],was=['BCP_50s_Officially_Endorse_Orthodox_Marxism_Leninism'])
n('WR1','The Calcutta Comrades',52,2,35,['W0'],tag='lever',hist=1,fx=['CPI contacts from the 1948 Calcutta line: India content reads it'],was=['New'],lk=[['Feeds','IND_60s_Hold_Discussion_With_Burmese_Groups']])
n('WR2','The Viet Minh\'s Example',53.5,2,35,['W0'],tag='lever',hist=1,fx=['VIN opinion; guerrilla doctrine bonus'],was=['BCP_50s_Begin_Jungle_Training_Exercises'],lk=[['Reads','Indochina_War_Over']])
n('WR3','Malayan Comrades',53,3,35,['WR2'],tag='initiative',alt=1,fx=['MLA event: shared couriers through Thailand'],was=['New'],lk=[['Answers','MLA_Establish_New_White_Flag_Faction_Cells'],['Sends','event to MLA (new)']])
n('WR4','Against the Lost Army',52,3,35,['WR1','WR2'],tag='lever',hist=1,fx=['Needs both: propaganda against the KMT and its American backers; KMT friendliness -10'],was=['BCP_50s_Spread_Anti_Colonialist_Propaganda'])
n('WZ','The Asian Revolution',52,4,50,['WR3|WR4','WB1|WM1'],tag='lever',alt=1,fx=['Read by PRC_SOV_60s Support Communism in Southeast Asia'],was=['New'],lk=[['Feeds','PRC_SOV_Support_Communism_in_Southeast_Asia']])

START, END = '1949.5.23', '1960.1.1'
ORDER = ('P0 F0 P2 P1b W0 P3a FP1 FK1 FM1 WR1 WR2 FK2b FM2 WB1 WB3 WR4 P4 U1 U9 U2 U3 P5a U4a U5 P6 P8 '
         'U6 P7a P9 FS FZ WB4').split()
META = dict(
    out='bcp_tree_draft.html', title='Burmese Communist Party Draft',
    hero_h='The White Flag party 1949 to 1960: a struggle side, not a second Burma',
    hero_p='The BCP is the Burma struggle\'s group 1. Its army and its liberated areas become objective plans read off the struggle meters; the clicked tree is the party line (the retreat to the Yoma, peace or protracted war, the answer to Arms for Democracy), the above-ground front that props up U Nu in 1958, the fronts with the Karen, Mon, PVO and Karenni that become the NDUF, and comrades abroad who mostly say no. A People\'s Burma and a War of Liberation stay off-history.',
    window='Burmese Communist Party · National Focus', sub='Thakin Than Tun · May 1949 to January 1960 · draft 1',
    nav=[['Plans', 0], ['The Party', 22], ['Above ground', 27], ['The Fronts', 35], ['Abroad', 47]],
    histx=22, first='P0', end_label='BCP_60s loads',
    timeline_h='Timeline check: the historical path against the dates',
    links_p='Nothing outside Burma sends the BCP an event today. These trees name the party or its groups; the answering focus is in the last column.',
    moved_h='Left for BCP_60s', moved_p='The 1963 peace talks, the Cultural Revolution in the Yoma, Than Tun\'s assassination and the Northeast Command belong to the 1960s tree.',
    note='From a static parse of <code>development-branch</code> and <code>_tools/focus_rework/sea/hooks.md</code>, 7 Dec 2026. Group 1 is the BCP in BUR_set_idx_from_tag. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['The party (clicked)', 22, 33], ['The fronts: the Burma struggle (clicked)', 35, 44.5], ['Abroad (clicked)', 47.5, 53.5]],
    branches=[['The People\'s Army', 0, 9, 1], ['The Liberated Areas', 11, 20, 1], ['The Line', 22.5, 25.5], ['Above Ground', 27.5, 29.5], ['People\'s Burma (off-history)', 31, 33], ['The Democratic Front', 35.5, 41.5], ['Liberation War (off-history)', 43, 44.5], ['Abroad', 47.5, 53.5]],
    cols=55, foreign=[[47.5, 54]], inlay=[4.2, 21], rows=10)
