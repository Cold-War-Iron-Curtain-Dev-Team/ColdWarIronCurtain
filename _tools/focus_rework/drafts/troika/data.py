# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# The Troika, 5 March 1953 to the XX Congress (14 February 1956): the historical succession, redone.
# Replaces SOV_Troika.txt (73 shared focuses). Entered from Stalin's death when Beria's faction does not lead the
# Presidium (soviet_leader_change.1, Troika option). Ends at the Stalin tree's XX Congress focus, which loads
# SOV_Khruschev (Pospelov Commission), SOV_Beria_Malenkov (Shatalin Commission). A Beria counter-coup in June 1953
# loads the Beria tree. The Presidium seats (SOV_pres_*, as at Stalin's death) decide the January 1955 plenum.
# ---------- THE NEW COURSE, 1953-1955 (objective plan) ----------
n('A0','The New Course',4.5,0,0,tag=O,obj=[['Opens the plan',1,1]],fx=['Always bypassed: Malenkov\'s turn to consumer goods (speech of 8 Aug 1953)'],was=['SOV_Troika: Cancel Stalin\'s Big Projects'])
n('AC','Consumer Goods',0.5,1,0,['A0'],tag=O,obj=[['Civilian factories',95,115]],fx=['Consumer goods'],was=['Stalin draft: Raise Living Standards'])
n('AF','Food',2.5,1,0,['A0'],tag=O,obj=[['Agro-industrial complexes',150,200]],fx=['Food'],was=['SOV_Troika: Start Converting Indebted Kolkhoz into Sovkhoz'])
n('AH','Housing',4.5,1,0,['A0'],tag=O,obj=[['Welfare spending',6,9]],fx=['People content'],was=['SOV_Troika: Discuss Construction Simplification'])
n('AE','Energy',6.5,1,0,['A0'],tag=O,obj=[['Power plants',90,120]],fx=['Energy'],was=['Stalin draft: Electrification of the Economy'])
n('AT','Trade with the West',8.5,1,0,['A0'],tag=O,obj=[['Trade agreements',0,3]],fx=['Imports of machines'],was=['New'])
n('AC1','Light Industry Ministries',0,2,0,['AC'],tag=O,obj=[['Civilian factories',110,125]],fx=['Consumer goods'],was=['New'])
n('AC2','Televisions and Refrigerators',1,2,0,['AC'],tag=O,obj=[['Electronics industry',0,1]],fx=['People content'],was=['New'])
n('AF1','The Virgin Lands',2,2,0,['AF'],tag=O,obj=[['Farms in Kazakhstan',20,40]],fx=['Grain'],was=['SOV_Troika: Khrushchev wins, Virgin Lands Campaign'])
n('AF2','Higher Purchase Prices',3,2,0,['AF'],tag=O,obj=[['Kolkhoz prices raised (focus)',0,1]],fx=['Rural content'],was=['Beria draft: Emergency Rise of Purchase Prices from Kolkhozes'])
n('AH1','Prefabricated Housing',4,2,0,['AH'],tag=O,obj=[['Prefab housing (focus)',0,1]],fx=['Housing'],was=['SOV_Troika: Eliminate Excesses in Design and Construction'])
n('AH2','Abolish the Barracks',5,2,0,['AH'],tag=O,obj=[['Welfare spending',8,10]],fx=['People content'],was=['New'])
n('AE1','The Kuibyshev Dam',6,2,0,['AE'],tag=O,obj=[['Renewable power plants',10,20]],fx=['Power'],was=['SOV_Khruschev: Finish the Volzhskaya Hydroelectric Power Station'])
n('AE2','The First Atomic Station',7,2,0,['AE'],tag=O,obj=[['Nuclear power plants',0,1]],fx=['Obninsk (real, June 1954)'],was=['SOV_Khruschev: Development of Nuclear Powerplants'])
n('AT1','Trade with Britain and France',8,2,0,['AT'],tag=O,obj=[['Opinion of UK and FRA',0,25]],fx=['Imports'],was=['New'])
n('AT2','Trade with India',9,2,0,['AT'],tag=O,obj=[['The Bhilai steel deal (focus)',0,1]],fx=['Prestige'],was=['New'])
n('AZ','The New Course Fulfilled',4.5,3,0,['AC1','AC2','AF1','AF2','AH1','AH2','AE1','AE2','AT1','AT2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Read by the XX Congress: a strong record helps whoever holds the premiership'],was=['New'])
# ---------- THE ARSENAL AFTER STALIN ----------
n('B0','The Arsenal after Stalin',15.5,0,0,tag=O,obj=[['Opens the plan',1,1]],fx=['Always bypassed: the Stalin draft\'s Arsenal continued'],was=['Stalin draft: The Armed Forces of the Union'])
n('BN','The Hydrogen Bomb',11.5,1,0,['B0'],tag=O,obj=[['Nuclear weapons',10,50]],fx=['RDS-6s (12 Aug 1953)'],was=['New'])
n('BL','Long-Range Aviation',13.5,1,0,['B0'],tag=O,obj=[['Strategic bombers',0,100]],fx=['Bomber bonus'],was=['SOV_50s_Military: Develop the Tu-16 Bomber'])
n('BR','Rockets',15.5,1,0,['B0'],tag=O,obj=[['Rocket research',0,2]],fx=['Rocket bonus'],was=['New'])
n('BA','The Army',17.5,1,0,['B0'],tag=O,obj=[['Main battle tanks',2000,4000]],fx=['Armour'],was=['SOV_50s_Military: Begin Mass Production of the T54'])
n('BF','The Fleet',19.5,1,0,['B0'],tag=O,obj=[['Submarines',100,180]],fx=['Navy'],was=['SOV_50s_Military: Ramp Up Submarine Production'])
n('BN1','The Semipalatinsk Tests',11,2,0,['BN'],tag=O,obj=[['Nuclear weapons',20,80]],fx=['Deterrence'],was=['New'])
n('BN2','The Thermonuclear Design',12,2,0,['BN'],tag=O,obj=[['RDS-37 (Nov 1955) technology',0,1]],fx=['Megaton weapons'],was=['New'])
n('BL1','The Tu-95',13,2,0,['BL'],tag=O,obj=[['Strategic bombers',20,60]],fx=['Range'],was=['New'])
n('BL2','The M-4',14,2,0,['BL'],tag=O,obj=[['Jet bombers',50,150]],fx=['Speed'],was=['New'])
n('BR1','The R-5M',15,2,0,['BR'],tag=O,obj=[['Nuclear-armed missile',0,1]],fx=['First strategic missile'],was=['New'])
n('BR2','Korolev\'s R-7',16,2,0,['BR'],tag=O,obj=[['ICBM research',0,1]],fx=['Opens the space race'],was=['SOV_Khruschev: Accelerate the Space Race'])
n('BA1','The T-54 and the AK',17,2,0,['BA'],tag=O,obj=[['Infantry equipment',50000,100000]],fx=['Infantry'],was=['SOV_50s_Military: Rapid Adoption of the AK47'])
n('BA2','Cut the Army by a Million',18,2,0,['BA'],tag=O,obj=[['Divisions below',175,150]],fx=['Manpower to industry (real cut, 1955)'],was=['New'])
n('BF1','Project 56 Destroyers',19,2,0,['BF'],tag=O,obj=[['Destroyers',40,60]],fx=['Navy'],was=['SOV_50s_Military: Project 30bis'])
n('BF2','The First Nuclear Submarine',20,2,0,['BF'],tag=O,obj=[['Nuclear submarine research',0,1]],fx=['Project 627'],was=['SOV_Khruschev: Project 627 Kit'])
n('BZ','The Arsenal Renewed',15.5,3,0,['BN1','BN2','BL1','BL2','BR1','BR2','BA1','BA2','BF1','BF2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Army experience'],was=['New'])
# ---------- CLICKED TREE ----------
n('EV0','Stalin Dies: the Troika',29.5,0,0,tag='event',kind='event',fx=['soviet_leader_change.1, Troika option: Malenkov premier, Beria first deputy and MVD, Khrushchev the Secretariat','The Presidium seats as at Stalin\'s death carry over'],was=['SOV_Troika: Establishment of the Reformers Troika'])
# The collective: Beria disposed of, then the leadership question
n('T0','The Troika',29.5,1,35,['EV0'],tag='unlock',fx=['Collective leadership; Beria is the man the other two fear'],was=['SOV_Troika: Establishment of the Reformers Troika'])
n('T1','Malenkov Gives Up the Secretariat',28,2,35,['T0'],tag='lever',fx=['14 Mar 1953 (real): Khrushchev\'s faction gains a seat'],was=['New'])
n('BAr','Arrest Beria',29.5,2,35,['T0'],f='1953.06.26',tag='lever',fx=['Malenkov and Khrushchev act together; Zhukov makes the arrest (real date): Beria\'s faction loses its seats'],was=['SOV_Troika: Arrest Beria'],lk=[['Fires','Beria_Arriest.1']])
n('T3','Arrest Vasily Stalin',31,2,35,['T0'],tag='lever',fx=['Stalin\'s son jailed (28 Apr 1953)'],was=['SOV_Troika: Arrest Vasily Stalin (SOV_STL.1)'])
n('BT','The Beria Trial',28.5,3,35,['BAr'],tag='lever',fx=['Closed trial; Beria shot on 23 Dec 1953 (SOV_STL.13)'],was=['SOV_Troika: Execute Beria and His Adherents'])
n('T5','The September Plenum',29.75,3,35,['BAr','T1'],f='1953.09.03',tag='lever',fx=['Needs Beria gone and the Secretariat settled: who leads the Party (SOV_STL.6)'],was=['SOV_Troika: September Plenum of 1953'])
n('T6','Cancel Stalin\'s Big Projects',31,3,35,['T3'],tag='lever',fx=['The Main Turkmen Canal and the forest belts stopped'],was=['SOV_Troika: Cancel Stalin\'s Big Projects'])
n('T7a','Accept Bulganin\'s Proposition',29.25,4,35,['T5'],ex=['T7b'],tag='choice',hist=1,fx=['Khrushchev First Secretary (real): Khrushchev\'s faction gains a seat'],was=['SOV_Troika: Accept Bulganin\'s Proposition'])
n('T7b','Oppose Bulganin\'s Proposition',30.25,4,35,['T5'],ex=['T7a'],tag='choice',alt=1,fx=['Malenkov keeps the Party\'s lead: Malenkov\'s faction gains a seat'],was=['SOV_Troika: Oppose Bulganin\'s Proposition'])
n('BC','Clean Up Beria\'s Accomplices',27.75,4,35,['BT'],tag='lever',fx=['Merkulov, Kobulov, Dekanozov; Ryumin and Abakumov in 1954'],was=['SOV_Troika: Clean Up Beria\'s Accomplices, Execute Ryumin, Execute Abakumov'])
n('T9','The KGB',31.5,4,35,['T6','BAr'],tag='lever',fx=['Needs Beria gone: security split from the MVD (13 Mar 1954)'],was=['SOV_Troika: Reorganize Operational Security Departments'])
n('T8','Rehabilitate the Victims',28.25,5,35,['BC','T7a|T7b'],tag='lever',fx=['Needs the purge of Beria\'s men and a leader chosen: stability up'],was=['SOV_Troika: Start Repression Victims\' Rehabilitation'])
n('T10','Downsize the KGB',31.5,5,35,['T9'],tag='lever',fx=['Fewer officers, fewer informers'],was=['SOV_Troika: Structural Reorganisation and Downsizing of KGB'])
n('T4','The Cult of Personality Problem',29.75,5,35,['T7a|T7b'],tag='lever',fx=['Pravda stops quoting Stalin (SOV_STL.5)'],was=['SOV_Troika: Stalin\'s Cult of Personality Problem'])
n('T11','The January 1955 Plenum',29.75,6,35,['T4','T8|T10'],f='1955.01.25',tag='lever',fx=['THE STRUGGLE DECIDED: if Khrushchev\'s faction holds more Presidium seats than Malenkov\'s, Malenkov resigns (8 Feb 1955) and the Pospelov line opens; otherwise Malenkov holds and the Shatalin line opens'],was=['SOV_Troika: Force Malenkov\'s Resignation'])
# Khrushchev's camp: the Party apparatus
n('K0','Khrushchev\'s Camp',34.5,1,35,['T0'],tag='unlock',fx=['The Secretariat, the regions, the army'],was=['New'])
n('K1','Kozlov into the Presidium',33.5,2,35,['K0'],tag='lever',fx=['Khrushchev\'s faction gains a seat'],was=['SOV_Troika: Introduce Kozlov Into the Supreme Soviet Presidium'])
n('K2','The Regional Secretaries',35,2,35,['K0'],tag='lever',fx=['Obkom first secretaries owe Khrushchev their posts: Party content'],was=['New'])
n('K9','An Alliance with Zhukov',36.5,2,35,['K0'],tag='lever',fx=['The marshal\'s support for Khrushchev: Khrushchev\'s faction gains a seat'],was=['SOV_Troika: Promise Zhukov Minister of Defence Position'])
n('K3','Transfer Crimea to Ukraine',33,3,35,['K1'],tag='lever',fx=['19 Feb 1954 (real): the Ukrainian party behind Khrushchev, ukrainian_opinion up'],was=['SOV_Troika: Transfer Crimea to Ukraine'])
n('K4a','The Virgin Lands',34.25,3,35,['K1|K2'],ex=['K4b'],f='1954.03.02',tag='choice',hist=1,fx=['Khrushchev wins the agricultural debate (SOV_STL.11)'],was=['SOV_Troika: Khrushchev wins, Virgin Lands Campaign Plan'])
n('K4b','The Malenkov Agricultural Plan',35.25,3,35,['K1|K2'],ex=['K4a'],f='1954.03.02',tag='choice',alt=1,fx=['Malenkov wins the debate: Malenkov\'s faction gains a seat'],was=['SOV_Troika: Accept Malenkov-Molotov-Voroshilov Agricultural Plan'])
n('K2b','Cancel Malenkov\'s Cuts',36.5,3,35,['K2','K9'],tag='lever',fx=['Needs the regions and the marshal: officials\' pay restored, Party content'],was=['SOV_Troika: Cancel Malenkov\'s Cuts on Rewards for Party Members'])
n('K5','Heavy Industry First',34,4,35,['K3','K4a|K4b'],tag='lever',fx=['Pravda attacks the New Course (Jan 1955, real): Malenkov\'s faction loses a seat'],was=['New'])
n('K6','Kolkhozes into Sovkhozes',35.5,4,35,['K4a|K4b'],tag='lever',fx=['Indebted farms nationalised'],was=['SOV_Troika: Start Converting Indebted Kolkhoz into Sovkhoz'])
n('K7','Kirichenko into the Presidium',34,5,35,['K5','T11'],tag='lever',fx=['After the plenum: the first Ukrainian in the Presidium, Khrushchev\'s faction gains a seat'],was=['SOV_Troika: Push Kirichenko into the Presidium'])
n('K10','Eliminate Excesses in Construction',35.75,5,35,['K6','K2b'],tag='lever',fx=['The architects\' conference (Dec 1954): cheap housing'],was=['SOV_Troika: Eliminate Excesses in Design and Construction'])
n('K8','The Pospelov Commission',34.75,6,35,['K7','K10'],f='1955.12.31',tag='lever',fx=['Needs Kirichenko and the construction reform: the report on Stalin\'s crimes; the XX Congress loads the Khrushchev tree'],was=['SOV_Troika: Pospelov Commission (SOV_STL.17)'])
# Malenkov's camp: the state and the technocrats
n('M0','Malenkov\'s Camp',40.5,1,35,['T0'],tag='unlock',fx=['The Council of Ministers, the planners, the managers'],was=['New'])
n('M2','The New Course Speech',39,2,35,['M0'],tag='lever',fx=['Consumer goods before steel (8 Aug 1953, real): opens the New Course objectives'],was=['New'])
n('M14','Bulganin at Defence',40.5,2,35,['M0'],tag='lever',fx=['Keep the defence minister neutral'],was=['New'])
n('M12','Saburov and Pervukhin',42,2,35,['M0'],tag='lever',fx=['The planners in the Presidium: Malenkov\'s faction gains a seat'],was=['New'])
n('M4','Raise Kolkhoz Purchase Prices',38.75,3,35,['M2'],tag='lever',fx=['The September 1953 decree: rural content'],was=['Beria draft: Emergency Rise of Purchase Prices'])
n('M3','Consumer Goods before Steel',40,3,35,['M2'],tag='lever',fx=['Light industry investment up'],was=['New'])
n('M5','Cut Party Privileges',41.5,3,35,['M12','M14'],tag='lever',fx=['Needs the planners and the army quiet: the envelopes stopped, Party irritated'],was=['SOV_Troika: Cut Party Privileges'])
n('M1','Rely on the Technocrats',39.25,4,35,['M3','M4'],tag='lever',fx=['Managers and engineers over the apparatus: Malenkov\'s faction gains a seat'],was=['SOV_Troika: Rely on Molotov and Kaganovich (replaced)'])
n('M6','Condemn Bureaucratism and Corruption',41,4,35,['M5'],tag='lever',fx=['Against the apparatus'],was=['SOV_Troika: Continue to Condemn Bureaucratism and Corruption'])
n('M7','Prefabricated Housing',39.25,5,35,['M1'],tag='lever',fx=['Opens the housing objectives'],was=['SOV_Troika: Discuss Construction Simplification'])
n('M8','Exclude Khrushchev from the Presidium',41,5,35,['M6','T11'],tag='lever',fx=['After the plenum: Khrushchev\'s faction loses a seat'],was=['SOV_Troika: Raise Question of Khrushchev\'s Exclusion'])
n('M9','The Shatalin Commission',40.25,6,35,['M7','M8'],f='1955.12.31',tag='lever',fx=['Needs the housing reform and Khrushchev out: the XX Congress loads the Malenkov tree'],was=['SOV_Troika: Shatalin Commission (SOV_STL.16)'])
# The swing votes: the old guard decides
n('S0','The Swing Votes',46,1,35,['T0'],tag='unlock',fx=['Molotov, Kaganovich, Voroshilov and Mikoyan back whoever courts them; each court is an event that moves one seat to Khrushchev\'s or Malenkov\'s faction'],was=['SOV_Troika: Sway Mikoyan'])
n('S1','Court Molotov',44.5,2,35,['S0'],tag='choice',fx=['He wants Yugoslavia kept out: for Malenkov (no Belgrade) or Khrushchev (a ministry), by event'],was=['SOV_Troika: Remind Molotov About His Wife'])
n('S2','Court Kaganovich',46,2,35,['S0'],tag='choice',fx=['The railway man wants heavy industry: by event'],was=['SOV_Troika: Sabotage Kaganovich Presidium Cohesion Efforts'])
n('S3','Court Mikoyan',47.5,2,35,['S0'],tag='choice',fx=['Trade and consumer goods: by event'],was=['SOV_Troika: Sway Mikoyan'])
n('S4','Court Voroshilov',45.25,3,35,['S1|S2'],tag='choice',fx=['The head of state\'s vote, by event'],was=['New'])
n('S5','The Malenkov-Bulganin Question',46.75,3,35,['S2|S3'],tag='choice',fx=['Split or keep the premier and the defence minister, by event'],was=['SOV_Troika: Disrupt Malenkov-Bulganin Cooperation'])
n('S6','Inform the Central Committee',46,4,35,['S4','S5'],tag='lever',fx=['Needs both courtships: the Central Committee learns the count before the plenum'],was=['SOV_Troika: Inform the Central Committee about the Presidium'])
n('S7','Court Bulganin',47.5,4,35,['S5'],tag='choice',fx=['The future premier\'s vote, by event'],was=['SOV_Troika: Secretly support Bulganin'])
n('EVX','The XX Congress',37.5,7,0,['K8|M9'],tag='event',kind='event',fx=['Stalin tree focus: Pospelov loads SOV_Khruschev, Shatalin loads the new Malenkov tree'],was=['SOV_Stalin_tree: The 20th Congress'])
# Abroad: three regions
n('F0','Collective Diplomacy',58.25,0,35,['EV0'],tag='unlock',fx=['The leaders travel together'],was=['New'])
n('F1','Sign the Korean Armistice',50.5,1,35,['F0'],tag='lever',fx=['Panmunjom, 27 July 1953 (real)'],was=['Beria draft: Sign the Korean Armistice'])
n('F2','Khrushchev Visits China',52,1,50,['F0'],tag='initiative',fx=['Port Arthur and the joint companies returned (SOV_STL.7)'],was=['SOV_Stalin_tree: Khrushchev Visit China'],lk=[['Fires','SOV_STL.7']])
n('F3','The Geneva Conference',50.5,2,35,['F1'],tag='initiative',fx=['Indochina divided (real)'],was=['Beria draft: The Geneva Conference'])
n('F4','Return Port Arthur',52,2,35,['F2'],tag='lever',fx=['Soviet troops leave (real): PRC opinion up'],was=['New'])
n('F5','India, Burma and Afghanistan',51.25,3,35,['F3','F4'],tag='initiative',fx=['Needs Geneva and the China settlement: the tour (real)'],was=['SOV_Stalin_tree: India, Burma and Afghanistan Visit'])
n('F6','Japan Talks in London',52.75,3,35,['F4'],tag='initiative',fx=['Peace talks begin (real)'],was=['Beria draft: Normalise with Japan'])
n('G1','After the June Uprising',54.5,1,35,['F0'],tag='choice',fx=['East Berlin: tanks or concessions, by event'],was=['New'],lk=[['Reads','cwu.1 (GDR uprising)']])
n('G2','End the Reparations',56,1,35,['F0'],tag='lever',fx=['Reparations from the GDR end (real agreement)'],was=['Stalin draft: Ease the Reparations'])
n('G3','The Berlin Conference',54.5,2,35,['G1'],tag='initiative',fx=['Four powers on Germany and Austria (real)'],was=['New'])
n('G4','The Austrian State Treaty',56,2,35,['G2'],tag='initiative',fx=['The Moscow Memorandum: neutral Austria'],was=['SOV_Stalin_tree: Propose a neutral unified Austria'])
n('G5','The Warsaw Treaty',55.25,3,35,['G3','G4'],tag='lever',fx=['Needs Berlin and Austria: the Pact founded (real)'],was=['SOV_Stalin_tree: Establish the Warsaw Pact'])
n('G6','Return Porkkala',57,3,35,['G4'],tag='initiative',fx=['The naval base returned to Finland (real)'],was=['New'])
n('G7','Relations with Bonn',54.75,4,35,['G5'],tag='initiative',fx=['Adenauer in Moscow (SOV_STL.9)'],was=['New'])
n('G8','The Geneva Summit',56.25,4,35,['G5'],tag='initiative',fx=['The first summit since Potsdam (real)'],was=['New'])
n('Y1','Contact Reformers in the Cominform',59.5,1,35,['F0'],tag='lever',fx=['SOV_STL.2 to the bloc'],was=['SOV_Troika: Secretly Contact Reformers in Cominform Countries'])
n('Y2','Secret Talks with Tito',61,1,35,['F0'],tag='initiative',fx=['YUG opinion up'],was=['SOV_Troika: Secret Talks with Tito'])
n('Y3','Support Imre Nagy',59.5,2,35,['Y1'],tag='initiative',fx=['Nagy premier in Hungary (real)'],was=['SOV_Troika: Support Imre Nagy'])
n('Y4','The Belgrade Declaration',61,2,35,['Y2'],tag='initiative',fx=['The split healed (SOV_STL.8)'],was=['SOV_Stalin_tree: Belgrade Declaration'])
n('Y5','Reconcile the Bloc',60.25,3,35,['Y3','Y4'],tag='lever',fx=['Needs Nagy and Belgrade: bloc stability'],was=['New'])
n('Y6','Reorganise Comecon',61.75,3,35,['Y4'],tag='lever',fx=['Specialisation by country'],was=['New'])
START, END = '1953.3.5', '1956.2.14'
ORDER = ('T0 T1 K0 BAr K1 T5 M0 M2 K2 M14 K4a BT BC T7a T8 T4 M12 K9 M4 T11 K3 M3 K2b M5 K5 M1 K6 M6 K7 M7').split()
META = dict(
    out='troika_tree_draft.html', title='Troika Tree Draft',
    hero_h='The Troika, 1953 to 1956: Beria disposed of, then Khrushchev against Malenkov',
    hero_p='The historical succession as a tree of its own, replacing the 73 shared focuses of SOV_Troika.txt. Beria\'s own takeover now happens at Stalin\'s death, so here he is arrested in June 1953 and tried. The rest is the struggle: Khrushchev\'s camp (the Party apparatus, the regions, Zhukov) against Malenkov\'s (the state, the planners, the technocrats), with the old guard as swing votes. The Presidium seats decide the January 1955 plenum; the Pospelov or Shatalin commission takes the Union to the XX Congress and to the Khrushchev or Malenkov tree.',
    window='Soviet Union · National Focus', sub='The Troika · March 1953 to February 1956 · draft 1',
    nav=[['Plans', 0], ['The Troika', 27], ['Khrushchev', 32.5], ['Malenkov', 38], ['Swing votes', 44], ['Abroad', 50]],
    histx=22, first='K5', end_label='The XX Congress', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the default path against the dates',
    links_p='The old Troika\'s focuses that still fit are kept and named in their cards (Arrest Vasily Stalin, the arrest and trial of Beria, Bulganin\'s proposition, the agricultural debate, the KGB, the commissions, the Mikoyan and Molotov courtships). Its SOV_STL events are reused.',
    moved_h='Dropped from the old Troika', moved_p='The whole pro-Beria plot path (Delay the Presidium\'s Countermeasures through Declare State of Emergency) is gone: Beria\'s takeover is decided at Stalin\'s death.',
    note='From the old <code>SOV_Troika.txt</code>, the Stalin tree\'s XX Congress focus and the Stalin Presidium system, 7 Dec 2026. The seat rule reuses the Stalin death event\'s count. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['The Troika, 1953-1956 (clicked)', 27, 62]],
    branches=[['The New Course', 0, 9, 1], ['The Arsenal after Stalin', 11, 20, 1], ['The Collective', 27.75, 31.5], ['Khrushchev\'s Camp', 33, 36.5], ['Malenkov\'s Camp', 38.75, 42], ['The Swing Votes', 44.5, 47.5], ['Korea and Asia', 50.5, 52.75], ['Germany and Europe', 54.5, 57], ['Yugoslavia and the Bloc', 59.5, 61.75]],
    cols=63, split=0, foreign=[[50.5, 62]], inlay=[4.2, 21], rows=8,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>The Presidium seats (proposed mechanic)</h3><small>The same seat count the Stalin death event uses</small>
<p>The Stalin Presidium system already tracks who sits where and in which faction. Beria\'s arrest empties his faction\'s seats. Both camps then gain and take seats: Kozlov, Zhukov, Kirichenko and the attack on the New Course for Khrushchev; Saburov and Pervukhin, the technocrats and the agricultural plan for Malenkov. Each courtship of the old guard is an event that moves one seat to the side you choose.</p>
<p><b>The January 1955 plenum</b> reads the count: Khrushchev\'s faction ahead and Malenkov resigns (the Pospelov line, then the Khrushchev tree); otherwise Malenkov holds (the Shatalin line, then the new Malenkov tree).</p>'''))