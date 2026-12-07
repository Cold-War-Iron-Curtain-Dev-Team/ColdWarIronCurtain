# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# The Quadrumvirate (Kruglov, Ryasnoy, Merkulov, Meshyk), May 1966 to November 1987, after Beria's Union.
# From the team's leaders plan (Newtrees.drawio): Quadrumvirate 1965-1987, then Razlatsky (1977) or Bakatin (1987).
# Draft 2: built on the parallel histories in SOV_Brezhnev, SOV_Andropov, SOV_Ustinov, SOV_Ogarkov and the
# Soviet historical events. Each member plays the part a real Politburo figure played: Kruglov the state
# (Kosygin), Ryasnoy security and the opening (Andropov), Merkulov ideology (Suslov), Meshyk the republics
# (Shcherbytsky). Real reforms that Brezhnev toned down or crushed (Kosygin, Shchekino, Khudenko, family
# contracts, cooperative workshops) are carried through, Deng-style, as a continuation of Beria.
# fx conventions: 'Balance: <member> up/down'; 'Strain +N/-N'.
# ---------- THE EIGHTH AND NINTH PLANS, 1966-1975: THE FOUR MODERNISATIONS (objective plan) ----------
n('A0','The Eighth and Ninth Plans',4.5,0,0,tag=O,obj=[['Eighth Plan begins (1 Jan 1966)',1,1]],fx=['Always bypassed; the Four Modernisations on the real plan calendar','Each review reuses SOV_BRZ_fyp_score (Brezhnev tree)'],was=['SOV_Brezhnev: Eighth Five Year Plan, Ninth Five Year Plan'])
n('AA','Agriculture',0.5,1,0,['A0'],tag=O,obj=[['Agro-industrial complexes',520,600]],fx=['Strain -5'],was=['SOV_Brezhnev: Speed up Agricultural Mechanisation'])
n('AI','Industry',2.5,1,0,['A0'],tag=O,obj=[['Civilian factories',150,190]],fx=['Industry bonus'],was=['New head'])
n('AD','Defence',4.5,1,0,['A0'],tag=O,obj=[['ICBMs',60,200]],fx=['Parity: army spending can fall'],was=['New head'])
n('AS','Science and Technology',6.5,1,0,['A0'],tag=O,obj=[['Computerization (existing variable)',0.05,0.25]],fx=['Research speed'],was=['SOV_Ustinov and SOV_Ogarkov: computerization'])
n('AE','Energy',8.5,1,0,['A0'],tag=O,obj=[['Oil extracted',700,950]],fx=['Hard currency; Strain -5'],was=['SOV_Brezhnev: Increase Oil Production'])
n('AA1','Contract Farms',0,2,0,['AA'],tag=O,obj=[['Khudenko experiment backed (focus)',0,1],['Agro-industrial complexes',520,650]],fx=['Strain -5'],was=['SOV_Brezhnev: Back the Khudenko Experiment, Family Contract Teams'])
n('AA2','Chemical Fertiliser',1,2,0,['AA'],tag=O,obj=[['Agro-industrial complexes in state 260',2,5]],fx=['Food output'],was=['SOV_Brezhnev: Increase Chemical Fertiliser Output'])
n('AI1','The Volga Car Works (VAZ)',2,2,0,['AI'],tag=O,obj=[['Factories in Togliatti (state 251)',3,6]],fx=['Consumer goods: cars'],was=['SOV_Brezhnev: VAZ Automobile Plant'])
n('AI2','The Kama Truck Plant (KamAZ)',3,2,0,['AI'],tag=O,obj=[['Factories in Naberezhnye Chelny (state 249)',2,5]],fx=['Motorised equipment bonus'],was=['SOV_Brezhnev: Development of the Kama Truck Plant (KAMAZ)'])
n('AD1','A Smaller Army',4,2,0,['AD'],tag=O,obj=[['Divisions cut to',160,120]],fx=['Army spending one step down; Balance: Kruglov up'],was=['New (Deng\'s army cut)'])
n('AD2','Rocket Parity',5,2,0,['AD'],tag=O,obj=[['ICBMs',60,250]],fx=['Strategic forces bonus'],was=['SOV_Ogarkov: Overhaul Nuclear War Plans'])
n('AS1','OGAS',6,2,0,['AS'],tag=O,obj=[['Computerization',0.05,0.3],['Build OGAS chosen (focus)',0,1]],fx=['Planning efficiency; Strain -5'],was=['SOV_Brezhnev: The Issue of Implementing OGAS','SOV_Ogarkov: Fully Implement OGAS Nationwide'])
n('AS2','Zelenograd',7,2,0,['AS'],tag=O,obj=[['Office parks in Moscow (state 219)',4,8]],fx=['Electronics research'],was=['SOV_Ustinov: Expand Zelenograd Microprocessors Industrial Park'])
n('AE1','The Tyumen Gas Fields',8,2,0,['AE'],tag=O,obj=[['Oil from Tyumen (state 403)',20,60]],fx=['Fuel'],was=['SOV_Brezhnev: Expand the Tyumen Gas Fields'])
n('AE2','Bratsk and Krasnoyarsk',9,2,0,['AE'],tag=O,obj=[['Renewable power plants in Irkutsk (state 566)',2,5]],fx=['Power'],was=['SOV_Brezhnev: Bratsk, Krasnoyarsk and Saratov Hydroelectric Dams'])
n('AZ','Review the Ninth Plan',4.5,3,0,['AA1','AA2','AI1','AI2','AD1','AD2','AS1','AS2','AE1','AE2'],tag=O,obj=[['Plan objectives fulfilled',2,10]],fx=['Strain -15; SOV_BRZ_fyp_score style review'],was=['SOV_Brezhnev: Review the Ninth Five Year Plan'])
# ---------- THE TENTH AND ELEVENTH PLANS, 1976-1985: THE SOCIALIST MARKET ECONOMY ----------
n('B0','The Tenth and Eleventh Plans',15.5,0,0,['AZ'],tag=O,obj=[['Tenth Plan begins (1 Jan 1976)',0,1]],fx=['Bypassed on the date'],was=['SOV_Brezhnev: Tenth Five Year Plan, Eleventh Five Year Plan'])
n('BP','Prices',11.5,1,0,['B0'],tag=O,obj=[['Inflation below 6%',0,1]],fx=['Strain -10'],was=['New'])
n('BE','Energy for Export',13.5,1,0,['B0'],tag=O,obj=[['Oil extracted',950,1200]],fx=['Hard currency'],was=['SOV_Brezhnev: Strengthen the Siberian Oil and Gas Industry'])
n('BC','The Consumer Revolution',15.5,1,0,['B0'],tag=O,obj=[['Civilian factories',190,240]],fx=['People content'],was=['SOV_Brezhnev: Consumer Goods Before Missiles'])
n('BF','Finance',17.5,1,0,['B0'],tag=O,obj=[['Credit rating',3,5]],fx=['Strain -10'],was=['New'])
n('BK','Transport and the North',19.5,1,0,['B0'],tag=O,obj=[['Infrastructure',1000,1200]],fx=['Growth'],was=['New head'])
n('BP1','The Food Programme',11,2,0,['BP'],tag=O,obj=[['Food Programme adopted (focus, May 1982)',0,1]],fx=['Food'],was=['SOV_Brezhnev: The Food Programme'])
n('BP2','A Stable Ruble',12,2,0,['BP'],tag=O,obj=[['Inflation below 4%',0,1]],fx=['Strain -10'],was=['New'])
n('BE1','The Urengoy Pipeline',13,2,0,['BE'],tag=O,obj=[['Pipeline deal signed (focus)',0,1]],fx=['Hard currency'],was=['SOV_Brezhnev: The Urengoy Pipeline Deal'])
n('BE2','The Kursk Nuclear Plant',14,2,0,['BE'],tag=O,obj=[['Nuclear power plants in Kursk (state 220)',1,2]],fx=['Power'],was=['SOV_Brezhnev: Complete the Kursk Nuclear Power Plant'])
n('BC1','Household Appliances',15,2,0,['BC'],tag=O,obj=[['Electronics consumer industry (ci_elec)',1,3]],fx=['People content'],was=['SOV_Ogarkov: Introduce Household Appliances for Soviet Citizens'])
n('BC2','Cooperative Shops',16,2,0,['BC'],tag=O,obj=[['Public services spending level',10,14]],fx=['People content'],was=['SOV_Brezhnev: Legalise Cooperative Workshops and Cafés'])
n('BF1','Pay Down the Debt',17,2,0,['BF'],tag=O,obj=[['Not in a debt trap (CWIC_is_debt_trap)',1,1],['Foreign debt below 20% of GDP',0,1]],fx=['Strain -15'],was=['New'])
n('BF2','A Soviet Stock Exchange',18,2,0,['BF'],tag=O,obj=[['Leningrad exchange opened (focus)',0,1]],fx=['Investment'],was=['New'])
n('BK1','The Baikal-Amur Mainline',19,2,0,['BK'],tag=O,obj=[['Infrastructure in states 561 and 566',3,8]],fx=['Siberian supply'],was=['SOV_Brezhnev: BAM Construction Project, Reinforce the Baikal-Amur Mainline'])
n('BK2','The Coastal Cities',20,2,0,['BK'],tag=O,obj=[['Development level 4 in Riga, Odessa, Leningrad',1,3]],fx=['Growth; Balance: Meshyk up'],was=['New'])
n('BZ','Review the Eleventh Plan',15.5,3,0,['BP1','BP2','BE1','BE2','BC1','BC2','BF1','BF2','BK1','BK2'],tag=O,obj=[['Plan objectives fulfilled',0,10]],fx=['Strain -20; read by the 1987 check'],was=['SOV_Ogarkov: Analyse the Eleventh Five Year Plan'])
# ---------- ENTRY ----------
n('EV0','The XXIII Congress: Beria retires',26.5,0,0,tag='event',kind='event',fx=['Beria\'s Union ends; the Four share power'],was=[])
# ---------- CHAPTER 1: THE COLLECTIVE, 1966-1977 ----------
n('Q0','The Collective of Four',26.5,1,35,['EV0'],tag='unlock',fx=['Opens the Balance of the Four (25 each)','Each member plays a real Politburo part: Kruglov as Kosygin, Ryasnoy as Andropov, Merkulov as Suslov, Meshyk as Shcherbytsky'],was=['SOV_Brezhnev: The Collective Leadership'])
n('Q1a','Rotate the Chairmanship',25.75,2,35,['Q0'],ex=['Q1b'],tag='choice',fx=['Balance shifts halved'],was=['New'])
n('Q1b','First Among Equals',26.75,2,35,['Q0'],ex=['Q1a'],tag='choice',alt=1,fx=['Pick a first secretary by decision'],was=['New'])
n('Q2','The Central Advisory Commission',26.25,3,50,['Q1a|Q1b'],tag='lever',fx=['Beria\'s old guard retires with honour: Balance: Merkulov down; Strain -5'],was=['SOV_Brezhnev: Recompose the Central Committee (inverted)'])
n('Q6','Resolutions of the XXIV Congress',26.25,4,50,['Q2', 'K2|Y2'],f='1971.03.30',tag='lever',fx=['The Peace Programme and the Ninth Plan; opens the member branches\' second steps'],was=['SOV_Brezhnev: Resolutions of the XXIVth Congress, The Peace Programme'])
n('Q7','Report to the XXV Congress',26.25,5,50,['Q6', 'M2a|M2b|P2a|P2b'],f='1976.02.24',tag='lever',fx=['Opens the Tenth Plan'],was=['SOV_Brezhnev: Report to the XXVth Congress'])
n('QK','Kruglov Dies',25.25,6,0,['Q7'],tag='event',kind='event',fx=['6 Jul 1977 (real date of his death): the state passes to his deputy or is shared out','The seat choice moves the Balance just before the check'],was=['New; replaces soviet_leader_change deaths for this timeline'])
n('Q5','The 1977 Constitution',26.75,6,50,['Q7', 'K4|M4|P4'],f='1977.10.07',tag='lever',fx=['THE FIRST CHECK: a member above 40 or below 10 breaks the collective and Razlatsky takes power','Otherwise chapter 2 loads'],was=['SOV_Brezhnev: The New Soviet Constitution'])
# Kruglov's state (Kosygin's part)
n('K1','The Kosygin Reform, Carried Through',22.5,2,50,['Q0'],tag='lever',fx=['The 1965 reform kept, not toned down: Balance: Kruglov up; Strain +5'],was=['SOV_Brezhnev: Kosygin Economic Reform (and not Tone Down Kosygin\'s Reforms)'])
n('K2','The Shchekino Method',22,3,50,['K1'],f='1967.10.01',tag='lever',fx=['Firms keep the wages of the workers they shed: productivity up, Strain +5'],was=['SOV_Brezhnev: Spread the Shchekino Method'])
n('K3','Production Associations',22,4,35,['K2'],f='1973.04.02',tag='lever',fx=['Firms merged into associations with their own accounts'],was=['SOV_Brezhnev: Production Associations Decree, Merge Enterprises into Combines'])
# Ryasnoy's committee (Andropov's part)
n('Y1','The KGB Information Centre',24,2,35,['Q0'],tag='lever',fx=['Balance: Ryasnoy up; computerization up'],was=['SOV_Ustinov: Joint KGB-Army Information and Analytics Centre'])
n('Y2','Buy Western Science',23.5,3,50,['Y1'],tag='lever',fx=['Intelligence and licences: research up, Western opinion down if caught'],was=['SOV_Ustinov: Study Western Scientific Field'])
n('Y3a','Build OGAS',23,4,50,['Y2'],ex=['Y3b'],tag='choice',fx=['The national computer network Glushkov proposed (shelved in reality): opens the OGAS objective'],was=['SOV_Brezhnev: The Issue of Implementing OGAS','SOV_Ogarkov: Begin Nationwide OGAS Pilot Program'])
n('Y3b','Shelve OGAS',24,4,35,['Y2'],ex=['Y3a'],tag='choice',alt=1,fx=['As in reality: the ministries keep their data'],was=['New'])
# Merkulov's commission (Suslov's part)
n('M1','The Socialist Way of Life',28.5,2,35,['Q0'],tag='lever',fx=['Balance: Merkulov up'],was=['SOV_Brezhnev: The Socialist Way of Life'])
n('M2a','Let Sakharov Speak',28,3,35,['M1'],ex=['M2b'],f='1968.06.01',tag='choice',alt=1,fx=['\'Reflections\' is published at home: Balance: Merkulov down, research up'],was=['New'],lk=[['Reads','Sakharov events']])
n('M2b','The Sakharov Question',29,3,35,['M1'],ex=['M2a'],f='1968.06.01',tag='choice',fx=['Watched, not yet exiled (exile in Gorky in 1980 if the Fifth Directorate wins)'],was=['SOV_Brezhnev: Crackdown on Intellectual Dissent'],lk=[['Fires','Sakharov.1']])
n('M3','The Helsinki Watch Groups',28.5,4,35,['M2a|M2b'],f='1976.05.12',tag='choice',fx=['Tolerate (Balance: Ryasnoy up) or arrest (Balance: Merkulov up) by event'],was=['SOV_Brezhnev: Arrest the Helsinki Watch Groups, Basket Three Commitments'])
# Meshyk's council (Shcherbytsky's part)
n('P1','Expand the Regional Experiments',30.5,2,50,['Q0'],tag='lever',fx=['The autonomy experiments Brezhnev suppressed go on: Balance: Meshyk up; republic opinions up'],was=['SOV_Brezhnev: Suppress Regional Autonomy Experiments (inverted)'],lk=[['Fires','Brezhnev_Ethniciy events'],['Moves','ukrainian_opinion and the other republic opinions']])
n('P2a','Rashidov\'s Cotton',30,3,35,['P1'],ex=['P2b'],tag='choice',alt=1,fx=['The padded Uzbek harvests are left alone: Strain +5, uzbekistani_opinion up'],was=['SOV_Brezhnev: Rashidov\'s Cotton Reports'])
n('P2b','Audit the Cotton Harvest',31,3,35,['P1'],ex=['P2a'],tag='choice',fx=['Strain -5, uzbekistani_opinion down; Balance: Ryasnoy up'],was=['SOV_Brezhnev: Audit the Cotton Harvest'])
# Reform and opening (the Deng parallels, from Brezhnev's real experiments)
n('R0','Seek Truth from Facts',34.5,1,35,['Q0'],tag='unlock',fx=['Balance: Ryasnoy up'],was=['New (Deng\'s slogan, Beria\'s course)'])
n('R2a','Cross the River by Feeling the Stones',33.5,2,35,['R0'],ex=['R2b'],tag='choice',fx=['Gradual: Strain rises half as fast; Balance: Kruglov up'],was=['New'])
n('R2b','The Great Leap of Reform',35.5,2,35,['R0'],ex=['R2a'],tag='choice',alt=1,fx=['Fast: growth up, Strain +15'],was=['New'])
n('R3','Back the Khudenko Experiment',33,3,50,['R2a|R2b'],tag='lever',fx=['Khudenko\'s contract farms in Kazakhstan (shut down and jailed in 1973 in reality) spread: the Soviet household responsibility system','Balance: Meshyk up'],was=['SOV_Brezhnev: Back the Khudenko Experiment'])
n('R4','Family Contract Teams',33,4,50,['R3'],tag='lever',fx=['Strain +5; food output up'],was=['SOV_Brezhnev: Family Contract Teams, Enlarge the Private Plots'])
n('R5','A Kolkhoz Market in Every Town',33,5,35,['R4'],tag='lever',fx=['End of compulsory deliveries'],was=['SOV_Brezhnev: A Kolkhoz Market in Every Town'])
n('R6','Pay Tied to Output',34.5,3,50,['R2a|R2b'],tag='lever',fx=['Strain +5'],was=['SOV_Brezhnev: Pay Tied to Output'])
n('R7','Legalise Cooperative Workshops',34.5,4,50,['R6'],tag='lever',fx=['Township enterprises, Soviet style: consumer goods up, Strain +5'],was=['SOV_Brezhnev: Legalise Cooperative Workshops and Cafés'])
n('R8','Dual-Track Prices',34.5,5,50,['R7', 'R4'],tag='lever',fx=['Plan and market prices side by side: Strain +10'],was=['New'])
n('R9','More Special Economic Zones',36,3,50,['R2a|R2b'],tag='lever',fx=['Kaliningrad, Riga, Odessa, Nakhodka: Balance: Ryasnoy up'],was=['Beria: Open Special Economic Zones, taken further'])
n('R10','The Joint Ventures Law',36,4,50,['R9'],tag='lever',fx=['Western firms may own 49%'],was=['Beria: Welcome Western Investments, taken further'])
n('R11a','Western Credit',35.5,5,35,['R10'],ex=['R11b'],tag='choice',fx=['cwic_take_loan from Western banks: growth now, debt later'],was=['New'],lk=[['Feeds','CWIC_is_debt_trap']])
n('R11b','Pay as We Go',36.5,5,35,['R10'],ex=['R11a'],tag='choice',alt=1,fx=['No loans'],was=['New'])
n('R12','The Togliatti Deal',36,1,50,['F0'],f='1966.08.15',tag='initiative',fx=['FIAT builds the Volga car works (real, 15 Aug 1966): opens the VAZ objective'],was=['SOV_Brezhnev: VAZ Automobile Plant'],lk=[['Sends','event to Italy']])
# The republics
n('U0','The Union Treaty Commission',39,1,35,['Q0'],tag='unlock',fx=['Korenizatsiya taken further: Balance: Meshyk up'],was=['Beria: Codify Nationalities Autonomy Revisions'])
n('U1','Republic Khozraschet',38.5,2,50,['U0'],tag='lever',fx=['Republics keep their accounts: republic opinions up, russian_opinion down, Strain +5'],was=['New'])
n('U2a','A Federation',38.5,3,50,['U1'],ex=['U2b'],tag='choice',fx=['Moscow keeps the purse and the army'],was=['New'])
n('U2b','A Confederation',39.5,3,50,['U1'],ex=['U2a'],tag='choice',alt=1,fx=['The republics hold the purse; collapse risk up'],was=['New'])
n('U3','Republic Territorial Defence',39.75,4,50,['U2b', 'U6'],tag='lever',alt=1,fx=['Militias under republic command, as in Yugoslavia: a 1987 collapse turns violent'],was=['New'],lk=[['Mirrors','YUG_scripted_effects territorial defence']])
n('U4','Language Laws',38.5,4,35,['U2a|U2b'],tag='lever',fx=['Titular languages official'],was=['Beria: Promote Local Language Usage'])
# Order
n('O0','The Four Cardinal Principles',43,1,35,['Q0'],tag='unlock',fx=['Balance: Merkulov up'],was=['SOV_Brezhnev: The Doctrine of Developed Socialism'])
n('O1','The Leningrad Reactor Incident',42.5,2,35,['O0'],f='1975.11.30',tag='choice',fx=['Real accident at Leningrad NPP: secrecy or openness by event'],was=['SOV_Brezhnev: Assess the Leningrad Nuclear Incident, Strengthen Reactor Oversight'])
n('O2','Strike Hard',43.5,2,50,['O0'],tag='lever',fx=['MVD campaign against speculators: Balance: Kruglov up, Strain -5'],was=['SOV_Brezhnev: Shchelokov\'s Militia'])
# Foreign, chapter 1
n('F0','Peaceful Competition Continued',51.5,0,35,tag='unlock',fx=['Beria\'s foreign line carried on'],was=['Beria: Peaceful Competition'])
n('V1','Missile Transfers to Vietnam',46.5,1,35,['F0'],tag='initiative',fx=['send_equipment to VIN'],was=['SOV_Brezhnev: Missile Transfers to Vietnam'],lk=[['Reads','Indochina_War_Over']])
n('V2a','Arm the Arabs',47.5,1,35,['F0'],ex=['V2b'],f='1967.06.05',tag='choice',fx=['The Six-Day War (real)'],was=['New'],lk=[['Reads','SIX_DAYS_WAR events']])
n('V2b','Mediate in the Middle East',48.5,1,35,['F0'],ex=['V2a'],f='1967.06.05',tag='choice',alt=1,fx=['Talks with Israel and the Arabs'],was=['New'],lk=[['Reads','SIX_DAYS_WAR events']])
n('V3a','Let the Prague Spring Bloom',51,1,35,['F0'],ex=['V3b'],f='1968.04.05',tag='choice',fx=['The Treaty of Coordinated Sovereignty applied'],was=['New'],lk=[['Answers','prague_spring events']])
n('V3b','Operation Danube',52,1,50,['F0'],ex=['V3a'],f='1968.08.20',tag='choice',alt=1,fx=['Invasion: Balance: Merkulov up'],was=['New'],lk=[['Answers','prague_spring events']])
n('V4','Talks with China after Zhenbao',49.5,1,35,['F0'],f='1969.03.02',tag='initiative',fx=['The clash (real) leads to talks'],was=['SOV_Brezhnev: Talks with China'],lk=[['Reads','zhenbao_island']])
n('V5','Reconcile with Beijing',49.5,2,50,['V4'],tag='initiative',fx=['Two reforming states: trade and a border treaty'],was=['SOV_Andropov: Continue Normalization talks with the PRC'],lk=[['Feeds','PRC trees']])
n('V6','The Moscow Treaty with Bonn',53.5,1,35,['F0'],f='1970.08.12',tag='initiative',fx=['Ostpolitik (real)'],was=['New'],lk=[['Answers','WGR_60s Ostpolitik focuses']])
n('V7','Comecon Comprehensive Programme',51.5,2,50,['V3a|V3b'],f='1971.07.29',tag='lever',fx=['Bloc integration by contract, not command'],was=['SOV_Brezhnev: Comprehensive Programme of Comecon Integration, Joint Comecon Investment Projects'])
n('V8','The Basic Principles and SALT I',55,1,35,['F0'],f='1972.05.26',tag='initiative',fx=['Détente codified (real)'],was=['SOV_Brezhnev: Sign the Basic Principles Agreement'],lk=[['Answers','USA SALT content']])
n('V9','Apollo-Soyuz',55,2,35,['V8'],f='1975.07.15',tag='lever',fx=['The joint flight (real)'],was=['New'],lk=[['Reads','cwic_space_joint_agreed']])
n('V10','Sell Oil in the Crisis',47.25,3,35,['V12'],f='1973.10.17',tag='lever',fx=['The oil shock (real): hard currency, Strain -10'],was=['New'])
n('V11','The Helsinki Final Act',53.5,2,50,['V6', 'V3a|V3b'],f='1975.08.01',tag='lever',fx=['Borders confirmed; Basket Three: Balance: Ryasnoy up'],was=['SOV_Brezhnev: Basket Three Commitments'])
# ---------- RAZLATSKY ----------
n('ZR','Razlatsky\'s Takeover',57.5,1,0,[],tag='event',kind='event',fx=['The balance broke at the 1977 Constitution: purge Beria\'s economic policies, expel foreign companies, socialise industry (the plan: 1977-1991); not drafted'],was=['Plan: Alexei Razlatsky'])
# ---------- CHAPTER 2: THE SECOND COLLECTIVE, 1977-1987 ----------
n('C0','The Second Collective',64.5,0,35,f='1977.11.26',tag='unlock',fx=['Chapter 2 root (tree swap after the 1977 Constitution)'],was=['New'])
n('C4','Resolutions of the XXVI Congress',64,1,50,['C0'],f='1981.02.23',tag='lever',fx=['The Eleventh Plan'],was=['SOV_Brezhnev: Resolutions of the XXVIth Congress'])
n('C5','The Ailing Collective',64,2,50,['C4'],f='1984.02.13',tag='lever',fx=['The Chernenko years, in parallel: Merkulov (born 1895) fails; his seat must be filled','Balance: Merkulov to zero; a younger member enters'],was=['soviet_leader_change.6 and .7 (Andropov\'s and Chernenko\'s deaths) for this timeline'])
n('C1','Prepare the Next Generation',64.5,3,50,['C5', 'C8'],tag='lever',fx=['Younger cadres enter the leading groups; Bakatin rises'],was=['SOV_Brezhnev: Choose a Successor'])
n('C2a','Name Bakatin as Heir',64,4,35,['C1'],ex=['C2b'],tag='choice',fx=['The cooperation line'],was=['Plan: Vadim Bakatin'])
n('C2b','Keep the Four',65,4,35,['C1'],ex=['C2a'],tag='choice',alt=1,fx=['No successor'],was=['New'])
n('C6','Resolutions of the XXVII Congress',64.5,5,50,['C2a|C2b'],f='1986.02.25',tag='lever',fx=['The Twelfth Plan; the Union Congress is called for 1987'],was=['SOV_Ogarkov: XXVIIth CPSU Congress'])
n('C3','The 1987 Union Congress',64.5,6,50,['C6', 'E3|E4'],f='1987.11.07',tag='lever',fx=['THE SECOND CHECK: a crisis economy (CWIC_is_fiscal_crisis, CWIC_is_stagflation, CWIC_is_debt_trap, or Strain above 70) with strong republics (republic opinions, a confederation, militias) breaks the Union violently','Otherwise Bakatin'],was=['New'])
n('G0','The Second Reform',60,1,35,['C0'],tag='unlock',fx=['Reform deepens'],was=['New'])
n('G1','The Brigade Contract System',59.5,2,50,['G0'],tag='lever',fx=['Contracts spread from the kolkhozes to the factories'],was=['SOV_Brezhnev: The Brigade Contract System'])
n('G2a','Free the Prices',59,3,50,['G1'],ex=['G2b'],tag='choice',alt=1,fx=['Price reform in one stroke: Strain +20'],was=['New (China, 1988)'])
n('G2b','Price Stability First',60,3,35,['G1'],ex=['G2a'],tag='choice',fx=['Strain -5'],was=['New'])
n('G3','The Food Programme',61,2,50,['G0'],f='1982.05.24',tag='lever',fx=['Real programme of 24 May 1982, built on the contract farms'],was=['SOV_Brezhnev: The Food Programme'])
n('G4','The Law on Labour Collectives',60,4,50,['G2a|G2b', 'G8'],f='1983.06.17',tag='lever',fx=['Real law of June 1983: workers\' collectives manage firms'],was=['SOV_Andropov: Adopt the Law on Labor Collectives'])
n('G5','The Leningrad Exchange',59.5,5,50,['G4'],tag='lever',alt=1,fx=['Opens A Soviet Stock Exchange'],was=['New'])
n('G6','Rein In Inflation',60.5,5,50,['G4'],tag='lever',fx=['Strain -15; Balance: Kruglov\'s heir up'],was=['New'])
n('H1','Combat the Shadow Economy',68,1,35,['C0'],tag='unlock',fx=['Balance: Ryasnoy up'],was=['SOV_Brezhnev: Combat the Shadow Economy'])
n('H2','The Eliseevsky Case',67.5,2,35,['H1'],f='1982.10.01',tag='lever',fx=['The Moscow food-shop scandal (real): unlocks SOV_Eliseevsky_Case'],was=['SOV_Andropov: Mass Arrests of Corrupted Officials'])
n('H3','The Shchelokov Case',68.5,2,35,['H1'],f='1982.12.17',tag='lever',fx=['The interior minister falls (real): unlocks SOV_Shchelokov_Case'],was=['SOV_Andropov: Rearrange KGB and MVD leadership'])
n('H4','The Cotton Affair',68,3,50,['H2|H3'],f='1983.06.01',tag='lever',fx=['Investigation in Uzbekistan (real): uzbekistani_opinion down, Strain -5'],was=['SOV_Andropov: Investigation of Abuses in the Uzbek Cotton Industry'])
n('H5a','The Anti-Alcohol Campaign',67.5,4,50,['H4'],ex=['H5b'],tag='choice',alt=1,fx=['Prohibition by decree: budget hole, Strain +10'],was=['SOV_Ustinov: Begin Anti Alcohol Campaigns'])
n('H5b','Tax the Vodka',68.5,4,35,['H4'],ex=['H5a'],tag='choice',fx=['Strain -5'],was=['SOV_Ustinov: Limit Black Market Sales of Alcohols'])
n('E0','The Republics Grow Apart',72,1,35,['C0'],tag='unlock',fx=['Rich republics and poor republics: republic opinions diverge'],was=['New'])
n('E1','The Georgian Language Protests',71.5,2,35,['E0'],f='1978.04.14',tag='choice',fx=['Real protests over Georgian\'s status: yield (georgian_opinion up) or not'],was=['New'])
n('E2a','The Equalisation Fund',71,3,50,['E1'],ex=['E2b'],tag='choice',fx=['Strain -5; Baltic opinions down'],was=['New'])
n('E2b','Let the Republics Keep Their Earnings',72,3,50,['E1'],ex=['E2a'],tag='choice',alt=1,fx=['Strain +10; Balance: Meshyk up'],was=['New'])
n('E3','The Alma-Ata Protests',71.5,4,35,['E2a|E2b'],f='1986.12.16',tag='lever',fx=['Riots over a Russian first secretary (real): kazakhstani_opinion'],was=['New'])
n('E4','The Union of Sovereign Republics',72.75,4,75,['E2b', 'E6'],tag='choice',alt=1,fx=['A confederation treaty: a collapse would be peaceful'],was=['New'])
n('W1a','Stay Out of Afghanistan',76,1,35,['C0'],ex=['W1b'],f='1979.12.12',tag='choice',fx=['Aid, no troops'],was=['SOV_Brezhnev: The Afghan Question'],lk=[['Reads','AFG_Revolution events']])
n('W1b','Intervene in Afghanistan',77,1,50,['C0'],ex=['W1a'],f='1979.12.12',tag='choice',alt=1,fx=['Sets AFGHANISTAN_SOV_WAR; Strain +10'],was=['SOV_Brezhnev: The Afghan Question'],lk=[['Sets','AFGHANISTAN_SOV_WAR']])
n('W2','The Moscow Olympics',81.5,1,50,['C0'],f='1980.07.19',tag='lever',fx=['The Games go ahead; the boycott shrinks if Moscow stayed out of Afghanistan'],was=['SOV_Brezhnev: Prepare the Moscow Olympics, Open the Moscow Olympics, Weather the Olympic Boycott'])
n('W3a','Let Warsaw Handle It',79.5,2,35,['C0'],ex=['W3b'],f='1980.08.31',tag='choice',fx=['Solidarity is Poland\'s affair'],was=['SOV_Brezhnev: Answer the Polish Crisis'],lk=[['Answers','cwic_collapse.5']])
n('W3b','Intervene Against Solidarity',80.5,2,50,['C0'],ex=['W3a'],f='1981.12.13',tag='choice',alt=1,fx=['Sets Solidarity_Crushed'],was=['SOV_FP_Intervene_Against_Solidarnosc'],lk=[['Sets','Solidarity_Crushed']])
n('W4','The Urengoy Pipeline Deal',80,1,35,['C0'],f='1981.11.20',tag='initiative',fx=['Gas for Western Europe (real deal): opens the pipeline objective'],was=['SOV_Brezhnev: The Urengoy Pipeline Deal'],lk=[['Sends','events to WGR, FRA, ITA']])
n('W5','The Euromissile Talks',82,2,50,['W4'],f='1981.11.30',tag='initiative',fx=['Geneva talks on intermediate missiles (real)'],was=['SOV_Andropov: Open Geneva Talks on IRBMs in Europe'],lk=[['Sends','SOV_AND.10 to USA']])
n('W6','Korean Air Lines Flight 007',80.5,3,35,['W3a|W3b'],f='1983.09.01',tag='lever',fx=['The shoot-down (real): admit it (Balance: Ryasnoy up) or deny it'],was=['New'],lk=[['Reads','KAL 007 events']])
n('W7','Samantha Smith',82,3,35,['W5'],f='1982.12.01',tag='lever',fx=['Publish the girl\'s letter and invite her (real)'],was=['SOV_Andropov: Publish Samantha Smith\'s Letter in Pravda, Invite Samantha Smith'],lk=[['Fires','SOV_SamanthaSmith.2']])
n('W8','Chernobyl',81,4,35,['W6', 'W7'],f='1986.04.26',tag='lever',fx=['The accident (real): openness or cover-up'],was=['flavorsov.3'],lk=[['Reads','flavorsov.3']])
n('EVB','Bakatin, 1987',64,7,0,['C3'],tag='event',kind='event',fx=['Pan-European community; the Solidarity chain can reach its Round Table with a reformer in Moscow'],was=['Plan: Vadim Bakatin'])
n('EVC','The Union Breaks Apart',65,7,0,['C3'],tag='event',kind='event',fx=['A Yugoslav-style collapse driven by the republic opinion variables: militia republics fight, the rest secede'],was=['YUG breakup content as model'])
n('K4','A Ministry of Prices',22.75,5,50,['K3','Y3a|Y3b'],tag='lever',fx=['Needs the associations and the computer decision: Kruglov\'s price committee, Strain -5','Balance: Kruglov up'],was=['New'])
n('M4','The Ideological Commission',28.5,5,35,['M3'],tag='lever',fx=['Balance: Merkulov up'],was=['SOV_Brezhnev: Strengthen the Ideological Commission'])
n('P3','The Council of Republics',30.5,4,35,['P2a|P2b'],tag='lever',fx=['Republic first secretaries meet as a chamber: Balance: Meshyk up'],was=['New'])
n('P4','Republic Party Congresses',30.5,5,35,['P3'],tag='lever',fx=['Republic opinions up; Strain +5'],was=['New'])
n('U5','Return the Crimean Tatars',40,2,35,['U0'],tag='lever',fx=['The 1944 deportation undone (Beria\'s own amnesty taken further)'],was=['Beria draft: nationalities branch'])
n('U6','Republic Foreign Ministries',40.75,3,35,['U5'],tag='lever',fx=['Republics sign trade deals abroad: collapse risk up'],was=['New'])
n('O6','The People\'s Militia',44.5,2,35,['O0'],tag='lever',fx=['Voluntary patrols: Strain -5'],was=['New'])
n('O3','Close the Democracy Wall',42.5,3,35,['O2'],tag='lever',fx=['Balance: Merkulov up'],was=['New'])
n('O4','A Nuclear Safety Inspectorate',43.75,3,35,['O1'],tag='lever',fx=['Reactor oversight after Leningrad'],was=['SOV_Brezhnev: Strengthen Reactor Oversight'])
n('O7','Socialist Legality',44.75,3,35,['O6'],tag='lever',fx=['Strain -5'],was=['SOV_Brezhnev: Restore Socialist Legality'])
n('O5','Order and Reform',43.75,4,50,['O3','O4|O7'],tag='lever',fx=['Needs the wall closed and the inspectors: Balance: Kruglov up'],was=['New'])
n('V12','Advisers in Egypt',47.5,2,35,['V2a|V2b'],tag='initiative',fx=['Soviet air defence in Egypt (real, 1970)'],was=['New'])
n('V13','The Paris Peace Accords',46.5,2,35,['V1'],f='1973.01.27',tag='lever',fx=['The American war in Vietnam ends (real)'],was=['New'])
n('V14','An Asian Settlement',48.75,3,50,['V5','V13'],tag='initiative',fx=['Needs Beijing and Paris: trade across Asia'],was=['New'])
n('V15','Détente Codified',54.25,3,50,['V11','V9'],tag='lever',fx=['Needs Helsinki and Apollo-Soyuz: Western credit cheaper'],was=['New'])
n('G8','Agro-Industrial Associations',61.5,3,35,['G3'],tag='lever',fx=['The Food Programme organised by region'],was=['SOV_Brezhnev: Rural Consumer Cooperatives'])
n('G9','Leasing Contracts',61.75,5,35,['G4'],tag='lever',fx=['Firms lease plants from the state: Strain +5'],was=['New'])
n('C7','Younger Men in the Secretariat',65.25,1,35,['C0'],tag='lever',fx=['A generation born after 1920'],was=['SOV_Andropov: Introduce Regional Leaders into High Governing Positions'])
n('C8','Bakatin in the Regions',65.25,2,35,['C7'],tag='lever',fx=['The reformer proves himself as a regional first secretary'],was=['Plan: Vadim Bakatin'])
n('C13','Retire the Old Guard',65.75,3,35,['C8'],tag='lever',fx=['The last Beria-era cadres pensioned off'],was=['SOV_Brezhnev: Honour the Cadres'])
n('C9','Contested Elections for the Congress',65.75,5,35,['C2a|C2b'],tag='lever',alt=1,fx=['Several candidates per seat: People content, Strain +5'],was=['SOV_Khruschev_extended: Electoral Reform Directive'])
n('C10','The Union Treaty Draft',63.25,5,50,['C2a|C2b'],tag='lever',fx=['A new treaty for the 1987 Congress'],was=['New'])
n('C11','Bakatin\'s Programme',65.75,6,35,['C9|C10'],tag='lever',fx=['The cooperation line written down'],was=['Plan: Vadim Bakatin, Cooperation'])
n('H6','People\'s Control Inspectors',69.75,2,35,['H1'],tag='lever',fx=['Strain -5'],was=['SOV_Brezhnev: People\'s Control Commissions'])
n('H7','Audit the Ministries',69.5,3,35,['H6','H3'],tag='lever',fx=['Needs the inspectors and the Shchelokov case: Balance: Ryasnoy\'s heir up'],was=['SOV_Ogarkov: Expose Economic Mismanagement in Ministries'])
n('H8','Anti-Corruption Courts',69.75,4,35,['H7'],tag='lever',fx=['Strain -5'],was=['SOV_Ogarkov: Eliminate Bribes in State-Run Enterprises'])
n('E5','Baltic Self-Accounting',73,2,35,['E0'],tag='lever',alt=1,fx=['Estonia, Latvia and Lithuania keep their earnings: Strain +5'],was=['New'])
n('E6','The Popular Fronts',73.5,3,35,['E5'],tag='lever',alt=1,fx=['Republic movements tolerated: collapse risk up'],was=['New'])
n('W9','The Kabul Settlement',75.5,2,35,['W1a|W1b'],tag='initiative',fx=['A neutral Afghanistan by treaty'],was=['New'])
n('W12','A Summit with Deng',76.75,2,50,['C0'],tag='initiative',fx=['Two reforming parties meet: PRC opinion up'],was=['SOV_Andropov: Continue Normalization talks with the PRC'],lk=[['Sends','event to PRC']])
n('W10','Japan and the Kurils',78,2,35,['C0'],tag='initiative',fx=['Talks on the islands and Siberian investment'],was=['New'],lk=[['Sends','event to JAP']])
n('W11','Peace in Asia',76.25,3,50,['W9','W12'],tag='lever',fx=['Needs Kabul and Beijing settled: army spending down'],was=['New'])
n('W13','The Kuril Islands Deal',78,3,35,['W10'],tag='initiative',alt=1,fx=['Two islands for a peace treaty'],was=['New'])
START, END = '1966.5.1', '1987.12.31'
# The AI's default path (alternate history): generated by beria/from_drawio/autoorder.py.
ORDER = ('F0 Q0 K1 R12 M1 Q1a Q2 V1 O0 Y1 V2a V12 Y2 K2 Y3a R0 U0 V3a M2b P1 R2a U1 U5 O2 O6 V4 V5 P2b R3 R6 R9 U2a U6 O3 O7 P3 R4 V6 R7 R10 U4 O5 Q6 P4 R5 V7 R8 R11a V8 V13 V14 K3 K4 V10 V9 V11 V15 O1 O4 Q7 M3 M4 Q5 C0 E0 G0 H1 E1 G1 G2b C7 C8 E2a H6 W12 W10 C13 W1a W9 W11 W2 W3a C4 W4 W5 G3 G8 H2 W7 H3 H7 H8 H4 G4 W6 H5b G6 G9 C5 C1 C2a C10 C11 C6 W8 E3 C3').split()
META = dict(
    out='quadrumvirate_tree_draft.html', title='Quadrumvirate Tree Draft',
    hero_h='The Quadrumvirate, 1966 to 1987: Beria\'s reforms taken further, Deng-style, until 1987 decides',
    hero_p='From the team\'s leaders plan: after Beria, Kruglov, Ryasnoy, Merkulov and Meshyk rule together. Their course is a Soviet "reform and opening": contract farms, enterprise autonomy, dual-track prices, more special economic zones, joint ventures and a looser Union, each a step past Beria. Two checks decide the ending: the Balance of the Four at the 1977 Constitution (broken, and Razlatsky takes power) and the economy and the republics at the 1987 Union Congress (precarious, and the Union breaks apart as Yugoslavia did; sound, and Bakatin follows). Real events outside the Kremlin stay. Progress numbers are sample values.',
    window='Soviet Union · National Focus', sub='Kruglov · Ryasnoy · Merkulov · Meshyk · May 1966 to November 1987 · draft 2',
    nav=[['Plans', 0], ['The Four', 22], ['Reform and opening', 32.5], ['Republics and order', 38], ['Foreign 1966-77', 46], ['Chapter 2', 58.5], ['Foreign 1977-87', 75]],
    histx=22, first='Q5', end_label='The 1987 Union Congress', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the AI\'s default path against the dates',
    links_p='Draft 2 is built on the mod\'s own late-Soviet trees: every reform Brezhnev\'s tree offers and then tones down (Kosygin, Shchekino, Khudenko, family contracts, cooperative workshops, OGAS) is carried through here; Andropov\'s anti-corruption cases, labour-collective law, Geneva talks and Samantha Smith keep their dates; Ustinov\'s and Ogarkov\'s computerization feeds the science objective. Real events outside the Kremlin stay and are answered: the Six-Day War, the Prague Spring, Zhenbao, Ostpolitik, SALT, Helsinki, Apollo-Soyuz, the oil shock, Afghanistan, the Moscow Olympics, Solidarity, KAL 007 and Chernobyl. The Solidarity chain in CWIC_Soviet_Collapse keeps running; a reformer in Moscow (Bakatin) lets it go on, a crackdown stops it.',
    moved_h='Left for other trees', moved_p='Not drafted here.',
    note='From the team\'s <code>Newtrees.drawio</code> (CWIC USSR folder) and this session\'s Beria draft, 7 Dec 2026. The Balance of the Four and Reform Strain are proposals; the 1987 check reuses CWIC_is_fiscal_crisis, CWIC_is_stagflation and CWIC_is_debt_trap. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Chapter 1: the collective, 1966-1977 (clicked)', 22, 56], ['If the balance breaks', 57.5, 57.5], ['Chapter 2: the second collective, 1977-1987 (clicked)', 59, 83]],
    branches=[['The Four Modernisations (1966-75)', 0, 9, 1], ['The Socialist Market Economy (1976-85)', 11, 20, 1], ['The Four Members and the Collective', 22, 31], ['Reform and Opening', 33, 36.5], ['The Republics', 38.5, 40.75], ['Order', 42.5, 44.75], ['Middle East and Asia', 46.5, 49.5], ['Europe and the USA', 51, 55], ['Razlatsky', 57.5, 57.5], ['Reform', 59, 61.75], ['Succession', 63.25, 65.75], ['Corruption', 67.5, 69.75], ['Republics', 71, 73.5], ['Afghanistan and Asia', 75.5, 78], ['Europe and the USA', 79.5, 82]],
    cols=83, split=0, foreign=[[46.5, 55], [75.5, 82]], inlay=[4.2, 21], rows=11,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>The Balance of the Four and Reform Strain (proposed mechanics)</h3><small>Two meters shown in the tree; every clicked focus names what it moves. Each member plays the part a real Politburo figure played under Brezhnev</small>
<table class="ff"><tr><th>Member</th><th>Holds</th><th>Pushes for</th><th>Rises with</th></tr>
<tr><td>Sergei Kruglov (plays Kosygin)</td><td>The state: Council of Ministers, the plan</td><td>Order and gradual reform</td><td>The Kosygin Reform carried through, Feeling the Stones, A Smaller Army, Strike Hard</td></tr>
<tr><td>Vasily Ryasnoy (plays Andropov)</td><td>Security and intelligence</td><td>Opening to the West, technology by any means, anti-corruption</td><td>The KGB Information Centre, zones, Helsinki, the cotton audit, the Shadow Economy cases</td></tr>
<tr><td>Vsevolod Merkulov (plays Suslov; dies in office, the Chernenko years)</td><td>Ideology and the Party</td><td>The Four Cardinal Principles</td><td>The Socialist Way of Life, the Sakharov question, Operation Danube</td></tr>
<tr><td>Pavlo Meshyk (plays Shcherbytsky)</td><td>The republics</td><td>Korenizatsiya taken to a looser Union</td><td>The regional experiments Brezhnev suppressed, Khudenko's contract farms, a confederation</td></tr></table>
<p><b>Balance:</b> each member starts at 25 (of 100). At the 1977 Constitution, a member above 40 or below 10 breaks the collective: Razlatsky takes power. <b>Reform Strain</b> (0 to 100) rises with fast reform, dual-track prices, loans and republic autonomy, and falls with the plans and stabilising focuses. At the 1987 Union Congress, a crisis economy (the existing fiscal crisis, stagflation or debt trap triggers, or Strain above 70) together with strong republics (a confederation or republic militias) breaks the Union apart violently; otherwise Bakatin follows.</p>'''))
