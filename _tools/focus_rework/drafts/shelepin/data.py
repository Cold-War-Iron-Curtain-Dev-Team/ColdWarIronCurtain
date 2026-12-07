# Alexander Shelepin, 1971 to 1984: one tree for both routes in the leaders plan.
#  Khrushchev line: Khrushchev dies on 11 Sep 1971 (soviet_leader_change.10, new option). Shelepin 1971-1984, FP Unenthusiastic
#    Detente; goals: Dekhrushchevisation, a new constitution. Then Vladimir Semichastny (1984-1991).
#  Kaganovich line: the XXIII Congress, Mar 1971 (soviet_leader_change.9, option B). Shelepin 1971-1981, FP Escalation; goals:
#    expand self-management, reform the constitution. Then Nikolai Egorychev (1981-1991).
# The route branch and the opening of foreign policy are gated by SOV_sp_khr / SOV_sp_kag. Everything else is shared.
# Mechanic: the Komsomol network (SOV_sp_net, 0-100, starts 40): "Iron Shurik's" men from the Komsomol and the KGB. Both heirs
# (Semichastny, Egorychev) are his men; the succession event reads the network.
from kit import new, fyp, meta, auto_order, O
n, N = new()
fyp(n, [9, 10, 11])
n('EV0', 'Shelepin Takes the Secretariat', 33, 0, 0, tag='event', kind='event', fx=['Khrushchev line: soviet_leader_change.10, Shelepin option (11 Sep 1971). Kaganovich line: soviet_leader_change.9, option B (Mar 1971)', 'The Komsomol network starts at 40'], was=['soviet_leader_change.9 B (leader only, no tree)'])
# ---------- ROUTE: DEKHRUSHCHEVISATION (Khrushchev line) ----------
n('K0', 'Dekhrushchevisation', 23.75, 1, 35, ['EV0'], tag='unlock', fx=['Khrushchev line only. The plan\'s first goal: undo the hare-brained schemes. Party content'], was=['Plan: Dekhrushchevisation'])
n('K1', 'Reunite the Party Committees', 22.5, 2, 35, ['K0'], tag='lever', fx=['The 1962 split into industrial and agricultural obkoms ended for good: Party content, Network +5'], was=['New'])
n('K2', 'Rename Khrushchev\'s Towns', 24, 2, 35, ['K0'], tag='lever', fx=['Monuments and names quietly removed: stability up'], was=['New'])
n('K3', 'Close the Sovnarkhozy Archives', 25.25, 2, 35, ['K0'], tag='lever', fx=['The regional economic councils written out of history: planning speed up'], was=['New'])
n('K4a', 'A Quiet Funeral', 22.75, 3, 35, ['K1', 'K2'], ex=['K4b'], tag='choice', hist=1, fx=['Novodevichy, not the Kremlin wall (real): Party content'], was=['New'])
n('K4b', 'Indict the Virgin Lands', 23.75, 3, 35, ['K1', 'K2'], ex=['K4a'], tag='choice', alt=1, fx=['A Central Committee report on Khrushchev\'s errors: Network +10, stability down'], was=['New'])
n('K5', 'Retire Mikoyan\'s Reformers', 25, 3, 50, ['K3'], tag='lever', fx=['The Khrushchev men who wanted markets: Network +5'], was=['New'])
n('K6', 'Stalin\'s Bust on the Wall', 23.25, 4, 35, ['K4a|K4b', 'K5'], tag='lever', fx=['A bust over his grave, as in 1970: Party content, people irritated'], was=['New'])
n('K7', 'Order Instead of Experiments', 24.75, 4, 50, ['K5'], tag='lever', fx=['The cadres stay where they are: stability up'], was=['New'])
# ---------- ROUTE: SELF-MANAGEMENT (Kaganovich line) ----------
n('Y0', 'Expand Self-Management', 28.75, 1, 35, ['EV0'], tag='unlock', fx=['Kaganovich line only. The plan\'s first goal: the Komsomol\'s own reform, councils in every enterprise. People content'], was=['Plan: Expand Self-Management'])
n('Y1', 'Labour Collective Councils', 27.5, 2, 50, ['Y0'], tag='lever', fx=['Elected councils beside the director: productivity up, Network +5'], was=['New'])
n('Y2', 'Elected Foremen', 29, 2, 35, ['Y0'], tag='lever', fx=['Brigades choose their own leaders: people content'], was=['New'])
n('Y3', 'Learn from Belgrade', 30.25, 2, 35, ['Y0'], tag='initiative', fx=['Study Yugoslav workers\' councils: YUG opinion up'], was=['New'])
n('Y4a', 'Councils Hire the Directors', 27.75, 3, 50, ['Y1', 'Y2'], ex=['Y4b'], tag='choice', alt=1, fx=['Party irritated, productivity up'], was=['New'])
n('Y4b', 'Councils Advise the Directors', 28.75, 3, 35, ['Y1', 'Y2'], ex=['Y4a'], tag='choice', hist=1, fx=['The Party keeps the last word: Party content'], was=['New'])
n('Y5', 'Self-Managing Kolkhozes', 30, 3, 50, ['Y3'], tag='lever', fx=['Farm assemblies plan their own sowing: food up'], was=['New'])
n('Y6', 'The Councils\' Congress', 28.25, 4, 50, ['Y4a|Y4b', 'Y5'], tag='lever', fx=['A national congress of labour collectives: Network +10, people content'], was=['New'])
n('Y7', 'Kaganovich\'s Networks for the Councils', 29.75, 4, 35, ['Y5'], tag='lever', fx=['The cybernetic network serves the councils: computerization up'], was=['New'])
# ---------- THE NEW CONSTITUTION (shared) ----------
n('C0', 'A New Constitution', 34.25, 1, 35, ['EV0'], tag='unlock', fx=['Both routes: the 1936 constitution replaced. Stability up'], was=['Plan: Establish a New Constitution / Reform the Constitution'])
n('C1', 'The Constitutional Commission', 32.5, 2, 50, ['C0'], tag='lever', fx=['Shelepin chairs it himself: Network +5'], was=['New'])
n('C2', 'Article 6: the Party Leads', 34, 2, 35, ['C0'], tag='lever', fx=['The Party\'s role written into law: Party content'], was=['SOV_Brezhnev: The New Soviet Constitution'])
n('C3', 'The Rights of Citizens', 35.5, 2, 35, ['C0'], tag='lever', fx=['Work, housing, health care and education as rights: people content'], was=['New'])
n('C4', 'A Popular Discussion', 33, 3, 50, ['C1', 'C3'], tag='lever', fx=['Draft published for comment, as in 1977: stability up'], was=['New'])
n('C5a', 'A Presidency for the General Secretary', 34.5, 3, 35, ['C2'], ex=['C5b'], tag='choice', hist=1, fx=['Shelepin head of state as well: political power up'], was=['New'])
n('C5b', 'Collective Presidium', 35.5, 3, 35, ['C2'], ex=['C5a'], tag='choice', alt=1, fx=['No one man in both posts: stability up'], was=['New'])
n('C6', 'Adopt the Constitution', 33.5, 5, 50, ['C8', 'C5a|C5b'], f='1977.10.07', tag='lever', fx=['Needs the Congress and the head of state settled: the new constitution (real date): stability up, Party content'], was=['SOV_Brezhnev: The New Soviet Constitution'])
n('C7', 'Republic Constitutions', 35.25, 4, 35, ['C5a|C5b', 'C3'], tag='lever', fx=['The fifteen republics adopt theirs (1978): people content'], was=['New'])
n('C8', 'The 1976 Party Congress', 32.75, 4, 50, ['C4'], f='1976.02.24', tag='lever', fx=['The Tenth Plan: stability up'], was=['SOV_Brezhnev: XXV Congress'])
n('C9', 'Elections under the New Law', 34.75, 6, 35, ['C6', 'C7'], f='1979.03.04', tag='lever', fx=['The Supreme Soviet elected (real date): stability up'], was=['New'])
n('C10', 'The 1981 Party Congress', 33.25, 7, 50, ['C6', 'C9'], f='1981.02.23', tag='lever', fx=['Kaganovich line: Shelepin hands over to Egorychev. Khrushchev line: the Eleventh Plan'], was=['SOV_Brezhnev: XXVI Congress'])
# ---------- IRON SHURIK'S NETWORK ----------
n('N0', 'The Komsomol Group', 39.75, 1, 35, ['EV0'], tag='unlock', fx=['Shelepin\'s men from the Komsomol and the KGB: Network +5'], was=['New'])
n('N1', 'Semichastny to the Secretariat', 38, 2, 35, ['N0'], tag='lever', fx=['His old KGB deputy (the Khrushchev line\'s heir): Network +10'], was=['Plan: Vladimir Semichastny'])
n('N2', 'Egorychev to Moscow City', 39.5, 2, 35, ['N0'], tag='lever', fx=['The Moscow party boss (the Kaganovich line\'s heir): Network +10'], was=['Plan: Nikolai Egorychev'])
n('N3', 'The Party-State Control Committee', 41, 2, 50, ['N0'], tag='lever', fx=['The inspectorate he built in 1962, revived: KGB efficiency up'], was=['New'])
n('N4a', 'Purge Brezhnev\'s Dnepropetrovsk Clan', 38.25, 3, 50, ['N1', 'N2'], ex=['N4b'], tag='choice', hist=1, fx=['Network +10, Party irritated'], was=['New'])
n('N4b', 'Buy Off the Old Guard', 39.25, 3, 35, ['N1', 'N2'], ex=['N4a'], tag='choice', alt=1, fx=['Dachas and orders for the old men: Party content'], was=['New'])
n('N5', 'Andropov Moved Aside', 40.75, 3, 35, ['N3'], tag='lever', fx=['The KGB to a Shelepin man: KGB efficiency up, Network +5'], was=['New'])
n('N6', 'Discipline at Work', 38.5, 4, 50, ['N4a|N4b', 'N5'], tag='lever', fx=['Raids on idlers and drunkards: productivity up, people irritated'], was=['SOV_Andropov: Labour Discipline Campaign'])
n('N7', 'Against Corruption', 40.25, 4, 50, ['N5'], tag='lever', fx=['The cotton and fish affairs exposed early: stability up, Network +5'], was=['New'])
n('N8', 'Groom the Heir', 39.25, 5, 35, ['N6', 'N7'], tag='lever', fx=['Needs discipline and the anticorruption drive: the heir named, Network +10'], was=['Plan: Semichastny / Egorychev'])
n('N9', 'A Young Politburo', 41, 5, 35, ['N7'], tag='lever', fx=['Average age under sixty: political power up'], was=['New'])
n('N10', 'The Succession', 40, 7, 35, ['N8', 'N9'], f='1984.03.01', tag='lever', fx=['Khrushchev line: Shelepin retires in favour of Semichastny'], was=['Plan: Semichastny (1984-1991)'])
# ---------- ECONOMY ----------
n('E0', 'Order in the Economy', 45.75, 1, 35, ['EV0'], tag='unlock', fx=['Plans that are kept: planning speed up'], was=['New'])
n('E1', 'Oil from Samotlor', 44.25, 2, 50, ['E0'], tag='lever', fx=['West Siberian oil for hard currency: trade up'], was=['SOV_Brezhnev: Increase Oil Production'])
n('E2', 'Production Associations', 45.75, 2, 50, ['E0'], f='1973.04.02', tag='lever', fx=['Enterprises merged (real decree): productivity up'], was=['New'])
n('E3', 'The BAM', 47.25, 2, 50, ['E0'], f='1974.04.29', tag='lever', fx=['The Baikal-Amur Mainline begins (real): military production up'], was=['SOV_Brezhnev: BAM Construction Project'])
n('E4', 'Grain Imports', 44.5, 3, 35, ['E1'], f='1975.10.20', tag='lever', fx=['Bought with oil after the failed harvest: food up'], was=['SOV_Brezhnev: Increase Grain Imports'])
n('E5', 'The KamAZ Works', 46, 3, 50, ['E2', 'E3'], tag='lever', fx=['Needs the associations and the railway: trucks for the army, military production up'], was=['SOV_Brezhnev: Expand KamAZ Truck Production'])
n('E6', 'The Urengoy Pipeline', 44.75, 4, 50, ['E4', 'E5'], tag='initiative', fx=['Gas to Western Europe for pipes and credits: WGR opinion up, trade up'], was=['SOV_Brezhnev: The Urengoy Pipeline Deal'])
n('E7', 'Discipline Before Markets', 46.5, 4, 50, ['E5'], tag='lever', fx=['No Kosygin reform: productivity up, Party content'], was=['New'])
n('E8', 'The Food Programme', 45.5, 5, 50, ['E6', 'E7'], f='1982.05.24', tag='lever', fx=['Agro-industrial plan adopted (real date): food up'], was=['SOV_Brezhnev: The Food Programme'])
n('E9', 'Consumer Goods from Defence Plants', 47.25, 5, 35, ['E7'], tag='lever', fx=['Consumer goods up'], was=['SOV_Brezhnev: Convert Defence Plants to Consumer Lines'])
# ---------- THE ARMED FORCES ----------
n('M0', 'Grechko and Gorshkov', 51, 1, 35, ['EV0'], tag='unlock', fx=['The marshals keep their budgets: army content'], was=['New'])
n('M1', 'The SS-18', 49.75, 2, 50, ['M0'], tag='lever', fx=['Heavy missiles: military production up'], was=['New'])
n('M2', 'Ustinov to Defence', 51, 2, 35, ['M0'], f='1976.04.29', tag='lever', fx=['Real appointment: military production up'], was=['New'])
n('M3', 'The Kiev Carriers', 52.25, 2, 50, ['M0'], tag='lever', fx=['Navy experience'], was=['New'])
n('M4', 'The SS-20', 50.25, 3, 50, ['M1', 'M2'], tag='lever', fx=['Theatre missiles in Europe: war support up'], was=['SOV_Andropov: Deploy Rockets in Eastern Europe'])
n('M5', 'Ogarkov\'s Reforms', 51.75, 3, 50, ['M2', 'M3'], f='1977.01.08', tag='lever', fx=['The General Staff modernised: army experience'], was=['SOV_Ogarkov tree'])
n('M6', 'The Reconnaissance-Strike Complex', 51, 4, 50, ['M4', 'M5'], tag='lever', fx=['Army content, research up'], was=['SOV_Ogarkov: Antimissile Defence Theory'])
# ---------- FOREIGN POLICY ----------
n('F0a', 'Unenthusiastic Détente', 57, 0, 35, ['EV0'], ex=['F0b'], tag='choice', hist=1, fx=['Khrushchev line only: talk to Washington, trust nothing'], was=['Plan: FP Unenthusiastic Detente'])
n('F0b', 'Escalation', 58, 0, 35, ['EV0'], ex=['F0a'], tag='choice', alt=1, fx=['Kaganovich line only: push everywhere the West is weak. War support up'], was=['Plan: FP Escalation'])
n('D1', 'Nixon in Moscow', 54.5, 1, 35, ['F0a|F0b'], f='1972.04.20', tag='choice', fx=['SALT I and the ABM Treaty, or no summit: USA opinion up'], was=['SOV_Brezhnev: Negotiate SALT'])
n('D2', 'Helsinki', 56, 1, 35, ['F0a|F0b'], f='1975.08.01', tag='lever', fx=['Borders recognised: stability up'], was=['SOV_Brezhnev: Basket Three Commitments'])
n('D3', 'SALT II', 54.5, 2, 35, ['D1', 'D2'], f='1979.06.18', tag='choice', fx=['Needs the first summit and Helsinki: signed in Vienna, USA opinion up'], was=['SOV_Brezhnev: Negotiate SALT II'])
n('D4', 'The Olympic Boycott', 56.5, 2, 35, ['D2'], f='1980.07.19', tag='lever', fx=['Moscow holds its Games anyway: people content'], was=['SOV_Brezhnev: Open the Moscow Olympics'])
n('D5', 'Able Archer', 55.5, 3, 35, ['D3', 'D4|D6'], f='1983.11.07', tag='lever', fx=['Watch NATO\'s exercise without panic: stability up'], was=['New'])
n('C11', 'Standing Commissions of the Supreme Soviet', 32.5, 6, 35, ['C8'], tag='lever', fx=['Deputies who read the budget: stability up'], was=['New'])
n('C12', 'A Committee of Constitutional Supervision', 34.5, 7, 35, ['C9'], tag='lever', fx=['A body to check laws against the constitution: people content'], was=['New'])
n('M7', 'Divisions on the Chinese Border', 52.25, 4, 50, ['M5'], tag='lever', fx=['PRC opinion down, army content'], was=['New'])
n('D6', 'The Vladivostok Accord', 55.5, 2, 35, ['D1'], f='1974.11.23', tag='initiative', fx=['Ford and the general secretary agree SALT II ceilings (real): USA opinion up'], was=['New'])
n('X1', 'The October War Airlift', 58.5, 1, 35, ['F0a|F0b'], f='1973.10.06', tag='lever', fx=['Arms to Cairo and Damascus: EGY opinion up, SYR opinion up'], was=['New'])
n('X2', 'Operation Carlota', 60, 1, 35, ['F0a|F0b'], f='1975.11.11', tag='initiative', fx=['Cuban troops to Angola: CUB opinion up, ANG opinion up'], was=['New'])
n('X3', 'Back Ethiopia', 58.75, 2, 35, ['X1', 'X2'], f='1977.07.13', tag='lever', fx=['Mengistu over Siad Barre: ETH opinion up, SOM opinion down'], was=['New'])
n('X4a', 'Intervene in Afghanistan', 59.75, 3, 35, ['X3'], ex=['X4b'], f='1979.12.12', tag='choice', hist=1, fx=['War support up, stability down'], was=['SOV_Brezhnev: The Afghan Question'])
n('X4b', 'Advisers Only for Kabul', 60.75, 3, 35, ['X3'], ex=['X4a'], f='1979.12.12', tag='choice', alt=1, fx=['AFG opinion up'], was=['New'])
n('X5', 'Arms for Nicaragua', 61, 2, 35, ['X2'], f='1979.07.19', tag='initiative', fx=['NIC opinion up'], was=['New'])
n('B1', 'Gierek\'s Credits', 63.5, 1, 35, ['F0a|F0b'], tag='lever', fx=['Poland borrows from the West with Moscow\'s blessing: POL opinion up'], was=['New'])
n('B2', 'Romania Disciplined', 65, 1, 35, ['F0a|F0b'], tag='lever', fx=['Ceausescu warned: ROM opinion down, Party content'], was=['New'])
n('B3a', 'Poland: Let Jaruzelski Act', 63.5, 2, 35, ['B1'], ex=['B3b'], f='1981.12.13', tag='choice', hist=1, fx=['Martial law by Poles (real): POL opinion up'], was=['SOV_Brezhnev: Answer the Polish Crisis'], lk=[['Sets', 'Solidarity_Crushed']])
n('B3b', 'Poland: Soviet Troops', 64.5, 2, 35, ['B1'], ex=['B3a'], f='1981.12.13', tag='choice', alt=1, fx=['POL opinion down, war support up'], was=['New'])
n('B4', 'Comecon Integration', 65.25, 2, 50, ['B2'], tag='lever', fx=['The 1971 Comprehensive Programme: trade up'], was=['New'])
n('B5', 'A Disciplined Bloc', 64.25, 3, 50, ['B3a|B3b', 'B4'], tag='lever', fx=['Needs Poland and Comecon settled: stability up'], was=['New'])
n('EVK', 'Egorychev Elected (Kaganovich line)', 33.25, 8, 0, ['C10'], tag='event', kind='event', fx=['sov_shelepin.20 after the 1981 Congress: Nikolai Egorychev (1981-1991)'], was=['Plan: Egorychev'])
n('EVS', 'Semichastny Elected (Khrushchev line)', 40, 8, 0, ['N10'], tag='event', kind='event', fx=['sov_shelepin.21: Vladimir Semichastny (1984-1991)'], was=['Plan: Semichastny'])
START, END = '1971.9.11', '1984.6.30'
ORDER = auto_order(N, START, END, skip=('Y0', 'Y1', 'Y2', 'Y3', 'Y4a', 'Y4b', 'Y5', 'Y6', 'Y7'))
META = meta('shelepin_tree_draft.html', 'Shelepin Tree Draft', 'Shelepin\'s Union, 1971 to 1984: one tree for two routes',
    'The leaders plan has Alexander Shelepin twice. After Khrushchev\'s death in 1971 he leads with unenthusiastic détente, dekhrushchevisation and a new constitution until Semichastny takes over in 1984. In the Kaganovich line he wins the XXIII Congress in 1971 and leads with escalation, self-management and constitutional reform until Egorychev takes over in 1981. One tree serves both: the route branch and the opening of foreign policy are gated by the route, the constitution, the network, the economy and the army are shared. The default path shown is the Khrushchev route.',
    'A. N. Shelepin · 1971 to 1981/1984 · draft 1',
    [['Routes', 22], ['Constitution', 32], ['Network', 37.5], ['Economy', 44], ['Army', 49.5], ['Abroad', 54]], 'K0', 'The Succession',
    [['Dekhrushchevisation (Khrushchev line)', 22.5, 25.25], ['Self-Management (Kaganovich line)', 27.5, 30.25], ['The New Constitution', 32.5, 35.5],
     ['Iron Shurik\'s Network', 38, 41], ['Order in the Economy', 44.25, 47.25], ['The Armed Forces', 49.75, 52.25],
     ['Detente and Arms Control', 54.5, 56.5], ['The Third World', 58.5, 61], ['The Bloc', 63.5, 65.25]], [9, 10, 11], 67, rows=9,
    foreign=[[54.5, 66]],
    panel='<h3>The Komsomol network (proposed mechanic)</h3><small>SOV_sp_net, 0 to 100, starts at 40</small><p>Shelepin\'s men from the Komsomol and the KGB. Both heirs in the plan are his: Semichastny (Khrushchev line, 1984) and Egorychev (Kaganovich line, 1981). Above 50 the heir takes over cleanly; below, the old guard extracts a price in stability.</p>')
TABLES = dict(
    EV=[['1971.03.30', 'Kaganovich line: XXIII Congress', 'soviet_leader_change.9 B', 'Kaganovich tree'], ['1971.09.11', 'Khrushchev line: Khrushchev dies', 'soviet_leader_change.10, Shelepin option', 'IC_scripted_effects'],
        ['1977.10.07', 'The new constitution', 'Adopt the Constitution', 'New'], ['1981.02.23', 'Kaganovich line: Egorychev', 'The 1981 Party Congress', 'sov_shelepin.20'],
        ['1984.03.01', 'Khrushchev line: Semichastny', 'The Succession', 'sov_shelepin.21']],
    MV=[['1981 to 1991', 'Egorychev: self-management, reform the constitution', 'not drafted'], ['1984 to 1991', 'Semichastny: fix the Union', 'not drafted']],
    DF=[['soviet_leader_change.9 B made Shelepin leader with no tree', 'The Kaganovich line stopped in 1971', 'Now loads this tree'], ['soviet_leader_change.10 had only Mikoyan', 'Shelest and Shelepin were in the plan but not in game', 'Two options added']],
    INB=[['Poland', 'Solidarity events', 'Let Jaruzelski Act'], ['Afghanistan', 'AFG events', 'Intervene in Afghanistan']],
    FLG=[['SOV_sp_khr / SOV_sp_kag', 'the route', 'set by the loading event'], ['SOV_sp_net', 'the network', 'read by the succession events']])
