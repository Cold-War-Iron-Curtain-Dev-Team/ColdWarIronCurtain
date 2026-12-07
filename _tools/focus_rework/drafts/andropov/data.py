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
# ---------- ANDROPOV'S COMMITTEE: ORDER AND CORRUPTION ----------
n('EV0','Zhukov Dies: Andropov Elected',27,0,0,tag='event',kind='event',fx=['SOV_ZKH.3, second option, 18 Jun 1974','The KGB chairman takes the Party'],was=['SOV_ZKH.3'])
n('P0','Address Accumulated Problems',27,1,35,['EV0'],tag='unlock',fx=['Opens the anti-corruption decisions (sov_andropov_decisions)','Uses the existing corruption value: every case lowers it'],was=['SOV_Andropov: Address Accumulated Problems'])
n('P1','Prepare the Anti-Corruption Campaign',23.5,2,35,['P0'],tag='lever',fx=['Unlocks SOV_run_anti_corruption_campaign'],was=['SOV_Andropov: Prepare Anti-Corruption Campaign'])
n('P2','The Shchelokov Case',23,3,35,['P1'],tag='lever',fx=['The interior minister falls: unlocks SOV_Shchelokov_Case'],was=['SOV_Andropov: Rearrange KGB and MVD leadership'])
n('P3','The Eliseevsky Case',24,3,35,['P1'],tag='lever',fx=['The Moscow food-shop scandal: unlocks SOV_Eliseevsky_Case'],was=['SOV_Andropov: Mass Arrests of Corrupted Officials'])
n('P4','The Uzbek Cotton Affair',23.5,4,50,['P2|P3'],tag='lever',fx=['Unlocks SOV_New_Case_In_Asia; uzbekistani_opinion down, corruption down'],was=['SOV_Andropov: Investigation of Abuses in the Uzbek Cotton Industry'])
n('P5a','Print the Cases in Pravda',23,5,35,['P4'],ex=['P5b'],tag='choice',alt=1,fx=['Openness about crime: corruption down faster, stability down'],was=['SOV_Andropov: Allow Printing Negative Materials about Economic Crimes'])
n('P5b','Quiet Purges',24,5,35,['P4'],ex=['P5a'],tag='choice',hist=1,fx=['Stability kept'],was=['New'])
n('P6','Replace the Obkom Secretaries',23.5,6,50,['P5a|P5b'],tag='lever',fx=['A generation of regional bosses retired'],was=['SOV_Andropov: Replace Unscrupulous Ministers and Obkom Secretaries'])
n('Q1','Chebrikov to the KGB',26,2,35,['P0'],tag='lever',fx=['The plan\'s heir takes the Committee'],was=['Plan: Victor Chebrikov'])
n('Q2','The XXV Congress',26,3,50,['Q1'],f='1976.02.24',tag='lever',fx=['The Tenth Plan carries the experiment'],was=['SOV_Brezhnev: Report to the XXVth Congress'])
n('Q3','Regional Leaders to Moscow',26,4,35,['Q2'],tag='lever',fx=['Romanov, Gorbachev, Aliyev brought up: political power'],was=['SOV_Andropov: Introduce Regional Leaders into High Governing Positions'])
n('Q4','The XXVI Congress',26,5,50,['Q3'],f='1981.02.23',tag='lever',fx=['The Eleventh Plan'],was=['SOV_Brezhnev: Resolutions of the XXVIth Congress'])
n('Q5','Address Andropov\'s Failing Health',26,6,35,['Q4'],f='1983.02.01',tag='lever',fx=['Kidney failure (real): the succession is prepared'],was=['SOV_Andropov: Address Andropov Failing Health (SOV_AND.24)'])
n('Q6','Prepare a New Generation of Leaders',26,7,50,['Q5'],tag='lever',fx=['Chebrikov\'s goal set in advance'],was=['Plan: Chebrikov, Prepare New Generation of Soviet Leaders'])
n('EVD','Andropov Dies',27,8,0,['Q6'],tag='event',kind='event',fx=['9 Feb 1984 (his real date): SOV_ZKH.5, Chebrikov'],was=['SOV_ZKH.5'])
# ---------- THE NEW CONSTITUTION ----------
n('K0','The Constitutional Commission',29.5,1,35,['EV0'],tag='unlock',fx=['The plan\'s second goal: a new constitution, chosen article by article'],was=['Plan: Establish a New Constitution'])
n('K1a','The Leading Role of the Party',29,2,35,['K0'],ex=['K1b'],tag='choice',hist=1,fx=['Article 6 as in 1977'],was=['SOV_Brezhnev: Article Six'])
n('K1b','A State of Law',30,2,50,['K0'],ex=['K1a'],tag='choice',alt=1,fx=['Courts and procurators above the Party: corruption down, Party power down'],was=['New'])
n('K2a','Labour Collectives in the Constitution',29,3,35,['K1a|K1b'],ex=['K2b'],tag='choice',alt=1,fx=['Workers\' councils manage firms: opens Labour Collectives early'],was=['SOV_Andropov: Adopt the Law on Labor Collectives'])
n('K2b','State Enterprises Only',30,3,35,['K1a|K1b'],ex=['K2a'],tag='choice',hist=1,fx=['Ministries keep control'],was=['New'])
n('K3a','One Soviet People',29,4,35,['K2a|K2b'],ex=['K3b'],tag='choice',hist=1,fx=['Republics\' rights trimmed: russian_opinion up'],was=['SOV_Brezhnev: The Doctrine of Developed Socialism'])
n('K3b','A Federation of Equals',30,4,35,['K2a|K2b'],ex=['K3a'],tag='choice',alt=1,fx=['Republic opinions up'],was=['SOV_Ogarkov: Resolve the question of Regional Autonomy'])
n('K4','The Andropov Constitution',29.5,5,50,['K3a|K3b'],f='1977.10.07',tag='lever',fx=['Adopted on the real date of the 1977 Constitution, with the chosen articles'],was=['SOV_Brezhnev: The New Soviet Constitution'])
n('K5','Rights and Duties of Citizens',29.5,6,35,['K4'],tag='lever',fx=['Stability'],was=['SOV_Brezhnev: Rights and Duties of Citizens'])
# ---------- REFORM THE ECONOMY ----------
n('R0','Create the Economic Department',33.5,1,35,['EV0'],tag='unlock',fx=['A Central Committee department for reform'],was=['SOV_Andropov: Create Economic Department of the CPSU Central Committee'])
n('R1a','The Romanov-Dolgikh Team',33,2,35,['R0'],ex=['R1b'],tag='choice',hist=1,fx=['Innovation in planning with limited socialist market'],was=['SOV_Andropov: Romanov-Dolgikh Team Leadership'])
n('R1b','The Gorbachev-Ryzhkov Team',34,2,35,['R0'],ex=['R1a'],tag='choice',alt=1,fx=['Socialist market and a private sector'],was=['SOV_Andropov: Gorbachev-Ryzhkov Team Leadership'])
n('R2','Invite Kádár',33.5,3,35,['R1a|R1b'],tag='initiative',fx=['Study the Hungarian model'],was=['SOV_Andropov: Invite [HUN.GetLeader] (SOV_AND.20)'],lk=[['Sends','SOV_AND.20; HUN opinion']])
n('R3','Prepare the Basis for an Economic Experiment',33.5,4,50,['R2'],tag='lever',fx=['Opens the experiment objectives'],was=['SOV_Andropov: Prepare the Basis for an Economic Experiment'])
n('R4','Start Big and Small Experiments',33.5,5,50,['R3'],tag='lever',fx=['Unlocks SOV_Start_Small_experiment'],was=['SOV_Andropov: Start Big and Small Experiments'])
n('R5','The Law on Labour Collectives',33.5,6,50,['R4'],tag='lever',fx=['SOV_AND.25'],was=['SOV_Andropov: Adopt the Law on Labor Collectives'])
n('D1','Labour Discipline',36,2,35,['R0'],tag='lever',fx=['Raids on idlers in shops and bathhouses (real, 1983): productivity up, People irritated'],was=['SOV_Andropov: Start Campaign on Strengthening Labour Discipline'])
n('D2a','Toe the Line on Local Measures',35.5,3,35,['D1'],ex=['D2b'],tag='choice',hist=1,fx=['Local excesses tolerated'],was=['SOV_Andropov: Toe the Line on Local Inadequate Discipline Measures'])
n('D2b','Modernise Administrative Measures',36.5,3,35,['D1'],ex=['D2a'],tag='choice',alt=1,fx=['Discipline by incentives, not raids'],was=['SOV_Andropov: Modernise Administrative Measures'])
n('D3','The Food Programme',36,4,50,['D2a|D2b'],f='1982.05.24',tag='lever',fx=['Real programme'],was=['SOV_Brezhnev: The Food Programme'])
# ---------- ABROAD: CONFRONTATION ----------
n('W0','Confrontation',45,0,35,['EV0'],tag='unlock',fx=['The plan\'s foreign line: no illusions about détente'],was=['Plan: FP Confrontation'])
n('W1','Helsinki without Basket Three',39,1,35,['W0'],f='1975.08.01',tag='lever',fx=['Borders signed; the Helsinki groups arrested later'],was=['SOV_Brezhnev: Arrest the Helsinki Watch Groups'])
n('W2','Operation Carlota',40,1,35,['W0'],f='1975.11.11',tag='initiative',fx=['Airlift for Cuban troops in Angola (real)'],was=['New'])
n('W3','The Ogaden War',41,1,35,['W0'],f='1977.07.13',tag='choice',fx=['Back Ethiopia (real) or Somalia'],was=['New'])
n('W4','Deploy Rockets in Eastern Europe',42,1,50,['W0'],f='1976.05.01',tag='lever',fx=['The SS-20 forward: USA and the Pact get events'],was=['SOV_Andropov: Deploy Rockets in Eastern Europe (SOV_AND.13, SOV_AND.14)'],lk=[['Sends','SOV_AND.13 to USA']])
n('W5a','Intervene in Afghanistan',43,1,35,['W0'],ex=['W5b'],f='1979.12.12',tag='choice',hist=1,fx=['Andropov came round to it in reality: AFGHANISTAN_SOV_WAR'],was=['SOV_Brezhnev: The Afghan Question'],lk=[['Sets','AFGHANISTAN_SOV_WAR']])
n('W5b','Leave Kabul to Itself',44,1,35,['W0'],ex=['W5a'],f='1979.12.12',tag='choice',alt=1,fx=['Advisers only'],was=['New'])
n('W6','Martial Law in Poland',45,1,35,['W0'],f='1981.12.13',tag='choice',fx=['Sets Solidarity_Crushed'],was=['SOV_Brezhnev: Answer the Polish Crisis'],lk=[['Sets','Solidarity_Crushed']])
n('W7','Operation RYaN',42,2,50,['W4'],f='1981.05.01',tag='lever',fx=['Andropov\'s real programme to detect a first strike'],was=['New'])
n('W8','Open Geneva Talks on IRBMs',46,1,35,['W0'],f='1981.11.30',tag='initiative',fx=['SOV_AND.10 to the USA'],was=['SOV_Andropov: Open Geneva Talks on IRBMs in Europe'],lk=[['Sends','SOV_AND.10']])
n('W9a','Accords Signed',45.5,2,35,['W8'],ex=['W9b'],tag='choice',alt=1,fx=['Threat down'],was=['SOV_Andropov: Accords Signed'])
n('W9b','Talks Failed',46.5,2,35,['W8'],ex=['W9a'],tag='choice',hist=1,fx=['Threat up'],was=['SOV_Andropov: Talks Failed'])
n('W10','Samantha Smith',47,1,35,['W0'],f='1982.12.01',tag='lever',fx=['Publish the letter and invite her (real)'],was=['SOV_Andropov: Publish Samantha Smith\'s Letter, Invite Samantha Smith'],lk=[['Fires','SOV_SamanthaSmith.2']])
n('W11','Korean Air Lines Flight 007',42,3,35,['W7'],f='1983.09.01',tag='lever',fx=['Admit or deny (real)'],was=['New'])
n('W12a','Able Archer: Stand Down',41.5,4,35,['W11'],ex=['W12b'],f='1983.11.07',tag='choice',hist=1,fx=['The war scare passes'],was=['New'])
n('W12b','Able Archer: Strike First?',42.5,4,35,['W11'],ex=['W12a'],f='1983.11.07',tag='choice',alt=1,fx=['Forces on alert: world tension up'],was=['New'])
n('W13','Normalisation Talks with China',48,1,50,['W0'],tag='initiative',fx=['Keep Zhukov\'s alliance alive, or mend it'],was=['SOV_Andropov: Continue Normalization talks with the PRC'],lk=[['Sends','event to PRC']])
n('W14','Hanoi or Beijing',48,2,35,['W13'],f='1979.02.17',tag='choice',fx=['The Sino-Vietnamese War: choose a side'],was=['New'])
START, END = '1974.6.18', '1984.2.9'
ORDER = ('W0 P0 K0 R0 W13 P1 Q1 K1a R1a D1 P2 W1 P3 K2b W2 R2 D2a Q2 W4 P4 Q3 K3a R3 P5b R4 P6 R5 W3 K4 K5 W14 W5a Q4 W7 W8 W6 W9b D3 W10 Q5 Q6 W11 W12a').split()
META = dict(
    out='andropov_tree_draft.html', title='Andropov Tree Draft',
    hero_h='Andropov after Zhukov, 1974 to 1984: discipline, reform and a new constitution',
    hero_p='From the team\'s leaders plan: when Zhukov dies the KGB inherits. Andropov reforms the economy and writes a new constitution, eight years before he did in reality, while confronting the West. The existing SOV_Andropov tree (the corruption cases, labour discipline, the economic experiment, the Hungarian model, Geneva and the rockets) is the base. Andropov dies on 9 February 1984; Chebrikov follows.',
    window='Soviet Union · National Focus', sub='Yu. V. Andropov · June 1974 to February 1984 · draft 1',
    nav=[['Plans', 0], ['Order and corruption', 22], ['The Constitution', 28.5], ['Reform', 32.5], ['Abroad', 38]],
    histx=22, first='K4', end_label='Andropov\'s death', path_btn='Show default path', path_label='default path step',
    timeline_h='Timeline check: the default path against the dates',
    links_p='The existing SOV_Andropov decisions (anti-corruption campaign, the Shchelokov, Eliseevsky and Asian cases, Decrees 659 and 814, the small experiment) and events (SOV_AND.10 to .25, Samantha Smith) are reused. Real events stay: Helsinki, Angola, the SS-20, the Ogaden, Afghanistan, the Sino-Vietnamese War, Poland, RYaN, Geneva, KAL 007 and Able Archer.',
    moved_h='Left for other trees', moved_p='Not drafted here.',
    note='From the team\'s <code>Newtrees.drawio</code> and the existing <code>SOV_Andropov.txt</code>, with the 1974-84 calendar of SOV_Brezhnev and SOV_Ogarkov, 7 Dec 2026. The Constitution articles are proposals. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
    zones=[['Objectives: completed by playing, never clicked', 0, 20], ['Andropov, 1974-1984 (clicked)', 22, 48.5]],
    branches=[['The Economic Experiment (1975-85)', 0, 9, 1], ['The Answer to NATO', 11, 20, 1], ['The Corruption Cases', 22.5, 24.5], ['The Committee', 25.5, 27], ['The New Constitution', 28.5, 30.5], ['Reform and Discipline', 32.5, 37], ['Abroad', 38.5, 48.5]],
    cols=49, split=0, foreign=[[38.5, 48.5]], inlay=[4.2, 21], rows=9,
    panel=dict(x=0, y=7.4, w=21, html='''<h3>Corruption and the Constitution (proposed mechanics)</h3><small>Every clicked focus names what it moves</small>
<p><b>Corruption</b> uses the mod\'s existing value (<code>cwic_change_corruption</code>, as in SOV_Andropov). Each case and decision lowers it; printing the cases in Pravda lowers it faster at a cost in stability. Low corruption makes the experiment objectives cheaper to reach.</p>
<p><b>The New Constitution</b> is written article by article: the Party\'s role, labour collectives, the nationalities. It is adopted on 7 October 1977 (the real date) with the chosen articles, and those choices set what the reform branch can do: a State of Law and labour collectives open the market experiment sooner.</p>
<p><b>Andropov\'s death (9 Feb 1984):</b> SOV_ZKH.5 makes Chebrikov General Secretary (the plan: win any war, prepare a new generation).</p>'''))
