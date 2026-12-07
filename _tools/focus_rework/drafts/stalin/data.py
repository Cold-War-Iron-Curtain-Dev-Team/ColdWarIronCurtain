# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# ---------- FIVE-YEAR PLANS (existing objective branch, kept) ----------
n('E0','The Fourth and Fifth Five-Year Plan',3,0,0,tag=O,obj=[['Opens the plan',1,1]],fx=['Always bypassed: opens the plan'],was=['Kept as is'])
n('E1','Early Atomic Research & Strategic Science',0,1,0,['E0'],tag=O,obj=[['First atomic test (event 29 Aug 1949)',0,1],['Nuclear reactors',1,2]],fx=['ICBM research bonus, Kurchatov gains Nuclear Specialist','3 infrastructure, 3 state infrastructure'],was=['Kept'])
n('E5','Complete the Don-Volga Canal',2,1,0,['E0'],tag=O,obj=[['Canal finished (event)',0,1],['Volga and Don states with water infrastructure',4,6],['Technology water_I',0,1]],fx=['Existing reward kept'],was=['Kept'])
n('E7','Rebuild Soviet Agriculture',4,1,0,['E0'],tag=O,obj=[['Agro-industrial complexes',103,150],['Rubber',0,1],['Technology organic_I',1,1]],fx=['Agriculture research bonuses'],was=['Kept'])
n('E10','Set up the COMECON',5,1,0,['E0'],tag=O,obj=[['Marker',1,1]],fx=['Always bypassed today. Proposal: objective "4 sphere members in COMECON"'],was=['Kept'])
n('E11','Rebuild the Armed Forces of the Union',6,1,0,['E0'],tag=O,obj=[['Expand MiG-15 Production (Arsenal)',0,1],['The Berkut System (Arsenal)',1,1],['A Fleet of Submarines (Arsenal)',0,1]],fx=['Now reads the Arsenal of Socialism objectives instead of clicked military focuses'],was=['Kept; bypass rewired'])
n('E2','Electrification of the Economy',0,2,0,['E1'],tag=O,obj=[['Coal extracted',278,350],['Nuclear power plants',0,1],['Fossil-fuel power plants',96,115]],fx=['3 infrastructure, 3 state infrastructure'],was=['Kept'])
n('E4','Complete Ukrainian Reconstruction',1,2,0,['E1','E5'],tag=O,obj=[['UPA leader killed (event 5 Mar 1950, or Pacify Western Ukraine)',1,1],['Ukrainian states rebuilt to target',3,6]],fx=['Removes UIA cores, development progress'],was=['Kept'])
n('E6','Expand Transportation Infrastructure',2,2,0,['E5'],tag=O,obj=[['State infrastructure',141,175],['Infrastructure',122,150],['Technologies',1,2]],fx=['Existing reward kept'],was=['Kept'])
n('E9','Boost Petroleum Refining',4,2,0,['E7'],tag=O,obj=[['Oil',210,250],['Synthetic refineries',5,8]],fx=['Oil on named states'],was=['Kept'])
n('E8','Invest in the Baltics',5,2,0,['E7','E11'],tag=O,obj=[['Compliance Estonia',44,50],['Compliance Latvia',47,50],['Compliance Lithuania',51,50]],fx=['Removes Baltic cores, development progress'],was=['Kept'])
n('E12','Raise Living Standards',6,2,0,['E11'],tag=O,obj=[['National HDI',0.64,0.68]],fx=['Economic boost'],was=['Kept'])
n('E14','The Sixth Five-Year Plan',3,3,0,['E2','E6','E9','E12'],tag=O,obj=[['Branches fulfilled',1,4]],fx=['Development spending up; carries into the succession window'],was=['Kept; World Peace Council moved to foreign policy'])

# ---------- ARSENAL OF SOCIALISM (objective plan, symmetric: root, 5 theme heads, 10 objectives, 1 capstone) ----------
n('M0','The Armed Forces of the Union',12.5,0,0,tag=O,obj=[['Opens the plan',1,1]],fx=['Always bypassed: opens the plan','Army, air and navy experience'],was=['The Soviet Armed Forces'])
n('MA','The Soviet Army',8.5,1,0,['M0'],tag=O,obj=[['Divisions in the field',138,150],['Airborne divisions',4,10]],fx=['Army experience; War Ministry seat in the Presidium'],was=['The Soviet Army','Expand the VDV'])
n('MF','The Soviet Air Force',10.5,1,0,['M0'],tag=O,obj=[['Jet fighters in service',420,1500]],fx=['Air experience'],was=['The Soviet Airforce'])
n('MD','Air Defence of the Country',12.5,1,0,['M0'],tag=O,obj=[['Radar stations across the Union',14,25]],fx=['Air defence bonus'],was=['New head for the PVO'])
n('MN','The Soviet Navy',14.5,1,0,['M0'],tag=O,obj=[['Ships in service',164,200],['Black Sea dockyards',6,10]],fx=['Navy experience; Navy Ministry seat'],was=['The Soviet Navy','Modernize the Black Sea Shipyards'])
n('MB','The Armies of the People\'s Democracies',16.5,1,0,['M0'],tag=O,obj=[['Sphere members fielding 10+ divisions',2,3],['Equipment delivered to sphere members',18000,50000]],fx=['Licence production bonuses for every member'],was=['New (Standardise on Soviet Arms merged in)'])
n('MA1','Mass Production of the T-54',8,2,0,['MA'],tag=O,obj=[['Medium tanks in stock or service',1240,3000]],fx=['Armour production cost down'],was=['Begin Mass Production of the T54'])
n('MA2','Rapid Adoption of the AK-47',9,2,0,['MA'],tag=O,obj=[['New infantry equipment',31000,60000]],fx=['Infantry equipment production up'],was=['Rapid Adoption of the AK47'])
n('MF1','Expand MiG-15 Production',10,2,0,['MF'],tag=O,obj=[['MiG-15 in stock or service',380,1000]],fx=['Jet fighter production cost down'],was=['Expand MiG 15 Production'])
n('MF2','Long-Range Aviation',11,2,0,['MF'],tag=O,obj=[['Strategic jet bomber technology',0,1],['Jet bombers in service',0,50]],fx=['Bomber research bonus'],was=['Develop the Tu-16 Bomber'])
n('MD1','The Berkut System',12,2,0,['MD'],tag=O,obj=[['Moscow radar level',2,5],['Moscow anti-air level',3,5]],fx=['Moscow air defence'],was=['The Berkut System'])
n('MD2','Far Eastern Air Defence',13,2,0,['MD'],tag=O,obj=[['Sakhalin and Kuril states with level 5 air base',1,3]],fx=['Air base construction speed'],was=['Develop Sakhalin Airfields'])
n('MN1','Project 30bis',14,2,0,['MN'],tag=O,obj=[['Destroyers',22,40]],fx=['Destroyer hull bonus'],was=['Project 30bis'])
n('MN2','A Fleet of Submarines',15,2,0,['MN'],tag=O,obj=[['Submarine technology',1,2],['Submarines',61,100]],fx=['Submarine production bonus'],was=['Study German Submarine Designs','Ramp Up Submarine Production'])
n('MB1','Rebuild the Polish Army',16,2,0,['MB'],tag=O,obj=[['Polish divisions',12,20]],fx=['Poland: army experience, Soviet officer corps idea'],was=['New'])
n('MB2','Arm the Barracked People\'s Police',17,2,0,['MB'],tag=O,obj=[['KVP founded (German Question focus)',0,1],['GDR divisions',0,6]],fx=['GDR: infantry equipment'],was=['New'])
n('MZ','A Joint Command',12.5,3,0,['MA1','MA2','MF1','MF2','MD1','MD2','MN1','MN2','MB1','MB2'],tag=O,obj=[['Arsenal objectives fulfilled',4,10]],fx=['Sets the flag the Warsaw Pact focus reads after 1953','Supersonic fighters and the VDV expansion follow in the succession window'],was=['Invest in Supersonic Fighters (moved later)'])
#POL
# ---------- POLITICS (clicked) ----------
n('P0','Late Stalinism',23,0,35,tag='unlock',hist=1,fx=['Opens the court, ideology and security branches','Presidium panel shows the factions'],was=['New root'])
n('C1','The Leningrad Affair',20,1,50,['P0'],f='1949.08.13',tag='lever',hist=1,fx=['Fires Stalin_Purge.1; Kuznetsov and Voznesensky purged','Presidium: Leningrad seats vacated, Malenkov and Beria fill them'],was=['Purge the Leningrad Dissenters'])
n('C2','Recall Khrushchev to Moscow',20,2,35,['C1'],f='1949.12.16',tag='lever',hist=1,fx=['Khrushchev takes the Moscow party seat: a counterweight to Malenkov and Beria'],was=['New'])
n('C3a','Elevate Malenkov',19,3,35,['C2'],ex=['C3b'],tag='choice',hist=1,fx=['Malenkov runs the party apparatus; his faction gains seats'],was=['New'])
n('C3b','Lean on Beria',21,3,35,['C2'],ex=['C3a'],tag='choice',alt=1,fx=['Beria\'s security empire grows; his faction gains seats'],was=['New'])
n('C4a','The Mingrelian Affair',19,4,50,['C3a|C3b'],ex=['C4b'],f='1951.11.09',tag='choice',hist=1,fx=['Strike at Beria\'s Georgian network: Beria loses seats','Fires Stalin_Purge.2'],was=['Further Investigate the Mingrelian Affair'])
n('C4b','Shield Beria',21,4,35,['C3a|C3b'],ex=['C4a'],f='1951.11.09',tag='choice',alt=1,fx=['The Georgian case is dropped; Beria owes Stalin'],was=['New'])
n('C5','The 19th Party Congress',20,5,50,['C4a|C4b', 'C9|C10'],f='1952.10.05',tag='lever',hist=1,fx=['Presidium expanded to 25 seats: the old guard is diluted','Party renamed CPSU','Cost was 0: now 50 days'],was=['The 19th Congress of the Communist Party'])
n('C7a','The Doctors\' Plot',19,6,35,['C5', 'C11|C12'],ex=['C7b','C7c'],f='1952.11.04',tag='choice',hist=1,fx=['Arrests begin; announced by event on 13 Jan 1953','Sets the flag the Troika branch reads'],was=['Arrest the Treasonous Doctors'])
n('C7b','Arrest the Beria Clique',20,6,35,['C5', 'C11|C12'],ex=['C7a','C7c'],f='1952.11.04',tag='choice',alt=1,fx=['Beria removed before Stalin dies'],was=['Arrest The Beria Clique For Treason'])
n('C7c','Name a Successor',21,6,35,['C5', 'C11|C12'],ex=['C7a','C7b'],f='1952.11.04',tag='choice',alt=1,fx=['The strongest faction in the Presidium inherits openly: the Troika opens settled'],was=['New'])
n('I1','The Zhdanov Doctrine',23,1,35,['P0'],tag='unlock',hist=1,fx=['Communism drift up, research speed down','Fires sov_german_question.1'],was=['The Zhdanov Doctrine'])
n('I2','The Anti-Cosmopolitan Campaign',22,2,35,['I1'],tag='lever',alt=1,fx=['Molotov\'s faction weakened through his wife\'s case','Israel opinion down'],was=['Part of Dismantle the JAC'])
n('I3','The Pavlovian Session',23,2,50,['I1'],f='1950.06.28',tag='lever',hist=1,fx=['Timed idea idea_SOV_Pavlovian_Session'],was=['Hold The Pavlovian Session'])
n('I4','The JAC Trial',22,3,35,['I2'],f='1952.05.08',tag='lever',alt=1,fx=['Fires Stalin_Jew.1'],was=['Dismantle The Jewish Anti-Fascist Committee'])
n('I5a','Lysenko Triumphant',23,3,35,['I3'],ex=['I5b'],tag='choice',alt=1,fx=['Agriculture research slower, stability up'],was=['New'])
n('I5b','Quietly Protect the Physicists',24,3,35,['I3'],ex=['I5a'],tag='choice',hist=1,fx=['The atomic project is spared ideological campaigns: nuclear research up'],was=['New'])
n('I6','Economic Problems of Socialism',23,4,35,['I5a|I5b', 'I7'],f='1952.09.01',tag='lever',hist=1,fx=['Stalin\'s last treatise sets the Congress line: planned economy step'],was=['New'])
n('S1','The Organs',26,1,35,['P0'],tag='unlock',hist=1,fx=['Opens the security branch'],was=['New'])
n('S2','Pacify Western Ukraine',25,2,50,['S1'],tag='lever',hist=1,fx=['Clears the remaining UPA bands: Ukrainian compliance up','If Shukhevych is still alive (off-history), sets Shukhevych_Eliminated_Token'],was=['New (Shukhevych\'s death is an event, 5 Mar 1950)'])
n('S3','Crush the Forest Brothers',26,2,50,['S1'],tag='lever',hist=1,fx=['Baltic compliance up: feeds Invest in the Baltics'],was=['New'])
n('S5','Arrest Abakumov',27,2,35,['S1'],f='1951.07.12',tag='lever',hist=1,fx=['MGB purged; Beria loses a protégé, Ignatiev rises'],was=['New'])
n('S4a','The Great Construction Camps',25,3,35,['S2|S3'],ex=['S4b'],tag='choice',hist=1,fx=['Gulag labour: Don-Volga and power-plant objectives build faster','Stability down'],was=['Deport Black Sea Greeks and Operation North become events'])
n('S4b','Release the Invalids',26,3,35,['S2|S3'],ex=['S4a'],tag='choice',alt=1,fx=['Stability up, construction slower'],was=['New'])
n('S6','Reorganise the Organs',27,3,35,['S5', 'S2|S3'],tag='lever',alt=1,fx=['MGB and MVD balance decides who holds security when Stalin dies'],was=['New'])

# ---------- FOREIGN (clicked) ----------
n('F0','The Two-Camp Doctrine',40,0,35,tag='unlock',hist=1,fx=['Opens East Asia, the bloc, the southern flank and the West','Decisions: Recognise the PRC, the GDR and the DRV on their founding'],was=['The Percentage Agreements (1944 history)'],lk=[['Reads','sov_german_question.1 opening event']])
# Germany
n('G1','The German Question',30,0,35,tag='unlock',hist=1,fx=['A root of its own, so the August 1949 election can be reached'],was=['The German Question (tree and Notes branch)'],lk=[['Sends','sov_german_question.1']])
n('G2','Interfere in the Bundestag Election',29,1,35,['G1'],u='1949.08.14',tag='initiative',hist=1,fx=['KPD vote share up in the West German election','Bypassed after the election'],was=['Interfere in the 1949 West German Elections','Infiltrate the KPD'],lk=[['Sends','SOV_WGR.1 to West Germany'],['Reads','the West German election events']])
n('G3','Build Up the GDR',31,1,50,['G1'],tag='initiative',hist=1,fx=['GDR receives SOV_GDR_Relations.1','Bypassed if the GDR was never founded'],was=['Reinforce Communist Ideals in East Germany','Volkspolizei assistance'],lk=[['Sends','SOV_GDR_Relations.1 to the GDR'],['Reads','DDR_Initial_Founding_Bookmark (GDR_Initial_Political)']])
n('G5a','Squeeze the Zone',30,2,35,['G3'],ex=['G5b'],tag='choice',hist=1,fx=['Reparations continue: resource rights from GDR states','GDR discontent up'],was=['New'],lk=[['Answers','GDR focus Seek Re-Evaluation of Reparations (GDR_Initial.15): refused'],['Answers','GDR focus Seek Concessions (GDR_Initial_Shared.5): refused'],['Feeds','Berlin_Uprising_Check in the GDR tree']])
n('G5b','Ease the Reparations',31,2,35,['G3'],ex=['G5a'],tag='choice',alt=1,fx=['GDR stability up, Soviet income down'],was=['New'],lk=[['Answers','GDR_Initial.15 and GDR_Initial_Shared.5: accepted'],['Feeds','lower uprising risk in the GDR tree']])
n('G4a','Let the Note Lie',32,2,35,['G3'],ex=['G4b'],f='1952.03.10',tag='choice',hist=1,fx=['The Western reply arrives by event, 25 Mar 1952'],was=['Let the Note Lie','The Note Rejected'],lk=[['Sets','SOV_german_question_historical']])
n('G4b','Press the Stalin Note',33,2,50,['G3'],ex=['G4a'],f='1952.03.10',tag='initiative',alt=1,fx=['USA, UK, France and West Germany receive the offer and answer'],was=['Issue the Stalin Note'],lk=[['Sends','germanquestion events to the four powers'],['Can set','Germany_Unified_Neutral (read by 6 Soviet focuses and the German trees)']])
n('G9','Build Socialism in the GDR',30,3,35,['G5a', 'G6'],f='1952.07.09',tag='lever',alt=1,fx=['GDR economy toward planned; discontent up'],was=['New'],lk=[['Feeds','the GDR tree\'s 1953 unrest focuses (The Issue of Unrest)']])
n('G7','The Barracked People\'s Police',31,3,35,['G5a|G5b'],f='1952.07.01',tag='unlock',hist=1,fx=['Founds the KVP: opens Arm the Barracked People\'s Police in the Arsenal'],was=['New'],lk=[['Answers','GDR focus Delay Militarization Efforts (Grotewohl_Initial.13): refused'],['Opens','Arsenal objective Arm the Barracked People\'s Police']])
n('G6','Seal the Inner-German Border',32,3,35,['G4a'],f='1952.05.26',tag='lever',hist=1,fx=['GDR stability up; West German opinion down'],was=['New'],lk=[['Feeds','BerlinCrisis events']])
n('G8','A Neutral Germany',33,3,50,['G4b'],tag='choice',alt=1,fx=['Only if Germany_Unified_Neutral is set; bypass_effect otherwise'],was=['A Reunified Germany','Guarantee the Neutrality','The Spirit of Rapallo'],lk=[['Reads','Germany_Unified_Neutral']])
# East Asia
n('A1a','A Hard Bargain with Mao',34,1,35,['F0'],ex=['A1b'],f='1949.12.16',tag='choice',hist=1,fx=['Keep Port Arthur, the railway and Xinjiang mining','PRC autonomy toward the USSR down; opinion down'],was=['Offer Loans to China','The Sino-Soviet Treaty'],lk=[['Answers','PRC focus Sino-Soviet treaty (PRC_50s_Rework_event.306): Soviet terms'],['Bypass','if ROC_Victory: the China branch closes']])
n('A1b','A Fraternal Treaty',35,1,35,['F0'],ex=['A1a'],f='1949.12.16',tag='choice',alt=1,fx=['Return the bases early; loan via cwic_take_loan lender 11','PRC opinion up; the Sino-Soviet split later is harder'],was=['New'],lk=[['Answers','PRC_50s_Rework_event.306: generous terms']])
n('A1c','If the Nationalists Win',36,1,50,['F0'],tag='choice',alt=1,fx=['Only with ROC_Victory: arm Xinjiang and Mongolia, refuse KMT extradition demands'],was=['Save Northwestern China','Military Bases in East Turkestan','Provide Guns to the Military Cliques','Integrate Asia'],lk=[['Reads','ROC_Victory, CCW_Over'],['Answers','KMT focus Commence the Show Trials (KMT_punishments.1)'],['Answers','KMT focus The Kung-Chao Doctrine (KMT_50s_Mainland.3)']])
n('A2','Soviet Experts to China',34,2,50,['A1a|A1b'],tag='initiative',alt=1,fx=['The 156 projects: PRC development progress'],was=['Sending Advisors (in spirit)'],lk=[['Answers','PRC focus Request for Naval Assistance (PRC_50s_Rework_event.3): accepted']])
n('V1','Back Ho Directly',35,2,35,['A1a|A1b'],f='1950.01.30',tag='initiative',alt=1,fx=['Not taking it is the historical line: Indochina is left to Beijing','Indochina struggle: communist military points'],was=['Meeting with Ho, Material Aid, Advisors, PAVN collaboration'],lk=[['Answers','VIN focus The Beijing-Moscow Journey (SWF_VIN.1): accepted'],['Answers','VIN focus Request USSR Volunteers (VIN_Danh.12): accepted'],['Feeds','indochina_struggle_add_communist_military_points']])
n('K1a','Hold Kim Back',37,1,35,['F0'],ex=['K1b'],f='1950.01.30',tag='choice',alt=1,fx=['Kim\'s request is refused; the war starts only if Pyongyang goes alone'],was=['New'],lk=[['Answers','KPA focus Confirm Guarantee of War Support (KPA_Purge.101): refused']])
n('K1b','Green-Light Kim Il-sung',38,1,50,['F0'],ex=['K1a'],f='1950.01.30',tag='choice',hist=1,fx=['Kim\'s request is accepted; Mao is consulted by event'],was=['Prepare North Korea','Deal with the Chinese'],lk=[['Answers','KPA_Purge.101: accepted'],['Unlocks','KPA focus The Fatherland Liberation War']])
n('K2','Arm the People\'s Army',38,2,35,['K1b'],u='1950.06.25',tag='initiative',hist=1,fx=['send_equipment to North Korea before the war'],was=['Send Surplus Equipment'],lk=[['Feeds','the KPA opening offensive'],['Feeds','Arsenal: equipment delivered to sphere members']])
n('K3a','The 64th Fighter Aviation Corps',37,3,50,['K1a|K1b'],ex=['K3b','K3c'],f='1950.11.14',tag='choice',hist=1,fx=['Needs korean_war; CWIC_volunteers_to_KPA','Bypassed if the war is already over'],was=['Establish the 64th Fighter Aviation Corps'],lk=[['Reads','korean_war, korean_war_china_enters'],['Answers','sov_jvs.2 from the KPA war tree']])
n('K3b','Enter the War',38,3,50,['K1a|K1b'],ex=['K3a','K3c'],tag='choice',alt=1,fx=['Needs korean_war; open intervention'],was=['New'],lk=[['Sets','korean_war_soviets_enter (already read by the Korean War events)']])
n('K3c','Stay Out',39,3,35,['K1a|K1b'],ex=['K3a','K3b'],tag='choice',alt=1,fx=['Needs korean_war; threat down, PRC opinion down'],was=['New'],lk=[['Reads','korean_war']])
n('K4a','Prolong the War',37,4,35,['K3a|K3b|K3c'],ex=['K4b'],f='1951.07.10',tag='choice',hist=1,fx=['Talks stall: US war support drained'],was=['New'],lk=[['Delays','korean_war_peace'],['Bypass','korean_war_north_victory or korean_war_south_victory']])
n('K4b','Seek an Armistice',38,4,35,['K3a|K3b|K3c'],ex=['K4a'],f='1951.07.10',tag='choice',alt=1,fx=['UN resolution queued; the war can end early'],was=['New'],lk=[['Hastens','korean_war_peace']])
n('K5','A Unified Korea',39,4,50,['K3a|K3b|K3c', 'A2'],tag='choice',alt=1,fx=['Only with korean_war_north_victory: bases and sphere for a united Korea'],was=['New'],lk=[['Reads','korean_war_north_victory, annexation_of_south_korea']])
n('J1','Refuse the San Francisco Treaty',39,2,35,['F0'],f='1951.09.04',tag='choice',alt=1,fx=['No peace with Japan; Kuril claims kept'],was=['New'],lk=[['Reads','the Japanese treaty event']])
# Bloc
n('B1','Advisers for the People\'s Democracies',41,1,35,['F0'],tag='unlock',hist=1,fx=['Soviet advisers in satellite ministries; Rokossovsky to Warsaw is an event (7 Nov 1949)'],was=['New'],lk=[['Feeds','Arsenal: Rebuild the Polish Army'],['Reads','Poland_1949 and 1950s_Hungary trees']])
n('B3','The Slánský Affair',41,2,35,['B1'],f='1951.11.24',tag='initiative',hist=1,fx=['Czechoslovakia receives the purge chain; trial 20 Nov 1952'],was=['New (Rajk and Kostov trials are events)'],lk=[['Sends','purge chain to Czechoslovakia']])
n('B4a','The Joint-Stock Companies',41,3,50,['B3'],ex=['B4b'],tag='choice',hist=1,fx=['Sovroms and SAGs: give_resource_rights from members'],was=['New'],lk=[['Answers','POL focus Request Further Soviet Economic Aid (POL_1950s.1): refused'],['Answers','YUG focus Receive Aid from COMECON (YUG_1950s.22): refused']])
n('B4b','Credits for the Bloc',42,3,50,['B3'],ex=['B4a'],tag='choice',alt=1,fx=['Loans to members through cwic_take_loan lender 11'],was=['Economic Support to Soviet Sphere','Deliver surplus to Soviet Sphere'],lk=[['Answers','POL_1950s.1: accepted'],['Answers','GDR_Initial_Shared.5: accepted']])
n('Y1','Tighten the Cominform Blockade',44,1,35,['F0'],tag='lever',hist=1,fx=['Embargo, TUR_SOV.13'],was=['The Tito-Stalin Split','Complete the Blockade','Steer Dissents','Scout their Military'],lk=[['Sends','TUR_SOV.13']])
n('Y2a','Plan an Intervention',43,2,50,['Y1'],ex=['Y2b','Y2c'],tag='choice',alt=1,fx=['Yugoslavia receives TUR_SOV.11; Hungarian and Romanian border build-up'],was=['Demand Tito\'s Obedience'],lk=[['Answers','YUG focus A bargain with the Bear (yug_annex.1): demands raised']])
n('Y2b','The Plot Against Tito',44,2,50,['Y1'],ex=['Y2a','Y2c'],tag='choice',hist=1,fx=['MGB plot chain; shelved by Stalin\'s death on the historical path'],was=['New'],lk=[['Answers','YUG focus A message from the Soviets? (YUG_1950s.20): ignored']])
n('Y2c','Let Tito Be',45,2,35,['Y1'],ex=['Y2a','Y2b'],tag='choice',alt=1,fx=['Threat down; Tito\'s overtures can be accepted'],was=['Lift the Blockade (timing moved)'],lk=[['Answers','YUG_1950s.20: accepted'],['Answers','YUG_1950s.22: accepted']])
# Southern flank
n('R1a','Work Within the Agreements',46,1,35,['F0'],ex=['R1b'],u='1949.10.16',tag='choice',alt=1,fx=['Bypassed when the Greek war ends'],was=['Work within the Agreements'],lk=[['Reads','Greek Provisional Government at war']])
n('R1b','Throw Away the Agreements',47,1,50,['F0'],ex=['R1a'],u='1949.10.16',tag='initiative',alt=1,fx=['Greek Provisional Government chain: aid, bases'],was=['Throw away the Agreements','Assist in Greek Reconstruction','Military Bases in Greece'],lk=[['Sends','events to the Provisional Government']])
n('Fi','The Finnish Question',46,2,50,['F0'],u='1950.02.15',tag='initiative',alt=1,fx=['Finland chain; add_to_sphere fixed'],was=['Reject Finland Status and 2 more'],lk=[['Sends','events to Finland before its 1950 election']])
n('T1','The Straits Question',48,1,50,['F0'],u='1952.02.18',tag='initiative',alt=1,fx=['Turkey answers TUR_SOV.1; bypassed when Turkey joins NATO'],was=['3 empty Turkey focuses and 2 more'],lk=[['Sends','TUR_SOV.1'],['Bypass','Turkey in NATO']])
n('IR','The Iranian Oil Crisis',49,1,35,['F0'],tag='unlock',alt=1,fx=['Available once Iran\'s nationalisation movement starts'],was=['New'],lk=[['Reads','PER_oil_nationalisation_movement, PER_AIOC_nationalized (50s_PER)']])
n('IRa','Back Mossadegh',49,2,35,['IR'],ex=['IRb'],tag='choice',alt=1,fx=['Opinion and trade with Iran'],was=['New'],lk=[['Bypass','PER_ajax_succeeded']])
n('IRb','Back the Tudeh',50,2,50,['IR'],ex=['IRa'],tag='initiative',alt=1,fx=['Tudeh popularity up; arms through the north'],was=['New'],lk=[['Feeds','PER_tudeh_takeover in the Iranian tree']])
n('IRc','Welcome Revolutionary Iran',50,3,35,['IRb'],tag='choice',alt=1,fx=['Only with PER_tudeh_takeover: sphere membership'],was=['New'],lk=[['Answers','PER focus Join the Warsaw Pact (tudeh.2): accepted']])
# West and UN
n('W1a','The Peace Offensive',51,1,35,['F0'],ex=['W1b'],tag='choice',hist=1,fx=['World Peace Council and the Stockholm Appeal'],was=['World Peace Council (from the plan)','Support for Communist Parties','PCF low profile'],lk=[['Feeds','French and Italian election events: steady communist vote']])
n('W1b','The Militant Line',52,1,50,['F0'],ex=['W1a'],tag='initiative',alt=1,fx=['Dockers\' strikes, arms for Italian partisans'],was=['Sponsor French dockers\' strikes','Supply Italian Partisans'],lk=[['Feeds','French_Elections: the path that loads FRA_SOV_50s'],['Answers','ITA focus Soviet Economic Aid (ita_diplo.10)']])
n('W2','If France Goes Red',52,2,50,['W1a|W1b'],tag='choice',alt=1,fx=['Only if France runs FRA_SOV_50s: sphere, COMECON, bases'],was=['New'],lk=[['Reads','has_focus_tree = FRA_SOV_50s']])
n('U1a','Return to the Security Council',53,1,35,['F0'],ex=['U1b'],f='1950.08.01',tag='choice',alt=1,fx=['Ends the boycott that began on 13 Jan 1950; an event returns the AI on the historical date'],was=['New'],lk=[['Reads','UN_Scripted_Effects resolutions']])
n('U1b','Leave the United Nations',54,1,50,['F0'],ex=['U1a'],f='1950.08.01',tag='choice',alt=1,fx=['UN resolutions pass without a Soviet veto'],was=['New'],lk=[['Reads','UN resolutions']])
n('C8','The Malenkov Apparatus',21,1,35,['P0'],tag='lever',hist=1,fx=['Malenkov runs the Secretariat\'s cadres: Malenkov\'s faction gains a seat'],was=['New'])
n('C10','Molotov in Disgrace',19,2,35,['C1'],tag='lever',hist=1,fx=['Molotov loses the Foreign Ministry after his wife\'s arrest (real, March 1949): the old guard loses a seat'],was=['New'])
n('C9','Beria\'s Atomic Project',21,2,50,['C8'],tag='lever',hist=1,fx=['The first Soviet bomb (29 Aug 1949) is Beria\'s triumph: Beria\'s faction keeps its seats'],was=['New'])
n('C11','The Presidium of Twenty-Five',19,5,35,['C4a|C4b'],tag='lever',hist=1,fx=['New men from the provinces dilute the old guard'],was=['The 19th Congress of the Communist Party'])
n('C12','The Bureau of Nine',21,5,35,['C4a|C4b'],tag='lever',alt=1,fx=['The real inner circle: whoever sits in it decides the succession'],was=['New'])
n('I7','Stalin\'s Seventieth Birthday',24,1,35,['P0'],f='1949.12.21',tag='lever',hist=1,fx=['The cult at its height: stability up'],was=['New'])
n('I8','The Short Course Revised',22,4,35,['I4'],tag='lever',alt=1,fx=['Party history rewritten again'],was=['New'])
n('B5','The Bloc against Tito',43.5,3,50,['B3','Y2a|Y2b|Y2c'],tag='lever',hist=1,fx=['Needs the Slánský purge and a Tito line: every satellite purges its Titoists'],was=['Steer Dissents within Yugoslav Leadership'])
n('SF','The Straits and the Gulf',48,3,50,['T1','IRa|IRb'],tag='lever',alt=1,fx=['Needs the Straits question and an Iranian side: one southern policy'],was=['New'])
n('W3','The World Peace Council',53.5,2,35,['W1a|W1b','U1a|U1b'],tag='lever',hist=1,fx=['Needs a peace line and a UN line: the peace movement as foreign policy'],was=['Moved from the Five-Year Plan branch'])
n('EVD','Stalin dies, 5 Mar 1953',20,7,0,['C7a|C7b|C7c'],tag='event',kind='event',fx=['Funeral decisions and the Troika branch take over'],was=[])

# ---------- timing and page ----------
START, END = '1949.5.23', '1953.3.5'
ORDER = ('G1 G2 P0 C1 F0 A1a C2 K1b K2 I1 S1 I3 C3a S2 K3a I5b Y1 G3 B1 K4a S5 Y2b C4a B3 G5a G4a C10 G6 G7 C11 C5 C7a').split()
META = dict(
    out='stalin_tree_draft.html', title='Stalin Tree Refactor Draft',
    hero_h='Stalin tree, draft 3: two clean plans, and a foreign policy wired to other countries',
    hero_p='The Arsenal of Socialism now has the Five-Year Plan\'s shape: one root, five themes, two objectives under each, one capstone. Foreign policy is rebuilt around what other countries\' trees already ask Moscow and the world flags they set: most foreign focuses decide how the USSR answers a partner\'s request, or open only when a situation arises. Click a foreign focus to see its links. Progress numbers are sample values.',
    window='Soviet Union · National Focus', sub='J. V. Stalin · May 1949 to March 1953 · draft 3',
    nav=[['Plans', 0], ['Politics', 19], ['Foreign policy', 29]], histx=19, first='E2', end_label='Stalin dies',
    timeline_h='Timeline check: 32 clicked focuses, every dated one on time',
    links_p='These requests already exist in other countries\' trees and arrive in Moscow as events. Under the initiative rule they stay events: the Soviet focus in the last column decides the answer, so the tree is about how Stalin\'s USSR responds, not about errands. World flags set by other content open or bypass the situational focuses.',
    moved_h='Moved to the succession window', moved_p='Dated after 5 March 1953, so they belong beside the Troika branch.',
    note='From a static parse of <code>development-branch</code>, 7 Dec 2026. New in this draft and not built: the Arsenal of Socialism objectives, the Eastern Bloc objectives, the progress counter and inlay, and Presidium factions that matter for the succession. Objective trigger names are proposals; check each against the engine. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 17], ['Focus tree: what the player clicks', 19, 54]],
    branches=[['Five-Year Plans', 0, 6, 1], ['Arsenal of Socialism', 8, 17, 1], ['Court and Succession', 19, 21], ['Ideology', 22, 24], ['The Organs', 25, 27], ['The German Question', 29, 33], ['East Asia', 34, 39], ['Bloc and Yugoslavia', 41, 45], ['Southern Flank', 46, 50], ['The West and the UN', 51, 54]],
    cols=55, split=28, inlay=[4, 18])
