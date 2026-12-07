# Pyotr Shelest, the Khrushchev line: Khrushchev dies on 11 Sep 1971 (soviet_leader_change.10, Shelest option). Chapter 1, 1971-1981.
# Leaders plan (Newtrees.drawio): Pyotr Shelest (1971-1991), FP Confrontation; goals: support nationalism, halt reforms.
# The real Shelest was the Ukrainian first secretary removed in 1972 for "economic localism" and his book "O Ukraine, Our Soviet Land".
# Here he wins and makes the republics partners. Mechanic: republican autonomy (SOV_ss_rep, 0-100, starts 30). Every concession to
# the republics raises it; above 70 the republics start asking for more than Moscow can give. Chapter 2 (1981-1991) is not drafted.
from kit import new, fyp, meta, auto_order, O
n, N = new()
fyp(n, [9, 10, 11])
n('EV0', 'Khrushchev Dies: Shelest Elected', 33, 0, 0, tag='event', kind='event', fx=['soviet_leader_change.10, Shelest option (11 Sep 1971): the Ukrainian first secretary takes the Secretariat', 'Republican autonomy starts at 30'], was=['soviet_leader_change.10 (Mikoyan only)'])
# ---------- SUPPORT NATIONALISM ----------
n('R0', 'O Ukraine, Our Soviet Land', 25, 1, 35, ['EV0'], tag='unlock', fx=['His book reprinted, not banned: the republics are nations. Autonomy +5, people content'], was=['Plan: Support Nationalism'])
n('R1', 'Ukrainian in the Schools', 23, 2, 35, ['R0'], tag='lever', fx=['Native-language schooling restored in every republic: Autonomy +10, people content'], was=['New'])
n('R2', 'Republican Ministries', 24.5, 2, 50, ['R0'], tag='lever', fx=['Light industry and food under the republics: Autonomy +10, productivity up'], was=['New'])
n('R3', 'Cadres from the Republics', 26, 2, 35, ['R0'], tag='lever', fx=['Local first secretaries, not Moscow men: Autonomy +5, Party irritated'], was=['New'])
n('R4', 'Kyiv Keeps Its Taxes', 27.25, 2, 50, ['R0'], tag='lever', fx=['A share of turnover tax stays in the republic: Autonomy +10'], was=['New'])
n('R5a', 'Release Chornovil and the Sixtiers', 23.25, 3, 35, ['R1', 'R2'], ex=['R5b'], tag='choice', alt=1, fx=['The 1972 arrests never happen: Autonomy +10, people content'], was=['New'])
n('R5b', 'Keep the Dissidents in Mordovia', 24.25, 3, 35, ['R1', 'R2'], ex=['R5a'], tag='choice', hist=1, fx=['Culture yes, separatism no: stability up'], was=['New'])
n('R6', 'The Baltic Republics', 25.75, 3, 50, ['R3'], tag='lever', fx=['Estonia, Latvia and Lithuania get the same deal: Autonomy +5, people content'], was=['New'])
n('R7', 'Georgia and Armenia', 27.25, 3, 35, ['R3', 'R4'], f='1978.04.14', tag='choice', fx=['Tbilisi protests to keep Georgian as the state language (real): grant it. Autonomy +5'], was=['New'])
n('R8', 'Central Asian Cadres', 23.75, 4, 50, ['R5a|R5b', 'R6'], tag='lever', fx=['Rashidov and Kunaev made partners: Autonomy +5, stability up'], was=['New'])
n('R9', 'The Treaty of the Union Revised', 25.5, 4, 50, ['R6', 'R7'], tag='lever', fx=['Needs the Baltic deal and the Caucasus: the 1922 treaty rewritten, Autonomy +10'], was=['New'])
n('R10', 'Russia Gets Its Own Party', 27.25, 4, 35, ['R7'], tag='choice', fx=['A Russian Communist Party, so Russians do not feel left out: people content, Party irritated'], was=['New'])
n('R11', 'A Council of Republics', 24.5, 5, 50, ['R8', 'R9'], tag='lever', fx=['The republics\' leaders meet as equals twice a year: stability up'], was=['New'])
n('R12', 'Limits of Autonomy', 26.5, 5, 35, ['R9', 'R10'], tag='lever', fx=['The army, the KGB and foreign policy stay in Moscow: Autonomy -10, Party content'], was=['New'])
# ---------- HALT REFORMS ----------
n('H0', 'Halt Reforms', 31.75, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal: no more Khrushchev and Kosygin experiments. Party content'], was=['Plan: Halt Reforms'])
n('H1', 'End the Kosygin Reform', 30, 2, 35, ['H0'], tag='lever', fx=['Profit indicators dropped, tonnage back: planning speed up'], was=['New'])
n('H2', 'Stable Cadres', 31.5, 2, 35, ['H0'], tag='lever', fx=['No more reorganisations; officials keep their posts: stability up, Party content'], was=['New'])
n('H3', 'Fixed Prices Forever', 33, 2, 35, ['H0'], tag='lever', fx=['Bread, rent and transport frozen: people content'], was=['New'])
n('H4a', 'Coal and Steel First', 30.25, 3, 50, ['H1', 'H2'], ex=['H4b'], tag='choice', hist=1, fx=['Donbas and Kryvbas: military production up'], was=['New'])
n('H4b', 'Food First', 31.25, 3, 50, ['H1', 'H2'], ex=['H4a'], tag='choice', alt=1, fx=['Ukraine\'s farms before its mines: food up'], was=['New'])
n('H5', 'Oil from Samotlor', 32.75, 3, 50, ['H3'], tag='lever', fx=['West Siberian oil pays for everything: trade up'], was=['SOV_Brezhnev: Increase Oil Production'])
n('H6', 'Grain Imports', 30.5, 4, 35, ['H4a|H4b', 'H5'], f='1975.10.20', tag='lever', fx=['The 1975 harvest fails: food up'], was=['SOV_Brezhnev: Increase Grain Imports'])
n('H7', 'The BAM', 32.25, 4, 50, ['H5'], f='1974.04.29', tag='lever', fx=['The Baikal-Amur Mainline: military production up'], was=['SOV_Brezhnev: BAM Construction Project'])
n('H8', 'Republican Quotas in the Plan', 31.25, 5, 50, ['H6', 'H7'], tag='lever', fx=['Gosplan allots investment by republic: Autonomy +5, productivity up'], was=['New'])
n('H9', 'The Food Programme', 33, 5, 50, ['H7'], f='1980.05.01', tag='lever', fx=['Agro-industrial plan: food up'], was=['SOV_Brezhnev: The Food Programme'])
# ---------- THE PARTY ----------
n('P0', 'The Ukrainian Clan', 38, 1, 35, ['EV0'], tag='unlock', fx=['Kyiv men in Moscow: Party content'], was=['New'])
n('P1', 'Retire Brezhnev', 36.5, 2, 35, ['P0'], tag='lever', fx=['His rival pensioned off: political power up'], was=['New'])
n('P2', 'Shcherbitsky Sent Back', 38, 2, 35, ['P0'], tag='lever', fx=['Brezhnev\'s man exiled to an embassy: Party content, Autonomy +5'], was=['Inverse of the real 1972 swap'])
n('P3', 'Suslov Kept', 39.5, 2, 35, ['P0'], tag='lever', fx=['The ideologist keeps the Party quiet: stability up'], was=['New'])
n('P4', 'The 1976 Party Congress', 36.75, 3, 50, ['P1', 'P2'], f='1976.02.24', tag='lever', fx=['The Tenth Plan: stability up'], was=['SOV_Brezhnev: XXV Congress'])
n('P5a', 'Andropov Stays at the KGB', 38.5, 3, 35, ['P3'], ex=['P5b'], tag='choice', alt=1, fx=['A centralist watching the republics: KGB efficiency up, Autonomy -5'], was=['New'])
n('P5b', 'Fedorchuk to the KGB', 39.5, 3, 35, ['P3'], ex=['P5a'], tag='choice', hist=1, fx=['A Ukrainian KGB man: Autonomy +5'], was=['New'])
n('P6', 'The 1977 Constitution', 37, 4, 50, ['P4', 'P5a|P5b'], f='1977.10.07', tag='lever', fx=['The republics\' right to secede kept on paper: Autonomy +5, stability up'], was=['SOV_Brezhnev: The New Soviet Constitution'])
n('P7', 'Against Corruption in the Republics', 38.75, 4, 50, ['P5a|P5b'], tag='lever', fx=['Uzbek cotton and Georgian shadow factories: stability up, Autonomy -5'], was=['New'])
n('P8', 'The 1981 Party Congress', 37.75, 5, 50, ['P6', 'P7'], f='1981.02.23', tag='lever', fx=['The Eleventh Plan; end of the first chapter. The autonomy reached decides the next decade'], was=['SOV_Brezhnev: XXVI Congress'])
n('P9', 'Ivashko and Kravchuk', 39.5, 5, 35, ['P7'], tag='lever', fx=['A new Ukrainian generation: Party content'], was=['New'])
# ---------- CONFRONTATION: THE ARMED FORCES ----------
n('M0', 'Confrontation', 43.5, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s foreign line: arms first. Military production up'], was=['Plan: FP Confrontation'])
n('M1', 'The SS-18', 42, 2, 50, ['M0'], tag='lever', fx=['Military production up'], was=['New'])
n('M2', 'The Kiev Carriers', 43.5, 2, 50, ['M0'], tag='lever', fx=['Built at Mykolaiv: navy experience'], was=['New'])
n('M3', 'Republican Divisions', 45, 2, 35, ['M0'], tag='choice', fx=['Conscripts serve near home: people content, Autonomy +5'], was=['New'])
n('M4', 'The SS-20', 42.5, 3, 50, ['M1', 'M2'], tag='lever', fx=['Theatre missiles in Europe: war support up'], was=['SOV_Andropov: Deploy Rockets in Eastern Europe'])
n('M5', 'Ogarkov\'s Reforms', 44.25, 3, 50, ['M2', 'M3'], f='1977.01.08', tag='lever', fx=['Army experience'], was=['SOV_Ogarkov tree'])
n('M6', 'Divisions on the Chinese Border', 43.25, 4, 50, ['M4', 'M5'], tag='lever', fx=['Army content, PRC opinion down'], was=['New'])
# ---------- CONFRONTATION ABROAD ----------
n('F1', 'No Summit with Nixon', 47.25, 1, 35, ['M0'], f='1972.05.22', tag='choice', fx=['The bombing of Haiphong is answered: no SALT, war support up'], was=['SOV_Brezhnev: Negotiate SALT'])
n('F2', 'Weapons for Hanoi', 48.75, 1, 35, ['M0'], tag='initiative', fx=['VIN opinion up'], was=['SOV_Brezhnev: Support Vietnam'])
n('F3', 'Helsinki for the Borders', 47.25, 2, 35, ['F1'], f='1975.08.01', tag='lever', fx=['Sign for the borders only: stability up'], was=['SOV_Brezhnev: Basket Three Commitments'])
n('F4', 'The Fall of Saigon', 48.75, 2, 35, ['F2'], f='1975.04.30', tag='lever', fx=['VIN opinion up'], was=['New'])
n('F5', 'Cam Ranh Bay', 47.75, 3, 35, ['F3', 'F4'], f='1979.03.01', tag='lever', fx=['A Pacific base in Vietnam: navy experience'], was=['New'])
n('W1', 'The October War Airlift', 51.5, 1, 35, ['M0'], f='1973.10.06', tag='lever', fx=['EGY opinion up, SYR opinion up'], was=['New'])
n('W2', 'Operation Carlota', 53, 1, 35, ['M0'], f='1975.11.11', tag='initiative', fx=['CUB opinion up, ANG opinion up'], was=['New'])
n('W3', 'Back Ethiopia', 51.75, 2, 35, ['W1', 'W2'], f='1977.07.13', tag='lever', fx=['ETH opinion up, SOM opinion down'], was=['New'])
n('W4', 'Arms for Nicaragua', 53.25, 2, 35, ['W2'], f='1979.07.19', tag='initiative', fx=['NIC opinion up'], was=['New'])
n('W5a', 'Intervene in Afghanistan', 52, 3, 35, ['W3'], ex=['W5b'], f='1979.12.12', tag='choice', hist=1, fx=['War support up, stability down'], was=['SOV_Brezhnev: The Afghan Question'])
n('W5b', 'Advisers Only for Kabul', 53, 3, 35, ['W3', 'W4'], ex=['W5a'], f='1979.12.12', tag='choice', alt=1, fx=['AFG opinion up'], was=['New'])
n('B1', 'Romania Disciplined', 56, 1, 35, ['M0'], tag='lever', fx=['ROM opinion down, Party content'], was=['New'])
n('B2', 'Gierek\'s Credits', 57.5, 1, 35, ['M0'], tag='lever', fx=['POL opinion up'], was=['New'])
n('B3', 'Comecon Integration', 56.25, 2, 50, ['B1', 'B2'], tag='lever', fx=['Trade up'], was=['New'])
n('B4a', 'Poland: Let Jaruzelski Act', 57.25, 3, 35, ['B2'], ex=['B4b'], f='1981.12.13', tag='choice', hist=1, fx=['POL opinion up'], was=['SOV_Brezhnev: Answer the Polish Crisis'])
n('B4b', 'Poland: Soviet Troops', 58.25, 3, 35, ['B2'], ex=['B4a'], f='1981.12.13', tag='choice', alt=1, fx=['POL opinion down, war support up'], was=['New'])
n('B5', 'A Bloc of Nations', 56.5, 4, 35, ['B3', 'B4a|B4b'], tag='lever', fx=['Allies treated like the republics: stability up'], was=['New'])
n('M7', 'Yuzhmash Works', 44.75, 4, 50, ['M5'], tag='lever', fx=['The Dnipropetrovsk missile plant expanded: military production up, Autonomy +5'], was=['New'])
n('F6', 'Back Hanoi against Beijing', 49.25, 3, 35, ['F4'], f='1979.02.17', tag='lever', fx=['The Sino-Vietnamese War: VIN opinion up, PRC opinion down'], was=['New'])
n('B6', 'After Tito', 57.5, 2, 35, ['B2'], tag='initiative', fx=['Tito is dying: court the coming collective presidency: YUG opinion up'], was=['New'])
n('B7', 'Ceausescu Isolated', 57.75, 4, 35, ['B4a|B4b', 'B6'], tag='lever', fx=['ROM opinion down, stability up'], was=['New'])
START, END = '1971.9.11', '1982.3.31'
ORDER = auto_order(N, START, END)
META = meta('shelest_tree_draft.html', 'Shelest Tree Draft', 'Shelest\'s Union, chapter 1 (1971 to 1981): the republics as partners',
    'In the Khrushchev line, Khrushchev dies in September 1971 and the Ukrainian first secretary Pyotr Shelest takes the Secretariat. The leaders plan gives him confrontation abroad and two goals at home: support nationalism and halt reforms. The real Shelest fell in 1972 for defending Ukraine\'s economy and language; here he governs with that programme. Republican autonomy is the meter. This draft is the first chapter, to the 1981 Congress; the second (1981 to 1991) is not drafted.',
    'P. Ye. Shelest · September 1971 to 1981 · draft 1',
    [['Republics', 22.5], ['Halt reforms', 29.5], ['Party', 36], ['Army', 41.5], ['Abroad', 47]], 'R0', 'The 1981 Congress',
    [['Support Nationalism', 23, 27.25], ['Halt Reforms', 30, 33], ['The Ukrainian Clan', 36.5, 39.5], ['The Armed Forces', 42, 45],
     ['Asia', 47.25, 49.25], ['The Third World', 51.5, 53.25], ['The Bloc', 56, 58.25]], [9, 10, 11], 60, rows=7,
    foreign=[[47, 59]],
    panel='<h3>Republican autonomy (proposed mechanic)</h3><small>SOV_ss_rep, 0 to 100, starts at 30</small><p>Every concession to the republics raises it; Limits of Autonomy and the anticorruption drive lower it. Above 70 the republics start asking for more than Moscow can give, which chapter 2 would play out.</p>')
TABLES = dict(
    EV=[['1971.09.11', 'Khrushchev dies', 'soviet_leader_change.10, Shelest option', 'IC_scripted_effects'], ['1975.08.01', 'Helsinki', 'Helsinki for the Borders', 'New'],
        ['1978.04.14', 'Tbilisi language protest', 'Georgia and Armenia', 'New'], ['1981.02.23', 'The 1981 Congress', 'The 1981 Party Congress', 'end of chapter 1']],
    MV=[['1981 to 1991', 'Shelest chapter 2', 'not drafted']],
    DF=[['soviet_leader_change.10 had only Mikoyan', 'Shelest was in the plan but not in game', 'Option added']],
    INB=[['Poland', 'Solidarity events', 'Let Jaruzelski Act']],
    FLG=[['SOV_ss_rep', 'autonomy', 'chapter 2']])
