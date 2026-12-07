# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# Zhukov's Union: the coup against Beria at the XXI Congress (Jan 1959) to Zhukov's death (18 Jun 1974).
# From the team's leaders plan (Newtrees.drawio): Zhukov 1958-61 (Temporary Isolation; purge Beriaites, prepare
# party elections), then either "Zhukov is elected General Secretary" (1961-74: Unenthusiastic Detente; restore
# Soviet power projection, restore relations with China; then Ustinov or Andropov) or a neo-Stalinist coup
# (Polina Zhemchuzhina, 1961-70). The existing SOV_ZKH events (elections, deaths, successors) are wired in.
# Parallels from SOV_Khruschev (1957-64), SOV_Brezhnev (1964-), the Khrushchev and 1950s military trees.
# ---------- RESTORE SOVIET POWER PROJECTION, 1959-1970 (objective plan) ----------
n('A0','Restore Soviet Power Projection',4.5,0,0,tag=O,obj=[['Zhukov in power',1,1]],fx=['Always bypassed; Zhukov\'s goal from the leaders plan','Each theme names the real programme it continues'],was=['SOV_Khruschev: The Soviet Armed Forces'])
n('AR','The Strategic Rocket Forces',0.5,1,0,['A0'],tag=O,obj=[['ICBMs',10,120]],fx=['Founded 17 Dec 1959 in reality: nuclear tech bonus'],was=['New'])
n('AN','The Ocean-Going Fleet',2.5,1,0,['A0'],tag=O,obj=[['Submarines',180,250]],fx=['Naval doctrine bonus'],was=['SOV_Khruschev: The Soviet Navy'])
n('AV','Airborne and Air Transport',4.5,1,0,['A0'],tag=O,obj=[['Airborne divisions',7,10]],fx=['Paratrooper bonus'],was=['SOV_50s_Military: Expand the VDV'])
n('AG','The Ground Forces',6.5,1,0,['A0'],tag=O,obj=[['Main battle tanks in stock',4000,8000]],fx=['Armour bonus'],was=['SOV_Khruschev: The Soviet Army'])
n('AW','The Warsaw Pact Arsenal',8.5,1,0,['A0'],tag=O,obj=[['Pact members with Soviet equipment',2,6]],fx=['Bloc opinion up'],was=['New'])
n('AR1','The R-16 and R-9',0,2,0,['AR'],tag=O,obj=[['ICBMs',10,60]],fx=['Second-strike capacity'],was=['New'])
n('AR2','Hardened Silos',1,2,0,['AR'],tag=O,obj=[['Nuclear warheads',300,1500]],fx=['Parity with the USA'],was=['New'])
n('AN1','Project 627 and 667',2,2,0,['AN'],tag=O,obj=[['Nuclear submarines',8,40]],fx=['SLBM bonus'],was=['SOV_Khruschev: Project 627 Kit'])
n('AN2','Gorshkov\'s Surface Fleet',3,2,0,['AN'],tag=O,obj=[['Cruisers and destroyers',60,90]],fx=['Opens the Mediterranean Squadron focus'],was=['SOV_Khruschev: Kolin Class Destroyer, Groznyy Class Cruiser'])
n('AV1','Margelov\'s Airborne',4,2,0,['AV'],tag=O,obj=[['Airborne divisions',7,9]],fx=['Air assault doctrine'],was=['SOV_50s_Military: Expand the VDV'])
n('AV2','The An-12 and An-22',5,2,0,['AV'],tag=O,obj=[['Transport planes',300,600]],fx=['Air supply range'],was=['New'])
n('AG1','The T-62 and the AKM',6,2,0,['AG'],tag=O,obj=[['Infantry equipment in stock',100000,300000]],fx=['Infantry weapons bonus'],was=['SOV_Khruschev: Adopt the AKM, Invest in the T55'])
n('AG2','The BMP',7,2,0,['AG'],tag=O,obj=[['Mechanised equipment in stock',500,4000]],fx=['Mechanised bonus'],was=['SOV_Khruschev: The BMP'])
n('AW1','Joint Exercises',8,2,0,['AW'],tag=O,obj=[['Pact exercises held (decision)',0,3]],fx=['Pact members\' army experience'],was=['New'])
n('AW2','Groups of Forces Abroad',9,2,0,['AW'],tag=O,obj=[['Divisions stationed in the Pact',20,30]],fx=['Bloc stability'],was=['New'])
n('AZ','Power Projection Restored',4.5,3,0,['AR1','AR2','AN1','AN2','AV1','AV2','AG1','AG2','AW1','AW2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Army experience; superpower prestige','Read at Zhukov\'s death: a strong record favours Ustinov'],was=['New'])
# ---------- THE SEVEN-YEAR AND EIGHTH PLANS, 1959-1970 ----------
n('B0','The Seven-Year and Eighth Plans',15.5,0,0,tag=O,obj=[['Seven-Year Plan in force (1959)',1,1]],fx=['Always bypassed; Beria\'s Seven-Year Plan is kept, then the Eighth Plan (1966)'],was=['SOV_Khruschev: Seventh Five-Year Plan','SOV_Brezhnev: Eighth Five Year Plan'])
n('BC','Big Chemistry',11.5,1,0,['B0'],tag=O,obj=[['Synthetic refineries',10,20]],fx=['Fertiliser and plastics'],was=['SOV_Khruschev: Focus on the Chemical Industry'])
n('BE','Gas and Power',13.5,1,0,['B0'],tag=O,obj=[['Power plants',150,220]],fx=['Energy'],was=['SOV_Khruschev: Expand Hydroelectric Power Grid'])
n('BH','Housing',15.5,1,0,['B0'],tag=O,obj=[['Housing (public services level)',8,12]],fx=['People content'],was=['SOV_Khruschev: Develop Residential Buildings'])
n('BA','Grain',17.5,1,0,['B0'],tag=O,obj=[['Agro-industrial complexes',450,560]],fx=['Food'],was=['SOV_Khruschev: Expand Fertilizer Production'])
n('BS','Space',19.5,1,0,['B0'],tag=O,obj=[['Space research completed',2,8]],fx=['Prestige'],was=['SOV_Khruschev: Accelerate the Space Race'])
n('BC1','The Fertiliser Plants',11,2,0,['BC'],tag=O,obj=[['Agro-industrial complexes in state 260',1,4]],fx=['Food'],was=['SOV_Khruschev: Expand Fertilizer Production'])
n('BC2','Plastics for the Home',12,2,0,['BC'],tag=O,obj=[['Consumer industry level',1,3]],fx=['Consumer goods'],was=['SOV_Khruschev: Encourage Production of Cultural and Household Goods'])
n('BE1','Ukrainian Gas',13,2,0,['BE'],tag=O,obj=[['Oil and gas in Ukraine',4,12]],fx=['Fuel'],was=['SOV_Khruschev: Increase Natural Gas Production in Ukraine'])
n('BE2','Novovoronezh and Beloyarsk',14,2,0,['BE'],tag=O,obj=[['Nuclear power plants',0,2]],fx=['Power'],was=['SOV_Khruschev: Commission Novovoronezh and Beloyarsk Nuclear'])
n('BH1','Housing for Officers',15,2,0,['BH'],tag=O,obj=[['Housing in military districts',2,6]],fx=['Army content'],was=['New'])
n('BH2','The Kiev Metro',16,2,0,['BH'],tag=O,obj=[['Infrastructure in Kiev',3,5]],fx=['Ukrainian opinion up'],was=['SOV_Khruschev: Commission the Kiev Metro'])
n('BA1','Virgin Lands Kept',17,2,0,['BA'],tag=O,obj=[['Farms in Kazakhstan',40,60]],fx=['Grain'],was=['SOV_Khruschev: Development of Virgin and Fallow Lands'])
n('BA2','Pensions on the Farm',18,2,0,['BA'],tag=O,obj=[['Kolkhoz pensions (focus)',0,1]],fx=['Rural content'],was=['SOV_Khruschev: Establish Pensions for Collective Farmers'])
n('BS1','Vostok and Voskhod',19,2,0,['BS'],tag=O,obj=[['Crewed flights',0,3]],fx=['Prestige'],was=['CWIC space events'])
n('BS2','The Lunar Programme',20,2,0,['BS'],tag=O,obj=[['Lunar missions',0,2]],fx=['Prestige'],was=['SOV_Khruschev_extended: Expand Zond for Lunar Flyby'])
n('BZ','Review the Eighth Plan',15.5,3,0,['BC1','BC2','BE1','BE2','BH1','BH2','BA1','BA2','BS1','BS2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['People and Party calmed; read at Zhukov\'s death'],was=['SOV_Khruschev_extended: Review 8th Five Years Plan'])
# ---------- CHAPTER 1: THE MILITARY GOVERNMENT, 1959-1961 ----------
n('EV0','Zhukov\'s Coup at the XXI Congress',30,0,0,tag='event',kind='event',fx=['sov_beria.2: two or more of Army, People and Party irritated at the XXI Congress (27 Jan 1959)','Beria is arrested in the hall; the Four Forces carry over'],was=['Beria tree: the coup check'])
n('J0','The Committee of National Salvation',30,1,35,['EV0'],tag='unlock',fx=['Zhukov chairs a provisional government until a congress elects a leader','Opens the Old Guard meter (0-3)'],was=['New'])
# Purge the Beriaites (the plan's first goal)
n('P1','Root Out MVD Influence',23.5,2,50,['J0'],tag='lever',fx=['MVD power to 1; Army calmed'],was=['Beria draft: Root Out MVD Influence'])
n('P2a','The Beria Trial',23,3,35,['P1'],ex=['P2b'],tag='choice',hist=1,fx=['Beria shot after a closed trial, as in 1953: Party calmed'],was=['SOV_Troika: Arrest Beria (Beria_Arriest.1)'],lk=[['Fires','Beria_Arriest.1']])
n('P2b','Exile Beria to Sukhumi',24,3,35,['P1'],ex=['P2a'],tag='choice',alt=1,fx=['Old Guard up; People calmed'],was=['New'])
n('P3','Cleanse Out Beria\'s Reign Legacy',23.5,4,50,['P2a|P2b'],tag='lever',fx=['Beria\'s portraits, cities and decrees undone'],was=['Beria draft: Cleanse Out Beria\'s Reign Legacy'])
n('P4','The KGB under Party Control',23.5,5,35,['P3'],tag='lever',fx=['Security split from the MVD (the real 1954 KGB): Party calmed'],was=['New'])
# The Army and the Party (Zhukov's real 1955-57 positions, which cost him his post in 1957)
n('A1','One-Man Command',26.5,2,50,['J0'],tag='lever',fx=['Commanders over commissars: Army calmed, Party irritated'],was=['SOV_Khruschev: Exclude Zhukov from Minister of Defence (inverted)'])
n('A2a','Abolish the Main Political Directorate',26,3,35,['A1'],ex=['A2b'],tag='choice',alt=1,fx=['Army calmed; Party irritated again'],was=['New'])
n('A2b','Keep the Political Officers',27,3,35,['A1'],ex=['A2a'],tag='choice',fx=['Party calmed'],was=['New'])
n('A3','The Truth about 1941',26.5,4,50,['A2a|A2b'],tag='lever',fx=['Stalin blamed for 1941 and the 1937 purge of the officers: Old Guard down, People calmed'],was=['Beria draft: Rehabilitate Tukhachevsky'])
n('A4','Spetsnaz and the GRU',26.5,5,35,['A3'],tag='lever',fx=['Special forces under the General Staff (real Zhukov plan, 1957)'],was=['New'])
# Revert and Restore (the outline's revert focuses)
n('R1','Revert Political Reforms',29.5,2,50,['J0'],tag='lever',fx=['Beria\'s reforms rolled back: Party calmed, People irritated'],was=['Beria draft: Revert Political Reforms'])
n('R2a','Partially Revert De-Stalinization',29,3,50,['R1'],ex=['R2b'],tag='choice',hist=1,fx=['Old Guard up; Army calmed'],was=['Beria draft: Partially Revert De-Stalinization'])
n('R2b','Keep the Condemnation of the Cult',30,3,35,['R1'],ex=['R2a'],tag='choice',alt=1,fx=['Old Guard down; People calmed'],was=['Beria tree: Condemn Stalin\'s Cult of Personality'])
n('R3a','Keep Korenizatsiya',29,4,35,['R2a|R2b'],ex=['R3b'],tag='choice',alt=1,fx=['Republic opinions up'],was=['Beria draft: nationalities branch'])
n('R3b','Russian Cadres for the Republics',30,4,35,['R2a|R2b'],ex=['R3a'],tag='choice',hist=1,fx=['Old Guard up; republic opinions down'],was=['New'])
# Prepare party elections (the plan's second goal)
n('E1','Promise Party Elections',33,2,35,['J0'],tag='lever',fx=['Party calmed'],was=['New'])
n('E2a','Army Delegates to the Congress',32.5,3,35,['E1'],ex=['E2b'],tag='choice',hist=1,fx=['Officers sit as delegates: Party irritated, Zhukov\'s vote safer'],was=['New'])
n('E2b','Open Delegate Elections',33.5,3,50,['E1'],ex=['E2a'],tag='choice',alt=1,fx=['People calmed; Old Guard up'],was=['SOV_Khruschev_extended: Electoral Reform Directive'])
n('E3','The Molotov Question',33,4,35,['E2a|E2b'],tag='choice',fx=['Readmit Molotov, Kaganovich and Zhemchuzhina (Old Guard up, Party calmed) or keep them out (Old Guard down) by event'],was=['SOV_Khruschev: Exclude Antiparty Group Members from Presidium'])
n('E4','The XXII Congress',30,6,35,['E3','P3'],f='1961.10.17',tag='lever',fx=['THE ELECTION (SOV_ZKH.1): Old Guard at 3, or at 2 with the Party irritated, elects Polina Zhemchuzhina','Otherwise Zhukov is elected General Secretary and chapter 2 loads'],was=['SOV_Khruschev: XXII CPSU Congress'],lk=[['Fires','SOV_ZKH.1']])
# Temporary isolation abroad, 1959-61
n('F0','Temporary Isolation',37.5,0,35,['EV0'],tag='unlock',fx=['Beria\'s détente suspended; summits refused'],was=['Plan: FP Temporary Isolation'])
n('F1','Let the Berlin Ultimatum Lapse',35.5,1,35,['F0'],f='1959.05.27',tag='lever',fx=['No separate treaty with the GDR yet'],was=['New'],lk=[['Reads','berlincrisis events']])
n('F2','The Berlin Wall',35.5,2,50,['F1'],f='1961.08.13',tag='choice',fx=['Back Ulbricht\'s wall or forbid it, by event'],was=['New'],lk=[['Answers','berlincrisis events']])
n('F3','The Havana Trade Agreement',36.5,1,35,['F0'],f='1960.02.13',tag='initiative',fx=['Sugar for oil with Castro (real, Feb 1960)'],was=['New'],lk=[['Sends','event to Cuba'],['Reads','cuba events']])
n('F4','The U-2 Incident',37.5,1,35,['F0'],f='1960.05.01',tag='lever',fx=['Powers shot down and tried: isolation deepens, war support up'],was=['New'])
n('F5','Keep the Advisers in China',38.5,1,50,['F0'],f='1960.07.16',tag='initiative',fx=['The experts stay (withdrawn in reality): no split, PRC opinion up'],was=['New'],lk=[['Feeds','PRC trees']])
n('F6','Back Lumumba',39.5,1,35,['F0'],f='1960.09.05',tag='initiative',fx=['Aircraft and advisers for the Congo'],was=['New'],lk=[['Reads','congo_mutiny events']])
n('F7','Gagarin',37.5,2,35,['F4'],f='1961.04.12',tag='lever',fx=['The first man in space (real): prestige'],was=['flavorsov.2'],lk=[['Reads','flavorsov.2']])
n('F8','One Command for the Pact',38.5,2,50,['F5'],tag='lever',fx=['Bloc armies under a Soviet marshal: Army calmed'],was=['New'])
n('ZP','The Neo-Stalinist Coup',31,7,0,['E4'],tag='event',kind='event',fx=['SOV_ZKH.1 second option: Polina Zhemchuzhina (1961-1970, Confrontation; rehabilitate Stalin); her tree is not drafted'],was=['Plan: Polina Zhemchuzhina'])
n('EVZ','Zhukov Elected General Secretary',29,7,0,['E4'],tag='event',kind='event',fx=['SOV_ZKH.1 first option; chapter 2 loads'],was=['Plan: Zhukov is elected General Secretary'])
# ---------- CHAPTER 2: ZHUKOV'S UNION, 1961-1974 ----------
n('C0','Zhukov\'s Union',50,0,35,f='1961.11.30',tag='unlock',fx=['Chapter 2 root (tree swap after the election)'],was=['Plan: Georgy Zhukov 1961-1974'])
n('K1','A Government of Professionals',44.5,1,50,['C0'],tag='lever',fx=['Officers and engineers in the ministries: Party irritated'],was=['New'])
n('K2','The Novocherkassk Price Rise',44,2,35,['K1'],f='1962.06.01',tag='choice',fx=['Real meat and butter price rise: the army fires or refuses, by event'],was=['SOV_Khruschev: Push for Increase in Meat Production'])
n('K3','Victory Day, a Holiday',45,2,35,['K1'],f='1965.05.09',tag='lever',fx=['20th anniversary parade: People calmed'],was=['SOV_Brezhnev: Declare Victory Day Free from Work'])
n('K4','The XXIII Congress',44.5,3,50,['K2|K3'],f='1966.03.29',tag='lever',fx=['The Eighth Plan'],was=['SOV_Brezhnev: Resolutions of the XXIIIrd Congress'])
n('K5','Memoirs and Reflections',44,4,35,['K4'],f='1969.04.01',tag='lever',fx=['Zhukov\'s memoirs (real, 1969) become the official war history'],was=['New'])
n('K6','The XXIV Congress',45,4,50,['K4'],f='1971.03.30',tag='lever',fx=['Power projection reviewed'],was=['SOV_Brezhnev: Resolutions of the XXIVth Congress'])
n('K7a','Groom Ustinov',44,5,35,['K6'],ex=['K7b'],tag='choice',fx=['The defence industry inherits: SOV_ZKH.3 leans to Ustinov'],was=['SOV_Ustinov tree as successor'])
n('K7b','Groom Andropov',45,5,35,['K6'],ex=['K7a'],tag='choice',alt=1,fx=['The KGB inherits: SOV_ZKH.3 leans to Andropov'],was=['SOV_Andropov tree as successor'])
n('EVD','Zhukov Dies',44.5,6,0,['K7a|K7b'],tag='event',kind='event',fx=['18 Jun 1974 (his real date of death): SOV_ZKH.3, Ustinov or Andropov'],was=['SOV_ZKH.3'])
n('G1','Sokolovsky\'s Military Strategy',47.5,1,50,['C0'],tag='lever',fx=['Doctrine for a nuclear war: rocket forces first'],was=['New'])
n('G2','Gorshkov\'s Navy',47,2,50,['G1'],tag='lever',fx=['Opens the ocean-going fleet objectives faster'],was=['SOV_Khruschev: The Soviet Navy'])
n('G3','Parity, Not Superiority',48,2,50,['G1'],tag='lever',fx=['Rocket force cap: army spending one step down'],was=['New'])
n('G4','Margelov\'s Airborne',47.5,3,35,['G2|G3'],tag='lever',fx=['Air assault brigades'],was=['SOV_50s_Military: Expand the VDV'])
n('M2','Pensions for Collective Farmers',50,1,35,['C0'],f='1964.07.15',tag='lever',fx=['Real 1964 law: rural People calmed'],was=['SOV_Khruschev: Establish Pensions for Collective Farmers'])
n('M1a','The Kosygin Reform',51,1,50,['C0'],ex=['M1b'],f='1965.09.27',tag='choice',fx=['Profit and sales targets for firms'],was=['SOV_Brezhnev: Kosygin Economic Reform'])
n('M1b','Defence Industry First',52,1,50,['C0'],ex=['M1a'],f='1965.09.27',tag='choice',alt=1,fx=['Ustinov\'s ministries first: Army calmed, People irritated'],was=['SOV_Ustinov: Ustinov\'s Union'])
n('M3','Two-Year Conscription',51,2,35,['M1a|M1b'],f='1967.10.12',tag='lever',fx=['The Universal Military Duty law (real): People calmed'],was=['SOV_Brezhnev: Reduce Conscription Time'])
n('M4','Military Towns',52,2,50,['M1a|M1b'],tag='lever',fx=['Officers\' housing: Army calmed'],was=['New'])
n('M5','Fifty Years of October',51.5,3,35,['M3|M4'],f='1967.11.07',tag='lever',fx=['Jubilee parade: stability'],was=['New'])
n('S1','One Day in the Life of Ivan Denisovich',54,1,35,['C0'],f='1962.11.18',tag='choice',fx=['Publish Solzhenitsyn (real) or ban him, by event'],was=['New'])
n('S2','The Sinyavsky-Daniel Trial',54,2,35,['S1'],f='1966.02.10',tag='choice',fx=['Try or release the writers, by event'],was=['SOV_Brezhnev: Decide the Fate of the Sinyavsky-Daniel Trial'])
n('S3','Patriotic Education',55,1,50,['C0'],tag='lever',fx=['DOSAAF and pre-conscription training: war support'],was=['New'])
n('W0','Unenthusiastic Détente',60,1,35,['C0'],tag='unlock',fx=['Talks when they serve power projection'],was=['Plan: FP Unenthusiastic Detente'])
n('W1a','Operation Anadyr',57,2,35,['W0'],ex=['W1b'],f='1962.05.24',tag='choice',hist=1,fx=['Missiles to Cuba (decided 24 May 1962 in reality)'],was=['New'],lk=[['Answers','cubamc events']])
n('W1b','No Missiles for Cuba',58,2,35,['W0'],ex=['W1a'],f='1962.05.24',tag='choice',alt=1,fx=['No crisis; Cuba opinion down'],was=['New'],lk=[['Answers','cubamc events']])
n('W2','Restore the Sino-Soviet Alliance',59,2,50,['W0'],tag='initiative',fx=['The plan\'s China goal: treaty renewed, PRC opinion up'],was=['Plan: Restore Relationship with China'],lk=[['Sends','event to PRC']])
n('W3','Joint Aid to Hanoi',59,3,35,['W2'],f='1965.02.07',tag='initiative',fx=['Soviet and Chinese aid together'],was=['SOV_Brezhnev: Missile Transfers to Vietnam'],lk=[['Reads','Vietnam events']])
n('W4','The Partial Test Ban',60,2,35,['W0'],f='1963.08.05',tag='choice',fx=['Sign (real) or refuse'],was=['New'])
n('W5','The Mediterranean Squadron',61,2,50,['W0'],f='1967.06.05',tag='lever',fx=['The 5th Eskadra during the Six-Day War (real)'],was=['New'],lk=[['Reads','SIX_DAYS_WAR events']])
n('W6a','Operation Danube',62,2,50,['W0'],ex=['W6b'],f='1968.08.20',tag='choice',hist=1,fx=['Invasion of Czechoslovakia'],was=['New'],lk=[['Answers','prague_spring events']])
n('W6b','Leave Prague to Dubček',63,2,35,['W0'],ex=['W6a'],f='1968.08.20',tag='choice',alt=1,fx=['Bloc stability down'],was=['New'],lk=[['Answers','prague_spring events']])
n('W7','The Indo-Soviet Treaty',64,2,35,['W0'],f='1971.08.09',tag='initiative',fx=['Real treaty of friendship'],was=['New'],lk=[['Sends','event to India']])
n('W8','The Moscow Treaty with Bonn',60,3,35,['W4'],f='1970.08.12',tag='initiative',fx=['Ostpolitik (real)'],was=['New'],lk=[['Answers','WGR_60s Ostpolitik focuses']])
n('W9','SALT I',60,4,35,['W8'],f='1972.05.26',tag='initiative',fx=['Parity codified'],was=['SOV_Brezhnev: Negotiate SALT'])
n('W10','The Yom Kippur Airlift',61,3,35,['W5'],f='1973.10.12',tag='lever',fx=['Arms to Egypt and Syria (real)'],was=['New'])
START, END = '1959.3.3', '1974.6.18'
ORDER = ('F0 J0 F1 P1 A1 R1 E1 P2a F3 A2b F4 R2a F5 F6 F8 E2a P3 A3 F7 R3b E3 F2 P4 E4 C0 W0 K1 G1 W1a K2 S3 G2 S1 G3 W2 G4 A4 W4 M2 W3 K3 M1a M4 S2 K4 W5 M3 M5 W6a K5 W8 K6 K7a W7 W9 W10').split()
META = dict(
    out='zhukov_tree_draft.html', title='Zhukov Tree Draft',
    hero_h='Zhukov\'s Union, 1959 to 1974: the Marshal\'s coup against Beria, then a vote',
    hero_p='From the team\'s leaders plan: if two of the Army, the People and the Party are irritated at the XXI Congress, Zhukov arrests Beria. Chapter 1 (1959-61) is a military government: purge the Beriaites, temporary isolation abroad, and party elections at the XXII Congress. The Old Guard decides the vote: Zhukov is elected, or a neo-Stalinist coup brings Polina Zhemchuzhina. Chapter 2 (1961-74) is Zhukov\'s Union: power projection, restored ties with China, détente only when it pays, until his death on 18 June 1974 opens the succession (Ustinov or Andropov).',
    window='Soviet Union · National Focus', sub='G. K. Zhukov · March 1959 to June 1974 · draft 1',
    nav=[['Plans', 0], ['Military government', 22], ['Isolation 1959-61', 34.5], ['Zhukov\'s Union', 42], ['Foreign 1961-74', 56]],
    histx=22, first='E4', end_label='Zhukov\'s death', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the default path against the dates',
    links_p='Real events stay and are answered: the Berlin ultimatum and Wall, Castro, the U-2, the Congo, Gagarin, Cuba 1962, the test ban, Vietnam, the Six-Day War, Prague, Ostpolitik, SALT and the Yom Kippur War. The five SOV_ZKH events already written for this line (the election, Zhemchuzhina\'s and Zhukov\'s deaths, Ustinov or Andropov) are wired in.',
    moved_h='Left for other trees', moved_p='Not drafted here.',
    note='From the team\'s <code>Newtrees.drawio</code>, the Beria outline\'s coup rule and <code>events/SOV_Zhukov_Events.txt</code>, with parallels from SOV_Khruschev, SOV_Khruschev_extended, SOV_Brezhnev and the military trees, 7 Dec 2026. The Old Guard meter is a proposal; the Four Forces are the Beria tree\'s. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Chapter 1: the military government, 1959-1961 (clicked)', 22, 40], ['Chapter 2: Zhukov\'s Union, 1961-1974 (clicked)', 43, 64]],
    branches=[['Restore Power Projection (1959-70)', 0, 9, 1], ['Seven-Year and Eighth Plans', 11, 20, 1], ['Purge the Beriaites', 22.5, 24.5], ['The Army and the Party', 25.5, 27.5], ['Revert and Restore', 28.5, 30.5], ['Party Elections', 32, 34], ['Isolation', 35, 40], ['The Marshal\'s State', 43.5, 45.5], ['General Staff', 46.5, 48.5], ['Economy', 49.5, 52.5], ['Society', 53.5, 55.5], ['Abroad', 56.5, 64.5]],
    cols=65, split=0, foreign=[[35, 40], [56.5, 64.5]], inlay=[4.2, 21], rows=9,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>The Four Forces and the Old Guard (proposed mechanics)</h3><small>Two meters shown in the tree; every clicked focus names what it moves</small>
<p><b>The Four Forces carry over from Beria\'s tree.</b> Zhukov struck because two of the Army, the People and the Party were irritated. The Army is now his base, as the MVD was Beria\'s; rooting out the MVD drops it to 1. Chapter 1 must calm the People and the Party before the vote.</p>
<table class="ff"><tr><th>Meter</th><th>Rises with</th><th>Falls with</th></tr>
<tr><td>Old Guard (0-3): Molotov, Kaganovich, Zhemchuzhina</td><td>Exile Beria, Partially Revert De-Stalinization, Russian cadres, Open Delegate Elections, readmitting Molotov</td><td>The Truth about 1941, keeping the condemnation of the cult, keeping Molotov out</td></tr></table>
<p><b>The XXII Congress (17 Oct 1961):</b> the Old Guard at 3, or at 2 with the Party irritated, elects Polina Zhemchuzhina (the plan\'s neo-Stalinist coup). Otherwise Zhukov is elected and chapter 2 loads. <b>Zhukov\'s death (18 Jun 1974):</b> SOV_ZKH.3 picks Ustinov or Andropov, leaning on the groomed heir and the power-projection record.</p>'''))
