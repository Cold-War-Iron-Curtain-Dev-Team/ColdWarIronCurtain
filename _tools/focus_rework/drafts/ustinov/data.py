# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# Ustinov after Zhukov, 18 June 1974 (SOV_ZKH.3, first option) to his death on 20 December 1984 (SOV_ZKH.4: Ivashutin).
# Leaders plan (Newtrees.drawio): Dmitry Ustinov (1974-1984), FP Unenthusiastic Detente; goals: redirect the economy
# toward the military, prepare for any conflict with the USA. Then Pyotr Ivashutin (1984-1991).
# Built on the existing SOV_Ustinov tree (Kaganovich line): computerization, the KGB-Army centre, underground
# facilities, automation, anti-alcohol; and on the real 1974-84 calendar from SOV_Brezhnev and SOV_Andropov.
# ---------- THE MOBILISATION PLAN, 1976-1985 (objective plan) ----------
n('A0','The Mobilisation Plan',4.5,0,0,tag=O,obj=[['Ustinov in power',1,1]],fx=['Always bypassed: the plan\'s first goal, the economy redirected toward the military'],was=['SOV_Ustinov: The New Soviet Landforces, The New Soviet Airforce'])
n('AR','Rocket Forces',0.5,1,0,['A0'],tag=O,obj=[['ICBMs',200,800]],fx=['Strategic forces bonus'],was=['SOV_Ustinov: Update Missiles Algorithms'])
n('AN','The Ocean Navy',2.5,1,0,['A0'],tag=O,obj=[['Submarines',250,320]],fx=['Naval doctrine bonus'],was=['SOV_Ogarkov: Project 1144, Project 971'])
n('AA','Air Power',4.5,1,0,['A0'],tag=O,obj=[['Fighters',6000,9000]],fx=['Air doctrine bonus'],was=['SOV_Ogarkov: Expand upon the MiG Project 33'])
n('AG','The Ground Forces',6.5,1,0,['A0'],tag=O,obj=[['Main battle tanks',20000,40000]],fx=['Armour bonus'],was=['SOV_Ustinov: The New Soviet Landforces'])
n('AU','Underground Russia',8.5,1,0,['A0'],tag=O,obj=[['Underground factories (focuses)',0,3]],fx=['Industry survives a first strike'],was=['SOV_Ustinov: Start Underground Facility No. 1, 2 and 3'])
n('AR1','The SS-18',0,2,0,['AR'],tag=O,obj=[['Nuclear warheads',2000,6000]],fx=['Parity'],was=['New'])
n('AR2','The SS-20 Pioneer',1,2,0,['AR'],tag=O,obj=[['Deploy the SS-20 (focus)',0,1]],fx=['Theatre nuclear superiority in Europe'],was=['SOV_Andropov: Deploy Rockets in Eastern Europe'])
n('AN1','The Kiev Carriers',2,2,0,['AN'],tag=O,obj=[['Carriers',0,4]],fx=['Carrier doctrine'],was=['SOV_Ogarkov: Project 11780'])
n('AN2','The Typhoon',3,2,0,['AN'],tag=O,obj=[['Submarine-launched missiles',400,900]],fx=['Second strike at sea'],was=['SOV_Ogarkov: Project 971'])
n('AA1','The Su-27 and MiG-29',4,2,0,['AA'],tag=O,obj=[['Multirole fighters',0,1500]],fx=['Fighter bonus'],was=['SOV_Ogarkov: Expand upon the MiG Project 33'])
n('AA2','The Tu-160',5,2,0,['AA'],tag=O,obj=[['Strategic bombers',0,100]],fx=['Bomber bonus'],was=['SOV_Ustinov: Invest in the Sukhoi T-4'])
n('AG1','The T-80',6,2,0,['AG'],tag=O,obj=[['Main battle tanks',20000,50000]],fx=['Armour bonus'],was=['SOV_Ustinov: Begin production of the Obiekt 785 and T-95'])
n('AG2','The BMP-2 and the Drones',7,2,0,['AG'],tag=O,obj=[['Military drones adopted (focus)',0,1]],fx=['Recon bonus'],was=['SOV_Ustinov: Generalize the use of Military Drones'])
n('AU1','Facility No. 1, Moscow',8,2,0,['AU'],tag=O,obj=[['Facility No. 1 built (focus)',0,1]],fx=['Offsite arms factory'],was=['SOV_Ustinov: Start Underground Facility No. 1 Construction in Moscow'])
n('AU2','Facilities No. 2 and 3, the Urals',9,2,0,['AU'],tag=O,obj=[['Facilities No. 2 and 3 built (focus)',0,2]],fx=['Offsite arms factories'],was=['SOV_Ustinov: Start Underground Facility No. 2 Construction in Urals'])
n('AZ','Ready for Any Conflict',4.5,3,0,['AR1','AR2','AN1','AN2','AA1','AA2','AG1','AG2','AU1','AU2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['The plan\'s second goal: Readiness up; Ivashutin inherits a ready army'],was=['New'])
# ---------- GUNS FIRST: THE TENTH AND ELEVENTH PLANS ----------
n('B0','Guns First',15.5,0,0,tag=O,obj=[['Tenth Plan in force (1976)',0,1]],fx=['Always bypassed; every objective raises the Defence Burden less than the clicked tree does'],was=['SOV_Brezhnev: Tenth Five Year Plan, Eleventh Five Year Plan'])
n('BD','Defence Industry',11.5,1,0,['B0'],tag=O,obj=[['Military factories',120,180]],fx=['Burden +5'],was=['SOV_Ustinov: Applications of Cybernetics and Automation to Heavy Industry'])
n('BC','Computers',13.5,1,0,['B0'],tag=O,obj=[['Computerization (existing variable)',0.1,0.4]],fx=['Research speed'],was=['SOV_Ustinov: Begin Distributing Computers in Administrations'])
n('BB','The BAM',15.5,1,0,['B0'],tag=O,obj=[['Infrastructure in states 561 and 566',3,8]],fx=['Siberian supply'],was=['SOV_Brezhnev: BAM Construction Project'])
n('BE','Oil and Gas',17.5,1,0,['B0'],tag=O,obj=[['Oil extracted',950,1300]],fx=['Hard currency to pay for grain'],was=['SOV_Brezhnev: Strengthen the Siberian Oil and Gas Industry'])
n('BF','Bread',19.5,1,0,['B0'],tag=O,obj=[['Agro-industrial complexes',560,650]],fx=['Burden -5'],was=['SOV_Brezhnev: The Food Programme'])
n('BD1','Dual-Purpose Factories',11,2,0,['BD'],tag=O,obj=[['Dual-purpose computer production (focus)',0,1]],fx=['Civilian goods from defence plants: Burden -5'],was=['SOV_Ustinov: Double-Purpose Computer Production'])
n('BD2','Robots on the Line',12,2,0,['BD'],tag=O,obj=[['Industry prepared for robotics (focus)',0,1]],fx=['Production efficiency'],was=['SOV_Ustinov: Prepare Industry for robotics'])
n('BC1','EGSVT',13,2,0,['BC'],tag=O,obj=[['EGSVT expanded (focus)',0,1]],fx=['Planning speed'],was=['SOV_Ustinov: Expand EGSVT network to Lower level management'])
n('BC2','Zelenograd',14,2,0,['BC'],tag=O,obj=[['Office parks in Moscow (state 219)',6,10]],fx=['Electronics research'],was=['SOV_Ustinov: Expand Zelenograd Microprocessors Industrial Park'])
n('BB1','The Eastern Line',15,2,0,['BB'],tag=O,obj=[['Infrastructure in state 561',3,5]],fx=['Supply to the Chinese border'],was=['SOV_Brezhnev: Reinforce the Baikal-Amur Mainline'])
n('BB2','The KamAZ Trucks',16,2,0,['BB'],tag=O,obj=[['Factories in state 249',3,6]],fx=['Motorised bonus'],was=['SOV_Brezhnev: Expand KamAZ Truck Production'])
n('BE1','The Urengoy Field',17,2,0,['BE'],tag=O,obj=[['Oil from Tyumen (state 403)',40,80]],fx=['Fuel'],was=['SOV_Brezhnev: The Urengoy Pipeline Deal'])
n('BE2','Rare Earths',18,2,0,['BE'],tag=O,obj=[['Rare earth deposits worked (focus)',0,1]],fx=['Electronics materials'],was=['SOV_Ustinov: Launch Large Rare Earths Excavation Program'])
n('BF1','Computerised Crops',19,2,0,['BF'],tag=O,obj=[['Computerised crop management (focus)',0,1]],fx=['Food'],was=['SOV_Ustinov: Experimental computerized crop management'])
n('BF2','Grain from Argentina',20,2,0,['BF'],tag=O,obj=[['Not dependent on US grain',0,1]],fx=['Burden -5'],was=['SOV_Brezhnev: Compensate for the Grain Embargo'])
n('BZ','Review the Eleventh Plan',15.5,3,0,['BD1','BD2','BC1','BC2','BB1','BB2','BE1','BE2','BF1','BF2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Burden -15'],was=['SOV_Ustinov: Analyse the Ninth Five Year Plan'])
# ---------- CLICKED TREE (wide: parallel lines that cross and merge) ----------
n('EV0','Zhukov Dies: Ustinov Elected',28.25,0,0,tag='event',kind='event',fx=['SOV_ZKH.3, first option, 18 Jun 1974','Opens the Defence Burden (30) and Readiness (2 of 5)'],was=['SOV_ZKH.3'])
n('U1','The Defence Council Rules',28.25,1,35,['EV0'],tag='unlock',fx=['Marshals and ministers decide together: Burden +5'],was=['SOV_Ustinov: Ustinov\'s Union'])
# The economy redirected
n('E1','Redirect the Economy',23.75,1,35,['U1'],tag='unlock',fx=['The plan\'s first goal: Burden +5, military production up'],was=['Plan: Redirect Economy toward the Military'])
n('E2a','Mobilisation Capacity in Every Factory',22.5,2,50,['E1'],ex=['E2b'],tag='choice',hist=1,fx=['Civilian plants keep war lines idle: Burden +5'],was=['New'])
n('E2b','A Separate Defence Economy',23.5,2,50,['E1'],ex=['E2a'],tag='choice',alt=1,fx=['Closed cities and their own supply: Burden +10, Readiness +1'],was=['New'])
n('E4','Grain for Gold',25,2,35,['E1'],f='1975.10.20',tag='lever',fx=['The 1975 harvest fails (real): imports from America, Burden -5'],was=['SOV_Brezhnev: Increase Grain Imports'])
n('E3','The Military-Industrial Commission',23,3,50,['E2a|E2b'],tag='lever',fx=['The VPK sets the plan\'s priorities: military factory output up'],was=['SOV_Ustinov: Applications of Cybernetics and Automation to Heavy Industry'])
n('E7','Oil for Hard Currency',25,3,35,['E4'],tag='lever',fx=['Pay for grain and machines with Siberian oil: Burden -5'],was=['SOV_Brezhnev: Increase Oil Production'])
n('E5','The 1979 Planning Decree',23,4,35,['E3'],f='1979.07.12',tag='lever',fx=['Real decree: planning speed up'],was=['SOV_Brezhnev: The 1979 Planning Decree'])
n('E8','Western Machines for the Defence Plants',24.5,4,50,['E3','E7'],tag='lever',fx=['Needs the VPK and oil money: licences bought, research up'],was=['SOV_Ustinov: Study Western Scientific Field'])
n('E9','Consumer Lines in Defence Plants',25.25,5,50,['E8'],tag='lever',fx=['Televisions and fridges from the missile works: Burden -5'],was=['SOV_Brezhnev: Convert Defence Plants to Consumer Lines'])
n('E6','Combat the Shadow Economy',23.75,5,50,['E5','E8'],tag='lever',fx=['Burden -5'],was=['SOV_Brezhnev: Combat the Shadow Economy'])
# The Defence Council state
n('U2','The XXV Congress',27,2,50,['U1'],f='1976.02.24',tag='lever',fx=['The Tenth Plan: guns first'],was=['SOV_Ustinov: XXIVth CPSU Congress (SOV_UST.1)'])
n('U3','Ogarkov to the General Staff',28.25,2,35,['U1'],f='1977.01.08',tag='lever',fx=['Real appointment: Readiness +1'],was=['SOV_Ogarkov tree as the General Staff'])
n('U10','The Andropov Question',29.5,2,35,['U1'],tag='lever',fx=['Opens the choice on the KGB'],was=['SOV_Ustinov: Decide on a new KGB chairman (SOV_UST.5)'])
n('U4','The 1977 Constitution',27,3,50,['U2'],f='1977.10.07',tag='lever',fx=['Defence of the socialist fatherland a duty of every citizen: war support up'],was=['SOV_Brezhnev: The New Soviet Constitution'])
n('U5a','Leave Andropov at the KGB',29,3,35,['U10'],ex=['U5b'],tag='choice',alt=1,fx=['A rival close to power: KGB efficiency up'],was=['New'])
n('U5b','Chebrikov for the KGB',30,3,35,['U10'],ex=['U5a'],tag='choice',hist=1,fx=['Andropov retired to the Central Committee'],was=['SOV_Ustinov: Decide on a new KGB chairman (SOV_UST.5)'])
n('U8','Ivashutin\'s GRU',28,4,35,['U3','U5a|U5b'],tag='lever',fx=['Needs Ogarkov and the KGB settled: the plan\'s heir rises'],was=['Plan: Pyotr Ivashutin'])
n('U6','The XXVI Congress',27,4,50,['U4'],f='1981.02.23',tag='lever',fx=['The Eleventh Plan'],was=['SOV_Ustinov: XXVth CPSU Congress (SOV_UST.6)'])
n('U11','Marshals in the Politburo',29.5,4,35,['U5a|U5b'],tag='lever',fx=['Army calmed; Party irritated'],was=['New'])
n('U7','Clean the Party of Reformists',27,5,50,['U6','U11'],tag='lever',fx=['Needs the Congress and the marshals: Burden +5, stability up'],was=['SOV_Ustinov: Clean the Communist Party of Reformists (SOV_UST.3)'])
n('U9','Behind Comrade Ustinov',28.75,5,35,['U8','U11'],tag='lever',fx=['Needs the GRU heir and the marshals: strong party discipline'],was=['SOV_Ustinov: Behind Comrade Ustinov\'s Communist Future'])
n('EVD','Ustinov Dies',28,6,0,['U7|U9'],tag='event',kind='event',fx=['20 Dec 1984 (his real date): SOV_ZKH.4, Ivashutin'],was=['SOV_ZKH.4'])
# The military-industrial complex (from SOV_Ustinov)
n('I1','The KGB-Army Information Centre',33,1,50,['U1'],tag='unlock',fx=['Computerization up'],was=['SOV_Ustinov: Joint KGB-Army Information and Analytics Centre'])
n('I2','Start Facility No. 1',31.5,2,50,['I1'],tag='lever',fx=['Underground arms factory under Moscow: Burden +5'],was=['SOV_Ustinov: Start Underground Facility No. 1'])
n('I4','Military Drones',33,2,50,['I1'],tag='lever',fx=['The Tupolev Voron and recon drones'],was=['SOV_Ustinov: Generalize the use of Military Drones'])
n('I10','Begin Planning Akademset',34.5,2,35,['I1'],tag='lever',fx=['The academic computer network: computerization up'],was=['SOV_Ustinov: Begin Planning Project Akademset'])
n('I3','Facilities No. 2 and 3',31.5,3,50,['I2'],tag='lever',fx=['Two more in the Urals: Burden +5'],was=['SOV_Ustinov: Start Underground Facility No. 2 and 3'])
n('I5','Double-Purpose Computer Production',33.5,3,50,['I4','I10'],tag='lever',fx=['Needs drones and the network: Burden -5, computerization up'],was=['SOV_Ustinov: Double-Purpose Computer Production'])
n('I6a','Automate Heavy Industry',32,4,50,['I3|I5'],ex=['I6b'],tag='choice',hist=1,fx=['Burden +10; military production up'],was=['SOV_Ustinov: Focus Automation efforts on Heavy Industry'])
n('I6b','Automate Consumer Goods',33,4,50,['I3|I5'],ex=['I6a'],tag='choice',alt=1,fx=['Burden -10; People content'],was=['SOV_Ustinov: Focus Automation efforts on Consumer Goods'])
n('I7','Expand EGSVT to Lower Management',34.5,4,50,['I5'],tag='lever',fx=['Computerization up'],was=['SOV_Ustinov: Expand EGSVT network to Lower level management'])
n('I8','Real-Time Troop Monitoring',32.5,5,35,['I6a|I6b','I7'],tag='lever',fx=['Needs automation and the network: Readiness +1'],was=['SOV_Ustinov: Equip Military High Command with Real time troops Monitoring'])
n('I9','The Reconnaissance-Strike Complex',34,5,50,['I7','U3'],tag='lever',fx=['Needs the network and Ogarkov: Readiness +1'],was=['SOV_Ogarkov: Antimissile Defence Theory'])
# The home front
n('H1','The New Soviet Man',37.5,1,35,['U1'],tag='unlock',fx=['Discipline and patriotism'],was=['SOV_Ustinov: Emphasize on the New Soviet Man Idea'])
n('H2a','The Anti-Alcohol Campaign',36,2,50,['H1'],ex=['H2b'],tag='choice',alt=1,fx=['Budget hole: Burden +5, productivity up'],was=['SOV_Ustinov: Begin Anti Alcohol Campaigns'])
n('H2b','Partial Prohibition in the Worst Regions',37,2,35,['H1'],ex=['H2a'],tag='choice',hist=1,fx=['Smaller cost'],was=['SOV_Ustinov: Partial Prohibition in regions most affected by alcoholism'])
n('H3','Military Training in Schools',38.5,2,35,['H1'],tag='lever',fx=['War support up'],was=['SOV_Ustinov: Update School Curricula'])
n('H7','Expand Soviet Healthcare',36.5,3,50,['H2a|H2b'],tag='lever',fx=['Manpower; People calmed'],was=['SOV_Ustinov: Expand Soviet Healthcare services'])
n('H4','Civil Defence Drills',38.5,3,35,['H3'],tag='lever',fx=['Readiness +1'],was=['New'])
n('H5','Exile Sakharov to Gorky',36.5,4,35,['H7|H4'],f='1980.01.22',tag='lever',fx=['Real date: dissent silenced, Western opinion down'],was=['SOV_Brezhnev: Crackdown on Intellectual Dissent'])
n('H6','The Moscow Olympics',38,4,50,['H4','H7'],f='1980.07.19',tag='lever',fx=['Needs the drills and the clinics: the boycott shrinks if Moscow stayed out of Afghanistan'],was=['SOV_Brezhnev: Open the Moscow Olympics'])
# Abroad: three regions under one line
n('W0','Unenthusiastic Détente',45.5,0,35,['EV0'],tag='unlock',fx=['Talks only from strength'],was=['Plan: FP Unenthusiastic Detente'])
n('W1','The Helsinki Final Act',40.5,1,35,['W0'],f='1975.08.01',tag='choice',fx=['Sign for the borders, ignore Basket Three'],was=['SOV_Brezhnev: Basket Three Commitments'])
n('W3','Deploy the SS-20',42,1,50,['W0'],f='1976.05.01',tag='lever',fx=['Readiness +1; NATO answers with the double-track decision'],was=['SOV_Andropov: Deploy Rockets in Eastern Europe (SOV_AND.13)'])
n('W5','SALT II',43.5,1,35,['W0'],f='1979.06.18',tag='choice',fx=['Sign in Vienna (real) or refuse'],was=['SOV_Brezhnev: Negotiate SALT II'])
n('W9','Operation RYaN',42,2,50,['W3'],f='1981.05.01',tag='lever',fx=['Watch for a Western first strike: Readiness +1'],was=['New'])
n('W10','The Euromissile Talks',43.5,2,35,['W5','W3'],f='1981.11.30',tag='initiative',fx=['Needs SALT and the SS-20: Geneva from strength'],was=['SOV_Andropov: Open Geneva Talks on IRBMs (SOV_AND.10)'],lk=[['Sends','SOV_AND.10 to USA']])
n('W13','The Grain Embargo',40.5,2,35,['W1'],f='1980.01.04',tag='lever',fx=['Carter\'s embargo (real): opens Grain from Argentina'],was=['SOV_Brezhnev: Compensate for the Grain Embargo'])
n('W11','Korean Air Lines Flight 007',41.5,3,35,['W9'],f='1983.09.01',tag='lever',fx=['Air defence shoots down the airliner: admit or deny'],was=['New'])
n('W12a','Able Archer: Stand Down',42.5,4,35,['W11','W10'],ex=['W12b'],f='1983.11.07',tag='choice',hist=1,fx=['Wait out the NATO exercise'],was=['New'])
n('W12b','Able Archer: Full Alert',43.5,4,35,['W11','W10'],ex=['W12a'],f='1983.11.07',tag='choice',alt=1,fx=['Readiness to 5, world tension up'],was=['New'])
n('W2','Operation Carlota',45,1,35,['W0'],f='1975.11.11',tag='initiative',fx=['Soviet airlift for Cuban troops in Angola (real)'],was=['New'],lk=[['Sends','event to Cuba and Angola']])
n('W4','The Ogaden War',46,1,35,['W0'],f='1977.07.13',tag='choice',fx=['Back Ethiopia (real) or Somalia'],was=['New'])
n('W7a','Intervene in Afghanistan',45,2,35,['W2|W4'],ex=['W7b'],f='1979.12.12',tag='choice',hist=1,fx=['Ustinov pushed for it in reality: AFGHANISTAN_SOV_WAR, Burden +10'],was=['SOV_Brezhnev: The Afghan Question'],lk=[['Sets','AFGHANISTAN_SOV_WAR']])
n('W7b','Aid Kabul, No Troops',46,2,35,['W2|W4'],ex=['W7a'],tag='choice',alt=1,f='1979.12.12',fx=['Advisers only'],was=['New'],lk=[['Reads','AFG_Revolution events']])
n('W17','Bases in Ethiopia and Angola',47.25,2,50,['W2','W4'],tag='lever',fx=['Needs both wars won: naval bases on two oceans, Readiness +1'],was=['New'])
n('W14','The Iran-Iraq War',45.5,3,35,['W7a|W7b'],f='1980.09.22',tag='choice',fx=['Arm Iraq (real, from 1982) or stay out'],was=['New'])
n('W15','Arms for the Sandinistas',47,3,35,['W17'],tag='initiative',fx=['Weapons through Cuba to Nicaragua'],was=['New'],lk=[['Sends','event to Nicaragua']])
n('W6a','Hanoi or Beijing: Hanoi',49,1,35,['W0'],ex=['W6b'],f='1979.02.17',tag='choice',hist=1,fx=['The Sino-Vietnamese War: stand by Vietnam; Zhukov\'s Chinese alliance breaks'],was=['New'])
n('W6b','Hanoi or Beijing: Beijing',50,1,35,['W0'],ex=['W6a'],f='1979.02.17',tag='choice',alt=1,fx=['Keep the Chinese alliance; Vietnam opinion down'],was=['Zhukov: Restore the Sino-Soviet Alliance'])
n('W8','Martial Law in Poland',51.5,1,35,['W0'],f='1981.12.13',tag='choice',fx=['Jaruzelski acts or Soviet troops do: sets Solidarity_Crushed'],was=['SOV_Brezhnev: Answer the Polish Crisis'],lk=[['Sets','Solidarity_Crushed']])
n('W18','Cam Ranh Bay',49,2,35,['W6a'],tag='lever',alt=0,fx=['A Pacific naval base in Vietnam (real, 1979)'],was=['New'])
n('W19','The Border Garrison',50,2,50,['W6a|W6b'],tag='lever',fx=['Divisions on the Chinese border, or brought home'],was=['New'])
n('W20','Pact Armies on Alert',51.5,2,50,['W8'],tag='lever',fx=['Readiness +1'],was=['New'])
n('W21','A Ring of Allies',50.25,3,50,['W19','W20'],tag='lever',fx=['Needs the border and the Pact settled: Readiness +1'],was=['New'])
START, END = '1974.6.18', '1984.12.20'
ORDER = ('W0 U1 E1 E2a E3 H1 H2b H7 H3 H4 W1 I1 E4 W2 U10 U2 W3 I2 I4 I10 E7 U5b U3 I3 I5 E8 W4 W17 U4 W15 U8 U11 I6a I7 E9 U9 I8 I9 W6a W18 W19 W5 E5 E6 W7a W13 H5 H6 W14 U6 W9 U7 W10 W8 W20 W21 W11 W12a').split()
META = dict(
    out='ustinov_tree_draft.html', title='Ustinov Tree Draft',
    hero_h='Ustinov after Zhukov, 1974 to 1984: guns first, ready for any war',
    hero_p='From the team\'s leaders plan: when Zhukov dies the defence industry inherits. Ustinov redirects the economy toward the military and prepares for any conflict with the USA, built on the existing SOV_Ustinov tree (underground factories, automation, the KGB-Army centre, computers). Every choice moves the Defence Burden against Readiness. Ustinov dies on 20 December 1984; Ivashutin follows.',
    window='Soviet Union · National Focus', sub='D. F. Ustinov · June 1974 to December 1984 · draft 1',
    nav=[['Plans', 0], ['Economy', 22], ['Defence Council', 26.5], ['Military industry', 31], ['Home front', 35.5], ['Abroad', 40]],
    histx=22, first='U4', end_label='Ustinov\'s death', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the default path against the dates',
    links_p='Real events stay and are answered: Helsinki, Angola, the SS-20, the Ogaden, SALT II, the Sino-Vietnamese War (a hard choice after Zhukov\'s Chinese alliance), Afghanistan, Poland, Operation RYaN, Geneva, KAL 007 and Able Archer. SOV_ZKH.3 and SOV_ZKH.4 frame the tree.',
    moved_h='Left for other trees', moved_p='Not drafted here.',
    note='From the team\'s <code>Newtrees.drawio</code> and the existing <code>SOV_Ustinov.txt</code>, with the 1974-84 calendar of SOV_Brezhnev and SOV_Andropov, 7 Dec 2026. The Defence Burden and Readiness are proposals. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Ustinov, 1974-1984 (clicked)', 22, 52]],
    branches=[['The Mobilisation Plan (1976-85)', 0, 9, 1], ['Guns First: Tenth and Eleventh Plans', 11, 20, 1], ['The Economy Redirected', 22.5, 25.25], ['The Defence Council State', 27, 30], ['The Military-Industrial Complex', 31.5, 34.5], ['The Home Front', 36, 38.5], ['NATO and the USA', 40.5, 43.5], ['The Third World', 45, 47.25], ['China and the Pact', 49, 51.5]],
    cols=53, split=0, foreign=[[40.5, 52]], inlay=[4.2, 21], rows=8,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>The Defence Burden and Readiness (proposed mechanics)</h3><small>Two meters shown in the tree; every clicked focus names what it moves</small>
<p><b>Defence Burden</b> (0 to 100, opens at 30): the share of the economy the military takes. It rises with the underground factories, heavy-industry automation, the anti-alcohol budget hole and Afghanistan, and falls with dual-purpose production, consumer automation and the bread objectives. Above 50, consumer goods fall and the People grow restless (monthly stability); above 70, the CWIC stagflation and fiscal-crisis triggers come early.</p>
<p><b>Readiness</b> (1 to 5, opens at 2): how ready the Union is for war with the USA. It rises with Ogarkov, the SS-20, Operation RYaN, civil defence, troop monitoring and the Mobilisation Plan. At Able Archer, full alert sets it to 5 and raises world tension.</p>
<p><b>Ustinov\'s death (20 Dec 1984):</b> SOV_ZKH.4 makes Ivashutin General Secretary (the plan: modernise the army, win any war). He inherits both meters.</p>'''))
