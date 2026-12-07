# Stalin lives, version 2: soviet_leader_change.1 option B (5 Mar 1953) to the XX Congress (14 Feb 1956), where Stalin retires.
# Leaders plan: Joseph Stalin (1953-1956), FP Molotov Doctrine; goals: prepare the succession, prepare the economic plans.
# Then Kaganovich (the plan), or Malenkov or Khrushchev if Stalin's favour went to them.
#
# One job per tool (the review of 7 Dec 2026): focuses set long-term direction and grow a national spirit per branch;
# one-off actions (trials, purges, population transfers, the great projects, arms deals) are DECISIONS; things that happen
# on a date (East Berlin, the Korean armistice, the H-bomb, Geneva, the Warsaw Treaty) are EVENTS. See to_game.py.
from kit import new, meta, auto_order
n, N = new()
n('EV0', 'Stalin Survives', 28, 0, 0, tag='event', kind='event', fx=['soviet_leader_change.1, option B: Beria\'s clique arrested before the stroke; Stalin recovers', 'Favour: Kaganovich 30, Malenkov 30, Khrushchev 20'], was=['soviet_leader_change.1 option B'])
# ---------- PREPARE THE SUCCESSION (spirit: Stalin's Court) ----------
n('A0', 'Prepare the Succession', 15, 1, 35, ['EV0'], tag='unlock', fx=['Spirit Stalin\'s Last Years (political power +10%, stability -5%) until his retirement. The Presidium seats decide his heir at the XX Congress (the old guard starts ahead). Opens the decisions Stalin\'s Court'], was=['Prepare the Succession'])
n('A1', 'Investigate Malenkov over the March Incident', 12.5, 2, 35, ['A0'], tag='lever', fx=['Saburov, Malenkov\'s man at Gosplan, is dismissed: Malenkov\'s faction loses a seat. Opens the decision The Golubtsova Affair'], was=['Investigate Malenkov Over the March 1953 Incident'])
n('A2', 'Suslov in the Inner Circle', 14, 2, 35, ['A0'], tag='lever', fx=['Suslov moves up to Second Secretary, a new seat; the Ideology seat goes to Shepilov, Khrushchev\'s man: old guard keeps its seat, Khrushchev\'s faction gains one'], was=['Welcome Suslov Into Stalin\'s Inner Circle'])
n('A3', 'Kosygin in the Government', 15.5, 2, 35, ['A0'], tag='lever', fx=['Kosygin becomes Deputy Premier (new seat) and Pervukhin takes Light Industry: Malenkov\'s faction gains a seat. Factory efficiency growth +5%'], was=['Give Kosygin A Place in the Government'])
n('A4', 'Zhukov to the Defence Ministry', 17, 2, 35, ['A0'], tag='lever', fx=['Zhukov takes a new War Ministry seat and sides with Khrushchev: Khrushchev\'s faction gains a seat. Two Guards rifle divisions formed; army experience +50'], was=['Appoint Zhukov to the Defense Ministry'])
n('A5a', 'Kaganovich, the Iron Commissar', 12.75, 3, 35, ['A1', 'A2'], ex=['A5b', 'A5c'], tag='choice', hist=1, fx=['Stalin favours Kaganovich: Bulganin\'s vote moves to the old guard (Khrushchev\'s faction loses a seat, the old guard gains one)'], was=['Plan: Lazar Kaganovich'])
n('A5b', 'Malenkov, the Apparatus Man', 13.75, 3, 35, ['A1', 'A2'], ex=['A5a', 'A5c'], tag='choice', alt=1, fx=['Stalin favours Malenkov: Gromyko enters the Presidium as First Deputy Premier (Malenkov\'s faction gains a seat)'], was=['New'])
n('A5c', 'Khrushchev, the Farmer', 14.75, 3, 35, ['A1', 'A2'], ex=['A5a', 'A5b'], tag='choice', alt=1, fx=['Stalin favours Khrushchev: Mikoyan changes sides (Malenkov\'s faction loses a seat, Khrushchev\'s gains one)'], was=['New'])
n('A6', 'Shelepin into the Presidium', 16.25, 3, 35, ['A3', 'A4'], tag='lever', fx=['Shelepin enters the Presidium on a new security seat, as Khrushchev\'s man: Khrushchev\'s faction gains a seat'], was=['Allow Shelepin Into the Presidium'])
n('A7', 'The Bureau of the Presidium', 13.25, 4, 50, ['A5a|A5b|A5c'], tag='lever', fx=['The Bureau replaces the full Presidium: Andreyev and his Kolkhoz seat are dropped (the old guard loses a seat)'], was=['New'])
n('A8', 'Stalin\'s Testament', 15.5, 4, 50, ['A5a|A5b|A5c', 'A6'], tag='lever', fx=['Voroshilov\'s vote goes to the man Stalin favours. Stability +5%'], was=['Prepare the Succession'])
n('A9', 'Announce Stalin\'s Retirement', 14.5, 5, 35, ['A7', 'A8'], f='1955.12.21', tag='lever', fx=['On his 76th birthday. Stalin\'s Last Years ends; the Presidium count is shown'], was=['Announce Stalin\'s Retirement'])
n('A10', 'The XX Congress', 14.5, 6, 35, ['A9'], f='1956.02.14', tag='lever', fx=['Stalin retires. The faction with the most Presidium seats takes the Union: the old guard (Kaganovich), Malenkov\'s or Khrushchev\'s. What you built carries into the next tree'], was=['SOV_Stalin_tree: The 20th Congress'])
# ---------- PREPARE THE ECONOMIC PLANS (spirit: The Great Construction Projects) ----------
n('B0', 'Prepare the Economic Plans', 22, 1, 35, ['EV0'], tag='unlock', fx=['Opens the decisions The Great Projects (river reversal, Pechora, Caspian). A civilian factory'], was=['Plan: Prepare Economic Plans'])
n('B1', 'Heavy Industry First', 19.5, 2, 50, ['B0'], tag='lever', fx=['Three military factories. Malenkov\'s standing with Stalin falls (-20)'], was=['New'])
n('B2', 'The Sixth Plan Commission', 21, 2, 35, ['B0'], tag='lever', fx=['Pervukhin chairs Gosplan (Malenkov\'s faction keeps the seat). Planning speed +10%. Carries over: the next leader\'s Five-Year Plan focus starts done'], was=['SOV_50s_Industry: The Sixth Five-Year Plan'])
n('B3', 'The Virgin Lands Debated', 22.5, 2, 50, ['B0'], tag='lever', fx=['Three agro-industrial complexes in Kazakhstan. If Khrushchev succeeds, his Virgin Lands focus starts done; if Kaganovich, his Kazakhstan campaign'], was=['New'])
n('B4', 'Kaganovich\'s Railways', 24, 2, 50, ['B0'], tag='lever', fx=['Infrastructure +1 in four states. Kaganovich\'s standing with Stalin +20'], was=['New'])
n('B5a', 'The GULAG Economy', 19.75, 3, 35, ['B1', 'B2'], ex=['B5b'], tag='choice', hist=1, fx=['The camps keep building: two civilian factories now; stability -5%'], was=['Expand the GULAG System'])
n('B5b', 'Release the Short Sentences', 20.75, 3, 35, ['B1', 'B2'], ex=['B5a'], tag='choice', alt=1, fx=['An amnesty for short sentences: manpower +150,000, stability +5%. If Khrushchev succeeds, Close the Gulags starts done'], was=['New'])
n('B6', 'Machine Building', 22.25, 3, 50, ['B2', 'B3'], tag='lever', fx=['Two civilian factories; industry research bonus'], was=['New'])
n('B7', 'Coal and Steel for the Plan', 23.75, 3, 50, ['B3', 'B4'], tag='lever', fx=['Steel deposits opened in two states; a military factory'], was=['New'])
n('B8', 'The Plan for 1956-1960', 21, 4, 50, ['B5a|B5b', 'B6'], f='1955.10.01', tag='lever', fx=['Stability +3%. The next leader\'s Five-Year Plan focus starts done (Kaganovich or Khrushchev)'], was=['New'])
n('B9', 'The Great Projects Programme', 23, 4, 50, ['B6', 'B7'], tag='lever', fx=['A dam and a thermal power station built; energy research bonus'], was=['New'])
# ---------- THE NATIONALITIES (spirit: Stalin's Map) ----------
n('C0', 'The Nationalities Question', 28.25, 1, 35, ['EV0'], tag='unlock', fx=['Opens the decisions Population Transfers: the old branch\'s transfers, which move cores and people'], was=['New'])
n('C1a', 'Punish the Disloyal Peoples', 26.75, 2, 35, ['C0'], ex=['C1b'], tag='choice', hist=1, fx=['Opens the deportation decisions (Chechens, Karabakh Armenians, Azeris, Georgia\'s minorities). Stability -3%'], was=['Deport Chechens to Tajikistan (as policy)'])
n('C1b', 'Reward the Loyal Republics', 27.75, 2, 35, ['C0'], ex=['C1a'], tag='choice', alt=1, fx=['Opens the resettlement decisions (the Korean and German SSRs, Karabakh to Armenia, people sent home). Republic opinions up'], was=['Establish the Korean SSR (as policy)'])
n('C2', 'The Russian People First', 29.25, 2, 35, ['C0'], tag='lever', fx=['russian_opinion up, republic opinions down; Kaganovich\'s standing +10'], was=['New'])
n('C3', 'The Caucasus Borders', 30.5, 2, 35, ['C0'], tag='lever', fx=['Opens the Caucasus decisions; political power +75'], was=['The Armenia-Azeri Border Problem'])
n('C4', 'The Kazakh Question', 27.25, 3, 50, ['C1a|C1b', 'C2'], tag='lever', fx=['Opens the Kazakh decisions (borders, Karakalpakia, the north to Russia); two agro-industrial complexes in Kazakhstan'], was=['Restructuring the Kazakh SSR'])
n('C5', 'Republic Cadres Rotated', 29.75, 3, 35, ['C2', 'C3'], tag='lever', fx=['First secretaries moved between republics: stability +3%, republic opinions down'], was=['New'])
n('C6', 'A Settled Map', 28.5, 4, 50, ['C4', 'C5'], tag='lever', fx=['With five transfer decisions taken: stability +10%; otherwise +3%'], was=['New'])
# ---------- THE ORGANS (spirit: The Organs) ----------
n('D0', 'After Beria', 34, 1, 35, ['EV0'], tag='unlock', fx=['Kruglov, Beria\'s man at the MVD, is dismissed: the MVD seat is vacant. Opens the decision The Trial of the Fourteen'], was=['New'])
n('D1', 'Merge the GVD and MVD', 32.5, 2, 35, ['D0'], tag='lever', fx=['Abakumov is dismissed and the MGB seat abolished; Ignatiev takes the MVD (the old guard keeps a security seat)'], was=['Merge the GVD and MVD'])
n('D2', 'Ignatiev\'s Purge of Beria\'s Men', 34, 2, 50, ['D0'], tag='lever', fx=['Beria\'s network arrested: stability -3%, political power +100'], was=['New'])
n('D3', 'Border Troops Reinforced', 35.5, 2, 35, ['D0'], tag='lever', fx=['Three MVD border divisions formed; forts on two border states'], was=['New'])
n('D4a', 'Finish the Doctors\' Case', 33, 3, 35, ['D1', 'D2'], ex=['D4b'], tag='choice', alt=1, fx=['Molotov and Mikoyan, the last targets of the doctors\' plot, are expelled from the Presidium. Stability -10%'], was=['SOV_Stalin_tree: Arrest the Treasonous Doctors'])
n('D4b', 'Release the Doctors', 34, 3, 35, ['D1', 'D2'], ex=['D4a'], tag='choice', hist=1, fx=['The doctors freed. Stability +5%; Molotov and Mikoyan warm to Stalin (+30)'], was=['New'])
n('D5', 'Counter-Intelligence Abroad', 35.5, 3, 50, ['D3'], tag='lever', fx=['Decryption research bonus; opens the decision Deport Traitors in Germany'], was=['Deport Traitorous Elements in Germany'])
n('D6', 'A Committee of State Security', 34.25, 4, 50, ['D4a|D4b', 'D5'], tag='lever', fx=['A KGB seat is created: whoever chairs it votes with the man Stalin favours (Ignatiev moves there)'], was=['New'])
# ---------- THE MOLOTOV DOCTRINE (spirit: The Molotov Doctrine) ----------
n('F0', 'The Molotov Doctrine', 40.75, 0, 35, ['EV0'], tag='unlock', fx=['Opens the decisions The Molotov Doctrine Abroad (Korea, Viet Minh, Egypt, and later Yugoslavia and Austria). War support +3%'], was=['Plan: FP Molotov Doctrine'])
n('F1', 'Port Arthur Kept', 38.25, 1, 35, ['F0'], tag='lever', fx=['China grants military access: Soviet ships keep Lushun. PRC opinion down'], was=['New'])
n('F2', 'Tito Isolated', 39.75, 1, 35, ['F0'], tag='lever', fx=['Opens the Yugoslav crisis decisions: a build-up on the border, then an intervention with Hungary, Romania and Bulgaria'], was=['New'])
n('F3', 'Keep the Austrian Zone', 41.25, 1, 35, ['F0'], tag='lever', fx=['No State Treaty: the Soviet zone of Austria stays. Opens the decision Proclaim a Socialist Austria'], was=['SOV_Stalin_tree: Establish a Socialist Austria'])
n('F4', 'The Hydrogen Bomb Programme', 42.75, 1, 50, ['F0'], tag='lever', fx=['Five nuclear bombs; nuclear reactor research bonus'], was=['New'])
n('F5', 'A United Camp', 39, 2, 50, ['F1', 'F2'], tag='lever', fx=['China and the Viet Minh, if communist, join the Soviet sphere'], was=['New'])
n('F6', 'Missiles before Bombers', 42, 2, 50, ['F3', 'F4'], tag='lever', fx=['Rocket research bonus x2'], was=['New'])
n('F7', 'The Doctrine Fulfilled', 40.5, 3, 50, ['F5', 'F6'], tag='lever', fx=['Every member of the Soviet sphere grants military access'], was=['New'])
n('EVX', 'The Heir Takes Over', 14.5, 7, 0, ['A10'], tag='event', kind='event', fx=['sov_stalin_lives.20: Kaganovich (the plan), Malenkov or Khrushchev'], was=['SOV_Stalin_tree: 20th Congress'])
START, END = '1953.3.5', '1956.3.31'
ORDER = auto_order(N, START, END)
META = meta('stalin_lives_tree_draft.html', 'Stalin Lives Draft', 'Stalin lives, 1953 to 1956 (version 3): the Presidium, the map, the army and the succession',
    'If Beria\'s clique is arrested before the stroke, Stalin survives March 1953. The leaders plan gives him three more years, the Molotov Doctrine abroad and two goals: prepare the succession and prepare the economic plans. Version 3 follows the second review: focuses change who sits in the Presidium (and so who succeeds Stalin), the map and the bloc, the army, and what the next leader starts with; one national spirit only. The trials, purges, population transfers, great projects and arms deals are decisions; East Berlin, the Korean armistice, the H-bomb, Geneva, Abakumov and the Warsaw Treaty are dated events. The favourite among Kaganovich, Malenkov and Khrushchev takes the Union at the XX Congress.',
    'J. V. Stalin · March 1953 to February 1956 · draft 3',
    [['Succession', 12], ['Economy', 19], ['Nationalities', 26.5], ['Organs', 32], ['Abroad', 38]], 'A0', 'The XX Congress',
    [['Prepare the Succession', 12.5, 17], ['Prepare the Economic Plans', 19.5, 24], ['The Nationalities', 26.75, 30.5], ['The Organs', 32.5, 35.5], ['The Molotov Doctrine', 38.25, 42.75]],
    [], 44, rows=8, foreign=[[38, 43.5]], zones=[['Shared: the Five-Year Plan and the Arsenal (Stalin tree)', 0, 11], ['Clicked tree', 12, 43]],
    panel='<h3>Decisions and events (version 2)</h3><small>What left the focus tree</small><p><b>Stalin\'s Court</b> (decisions): the Khrushchev trial, the Golubtsova affair, the purge of Gromyko and Ponomarenko, the Trial of the Fourteen. <b>The Great Projects</b>: the Northern river reversal, the Pechora diversion, the Caspian fisheries and irrigation. <b>Population Transfers</b>: the transfers of the old branch, opened by the nationalities policy. <b>Abroad</b>: arms for Egypt, traitors in Germany. <b>Events</b>: East Berlin (17 Jun 1953), the Korean armistice (27 Jul 1953), the H-bomb (12 Aug 1953), Geneva (26 Apr 1954), Abakumov\'s trial (19 Dec 1954), the Warsaw Treaty (14 May 1955).</p>')
TABLES = dict(EV=[['1953.06.17', 'East Berlin', 'event sov_stalin_lives.1', 'cwu.1'], ['1953.07.27', 'Korean armistice', 'event .2', 'New'], ['1953.08.12', 'The H-bomb', 'news event .3', 'New'],
                  ['1954.04.26', 'Geneva', 'event .4', 'New'], ['1954.12.19', 'Abakumov tried', 'event .5', 'New'], ['1955.05.14', 'Warsaw Treaty', 'event .6', 'New'], ['1956.02.14', 'XX Congress', 'sov_stalin_lives.20', 'New']],
              MV=[['Decisions', 'Trials, purges, transfers, projects, arms deals', 'three decision categories']],
              DF=[['The old branch was 35 focuses of one-off actions', 'Transfers and trials as focuses, many with no lasting effect', 'Decisions; focuses grow national spirits']], INB=[], FLG=[['SOV_sl_route', 'this tree', 'set by option B']])
