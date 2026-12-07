# Andrei Braun, the Beria line: Beria retires at the XXIII Congress (sov_quad.0, second option, 1966). Chapter 1, 1966-1981.
# Leaders plan (Newtrees.drawio): Andrei Braun (1965-1991), FP Confrontation; goals: pursue indigenization, reform the
# economy, decentralize the USSR. Braun is the plan's own character: a Volga German who ran Beria's nationalities policy
# (Korenizatsiya restarted in the Beria Union tree). Only offered if Beria restarted Korenizatsiya.
# Mechanic: decentralisation (SOV_bn_dec, 0-100, starts 30): how much the republics and enterprises decide for themselves.
# Chapter 2 (1981-1991) is not drafted.
from kit import new, fyp, meta, auto_order, O
n, N = new()
fyp(n, [8, 9, 10, 11])
n('EV0', 'Beria Retires: Braun Elected', 33, 0, 0, tag='event', kind='event', fx=['sov_quad.0, second option (XXIII Congress, 1966): only if Beria restarted Korenizatsiya', 'Decentralisation starts at 30'], was=['SOV_BER.2 option b (never fired)'])
# ---------- INDIGENIZATION ----------
n('I0', 'Korenizatsiya Completed', 25, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s first goal: every nation governed by its own cadres. Decentralisation +5, republic opinions up'], was=['Plan: Pursue Indigenization'])
n('I1', 'The Volga German Republic Restored', 23, 2, 50, ['I0'], tag='lever', fx=['Braun\'s own people return to the Volga: people content, Decentralisation +5'], was=['Beria Union: Create the Jewish and Volga German SSR'])
n('I2', 'Native Cadres in Every Obkom', 24.5, 2, 35, ['I0'], tag='lever', fx=['Republic opinions up, Party irritated'], was=['New'])
n('I3', 'Schools in the Native Tongue', 26, 2, 35, ['I0'], tag='lever', fx=['Republic opinions up'], was=['Beria Union: Promote Local Language Usage'])
n('I4', 'Return the Deported Peoples', 27.25, 2, 50, ['I0'], tag='lever', fx=['Chechens, Crimean Tatars and Meskhetians go home: stability down, republic opinions up'], was=['New'])
n('I5a', 'Republic Citizenship', 23.25, 3, 50, ['I1', 'I2'], ex=['I5b'], tag='choice', alt=1, fx=['A passport of the republic beside the Union\'s: Decentralisation +10'], was=['New'])
n('I5b', 'One Soviet Citizenship', 24.25, 3, 35, ['I1', 'I2'], ex=['I5a'], tag='choice', hist=1, fx=['Stability up'], was=['New'])
n('I6', 'National Academies of Sciences', 25.75, 3, 50, ['I3'], tag='lever', fx=['Research up'], was=['New'])
n('I7', 'Crimea for the Tatars', 27.25, 3, 50, ['I3', 'I4'], tag='choice', fx=['A Crimean Tatar autonomy: ukrainian_opinion down, stability up'], was=['New'])
n('I8', 'Russian as a Second Language', 24, 4, 35, ['I5a|I5b', 'I6'], tag='lever', fx=['russian_opinion down, republic opinions up'], was=['New'])
n('I9', 'The Nationalities Chamber', 26.25, 4, 50, ['I6', 'I7'], tag='lever', fx=['The Soviet of Nationalities gets a veto on national questions: Decentralisation +5'], was=['New'])
n('I10', 'Indigenization Reviewed', 25, 5, 50, ['I8', 'I9'], tag='lever', fx=['Needs both: a decade of native cadres judged at the Congress, stability up'], was=['New'])
# ---------- REFORM THE ECONOMY ----------
n('E0', 'Reform the Economy', 32, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal, carried on from Beria\'s NEP studies: productivity up'], was=['Plan: Reform the Economy'])
n('E1', 'Enterprise Self-Financing', 30, 2, 50, ['E0'], tag='lever', fx=['Firms keep their profits: productivity up, Decentralisation +5'], was=['Beria Union: Mandate State Economic Responsibility'])
n('E2', 'The Togliatti Deal', 31.5, 2, 35, ['E0'], f='1966.08.15', tag='initiative', fx=['FIAT builds the Volga car works: consumer goods up, ITA opinion up'], was=['New'])
n('E3', 'Wholesale Trade between Firms', 33, 2, 50, ['E0'], tag='lever', fx=['Firms buy and sell inputs without Gosplan: productivity up'], was=['New'])
n('E4', 'Western Technology Licences', 34.5, 2, 35, ['E0'], tag='lever', fx=['Licences bought abroad: research up'], was=['Beria Union: Propose Tech Exchange with Western Corporations'])
n('E5a', 'Prices Set by Contract', 30.25, 3, 50, ['E1', 'E3'], ex=['E5b'], tag='choice', alt=1, fx=['Decentralisation +10, productivity up, stability down'], was=['New'])
n('E5b', 'Prices Set by the State Committee', 31.25, 3, 35, ['E1', 'E3'], ex=['E5a'], tag='choice', hist=1, fx=['Planning speed up'], was=['New'])
n('E6', 'Cooperative Workshops', 32.75, 3, 50, ['E2', 'E3'], tag='lever', fx=['Small cooperatives in services: consumer goods up'], was=['New'])
n('E7', 'Joint Ventures', 34.25, 3, 50, ['E4'], tag='lever', fx=['Western firms may own a share: trade up, Party irritated'], was=['New'])
n('E8', 'Contract Farms', 30.5, 4, 50, ['E5a|E5b'], tag='lever', fx=['Khudenko\'s family teams spread: food up'], was=['New'])
n('E9', 'Oil for Machines', 32.25, 4, 50, ['E6', 'E7'], f='1973.10.17', tag='lever', fx=['The oil shock pays for Western machines: trade up'], was=['New'])
n('E10', 'Republic Banks', 34, 4, 50, ['E7'], tag='lever', fx=['Every republic its own state bank: Decentralisation +10'], was=['New'])
n('E11', 'A Socialist Market', 31.5, 5, 50, ['E8', 'E9'], tag='lever', fx=['Needs the farms and the machines: productivity up, consumer goods up'], was=['New'])
n('E12', 'Hard Budgets', 33.5, 5, 50, ['E9', 'E10'], tag='lever', fx=['Loss-making firms may close: productivity up, people irritated'], was=['New'])
# ---------- DECENTRALIZE THE USSR ----------
n('D0', 'Decentralize the Union', 39, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s third goal: Moscow keeps the army, the currency and foreign policy. Decentralisation +5'], was=['Plan: Decentralize the USSR'])
n('D1', 'Republic Ministries', 37.5, 2, 50, ['D0'], tag='lever', fx=['Light industry and agriculture to the republics: Decentralisation +5, productivity up'], was=['New'])
n('D2', 'Regional Economic Councils', 39, 2, 50, ['D0'], tag='lever', fx=['Planning by region: planning speed up'], was=['New'])
n('D3', 'The Republics\' Budgets', 40.5, 2, 35, ['D0'], tag='lever', fx=['Republics keep a share of turnover tax: Decentralisation +5, republic opinions up'], was=['New'])
n('D4', 'The XXIV Congress', 38, 3, 50, ['D1', 'D2'], f='1971.03.30', tag='lever', fx=['The Ninth Plan by republic: stability up'], was=['New'])
n('D5a', 'A Union Treaty', 39.5, 3, 50, ['D2', 'D3'], ex=['D5b'], tag='choice', hist=1, fx=['The 1922 treaty renewed with new powers: Decentralisation +10, stability up'], was=['New'])
n('D5b', 'A Commonwealth of Republics', 40.5, 3, 50, ['D2', 'D3'], ex=['D5a'], tag='choice', alt=1, fx=['Decentralisation +20, stability down'], was=['New'])
n('D6', 'The 1977 Constitution', 38.25, 5, 50, ['D8', 'D7'], f='1977.10.07', tag='lever', fx=['The republics\' powers written in: stability up'], was=['New'])
n('D7', 'Republic Elections', 39.75, 4, 50, ['D5a|D5b'], tag='lever', fx=['Several candidates for the republic soviets: people content, Party irritated'], was=['New'])
n('D8', 'The XXV Congress', 38.25, 4, 50, ['D4', 'D5a|D5b'], f='1976.02.24', tag='lever', fx=['Stability up'], was=['New'])
n('D9', 'Limits from Moscow', 39.75, 5, 35, ['D7'], tag='lever', fx=['Army, currency and foreign policy stay central: Decentralisation -10, Party content'], was=['New'])
n('D10', 'The XXVI Congress', 39, 6, 50, ['D8', 'D9'], f='1981.02.23', tag='lever', fx=['End of chapter 1: the decentralisation reached shapes the 1980s'], was=['New'])
# ---------- THE ORGANS AND THE ARMY ----------
n('A0', 'Beria\'s Heirs in the Organs', 45, 1, 35, ['EV0'], tag='unlock', fx=['The MVD men who made Braun: KGB efficiency up'], was=['New'])
n('A1', 'An MVD Man at the KGB', 43.5, 2, 35, ['A0'], tag='lever', fx=['KGB efficiency up'], was=['New'])
n('A2', 'Republic Military Districts', 45, 2, 50, ['A0'], tag='lever', fx=['Districts drawn on republic borders: Decentralisation +5, army content'], was=['New'])
n('A3', 'The Missile Build-Up', 46.5, 2, 50, ['A0'], tag='lever', fx=['Confrontation needs parity: military production up'], was=['New'])
n('A4', 'National Units', 44, 3, 50, ['A1', 'A2'], tag='choice', fx=['Divisions recruited by nationality: republic opinions up, army content'], was=['New'])
n('A5', 'The SS-20', 46, 3, 50, ['A3'], f='1976.05.01', tag='lever', fx=['War support up'], was=['New'])
n('A6', 'A Ready Army', 45, 4, 50, ['A4', 'A5'], tag='lever', fx=['Army experience'], was=['New'])
# ---------- CONFRONTATION ABROAD ----------
n('A7', 'Civil Defence in the Republics', 46.5, 4, 35, ['A5'], tag='lever', fx=['Shelters run by republic governments: war support up, Decentralisation +5'], was=['New'])
n('F1a', 'Operation Danube', 49.5, 1, 35, ['A0'], ex=['F1b'], f='1968.08.20', tag='choice', hist=1, fx=['CZE opinion down, stability up'], was=['SOV_Brezhnev: Prague Spring'])
n('F1b', 'Let Dubcek Reform', 50.5, 1, 35, ['A0'], ex=['F1a'], f='1968.08.20', tag='choice', alt=1, fx=['Reform at home makes reform abroad tolerable: CZE opinion up'], was=['New'])
n('F2', 'Damansky Island', 51.75, 1, 35, ['A0'], f='1969.03.02', tag='lever', fx=['PRC opinion down, war support up'], was=['New'])
n('F3', 'No Deal with Bonn', 49.75, 2, 35, ['F1a|F1b'], f='1970.08.12', tag='choice', fx=['DDR opinion up, WGR opinion down'], was=['New'])
n('F4', 'Weapons for Hanoi', 51.5, 2, 35, ['F2'], tag='initiative', fx=['VIN opinion up'], was=['New'])
n('F5', 'Helsinki on Our Terms', 50.5, 3, 35, ['F3', 'F4'], f='1975.08.01', tag='lever', fx=['Stability up'], was=['New'])
n('F6', 'Poland: Let Jaruzelski Act', 51.75, 3, 35, ['F4'], f='1981.01.01', tag='lever', fx=['POL opinion up'], was=['New'])
n('W1', 'The October War Airlift', 54.25, 1, 35, ['A0'], f='1973.10.06', tag='lever', fx=['EGY opinion up, SYR opinion up'], was=['New'])
n('W2', 'Operation Carlota', 55.75, 1, 35, ['A0'], f='1975.11.11', tag='initiative', fx=['CUB opinion up, ANG opinion up'], was=['New'])
n('W3', 'Back Ethiopia', 54.5, 2, 35, ['W1', 'W2'], f='1977.07.13', tag='lever', fx=['ETH opinion up, SOM opinion down'], was=['New'])
n('W4', 'Arms for Nicaragua', 56, 2, 35, ['W2'], f='1979.07.19', tag='initiative', fx=['NIC opinion up'], was=['New'])
n('W5a', 'Intervene in Afghanistan', 54.75, 3, 35, ['W3'], ex=['W5b'], f='1979.12.12', tag='choice', hist=1, fx=['War support up, stability down'], was=['New'])
n('W5b', 'Advisers Only for Kabul', 55.75, 3, 35, ['W3', 'W4'], ex=['W5a'], f='1979.12.12', tag='choice', alt=1, fx=['AFG opinion up'], was=['New'])
START, END = '1966.4.1', '1981.4.30'
ORDER = auto_order(N, START, END)
META = meta('braun_tree_draft.html', 'Braun Tree Draft', 'Braun\'s Union, chapter 1 (1966 to 1981): indigenization, reform, decentralisation',
    'In the Beria line, if Beria restarted Korenizatsiya, the XXIII Congress can hand the Union to Andrei Braun, the Volga German who ran his nationalities policy, instead of the Quadrumvirate. The leaders plan gives him confrontation abroad and three goals: pursue indigenization, reform the economy, decentralize the USSR. Decentralisation is the meter. This draft is the first chapter, to the XXVI Congress; the second (1981 to 1991) is not drafted.',
    'A. Braun · April 1966 to 1981 · draft 1',
    [['Indigenization', 22.5], ['Economy', 29.5], ['Decentralisation', 37], ['Organs and army', 43], ['Abroad', 49]], 'I0', 'The XXVI Congress',
    [['Pursue Indigenization', 23, 27.25], ['Reform the Economy', 30, 34.5], ['Decentralize the Union', 37.5, 40.5], ['The Organs and the Army', 43.5, 46.5],
     ['Europe and Asia', 49.5, 51.75], ['The Third World', 54.25, 56]], [8, 9, 10, 11], 58, rows=9, foreign=[[49, 57]],
    panel='<h3>Decentralisation (proposed mechanic)</h3><small>SOV_bn_dec, 0 to 100, starts at 30</small><p>How much the republics and the enterprises decide for themselves. It drives the reform and the republics\' goodwill; above 70 the Union is closer to a commonwealth than a state, which chapter 2 would play out.</p>')
TABLES = dict(EV=[['1966.03.29', 'XXIII Congress: Beria retires', 'sov_quad.0, Braun option', 'Beria Union tree'], ['1977.10.07', 'Constitution', 'The 1977 Constitution', 'New'], ['1981.02.23', 'XXVI Congress', 'end of chapter 1', 'New']],
    MV=[['1981 to 1991', 'Braun chapter 2', 'not drafted']], DF=[['SOV_BER.2 (Quadrumvirate or Braun) was never fired', 'The Beria line stopped in 1966', 'sov_quad.0 at the XXIII Congress']],
    INB=[['Czechoslovakia', 'prague_spring events', 'Operation Danube']], FLG=[['SOV_bn_dec', 'decentralisation', 'chapter 2']])
