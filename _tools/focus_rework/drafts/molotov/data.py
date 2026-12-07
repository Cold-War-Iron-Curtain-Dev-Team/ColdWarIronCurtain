# Vyacheslav Molotov, chapter 2: the XXIII Congress (SOV_xxiii_congress_of_the_cpsu, 1966) to March 1985. The Khrushchev line:
# Khrushchev -> Bulganin -> Molotov. The existing SOV_Molotov tree covers 1958-1966; this is its second chapter (SOV_Molotov_Second).
# Leaders plan (Newtrees.drawio): Molotov (1958-1985), FP Molotov Doctrine; goals: decide the economic direction, purge the Party.
# Then Lazar Kaganovich (1985-1991, detente, improve the Soviet image, pseudo-reforms) or Dmitry Shepilov (1985-1991, confrontation,
# spread communism). Mechanic: the existing CPSU strength (cpsu_strength_pp, cpsu_strength_stability) and the Molotov Presidium panel.
# The economic direction is decided once (three exclusive programmes); the foreign line at the end picks the heir.
from kit import new, fyp, meta, auto_order, O
n, N = new()
fyp(n, [8, 9, 10, 11])
n('EV0', 'The XXIII Congress', 33, 0, 0, tag='event', kind='event', fx=['SOV_Molotov: XXIII Congress of the CPSU (1966): the second chapter loads'], was=['SOV_Molotov: XXIII Congress'])
# ---------- DECIDE THE ECONOMIC DIRECTION ----------
n('E0', 'Decide the Economic Direction', 26.5, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s first goal: one programme for the next twenty years'], was=['Plan: Decide Economic Direction'])
n('E1a', 'The Stalin Programme', 24, 2, 50, ['E0'], ex=['E1b', 'E1c'], tag='choice', hist=1, fx=['Heavy industry and the great construction projects: military production up, CPSU strength up'], was=['SOV_Molotov: Resume Zhdanov and Stalin\'s Proposals'])
n('E1b', 'The Voznesensky Programme', 26.5, 2, 50, ['E0'], ex=['E1a', 'E1c'], tag='choice', alt=1, fx=['Planning by the law of value, as Voznesensky wanted: productivity up'], was=['New'])
n('E1c', 'The Agrarian Programme', 29, 2, 50, ['E0'], ex=['E1a', 'E1b'], tag='choice', alt=1, fx=['Collective farms first: food up, people content'], was=['New'])
n('S1', 'The Great Construction Projects', 23, 3, 50, ['E1a'], tag='lever', fx=['Canals and railways in the north: military production up'], was=['New'])
n('S2', 'People\'s Commissariats for Industry', 24.5, 3, 35, ['E1a'], tag='lever', fx=['Planning speed up, CPSU strength up'], was=['SOV_Molotov: Rename Ministries to People\'s Commissariats'])
n('V1', 'Prices by the Law of Value', 26, 3, 50, ['E1b'], tag='lever', fx=['Productivity up, Party irritated'], was=['New'])
n('V2', 'Gosplan\'s Mathematicians', 27.25, 3, 35, ['E1b'], tag='lever', fx=['Kantorovich\'s optimal planning: research up'], was=['New'])
n('A1', 'Kolkhoz Markets', 28.5, 3, 35, ['E1c'], tag='lever', fx=['Food up'], was=['New'])
n('A2', 'Machine-Tractor Stations Restored', 29.75, 3, 50, ['E1c'], tag='lever', fx=['Food up, CPSU strength up'], was=['New'])
n('E2', 'The Eighth Plan Revised', 24, 4, 50, ['S1|S2|V1|V2|A1|A2'], tag='lever', fx=['The programme written into the plan: planning speed up'], was=['New'])
n('E3', 'Oil from Samotlor', 26, 4, 50, ['S2|V2|A2'], tag='lever', fx=['Trade up'], was=['New'])
n('E4', 'Grain Reserves', 28, 4, 35, ['A1|S1|V1'], tag='lever', fx=['Food up'], was=['New'])
n('E5', 'The BAM', 24.25, 5, 50, ['E2', 'E3'], f='1974.04.29', tag='lever', fx=['Military production up'], was=['New'])
n('E6', 'Grain Imports', 26.5, 5, 35, ['E3', 'E4'], f='1975.10.20', tag='lever', fx=['Food up'], was=['New'])
n('E7', 'The Ninth and Tenth Plans', 28.5, 5, 50, ['E4'], tag='lever', fx=['Planning speed up'], was=['New'])
n('E8', 'The Urengoy Pipeline', 25, 6, 50, ['E5', 'E6'], tag='initiative', fx=['Gas for Europe: trade up, WGR opinion up'], was=['New'])
n('E9', 'The Food Programme', 27.5, 6, 50, ['E6', 'E7'], f='1982.05.24', tag='lever', fx=['Food up'], was=['New'])
n('E10', 'Review Twenty Years of Plans', 26.25, 7, 50, ['E8', 'E9'], tag='lever', fx=['Stability up'], was=['New'])
# ---------- PURGE THE PARTY ----------
n('P0', 'Purge the Party', 34.5, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal: the Party cleaned of careerists. CPSU strength up'], was=['Plan: Purge the Party'])
n('P1', 'A Party Card Exchange', 32.5, 2, 50, ['P0'], tag='lever', fx=['Every member re-examined, as in 1936: stability down, CPSU strength up'], was=['New'])
n('P2', 'Self-Criticism Sessions', 34, 2, 35, ['P0'], tag='lever', fx=['Party content'], was=['SOV_Molotov: Institutionalize Self-Criticism within the Party'])
n('P3', 'The Party Control Commission', 35.5, 2, 50, ['P0'], tag='lever', fx=['KGB efficiency up'], was=['SOV_Molotov: Empower the People\'s Control Commission'])
n('P4', 'Expel the Khrushchevites', 36.75, 2, 35, ['P0'], tag='lever', fx=['The last of Khrushchev\'s men: CPSU strength up, stability down'], was=['New'])
n('P5a', 'Public Trials', 32.75, 3, 50, ['P1', 'P2'], ex=['P5b'], tag='choice', alt=1, fx=['Stability down, CPSU strength up, people irritated'], was=['New'])
n('P5b', 'Quiet Expulsions', 33.75, 3, 35, ['P1', 'P2'], ex=['P5a'], tag='choice', hist=1, fx=['Stability up'], was=['New'])
n('P6', 'Ideological Courses for Officials', 35.25, 3, 35, ['P3'], tag='lever', fx=['Party content'], was=['SOV_Molotov: Mandatory Ideological Courses for All Officials'])
n('P7', 'The XXIV Congress', 36.5, 3, 50, ['P3', 'P4'], f='1971.03.30', tag='lever', fx=['Stability up'], was=['New'])
n('P8', 'Young Cadres', 33.25, 4, 50, ['P5a|P5b', 'P6'], tag='lever', fx=['Promote young and aspiring cadres: political power up'], was=['SOV_Molotov: Promote Young and Aspiring Cadres'])
n('P9', 'The XXV Congress', 35.75, 4, 50, ['P6', 'P7'], f='1976.02.24', tag='lever', fx=['Stability up'], was=['New'])
n('P10', 'The 1977 Constitution', 34.5, 5, 50, ['P8', 'P9'], f='1977.10.07', tag='lever', fx=['The Party\'s leading role: CPSU strength up'], was=['New'])
n('P11', 'Shepilov at Ideology', 33, 6, 35, ['P10'], tag='lever', fx=['The plan\'s confrontation heir: Party content'], was=['Plan: Dmitry Shepilov'])
n('P12', 'Kaganovich at the Council', 36, 6, 35, ['P10'], tag='lever', fx=['The plan\'s détente heir: productivity up'], was=['Plan: Lazar Kaganovich'])
n('P13', 'The XXVI Congress', 34.5, 7, 50, ['P11', 'P12'], f='1981.02.23', tag='lever', fx=['Stability up'], was=['New'])
n('P14', 'Molotov Retires', 34.5, 8, 35, ['P13'], f='1985.03.01', tag='lever', fx=['At ninety-four Molotov steps down: Kaganovich or Shepilov (sov_molotov2.20)'], was=['Plan: 1985 succession'])
# ---------- THE ORGANS AND THE ARMY ----------
n('K0', 'Order in the Organs', 41, 1, 35, ['EV0'], tag='unlock', fx=['KGB efficiency up'], was=['New'])
n('K1', 'The Fifth Directorate', 39.5, 2, 35, ['K0'], tag='lever', fx=['KGB efficiency up, people irritated'], was=['New'])
n('K2', 'The Missile Build-Up', 41, 2, 50, ['K0'], tag='lever', fx=['Military production up'], was=['New'])
n('K3', 'Gorshkov\'s Ocean Fleet', 42.5, 2, 50, ['K0'], tag='lever', fx=['Navy experience'], was=['New'])
n('K4', 'Sakharov to Gorky', 40, 3, 35, ['K1'], f='1980.01.22', tag='lever', fx=['CPSU strength up, people irritated'], was=['New'])
n('K5', 'The SS-20', 41.75, 3, 50, ['K2', 'K3'], f='1976.05.01', tag='lever', fx=['War support up'], was=['New'])
n('K6', 'Ogarkov\'s General Staff', 41, 4, 50, ['K4', 'K5'], tag='lever', fx=['Army experience'], was=['New'])
n('K7', 'Civil Defence', 42.75, 4, 35, ['K5'], tag='lever', fx=['War support up'], was=['New'])
# ---------- THE MOLOTOV DOCTRINE ABROAD ----------
n('F0', 'The Molotov Doctrine', 51, 0, 35, ['EV0'], tag='unlock', fx=['Peaceful coexistence denounced; the camp first'], was=['Plan: FP Molotov Doctrine'])
n('F1a', 'Operation Danube', 45.5, 1, 35, ['F0'], ex=['F1b'], f='1968.08.20', tag='choice', hist=1, fx=['CZE opinion down, CPSU strength up'], was=['SOV_Molotov: Deal with Eastern Bloc Revisionists'])
n('F1b', 'A Warning to Prague', 46.5, 1, 35, ['F0'], ex=['F1a'], f='1968.08.20', tag='choice', alt=1, fx=['CZE opinion up'], was=['New'])
n('F2', 'Damansky Island', 47.75, 1, 35, ['F0'], f='1969.03.02', tag='lever', fx=['PRC opinion down, war support up'], was=['New'])
n('F3', 'The Revived Komintern', 45.75, 2, 50, ['F1a|F1b'], tag='lever', fx=['A congress of the world\'s parties in Moscow: political power up'], was=['SOV_Molotov: Revive the Komintern'])
n('F4', 'Weapons for Hanoi', 47.5, 2, 35, ['F2'], tag='initiative', fx=['VIN opinion up'], was=['New'])
n('F5', 'The Fall of Saigon', 46.75, 3, 35, ['F3', 'F4'], f='1975.04.30', tag='lever', fx=['VIN opinion up'], was=['New'])
n('F6', 'Poland 1981', 45.5, 4, 35, ['F5'], f='1981.12.13', tag='choice', fx=['Jaruzelski acts: POL opinion up'], was=['SOV_Molotov: Intervene in Poland'])
n('W1', 'The Six-Day War', 50, 1, 35, ['F0'], f='1967.06.05', tag='lever', fx=['EGY opinion up, SYR opinion up'], was=['New'])
n('W2', 'Cuba\'s Industry', 51.5, 1, 35, ['F0'], tag='initiative', fx=['CUB opinion up'], was=['SOV_Molotov: Help Cuba Industrialize'])
n('W3', 'Allende\'s Chile', 53, 1, 35, ['F0'], f='1970.11.03', tag='initiative', fx=['CHL opinion up'], was=['New'])
n('W4', 'The October War Airlift', 50.25, 2, 35, ['W1'], f='1973.10.06', tag='lever', fx=['EGY opinion up'], was=['New'])
n('W5', 'Operation Carlota', 52, 2, 35, ['W2', 'W3'], f='1975.11.11', tag='initiative', fx=['CUB opinion up, ANG opinion up'], was=['New'])
n('W6', 'Back Ethiopia', 51, 3, 35, ['W4', 'W5'], f='1977.07.13', tag='lever', fx=['ETH opinion up'], was=['New'])
n('W7', 'Arms for Nicaragua', 52.75, 3, 35, ['W5'], f='1979.07.19', tag='initiative', fx=['NIC opinion up'], was=['New'])
n('W8a', 'Intervene in Afghanistan', 50.5, 4, 35, ['W6'], ex=['W8b'], f='1979.12.12', tag='choice', hist=1, fx=['War support up, stability down'], was=['New'])
n('W8b', 'Advisers Only for Kabul', 51.5, 4, 35, ['W6', 'W7'], ex=['W8a'], f='1979.12.12', tag='choice', alt=1, fx=['AFG opinion up'], was=['New'])
n('D1', 'SALT I', 55.5, 1, 35, ['F0'], f='1972.05.26', tag='choice', fx=['Signed with Nixon: USA opinion up'], was=['New'])
n('D2', 'Helsinki', 57, 1, 35, ['F0'], f='1975.08.01', tag='lever', fx=['Stability up'], was=['New'])
n('D3a', 'The Line Hardens', 55.5, 2, 35, ['D1', 'D2'], ex=['D3b'], tag='choice', hist=1, fx=['No more summits: war support up; Shepilov is the heir'], was=['Plan: Shepilov (confrontation)'])
n('D3b', 'A Softer Face', 56.5, 2, 35, ['D1', 'D2'], ex=['D3a'], tag='choice', alt=1, fx=['Improve the Soviet image: USA opinion up; Kaganovich is the heir'], was=['Plan: Kaganovich (detente)'])
n('D4', 'KAL 007', 56, 3, 35, ['D3a|D3b'], f='1983.09.01', tag='lever', fx=['War support up'], was=['New'])
n('F7', 'Back Hanoi against Beijing', 47.5, 4, 35, ['F5'], f='1979.02.17', tag='lever', fx=['VIN opinion up, PRC opinion down'], was=['New'])
n('D5', 'The Grain Embargo', 57, 3, 35, ['D2'], f='1980.01.04', tag='lever', fx=['Bought from Argentina instead: food up, USA opinion down'], was=['New'])
START, END = '1966.3.15', '1985.4.30'
ORDER = auto_order(N, START, END)
META = meta('molotov_tree_draft.html', 'Molotov Chapter 2 Draft', 'Molotov\'s Union, chapter 2 (1966 to 1985): the economic direction decided, the Party purged',
    'In the Khrushchev line, Molotov succeeds Bulganin in 1958; his tree (SOV_Molotov) runs to the XXIII Congress of 1966. This second chapter runs to his retirement in March 1985, at ninety-four. The leaders plan gives him the Molotov Doctrine abroad and two goals: decide the economic direction and purge the Party. The direction is one choice of three programmes; the purge feeds the existing CPSU strength. The foreign line at the end picks the heir: Shepilov (confrontation) or Kaganovich (détente).',
    'V. M. Molotov · March 1966 to March 1985 · draft 1',
    [['Economy', 22.5], ['Purge', 32], ['Organs and army', 39], ['Abroad', 45]], 'E0', 'Molotov Retires',
    [['Decide the Economic Direction', 23, 29.75], ['Purge the Party', 32.5, 36.75], ['Order in the Organs', 39.5, 42.75], ['The Bloc and Asia', 45.5, 47.75],
     ['The Third World', 50, 53], ['The Americans', 55.5, 57]], [8, 9, 10, 11], 59, rows=10, foreign=[[45, 58]],
    panel='<h3>CPSU strength and the heir (existing mechanic)</h3><small>cpsu_strength_pp and cpsu_strength_stability, from the SOV_Molotov tree</small><p>The purge raises the Party\'s strength (daily political power, stability). The foreign line chosen late in the period picks the 1985 heir: The Line Hardens makes Shepilov the heir, A Softer Face makes Kaganovich.</p>')
TABLES = dict(EV=[['1966.03.01', 'XXIII Congress', 'SOV_Molotov tree', 'loads chapter 2'], ['1985.03.01', 'Molotov retires', 'Molotov Retires', 'sov_molotov2.20']],
    MV=[['1985 to 1991', 'Kaganovich or Shepilov', 'not drafted']], DF=[['SOV_Molotov ran out in 1966', 'Nineteen empty years to 1985', 'This chapter']],
    INB=[['Czechoslovakia', 'prague_spring events', 'Operation Danube']], FLG=[['SOV_mo_heir_shepilov / _kaganovich', 'the heir', 'read by sov_molotov2.20']])
