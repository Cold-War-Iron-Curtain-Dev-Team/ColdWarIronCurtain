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
n('EV0','Stalin Dies: the Troika',29,0,0,tag='event',kind='event',fx=['soviet_leader_change.1, Troika option: Malenkov premier, Beria first deputy and MVD, Khrushchev the Secretariat','The Presidium seats as at Stalin\'s death carry over'],was=['SOV_Troika: Establishment of the Reformers Troika'])
# Beria's hundred days
n('B0x','Beria\'s Hundred Days',23.75,1,35,['EV0'],tag='unlock',fx=['Beria\'s initiatives: the Presidium watches'],was=['New'])
n('B1','Beria\'s Mass Amnesty',22.5,2,35,['B0x'],tag='lever',fx=['1.2 million freed (real decree): stability down, People content'],was=['SOV_Troika: Beria\'s mass amnesty'])
n('B2','Drop the Doctors\' Plot',23.75,2,35,['B0x'],tag='lever',fx=['The doctors released (4 Apr 1953): Israel opinion up'],was=['New'])
n('B3','Merge the MVD and MGB',25,2,35,['B0x'],tag='lever',fx=['One security ministry under Beria: Beria\'s faction gains a seat'],was=['SOV_Troika: Merge MVD-MGB'])
n('B4','Revival of Korenizatsiya',22.5,3,35,['B1'],tag='lever',fx=['National cadres in the republics'],was=['SOV_Troika: Revival of Korenizatsiya'])
n('B5','A New Course for the GDR',23.75,3,35,['B2','B3'],tag='lever',fx=['Needs the plot dropped and the MVD merged: Ulbricht told to slow down'],was=['SOV_Troika: Secretly Contact Reformers in Cominform Countries'])
n('B6','Reopen the Embassy in Israel',25,3,35,['B2'],tag='initiative',fx=['Relations restored (real, July 1953)'],was=['SOV_Troika: Reopen Embassy in Israel'])
n('B7a','Arrest Beria',23,4,35,['B4|B5|B6'],ex=['B7b'],f='1953.06.26',tag='choice',hist=1,fx=['Zhukov arrests him in the Presidium (real date): Beria\'s faction loses its seats'],was=['SOV_Troika: Arrest Beria'],lk=[['Fires','Beria_Arriest.1']])
n('B7b','Beria Strikes First',24,4,35,['B4','B5|B6'],ex=['B7a'],f='1953.06.26',tag='choice',alt=1,fx=['Only with Beria\'s faction strong: MVD troops in Moscow, the Beria tree loads'],was=['SOV_Troika: Delay the Presidium\'s Countermeasures ... Declare State of Emergency'])
n('B8','The Beria Trial',22.5,5,35,['B7a'],tag='lever',fx=['Closed trial, executed 23 Dec 1953'],was=['SOV_Troika: Execute Beria and His Adherents (SOV_STL.13)'])
n('B9','Clean Up Beria\'s Accomplices',23.75,5,35,['B7a'],tag='lever',fx=['Merkulov, Kobulov, Dekanozov tried'],was=['SOV_Troika: Clean Up Beria\'s Accomplices'])
n('B10','Wrap Up the National Policies',25,5,35,['B7a','B4'],tag='lever',fx=['Needs Beria gone and his policy in place to undo it'],was=['SOV_Troika: Wrap up Beria\'s Harmful National Policies'])
n('B11','Ryumin and Abakumov',23.25,6,35,['B8','B9'],tag='lever',fx=['Needs the trial and the purge: both executed (Jul and Dec 1954)'],was=['SOV_Troika: Execute Ryumin, Execute Abakumov (SOV_STL.14, .15)'])
n('B12','Release the Mingrelians',24.75,6,35,['B9|B10'],tag='lever',fx=['Georgian prisoners of 1951 freed: georgian_opinion up'],was=['New'])
# The collective
n('T0','The Troika',29,1,35,['EV0'],tag='unlock',fx=['Collective leadership: Malenkov, Beria, Khrushchev'],was=['SOV_Troika: Establishment of the Reformers Troika'])
n('T1','Malenkov Gives Up the Secretariat',27.5,2,35,['T0'],tag='lever',fx=['14 Mar 1953 (real): Khrushchev\'s faction gains a seat'],was=['New'])
n('T2','Khrushchev Runs the Secretariat',29,2,35,['T0'],tag='lever',fx=['The apparatus to Khrushchev'],was=['New'])
n('T3','Arrest Vasily Stalin',30.5,2,35,['T0'],tag='lever',fx=['Stalin\'s son jailed (28 Apr 1953)'],was=['SOV_Troika: Arrest Vasily Stalin (SOV_STL.1)'])
n('T4','The Cult of Personality Problem',27.5,3,35,['T1'],tag='lever',fx=['Pravda stops quoting Stalin'],was=['SOV_Troika: Stalin\'s Cult of Personality Problem (SOV_STL.5)'])
n('T5','The September Plenum',29,3,35,['T0','B7a'],f='1953.09.03',tag='lever',fx=['Needs Beria gone: the Presidium decides who leads the Party (SOV_STL.6)'],was=['SOV_Troika: September Plenum of 1953'])
n('T6','Cancel Stalin\'s Big Projects',30.5,3,35,['T3'],tag='lever',fx=['The Main Turkmen Canal and the forest belts stopped'],was=['SOV_Troika: Cancel Stalin\'s Big Projects'])
n('T7a','Accept Bulganin\'s Proposition',28.5,4,35,['T5'],ex=['T7b'],tag='choice',hist=1,fx=['Khrushchev First Secretary (real): Khrushchev\'s faction gains a seat'],was=['SOV_Troika: Accept Bulganin\'s Proposition'])
n('T7b','Oppose Bulganin\'s Proposition',29.5,4,35,['T5'],ex=['T7a'],tag='choice',alt=1,fx=['Malenkov keeps both posts: Malenkov\'s faction gains a seat'],was=['SOV_Troika: Oppose Bulganin\'s Proposition'])
n('T8','Rehabilitate the Victims',27.5,5,35,['T4','T7a|T7b'],tag='lever',fx=['Needs the cult questioned and a leader chosen: stability up'],was=['SOV_Troika: Start Repression Victims\' Rehabilitation'])
n('T9','The KGB',30,5,35,['T7a|T7b','T6'],tag='lever',fx=['Security split from the MVD (real date)'],was=['SOV_Troika: Reorganize Operational Security Departments'])
n('T10','Downsize the KGB',30,6,35,['T9'],tag='lever',fx=['Fewer officers, fewer informers'],was=['SOV_Troika: Structural Reorganisation and Downsizing of KGB'])
n('T11','Intensify Atheistic Propaganda',28.5,6,35,['T8','B8'],tag='lever',fx=['Needs the rehabilitations and the Beria trial: the July 1954 decree'],was=['SOV_Troika: Intesify Atheistic Propaganda'])
# Khrushchev rises (after Bulganin's proposition)
n('K1','Kozlov into the Presidium',32.5,5,35,['T7a'],tag='lever',fx=['Khrushchev\'s faction gains a seat'],was=['SOV_Troika: Introduce Kozlov Into the Supreme Soviet Presidium'])
n('K2','Cancel Malenkov\'s Cuts',34,5,35,['T7a'],tag='lever',fx=['Party officials\' pay restored: Party content'],was=['SOV_Troika: Cancel Malenkov\'s Cuts on Rewards for Party Members'])
n('K3','Transfer Crimea to Ukraine',35.5,5,35,['T7a|T7b'],tag='lever',fx=['Real decree: ukrainian_opinion up'],was=['SOV_Troika: Transfer Crimea to Ukraine'])
n('K4a','Khrushchev Wins the Agricultural Debate',32.75,6,35,['K1|K2','K3'],ex=['K4b'],f='1954.03.02',tag='choice',hist=1,fx=['The Virgin Lands campaign (SOV_STL.11)'],was=['SOV_Troika: Khrushchev wins, Virgin Lands Campaign Plan'])
n('K4b','The Malenkov-Molotov Agricultural Plan',33.75,6,35,['K1|K2','K3'],ex=['K4a'],f='1954.03.02',tag='choice',alt=1,fx=['Intensive farming in the old lands'],was=['SOV_Troika: Accept Malenkov-Molotov-Voroshilov Agricultural Plan'])
n('K5','Force Malenkov\'s Resignation',33.25,7,35,['K1','K2'],f='1955.02.08',tag='lever',fx=['THE JANUARY 1955 PLENUM: if Khrushchev\'s faction holds more seats than Malenkov\'s, Malenkov resigns and Bulganin becomes premier'],was=['SOV_Troika: Force Malenkov\'s Resignation'])
n('K6','Kolkhozes into Sovkhozes',35,7,35,['K4a|K4b'],tag='lever',fx=['Indebted farms nationalised'],was=['SOV_Troika: Start Converting Indebted Kolkhoz into Sovkhoz'])
n('K7','Kirichenko into the Presidium',32.75,8,35,['K5'],tag='lever',fx=['The first Ukrainian in the Presidium: Khrushchev\'s faction gains a seat'],was=['SOV_Troika: Push Kirichenko into the Presidium'])
n('K8','The Pospelov Commission',34,8,35,['K7','K6'],f='1955.12.31',tag='lever',fx=['Needs the Presidium and the farms: the report on Stalin\'s crimes; the XX Congress loads the Khrushchev tree'],was=['SOV_Troika: Pospelov Commission (SOV_STL.17)'])
# Malenkov holds (after opposing Bulganin)
n('M0','The New Course Speech',38,2,35,['T0'],tag='unlock',fx=['Consumer goods before steel (real speech): opens the New Course objectives'],was=['New'])
n('M3','Consumer Goods before Steel',37.5,3,35,['M0'],tag='lever',fx=['Light industry investment up'],was=['New'])
n('M4','Raise Kolkhoz Purchase Prices',38.75,3,35,['M0'],tag='lever',fx=['The September 1953 decree: rural content'],was=['Beria draft: Emergency Rise of Purchase Prices'])
n('M10','Malenkov\'s Budget',37.5,4,35,['M3'],tag='lever',fx=['Defence spending one step down'],was=['New'])
n('M11','Cut Agricultural Taxes',38.75,4,35,['M4'],tag='lever',fx=['Private plot taxes halved (real, 1953)'],was=['New'])
n('M1','Rely on Molotov and Kaganovich',37,5,35,['T7b','M10|M11'],tag='lever',fx=['The old guard behind the premier: Malenkov\'s faction gains a seat'],was=['SOV_Troika: Rely on Molotov and Kaganovich'])
n('M5','Cut Party Privileges',38.5,5,35,['T7b'],tag='lever',fx=['The envelopes stopped: Party irritated'],was=['SOV_Troika: Cut Party Privileges'])
n('M6','Condemn Bureaucratism and Corruption',37.75,6,35,['M1','M5'],tag='lever',fx=['Needs the old guard and the cuts'],was=['SOV_Troika: Continue to Condemn Bureaucratism and Corruption'])
n('M7','Prefabricated Housing',39,6,35,['M5'],tag='lever',fx=['Opens the housing objectives'],was=['SOV_Troika: Discuss Construction Simplification'])
n('M8','Exclude Khrushchev from the Presidium',37.75,7,35,['M6'],tag='lever',fx=['Khrushchev\'s faction loses a seat'],was=['SOV_Troika: Raise Question of Khrushchev\'s Exclusion'])
n('M12','Saburov and Pervukhin in the Presidium',39,7,35,['M7'],tag='lever',fx=['Malenkov\'s faction gains two seats'],was=['New'])
n('M14','Bulganin at Defence',39.25,2,35,['T0'],tag='lever',fx=['The marshal-politician keeps the ministry (from March 1953)'],was=['New'])
n('M15','Malenkov Keeps the Premiership',39.25,8,35,['M8|M12'],tag='lever',fx=['The January 1955 plenum fails: Malenkov\'s faction gains a seat'],was=['New'])
n('M9','The Shatalin Commission',38.25,8,35,['M8','M12'],f='1955.12.31',tag='lever',fx=['Needs the exclusion and the new seats: the XX Congress loads the Beria-Malenkov tree'],was=['SOV_Troika: Shatalin Commission (SOV_STL.16)'])
n('EVX','The XX Congress',36,9,0,['K8|M9'],tag='event',kind='event',fx=['Stalin tree focus: Pospelov loads SOV_Khruschev, Shatalin loads SOV_Beria_Malenkov'],was=['SOV_Stalin_tree: The 20th Congress'])
# Abroad: three regions
n('F0','Collective Diplomacy',49.25,0,35,['EV0'],tag='unlock',fx=['The leaders travel together'],was=['New'])
n('F1','Sign the Korean Armistice',41.5,1,35,['F0'],tag='lever',fx=['Panmunjom, 27 July 1953 (real)'],was=['Beria draft: Sign the Korean Armistice'])
n('F2','Khrushchev Visits China',43,1,50,['F0'],tag='initiative',fx=['Port Arthur and the joint companies returned (SOV_STL.7)'],was=['SOV_Stalin_tree: Khrushchev Visit China'],lk=[['Fires','SOV_STL.7']])
n('F3','The Geneva Conference',41.5,2,35,['F1'],tag='initiative',fx=['Indochina divided (real)'],was=['Beria draft: The Geneva Conference'])
n('F4','Return Port Arthur',43,2,35,['F2'],tag='lever',fx=['Soviet troops leave (real): PRC opinion up'],was=['New'])
n('F5','India, Burma and Afghanistan',42.25,3,35,['F3','F4'],tag='initiative',fx=['Needs Geneva and the China settlement: the tour (real)'],was=['SOV_Stalin_tree: India, Burma and Afghanistan Visit'])
n('F6','Japan Talks in London',43.75,3,35,['F4'],tag='initiative',fx=['Peace talks begin (real)'],was=['Beria draft: Normalise with Japan'])
n('G1','After the June Uprising',45.5,1,35,['F0'],tag='choice',fx=['East Berlin: tanks or concessions, by event'],was=['New'],lk=[['Reads','cwu.1 (GDR uprising)']])
n('G2','End the Reparations',47,1,35,['F0'],tag='lever',fx=['Reparations from the GDR end (real agreement)'],was=['Stalin draft: Ease the Reparations'])
n('G3','The Berlin Conference',45.5,2,35,['G1'],tag='initiative',fx=['Four powers on Germany and Austria (real)'],was=['New'])
n('G4','The Austrian State Treaty',47,2,35,['G2'],tag='initiative',fx=['The Moscow Memorandum: neutral Austria'],was=['SOV_Stalin_tree: Propose a neutral unified Austria'])
n('G5','The Warsaw Treaty',46.25,3,35,['G3','G4'],tag='lever',fx=['Needs Berlin and Austria: the Pact founded (real)'],was=['SOV_Stalin_tree: Establish the Warsaw Pact'])
n('G6','Return Porkkala',48,3,35,['G4'],tag='initiative',fx=['The naval base returned to Finland (real)'],was=['New'])
n('G7','Relations with Bonn',45.75,4,35,['G5'],tag='initiative',fx=['Adenauer in Moscow (SOV_STL.9)'],was=['New'])
n('G8','The Geneva Summit',47.25,4,35,['G5'],tag='initiative',fx=['The first summit since Potsdam (real)'],was=['New'])
n('Y1','Contact Reformers in the Cominform',50.5,1,35,['F0'],tag='lever',fx=['SOV_STL.2 to the bloc'],was=['SOV_Troika: Secretly Contact Reformers in Cominform Countries'])
n('Y2','Secret Talks with Tito',52,1,35,['F0'],tag='initiative',fx=['YUG opinion up'],was=['SOV_Troika: Secret Talks with Tito'])
n('Y3','Support Imre Nagy',50.5,2,35,['Y1'],tag='initiative',fx=['Nagy premier in Hungary (real)'],was=['SOV_Troika: Support Imre Nagy'])
n('Y4','The Belgrade Declaration',52,2,35,['Y2'],tag='initiative',fx=['The split healed (SOV_STL.8)'],was=['SOV_Stalin_tree: Belgrade Declaration'])
n('Y5','Reconcile the Bloc',51.25,3,35,['Y3','Y4'],tag='lever',fx=['Needs Nagy and Belgrade: bloc stability'],was=['New'])
n('Y6','Reorganise Comecon',52.75,3,35,['Y4'],tag='lever',fx=['Specialisation by country'],was=['New'])
START, END = '1953.3.5', '1956.2.14'
ORDER = ('B0x T0 B1 B4 B7a T5 T7a K1 K3 K2 K4a M0 M3 M10 K6 F0 F1 F2 G1 K5 K7 G2 Y1 Y2 B2 B3 T1 T2 K8').split()
META = dict(
    out='troika_tree_draft.html', title='Troika Tree Draft',
    hero_h='The Troika, 1953 to 1956: Malenkov, Beria and Khrushchev, redone',
    hero_p='The historical succession as a tree of its own, replacing the 73 shared focuses of SOV_Troika.txt. Beria\'s hundred days end with his arrest or his counter-coup; the September Plenum and Bulganin\'s proposition decide who leads the Party; the Presidium seats decide the January 1955 plenum; the Pospelov or Shatalin commission takes the Union to the XX Congress and to the Khrushchev or Beria-Malenkov tree.',
    window='Soviet Union · National Focus', sub='The Troika · March 1953 to February 1956 · draft 1',
    nav=[['Plans', 0], ['Beria\'s hundred days', 22], ['The Troika', 26.5], ['Khrushchev', 32], ['Malenkov', 36.5], ['Abroad', 41]],
    histx=22, first='K5', end_label='The XX Congress', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the default path against the dates',
    links_p='Every focus of the old Troika tree that still fits is kept and named in its card (Arrest Vasily Stalin, Merge MVD-MGB, the amnesty, Korenizatsiya, Bulganin\'s proposition, the agricultural debate, the KGB, the executions, the Pospelov and Shatalin commissions). Its SOV_STL events are reused. The pro-Beria path is now Beria Strikes First, which loads the Beria tree.',
    moved_h='Dropped from the old Troika', moved_p='Intermediate Beria-plot focuses (Delay the Presidium\'s Countermeasures, Halt Radical Reforms, Sway Mikoyan, Contact Artemyev, Merkulov\'s offer and the rest) now live in the Beria tree; the SSR promises are part of Korenizatsiya.',
    note='From the old <code>SOV_Troika.txt</code>, the Stalin tree\'s XX Congress focus and the Stalin Presidium system, 7 Dec 2026. The seat rule reuses the Stalin death event\'s count. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['The Troika, 1953-1956 (clicked)', 22, 53]],
    branches=[['The New Course', 0, 9, 1], ['The Arsenal after Stalin', 11, 20, 1], ['Beria\'s Hundred Days', 22.5, 25], ['The Troika', 27.5, 30.5], ['Khrushchev Rises', 32.5, 35.5], ['Malenkov Holds', 37, 39.25], ['Korea and Asia', 41.5, 43.75], ['Germany and Europe', 45.5, 48], ['Yugoslavia and the Bloc', 50.5, 52.75]],
    cols=54, split=0, foreign=[[41.5, 53]], inlay=[4.2, 21], rows=10,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>The Presidium seats (proposed mechanic)</h3><small>The same seat count the Stalin death event uses</small>
<p>The Stalin Presidium system already tracks who sits where and in which faction. The death event counts the seats: Beria\'s faction strong enough means Beria alone; otherwise this tree. Here the seats keep moving: Malenkov giving up the Secretariat, Bulganin\'s proposition, Kozlov, Kirichenko, Saburov and Pervukhin. Beria\'s arrest empties his faction\'s seats.</p>
<p><b>Beria Strikes First</b> (26 June 1953) is open only while Beria\'s faction holds at least as many seats as Khrushchev\'s. <b>Force Malenkov\'s Resignation</b> (January 1955 plenum) works only if Khrushchev\'s faction holds more seats than Malenkov\'s. The <b>Pospelov</b> or <b>Shatalin</b> commission then decides which tree the XX Congress loads.</p>'''))
