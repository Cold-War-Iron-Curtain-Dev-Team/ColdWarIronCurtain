# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# Andropov after Zhukov, 18 June 1974 (SOV_ZKH.3, second option) to his death on 9 February 1984 (SOV_ZKH.5: Chebrikov).
# Leaders plan (Newtrees.drawio): Yuri Andropov (1974-1984), FP Confrontation; goals: reform the economy, establish a
# new constitution. Then Victor Chebrikov (1984-1991). Built on the existing SOV_Andropov tree (1982-84: the
# anti-corruption cases, labour discipline, the economic experiment, the Hungarian model, the Law on Labour Collectives,
# Geneva and the rockets) moved eight years earlier, with the 1974-84 calendar from SOV_Brezhnev.
# ---------- THE ECONOMIC EXPERIMENT, 1975-1985 (objective plan) ----------
n('A0','The Economic Experiment',4.5,0,0,tag=O,obj=[['Andropov in power',1,1]],fx=['Always bypassed: the plan\'s first goal, reform the economy'],was=['SOV_Andropov: Prepare the Basis for an Economic Experiment'])
n('AE','Enterprise Autonomy',0.5,1,0,['A0'],tag=O,obj=[['Ministries in the experiment (decision)',0,5]],fx=['Production efficiency'],was=['SOV_Andropov: Start Big and Small Experiments'])
n('AS','Science and Technology',2.5,1,0,['A0'],tag=O,obj=[['Computerization',0.05,0.3]],fx=['Research speed'],was=['SOV_Andropov: Acceleration of Scientific and Technical Progress (Decree 814)'])
n('AQ','Quality of Goods',4.5,1,0,['A0'],tag=O,obj=[['Consumer industry level',1,3]],fx=['People content'],was=['SOV_Andropov: Prepare Proposals on the Quality of Products'])
n('AF','The Food Programme',6.5,1,0,['A0'],tag=O,obj=[['Agro-industrial complexes',560,650]],fx=['Food'],was=['SOV_Brezhnev: The Food Programme'])
n('AL','Labour Productivity',8.5,1,0,['A0'],tag=O,obj=[['Labour discipline campaign (focus)',0,1]],fx=['Workforce ratio up'],was=['SOV_Andropov: Start Campaign on Strengthening Labour Discipline'])
n('AE1','Decree No. 659',0,2,0,['AE'],tag=O,obj=[['Decree No. 659 adopted (decision)',0,1]],fx=['Intensive development'],was=['SOV_Andropov decision SOV_Decree_No_659'])
n('AE2','Self-Financing Firms',1,2,0,['AE'],tag=O,obj=[['Market step taken',0,1]],fx=['Profits kept by the firm'],was=['SOV_Andropov: Emphasis on Socialist Market'])
n('AS1','Decree No. 814',2,2,0,['AS'],tag=O,obj=[['Decree No. 814 adopted (decision)',0,1]],fx=['Research speed'],was=['SOV_Andropov decision SOV_Decree_No_814'])
n('AS2','Personal Computers',3,2,0,['AS'],tag=O,obj=[['Office parks',90,130]],fx=['Electronics'],was=['SOV_Ustinov: Expand Consumer applications of Personal Computers'])
n('AQ1','The State Quality Mark',4,2,0,['AQ'],tag=O,obj=[['Civilian factories',200,260]],fx=['Export value'],was=['New'])
n('AQ2','Hungarian Shops',5,2,0,['AQ'],tag=O,obj=[['Hungarian model studied (focus)',0,1]],fx=['People content'],was=['SOV_Andropov: Invite Kadar'])
n('AF1','Contract Brigades on the Farms',6,2,0,['AF'],tag=O,obj=[['Agro-industrial complexes',560,620]],fx=['Food'],was=['SOV_Brezhnev: The Brigade Contract System'])
n('AF2','No More Grain Imports',7,2,0,['AF'],tag=O,obj=[['Food self-sufficient',0,1]],fx=['Hard currency saved'],was=['SOV_Brezhnev: Feed the Union Without Imports'])
n('AL1','Labour Collectives',8,2,0,['AL'],tag=O,obj=[['Law on Labour Collectives (focus)',0,1]],fx=['Productivity'],was=['SOV_Andropov: Adopt the Law on Labor Collectives'])
n('AL2','Pay by Results',9,2,0,['AL'],tag=O,obj=[['Shchekino method spread',0,1]],fx=['Productivity'],was=['SOV_Brezhnev: Spread the Shchekino Method'])
n('AZ','The Experiment Becomes the Rule',4.5,3,0,['AE1','AE2','AS1','AS2','AQ1','AQ2','AF1','AF2','AL1','AL2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Reform carried into Chebrikov\'s years'],was=['SOV_Andropov: Approve Amendments to the Law on Labor Collectives'])
# ---------- THE ANSWER TO NATO (military objective plan, confrontation) ----------
n('B0','The Answer to NATO',15.5,0,0,tag=O,obj=[['Andropov in power',1,1]],fx=['Always bypassed: the confrontation line in arms'],was=['SOV_Ogarkov: Soviet Modern Warfare'])
n('BR','Theatre Rockets',11.5,1,0,['B0'],tag=O,obj=[['Rockets deployed in Eastern Europe (focus)',0,1]],fx=['Theatre superiority'],was=['SOV_Andropov: Deploy Rockets in Eastern Europe'])
n('BA','Air Defence',13.5,1,0,['B0'],tag=O,obj=[['Anti-air in Moscow (state 219)',3,5]],fx=['Air defence'],was=['New'])
n('BI','Intelligence',15.5,1,0,['B0'],tag=O,obj=[['Operation RYaN (focus)',0,1]],fx=['Decryption'],was=['SOV_Ogarkov: Develop Soviet Network Warfare Capabilities'])
n('BN','The Northern Fleet',17.5,1,0,['B0'],tag=O,obj=[['Submarines',250,320]],fx=['Naval bonus'],was=['SOV_Ogarkov: Project 971'])
n('BG','The Western Groups',19.5,1,0,['B0'],tag=O,obj=[['Divisions',180,210]],fx=['Army experience'],was=['SOV_Ogarkov: Modern Military Doctrine'])
n('BR1','The SS-20',11,2,0,['BR'],tag=O,obj=[['ICBMs and IRBMs',300,800]],fx=['Strategic bonus'],was=['SOV_Andropov: Decrease IRBM Stockpile (inverted)'])
n('BR2','The SS-23',12,2,0,['BR'],tag=O,obj=[['Nuclear warheads',3000,7000]],fx=['Parity'],was=['New'])
n('BA1','The S-300',13,2,0,['BA'],tag=O,obj=[['Interceptors',3000,5000]],fx=['Air defence'],was=['SOV_Ogarkov: Antimissile Defence Theory'])
n('BA2','The Moscow ABM Ring',14,2,0,['BA'],tag=O,obj=[['Radar in Moscow (state 219)',2,4]],fx=['Missile defence'],was=['New'])
n('BI1','The First Chief Directorate',15,2,0,['BI'],tag=O,obj=[['KGB foreign intelligence expanded (focus)',0,1]],fx=['Intelligence'],was=['SOV_Ustinov: Expand the First Main Directorate of KGB'])
n('BI2','Network Warfare',16,2,0,['BI'],tag=O,obj=[['Encryption research',0,2]],fx=['Cryptology'],was=['SOV_Ogarkov: Develop Soviet Network Warfare Capabilities'])
n('BN1','Project 941',17,2,0,['BN'],tag=O,obj=[['Submarine-launched missiles',400,900]],fx=['Second strike'],was=['SOV_Ogarkov: Project 971'])
n('BN2','Project 1144',18,2,0,['BN'],tag=O,obj=[['Capital ships',2,6]],fx=['Surface fleet'],was=['SOV_Ogarkov: Project 1144'])
n('BG1','The T-80',19,2,0,['BG'],tag=O,obj=[['Main battle tanks',20000,40000]],fx=['Armour'],was=['SOV_Ogarkov: Widen T-95 tank production'])
n('BG2','The Operational Manoeuvre Groups',20,2,0,['BG'],tag=O,obj=[['Mechanised equipment',4000,12000]],fx=['Breakthrough'],was=['SOV_Ogarkov: Modern Military Doctrine'])
n('BZ','Confrontation Ready',15.5,3,0,['BR1','BR2','BA1','BA2','BI1','BI2','BN1','BN2','BG1','BG2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Chebrikov inherits a war-ready Union'],was=['New'])
# ---------- CLICKED TREE (wide: parallel lines that cross and merge) ----------
n('EV0','Zhukov Dies: Andropov Elected',28.5,0,0,tag='event',kind='event',fx=['SOV_ZKH.3, second option, 18 Jun 1974','The KGB chairman takes the Party'],was=['SOV_ZKH.3'])
# The corruption cases (three investigations in parallel, joined by the purge of the regions)
n('C0','Prepare the Anti-Corruption Campaign',23.75,1,35,['P0'],tag='unlock',fx=['Unlocks SOV_run_anti_corruption_campaign; corruption down'],was=['SOV_Andropov: Prepare Anti-Corruption Campaign'])
n('C1','The Shchelokov Case',22.5,2,35,['C0'],tag='lever',fx=['The interior minister falls: unlocks SOV_Shchelokov_Case'],was=['SOV_Andropov: Rearrange KGB and MVD leadership'])
n('C2','The Eliseevsky Case',23.75,2,35,['C0'],tag='lever',fx=['The Moscow food-shop scandal: unlocks SOV_Eliseevsky_Case'],was=['SOV_Andropov: Mass Arrests of Corrupted Officials'])
n('C3','The Uzbek Cotton Affair',25,2,50,['C0'],tag='lever',fx=['uzbekistani_opinion down, corruption down'],was=['SOV_Andropov: Investigation of Abuses in the Uzbek Cotton Industry'])
n('C4','Mass Arrests in the MVD',22.5,3,35,['C1'],tag='lever',fx=['Unlocks SOV_Mass_Arrests_of_MVD_Officials'],was=['SOV_Andropov: Deepen Investigation in MVD'])
n('C5','Open Up New Cases',23.75,3,35,['C1','C2'],tag='lever',fx=['Needs both Moscow cases: unlocks SOV_Open_Up_New_Cases_Decision'],was=['SOV_Andropov: Open Up new Cases'])
n('C6','New Leaders for Central Asia',25,3,35,['C3'],tag='lever',fx=['Unlocks SOV_New_Case_In_Asia'],was=['SOV_Andropov: Prepare New Candidates for Middle East SSR Local Leadership'])
n('C7a','Print the Cases in Pravda',23.25,4,35,['C5'],ex=['C7b'],tag='choice',alt=1,fx=['Corruption down faster, stability down'],was=['SOV_Andropov: Allow Printing Negative Materials about Economic Crimes'])
n('C7b','Quiet Purges',24.25,4,35,['C5'],ex=['C7a'],tag='choice',hist=1,fx=['Stability kept'],was=['New'])
n('C9','Administrative Transparency',25.5,4,35,['C6'],tag='lever',fx=['Corruption down'],was=['SOV_Andropov: New Administrative Transparency Mechanisms'])
n('C8','Replace the Obkom Secretaries',23.75,5,50,['C4','C7a|C7b','C6'],tag='lever',fx=['Needs the MVD, the press line and Central Asia: a generation of regional bosses retired'],was=['SOV_Andropov: Replace Unscrupulous Ministers and Obkom Secretaries'])
# The Committee and the succession
n('P0','Address Accumulated Problems',28.5,1,35,['EV0'],tag='unlock',fx=['Opens the anti-corruption decisions (sov_andropov_decisions) and the existing corruption value'],was=['SOV_Andropov: Address Accumulated Problems'])
n('Q1','Chebrikov to the KGB',27,2,35,['P0'],tag='lever',fx=['The plan\'s heir takes the Committee'],was=['Plan: Victor Chebrikov'])
n('Q2','The XXV Congress',28.5,2,50,['P0'],f='1976.02.24',tag='lever',fx=['The Tenth Plan carries the experiment'],was=['SOV_Brezhnev: Report to the XXVth Congress'])
n('Q3','Regional Leaders to Moscow',30,2,35,['P0'],tag='lever',fx=['Romanov, Gorbachev and Aliyev brought up: political power'],was=['SOV_Andropov: Introduce Regional Leaders into High Governing Positions'])
n('Q4','The First Chief Directorate',27,3,50,['Q1'],tag='lever',fx=['Foreign intelligence expanded: opens the Intelligence objective'],was=['SOV_Ustinov: Expand the First Main Directorate of KGB'])
n('Q5','The Economic Department',28.5,3,35,['Q2','Q3'],tag='lever',fx=['Needs the Congress and the new men: opens the reform commission\'s experiment'],was=['SOV_Andropov: Create Economic Department of the CPSU Central Committee'])
n('Q6','Aliyev to the Council of Ministers',30,3,35,['Q3'],tag='lever',fx=['A Caucasian manager runs the government'],was=['New'])
n('Q9','KGB Officers in the Ministries',27,4,50,['Q4'],tag='lever',fx=['Corruption down; Party irritated'],was=['SOV_Ogarkov: Launch the KGB Anti-Corruption Initiative'])
n('Q7','The XXVI Congress',28.5,4,50,['Q5'],f='1981.02.23',tag='lever',fx=['The Eleventh Plan'],was=['SOV_Brezhnev: Resolutions of the XXVIth Congress'])
n('Q8','Prepare a New Generation',30,4,50,['Q6'],tag='lever',fx=['Chebrikov\'s goal set in advance'],was=['Plan: Chebrikov, Prepare New Generation of Soviet Leaders'])
n('Q10','Address Andropov\'s Failing Health',28,5,35,['Q7'],f='1983.02.01',tag='lever',fx=['Kidney failure (real): the succession is prepared'],was=['SOV_Andropov: Address Andropov Failing Health (SOV_AND.24)'])
n('Q11','Chebrikov as Heir',29.5,5,35,['Q8','Q9'],tag='lever',fx=['Needs the new generation and the KGB in the ministries: SOV_ZKH.5 confirmed'],was=['SOV_ZKH.5'])
n('EVD','Andropov Dies',28.75,6,0,['Q10'],tag='event',kind='event',fx=['9 Feb 1984 (his real date): SOV_ZKH.5, Chebrikov'],was=['SOV_ZKH.5'])
# The new constitution: three commissions in parallel, one adoption
n('K0','The Constitutional Commission',33.25,1,35,['P0'],tag='unlock',fx=['The plan\'s second goal: a new constitution, chosen article by article'],was=['Plan: Establish a New Constitution'])
n('K1','The Party Article',32,2,35,['K0'],tag='lever',fx=['Opens the choice on Article 6'],was=['SOV_Brezhnev: Article Six'])
n('K2','Labour and Property',33.25,2,35,['K0'],tag='lever',fx=['Opens the choice on the economy'],was=['New'])
n('K3','The Nationalities',34.5,2,35,['K0'],tag='lever',fx=['Opens the choice on the republics'],was=['SOV_Ogarkov: Resolve the question of Regional Autonomy'])
n('K1a','The Leading Role of the Party',31.5,3,35,['K1'],ex=['K1b'],tag='choice',hist=1,fx=['Article 6 as in 1977'],was=['SOV_Brezhnev: Article Six'])
n('K1b','A State of Law',32.5,3,50,['K1'],ex=['K1a'],tag='choice',alt=1,fx=['Courts and procurators above the Party: corruption down, Party irritated'],was=['New'])
n('K2a','Labour Collectives',33.5,3,35,['K2'],ex=['K2b'],tag='choice',alt=1,fx=['Workers\' councils in the constitution'],was=['SOV_Andropov: Adopt the Law on Labor Collectives'])
n('K2b','State Enterprises Only',34.5,3,35,['K2'],ex=['K2a'],tag='choice',hist=1,fx=['Ministries keep control'],was=['New'])
n('K5','Cooperatives and Personal Property',32.5,4,35,['K1b|K2a'],tag='lever',fx=['Either the State of Law or labour collectives: small private trade allowed'],was=['SOV_Brezhnev: Legalise Cooperative Workshops and Cafes'])
n('K3a','One Soviet People',34,4,35,['K3'],ex=['K3b'],tag='choice',hist=1,fx=['russian_opinion up'],was=['SOV_Brezhnev: The Doctrine of Developed Socialism'])
n('K3b','A Federation of Equals',35,4,35,['K3'],ex=['K3a'],tag='choice',alt=1,fx=['Republic opinions up'],was=['SOV_Ogarkov: Resolve the question of Regional Autonomy'])
n('K4','The Andropov Constitution',33.25,5,50,['K1a|K1b','K2a|K2b','K3a|K3b'],f='1977.10.07',tag='lever',fx=['Needs all three articles: adopted on the real date of the 1977 Constitution'],was=['SOV_Brezhnev: The New Soviet Constitution'])
n('K6','Rights and Duties of Citizens',32.5,6,35,['K4'],tag='lever',fx=['Stability'],was=['SOV_Brezhnev: Rights and Duties of Citizens'])
n('K7','The Constitutional Court',34,6,50,['K4','K1b'],tag='lever',alt=1,fx=['Only with the State of Law: corruption down'],was=['New'])
# Reform and discipline
n('R0','The Reform Commission',38.5,1,35,['P0'],tag='unlock',fx=['Economists and managers gathered: opens the experiment'],was=['SOV_Andropov: Assemble Economic Reforms Team'])
n('R1a','The Romanov-Dolgikh Team',36.5,2,35,['R0'],ex=['R1b'],tag='choice',hist=1,fx=['Innovation in planning, a limited socialist market'],was=['SOV_Andropov: Romanov-Dolgikh Team Leadership'])
n('R1b','The Gorbachev-Ryzhkov Team',37.5,2,35,['R0'],ex=['R1a'],tag='choice',alt=1,fx=['A socialist market and a private sector'],was=['SOV_Andropov: Gorbachev-Ryzhkov Team Leadership'])
n('D1','Labour Discipline',39.5,2,35,['R0'],tag='lever',fx=['Productivity up, People irritated'],was=['SOV_Andropov: Start Campaign on Strengthening Labour Discipline'])
n('R2','Invite Kádár',40.5,2,35,['R0'],tag='initiative',fx=['Study the Hungarian model'],was=['SOV_Andropov: Invite [HUN.GetLeader] (SOV_AND.20)'],lk=[['Sends','SOV_AND.20; HUN opinion']])
n('R3','Prepare the Basis for an Economic Experiment',37,3,50,['R1a|R1b','R2'],tag='lever',fx=['Needs a team and the Hungarian lesson: opens the experiment objectives'],was=['SOV_Andropov: Prepare the Basis for an Economic Experiment'])
n('D2a','Raids on Idlers',38.5,3,35,['D1'],ex=['D2b'],tag='choice',hist=1,fx=['Police checks in shops and bathhouses (real, 1983)'],was=['SOV_Andropov: Toe the Line on Local Inadequate Discipline Measures'])
n('D2b','Incentives, Not Raids',39.5,3,35,['D1'],ex=['D2a'],tag='choice',alt=1,fx=['Discipline by pay'],was=['SOV_Andropov: Modernise Administrative Measures'])
n('R4','A Delegation to Budapest',40.75,3,35,['R2'],tag='initiative',fx=['Send Romanov or Gorbachev to Hungary'],was=['SOV_Andropov: Send Romanov to Hungary, Send Gorbachev to Hungary'])
n('R5','Big and Small Experiments',37,4,50,['R3'],tag='lever',fx=['Unlocks SOV_Start_Small_experiment, Decrees 659 and 814'],was=['SOV_Andropov: Start Big and Small Experiments'])
n('D3','The Food Programme',39,4,50,['D2a|D2b'],f='1982.05.24',tag='lever',fx=['Real programme'],was=['SOV_Brezhnev: The Food Programme'])
n('R7','Self-Financing Firms',40.5,4,50,['R4','R1b'],tag='lever',alt=1,fx=['Only with the Gorbachev-Ryzhkov team: firms keep their profits'],was=['SOV_Andropov: Emphasis on Socialist Market and Creation of Private Sector'])
n('R8','The Law on Labour Collectives',37,5,50,['R5','K4'],tag='lever',fx=['Needs the experiment and the new constitution: SOV_AND.25'],was=['SOV_Andropov: Adopt the Law on Labor Collectives'])
n('R9','Brigade Contracts on the Farms',39,5,35,['D3','R5'],tag='lever',fx=['The experiment reaches the kolkhozes'],was=['SOV_Brezhnev: The Brigade Contract System'])
# Abroad: three regions under one line
n('W0','Confrontation',47,0,35,['EV0'],tag='unlock',fx=['The plan\'s foreign line: no illusions about détente'],was=['Plan: FP Confrontation'])
n('W1','Helsinki without Basket Three',43,1,35,['W0'],f='1975.08.01',tag='lever',fx=['Borders signed; the Helsinki groups arrested later'],was=['SOV_Brezhnev: Arrest the Helsinki Watch Groups'])
n('W4','Deploy Rockets in Eastern Europe',44.5,1,50,['W0'],f='1976.05.01',tag='lever',fx=['The SS-20 forward: SOV_AND.13 to the USA'],was=['SOV_Andropov: Deploy Rockets in Eastern Europe'],lk=[['Sends','SOV_AND.13 to USA']])
n('W10','Samantha Smith',42,2,35,['W1'],f='1982.12.01',tag='lever',fx=['Publish the letter and invite her (real)'],was=['SOV_Andropov: Publish Samantha Smith\'s Letter'],lk=[['Fires','SOV_SamanthaSmith.2']])
n('W8','Open Geneva Talks on IRBMs',43.25,2,35,['W1','W4'],f='1981.11.30',tag='initiative',fx=['Needs Helsinki and the rockets: talk from strength (SOV_AND.10)'],was=['SOV_Andropov: Open Geneva Talks on IRBMs in Europe'],lk=[['Sends','SOV_AND.10']])
n('W7','Operation RYaN',44.5,2,50,['W4'],f='1981.05.01',tag='lever',fx=['Andropov\'s real programme to detect a first strike'],was=['New'])
n('W9a','Accords Signed',42.5,3,35,['W8'],ex=['W9b'],tag='choice',alt=1,fx=['Threat down'],was=['SOV_Andropov: Accords Signed'])
n('W9b','Talks Failed',43.5,3,35,['W8'],ex=['W9a'],tag='choice',hist=1,fx=['Threat up'],was=['SOV_Andropov: Talks Failed'])
n('W11','Korean Air Lines Flight 007',44.75,3,35,['W7'],f='1983.09.01',tag='lever',fx=['Admit or deny (real)'],was=['New'])
n('W12a','Able Archer: Stand Down',43.5,4,35,['W11','W9a|W9b'],ex=['W12b'],f='1983.11.07',tag='choice',hist=1,fx=['The war scare passes'],was=['New'])
n('W12b','Able Archer: Strike First?',44.5,4,35,['W11','W9a|W9b'],ex=['W12a'],f='1983.11.07',tag='choice',alt=1,fx=['Forces on alert: world tension up'],was=['New'])
n('W2','Operation Carlota',46.5,1,35,['W0'],f='1975.11.11',tag='initiative',fx=['Airlift for Cuban troops in Angola (real)'],was=['New'])
n('W3','The Ogaden War',47.5,1,35,['W0'],f='1977.07.13',tag='choice',fx=['Back Ethiopia (real) or Somalia'],was=['New'])
n('W5a','Intervene in Afghanistan',46,2,35,['W2|W3'],ex=['W5b'],f='1979.12.12',tag='choice',hist=1,fx=['AFGHANISTAN_SOV_WAR'],was=['SOV_Brezhnev: The Afghan Question'],lk=[['Sets','AFGHANISTAN_SOV_WAR']])
n('W5b','Leave Kabul to Itself',47,2,35,['W2|W3'],ex=['W5a'],f='1979.12.12',tag='choice',alt=1,fx=['Advisers only'],was=['New'])
n('W17','The Internationalist Duty',48.25,2,50,['W2','W3'],tag='lever',fx=['Needs Angola and Ethiopia: Soviet-Cuban expeditionary doctrine'],was=['New'])
n('W16','The Limited Contingent',46,3,50,['W5a'],tag='lever',fx=['Army experience; Afghan war costs'],was=['SOV_Brezhnev: Inspect the Troops in Afganistan (SOV_Brezhnev_live)'])
n('W20','Arms for the Sandinistas',47.5,3,35,['W17'],tag='initiative',fx=['Weapons through Cuba to Nicaragua'],was=['New'])
n('W13','Normalisation Talks with China',50,1,50,['W0'],tag='initiative',fx=['Keep Zhukov\'s alliance alive, or mend it'],was=['SOV_Andropov: Continue Normalization talks with the PRC'],lk=[['Sends','event to PRC']])
n('W6','Martial Law in Poland',51.5,1,35,['W0'],f='1981.12.13',tag='choice',fx=['Sets Solidarity_Crushed'],was=['SOV_Brezhnev: Answer the Polish Crisis'],lk=[['Sets','Solidarity_Crushed']])
n('W14','Hanoi or Beijing',50,2,35,['W13'],f='1979.02.17',tag='choice',fx=['The Sino-Vietnamese War: choose a side'],was=['New'])
n('W18','Comecon Discipline',51.5,2,50,['W6'],tag='lever',fx=['Bloc debts called in'],was=['SOV_Andropov: Increase Economic Assistance to the Warsaw Pact Countries (inverted)'])
n('W21','The Amur Border Treaty',49.5,3,50,['W14'],tag='initiative',fx=['The Zhenbao line settled with Beijing'],was=['SOV_Andropov: Prepare Arkhipov Delegation'],lk=[['Sends','event to PRC']])
n('W19','A Bloc without Illusions',50.75,3,50,['W14','W18'],tag='lever',fx=['Needs the China line and Poland settled: bloc stability'],was=['New'])
START, END = '1974.6.18', '1984.2.9'
ORDER = ('W0 P0 K0 K1 K2 K3 K1a K2b K3a W13 Q3 W1 R0 D1 W2 D2a C0 Q2 W4 Q5 C1 C2 C3 Q1 R1a R2 C4 C5 C6 W3 W17 K4 Q4 Q6 R3 R4 W20 C7b C9 Q9 Q8 R5 W14 W21 C8 Q11 R8 K6 W5a W16 Q7 W7 W8 W6 W9b W18 D3 W19 R9 W10 Q10 W11 W12a').split()
META = dict(
    out='andropov_tree_draft.html', title='Andropov Tree Draft',
    hero_h='Andropov after Zhukov, 1974 to 1984: discipline, reform and a new constitution',
    hero_p='From the team\'s leaders plan: when Zhukov dies the KGB inherits. Andropov reforms the economy and writes a new constitution, eight years before he did in reality, while confronting the West. The existing SOV_Andropov tree (the corruption cases, labour discipline, the economic experiment, the Hungarian model, Geneva and the rockets) is the base. Andropov dies on 9 February 1984; Chebrikov follows.',
    window='Soviet Union · National Focus', sub='Yu. V. Andropov · June 1974 to February 1984 · draft 1',
    nav=[['Plans', 0], ['Corruption', 22], ['The Committee', 26.5], ['The Constitution', 31], ['Reform', 36], ['Abroad', 42]],
    histx=22, first='K4', end_label='Andropov\'s death', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the default path against the dates',
    links_p='The existing SOV_Andropov decisions (anti-corruption campaign, the Shchelokov, Eliseevsky and Asian cases, Decrees 659 and 814, the small experiment) and events (SOV_AND.10 to .25, Samantha Smith) are reused. Real events stay: Helsinki, Angola, the SS-20, the Ogaden, Afghanistan, the Sino-Vietnamese War, Poland, RYaN, Geneva, KAL 007 and Able Archer.',
    moved_h='Left for other trees', moved_p='Not drafted here.',
    note='From the team\'s <code>Newtrees.drawio</code> and the existing <code>SOV_Andropov.txt</code>, with the 1974-84 calendar of SOV_Brezhnev and SOV_Ogarkov, 7 Dec 2026. The Constitution articles are proposals. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Andropov, 1974-1984 (clicked)', 22, 52]],
    branches=[['The Economic Experiment (1975-85)', 0, 9, 1], ['The Answer to NATO', 11, 20, 1], ['The Corruption Cases', 22.5, 25.5], ['The Committee', 27, 30], ['The New Constitution', 31.5, 35], ['Reform and Discipline', 36.5, 40.75], ['Europe and the USA', 42, 44.75], ['The Third World', 46, 48.25], ['China and the Bloc', 49.5, 51.5]],
    cols=53, split=0, foreign=[[42, 52]], inlay=[4.2, 21], rows=8,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>Corruption and the Constitution (proposed mechanics)</h3><small>Every clicked focus names what it moves</small>
<p><b>Corruption</b> uses the mod\'s existing value (<code>cwic_change_corruption</code>, as in SOV_Andropov). Each case and decision lowers it; printing the cases in Pravda lowers it faster at a cost in stability. Low corruption makes the experiment objectives cheaper to reach.</p>
<p><b>The New Constitution</b> is written article by article: the Party\'s role, labour collectives, the nationalities. It is adopted on 7 October 1977 (the real date) with the chosen articles, and those choices set what the reform branch can do: a State of Law and labour collectives open the market experiment sooner.</p>
<p><b>Andropov\'s death (9 Feb 1984):</b> SOV_ZKH.5 makes Chebrikov General Secretary (the plan: win any war, prepare a new generation).</p>'''))
