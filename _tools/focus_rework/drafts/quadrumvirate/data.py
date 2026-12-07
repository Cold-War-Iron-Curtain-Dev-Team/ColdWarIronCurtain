# Draft 2 data: objective branches (bypass) + full clickable politics and foreign trees.
# node: id,name,x,y,cost(days, 0 = objective),pre,ex,floor,until,tag,alt,hist,fx,was,obj
N=[]
def n(id,name,x,y,cost=50,pre=(),ex=(),f=None,u=None,tag='choice',alt=0,hist=0,fx=(),was=(),obj=None,kind=None,lk=()):
    N.append(dict(lk=[list(l) for l in lk],id=id,n=name,x=x,y=y,c=cost,pre=list(pre),ex=list(ex),f=f,u=u,t=tag,alt=alt,hist=hist,fx=list(fx),w=list(was),obj=obj,k=kind or ('obj' if obj is not None else 'focus')))
O='objective'
# The Quadrumvirate (Kruglov, Ryasnoy, Merkulov, Meshyk), May 1966 to November 1987, after Beria's Union.
# From the team's leaders plan (Newtrees.drawio): Quadrumvirate 1965-1987, then Razlatsky (1977, if the
# collective breaks) or Bakatin (1987). Design: a Soviet "reform and opening" (Deng's China) that takes
# Beria's policies further; real events outside the Kremlin stay; a Yugoslav-style collapse if the economy
# is precarious in 1987.
# fx conventions: 'Balance: <member> up/down' moves the Balance of the Four; 'Strain +N/-N' moves Reform Strain.
# ---------- THE FOUR MODERNISATIONS (objective plan, chapter 1) ----------
n('A0','The Four Modernisations',4.5,0,0,tag=O,obj=[['Opens the plan',1,1]],fx=['Always bypassed: agriculture, industry, defence, science, and the opening'],was=['New'])
n('AA','Agriculture',0.5,1,0,['A0'],tag=O,obj=[['Agro-industrial complexes',520,600]],fx=['Food; Strain -5'],was=['Beria plans: The Kolkhoz Economy'])
n('AI','Industry',2.5,1,0,['A0'],tag=O,obj=[['Civilian factories',150,190]],fx=['Industry bonus'],was=['Beria plans: The Consumer Industry'])
n('AD','Defence',4.5,1,0,['A0'],tag=O,obj=[['ICBMs',60,200]],fx=['Parity reached: army spending can fall'],was=['Beria plans: The Rocket Forces'])
n('AS','Science and Technology',6.5,1,0,['A0'],tag=O,obj=[['Research: office parks in science towns',60,90]],fx=['Research speed'],was=['New'])
n('AO','The Opening',8.5,1,0,['A0'],tag=O,obj=[['Western trade partners',3,8]],fx=['Balance: Ryasnoy up'],was=['Beria plans: Opening to the West'])
n('AA1','Contract Farms',0,2,0,['AA'],tag=O,obj=[['Kolkhoz contracts signed (focus)',0,1],['Agro-industrial complexes',520,650]],fx=['Strain -5'],was=['New'])
n('AA2','Grain Self-Sufficiency',1,2,0,['AA'],tag=O,obj=[['Food surplus (no grain imports for 2 years)',0,1]],fx=['People content'],was=['New'])
n('AI1','The Togliatti Works',2,2,0,['AI'],tag=O,obj=[['Auto consumer industry (ci_auto)',1,3]],fx=['Consumer goods'],was=['Beria plans: Civilian Vehicles'])
n('AI2','Light Industry',3,2,0,['AI'],tag=O,obj=[['Consumer goods demand met',0.72,0.9]],fx=['Strain -5'],was=['New'])
n('AD1','A Smaller Army',4,2,0,['AD'],tag=O,obj=[['Divisions cut to',160,120]],fx=['Army spending one step down; Balance: Kruglov up'],was=['New'])
n('AD2','Rocket Parity',5,2,0,['AD'],tag=O,obj=[['ICBMs',60,250]],fx=['Strategic forces bonus'],was=['New'])
n('AS1','The Computer Network (OGAS)',6,2,0,['AS'],tag=O,obj=[['Computing technology',0,2]],fx=['Planning efficiency; Strain -5'],was=['New'])
n('AS2','The Science Towns',7,2,0,['AS'],tag=O,obj=[['Science towns (state development level 4)',2,6]],fx=['Research bonus'],was=['New'])
n('AO1','Zones Open',8,2,0,['AO'],tag=O,obj=[['Special economic zones',3,8]],fx=['Foreign investment'],was=['Beria plans: Special Economic Zones'])
n('AO2','Western Partners',9,2,0,['AO'],tag=O,obj=[['Joint ventures founded (focus)',0,1],['Western trade partners',3,6]],fx=['Balance: Ryasnoy up'],was=['New'])
n('AZ','The Modernisations Fulfilled',4.5,3,0,['AA1','AA2','AI1','AI2','AD1','AD2','AS1','AS2','AO1','AO2'],tag=O,obj=[['Plan objectives fulfilled',2,10]],fx=['Strain -15; read by the 1977 Constitution'],was=['New'])
# ---------- THE SOCIALIST MARKET ECONOMY (objective plan, chapter 2) ----------
n('B0','The Socialist Market Economy',15.5,0,0,['AZ'],tag=O,obj=[['Opened by The Second Collective',0,1]],fx=['Bypassed when chapter 2 opens'],was=['New'])
n('BP','Prices',11.5,1,0,['B0'],tag=O,obj=[['Inflation below 6%',0,1]],fx=['Strain -10'],was=['New'])
n('BE','Energy for Export',13.5,1,0,['B0'],tag=O,obj=[['Oil extracted',900,1200]],fx=['Hard currency; Strain -5'],was=['Beria plans: Siberian Fuel'])
n('BC','The Consumer Revolution',15.5,1,0,['B0'],tag=O,obj=[['Civilian factories',190,240]],fx=['People content'],was=['New'])
n('BF','Finance',17.5,1,0,['B0'],tag=O,obj=[['Credit rating',3,5]],fx=['Strain -10'],was=['New'])
n('BK','The Coastal Cities',19.5,1,0,['B0'],tag=O,obj=[['Office parks',120,180]],fx=['Growth'],was=['New'])
n('BP1','A Market for Grain',11,2,0,['BP'],tag=O,obj=[['Compulsory deliveries ended (focus)',1,1]],fx=['Food'],was=['New'])
n('BP2','A Stable Ruble',12,2,0,['BP'],tag=O,obj=[['Inflation below 4%',0,1]],fx=['Strain -10'],was=['New'])
n('BE1','The Urengoy Pipeline',13,2,0,['BE'],tag=O,obj=[['Pipeline to Europe (focus)',0,1]],fx=['Hard currency'],was=['New'])
n('BE2','Siberian Gas',14,2,0,['BE'],tag=O,obj=[['Gas and oil from Tyumen',40,120]],fx=['Fuel'],was=['New'])
n('BC1','Household Appliances',15,2,0,['BC'],tag=O,obj=[['Electronics consumer industry (ci_elec)',1,3]],fx=['People content'],was=['Beria plans: Consumer Electronics'])
n('BC2','Cooperative Shops',16,2,0,['BC'],tag=O,obj=[['Public services spending level',10,14]],fx=['People content'],was=['New'])
n('BF1','Pay Down the Debt',17,2,0,['BF'],tag=O,obj=[['Foreign debt below 20% of GDP',0,1]],fx=['Strain -15'],was=['New'])
n('BF2','A Soviet Stock Exchange',18,2,0,['BF'],tag=O,obj=[['Leningrad exchange opened (focus)',0,1]],fx=['Investment'],was=['New'])
n('BK1','The Baltic Cities',19,2,0,['BK'],tag=O,obj=[['Development level 4 in Riga, Tallinn, Leningrad',1,3]],fx=['Growth; Balance: Meshyk up'],was=['New'])
n('BK2','The Black Sea Cities',20,2,0,['BK'],tag=O,obj=[['Development level 4 in Odessa, Novorossiysk, Batumi',0,3]],fx=['Growth'],was=['New'])
n('BZ','A Sound Economy',15.5,3,0,['BP1','BP2','BE1','BE2','BC1','BC2','BF1','BF2','BK1','BK2'],tag=O,obj=[['Plan objectives fulfilled',0,10]],fx=['Strain -20; the 1987 check reads it'],was=['New'])
# ---------- ENTRY ----------
n('EV0','The XXIII Congress: Beria retires',26.5,0,0,tag='event',kind='event',fx=['Beria\'s Union ends; Kruglov, Ryasnoy, Merkulov and Meshyk share power (the plan: 1965-1987)'],was=[])
# ---------- CHAPTER 1, THE COLLECTIVE (1966-1977) ----------
n('Q0','The Collective of Four',26.5,1,35,['EV0'],tag='unlock',fx=['Opens the Balance of the Four: each member starts at 25','Kruglov holds the state, Ryasnoy security and intelligence, Merkulov ideology and the Party, Meshyk the republics'],was=['New'])
n('Q1a','Rotate the Chairmanship',25.5,2,35,['Q0'],ex=['Q1b'],tag='choice',fx=['Balance shifts halved; nobody rises fast'],was=['New'])
n('Q1b','First Among Equals',27.5,2,35,['Q0'],ex=['Q1a'],tag='choice',alt=1,fx=['Pick a first secretary by decision: that member up, the others down'],was=['New'])
n('Q2','The Central Advisory Commission',26.5,3,50,['Q1a|Q1b'],tag='lever',fx=['Beria\'s old guard retires with honour; Balance: Merkulov down; Strain -5'],was=['New (Deng\'s Central Advisory Commission)'])
n('Q3','Leading Small Groups',26.5,4,50,['Q2'],tag='unlock',fx=['One decision per member: each leading group raises its member'],was=['New'])
n('Q4a','Kruglov\'s State Council',25,5,35,['Q3'],tag='lever',fx=['Balance: Kruglov up','Plan discipline: Strain -5'],was=['New'])
n('Q4b','Ryasnoy\'s Committee',26,5,35,['Q3'],tag='lever',fx=['Balance: Ryasnoy up','Intelligence buys Western technology'],was=['New'])
n('Q4c','Merkulov\'s Ideological Commission',27,5,35,['Q3'],tag='lever',fx=['Balance: Merkulov up'],was=['New'])
n('Q4d','Meshyk\'s Council of Republics',28,5,35,['Q3'],tag='lever',fx=['Balance: Meshyk up','russian_opinion down'],was=['New'])
n('Q5','The 1977 Constitution',26.5,6,50,['Q4a|Q4b|Q4c|Q4d'],f='1977.10.07',tag='lever',fx=['THE FIRST CHECK: a member above 40 or below 10 breaks the collective and Razlatsky takes power','Otherwise the collective goes on: chapter 2 loads'],was=['New'])
# Reform and opening
n('R0','Seek Truth from Facts',30.5,1,35,['Q0'],tag='unlock',fx=['Balance: Ryasnoy up','Opens reform and opening'],was=['New (Deng\'s slogan, Beria\'s course)'])
n('R1','Practice Is the Sole Criterion',30.5,2,35,['R0'],tag='lever',fx=['Balance: Merkulov down'],was=['New'])
n('R2a','Cross the River by Feeling the Stones',29.5,3,35,['R1'],ex=['R2b'],tag='choice',fx=['Gradual reform: Strain rises half as fast','Balance: Kruglov up'],was=['New'])
n('R2b','The Great Leap of Reform',31.5,3,35,['R1'],ex=['R2a'],tag='choice',alt=1,fx=['Fast reform: growth up, Strain +15','Balance: Ryasnoy up'],was=['New'])
n('R3','Kolkhoz Contracts',29,4,50,['R2a|R2b'],tag='lever',fx=['The household responsibility system, Soviet style: Agriculture objectives faster','Balance: Meshyk up'],was=['Beria: Emergency Rise of Purchase Prices, taken further'])
n('R4','End Compulsory Deliveries',29,5,50,['R3'],tag='lever',fx=['Strain +5; food output up'],was=['New'])
n('R5','Enterprise Autonomy',30.5,4,50,['R2a|R2b'],tag='lever',fx=['Beria\'s economic charters made law: step toward market','Strain +5'],was=['Beria: Mandate State Economic Responsibility Charters, taken further'])
n('R6','Dual-Track Prices',30.5,5,50,['R5'],tag='lever',fx=['Plan prices and market prices side by side: Strain +10, growth up'],was=['New'])
n('R7','Let Some Get Rich First',30.5,6,35,['R6'],tag='lever',fx=['Strain +5; Balance: Kruglov down'],was=['New'])
n('R8','More Special Economic Zones',32,4,50,['R2a|R2b'],tag='lever',fx=['Zones in Kaliningrad, Riga, Odessa and Nakhodka','Balance: Ryasnoy up'],was=['Beria: Open Special Economic Zones, taken further'])
n('R9','The Joint Ventures Law',32,5,50,['R8'],tag='lever',fx=['Western firms may own 49%; opens the Western Partners objective'],was=['Beria: Welcome Western Investments, taken further'])
n('R10a','Western Credit',31.5,6,35,['R9'],ex=['R10b'],tag='choice',fx=['cwic_take_loan from Western banks: growth now, Strain +10 later','Debt trap risk'],was=['New'],lk=[['Uses','cwic_take_loan (lenders 3 to 8)'],['Feeds','CWIC_is_debt_trap']])
n('R10b','Pay as We Go',32.5,6,35,['R9'],ex=['R10a'],tag='choice',alt=1,fx=['No loans: slower, safer'],was=['New'])
n('R11','The Togliatti Deal',33.5,2,50,['R0'],f='1966.08.15',tag='initiative',fx=['FIAT builds the Volga car works (real, 15 Aug 1966): opens The Togliatti Works'],was=['New'],lk=[['Sends','event to Italy (ITA)'],['Opens','objective The Togliatti Works']])
# The republics
n('U0','The Union Treaty Commission',35.5,1,35,['Q0'],tag='unlock',fx=['Beria\'s Korenizatsiya taken further','Balance: Meshyk up'],was=['Beria: Codify Nationalities Autonomy Revisions, taken further'])
n('U1','Republic Khozraschet',34.5,2,50,['U0'],tag='lever',fx=['Republics keep their own accounts: russian_opinion down, Strain +5'],was=['New'])
n('U2a','A Federation',35,3,50,['U1'],ex=['U2b'],tag='choice',fx=['Moscow keeps the purse and the army'],was=['New'])
n('U2b','A Confederation',36,3,50,['U1'],ex=['U2a'],tag='choice',alt=1,fx=['The republics hold the purse: Balance: Meshyk up','Collapse risk up'],was=['New'])
n('U3','Republic Banks',34.5,4,50,['U2a|U2b'],tag='lever',fx=['Strain +5; growth in the rich republics'],was=['New'])
n('U4','Republic Territorial Defence',36.5,4,50,['U2b'],tag='lever',alt=1,fx=['Republic militias under republic command, as in Yugoslavia: Sets SOV_qd_republic_militias','A collapse in 1987 turns violent'],was=['New'])
n('U5','Language Laws',35.5,5,35,['U2a|U2b'],tag='lever',fx=['Titular languages official; russian_opinion down'],was=['Beria: Promote Local Language Usage, taken further'])
# Order
n('O0','The Four Cardinal Principles',39,1,35,['Q0'],tag='unlock',fx=['The socialist road, the dictatorship of the proletariat, the Party, Marxism-Leninism: Balance: Merkulov up'],was=['New (Deng\'s principles)'])
n('O1a','Tolerate the Democracy Wall',38,2,35,['O0'],ex=['O1b'],tag='choice',alt=1,fx=['Free speech on Pushkin Square: Balance: Merkulov down'],was=['New'])
n('O1b','Close the Democracy Wall',40,2,35,['O0'],ex=['O1a'],tag='choice',fx=['Balance: Merkulov up; Strain -5'],was=['New'])
n('O2','Strike Hard',39,3,50,['O1a|O1b'],tag='lever',fx=['MVD campaign against crime and speculators: Balance: Kruglov up, Strain -5'],was=['New'])
# Foreign, chapter 1 (real events outside the Kremlin stay)
n('F0','Peaceful Competition Continued',44.5,0,35,tag='unlock',fx=['Beria\'s foreign line carried on'],was=['Beria: Promote the Peaceful Competition Policy'])
n('V1','Aid to Hanoi',41,1,35,['F0'],tag='initiative',fx=['Arms and advisers to North Vietnam against the Americans'],was=['New'],lk=[['Reads','Indochina_War_Over'],['Feeds','Vietnam War content']])
n('V2a','Arm the Arabs',42,1,35,['F0'],ex=['V2b'],f='1967.06.05',tag='choice',fx=['The Six-Day War (real): Egypt and Syria rearmed'],was=['New'],lk=[['Reads','SIX_DAYS_WAR events']])
n('V2b','Mediate in the Middle East',43,1,35,['F0'],ex=['V2a'],f='1967.06.05',tag='choice',alt=1,fx=['Peaceful Competition: talks with Israel and the Arabs'],was=['New'],lk=[['Reads','SIX_DAYS_WAR events']])
n('V3a','Let the Prague Spring Bloom',44,1,35,['F0'],ex=['V3b'],f='1968.04.05',tag='choice',fx=['Beria\'s Treaty of Coordinated Sovereignty applied: no invasion'],was=['New'],lk=[['Answers','prague_spring events (Czechoslovakia)']])
n('V3b','Operation Danube',45,1,50,['F0'],ex=['V3a'],f='1968.08.20',tag='choice',alt=1,fx=['Invasion: Balance: Merkulov up; bloc opinion down'],was=['New'],lk=[['Answers','prague_spring events']])
n('V4','Talks after Zhenbao',46,1,35,['F0'],f='1969.03.02',tag='initiative',fx=['The border clash (real) leads to talks, not war'],was=['New'],lk=[['Reads','zhenbao_island']])
n('V5','Reconcile with Beijing',46,2,50,['V4'],tag='initiative',fx=['Two reformers\' states: trade and a border treaty'],was=['New'],lk=[['Feeds','PRC trees']])
n('V6','The Moscow Treaty with Bonn',47,1,35,['F0'],f='1970.08.12',tag='initiative',fx=['Ostpolitik (real): borders recognised, credits for pipes'],was=['New'],lk=[['Answers','WGR_60s Ostpolitik focuses']])
n('V7','The Helsinki Final Act',47,2,50,['V6'],f='1975.08.01',tag='lever',fx=['Borders confirmed; human rights clauses: Balance: Ryasnoy up'],was=['New'])
n('V8','SALT I',48,1,35,['F0'],f='1972.05.26',tag='initiative',fx=['Arms limits: army spending can fall'],was=['New'],lk=[['Answers','USA SALT content']])
n('V9','Apollo-Soyuz',48,2,35,['V8'],f='1975.07.15',tag='lever',fx=['The joint flight (real)'],was=['New'],lk=[['Reads','cwic_space_joint_agreed']])
n('V10','Sell Oil in the Crisis',45,2,35,['F0'],f='1973.10.17',tag='lever',fx=['The oil shock (real): hard currency, Strain -10'],was=['New'],lk=[['Reads','oil crisis content']])
# ---------- RAZLATSKY (if the collective breaks in 1977) ----------
n('ZR','Razlatsky\'s Takeover',50,1,0,[],tag='event',kind='event',fx=['The balance broke at the 1977 Constitution','A Razlatsky tree loads: purge Beria\'s economic policies, expel foreign companies, socialise industry (the plan: 1977-1991); not drafted'],was=['Plan: Alexei Razlatsky (1977-1991)'])
# ---------- CHAPTER 2, THE SECOND COLLECTIVE (1977-1987) ----------
n('C0','The Second Collective',55,0,35,f='1977.11.26',tag='unlock',fx=['Chapter 2 root (tree swap at the 1977 Constitution); opens The Socialist Market Economy'],was=['New'])
n('C1','Prepare the Next Generation',55,1,50,['C0'],tag='lever',fx=['Younger cadres enter the leading groups; Bakatin rises'],was=['New'])
n('C2a','Name Bakatin as Heir',54,2,35,['C1'],ex=['C2b'],tag='choice',fx=['The cooperation line: pan-European community'],was=['Plan: Vadim Bakatin (1987-1991)'])
n('C2b','Keep the Four',56,2,35,['C1'],ex=['C2a'],tag='choice',alt=1,fx=['No successor named: the collective rules on'],was=['New'])
n('C3','The 1987 Union Congress',55,6,50,['C2a|C2b'],f='1987.11.07',tag='lever',fx=['THE SECOND CHECK: an economy in crisis (CWIC_is_fiscal_crisis, CWIC_is_stagflation, CWIC_is_debt_trap, or Strain above 70) with strong republics breaks the Union violently','Otherwise Bakatin takes over'],was=['New'])
n('G0','The Second Reform',51.5,1,35,['C0'],tag='unlock',fx=['Reform deepens'],was=['New'])
n('G1a','Free the Prices',51,2,50,['G0'],ex=['G1b'],tag='choice',alt=1,fx=['Price reform in one stroke: Strain +20, shortages end'],was=['New'])
n('G1b','Price Stability First',52,2,35,['G0'],ex=['G1a'],tag='choice',fx=['Strain -5; slower'],was=['New'])
n('G2','The Bankruptcy Law',51.5,3,50,['G1a|G1b'],tag='lever',fx=['Strain +5; productivity up'],was=['New'])
n('G3','The Leningrad Exchange',51,4,50,['G2'],tag='lever',alt=1,fx=['Opens A Soviet Stock Exchange'],was=['New'])
n('G4','Rein In Inflation',52,4,50,['G2'],tag='lever',fx=['Strain -15; Balance: Kruglov up'],was=['New'])
n('G5','Open the Coastal Cities',51.5,5,50,['G3|G4'],f='1984.04.01',tag='lever',fx=['Opens The Coastal Cities objectives'],was=['New'])
n('E0','The Republics Grow Apart',58,1,35,['C0'],tag='unlock',fx=['Rich republics and poor republics'],was=['New'])
n('E1a','The Equalisation Fund',57.5,2,50,['E0'],ex=['E1b'],tag='choice',fx=['Strain -5; Baltic resentment'],was=['New'])
n('E1b','Let the Republics Keep Their Earnings',58.5,2,50,['E0'],ex=['E1a'],tag='choice',alt=1,fx=['Strain +10 in the poor republics; Balance: Meshyk up'],was=['New'])
n('E2','The Union of Sovereign Republics',58,3,75,['E1a|E1b'],tag='choice',alt=1,fx=['A peaceful confederation treaty: lowers the violence of any collapse'],was=['New'])
n('E3','Republic Armies',59,4,50,['E2'],tag='lever',alt=1,fx=['Sets SOV_qd_republic_militias; a collapse turns violent'],was=['New'])
n('E4','The Alma-Ata Protests',57,4,35,['E1a|E1b'],f='1986.12.16',tag='lever',fx=['Riots over a Russian first secretary in Kazakhstan (real): talks or troops'],was=['New'])
n('W1a','Stay Out of Afghanistan',61,1,35,['C0'],ex=['W1b'],f='1979.12.12',tag='choice',fx=['Peaceful Competition: aid, no troops'],was=['New'],lk=[['Reads','AFG_Revolution events']])
n('W1b','Intervene in Afghanistan',62,1,50,['C0'],ex=['W1a'],f='1979.12.12',tag='choice',alt=1,fx=['Sets AFGHANISTAN_SOV_WAR; Strain +10'],was=['New'],lk=[['Sets','AFGHANISTAN_SOV_WAR (Afghanistan_War.txt)']])
n('W2a','Let Warsaw Handle It',61,2,35,['W1a|W1b'],ex=['W2b'],f='1980.08.31',tag='choice',fx=['Solidarity (real) is Poland\'s affair under the Treaty of Coordinated Sovereignty'],was=['New'],lk=[['Answers','cwic_collapse.5 (if Warsaw will not act)']])
n('W2b','Intervene Against Solidarity',62,2,50,['W1a|W1b'],ex=['W2a'],f='1981.12.13',tag='choice',alt=1,fx=['Sets Solidarity_Crushed: stops the collapse chain'],was=['SOV_FP_Intervene_Against_Solidarnosc'],lk=[['Sets','Solidarity_Crushed (CWIC_Soviet_Collapse)']])
n('W3','The Urengoy Pipeline',63,1,50,['C0'],f='1982.01.01',tag='initiative',fx=['Gas for Western Europe: opens The Urengoy Pipeline objective'],was=['New'],lk=[['Sends','events to WGR, FRA, ITA']])
n('W4','Joint Ventures with Japan',63,2,35,['W3'],tag='initiative',fx=['Siberian development'],was=['New'],lk=[['Sends','events to JAP']])
n('W5','Chernobyl',60,5,35,['W2a|W2b'],f='1986.04.26',tag='lever',fx=['The accident (real): openness or cover-up'],was=['New'],lk=[['Reads','Chernobyl events (SovietUnion_Focus_Events)']])
n('EVB','Bakatin, 1987',55,7,0,['C3'],tag='event',kind='event',fx=['The cooperation line: formalise a pan-European community; the Solidarity chain can reach its Round Table with a reformer in Moscow'],was=['Plan: Vadim Bakatin (1987-1991)'])
n('EVC','The Union Breaks Apart',56,7,0,['C3'],tag='event',kind='event',fx=['A Yugoslav-style collapse: republics with their own militias declare independence; wars in the Caucasus and Central Asia'],was=['New'])

# ---------- timing and page ----------
START, END = '1966.5.1', '1987.12.31'
# The AI's default path (alternate history): generated by beria/from_drawio/autoorder.py.
ORDER = ('Q0 R0 F0 R11 U0 O0 V1 Q1a R1 U1 O1b V2a Q2 R2a U2a O2 Q3 V3a R3 R5 R8 U3 Q4a Q4b Q4c V4 V5 Q4d R4 R6 R9 U5 R7 R10a V6 V8 V10 V9 V7 Q5 C0 G0 C1 E0 G1b C2a E1a G2 G4 W1a W2a W3 W4 G5 W5 E4 C3').split()
META = dict(
    out='quadrumvirate_tree_draft.html', title='Quadrumvirate Tree Draft',
    hero_h='The Quadrumvirate, 1966 to 1987: Beria\'s reforms taken further, Deng-style, until 1987 decides',
    hero_p='From the team\'s leaders plan: after Beria, Kruglov, Ryasnoy, Merkulov and Meshyk rule together. Their course is a Soviet "reform and opening": contract farms, enterprise autonomy, dual-track prices, more special economic zones, joint ventures and a looser Union, each a step past Beria. Two checks decide the ending: the Balance of the Four at the 1977 Constitution (broken, and Razlatsky takes power) and the economy and the republics at the 1987 Union Congress (precarious, and the Union breaks apart as Yugoslavia did; sound, and Bakatin follows). Real events outside the Kremlin stay. Progress numbers are sample values.',
    window='Soviet Union · National Focus', sub='Kruglov · Ryasnoy · Merkulov · Meshyk · May 1966 to November 1987 · draft 1',
    nav=[['Plans', 0], ['The collective', 24.5], ['Reform and opening', 28.5], ['Republics and order', 33.5], ['Foreign 1966-77', 40.5], ['Chapter 2', 49.5]],
    histx=24.5, first='Q5', end_label='The 1987 Union Congress', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the AI\'s default path against the dates',
    links_p='Real events outside the Kremlin stay and are answered here: the Six-Day War, the Prague Spring, Zhenbao, Ostpolitik, SALT, Apollo-Soyuz, the oil shock, Afghanistan, Solidarity and Chernobyl. The Solidarity chain in CWIC_Soviet_Collapse keeps running; a reformer in Moscow (Bakatin) lets it go on, a crackdown stops it.',
    moved_h='Left for other trees', moved_p='Not drafted here.',
    note='From the team\'s <code>Newtrees.drawio</code> (CWIC USSR folder) and this session\'s Beria draft, 7 Dec 2026. The Balance of the Four and Reform Strain are proposals; the 1987 check reuses CWIC_is_fiscal_crisis, CWIC_is_stagflation and CWIC_is_debt_trap. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Chapter 1: the collective, 1966-1977 (clicked)', 24.5, 48], ['If the balance breaks', 50, 50], ['Chapter 2: the second collective, 1977-1987 (clicked)', 51, 63]],
    branches=[['The Four Modernisations (1966-77)', 0, 9, 1], ['The Socialist Market Economy (1977-87)', 11, 20, 1], ['The Collective', 25, 28], ['Reform and Opening', 29, 33.5], ['The Republics', 34.5, 36.5], ['Order', 38, 40], ['Abroad', 41, 48], ['Razlatsky', 50, 50], ['Reform', 51, 52], ['Succession', 54, 56], ['Republics', 57, 59], ['Abroad', 60, 63]],
    cols=64, split=0, foreign=[[41, 48], [60, 63]], inlay=[4.2, 21], rows=11,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>The Balance of the Four and Reform Strain (proposed mechanics)</h3><small>Two meters shown in the tree; every clicked focus names what it moves</small>
<table class="ff"><tr><th>Member</th><th>Holds</th><th>Pushes for</th><th>Rises with</th></tr>
<tr><td>Sergei Kruglov</td><td>The state: Council of Ministers, the plan</td><td>Order and gradual reform</td><td>Kruglov's State Council, Feeling the Stones, Strike Hard, Rein In Inflation</td></tr>
<tr><td>Vasily Ryasnoy</td><td>Security and intelligence</td><td>Opening to the West, technology by any means</td><td>Ryasnoy's Committee, Seek Truth from Facts, zones, Helsinki</td></tr>
<tr><td>Vsevolod Merkulov</td><td>Ideology and the Party</td><td>The Four Cardinal Principles</td><td>Merkulov's Ideological Commission, closing the Democracy Wall</td></tr>
<tr><td>Pavlo Meshyk</td><td>The republics</td><td>Korenizatsiya taken to a looser Union</td><td>Meshyk's Council of Republics, kolkhoz contracts, a confederation</td></tr></table>
<p><b>Balance:</b> each member starts at 25 (of 100). At the 1977 Constitution, a member above 40 or below 10 breaks the collective: Razlatsky takes power. <b>Reform Strain</b> (0 to 100) rises with fast reform, dual-track prices, loans and republic autonomy, and falls with the plans and stabilising focuses. At the 1987 Union Congress, a crisis economy (the existing fiscal crisis, stagflation or debt trap triggers, or Strain above 70) together with strong republics (a confederation or republic militias) breaks the Union apart violently; otherwise Bakatin follows.</p>'''))
