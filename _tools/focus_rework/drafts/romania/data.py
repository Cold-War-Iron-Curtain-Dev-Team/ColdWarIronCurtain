# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# ---------- THE FIRST FIVE-YEAR PLAN (objective plan: root, 5 themes x 2, capstone) ----------
n('E0','The State Plan',4.5,0,0,tag=O,obj=[['Opens the plan',1,1]],fx=['Always bypassed: the One-Year Plans of 1949 and 1950 lead into the First Five-Year Plan (event, 1 Jan 1951)'],was=['The One Year Plan','Complete the Nationalization Process'])
n('EH','Heavy Industry',0.5,1,0,['E0'],tag=O,obj=[['Civilian factories',21,30]],fx=['Industrial research bonus'],was=['Expand Heavy Industry','Emphasize Heavy Industry'])
n('EO','The Oil of Ploiești',2.5,1,0,['E0'],tag=O,obj=[['Oil extracted',140,200]],fx=['Oil on Prahova'],was=['New'])
n('EE','The Electrification Plan',4.5,1,0,['E0'],tag=O,obj=[['Power plants',6,15]],fx=['Electrification of the 1950 ten-year plan: infrastructure'],was=['Electrical Equipment Production'])
n('ET','Transport and the Canal',6.5,1,0,['E0'],tag=O,obj=[['State infrastructure',40,60]],fx=['Construction speed'],was=['Infrastructure Investments'])
n('EA','The Socialist Countryside',8.5,1,0,['E0'],tag=O,obj=[['Agro-industrial complexes',6,20]],fx=['Agriculture research bonus'],was=['Agricultural Modernization'])
n('EH1','Hunedoara Steel Works',0,2,0,['EH'],tag=O,obj=[['Steel mills in Hunedoara',1,3]],fx=['Steel on Hunedoara'],was=['Galeti Steel Plant (the Galați works are 1960s)','Expand Lead Mining'])
n('EH2','Machine Building',1,2,0,['EH'],tag=O,obj=[['Factories in Brașov and Bucharest',3,6]],fx=['Machine tool bonus; Steagul Roșu truck works'],was=['Expand Machine Building','Rapid Industrialization'])
n('EO1','Ploiești Refineries',2,2,0,['EO'],tag=O,obj=[['Refineries',3,6]],fx=['Fuel production up'],was=['New'])
n('EO2','The Moldavian Oilfields',3,2,0,['EO'],tag=O,obj=[['Oil from Bacău',0,20]],fx=['Resource on Bacău'],was=['New'])
n('EE1','The Bicaz Dam',4,2,0,['EE'],tag=O,obj=[['Water infrastructure in Neamț',0,1],['Hydro plant in Neamț',0,1]],fx=['Begun 1950; renewable power'],was=['New'])
n('EE2','Thermal Power Stations',5,2,0,['EE'],tag=O,obj=[['Fossil-fuel power plants',5,12]],fx=['Power output up'],was=['New'])
n('ET1','The Danube-Black Sea Canal',6,2,0,['ET'],tag=O,obj=[['Canal labour camps running (Securitate branch)',1,1],['Water infrastructure in Constanța',0,1]],fx=['Water tier up on Constanța; halted in 1953 on the historical path'],was=['New'])
n('ET2','Railways and Roads',7,2,0,['ET'],tag=O,obj=[['Infrastructure',70,100]],fx=['Supply up'],was=['New'])
n('EA1','State Farms',8,2,0,['EA'],tag=O,obj=[['State farms (agro-industrial complexes)',6,12]],fx=['Food production up'],was=['Encourage Peasant Migration'])
n('EA2','Machine and Tractor Stations',9,2,0,['EA'],tag=O,obj=[['Collectives founded (Countryside branch)',0,1],['Agriculture technology',1,1]],fx=['Agriculture bonus'],was=['Forced Industrialization (rural side)'])
n('EZ','Fulfil the First Five-Year Plan',4.5,3,0,['EH1','EH2','EO1','EO2','EE1','EE2','ET1','ET2','EA1','EA2'],tag=O,obj=[['Plan objectives fulfilled',3,10]],fx=['Sets the flag the Second Five-Year Plan reads after 1955'],was=['The First Five Year Plan','Complete the Second Year Plan'])
# ---------- THE ROMANIAN PEOPLE'S ARMY (objective plan) ----------
n('R0','The Romanian People\'s Army',15.5,0,0,tag=O,obj=[['Opens the plan',1,1]],fx=['Always bypassed: army, air and navy experience'],was=['The Romanian People\'s Army'])
n('RA','The Land Forces',11.5,1,0,['R0'],tag=O,obj=[['Divisions',14,20]],fx=['Army experience'],was=['Romanian People\'s Land Forces'])
n('RF','The Air Force',13.5,1,0,['R0'],tag=O,obj=[['Aircraft in service',120,300]],fx=['Air experience'],was=['Romanian People\'s Airforce'])
n('RN','The Navy',15.5,1,0,['R0'],tag=O,obj=[['Ships in service',18,30]],fx=['Navy experience'],was=['Romanian People\'s Navy','Establish the Naval Forces Headquarters'])
n('RP','The Party in the Army',17.5,1,0,['R0'],tag=O,obj=[['Pre-war officer corps purged (flag from The Securitate\'s Mandate)',0,1]],fx=['Political officers idea'],was=['Purge Non Communists'])
n('RW','The Western Frontier',19.5,1,0,['R0'],tag=O,obj=[['Forts on the Yugoslav border',4,12]],fx=['Fort construction speed'],was=['New'])
n('RA1','Soviet Weaponry',11,2,0,['RA'],tag=O,obj=[['Infantry equipment',9000,25000]],fx=['Licence: Soviet small arms'],was=['Soviet Weaponry'])
n('RA2','Soviet Tanks',12,2,0,['RA'],tag=O,obj=[['Medium tanks',80,300]],fx=['Armour bonus'],was=['Import Soviet Tanks'])
n('RF1','Jet Fighters',13,2,0,['RF'],tag=O,obj=[['Jet fighters',40,150]],fx=['Jet fighter bonus'],was=['Soviet Yak-15s','Import Soviet LA-9s','Acquire MiG 15s'])
n('RF2','Modern Airbases',14,2,0,['RF'],tag=O,obj=[['States with level 5 air base',1,3]],fx=['Air base construction speed'],was=['Construct Modern Airbases'])
n('RN1','The Dobrogea Shipyards',15,2,0,['RN'],tag=O,obj=[['Dockyards in Constanța',2,4]],fx=['Naval production'],was=['Expand Dobrogea Shipyards'])
n('RN2','Coastal Defences',16,2,0,['RN'],tag=O,obj=[['Coastal forts in Constanța',1,3]],fx=['Naval infantry bonus'],was=['Naval Infantry Recruitment','Coastal Defenses'])
n('RP1','Political Officers',17,2,0,['RP'],tag=O,obj=[['Divisions with a political officer',6,20]],fx=['Political commissars idea'],was=['Purge Non Communists'])
n('RP2','Soviet Advisers',18,2,0,['RP'],tag=O,obj=[['Soviet advisers present (Soviet Advisers in the Ministries)',0,1]],fx=['soviet_advisors idea'],was=['Soviet Advisors'])
n('RW1','The Banat Fortifications',19,2,0,['RW'],tag=O,obj=[['Forts in Timiș and Caraș',3,10]],fx=['Defence bonus on the frontier'],was=['New'])
n('RW2','Divisions on the Frontier',20,2,0,['RW'],tag=O,obj=[['Divisions in the Banat',2,6]],fx=['Read by the Soviet Plan an Intervention chain'],was=['New'])
n('RZ','A Soviet-Model Army',15.5,3,0,['RA1','RA2','RF1','RF2','RN1','RN2','RP1','RP2','RW1','RW2'],tag=O,obj=[['Army objectives fulfilled',2,10]],fx=['Counts toward the Soviet Arsenal objective The Armies of the People\'s Democracies','Read by the Warsaw Pact content after 1955'],was=['New'])
# ---------- POLITICS (clicked) ----------
n('P0','Secretary Gheorghiu-Dej',27,0,35,tag='unlock',hist=1,fx=['Opens the party, the Securitate and the countryside','Party balance between the home communists and the Muscovites (Pauker, Luca, Georgescu)'],was=['Secretary Gheorghiu Dej','The Sovietization of Romania'],lk=[['Proposed','a ROM party balance: home communists against Muscovites (balance of power, not built)']])
n('P1','Verify the Party Membership',22,1,50,['P0'],tag='lever',hist=1,fx=['A quarter of members expelled: party discipline up, popularity down','Balance toward the home communists'],was=['Increase Party Membership (reversed)'])
n('P2','The Pătrășcanu File',24,1,35,['P0'],tag='lever',hist=1,fx=['The arrested minister\'s case is reopened for a show trial'],was=['Begin the Purges'])
n('P3','The Currency Reform',22,2,50,['P1'],f='1952.01.28',tag='lever',hist=1,fx=['cwic_modify_inflation_rate_effect down; savings wiped: stability down','Blame falls on Luca\'s finance ministry: balance toward the home communists'],was=['New'])
n('P4a','Prepare the Pătrășcanu Trial',24,2,35,['P2'],ex=['P4b'],tag='choice',hist=1,fx=['The trial is set; execution follows in 1954, in the succession window'],was=['Execute Patrascanu'],lk=[['Sends','Romania_Purge.5 after 1953']])
n('P4b','Rehabilitate Pătrășcanu',25,2,35,['P2'],ex=['P4a'],tag='choice',alt=1,fx=['A national communist rival kept alive; Yugoslav opinion up'],was=['Rehabilitate Patrascanu'])
n('P5a','Purge the Muscovite Faction',22,3,35,['P3'],ex=['P5b'],f='1952.05.26',tag='choice',hist=1,fx=['Luca arrested, Pauker and Georgescu removed (the May 1952 plenum)'],was=['Purge the Muscovite Faction','Sideline Pauker','Scapegoat the Muscovite Faction'],lk=[['Sends','Romania_Purge.1 and Romania_Purge.4'],['Needs','Moscow\'s consent: event to SOV, answered by the Soviet Court branch']])
n('P5b','Purge Gheorghiu-Dej',23,3,35,['P3'],ex=['P5a'],f='1952.05.26',tag='choice',alt=1,fx=['Ana Pauker leads the party'],was=['Purge Gheorghiu Dej'],lk=[['Sends','Romania_Purge.2']])
n('P6a','Gheorghiu-Dej Takes the Government',22,4,35,['P5a'],f='1952.06.02',tag='lever',hist=1,fx=['Party and state in one hand; Groza moves to the presidency of the Assembly'],was=['New'])
n('P6b','Pauker\'s Government',23,4,35,['P5b'],tag='lever',alt=1,fx=['Slower collectivisation, closer to Moscow\'s Muscovites'],was=['New'])
n('P7','The 1952 Constitution',22.5,5,50,['P6a|P6b', 'P4a|P4b'],f='1952.09.24',tag='lever',hist=1,fx=['Soviet-model constitution; creates the Hungarian Autonomous Region','Softens hungarian_seperatism'],was=['New'],lk=[['Reads','hungarian_seperatism (Romania\'s starting idea)'],['Feeds','the Hungarian tree\'s minority events']])
n('S1','The Securitate\'s Mandate',27,1,35,['P0'],tag='unlock',hist=1,fx=['Opens repression; sets the flag The Party in the Army objective reads'],was=['Launch Raids on Fascist Resistance','Strengthen State Security'])
n('S2','Hunt the Mountain Partisans',26,2,50,['S1'],tag='lever',hist=1,fx=['banditry weakened; the Făgăraș and Banat groups broken up'],was=['Strike the Bandits','Crush the Chiaburi (armed side)'])
n('S3','The Pitești Experiment',27,2,35,['S1'],tag='lever',alt=1,fx=['Prisoner "re-education": stability down, resistance down; shut down in 1951'],was=['The Pitesti Prison','Establish Penal Prisons'])
n('S4','The Canal Labour Camps',28,2,50,['S1'],tag='lever',hist=1,fx=['Opens the Danube-Black Sea Canal objective; stability down'],was=['Allow Extra Judicial Proceedings'])
n('S5','The Bărăgan Deportations',26,3,35,['S2', 'S4'],f='1951.06.18',tag='lever',hist=1,fx=['Banat border population deported: frontier objectives easier; Yugoslav opinion down'],was=['New'],lk=[['Feeds','The Western Frontier objectives'],['Reads','the Tito-Stalin split']])
n('S6a','Let the Jews Emigrate',27,3,35,['S1'],ex=['S6b'],f='1950.01.01',tag='choice',hist=1,fx=['About 100,000 leave for Israel by 1952; ISR opinion up, manpower down'],was=['Facilitate Jewish Emigration','Allow Jewish Emigration'],lk=[['Feeds','Israeli immigration events']])
n('S6b','Close the Gates',28,3,35,['S1'],ex=['S6a'],tag='choice',alt=1,fx=['Emigration stopped; ISR opinion down'],was=['New'])
n('S7','The Red Patriarch',29,1,35,['P0'],tag='lever',hist=1,fx=['Patriarch Justinian aligns the Orthodox Church; communist popularity up'],was=['The Red Patriarch','Increase Collaboration with the Orthodox Church'])
n('S8','Try the Catholic Bishops',29,2,35,['S7'],tag='lever',alt=1,fx=['Catholic hierarchy imprisoned; Vatican and Italian opinion down'],was=['Crackdown on Non Orthodox Religions'])
n('K0','Begin the Collectivization',31,1,35,['P0'],tag='unlock',hist=1,fx=['The March 1949 plenum line: opens the countryside choices'],was=['Launch the Collectivization Campaign','Begin the Collectivization (Gheorghiu-Dej tree)'])
n('K1a','Emulate Soviet Collectivization',30,2,35,['K0'],ex=['K1b','K1c'],tag='choice',alt=1,fx=['Luca\'s line: fast and violent'],was=['Emulate Soviet Collectivization','Empower Vasile Luca'])
n('K1b','Shy Collectivization',31,2,35,['K0'],ex=['K1a','K1c'],tag='choice',hist=1,fx=['Pauker\'s line: slower, voluntary in name; Pauker is later blamed for it'],was=['Shy Collectivization'])
n('K1c','Limit Collectivization',32,2,35,['K0'],ex=['K1a','K1b'],tag='choice',alt=1,fx=['Defy Moscow\'s pace; Soviet opinion down'],was=['Limit Collectivization'])
n('K2a','Mass Arrests of Chiaburi',30,3,50,['K1a'],tag='lever',alt=1,fx=['Kulak arrests and show trials: State Farms objective faster, stability down'],was=['Mass Arrest Chiaburs','Peasant Show Trials','Deport Unloyal Peasants','Denounce Class Enemies'])
n('K2b','Convince the Peasants',31,3,35,['K1b'],tag='lever',hist=1,fx=['Propaganda and cadres in the villages'],was=['Convince the Peasants','Deploy Cadres to the Fields','Pro Collectivist Propaganda'])
n('K2c','Permit Private Agriculture',32,3,35,['K1c'],tag='lever',alt=1,fx=['Food output up, collectives objective stalls'],was=['Permit Private Agriculture','Empower the Peasants Choice'])
n('K3','Correct the Right Deviation',30.5,4,50,['K2a|K2b', 'P3'],f='1952.07.01',tag='lever',hist=1,fx=['After the purge, collectivisation resumes at Moscow\'s pace','Sets the Collectives founded flag'],was=['Establish Collectives','Destroy the Traditional Village','Coerced Collectivization'])
n('K4','Disobey Stalin\'s Orders',32,4,50,['K2c'],tag='choice',alt=1,fx=['An early national road: Soviet opinion down, autonomy up'],was=['Disobey Stalins Orders','Halt the Collectivization'])
# ---------- FOREIGN (clicked) ----------
n('F0','Host the Cominform',39,0,35,tag='unlock',hist=1,fx=['Bucharest is the Cominform\'s seat: opens Moscow, Tito, the Balkans and the wider world'],was=['New'])
n('M1a','Serve the Sovroms',34,1,35,['F0'],ex=['M1b'],tag='choice',hist=1,fx=['The joint companies take oil, timber and uranium: SOVROMS kept'],was=['New'],lk=[['Answers','Soviet focus The Joint-Stock Companies (events to members)'],['Reads','SOVROMS (Romania\'s starting idea)']])
n('M1b','Haggle over the Sovroms',35,1,35,['F0'],ex=['M1a'],tag='choice',alt=1,fx=['Smaller Soviet shares; Soviet opinion down'],was=['End the SOVROMS (early)'],lk=[['Answers','Soviet focus The Joint-Stock Companies: counter-offer'],['Answers','Soviet focus Credits for the Bloc: accepted']])
n('M2','Soviet Advisers in the Ministries',34,2,35,['M1a|M1b'],tag='lever',hist=1,fx=['soviet_advisors: opens the Soviet Advisers army objective'],was=['Soviet Advisors'],lk=[['Answers','Soviet focus Advisers for the People\'s Democracies'],['Opens','Army objective Soviet Advisers']])
n('M3','Uranium for Moscow',35,2,35,['M1a|M1b'],tag='lever',hist=1,fx=['Sovromcuarț mines Romanian uranium for the Soviet bomb'],was=['New'],lk=[['Feeds','Soviet objective Early Atomic Research (reactors)']])
n('M4','The Bessarabian Question',36,1,50,['F0'],tag='initiative',alt=1,fx=['Ask for the Moldavian SSR back: the USSR answers by event, almost certainly no'],was=['New'],lk=[['Sends','an event to SOV']])
n('T1','The Cominform Line on Tito',37,1,35,['F0'],tag='lever',hist=1,fx=['Embargo and propaganda against Yugoslavia'],was=['New'],lk=[['Answers','Soviet focus Tighten the Cominform Blockade']])
n('T2a','Border Provocations',37,2,35,['T1'],ex=['T2b'],tag='choice',hist=1,fx=['Incidents on the Banat border; frontier objectives matter'],was=['New'],lk=[['Answers','Soviet focus Plan an Intervention: Romania joins the build-up'],['Feeds','The Western Frontier objectives']])
n('T2b','A Quiet Frontier',38,2,35,['T1'],ex=['T2a'],tag='choice',alt=1,fx=['Refuse a front role: Soviet opinion down, Yugoslav opinion up'],was=['New'],lk=[['Answers','Soviet focus Plan an Intervention: refused']])
n('T3','Normalise with Belgrade',38,3,35,['T2a|T2b', 'G2'],tag='choice',alt=1,fx=['Only if Moscow has let Tito be'],was=['New'],lk=[['Reads','the Soviet Let Tito Be flag']])
n('G1','Shelter the Greek Partisans',40,1,35,['F0'],u='1949.10.16',tag='initiative',hist=1,fx=['Hospitals and supplies for the Democratic Army; bypassed when the war ends'],was=['New'],lk=[['Reads','Greek Provisional Government at war'],['Answers','Soviet focus Throw Away the Agreements']])
n('G2','Settle the Greek Exiles',40,2,35,['G1'],tag='lever',alt=1,fx=['Defeated partisans and evacuated children settled; manpower up'],was=['New'])
n('Q1','Aid for Korea',41,1,35,['F0'],f='1950.07.01',tag='initiative',hist=1,fx=['Needs korean_war: medical teams and supplies to North Korea'],was=['New'],lk=[['Reads','korean_war'],['Sends','send_equipment to the KPA']])
n('Q2','Korean War Orphans',41,2,35,['Q1'],f='1952.01.01',tag='lever',alt=1,fx=['Children taken in; KPA opinion up'],was=['New'])
n('H1','The Hungarian Question',42,1,35,['F0'],tag='choice',alt=1,fx=['The Transylvanian minority in talks with Budapest'],was=['New'],lk=[['Reads','hungarian_seperatism'],['Feeds','the Hungarian tree\'s 1950s content']])
n('U1','Apply to the United Nations',43,1,35,['F0'],tag='initiative',alt=1,fx=['Queues a UN membership resolution; vetoed by the West until the 1955 package'],was=['New'],lk=[['Sends','UN_QUEUE_SCRIPTED_RESOLUTION']])
n('EVD','Stalin dies, 5 Mar 1953',22.5,6,0,['P7'],tag='event',kind='event',fx=['The succession window: Pătrășcanu\'s execution, the Second Five-Year Plan, de-Stalinisation'],was=[])

# ---------- timing and page ----------
n('M5','Comecon Terms',35,3,35,['M2','M3'],tag='lever',hist=1,fx=['Needs the advisers and the uranium deal: Romania\'s place in the plan of the bloc'],was=['New'])
n('U2','Bucharest Hosts the Peace Partisans',42.75,2,35,['H1','U1'],tag='lever',hist=1,fx=['Needs the Hungarian line and the UN application: Bucharest as a showcase'],was=['New'])
n('G3','Macedonian Exiles in Romania',39.5,3,35,['G2'],tag='lever',hist=1,fx=['The Greek partisans\' children and fighters settled in Romanian towns'],was=['New'])
START, END = '1949.5.23', '1953.3.5'
ORDER = ('F0 G1 P0 S1 S4 T1 S6a K0 K1b P1 S3 Q1 M1a M2 S7 P2 S2 M3 T2a K2b S5 S8 G2 P4a Q2 P3 P5a P6a K3 P7').split()
META = dict(
    out='romania_tree_draft.html', title='Romania Tree Refactor Draft',
    hero_h='Romania 1949 to 1953: the plan and the army are played, the party struggle is clicked',
    hero_p='Same method as the Stalin draft. Romania\'s First Five-Year Plan and the Romanian People\'s Army become objective plans with the same shape: a root, five themes of two objectives, a capstone. The clicked tree follows Gheorghiu-Dej against the Muscovites, the Securitate and the countryside, and its foreign policy answers the Soviet draft\'s focuses that reach Bucharest. Progress numbers are sample values.',
    window='Romania · National Focus', sub='Gheorghe Gheorghiu-Dej · May 1949 to March 1953 · draft 1',
    nav=[['Plans', 0], ['Politics', 22], ['Foreign policy', 33]], histx=22, first='EE1', end_label='Stalin dies',
    timeline_h='Timeline check: the historical path against the dates',
    links_p='A satellite\'s foreign policy is mostly answering Moscow. These Soviet draft focuses send Bucharest an event; the Romanian focus in the last column decides the answer. World flags set by other content open or bypass the situational focuses.',
    moved_h='Moved to the succession window', moved_p='Dated after March 1953 in the current tree, so they belong in a later Romanian tree.',
    note='From a static parse of <code>development-branch</code>, 7 Dec 2026. New and not built: both objective plans, the progress counter and inlay, the party balance, and the Soviet events these focuses answer (they come from the Soviet draft). Objective trigger names and state names are proposals. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Focus tree: what the player clicks', 22, 43]],
    branches=[['The First Five-Year Plan', 0, 9, 1], ['The Romanian People\'s Army', 11, 20, 1], ['The Party', 22, 25], ['The Securitate', 26, 29], ['The Countryside', 30, 32], ['Moscow', 34, 36], ['Tito and the Balkans', 37, 40], ['Korea and the World', 41, 43]],
    cols=44, split=33, inlay=[4, 21])
