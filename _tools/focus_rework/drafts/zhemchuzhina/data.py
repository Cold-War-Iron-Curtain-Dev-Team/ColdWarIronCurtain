# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# The neo-Stalinist coup: Polina Zhemchuzhina, XXII Congress (Nov 1961) to her death on 1 April 1970 (SOV_ZKH.2: Masherov).
# Leaders plan (Newtrees.drawio): Polina Zhemchuzhina (1961-1970), FP Confrontation; goals: rehabilitate Stalin,
# encourage Israeli communists, re-establish relations with China. Reached from Zhukov's military government when the
# Old Guard carries the XXII Congress (SOV_ZKH.1, second option). Built on the existing SOV_Molotov tree (the
# neo-Stalinist line: Zhdanovshchina, cultural revolution, Komintern, war on revisionism) and SOV_Kaganovich.
# ---------- STALIN'S PLAN RESUMED, 1961-1970 (objective plan) ----------
n('A0','Stalin\'s Plan Resumed',4.5,0,0,tag=O,obj=[['Zhemchuzhina in power',1,1]],fx=['Always bypassed: heavy industry first, as in 1952'],was=['SOV_Molotov: Resume Zhdanov and Stalin\'s Proposals'])
n('AS','Steel and Machines',0.5,1,0,['A0'],tag=O,obj=[['Military and civilian factories',300,400]],fx=['Production efficiency'],was=['SOV_Molotov: Reinforce Central Planning'])
n('AC','The Great Construction Projects',2.5,1,0,['A0'],tag=O,obj=[['Infrastructure',1000,1200]],fx=['Stalin\'s canals and forest belts resumed'],was=['SOV_Kaganovich: Accelerate Stalin\'s River Reversal Project'])
n('AE','Power for Industry',4.5,1,0,['A0'],tag=O,obj=[['Power plants',160,230]],fx=['Energy'],was=['SOV_Khruschev: Expand Hydroelectric Power Grid'])
n('AK','The Kolkhoz',6.5,1,0,['A0'],tag=O,obj=[['Agro-industrial complexes',450,560]],fx=['Food without private plots'],was=['SOV_Kaganovich: Enlarge Collective Farms'])
n('AY','Cybernetics for the Plan',8.5,1,0,['A0'],tag=O,obj=[['Computerization',0,0.2]],fx=['Planning speed'],was=['SOV_Molotov: Invest in Cybernetics'])
n('AS1','The Stakhanovites Return',0,2,0,['AS'],tag=O,obj=[['New Stakhanovite Movement (focus)',0,1]],fx=['Workforce'],was=['SOV_Molotov: Launch a New Stakhanovite Movement'])
n('AS2','The Ural Steel Ring',1,2,0,['AS'],tag=O,obj=[['Steel in the Urals (state 572)',10,20]],fx=['Steel'],was=['SOV_Kaganovich: Expand Modern Lathe Production'])
n('AC1','The Main Turkmen Canal',2,2,0,['AC'],tag=O,obj=[['Infrastructure in Turkmenia',3,5]],fx=['Cotton and water'],was=['Stalin\'s 1950 project, cancelled in 1953'])
n('AC2','The Forest Belts',3,2,0,['AC'],tag=O,obj=[['Agro-industrial complexes in the south',40,60]],fx=['The 1948 plan for the transformation of nature'],was=['Stalin tree: Great Plan for the Transformation of Nature'])
n('AE1','The Bratsk Dam',4,2,0,['AE'],tag=O,obj=[['Renewable power plants in Irkutsk (state 566)',2,4]],fx=['Power'],was=['SOV_Brezhnev: Bratsk, Krasnoyarsk and Saratov Hydroelectric Dams'])
n('AE2','The Atomic Stations',5,2,0,['AE'],tag=O,obj=[['Nuclear power plants',0,3]],fx=['Power'],was=['SOV_Khruschev: Commission Novovoronezh and Beloyarsk Nuclear'])
n('AK1','Merge the Small Kolkhozes',6,2,0,['AK'],tag=O,obj=[['Enlarge Collective Farms (focus)',0,1]],fx=['Food'],was=['SOV_Kaganovich: Enlarge Collective Farms'])
n('AK2','Machine-Tractor Stations',7,2,0,['AK'],tag=O,obj=[['Tractor production (focus)',0,1]],fx=['Mechanisation'],was=['SOV_Kaganovich: Modernize Agricultural Machinery'])
n('AY1','The EGSVT',8,2,0,['AY'],tag=O,obj=[['Computerization',0.05,0.15]],fx=['Planning'],was=['SOV_Kaganovich: Begin operating the EGSVT Network'])
n('AY2','Kitov\'s Red Book',9,2,0,['AY'],tag=O,obj=[['Kitov project funded (focus)',0,1]],fx=['Military computing'],was=['SOV_Kaganovich: Allow Funding for Kitov Red Book Project'])
n('AZ','Towards a Post-Scarcity Society',4.5,3,0,['AS1','AS2','AC1','AC2','AE1','AE2','AK1','AK2','AY1','AY2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Masherov inherits a heavy-industry economy'],was=['SOV_Molotov: Towards a Post-Scarcity Society'])
# ---------- THE SHOCK BRIGADE OF THE WORLD PROLETARIAT (military and aid objectives) ----------
n('B0','The Shock Brigade of the World Proletariat',15.5,0,0,tag=O,obj=[['Confrontation line',1,1]],fx=['Always bypassed: arms for the revolution'],was=['SOV_Molotov: The Shock Brigade of the World Proletariat'])
n('BR','Rocket Forces',11.5,1,0,['B0'],tag=O,obj=[['ICBMs',60,400]],fx=['Strategic forces'],was=['New'])
n('BN','The Navy',13.5,1,0,['B0'],tag=O,obj=[['Submarines',180,260]],fx=['Naval bonus'],was=['SOV_Khruschev: The Soviet Navy'])
n('BA','Arms for Revolutions',15.5,1,0,['B0'],tag=O,obj=[['Equipment sent abroad (decisions)',0,5]],fx=['Opinion of the recipients'],was=['SOV_Molotov: Support Communist and Anti-Colonial Insurgencies'])
n('BC','The Chinese Alliance',17.5,1,0,['B0'],tag=O,obj=[['PRC opinion',0,100]],fx=['Joint command in Asia'],was=['Plan: Reestablish Relations with China'])
n('BW','The Warsaw Pact Armies',19.5,1,0,['B0'],tag=O,obj=[['Divisions',160,200]],fx=['Army experience'],was=['New'])
n('BR1','The R-16',11,2,0,['BR'],tag=O,obj=[['ICBMs',60,200]],fx=['Parity'],was=['New'])
n('BR2','Missiles in Cuba',12,2,0,['BR'],tag=O,obj=[['Missiles in Cuba (focus)',0,1]],fx=['Theatre leverage'],was=['SOV_Molotov: Prepare Cuba for Possible US Invasion'])
n('BN1','Nuclear Submarines',13,2,0,['BN'],tag=O,obj=[['Nuclear submarines',8,40]],fx=['SLBM'],was=['SOV_Khruschev: Project 627 Kit'])
n('BN2','The Mediterranean Squadron',14,2,0,['BN'],tag=O,obj=[['Screens',60,90]],fx=['Presence'],was=['New'])
n('BA1','Arms for Hanoi',15,2,0,['BA'],tag=O,obj=[['Vietnam aid (focus)',0,1]],fx=['VIN opinion'],was=['SOV_Brezhnev: Missile Transfers to Vietnam'])
n('BA2','Arms for the Arab Left',16,2,0,['BA'],tag=O,obj=[['Six-Day War answered (focus)',0,1]],fx=['Arab opinion'],was=['New'])
n('BC1','Joint Air Defence',17,2,0,['BC'],tag=O,obj=[['Interceptors',1000,3000]],fx=['Air defence'],was=['New'])
n('BC2','The Chinese Bomb',18,2,0,['BC'],tag=O,obj=[['Chinese nuclear aid (focus)',0,1]],fx=['PRC opinion'],was=['New'])
n('BW1','Pact Exercises',19,2,0,['BW'],tag=O,obj=[['Army experience',0,100]],fx=['Bloc armies'],was=['New'])
n('BW2','Groups of Forces',20,2,0,['BW'],tag=O,obj=[['Divisions abroad',20,30]],fx=['Bloc stability'],was=['New'])
n('BZ','The World Proletariat Armed',15.5,3,0,['BR1','BR2','BN1','BN2','BA1','BA2','BC1','BC2','BW1','BW2'],tag=O,obj=[['Objectives fulfilled',0,10]],fx=['Masherov inherits the escalation line'],was=['New'])
# ---------- CLICKED TREE ----------
n('EV0','The Neo-Stalinist Coup',29,0,0,tag='event',kind='event',fx=['SOV_ZKH.1, second option: the Old Guard carries the XXII Congress','Opens Stalin\'s Name (0 to 5)'],was=['Zhukov tree: The XXII Congress'])
n('G0','The Presidium of the Old Guard',29,1,35,['EV0'],tag='unlock',fx=['Molotov, Kaganovich, Malenkov and Shepilov back in the Presidium'],was=['SOV_Molotov: Molotov\'s Union'])
# Rehabilitate Stalin
n('S0','The Restoration',23.75,1,35,['EV0'],tag='unlock',fx=['The plan\'s first goal: Stalin\'s Name +1'],was=['Plan: Rehabilitate Stalin'])
n('S1','Stalin Stays in the Mausoleum',22.5,2,35,['S0'],tag='lever',fx=['The body is not removed (as it was on 31 Oct 1961): Stalin\'s Name +1'],was=['New'])
n('S2','Stalingrad Keeps Its Name',23.75,2,35,['S0'],tag='lever',fx=['No Volgograd (renamed 10 Nov 1961 in reality): Stalin\'s Name +1'],was=['SOV_Khruschev: Rename Cities Named After Stalin (inverted)'])
n('S3','Publish the Collected Works',25,2,50,['S0'],tag='lever',fx=['Volumes 14 to 16, suppressed since 1953'],was=['New'])
n('S4','Restore the Statues',22.5,3,35,['S1','S2'],tag='lever',fx=['Needs the Mausoleum and Stalingrad: Stalin\'s Name +1, People irritated in the Baltics and Georgia'],was=['New'])
n('S5','Retract the Secret Speech',24.25,3,50,['S3'],tag='lever',fx=['The 1956 report withdrawn: Stalin\'s Name +1, Western opinion down'],was=['SOV_Molotov: Lessons from the Past'])
n('S6','The Short Course Restored',22.5,4,35,['S4'],tag='lever',fx=['Party history as in 1938'],was=['SOV_Molotov: Revive the 1947 Philosophy Discussion'])
n('S7','The Cult of Lenin-Stalin',24,4,50,['S4','S5'],tag='lever',fx=['Needs the statues and the retraction: stability up, research down'],was=['SOV_Molotov: Continue the Cult of Lenin-Stalin'])
n('S9','The Stalin Prize Restored',24.75,5,35,['S7'],tag='lever',fx=['The prize renamed in 1966 in reality keeps its name: research for loyal scientists'],was=['New'])
n('S8','Stalin\'s Ninetieth Birthday',23.25,5,35,['S6|S7'],f='1969.12.21',tag='lever',fx=['The jubilee (real date): Stalin\'s Name to 5'],was=['New'])
# The Old Guard government
n('G1','Retire the Marshal',27,2,35,['G0'],tag='lever',fx=['Zhukov pensioned to his dacha: Army irritated'],was=['SOV_Molotov: Encourage Zhukov\'s Retirement'])
n('G2','Kaganovich, Second Secretary',28.5,2,35,['G0'],tag='lever',fx=['The party apparatus to the Old Guard'],was=['SOV_Molotov: Appoint Kaganovich as Second Secretary'])
n('G3','Molotov at the Foreign Ministry',30,2,35,['G0'],tag='lever',fx=['The confrontation line in person'],was=['SOV_Molotov: Molotov\'s Union'])
n('G4a','Merge the MVD and KGB',27,3,35,['G1|G2'],ex=['G4b'],tag='choice',alt=1,fx=['One ministry of security, as in 1953'],was=['SOV_Molotov: Merge MVD and KGB'])
n('G4b','Security under the Party',28,3,35,['G1|G2'],ex=['G4a'],tag='choice',hist=1,fx=['The KGB answers to the Secretariat'],was=['SOV_Molotov: Subordinate Security Forces to the Party'])
n('G5','Purge the Zhukovites',29.5,3,50,['G1','G2'],tag='lever',fx=['Needs Zhukov retired and the apparatus held: the officers\' assemblies dissolved'],was=['SOV_Molotov: Purge Serovites from the KGB'])
n('G6','Release Vasily Stalin',30.5,3,35,['G3'],tag='lever',fx=['Stalin\'s son freed and honoured: Stalin\'s Name +1'],was=['SOV_Molotov: Release Vasily Stalin from Prison'])
n('G7','The XXIII Congress',28,4,50,['G4a|G4b','G5'],f='1966.03.29',tag='lever',fx=['The Old Guard confirmed'],was=['SOV_Molotov: XXIIIrd Congress of the CPSU'])
n('G8','Promote Young Cadres',30,4,35,['G5|G6'],tag='lever',fx=['A new generation for the old line'],was=['SOV_Molotov: Begin Promoting Young and Aspiring Cadres'])
n('G9','Masherov from Minsk',29.5,5,35,['G7','G8'],tag='lever',fx=['Needs the Congress and the young cadres: the Belarusian partisan leader as heir (SOV_ZKH.2)'],was=['Plan: Pyotr Masherov'])
n('G10','The Suslov Question',27.5,5,35,['G7'],tag='lever',fx=['The ideologist kept or sidelined'],was=['SOV_Molotov: The Suslov Scandal'])
n('EVD','Zhemchuzhina Dies',28.75,6,0,['G9|G10'],tag='event',kind='event',fx=['1 Apr 1970 (her real date): SOV_ZKH.2, Masherov'],was=['SOV_ZKH.2'])
# The cultural revolution
n('C0','Bring Back the Zhdanovshchina',33.5,1,35,['EV0'],tag='unlock',fx=['Culture under the 1946 decrees'],was=['SOV_Molotov: Bring Back the Zhdanovshchina'])
n('C1','Restore Socialist Realism',32,2,35,['C0'],tag='lever',fx=['Architecture and painting as in 1950'],was=['SOV_Molotov: Restore Socialist Realism in Architecture'])
n('C2','Organize Komsomol Shock Brigades',33.5,2,35,['C0'],tag='lever',fx=['Youth to the construction sites'],was=['SOV_Molotov: Organize Komsomol Shock Brigades'])
n('C3','The Campaign for Scientific Atheism',35,2,50,['C0'],tag='lever',fx=['Churches closed again'],was=['SOV_Molotov: Launch a Campaign for Scientific Atheism'])
n('C4','Fight Western Influence on Youth',32,3,35,['C1'],tag='lever',fx=['Jazz and jeans banned'],was=['SOV_Molotov: Fight Western Influence on Youth Culture'])
n('C5','Send Cadres Down to the Masses',33.5,3,50,['C2'],tag='lever',fx=['Officials to the factories for a year'],was=['SOV_Molotov: Send Cadres Down to the Masses'])
n('C6','Revive the League of Militant Atheists',35,3,35,['C3'],tag='lever',fx=['The 1920s league back'],was=['SOV_Molotov: Revive the League of Militant Atheists'])
n('C7','Commence the Soviet Cultural Revolution',32.75,4,50,['C4','C5'],tag='lever',fx=['Needs the youth campaign and the cadres sent down: mass criticism, stability down, communism drift up'],was=['SOV_Molotov: Commence the Soviet Cultural Revolution'])
n('C8','Mass Criticism of Factory Managers',34.25,4,35,['C5','C6'],tag='lever',fx=['Workers judge their directors'],was=['SOV_Molotov: Hold Mass Criticism Sessions for Factory Managers'])
# The economy
n('E0','Reinforce Central Planning',38,1,35,['EV0'],tag='unlock',fx=['Gosplan over the sovnarkhozy'],was=['SOV_Molotov: Reinforce Central Planning'])
n('E1','Sideline Reformist Proposals',37,2,35,['E0'],tag='lever',fx=['Liberman and Kosygin silenced'],was=['SOV_Molotov: Sideline Reformist Proposals'])
n('E2','The Novocherkassk Price Rise',38.5,2,35,['E0'],f='1962.06.01',tag='choice',fx=['Fire on the strikers (as in 1962) or cancel the rise, by event'],was=['SOV_Khruschev: Push for Increase in Meat Production'])
n('E3','A New Stakhanovite Movement',37,3,50,['E1'],tag='lever',fx=['Records and medals: production up, People irritated'],was=['SOV_Molotov: Launch a New Stakhanovite Movement'])
n('E4','Phase Out Commodity Production',38.5,3,50,['E1','E2'],tag='lever',fx=['Needs the reformers gone and the prices settled: the market shrinks'],was=['SOV_Molotov: Gradually Phase Out Commodity Production'])
n('E5','Combine Study with Production',39.75,3,35,['E2'],tag='lever',fx=['Schools tied to factories'],was=['SOV_Molotov: Combine Study with Production'])
n('E6','Invest in Cybernetics',37.75,4,50,['E3','E4'],tag='lever',fx=['The plan by computer: opens the cybernetics objectives'],was=['SOV_Molotov: Invest in Cybernetics'])
n('E7','Celebrate Soviet Scientists',39.25,4,35,['E5'],tag='lever',fx=['Research up'],was=['SOV_Molotov: Celebrate Soviet Scientists'])
# Abroad: China and Asia
n('W0','Confrontation',49.25,0,35,['EV0'],tag='unlock',fx=['Peaceful coexistence denounced'],was=['SOV_Molotov: Denounce Peaceful Coexistence Doctrine'])
n('K1','A Letter to Mao',41.5,1,35,['W0'],tag='initiative',fx=['The plan\'s third goal: the split healed'],was=['Plan: Reestablish Relations with China'],lk=[['Sends','event to PRC']])
n('K2','Condemn Revisionism Together',43,1,35,['W0'],f='1963.06.14',tag='lever',fx=['The Chinese letter of June 1963 answered in agreement: Yugoslavia isolated'],was=['SOV_Molotov: Formulate Theory on Modern Revisionism'])
n('K3','Cultural Exchange with China and Albania',41.5,2,35,['K1'],tag='initiative',fx=['PRC and ALB opinion up'],was=['SOV_Molotov: Cultural Exchange with China and Albania'])
n('K4','Arms for Hanoi',43,2,35,['K2'],f='1965.02.07',tag='initiative',fx=['With China, not against it'],was=['SOV_Brezhnev: Missile Transfers to Vietnam'],lk=[['Reads','Vietnam events']])
n('K5','A Joint Front in Asia',42.25,3,50,['K3','K4'],tag='initiative',fx=['Needs the exchange and Hanoi: Sino-Soviet joint staff, opens the Chinese alliance objectives'],was=['New'])
n('K6','No Zhenbao',43.75,3,35,['K3'],f='1969.03.02',tag='lever',fx=['The river incident is settled by the joint commission'],was=['New'],lk=[['Reads','zhenbao_island']])
# Abroad: Israel and the Middle East
n('I1','Encourage Israeli Communists',46,1,35,['W0'],tag='initiative',fx=['The plan\'s second goal: funds and advisers for Maki'],was=['Plan: Encourage Israeli Communists'],lk=[['Sends','event to ISR']])
n('I2','Open the Gates for Soviet Jews',47.5,1,35,['W0'],tag='choice',alt=1,fx=['Emigration to Israel allowed: ISR opinion up, Arab opinion down'],was=['New'])
n('I3a','Back Maki',45.5,2,35,['I1'],ex=['I3b'],f='1965.08.01',tag='choice',alt=1,fx=['The Jewish-led party when it splits (real, 1965)'],was=['New'])
n('I3b','Back Rakah',46.5,2,35,['I1'],ex=['I3a'],f='1965.08.01',tag='choice',hist=1,fx=['The Arab-led party (as Moscow did in reality)'],was=['New'])
n('I4','The Six-Day War',48,2,35,['I2|I1'],f='1967.06.05',tag='choice',fx=['Arm the Arabs or keep the Israeli line, by event'],was=['New'],lk=[['Reads','SIX_DAYS_WAR events']])
n('I5','A Red Israel?',46.75,3,50,['I3a|I3b','I4'],tag='lever',fx=['Needs a party and a war line: the Israeli left as a Soviet ally, or the Arab front'],was=['New'])
# Abroad: revolution and the bloc
n('R1','Revive the Komintern',51,1,50,['W0'],tag='lever',fx=['The international reborn'],was=['SOV_Molotov: Revive the Komintern'])
n('R2','Prepare Cuba for an American Invasion',52.5,1,35,['W0'],f='1962.05.24',tag='choice',fx=['Missiles and troops to Cuba'],was=['SOV_Molotov: Prepare Cuba for Possible US Invasion'],lk=[['Answers','cubamc events']])
n('R3','Deal with Eastern Bloc Revisionists',54,1,35,['W0'],tag='lever',fx=['Gomułka and Kádár watched'],was=['SOV_Molotov: Deal with Eastern Bloc Revisionists'])
n('R4','Support Anti-Colonial Insurgencies',50.5,2,50,['R1'],tag='lever',fx=['Arms for Angola, Mozambique and Guinea'],was=['SOV_Molotov: Support Communist and Anti-Colonial Insurgencies'])
n('R5','Covert Support for Western Communists',51.75,2,35,['R1'],tag='lever',fx=['Money for the PCF and PCI'],was=['SOV_Molotov: Covertly Support Communist Movements in the West'])
n('R6','Help Cuba Industrialize',53,2,35,['R2'],tag='initiative',fx=['CUB opinion up'],was=['SOV_Molotov: Help Cuba Industrialize'])
n('R7a','Crush the Prague Spring',54,2,50,['R3'],ex=['R7b'],f='1968.08.20',tag='choice',hist=1,fx=['Invasion of Czechoslovakia'],was=['New'],lk=[['Answers','prague_spring events']])
n('R7b','Depose Dubček from Within',55,2,35,['R3'],ex=['R7a'],f='1968.08.20',tag='choice',alt=1,fx=['A party coup in Prague'],was=['New'],lk=[['Answers','prague_spring events']])
n('R8','The Shock Brigade of the World Proletariat',51.5,3,50,['R4','R5|R6'],tag='lever',fx=['Needs the insurgencies and a Western or Cuban line: opens the arms objectives'],was=['SOV_Molotov: The Shock Brigade of the World Proletariat'])
n('R9','The Polish Revisionists',54.5,3,35,['R7a|R7b'],tag='lever',fx=['Gomułka removed'],was=['SOV_Molotov: The Polish Revisionists'])
START, END = '1961.11.21', '1970.4.1'
ORDER = ('W0 E0 I1 G0 G1 R2 E2 G2 G4b G5 R3 K1 K3 S0 S1 S2 K2 S4 S6 C0 R1 S3 G3 C1 C2 C3 E1 R4 R5 R6 S5 K4 G6 C4 C5 I3b C6 E3 E4 E5 K5 G7 R8 S7 G8 C7 C8 E6 E7 S9 G10 I4 I5 G9 R7a R9 K6 S8').split()
META = dict(
    out='zhemchuzhina_tree_draft.html', title='Zhemchuzhina Tree Draft',
    hero_h='The neo-Stalinist coup, 1961 to 1970: Polina Zhemchuzhina and the Old Guard',
    hero_p='From the team\'s leaders plan: if the Old Guard carries the XXII Congress, Zhukov\'s military government ends and Molotov\'s wife leads the Union. Her goals: rehabilitate Stalin, encourage Israeli communists, and re-establish relations with China, on a confrontation line built from the existing SOV_Molotov tree. She dies on 1 April 1970; Masherov follows.',
    window='Soviet Union · National Focus', sub='P. S. Zhemchuzhina · November 1961 to April 1970 · draft 1',
    nav=[['Plans', 0], ['Stalin\'s name', 22], ['The Old Guard', 26.5], ['Culture', 31.5], ['Economy', 36.5], ['Abroad', 41]],
    histx=22, first='G7', end_label='Zhemchuzhina\'s death', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the default path against the dates',
    links_p='The existing SOV_Molotov tree supplies the neo-Stalinist line; SOV_ZKH.1 and SOV_ZKH.2 frame the tree. Real events stay: Volgograd and the Mausoleum (reversed), Novocherkassk, Cuba, the Sino-Soviet letters, Vietnam, the Maki-Rakah split, the Six-Day War, Prague and Zhenbao.',
    moved_h='Left for other trees', moved_p='Not drafted here.',
    note='From the team\'s <code>Newtrees.drawio</code>, <code>events/SOV_Zhukov_Events.txt</code> and the existing <code>SOV_Molotov.txt</code> and <code>SOV_Kaganovich.txt</code>, 7 Dec 2026. Stalin\'s Name is a proposal. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Zhemchuzhina, 1961-1970 (clicked)', 22, 56]],
    branches=[['Stalin\'s Plan Resumed', 0, 9, 1], ['The Shock Brigade of the World Proletariat', 11, 20, 1], ['Rehabilitate Stalin', 22.5, 25.25], ['The Old Guard Government', 27, 30.5], ['The Cultural Revolution', 32, 35], ['The Economy', 37, 39.75], ['China and Asia', 41.5, 43.75], ['Israel and the Middle East', 45.5, 48], ['Revolution and the Bloc', 50.5, 55]],
    cols=56, split=0, foreign=[[41.5, 55]], inlay=[4.2, 21], rows=8,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>Stalin\'s Name (proposed mechanic)</h3><small>Every clicked focus names what it moves</small>
<p><b>Stalin\'s Name</b> (0 to 5) measures how far the 1956 condemnation is undone. It rises with the Mausoleum, Stalingrad, the statues, the retraction of the Secret Speech, Vasily Stalin\'s release and the 1969 jubilee. Each step raises stability and communism support, lowers research speed and Western opinion, and irritates the Baltic and Georgian republics. At 5 the Cult of Lenin-Stalin is official.</p>
<p><b>Zhukov</b> is retired at once; the Army stays irritated until the Zhukovites are purged. <b>Her death (1 Apr 1970):</b> SOV_ZKH.2 makes Masherov General Secretary (the plan: escalation; reform the economy, rebuild Soviet culture).</p>'''))
