# Konstantin Katushev, the Kaganovich line: the XXII Congress (SOV_KAG.10, second option, 1 Apr 1966) to the October 1980 plenum.
# Leaders plan (Newtrees.drawio): Konstantin Katushev (1966-1980), FP Confrontation; goals: purge Kaganovichism, reform
# economic policy. Then Mikhail Gorbachev (1980-1991): restore true Stalinism.
# Mechanic: the Kaganovichite network (SOV_kt_kag, 0-100, starts 60): the cyberneticians and Kaganovich appointees still in
# the ministries. Every purge lowers it; at the October 1980 plenum a low network hands Gorbachev a clean Party.
from kit import new, fyp, meta, auto_order, O
n, N = new()
fyp(n, [8, 9, 10])
n('EV0', 'Kaganovich Resigns: Katushev Elected', 30, 0, 0, tag='event', kind='event', fx=['SOV_KAG.10, second option (1 Apr 1966): the Congress turns on Kaganovich; Suslov\'s young protege from Gorky takes the Secretariat', 'The Kaganovichite network starts at 60'], was=['SOV_KAG.10 option b (made Gorbachev leader in 1966)'])
# ---------- PURGE KAGANOVICHISM ----------
n('P0', 'Suslov Was Right', 24.75, 1, 35, ['EV0'], tag='unlock', fx=['The Congress line: Kaganovichism was an experiment on the people. Kaganovichites -5, Party content'], was=['SOV_KAG.10: Comrade Suslov is right about Kaganovichism'])
n('P1a', 'An Honourable Pension', 23, 2, 35, ['P0'], ex=['P1b'], tag='choice', hist=1, fx=['Kaganovich retires to his dacha with his medals: stability up, Kaganovichites -5'], was=['New'])
n('P1b', 'Expose His Errors', 24, 2, 35, ['P0'], ex=['P1a'], tag='choice', alt=1, fx=['Pravda prints the case against him: Kaganovichites -15, stability down'], was=['New'])
n('P2', 'Audit the Cybernetics Institutes', 25.5, 2, 50, ['P0'], tag='lever', fx=['Who spent the money and on what: Kaganovichites -10'], was=['SOV_Kaganovich: the cybernetics branch, reversed'])
n('P3', 'The Komsomol Generation', 26.75, 2, 35, ['P0'], tag='lever', fx=['Katushev\'s own cohort of forty-year-old obkom secretaries: Party content'], was=['New'])
n('P4', 'Reshuffle the Ministries', 24, 3, 50, ['P1a|P1b', 'P2'], tag='lever', fx=['Needs Kaganovich gone and the audit: new ministers, Kaganovichites -10, planning speed up'], was=['New'])
n('P5a', 'Keep the Machines, Change the Men', 25.5, 3, 35, ['P2', 'P3'], ex=['P5b'], tag='choice', hist=1, fx=['The computer centres stay under new directors: research up, Kaganovichites -5'], was=['New'])
n('P5b', 'Close the Computer Centres', 26.5, 3, 35, ['P2', 'P3'], ex=['P5a'], tag='choice', alt=1, fx=['Kaganovich\'s networks switched off: Kaganovichites -15, people irritated'], was=['New'])
n('P6', 'The Party Control Commission', 23.5, 4, 50, ['P4'], tag='lever', fx=['Pelshe reviews every appointment since 1956: Kaganovichites -10, stability down'], was=['New'])
n('P7', 'Return the Expelled Delegates', 25, 4, 35, ['P4', 'P5a|P5b'], tag='lever', fx=['Those who booed Kaganovich at the Congress get their cards back: Party content'], was=['New'])
n('P8', 'The XXIII Congress', 24.25, 5, 50, ['P6', 'P7'], f='1971.03.30', tag='lever', fx=['Needs the Commission and the delegates: the Congress confirms Katushev, stability up'], was=['SOV_Kaganovich: XXIIIth CPSU Congress (1971)'])
n('P9', 'Katushev\'s Politburo', 26, 5, 35, ['P7'], tag='lever', fx=['Kulakov, Shcherbitsky and the young secretaries: political power up'], was=['New'])
n('P10', 'The Last Kaganovichites', 23.25, 6, 50, ['P8'], tag='lever', fx=['Glushkov and the planners who still defend the network: Kaganovichites -10'], was=['New'])
n('P11', 'The XXIV Congress', 25, 6, 50, ['P8', 'P9'], f='1976.02.24', tag='lever', fx=['Developed socialism declared: stability up'], was=['SOV_Brezhnev: XXV Congress'])
n('P12', 'A Successor from Stavropol', 26.75, 6, 35, ['P9'], f='1978.11.27', tag='lever', fx=['Mikhail Gorbachev, Kulakov\'s heir, made Secretary for Agriculture (real date): the plan\'s successor rises'], was=['Plan: Mikhail Gorbachev'])
n('P13', 'The 1977 Constitution', 23.5, 7, 50, ['P10', 'P11'], f='1977.10.07', tag='lever', fx=['Article 6: the Party leads society. Party content'], was=['SOV_Brezhnev: The New Soviet Constitution'])
n('P14', 'The October Plenum', 25.75, 7, 35, ['P11', 'P12'], f='1980.10.21', tag='lever', fx=['Katushev steps down; Gorbachev, the Stalinist, is elected. The fewer Kaganovichites remain, the stronger his start'], was=['Plan: Gorbachev (1980-1991)'])
# ---------- REFORM ECONOMIC POLICY ----------
n('R0', 'Reform Economic Policy', 31.5, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal: from cybernetic control to incentives. Productivity up'], was=['Plan: Reform Economic Policy'])
n('R1', 'Profit, Sales and Bonuses', 29.5, 2, 50, ['R0'], tag='lever', fx=['Enterprises judged by sales and profit (the 1965 indicators): productivity up'], was=['New'])
n('R2', 'Back to the Branch Ministries', 31, 2, 35, ['R0'], tag='lever', fx=['Kaganovich\'s regional network councils dissolved: planning speed up, Kaganovichites -5'], was=['New'])
n('R3', 'The Togliatti Deal with Fiat', 32.5, 2, 35, ['R0'], f='1966.08.15', tag='initiative', fx=['A car plant on the Volga (real): consumer goods up, ITA opinion up'], was=['New'])
n('R4', 'Wholesale Price Reform', 33.75, 2, 50, ['R0'], f='1967.07.01', tag='lever', fx=['Prices that cover costs (real, 1967): productivity up'], was=['New'])
n('R5a', 'The Shchekino Method', 29.75, 3, 50, ['R1', 'R2'], ex=['R5b'], tag='choice', hist=1, fx=['Fewer workers, same wage fund (real, 1967): productivity up, people irritated'], was=['New'])
n('R5b', 'Guaranteed Employment', 30.75, 3, 35, ['R1', 'R2'], ex=['R5a'], tag='choice', alt=1, fx=['No one is laid off: people content'], was=['New'])
n('R6', 'The State Quality Mark', 32.25, 3, 35, ['R3'], tag='lever', fx=['The pentagon mark on goods fit for export (real, 1967): consumer goods up'], was=['New'])
n('R7', 'Raise Kolkhoz Prices', 33.75, 3, 35, ['R4'], tag='lever', fx=['Farms paid more for grain and meat: food up'], was=['New'])
n('R8', 'Production Associations', 30.25, 4, 50, ['R5a|R5b', 'R6'], f='1973.04.02', tag='lever', fx=['Needs the labour choice and the quality mark: firms merged into associations (real decree): productivity up'], was=['New'])
n('R9', 'Oil from Samotlor', 32, 4, 50, ['R6', 'R7'], tag='lever', fx=['West Siberian oil for hard currency: trade up'], was=['SOV_Brezhnev: Increase Oil Production'])
n('R10', 'Gas for Pipes', 33.75, 4, 35, ['R7'], f='1970.02.01', tag='initiative', fx=['German pipes for Soviet gas (the real 1970 deal): WGR opinion up, trade up'], was=['New'])
n('R11', 'Brigade Contracts', 30.25, 5, 50, ['R8'], tag='lever', fx=['Work teams paid for results: productivity up, people content'], was=['New'])
n('R12', 'The KamAZ Truck Works', 31.75, 5, 50, ['R8', 'R9'], tag='lever', fx=['Needs the associations and oil money: the largest truck plant in the world'], was=['SOV_Brezhnev: Expand KamAZ Truck Production'])
n('R13', 'Grain Imports', 33.5, 5, 35, ['R9', 'R10'], f='1975.10.20', tag='lever', fx=['The 1975 harvest fails (real): bought with oil money, food up'], was=['SOV_Brezhnev: Increase Grain Imports'])
n('R14', 'The 1979 Planning Decree', 30.75, 6, 35, ['R11', 'R12'], f='1979.07.12', tag='lever', fx=['Real decree: planning speed up'], was=['SOV_Brezhnev: The 1979 Planning Decree'])
n('R15', 'Prepare the Food Programme', 32.75, 6, 50, ['R12', 'R13'], tag='lever', fx=['Agro-industrial complexes for the next decade: food up'], was=['SOV_Brezhnev: The Food Programme'])
# ---------- DEVELOPED SOCIALISM (society) ----------
n('S0', 'Developed Socialism', 37.5, 1, 35, ['EV0'], tag='unlock', fx=['Suslov\'s doctrine: the Party, not machines, leads society. Party content'], was=['New'])
n('S1', 'The Fiftieth Anniversary', 35.75, 2, 35, ['S0'], f='1967.11.07', tag='lever', fx=['Fifty years since October: stability up'], was=['New'])
n('S2', 'The Fifth Directorate', 37.25, 2, 50, ['S0'], tag='lever', fx=['A KGB directorate for ideology (real, 1967): KGB efficiency up'], was=['New'])
n('S3', 'Housing Estates', 38.75, 2, 50, ['S0'], tag='lever', fx=['Prefabricated blocks on every city edge: people content'], was=['New'])
n('S4a', 'Close Novy Mir', 35.5, 3, 35, ['S1', 'S2'], ex=['S4b'], tag='choice', hist=1, fx=['Tvardovsky removed (real, 1970): Party content, people irritated'], was=['New'])
n('S4b', 'Let Novy Mir Print', 36.5, 3, 35, ['S1', 'S2'], ex=['S4a'], tag='choice', alt=1, fx=['The thaw journal survives: people content, Party irritated'], was=['New'])
n('S5', 'The Lenin Centenary', 38, 3, 35, ['S2', 'S3'], f='1970.04.22', tag='lever', fx=['A hundred years of Lenin: stability up'], was=['New'])
n('S6a', 'Expel Solzhenitsyn', 35.75, 4, 35, ['S4a|S4b'], ex=['S6b'], f='1974.02.13', tag='choice', hist=1, fx=['Stripped of citizenship (real date): Party content'], was=['New'])
n('S6b', 'Leave Solzhenitsyn Alone', 36.75, 4, 35, ['S4a|S4b'], ex=['S6a'], f='1974.02.13', tag='choice', alt=1, fx=['People content, Party irritated'], was=['New'])
n('S7', 'Exit Visas and the Diploma Tax', 38.25, 4, 35, ['S5'], f='1972.08.03', tag='lever', fx=['Jews may emigrate if they repay their education (real): trade up, USA opinion down'], was=['New'])
n('S8', 'Shcherbitsky to Kyiv', 39.5, 4, 35, ['S5'], f='1972.05.25', tag='lever', fx=['Shelest replaced in Ukraine (real): stability up'], was=['New'])
n('S9', 'A New Historical Community', 37, 5, 50, ['S6a|S6b', 'S7'], tag='lever', fx=['Needs the writers and the emigration settled: the Soviet people, one nation. Stability up'], was=['New'])
n('S10', 'The Moscow Olympics', 38.75, 5, 50, ['S8', 'S7'], f='1980.07.19', tag='lever', fx=['Needs Ukraine quiet and the visas settled: people content'], was=['SOV_Brezhnev: Open the Moscow Olympics'])
# ---------- CONFRONTATION: THE ARMED FORCES ----------
n('M0', 'Strategic Parity', 43.25, 1, 35, ['EV0'], tag='unlock', fx=['Confrontation needs an equal arsenal: military production up'], was=['Plan: FP Confrontation'])
n('M1', 'Grechko\'s Army', 41.75, 2, 35, ['M0'], tag='lever', fx=['The new defence minister (real, 1967): army content'], was=['New'])
n('M2', 'Gorshkov\'s Ocean Fleet', 43.25, 2, 50, ['M0'], tag='lever', fx=['A navy for every ocean: navy experience'], was=['New'])
n('M3', 'The Missile Build-Up', 44.75, 2, 50, ['M0'], tag='lever', fx=['A thousand silos: military production up'], was=['New'])
n('M4', 'Exercise Dnepr', 41.75, 3, 35, ['M1'], f='1967.09.01', tag='lever', fx=['The largest manoeuvres since the war (real): army experience'], was=['New'])
n('M5', 'The Moscow ABM Ring', 43.75, 3, 50, ['M2', 'M3'], tag='lever', fx=['The A-35 around the capital: war support up'], was=['New'])
n('M6', 'Divisions to the Chinese Border', 42, 4, 50, ['M4', 'F2a|F2b'], tag='lever', fx=['After Damansky: army content'], was=['New'])
n('M7', 'The SS-20', 44, 4, 50, ['M5'], f='1976.05.01', tag='lever', fx=['Theatre missiles aimed at Europe: military production up'], was=['SOV_Andropov: Deploy Rockets in Eastern Europe'])
n('M8', 'Ustinov to Defence', 42.25, 5, 35, ['M6'], f='1976.04.29', tag='lever', fx=['The arms industry\'s man as minister (real date): military production up'], was=['New'])
n('M9', 'Military Superiority', 43.5, 5, 50, ['M6', 'M7'], tag='lever', fx=['Needs the border and the SS-20: war support up'], was=['New'])
# ---------- CONFRONTATION ABROAD ----------
n('F0', 'Confrontation', 52, 0, 35, ['EV0'], tag='unlock', fx=['The plan\'s foreign line: no détente with imperialism'], was=['Plan: FP Confrontation'])
n('F1', 'Weapons for Hanoi', 46.5, 1, 35, ['F0'], tag='initiative', fx=['SAMs and MiGs for North Vietnam: VIN opinion up'], was=['SOV_Brezhnev: Support Vietnam'])
n('F2a', 'Damansky: Answer with Rockets', 47.5, 2, 35, ['F1'], ex=['F2b'], f='1969.03.02', tag='choice', hist=1, fx=['Grad salvoes on the island (real): PRC opinion down, war support up'], was=['New'])
n('F2b', 'Damansky: Talks in Beijing', 48.5, 2, 35, ['F1'], ex=['F2a'], f='1969.03.02', tag='choice', alt=1, fx=['Kosygin flies to Beijing: PRC opinion up'], was=['New'])
n('F3', 'The Indo-Soviet Treaty', 46.5, 2, 35, ['F1'], f='1971.08.09', tag='initiative', fx=['Friendship and cooperation with India (real): RAJ opinion up'], was=['New'])
n('F4', 'The Fall of Saigon', 47.5, 3, 35, ['F2a|F2b', 'F3'], f='1975.04.30', tag='lever', fx=['Needs China settled and India signed: VIN opinion up, Cam Ranh opened'], was=['New'])
n('F5', 'Back Hanoi against Beijing', 48.75, 3, 35, ['F2a|F2b'], f='1979.02.17', tag='lever', fx=['The Sino-Vietnamese War (real): VIN opinion up, PRC opinion down'], was=['New'])
n('G1a', 'Operation Danube', 50.5, 1, 35, ['F0'], ex=['G1b'], f='1968.08.20', tag='choice', hist=1, fx=['Five armies enter Czechoslovakia (real): CZE opinion down, stability up'], was=['SOV_Brezhnev: Prague Spring events'], lk=[['Reads', 'prague_spring events']])
n('G1b', 'Let Dubcek Reform', 51.5, 1, 35, ['F0'], ex=['G1a'], f='1968.08.20', tag='choice', alt=1, fx=['Socialism with a human face tolerated: CZE opinion up, Party irritated'], was=['New'])
n('G2', 'The Katushev Doctrine', 50.5, 2, 35, ['G1a|G1b'], tag='lever', fx=['The bloc may not leave socialism: Party content'], was=['SOV_Brezhnev: the Brezhnev Doctrine'])
n('G3', 'Gierek for Poland', 51.75, 2, 35, ['G1a|G1b'], f='1970.12.20', tag='lever', fx=['After the Baltic riots (real): POL opinion up'], was=['New'])
n('G4a', 'Sign with Bonn', 50.5, 3, 35, ['G2', 'R10'], ex=['G4b'], f='1970.08.12', tag='choice', alt=1, fx=['The Moscow Treaty (real): WGR opinion up, trade up'], was=['New'])
n('G4b', 'No Treaty with Revanchists', 51.5, 3, 35, ['G2', 'R10'], ex=['G4a'], f='1970.08.12', tag='choice', hist=1, fx=['Confrontation: DDR opinion up, WGR opinion down'], was=['New'])
n('G5', 'Pressure on Bucharest', 52.75, 3, 35, ['G3'], tag='lever', fx=['Ceausescu\'s independent line punished: ROM opinion down, Party content'], was=['New'])
n('G6', 'Helsinki on Our Terms', 51.5, 4, 35, ['G4a|G4b', 'G5'], f='1975.08.01', tag='lever', fx=['Borders recognised, Basket Three ignored: stability up'], was=['SOV_Brezhnev: Basket Three Commitments'])
n('G7', 'The Quadripartite Agreement', 52.75, 4, 35, ['G4a|G4b'], f='1971.09.03', tag='initiative', fx=['West Berlin\'s status fixed by the four powers (real): DDR opinion up'], was=['New'])
n('W1', 'The Six-Day War', 54.25, 1, 35, ['F0'], f='1967.06.05', tag='lever', fx=['Rebuild the Egyptian and Syrian armies: EGY opinion up, SYR opinion up'], was=['New'])
n('W2', 'Allende\'s Chile', 55.75, 1, 35, ['F0'], f='1970.11.03', tag='initiative', fx=['Credits for Popular Unity: CHL opinion up'], was=['New'])
n('W3', 'The October War Airlift', 54, 2, 35, ['W1'], f='1973.10.06', tag='lever', fx=['Arms flown to Cairo and Damascus (real): EGY opinion up, war support up'], was=['New'])
n('W4', 'Operation Carlota', 55.5, 2, 35, ['W1', 'W2'], f='1975.11.11', tag='initiative', fx=['Needs the Middle East and Chile: Cuban troops to Angola on Soviet planes, CUB opinion up, ANG opinion up'], was=['New'])
n('W5', 'The Ogaden: Back Ethiopia', 54.25, 3, 35, ['W3', 'W4'], f='1977.07.13', tag='lever', fx=['Switch from Somalia to Mengistu (real): ETH opinion up, SOM opinion down'], was=['New'])
n('W6a', 'Intervene in Afghanistan', 55.25, 4, 35, ['W5'], ex=['W6b'], f='1979.12.12', tag='choice', hist=1, fx=['The Politburo decision (real): war support up, stability down'], was=['SOV_Brezhnev: The Afghan Question'], lk=[['Sets', 'AFGHANISTAN_SOV_WAR']])
n('W6b', 'Advisers Only for Kabul', 56.25, 4, 35, ['W5'], ex=['W6a'], f='1979.12.12', tag='choice', alt=1, fx=['AFG opinion up'], was=['New'])
n('W7', 'Arms for Nicaragua', 56.25, 3, 35, ['W4'], f='1979.07.19', tag='initiative', fx=['The Sandinistas take Managua (real): NIC opinion up'], was=['New'])
n('EVD', 'Gorbachev Elected', 25.75, 8, 0, ['P14'], tag='event', kind='event', fx=['sov_katushev.20: Mikhail Gorbachev, the Stalinist, General Secretary (1980-1991)'], was=['Plan: Gorbachev'])
START, END = '1966.4.1', '1980.11.30'
ORDER = auto_order(N, START, END)
META = meta('katushev_tree_draft.html', 'Katushev Tree Draft', 'Katushev\'s Union, 1966 to 1980: Kaganovichism purged, the economy reformed',
    'In the Kaganovich line the XXII Congress turns on Kaganovich in April 1966. Suslov\'s protege, Konstantin Katushev from Gorky, takes the Secretariat with two goals from the leaders plan: purge Kaganovichism and reform economic policy. His foreign line is confrontation. The Kaganovichite network (the cyberneticians and appointees still in the ministries) is the tree\'s meter: every purge lowers it, and at the October 1980 plenum Gorbachev, the young Stalinist, inherits whatever is left.',
    'K. F. Katushev · April 1966 to October 1980 · draft 1',
    [['Purge', 22.5], ['Economy', 29], ['Society', 35], ['Armed forces', 41.5], ['Abroad', 46]], 'P0', 'The October Plenum',
    [['Purge Kaganovichism', 23, 26.75], ['Reform Economic Policy', 29.5, 33.75], ['Developed Socialism', 35.5, 39.5], ['The Armed Forces', 41.75, 44.75],
     ['Asia', 46.5, 48.75], ['Europe and the Bloc', 50.5, 52.75], ['The Third World', 54, 56.25]], [8, 9, 10], 58, rows=9,
    foreign=[[46.5, 57]],
    panel='<h3>The Kaganovichite network (proposed mechanic)</h3><small>SOV_kt_kag, 0 to 100, starts at 60</small><p>The cyberneticians, planners and appointees Kaganovich put in the ministries. Purges lower it; the price is stability. At the October 1980 plenum Gorbachev is elected either way; under 20 he starts with the Party purged and loyal, over 40 he inherits a split apparatus.</p>')
TABLES = dict(
    EV=[['1966.04.01', 'XXII Congress: Kaganovich resigns', 'SOV_KAG.10 option b', 'Kaganovich tree'], ['1968.08.20', 'Prague', 'Operation Danube / Let Dubcek Reform', 'prague_spring'],
        ['1969.03.02', 'Damansky Island', 'Answer with Rockets / Talks', 'New'], ['1971.03.30', 'XXIII Congress', 'The XXIII Congress', 'New'],
        ['1975.08.01', 'Helsinki', 'Helsinki on Our Terms', 'New'], ['1979.12.12', 'Afghanistan', 'Intervene / Advisers Only', 'AFGHANISTAN_SOV_WAR'],
        ['1980.10.21', 'October plenum: Gorbachev', 'The October Plenum', 'sov_katushev.20']],
    MV=[['1980 to 1991', 'Gorbachev the Stalinist: restore true Stalinism', 'not drafted']],
    DF=[['SOV_KAG.10 option b made Gorbachev leader in 1966', 'No tree loaded; the plan has Katushev until 1980', 'Option b now elects Katushev and loads this tree']],
    INB=[['Czechoslovakia', 'prague_spring events', 'Operation Danube'], ['Afghanistan', 'AFG events', 'Intervene in Afghanistan']],
    FLG=[['SOV_kt_route', 'this tree', 'set by SOV_KAG.10 option b'], ['SOV_kt_kag', 'the network', 'read by sov_katushev.20']])
