# Nikolai Podgorny, the Brezhnev line: the XXIII Congress (SOV_BRZ_cl_c23, 29 Mar 1966) turns on Brezhnev (sov_podgorny.1).
# Leaders plan (Newtrees.drawio): Nikolai Podgorny (1966-1983), FP Escalation; goals: discipline workers, develop the peripheral
# SSRs, reform the constitution. Then Andrei Gromyko (1983-1989): Gromyko diplomacy.
# Mechanic: labour discipline (SOV_pg_disc, 0-100, starts 20). Discipline focuses raise it (productivity) and irritate the people;
# the peripheral republics branch spends it. The June 1983 handover to Gromyko reads it.
from kit import new, fyp, meta, auto_order, O
n, N = new()
fyp(n, [8, 9, 10, 11])
n('EV0', 'The XXIII Congress: Podgorny Elected', 34, 0, 0, tag='event', kind='event', fx=['sov_podgorny.1 after the Brezhnev tree\'s XXIII Congress (29 Mar 1966): the Kharkiv engineer and head of state takes the Secretariat', 'Labour discipline starts at 20'], was=['SOV_Brezhnev: XXIII Congress (no Podgorny path)'])
# ---------- DISCIPLINE THE WORKERS ----------
n('D0', 'Discipline the Workers', 25, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s first goal: the factory must work like a regiment. Discipline +5, productivity up'], was=['Plan: Discipline Workers'])
n('D1', 'Absenteeism Is Theft', 23, 2, 35, ['D0'], tag='lever', fx=['Lost days docked from bonuses: Discipline +10, people irritated'], was=['SOV_Andropov: Labour Discipline Campaign'])
n('D2', 'Sobering-Up Stations', 24.5, 2, 35, ['D0'], tag='lever', fx=['Drunks at work fined and reported: Discipline +5, manpower up'], was=['New'])
n('D3', 'Socialist Emulation', 26, 2, 35, ['D0'], tag='lever', fx=['Brigades compete for the red banner: productivity up'], was=['New'])
n('D4', 'Labour Books', 27.25, 2, 35, ['D0'], tag='lever', fx=['Job-hoppers lose their seniority: Discipline +5'], was=['New'])
n('D5a', 'The Shchekino Method', 23.25, 3, 50, ['D1', 'D2'], ex=['D5b'], tag='choice', hist=1, fx=['Fewer workers, same wage fund: productivity up, people irritated'], was=['New'])
n('D5b', 'Guaranteed Employment', 24.25, 3, 35, ['D1', 'D2'], ex=['D5a'], tag='choice', alt=1, fx=['Discipline -5, people content'], was=['New'])
n('D6', 'Comrades\' Courts', 25.75, 3, 35, ['D3'], tag='lever', fx=['Workers judge workers: Discipline +5, stability up'], was=['New'])
n('D7', 'Night Shifts for the Plan', 27.25, 3, 50, ['D3', 'D4'], tag='lever', fx=['Military production up, people irritated'], was=['New'])
n('D8', 'Brigade Contracts', 24, 4, 50, ['D5a|D5b', 'D6'], tag='lever', fx=['Teams paid for results: productivity up'], was=['New'])
n('D9', 'The Quality Mark', 26.25, 4, 35, ['D6', 'D7'], tag='lever', fx=['Consumer goods up'], was=['New'])
n('D10', 'The 1979 Planning Decree', 23.75, 5, 35, ['D8'], f='1979.07.12', tag='lever', fx=['Planning speed up'], was=['SOV_Brezhnev: The 1979 Planning Decree'])
n('D11', 'A Disciplined Country', 25.5, 5, 50, ['D8', 'D9'], tag='lever', fx=['Needs the contracts and the quality mark: Discipline +10, stability up'], was=['New'])
n('D12', 'Easing the Reins', 27, 5, 35, ['D9'], tag='lever', fx=['Holidays restored: Discipline -10, people content'], was=['New'])
# ---------- DEVELOP THE PERIPHERAL SSRs ----------
n('S0', 'Develop the Peripheral Republics', 32.5, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal: factories for Central Asia, the Caucasus and the Baltic, not only Russia'], was=['Plan: Develop Peripheral SSRs'])
n('S1', 'The Nurek Dam', 30.5, 2, 50, ['S0'], tag='lever', fx=['Tajikistan\'s great dam (real, 1972): Discipline -5, productivity up'], was=['New'])
n('S2', 'Rebuild Tashkent', 32, 2, 35, ['S0'], f='1966.04.26', tag='lever', fx=['After the earthquake (real date): people content'], was=['New'])
n('S3', 'Kazakh Oil and Grain', 33.5, 2, 50, ['S0'], tag='lever', fx=['Mangyshlak oil and Virgin Lands grain: food up'], was=['New'])
n('S4', 'Baltic Light Industry', 35, 2, 35, ['S0'], tag='lever', fx=['Radios and textiles from Riga and Tallinn: consumer goods up'], was=['New'])
n('S5a', 'Cotton for Uzbekistan', 30.75, 3, 50, ['S1', 'S2'], ex=['S5b'], tag='choice', hist=1, fx=['The cotton plan doubled: trade up, people irritated'], was=['New'])
n('S5b', 'Factories for Uzbekistan', 31.75, 3, 50, ['S1', 'S2'], ex=['S5a'], tag='choice', alt=1, fx=['Industry instead of monoculture: Discipline -5, productivity up'], was=['New'])
n('S6', 'The Kama and the Volga', 33.25, 3, 50, ['S3'], tag='lever', fx=['Tatarstan\'s KamAZ and Bashkir oil: military production up'], was=['SOV_Brezhnev: Expand KamAZ Truck Production'])
n('S7', 'Armenian Electronics', 34.75, 3, 35, ['S3', 'S4'], tag='lever', fx=['Computer plants in Yerevan: research up'], was=['New'])
n('S8', 'The BAM', 31.25, 4, 50, ['S5a|S5b', 'S6'], f='1974.04.29', tag='lever', fx=['The railway to the Pacific: military production up'], was=['SOV_Brezhnev: BAM Construction Project'])
n('S9', 'Universities in Every Capital', 33.5, 4, 35, ['S6', 'S7'], tag='lever', fx=['Research up, people content'], was=['New'])
n('S10', 'The Toktogul Dam', 35, 4, 50, ['S7'], tag='lever', fx=['Kyrgyzstan\'s power for Central Asia: productivity up'], was=['New'])
n('S11', 'Equalise the Republics', 32.5, 5, 50, ['S8', 'S9'], tag='lever', fx=['Needs the railway and the universities: investment per head equal everywhere, stability up'], was=['New'])
n('S12', 'Peripheral Cadres', 34.25, 5, 35, ['S9', 'S10'], tag='lever', fx=['Kunaev and Aliyev in the Politburo: Party content'], was=['New'])
# ---------- REFORM THE CONSTITUTION ----------
n('C0', 'Reform the Constitution', 40, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s third goal: the head of state who became General Secretary keeps both posts. Political power up'], was=['Plan: Reform the Constitution'])
n('C1', 'The Constitutional Commission', 38.5, 2, 50, ['C0'], tag='lever', fx=['Stability up'], was=['New'])
n('C2', 'Fifty Years of October', 40, 2, 35, ['C0'], f='1967.11.07', tag='lever', fx=['Stability up'], was=['New'])
n('C3', 'Purge Brezhnev\'s Clan', 41.5, 2, 50, ['C0'], tag='lever', fx=['The Dnepropetrovsk men retired: Party irritated, political power up'], was=['New'])
n('C4', 'The Lenin Centenary', 38.75, 3, 35, ['C1', 'C2'], f='1970.04.22', tag='lever', fx=['Stability up'], was=['New'])
n('C5', 'The XXIV Congress', 40.5, 3, 50, ['C2', 'C3'], f='1971.03.30', tag='lever', fx=['The Ninth Plan: Party content'], was=['New'])
n('C6a', 'A Strong Presidency', 38.5, 4, 35, ['C4', 'C5'], ex=['C6b'], tag='choice', hist=1, fx=['Head of state and party in one man: political power up'], was=['New'])
n('C6b', 'A Separate Head of State', 39.5, 4, 35, ['C4', 'C5'], ex=['C6a'], tag='choice', alt=1, fx=['Kosygin to the Presidium: stability up'], was=['New'])
n('C7', 'The XXV Congress', 41.25, 4, 50, ['C5'], f='1976.02.24', tag='lever', fx=['The Tenth Plan: stability up'], was=['SOV_Brezhnev: XXV Congress'])
n('C8', 'The 1977 Constitution', 39.5, 5, 50, ['C6a|C6b', 'C7'], f='1977.10.07', tag='lever', fx=['Needs the presidency settled and the Congress: adopted, stability up, Party content'], was=['SOV_Brezhnev: The New Soviet Constitution'])
n('C9', 'Sakharov to Gorky', 41.25, 5, 35, ['C7'], f='1980.01.22', tag='lever', fx=['Dissent silenced: Party content, people irritated'], was=['SOV_Brezhnev: Crackdown on Intellectual Dissent'])
n('C10', 'The XXVI Congress', 39.25, 6, 50, ['C8'], f='1981.02.23', tag='lever', fx=['The Eleventh Plan: stability up'], was=['SOV_Brezhnev: XXVI Congress'])
n('C11', 'Gromyko Groomed', 41, 6, 35, ['C8', 'C9'], tag='lever', fx=['The foreign minister made First Deputy Premier: the plan\'s successor rises'], was=['Plan: Andrei Gromyko'])
n('C12', 'Podgorny Retires', 40, 7, 35, ['C10', 'C11'], f='1983.06.16', tag='lever', fx=['Eighty years old: Gromyko takes over (sov_podgorny.20)'], was=['Plan: Gromyko (1983-1989)'])
# ---------- ESCALATION: THE ARMED FORCES ----------
n('M0', 'Escalation', 46.25, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s foreign line: answer every Western move. War support up'], was=['Plan: FP Escalation'])
n('M1', 'Grechko\'s Army', 44.75, 2, 35, ['M0'], tag='lever', fx=['Army content'], was=['New'])
n('M2', 'The Missile Build-Up', 46.25, 2, 50, ['M0'], tag='lever', fx=['Military production up'], was=['New'])
n('M3', 'Gorshkov\'s Ocean Fleet', 47.75, 2, 50, ['M0'], tag='lever', fx=['Navy experience'], was=['New'])
n('M4', 'Exercise Dnepr', 45, 3, 35, ['M1'], f='1967.09.01', tag='lever', fx=['Army experience'], was=['New'])
n('M5', 'The SS-18 and SS-20', 46.75, 3, 50, ['M1', 'M2'], tag='lever', fx=['War support up, military production up'], was=['New'])
n('M6', 'The Kiev Carriers', 48, 3, 50, ['M3'], tag='lever', fx=['Navy experience'], was=['New'])
n('M7', 'Divisions on the Chinese Border', 45.5, 4, 50, ['M4', 'M5'], tag='lever', fx=['Army content, PRC opinion down'], was=['New'])
n('M8', 'Military Superiority', 47.5, 4, 50, ['M5', 'M6'], tag='lever', fx=['War support up'], was=['New'])
# ---------- ESCALATION ABROAD ----------
n('F1a', 'Operation Danube', 51, 1, 35, ['M0'], ex=['F1b'], f='1968.08.20', tag='choice', hist=1, fx=['Czechoslovakia occupied: CZE opinion down, stability up'], was=['SOV_Brezhnev: Prague Spring'], lk=[['Reads', 'prague_spring events']])
n('F1b', 'Let Dubcek Reform', 52, 1, 35, ['M0'], ex=['F1a'], f='1968.08.20', tag='choice', alt=1, fx=['CZE opinion up, Party irritated'], was=['New'])
n('F2', 'Damansky Island', 53.25, 1, 35, ['M0'], f='1969.03.02', tag='lever', fx=['Answer with rockets: PRC opinion down, war support up'], was=['New'])
n('F3', 'No Treaty with Bonn', 51.25, 2, 35, ['F1a|F1b'], f='1970.08.12', tag='choice', fx=['Escalation: DDR opinion up, WGR opinion down'], was=['New'])
n('F4', 'Weapons for Hanoi', 53, 2, 35, ['F2'], tag='initiative', fx=['VIN opinion up'], was=['SOV_Brezhnev: Support Vietnam'])
n('F5', 'Helsinki on Our Terms', 51.5, 3, 35, ['F3', 'F4'], f='1975.08.01', tag='lever', fx=['Stability up'], was=['SOV_Brezhnev: Basket Three Commitments'])
n('F6', 'The Fall of Saigon', 53, 3, 35, ['F4'], f='1975.04.30', tag='lever', fx=['VIN opinion up'], was=['New'])
n('F7a', 'Poland: Soviet Troops', 51, 4, 35, ['F5'], ex=['F7b'], f='1981.12.13', tag='choice', alt=1, fx=['POL opinion down, war support up'], was=['New'])
n('F7b', 'Poland: Let Jaruzelski Act', 52, 4, 35, ['F5'], ex=['F7a'], f='1981.12.13', tag='choice', hist=1, fx=['POL opinion up'], was=['SOV_Brezhnev: Answer the Polish Crisis'])
n('F8', 'KAL 007', 53.25, 4, 35, ['F6'], f='1983.09.01', tag='lever', fx=['The airliner shot down; deny nothing: war support up, USA opinion down'], was=['New'])
n('W1', 'The Six-Day War', 56.25, 1, 35, ['M0'], f='1967.06.05', tag='lever', fx=['EGY opinion up, SYR opinion up'], was=['New'])
n('W2', 'Allende\'s Chile', 57.75, 1, 35, ['M0'], f='1970.11.03', tag='initiative', fx=['CHL opinion up'], was=['New'])
n('W3', 'The October War Airlift', 56, 2, 35, ['W1'], f='1973.10.06', tag='lever', fx=['EGY opinion up, war support up'], was=['New'])
n('W4', 'Operation Carlota', 57.5, 2, 35, ['W1', 'W2'], f='1975.11.11', tag='initiative', fx=['CUB opinion up, ANG opinion up'], was=['New'])
n('W5', 'Back Ethiopia', 56.25, 3, 35, ['W3', 'W4'], f='1977.07.13', tag='lever', fx=['ETH opinion up, SOM opinion down'], was=['New'])
n('W6', 'Arms for Nicaragua', 57.75, 3, 35, ['W4'], f='1979.07.19', tag='initiative', fx=['NIC opinion up'], was=['New'])
n('W7a', 'Intervene in Afghanistan', 56.5, 4, 35, ['W5'], ex=['W7b'], f='1979.12.12', tag='choice', hist=1, fx=['War support up, stability down'], was=['SOV_Brezhnev: The Afghan Question'])
n('W7b', 'Advisers Only for Kabul', 57.5, 4, 35, ['W5', 'W6'], ex=['W7a'], f='1979.12.12', tag='choice', alt=1, fx=['AFG opinion up'], was=['New'])
n('EVD', 'Gromyko Elected', 40, 8, 0, ['C12'], tag='event', kind='event', fx=['sov_podgorny.20: Andrei Gromyko (1983-1989)'], was=['Plan: Gromyko'])
START, END = '1966.4.1', '1983.8.31'
ORDER = auto_order(N, START, END)
META = meta('podgorny_tree_draft.html', 'Podgorny Tree Draft', 'Podgorny\'s Union, 1966 to 1983: discipline, the republics and a new constitution',
    'In the Brezhnev line the XXIII Congress of 1966 turns to Nikolai Podgorny, the Kharkiv engineer who was head of state. The leaders plan gives him escalation abroad and three goals: discipline the workers, develop the peripheral republics and reform the constitution. Labour discipline is the meter: it drives productivity and costs goodwill. In June 1983 he retires at eighty and Andrei Gromyko takes over.',
    'N. V. Podgorny · April 1966 to June 1983 · draft 1',
    [['Discipline', 22.5], ['Republics', 30], ['Constitution', 38], ['Army', 44.5], ['Abroad', 50.5]], 'D0', 'Podgorny Retires',
    [['Discipline the Workers', 23, 27.25], ['Develop the Peripheral Republics', 30.5, 35], ['Reform the Constitution', 38.5, 41.5],
     ['The Armed Forces', 44.75, 48], ['Europe and Asia', 51, 53.25], ['The Third World', 56, 57.75]], [8, 9, 10, 11], 59, rows=9,
    foreign=[[50.5, 58]],
    panel='<h3>Labour discipline (proposed mechanic)</h3><small>SOV_pg_disc, 0 to 100, starts at 20</small><p>Discipline focuses raise it and the factories produce more; the people resent it. Developing the republics spends it. The June 1983 handover to Gromyko reads it: above 60, Gromyko inherits a working economy.</p>')
TABLES = dict(
    EV=[['1966.03.29', 'XXIII Congress: Podgorny', 'sov_podgorny.1 (Brezhnev tree)', 'SOV_BRZ_cl_c23'], ['1968.08.20', 'Prague', 'Operation Danube', 'prague_spring'],
        ['1977.10.07', 'Constitution', 'The 1977 Constitution', 'New'], ['1983.06.16', 'Gromyko', 'Podgorny Retires', 'sov_podgorny.20']],
    MV=[['1983 to 1989', 'Gromyko: keep the status quo, prepare the next generation', 'not drafted']],
    DF=[['The Brezhnev tree had no Podgorny path', 'The plan has Podgorny 1966-1983', 'sov_podgorny.1 at the XXIII Congress']],
    INB=[['Czechoslovakia', 'prague_spring events', 'Operation Danube'], ['Poland', 'Solidarity events', 'Let Jaruzelski Act']],
    FLG=[['SOV_pg_disc', 'discipline', 'read by sov_podgorny.20']])
