# Pyotr Masherov, the Zhukov line after the neo-Stalinist coup: Zhemchuzhina dies on 1 Apr 1970 (SOV_ZKH.2). To 1981.
# Leaders plan (Newtrees.drawio): Pyotr Masherov (1970-1981), FP Escalation; goals: reform the economy, rebuild Soviet culture.
# He inherits Zhemchuzhina's heavy-industry economy and Stalin's rehabilitated name. The real Masherov, the Belarusian partisan
# hero, died in a car crash on 4 Oct 1980; here the crash can be avoided (security detail) or not, and the plan ends his rule in 1981.
# Mechanic: reform (SOV_ms_ref, 0-100, starts 10): how far the economy has moved from the neo-Stalinist command model.
from kit import new, fyp, meta, auto_order, O
n, N = new()
fyp(n, [9, 10, 11])
n('EV0', 'Zhemchuzhina Dies: Masherov Elected', 33, 0, 0, tag='event', kind='event', fx=['SOV_ZKH.2 (1 Apr 1970): the Belarusian partisan hero takes the Secretariat', 'Reform starts at 10'], was=['SOV_ZKH.2 (leader only, no tree)'])
# ---------- REFORM THE ECONOMY ----------
n('R0', 'Reform the Economy', 25, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s first goal: the neo-Stalinist plan is too rigid. Reform +5, productivity up'], was=['Plan: Reform the Economy'])
n('R1', 'The Belarusian Model', 23, 2, 50, ['R0'], tag='lever', fx=['Minsk\'s tractor and electronics plants as the template: productivity up, Reform +5'], was=['New'])
n('R2', 'Consumer Goods Quotas', 24.5, 2, 35, ['R0'], tag='lever', fx=['Every heavy plant makes something for the shops: consumer goods up, Reform +5'], was=['New'])
n('R3', 'Fewer Ministries', 26, 2, 50, ['R0'], tag='lever', fx=['Planning speed up, Party irritated'], was=['New'])
n('R4', 'Peat and Potash', 27.25, 2, 35, ['R0'], tag='lever', fx=['Belarus\'s resources for fertiliser: food up'], was=['New'])
n('R5a', 'Bonus Funds for Factories', 23.25, 3, 50, ['R1', 'R2'], ex=['R5b'], tag='choice', hist=1, fx=['Productivity up, Reform +10'], was=['New'])
n('R5b', 'Stakhanovite Norms', 24.25, 3, 35, ['R1', 'R2'], ex=['R5a'], tag='choice', alt=1, fx=['The neo-Stalinist way: military production up, Reform -5'], was=['New'])
n('R6', 'Production Associations', 25.75, 3, 50, ['R3'], f='1973.04.02', tag='lever', fx=['Productivity up'], was=['New'])
n('R7', 'Land Reclamation in Polesie', 27.25, 3, 50, ['R3', 'R4'], tag='lever', fx=['The marshes drained: food up'], was=['New'])
n('R8', 'Oil from Samotlor', 24, 4, 50, ['R5a|R5b', 'R6'], tag='lever', fx=['Trade up'], was=['New'])
n('R9', 'Grain Imports', 26.25, 4, 35, ['R6', 'R7'], f='1975.10.20', tag='lever', fx=['Food up'], was=['New'])
n('R10', 'Brigade Contracts', 23.25, 5, 50, ['R8'], tag='lever', fx=['Productivity up, Reform +5'], was=['New'])
n('R11', 'The KamAZ Works', 25, 5, 50, ['R8', 'R9'], tag='lever', fx=['Military production up'], was=['New'])
n('R12', 'Housing before Steel', 26.75, 5, 50, ['R9'], tag='lever', fx=['People content, Reform +5'], was=['New'])
n('R13', 'The 1979 Planning Decree', 24.25, 6, 35, ['R10', 'R11'], f='1979.07.12', tag='lever', fx=['Planning speed up'], was=['New'])
n('R14', 'Review the Reform', 26, 6, 50, ['R11', 'R12'], tag='lever', fx=['Needs the trucks and the flats: stability up'], was=['New'])
# ---------- REBUILD SOVIET CULTURE ----------
n('C0', 'Rebuild Soviet Culture', 32, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal: after the Stalin cult, a culture people want. People content'], was=['Plan: Rebuild Soviet Culture'])
n('C1', 'The Partisan Memory', 30.5, 2, 35, ['C0'], tag='lever', fx=['Khatyn and the Brest Fortress as national memorials: stability up'], was=['New'])
n('C2a', 'Take Stalin\'s Portraits Down', 31.5, 2, 35, ['C0'], ex=['C2b'], tag='choice', alt=1, fx=['Zhemchuzhina\'s cult ended: people content, Party irritated'], was=['New'])
n('C2b', 'Stalin as a War Leader Only', 32.5, 2, 35, ['C0'], ex=['C2a'], tag='choice', hist=1, fx=['The cult quietly reduced: stability up'], was=['New'])
n('C3', 'Village Prose', 33.75, 2, 35, ['C0'], tag='lever', fx=['Bykov, Rasputin and Shukshin printed: people content'], was=['New'])
n('C4', 'Mosfilm\'s Golden Decade', 30.75, 3, 50, ['C1', 'C2a|C2b'], tag='lever', fx=['War films and comedies: stability up'], was=['New'])
n('C5', 'Rock Clubs under the Komsomol', 32.5, 3, 35, ['C2a|C2b', 'C3'], tag='choice', fx=['Bands allowed in Komsomol halls: people content, Party irritated'], was=['New'])
n('C6', 'The Taganka Theatre', 34, 3, 35, ['C3'], tag='lever', fx=['Lyubimov and Vysotsky left alone: people content'], was=['New'])
n('C7', 'The Moscow Olympics', 31.25, 4, 50, ['C4', 'C5'], f='1980.07.19', tag='lever', fx=['People content'], was=['New'])
n('C8', 'Belarusian Schools', 33.25, 4, 35, ['C5', 'C6'], tag='lever', fx=['Native-language schools: people content'], was=['New'])
n('C9', 'A Soviet Culture Reborn', 32.25, 5, 50, ['C7', 'C8'], tag='lever', fx=['Needs the Games and the schools: stability up'], was=['New'])
# ---------- THE PARTY ----------
n('P0', 'The Minsk Men', 38.5, 1, 35, ['EV0'], tag='unlock', fx=['Belarusian partisans in the Secretariat: Party content'], was=['New'])
n('P1', 'Retire the Neo-Stalinists', 37, 2, 50, ['P0'], tag='lever', fx=['Zhemchuzhina\'s circle pensioned: Party irritated, Reform +5'], was=['New'])
n('P2', 'The XXIV Congress', 38.5, 2, 50, ['P0'], f='1971.03.30', tag='lever', fx=['Stability up'], was=['New'])
n('P3', 'Kirill Mazurov to the Council', 40, 2, 35, ['P0'], tag='lever', fx=['A fellow Belarusian runs the government: productivity up'], was=['New'])
n('P4', 'The XXV Congress', 37.75, 3, 50, ['P1', 'P2'], f='1976.02.24', tag='lever', fx=['Stability up'], was=['New'])
n('P5', 'The 1977 Constitution', 39.5, 3, 50, ['P2', 'P3'], f='1977.10.07', tag='lever', fx=['Party content'], was=['New'])
n('P6a', 'A Security Detail on the Road', 37.75, 4, 35, ['P4'], ex=['P6b'], f='1980.09.01', tag='choice', alt=1, fx=['Masherov survives October 1980: the plan\'s 1981 congress decides the succession'], was=['New'])
n('P6b', 'The Minsk Highway', 38.75, 4, 35, ['P4'], ex=['P6a'], f='1980.09.01', tag='choice', hist=1, fx=['No escort: the crash of 4 Oct 1980 happens as it did'], was=['New'])
n('P7', 'The XXVI Congress', 39.5, 5, 50, ['P5', 'P6a|P6b'], f='1981.02.23', tag='lever', fx=['The succession (sov_masherov.20)'], was=['Plan: Masherov to 1981'])
# ---------- ESCALATION ----------
n('P8', 'Groom a Successor', 37.75, 5, 35, ['P6a|P6b'], tag='lever', fx=['A reformer or a heavy-industry man is readied for the Secretariat: Party content'], was=['New'])
n('M0', 'Escalation', 45, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s foreign line: war support up'], was=['Plan: FP Escalation'])
n('M1', 'The Missile Build-Up', 43.5, 2, 50, ['M0'], tag='lever', fx=['Military production up'], was=['New'])
n('M2', 'Gorshkov\'s Ocean Fleet', 45, 2, 50, ['M0'], tag='lever', fx=['Navy experience'], was=['New'])
n('M3', 'Divisions on the Chinese Border', 46.5, 2, 50, ['M0'], tag='lever', fx=['Army content'], was=['New'])
n('M4', 'The SS-20', 44.25, 3, 50, ['M1', 'M2'], f='1976.05.01', tag='lever', fx=['War support up'], was=['New'])
n('M5', 'Ogarkov\'s General Staff', 46, 3, 50, ['M2', 'M3'], f='1977.01.08', tag='lever', fx=['Army experience'], was=['New'])
n('F1', 'Weapons for Hanoi', 49, 1, 35, ['M0'], tag='initiative', fx=['VIN opinion up'], was=['New'])
n('F2', 'No Summit with Nixon', 50.5, 1, 35, ['M0'], f='1972.05.22', tag='choice', fx=['War support up'], was=['New'])
n('F3', 'The October War Airlift', 52, 1, 35, ['M0'], f='1973.10.06', tag='lever', fx=['EGY opinion up, SYR opinion up'], was=['New'])
n('F4', 'The Fall of Saigon', 49.25, 2, 35, ['F1', 'F2'], f='1975.04.30', tag='lever', fx=['VIN opinion up'], was=['New'])
n('F5', 'Helsinki on Our Terms', 50.75, 2, 35, ['F2'], f='1975.08.01', tag='lever', fx=['Stability up'], was=['New'])
n('F6', 'Operation Carlota', 52.25, 2, 35, ['F3'], f='1975.11.11', tag='initiative', fx=['CUB opinion up, ANG opinion up'], was=['New'])
n('F7', 'Back Ethiopia', 51.5, 3, 35, ['F5', 'F6'], f='1977.07.13', tag='lever', fx=['ETH opinion up'], was=['New'])
n('F8a', 'Intervene in Afghanistan', 49.75, 3, 35, ['F4', 'F5'], ex=['F8b'], f='1979.12.12', tag='choice', hist=1, fx=['War support up, stability down'], was=['New'])
n('F8b', 'Advisers Only for Kabul', 50.75, 4, 35, ['F7'], ex=['F8a'], f='1979.12.12', tag='choice', alt=1, fx=['AFG opinion up'], was=['New'])
n('F9', 'Arms for Nicaragua', 52.5, 4, 35, ['F7'], f='1979.07.19', tag='initiative', fx=['NIC opinion up'], was=['New'])
START, END = '1970.4.1', '1981.4.30'
ORDER = auto_order(N, START, END)
META = meta('masherov_tree_draft.html', 'Masherov Tree Draft', 'Masherov\'s Union, 1970 to 1981: reform the economy, rebuild Soviet culture',
    'In the Zhukov line the neo-Stalinist Zhemchuzhina dies in April 1970 and Pyotr Masherov, the Belarusian partisan hero, takes the Secretariat. The leaders plan gives him escalation abroad and two goals: reform the economy and rebuild Soviet culture. Reform is the meter: how far the economy has moved from the command model he inherited. The real Masherov died in a car crash in October 1980; here a security detail can save him. Either way the plan ends his rule at the 1981 Congress.',
    'P. M. Masherov · April 1970 to 1981 · draft 1',
    [['Economy', 22.5], ['Culture', 30], ['Party', 36.5], ['Escalation', 43]], 'R0', 'The XXVI Congress',
    [['Reform the Economy', 23, 27.25], ['Rebuild Soviet Culture', 30.5, 34], ['The Minsk Men', 37, 40], ['The Armed Forces', 43.5, 46.5], ['Abroad', 49, 52.5]],
    [9, 10, 11], 54, rows=8, foreign=[[49, 53]],
    panel='<h3>Reform (proposed mechanic)</h3><small>SOV_ms_ref, 0 to 100, starts at 10</small><p>How far the economy has moved from the neo-Stalinist command model. The 1981 Congress reads it: above 50, a reformer succeeds; below, the heavy-industry men keep the Secretariat.</p>')
TABLES = dict(EV=[['1970.04.01', 'Zhemchuzhina dies', 'SOV_ZKH.2', 'Zhemchuzhina tree'], ['1980.10.04', 'The Minsk highway crash', 'A Security Detail / The Minsk Highway', 'New'], ['1981.02.23', 'XXVI Congress', 'sov_masherov.20', 'New']],
    MV=[['1981 to 1991', 'Masherov\'s successor', 'not in the plan']], DF=[['SOV_ZKH.2 made Masherov leader with no tree', 'The Zhukov line stopped in 1970', 'Now loads this tree']],
    INB=[['Afghanistan', 'AFG events', 'Intervene in Afghanistan']], FLG=[['SOV_ms_ref', 'reform', 'read by sov_masherov.20']])
