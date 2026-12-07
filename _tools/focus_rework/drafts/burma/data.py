# Burma pilot draft (BRM, tree MYR_50s): U Nu's Union from the 1949 bookmark to Ne Win's coup (2 Mar 1962).
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj,kind,lk
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
G='BUR_apply_group_delta'  # BUR_idx: 1 communists, 2 Karen, 3 Karenni, 4 Mon, 5 Shan, 6 Rakhine, 7 Rohingya, 8 Kokang, 9 Kachin, 10 Chin, 11 KMT, 12 Pa-O

# ---------- THE ECONOMY: two exclusive branches, opened by the League's socialist fork (team decision) ----------
n('E1','The Pyidawtha Plan',2,4,35,['A5a'],tag='unlock',hist=1,fx=['Needs Back the Educated Socialists (custom_trigger_tooltip: the Socialist Party\'s planners write the programme); fires Pyidawtha.1','The Uneducated Socialists\' branch closes'],was=['MYR_The_Pyidawtha_Plan'])
n('E2','Restore the Abandoned Paddies',1,5,50,['E1'],tag='lever',hist=1,fx=['Agriculture in the delta states; communist friendliness +5 (group 1)'],was=['MYR_Restore_Abandoned_Rice_Paddies'])
n('E3','The KTA Report',2,5,35,['E1'],f='1953.08.01',tag='unlock',hist=1,fx=['The American engineers\' eight-year plan: development spending step; opens the industry focuses'],was=['New'])
n('E4','Rebuild the Railways',3,5,50,['E1'],tag='lever',hist=1,fx=['Railway Rangoon to Mandalay; infrastructure'],was=['MYR_Rebuild_Railways'])
n('E5','New Cotton Strains',0,6,35,['E2'],tag='lever',alt=1,fx=['Agriculture research bonus'],was=['MYR_Introduce_New_Cotton_Strains'])
n('E6','Reparations into Industry',2,6,50,['E2','E4'],tag='lever',hist=1,fx=['Needs paddies and rails: the Japanese reparations (BRM F9) spent on plant; timed productivity modifier, doubled if F9 is done'],was=['MYR_Japanese_Reperations'],lk=[['Reads','BRM F9 Japanese Reparations']])
n('E7','The Irrawaddy Flotilla',4,6,50,['E4'],tag='lever',hist=1,fx=['River ports; supply'],was=['MYR_Modernize_River_Infrastructure'])
n('E8','Industrialise Rangoon',1,7,50,['E6','E5|E3'],tag='lever',hist=1,fx=['Thamaing spinning mill and the Ywama steel mill: civilian factories, productivity_factor'],was=['MYR_Industrialize_Rangoon'])
n('E9','The Land Nationalisation Act',3,7,50,['E6','E7'],tag='lever',hist=1,fx=['Land to the tillers by statute: communist strength -40, landlords\' stability malus'],was=['MYR_Accerlate_Land_Redisribution_Progress'])
n('E10','Land Reclamation',2,8,50,['E8','E9'],tag='lever',hist=1,fx=['Needs industry and land reform: shared building slots in core states; read by the 1960 election'],was=['MYR_Emphasize_Land_Reclamation_Developments'])
n('U1','Improve Agricultural Production',7.5,4,35,['A5b'],tag='unlock',alt=1,fx=['Needs Back the Uneducated Socialists (custom_trigger_tooltip: Thakin Tin\'s peasant organisations set the programme); shared slots in core states','The Pyidawtha branch closes'],was=['MYR_Improve_Agricultural_Production'])
n('U2','Radical Land Reform',6.5,5,50,['U1'],tag='lever',alt=1,fx=['Communist strength -60, landlords irritated'],was=['MYR_Enforce_Radical_Land_Reform'])
n('U3','The Peasants\' Organisation',7.5,5,35,['U1'],tag='lever',alt=1,fx=['The All-Burma Peasants\' Organisation as a party machine: stability up, lower tax step'],was=['New'])
n('U4','Disband Western Universities',8.5,5,50,['U1'],tag='choice',alt=1,fx=['Education spending down, popularity of socialists up; USA and ENG opinion down'],was=['MYR_Disband_Western_Universities'])
n('U5','Agricultural Cooperatives',5.5,6,50,['U2'],tag='lever',alt=1,fx=['Agriculture buildings'],was=['MYR_Promote_Agricultural_Cooperatives'])
n('U6','Collectivise the Plantations',7.5,6,50,['U2|U4','U3'],tag='lever',alt=1,fx=['Needs a reform and the peasants\' organisation: corporate tax up, foreign opinion down'],was=['MYR_Collectivize_the_Plantations'])
n('U7','Expand the Irrigation Systems',9.5,6,50,['U4'],tag='lever',alt=1,fx=['Agriculture in the dry zone'],was=['MYR_Expand_the_Irrigation_Systems'])
n('U8','Seize Minority Lands',6.5,7,50,['U5|U6'],tag='choice',alt=1,fx=['Karen, Shan and Kachin friendliness -15, burmanization +10'],was=['MYR_Seize_Minority_Lands'])
n('U9','Youth Labour Organisations',8.5,7,35,['U6|U7'],tag='lever',alt=1,fx=['Manpower into public works'],was=['MYR_Form_Youth_Labour_Organizations'])
n('U10','Economic Self-Reliance',7.5,8,50,['U8','U9'],tag='lever',alt=1,fx=['Needs both: autarky spirit, trade opinion down; the NUF\'s programme without the NUF'],was=['MYR_Economic_Self_Reliance'])
# ---------- THE TATMADAW (objectives) ----------
n('M0','The Tatmadaw',15.5,0,0,tag=O,obj=[['Ne Win commands the army',1,1]],fx=['Always bypassed; the army, navy and air force rebuilt after the 1949 mutinies'],was=['MYR_The_Tatmadaw (3 empty header focuses: Tatmadaw Kyi, Ye, Lay)'])
n('MK','Tatmadaw Kyi',11.5,1,0,['M0'],tag=O,obj=[['Infantry divisions',8,14]],fx=['Army: counter-insurgency doctrine'],was=['MYR_Tatmadaw_Kyi'])
n('MR','Tatmadaw Ye',13.5,1,0,['M0'],tag=O,obj=[['River and coastal ships',4,12]],fx=['Navy: the river flotilla'],was=['MYR_Tatmadaw_Ray'])
n('ML','Tatmadaw Lay',15.5,1,0,['M0'],tag=O,obj=[['Aircraft',20,60]],fx=['Air force'],was=['MYR_Tatmadaw_Lay'])
n('MD','The Defence Services Institute',17.5,1,0,['M0'],tag=O,obj=[['DSI founded (1951)',1,1]],fx=['The army in business: wage_factor down, army spending modifier'],was=['New'])
n('MP','Psychological Warfare',19.5,1,0,['M0'],tag=O,obj=[['Directorate founded (1952)',0,1]],fx=['Communist and Karen friendliness up'],was=['New'])
n('MK1','Recover from the Karen Defections',11,2,0,['MK'],tag=O,obj=[['Battalions re-formed',10,20]],fx=['Removes the defection spirit'],was=['MYR_Recovering_from_the_Karan_Defections'])
n('MK2','Jungle Warfare',12,2,0,['MK'],tag=O,obj=[['Counter-insurgency doctrine researched',0,1]],fx=['Jungle and river terrain bonus'],was=['MYR_Develop_Counterinsurgency_Tactics, MYR_Focus_on_Jungle_Warfare_Training'])
n('MR1','River Patrol Craft',13,2,0,['MR'],tag=O,obj=[['Patrol boats',4,10]],fx=['Delta operations'],was=['MYR_Emphasize_River_Combat_Training'])
n('MR2','Coastal Radar',14,2,0,['MR'],tag=O,obj=[['Radar stations',0,2]],fx=['Coastal defence'],was=['MYR_Establish_Coastal_Radar_Facilities'])
n('ML1','Spitfires and Seafires',15,2,0,['ML'],tag=O,obj=[['Fighters',10,30]],fx=['Air superiority over the hills'],was=['MYR_Import_Supermarine_Seafires_and_Spitfires'])
n('ML2','Vampires and Helicopters',16,2,0,['ML'],tag=O,obj=[['Jets and helicopters',0,20]],fx=['Air supply'],was=['MYR_Purchase_Additional_Vampires, MYR_Purchase_American_Helicoptors'])
n('MD1','DSI Shops and Shipping',17,2,0,['MD'],tag=O,obj=[['Army spending level',4,6]],fx=['Read by the coup: the army\'s economic base'],was=['MYR_Place_Officers_in_Charge_of_Economic_Sectors'])
n('MD2','The Economic Development Corporation',18,2,0,['MD'],tag=O,obj=[['DSI turned into the BEDC (1961)',0,1]],fx=['Army officers in industry'],was=['New'])
n('MP1','Psywar Directorate',19,2,0,['MP'],tag=O,obj=[['Communist strength below',600,300]],fx=['Communist friendliness up'],was=['New'])
n('MP2','The National Ideology',20,2,0,['MP'],tag=O,obj=[['Policing spending level',2,4]],fx=['Read by the coup'],was=['New'])
n('MZ','A National Army',15.5,3,0,['MK1','MK2','MR1','MR2','ML1','ML2','MD1','MD2','MP1','MP2'],tag=O,obj=[['Objectives fulfilled',4,10]],fx=['Read in March 1962: a strong, self-financing army makes the coup likelier'],was=['New'])

# ---------- THE LEAGUE (politics, AFPFL) ----------
n('EV0','The Insurrections, 1949',24,0,0,tag='event',kind='event',fx=['Bookmark: the White and Red Flag communists, the PVO, the KNDO and the KMT remnants; Insein relieved in May','The Burma struggle starts (BUR_struggle_init), phase 2'],was=['history BRM'])
n('A1','The U Nu Era',24,1,35,tag='unlock',hist=1,fx=['Opens the League, the Union and foreign policy','Unlocks the BUR_Union_Decisions category if hidden'],was=['MYR_The_U_Nu_Era (100 political power)'])
n('A2','Purge the Red Unions',22.5,2,50,['A1'],tag='lever',hist=1,fx=['The AFPFL expels the Trades Union Congress (Burma) leftists: communist strength down, friendliness down (BUR group 1)','Policing step'],was=['MYR_Purge_Marxist_Elements','MYR_Purge_the_Trade_Union_Congress_from_the_AFPFL'],lk=[['Feeds','BUR group 1 (BCP)']])
n('A3','Arm the Sitwundan',24,2,35,['A1'],tag='lever',hist=1,fx=['Auxiliary militias in the villages: communist and Karen strength down, Karen burmanization up','Army spending step; later disbanded or kept'],was=['MYR_Disband_the_Home_Guards (inverse)'])
n('A4','The Pyidawtha Conference',25.5,2,50,['A1'],f='1952.08.04',tag='unlock',hist=1,fx=['Fires Pyidawtha.2: the welfare state announced; education and healthcare steps','With the Pyidawtha branch: E-branch costs -20%'],was=['MYR_The_Pyidawtha_Conference'])
n('A5a','Back the Educated Socialists',22.5,3,50,['A2'],ex=['A5b'],tag='choice',hist=1,fx=['Ba Swe and Kyaw Nyein hold the League\'s machine: opens the Pyidawtha economy branch','Read by the AFPFL split event'],was=['MYR_Back_the_Educated_Socialists'])
n('A5b','Back the Uneducated Socialists',23.5,3,50,['A2'],ex=['A5a'],tag='choice',alt=1,fx=['Thakin Tin and Thakin Kyaw Tun\'s peasant wing: opens the land-first economy branch','Read by the AFPFL split event'],was=['MYR_Back_the_Uneducated_Socialists'])
n('A6','The Sixth Buddhist Synod',25.5,3,50,['A4'],f='1954.05.17',tag='lever',hist=1,fx=['Fires Burmese_Buddhism.1; Kaba Aye pagoda','Burman friendliness up for Rakhine, down for Karen, Kachin and Chin (BUR groups 2, 6, 9, 10)'],was=['MYR_Organize_A_Great_Synod_of_Theraveda_Buddhism'])
n('A7','Hold the Quadrumvirate Together',23,4,50,['A5a|A5b','A3'],tag='lever',hist=1,fx=['Needs a faction and the militias settled: U Nu, Ba Swe, Kyaw Nyein and Thakin Tin share power','Delays the split event by a year'],was=['MYR_Ease_the_Quadrumvirate_Tensions'])
n('EV56','The 1956 Election',26.5,3,0,tag='event',kind='event',fx=['Burma_Elect.2 (Apr 1956): the AFPFL wins, the NUF takes a third of the vote; option b loads the NUF branch'],was=['MYR_The_Elections_of_1956, MYR_AFPFL_Victory (autocompleted)'])
n('A8','Ba Swe\'s Year',25,4,35,['A6'],f='1956.06.12',tag='choice',hist=1,fx=['U Nu steps down to clean up the League; Ba Swe is Prime Minister (AFPFL.2)','Readers: the split event weighs Ba Swe\'s year'],was=['MYR_Appoint_Ba_Swe_Prime_Minister','MYR_Halt_Nationalizations'])
n('A9','The Return of U Nu',24,5,35,['A7','A8'],f='1957.03.01',tag='lever',hist=1,fx=['Needs the League held and Ba Swe\'s year: U Nu back (AFPFL.4)'],was=['MYR_The_Return_of_U_Nu'])
n('EV58','The AFPFL Splits',26.5,5,0,tag='event',kind='event',fx=['New event (Apr 1958): Clean and Stable factions; which side U Nu leads reads A5a or A5b'],was=['AFPFL.6 (fired by a focus today)'])
n('A10a','Govern with the NUF\'s Votes',22.5,6,35,['A9'],ex=['A10b','A10c'],f='1958.06.09',tag='choice',hist=1,fx=['U Nu survives the no-confidence vote with NUF support: communist friendliness up, Tatmadaw irritated'],was=['MYR_Split_the_AFPFL'],lk=[['Reads','BCP U6 Prop Up U Nu']])
n('A10b','Yield to the Stable AFPFL',23.5,6,35,['A9'],ex=['A10a','A10c'],tag='choice',alt=1,fx=['Ba Swe and Kyaw Nyein govern; no caretaker needed, the army\'s coup record stays low'],was=['New'])
n('A10c','Call a Snap Election',24.5,6,50,['A9'],ex=['A10a','A10b'],tag='choice',alt=1,fx=['The 1960 election comes early; stability down'],was=['New'])
n('A11a','Invite the Caretakers',22.5,7,35,['A10a|A10b'],ex=['A11b'],f='1958.10.28',tag='choice',hist=1,fx=['Ne Win\'s caretaker government (AFPFL.7): opens the Caretaker branch','Army spending and policing steps; coup record up'],was=['MYR_Request_Ne_Win_Form_A_Caretaker_Government'])
n('A11b','Keep the Army in Its Barracks',24,7,35,['A10a|A10b|A10c'],ex=['A11a'],tag='choice',alt=1,fx=['Stability down; coup record unchanged; the 1962 coup check starts from a lower base'],was=['New'])
n('A12','The 1960 Election',23,8,35,['A11a|A11b'],f='1960.02.06',tag='lever',hist=1,fx=['The Clean AFPFL (Pyidaungsu) wins: set_politics, the struggle de-escalates (as MYR_The_Elections_of_1960)','Reads Pyidawtha Reviewed'],was=['MYR_The_Elections_of_1960'])
n('A13','Democratise the Villages',25,8,50,['A9'],tag='lever',alt=1,fx=['Elected village councils: services step, communist strength down'],was=['MYR_The_Democratization_of_Villages','MYR_Increase_Allowances_for_Local_Government'])
n('A14a','Buddhism, the State Religion',22.5,9,35,['A12'],ex=['A14b'],f='1961.08.26',tag='choice',hist=1,fx=['Third Amendment: Kachin, Chin and Karen friendliness down sharply, Rakhine up (BUR groups 2, 6, 9, 10)','swap_religious_ideas'],was=['MYR_Enforce_Theravada_Buddhism'])
n('A14b','A Secular Union',23.5,9,35,['A12'],ex=['A14a'],tag='choice',alt=1,fx=['Religious freedom kept: minorities\' friendliness up, Bamar stability down'],was=['MYR_Permit_Religious_Freedom'])
n('A15','Curb the Defence Services Institute',25,9,50,['A12','A13|A8'],tag='lever',alt=1,fx=['Needs the election and civilian reforms: the army\'s firms under ministries; coup record down, Tatmadaw irritated'],was=['New'])
n('EVC','Ne Win\'s Coup',23,10,0,tag='event',kind='event',fx=['burma.1 (2 Mar 1962): chance from the coup record (A11a, the Tatmadaw plan, A15), federal talks and religion'],was=['burma.1 (fixed date window today)'])
# ---------- THE CARETAKER GOVERNMENT ----------
n('B1','Officers in the Ministries',27,8,35,['A11a'],tag='lever',hist=1,fx=['Colonels run trade, ports and the civil service: services step, wage_factor down'],was=['MYR_Place_Officers_in_Charge_of_Economic_Sectors'])
n('B2','Clean Up Rangoon',28.5,8,35,['A11a'],tag='lever',hist=1,fx=['Squatters moved to Okkalapa and Thaketa: services and healthcare steps'],was=['New'])
n('B6','National Solidarity Associations',30,8,35,['A11a'],tag='lever',hist=1,fx=['Army-led mass organisations: policing step, communist friendliness down'],was=['MYR_Crackdown_on_Political_Campaign_Violence'])
n('B3','Reform the Civil Service',27,9,35,['B1'],tag='lever',hist=1,fx=['increase_service_policy (kept from the current tree)'],was=['MYR_Reform_the_Civil_Service','MYR_Sack_Political_Cabinet_Appointees'])
n('B4','Satellite Towns',28.5,9,35,['B2','B6'],tag='lever',hist=1,fx=['Needs Rangoon cleared and the associations: housing as a services step'],was=['New'])
n('B5','Return Power to Parliament',27.75,10,35,['B3','B4'],f='1960.04.04',tag='choice',hist=1,fx=['Ne Win hands back after the election: the coup record falls a step'],was=['New'])
# ---------- THE NUF GOVERNMENT (off-history) ----------
n('EVN','The NUF Wins',32,5,0,tag='event',kind='event',fx=['Burma_Elect.2 option b (off-history)'],was=['MYR_National_United_Front_Victory'])
n('C1','Integrate the Liberation Army',31,6,50,tag='lever',alt=1,fx=['Fires NUF_1958.0; communist status to integrated (BUR_resolve_integrate, group 1)'],was=['MYR_Integrate_the_Liberation_Army'])
n('C2','Disband the Sitwundan',33,6,35,tag='lever',alt=1,fx=['The AFPFL\'s militias go; Tatmadaw irritated'],was=['MYR_Disband_the_Home_Guards'])
n('C3','Purge AFPFL Appointees',32,7,50,['C1','C2'],tag='lever',alt=1,fx=['Needs the army question settled: civil service purged'],was=['MYR_Purge_AFPFL_Appointees'])
n('C4a','Reject Neutralism',31,8,50,['C3'],ex=['C4b'],tag='choice',alt=1,fx=['Soviet advisers and Sino-Soviet aid; sphere step toward Moscow or Beijing'],was=['MYR_Reject_Neutralism','MYR_Request_Soviet_Advisors','MYR_Request_Soviet_Sino_Economic_Assistance'])
n('C4b','Neutral Socialism',32,8,50,['C3'],ex=['C4a'],tag='choice',alt=1,fx=['Keeps the neutralist decisions; aid from both blocs'],was=['New'])
n('C5','Autonomy for the Minorities',33,8,50,['C3'],tag='choice',alt=1,fx=['NUF_1958.4: Karen and Mon status to autonomy'],was=['MYR_Implement_Autonomy_for_Ethnic_Minorities'])
n('C6','Nationalise Trade',32,9,50,['C4a|C4b','C5'],tag='lever',alt=1,fx=['Corporate tax up, wage_factor up'],was=['MYR_Nationalize_Trade','MYR_Nationalize_Foriegn_Assets'])
n('C7','Break the Tatmadaw\'s Command',33,9,50,['C5'],tag='choice',alt=1,fx=['Ne Win retired (NUF_1958.2 as an event, not an execution focus); coup record to zero'],was=['MYR_Execute_Ne_Win'])

# ---------- THE UNION AND ITS PEOPLES (the Burma struggle) ----------
n('D0','Preserving the Union',40.5,1,35,tag='unlock',hist=1,fx=['Opens the four fronts; every focus below moves BUR group meters through '+G],was=['MYR_Preserving_The_Union'])
n('D1a','Recall General Smith Dun',35,2,50,['D0'],ex=['D1b'],tag='choice',alt=1,fx=['Karen friendliness +20, strength -40 (group 2); field marshal role'],was=['MYR_Recall_General_Smith_Dun'])
n('D1b','The Aftermath of Insein',36,2,35,['D0'],ex=['D1a'],tag='choice',hist=1,fx=['Karen strength -60, friendliness -10, burmanization +5 (group 2)'],was=['MYR_The_Battle_of_Insein'])
n('D2','Karen Rifles in the Army',35,3,35,['D1a'],tag='lever',alt=1,fx=['Karen strength -40, friendliness +10'],was=['MYR_Expand_Local_Karen_Rifles','MYR_Reduce_Racial_Tensions'])
n('D3','A Karen State',36.5,3,50,['D1a|D1b'],tag='choice',hist=1,fx=['The 1951 amendment\'s Karen State: Karen friendliness +10, Karenni +5 (groups 2, 3)'],was=['MYR_Tolerate_Bamar_Settlement_in_Karen_Areas (inverse)'])
n('D4','Talks with the KNU',35.75,4,50,['D3','D2|D1b'],tag='initiative',alt=1,fx=['Needs a Karen State: unlocks BUR_integrate_group_2 early','Sends KAY an event: accept, refuse, counter-offer'],was=['MYR_Enter_Dialogue_with_Karen_Organizations'],lk=[['Sends','event to KAY (new)']])
n('D5','Operations against the Red Flags',38,2,50,['D0'],tag='lever',hist=1,fx=['Communist strength -60 (group 1)'],was=['MYR_Operations_against_the_Red_Flags'])
n('D6','Land to the Delta Tillers',39,2,50,['D0'],tag='lever',hist=1,fx=['Communist friendliness +10, strength -20; lower tax step'],was=['MYR_Local_Land_Reforms'])
n('D7','Liberate the Irrawaddy Delta',38,3,50,['D5','D6'],tag='lever',hist=1,fx=['Needs both: communist strength -80; de-escalation +50'],was=['MYR_Liberate_the_Irrawaddy_Delta'])
n('D9','The Bureau of Special Investigation',39,3,35,['D5'],tag='lever',hist=1,fx=['Burma_Union.1; policing step (no intelligence agency)'],was=['MYR_Establish_the_Bureau_of_Special_Investigation'])
n('D8','Arms for Democracy',38.5,4,50,['D7','D9'],f='1958.08.01',tag='choice',hist=1,fx=['The 1958 amnesty: PVO, Mon and Pa-O surrenders (BUR_resolve_integrate for groups 4 and 12 when friendliness allows)','Communist strength -100'],was=['MYR_Offer_Complee_Amnesty_to_the_PVO'],lk=[['Sends','event to BCP: answered by BCP P7a / P7b']])
n('D11a','Honour Panglong',40,2,35,['D0'],ex=['D11b'],tag='choice',hist=1,fx=['Burma_Agreement.1: Shan and Karenni friendliness +15'],was=['MYR_Honor_Aung_Sans_Agreement'])
n('D11b','Crack Down on the Shan',41,2,35,['D0'],ex=['D11a'],tag='choice',alt=1,fx=['Shan strength -60, friendliness -20, burmanization +10'],was=['MYR_Crackdown_on_the_Shan'])
n('D12','The Kokang and the Wa',42.5,2,50,['D0'],tag='unlock',hist=1,fx=['Opens the Kokang fork; reads the PRC border'],was=['MYR_The_Kokang_Question'])
n('D13','The Sawbwas Renounce Their Powers',40.5,3,50,['D11a|D11b'],f='1959.04.24',tag='lever',hist=1,fx=['Shan burmanization +10, friendliness -10 (the hereditary chiefs paid off); the federal movement begins'],was=['MYR_Modernize_the_Shan_States'])
n('D14a','Recognise the Kokang Sawbwa',42,3,35,['D12'],ex=['D14b'],tag='choice',alt=1,fx=['Kokang autonomy (BUR_resolve_autonomy, group 8)'],was=['MYR_Recognize_Kokang_Independence'])
n('D14b','March into Kokang',43,3,50,['D12'],ex=['D14a'],tag='choice',hist=1,fx=['BUR_declare_war_on_group 8 when strong enough'],was=['MYR_Invade_Kokang'])
n('D15','The Kachin Hills after the Treaty',41.5,4,50,['D13','D14a|D14b'],tag='lever',hist=1,fx=['Needs the Shan and Kokang settled: the 1960 treaty\'s ceded villages; Kachin friendliness -15 unless A14b (KIA founded Feb 1961)'],was=['New'],lk=[['Reads','PRC boundary treaty flag (F5)']])
n('D16','Close the Opium Roads',43,4,35,['D14a|D14b'],tag='lever',alt=1,fx=['KMT strength -40 (group 11); Thai opinion down'],was=['MYR_Tolerate_the_Opium_Trade (inverse)'],lk=[['Reads','YAN exists']])
n('D17a','Burmanise the Mayu',45,2,35,['D0'],ex=['D17b'],tag='choice',alt=1,fx=['Rohingya burmanization +10, friendliness -15 (group 7)'],was=['MYR_Burmanize_the_Rohingya'])
n('D17b','Tolerate the Mujahid Surrender',46,2,35,['D0'],ex=['D17a'],tag='choice',hist=1,fx=['Rohingya friendliness +10 (group 7)'],was=['MYR_Tolerate_the_Islamic_Faith'])
n('D18','Talk with U Seinda',47,2,35,['D0'],tag='choice',hist=1,fx=['Rakhine friendliness +10 (group 6)'],was=['MYR_U_Seinda_s_Revolt','MYR_Tolerate_Rakhine_Autonomy'])
n('D19','Ask Karachi to Stop the Mujahid',45,3,35,['D17a|D17b'],tag='initiative',hist=1,fx=['Rohingya.1 to Pakistan: accept or refuse; result on both sides'],was=['MYR_Request_Pakistan_Halt_Mujahideen_Funding'],lk=[['Sends','Rohingya.1 to PAK']])
n('D20','The Mayu Frontier District',46.5,3,50,['D17b|D17a','D18'],f='1961.05.01',tag='choice',hist=1,fx=['Needs Rakhine talks: Mayu under army administration; Rohingya status to autonomy, Rakhine friendliness -5'],was=['MYR_Found_the_Mayu_Frontier_District'])
n('D21','Arakan Settled',45.75,4,50,['D19','D20'],tag='lever',alt=1,fx=['Needs Pakistan and the district: Rakhine and Rohingya fronts close'],was=['MYR_Destroy_the_Mujahid_Remnants','MYR_The_Fate_of_U_Seinda'])
n('D22a','Talks with the Federal Movement',40,5,35,['D8','D15'],ex=['D22b'],f='1961.06.08',tag='choice',hist=1,fx=['Needs the amnesty and the hills settled: the Taunggyi conference; the ending moves toward Federal Burma','Raises the coup chance unless A15'],was=['New'],lk=[['Feeds','BUR_ending_federal_burma']])
n('D22b','A Unitary Union',41.5,5,50,['D8','D15'],ex=['D22a'],tag='choice',alt=1,fx=['Burmanization +10 for every active group; the ending moves toward Bamar Supremacy'],was=['New'],lk=[['Feeds','BUR_ending_bamar_supremacy']])

# ---------- FOREIGN POLICY ----------
n('F1a','Recognise the People\'s Republic',49.5,1,35,ex=['F1b'],f='1949.12.17',tag='choice',hist=1,fx=['First non-communist state to recognise Beijing: sets BRM_recognised_PRC, read by PRC_50s_Establish_Friendly_Relations_with_The_New_Burmese_Regime','Bypass when ROC_Victory'],was=['MYR_Recognize_the_PRC (Burma_FP.1)'],lk=[['Feeds','PRC_50s_Establish_Friendly_Relations_with_The_New_Burmese_Regime'],['Reads','ROC_Victory']])
n('F1b','Keep Ties with Taipei',50.5,1,35,ex=['F1a'],tag='choice',alt=1,fx=['KMT strength +50; PRC opinion down; YAN content reads it'],was=['MYR_Recognize_the_ROC'],lk=[['Answers','CHI_Continue_to_Support_Operations_in_Burma']])
n('EVK','The KMT Crosses the Border',52,0,0,tag='event',kind='event',fx=['BUR_kmt_pulse spawns YAN (1950); Li Mi\'s army in the Shan hills'],was=['MYR_The_Kuomintang_Invasion (flat war support)'])
n('F2','Complain to the United Nations',49.5,2,50,['F1a|F1b'],f='1953.03.25',tag='initiative',hist=1,fx=['UN_QUEUE_SCRIPTED_RESOLUTION against the KMT presence (UNGA 707, 23 Apr 1953)','The Four-Nation committee and the evacuation follow as events (USA, CHI, SIA answer)'],was=['MYR_Request_UN_Assistance_with_the_Chinese_Problem (BURMA_KMT_UN.1)','MYR_The_Four_Nations_Military_Commission','MYR_Repatriate_the_Kuomintang_Soldiers'],lk=[['Sends','UN resolution'],['Sends','event to USA, CHI, SIA (new)'],['Feeds','YAN E1 Answer the Four Nations']])
n('F3','The Five Principles',51,2,35,['F1a'],f='1954.06.29',tag='initiative',hist=1,fx=['Zhou Enlai in Rangoon: PRC event; sets BRM_five_principles'],was=['MYR_Appeal_to_Beijing'],lk=[['Sends','event to PRC (new)']])
n('F4','Operation Bayinnaung',52,2,50,tag='lever',hist=1,fx=['The army against the KMT and the KNDO: KMT strength -100 (group 11); fires Operation_Bayinnaung.1'],was=['MYR_Launch_Operation_Bayinnaung'],lk=[['Reads','BUR_kmt_spawned'],['Reads','YAN S6 Ally with the Karen']])
n('F5','The Boundary Treaty',50.5,3,35,['F3','F2'],f='1960.01.28',tag='initiative',hist=1,fx=['Needs the Five Principles and the UN case: Ne Win\'s agreement in Beijing, the treaty on 1 Oct 1960','Sends PRC an event; sets BRM_PRC_border_treaty (read by D15)'],was=['MYR_Treaty_of_Friendship_with_Beijing'],lk=[['Sends','event to PRC (new)'],['Answers','BERMAL_Renounce_Chinese_Border_Claims']])
n('F6','Ask Bangkok to Seal the Border',52,3,35,['F4'],tag='initiative',alt=1,fx=['SIA event: close the KMT supply line or not'],was=['MYR_Appeal_to_Bangkok'],lk=[['Sends','event to SIA (new)'],['Answers','SIA_Fund_YANSA_Opium_Operations']])
n('F7','Operation Mekong',51,4,50,['F5','F4|F6'],f='1960.11.20',tag='initiative',hist=1,fx=['Needs the treaty and an operation against the KMT: joint operation with the PLA; KMT strength -200; second evacuation event to CHI'],was=['MYR_An_End_to_YANSA (NUF branch)'],lk=[['Sends','event to PRC and CHI (new)'],['Feeds','YAN E7a / E7b']])
n('F0','A Neutralist Foreign Policy',55,1,35,tag='unlock',hist=1,fx=['Stance: sets BRM_neutralist; unlocks aid and mediation decisions in an existing category','Replaces the Korea, Indochina and Malaya columns (24 focuses)'],was=['MYR_A_Neutralist_Foriegn_Policy','MYR_Expand_Asian_Ties'])
n('F8','The Colombo Powers',53.5,2,35,['F0'],f='1954.04.28',tag='lever',hist=1,fx=['Burma, India, Ceylon, Indonesia, Pakistan: opinion with each; reads Indochina_Geneva_Pursuit'],was=['MYR_Increase_Ties_with_the_Colombo_Powers'])
n('F9','Japanese Reparations',55,2,35,['F0'],f='1954.11.05',tag='initiative',hist=1,fx=['Peace treaty and 200 million dollars over ten years as a timed development modifier, not cash'],was=['MYR_Japanese_Reperations'],lk=[['Answers','JAP_reconstruction.1 (JAP_join_colombo_plan)']])
n('F10','Tito Comes to Rangoon',56,2,35,['F0'],f='1955.01.06',tag='lever',hist=1,fx=['Yugoslav advisers and arms: YUG opinion; Tatmadaw equipment'],was=['MYR_Reinforce_Burmese_Yugoslavia_Ties'],lk=[['Feeds','YUG_60s non-aligned focuses']])
n('F13a','Stay Out of SEATO',53,3,35,['F8'],ex=['F13b'],f='1954.09.08',tag='choice',hist=1,fx=['PRC and IND opinion up; SEATO members\' events read BRM_neutralist'],was=['MYR_Forge_Closer_Ties_to_Indonesia'],lk=[['Reads','SEATO_Founded']])
n('F13b','Join SEATO',54,3,35,['F8'],ex=['F13a'],tag='choice',alt=1,fx=['SEATO_member; closes Bandung and the boundary treaty bypasses'],was=['MYR_Join_SEATO','MYR_The_Manila_Conference'],lk=[['Reads','SEATO_Founded'],['Answers','PRC_50s_Agreement_with_the_SouthEast_Asia_Treaty_Organization']])
n('F22','The Soviet Gifts',60.5,4,35,['F20'],tag='lever',hist=1,fx=['The Institute of Technology, the Inya Lake Hotel and the Taunggyi hospital: education and healthcare steps, SOV opinion'],was=['New'],lk=[['Feeds','SOV trees\' Third World aid focuses']])
n('F11','Bandung',55,4,35,['F13a','F10'],f='1955.04.18',tag='lever',hist=1,fx=['Needs neutrality and Tito: U Nu co-sponsors the Asian-African Conference; reads PRC Spirit of Bandung focus'],was=['New'],lk=[['Reads','PRC_50s_Carry_forward_The_Spirit_of_Bandung_Conference']])
n('F12','U Nu in Israel',56,3,35,['F10'],f='1955.05.29',tag='lever',alt=0,hist=1,fx=['First head of government to visit: Israeli advisers for the cooperatives (ISR opinion; agriculture objective progress)'],was=['New'])
n('F14','Mediation Offers',55,5,50,['F11'],tag='unlock',hist=1,fx=['Decisions to offer mediation in Indochina and Malaya (read Indochina_War_Over and the Emergency flags); replaces the Condemn/Neutral/Advisory columns'],was=['MYR_The_Indochina_War and 17 more','MYR_The_Malayan_Emergency and 7 more'],lk=[['Reads','Indochina_War_Over']])
n('F15','Friendship with Bangkok',57,2,35,['F0'],tag='initiative',hist=1,fx=['Treaty event to SIA; bypass if Thailand recognises YAN'],was=['MYR_Thai_Burmese_Friendship_Treaty','MYR_Host_Phibun_s_Visit','MYR_Thai_Trade_Agreement'],lk=[['Reads','SIA_Recognize_KMT_Burma']])
n('F16','The Talaku Lands',57,3,35,['F15'],tag='choice',alt=1,fx=['Border fork as one focus with two options in the treaty event'],was=['MYR_Tolerate_the_Talaku','MYR_Annex_the_Talaku_Lands'])
n('F17a','Vote with the UN on Korea',61.5,2,35,ex=['F17b'],f='1950.06.27',tag='choice',hist=1,fx=['Needs korean_war: USA opinion up, PRC down; no troops'],was=['MYR_The_Korean_War','MYR_Condemn_North_Korean_Aggression'],lk=[['Reads','korean_war']])
n('F17b','Abstain on Korea',62.5,2,35,ex=['F17a'],tag='choice',alt=1,fx=['PRC opinion up'],was=['MYR_Condemn_American_Imperialism'],lk=[['Reads','korean_war']])
n('F18a','End American Aid',58.5,2,35,['F0'],ex=['F18b'],f='1953.03.17',tag='choice',hist=1,fx=['Protest at US support for the KMT: USA opinion down; KMT tension idea eased'],was=['MYR_Secure_Commonwealth_and_American_Aid (inverse)'],lk=[['Sends','event to USA (new)']])
n('F18b','Keep American Aid',59.5,2,35,['F0'],ex=['F18a'],tag='choice',alt=1,fx=['Development modifier; communist friendliness down'],was=['MYR_Secure_Commonwealth_and_American_Aid'])
n('F19','Close the British Services Mission',58.5,3,35,['F18a|F18b'],f='1954.01.08',tag='lever',hist=1,fx=['ENG opinion down; army spending step'],was=['MYR_Disband_the_British_Services_Mission'])
n('F20','Rice for Soviet Machines',60.5,3,35,['F17a|F17b','F0'],f='1955.10.20',tag='initiative',hist=1,fx=['U Nu in Moscow; barter deal; answers Khrushchev and Bulganin\'s visit'],was=['MYR_Accept_Soviet_Aid','MYR_Visit_USSR'],lk=[['Answers','SOV_india_burma_afghanistan_visit'],['Sends','event to SOV (new)']])
n('F21','Aid from Both Blocs',59.5,4,50,['F19','F20'],f='1957.06.01',tag='lever',hist=1,fx=['Needs the British gone and the Soviet deal: US loan and Soviet gifts together (the 1957 position)'],was=['MYR_Translate_Orwell_Animal_Farm','MYR_Meet_with_John_Foster_Dulles'])
n('F23','Licence the G3',61,5,35,['F21'],f='1960.06.01',tag='initiative',hist=1,fx=['Fritz Werner, owned by Bonn, brokers a Heckler & Koch G3 licence (1960): event to WGR; Ka Pa Sa No. 1 near Inya Lake builds the BA-63','Reward: infantry equipment from WGR as the first 10,000 rifles, then a production licence (MIO if WGR gets one)','Feeds the Tatmadaw\'s Defence Services Institute objective'],was=['MYR_Collaborate_with_Heckler_and_Kochs'],lk=[['Sends','event to WGR (new)'],['Reads','WGR exists and is not hostile']])

START, END = '1949.5.23', '1962.3.2'
ORDER = ('A1 D0 D1b A2 F1a A3 F17a F0 D5 D6 D3 D7 D11a A5a E1 E2 E4 A4 E6 F18a F2 E3 D12 F19 E5 E8 F8 A6 F3 F13a F9 F10 F11 F12 F20 F4 F15 '
         'D14b A7 A8 E7 E9 E10 A9 F21 D9 D17b D18 F22 A10a D8 A11a B1 B2 B6 B3 D13 B4 F5 A12 B5 F23 D15 F7 D19 D20 D22a A14a').split()
META = dict(
    out='burma_tree_draft.html', title='Burma Tree Draft (pilot)',
    hero_h='Burma 1949 to 1962: the Union is played through the struggle, the League is clicked',
    hero_p='Pilot for the Southeast Asia rework. The current MYR_50s has 186 focuses, all at 30 days, none with ai_will_do. Here the Tatmadaw becomes an objective plan and the economy is two branches, one per socialist wing; the clicked tree is the AFPFL (U Nu, the 1958 split, the caretakers, the 1960 election), the Union (four fronts that move the existing Burma struggle meters) and a neutralist foreign policy that answers what China, the KMT, Japan, the USSR, Pakistan and Thailand already send Rangoon. Ne Win\'s coup stays an event whose chance the tree builds.',
    window='Union of Burma · National Focus', sub='U Nu · May 1949 to March 1962 · draft 1',
    nav=[['Economy', 0], ['Tatmadaw', 11], ['The League', 22], ['Caretakers and NUF', 27], ['The Union', 35], ['Foreign policy', 49]],
    histx=22, first='A1', end_label='Ne Win\'s coup',
    timeline_h='Timeline check: the historical path against the dates',
    links_p='Burma is the most isolated country in the region: six events reach it from outside and it sends one (Rohingya.1). These are the other trees and events that touch Burma; each answering focus names the link.',
    moved_h='Left for other content', moved_p='Post-coup Burma has no tree; the BCP and YAN trees are partners, not drafted here.',
    note='From a static parse of <code>development-branch</code> and <code>_tools/focus_rework/sea/hooks.md</code>, 7 Dec 2026. Group indices are BUR_set_idx_from_tag\'s. The two socialist economy branches are kept from MYR_50s at the team\'s request. New and not built: the Tatmadaw objectives, the coup record, the split event, the partner events marked new. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Economy (clicked, one of two)', 0, 9.5], ['Objectives', 11, 20], ['Politics (clicked)', 22, 33], ['The Union: the Burma struggle (clicked)', 35, 47], ['Foreign policy (clicked)', 49, 62.5]],
    branches=[['The Educated Socialists: Pyidawtha', 0, 4], ['The Uneducated Socialists: Land First', 5.5, 9.5], ['The Tatmadaw', 11, 20, 1], ['The League', 22, 26.5], ['The Caretakers', 27, 30], ['The NUF (off-history)', 31, 33], ['Karen and the Communists', 35, 39], ['The Hills', 40, 43], ['Arakan', 45, 47], ['China and the KMT', 49.5, 52], ['Neutral Asia', 53, 57], ['The Blocs', 58.5, 62.5]],
    cols=64, foreign=[[49, 62.5]], inlay=[4.2, 21], rows=11)
