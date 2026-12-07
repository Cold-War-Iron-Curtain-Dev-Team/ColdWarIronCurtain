# Stalin lives: the Doctors' Plot ends with Beria's clique arrested and Stalin survives his stroke (soviet_leader_change.1, option B,
# 5 Mar 1953). To the XX Congress (14 Feb 1956), where Stalin retires. Replaces the SOV_Stalin_Lives.txt shared branch.
# Leaders plan (Newtrees.drawio): Joseph Stalin (1953-1956), FP Molotov Doctrine; goals: prepare the succession, prepare the
# economic plans. Then Lazar Kaganovich (1956-1971). The succession is a contest for Stalin's favour among three heirs: the plan's
# Kaganovich, Malenkov and Khrushchev. The heir in favour at the XX Congress takes over: Kaganovich (SOV_Kaganovich), Malenkov
# (SOV_Malenkov_Union) or Khrushchev (SOV_Khruschev). Old focuses kept: their rewards are copied (see to_game.py MAP).
# The Five-Year Plan and the Arsenal objectives of the Stalin tree carry on as shared branches.
from kit import new, meta, auto_order
n, N = new()
n('EV0', 'Stalin Survives', 37, 0, 0, tag='event', kind='event', fx=['soviet_leader_change.1, option B: Beria\'s clique arrested before the stroke; Stalin recovers', 'Favour: Kaganovich 30, Malenkov 30, Khrushchev 20'], was=['soviet_leader_change.1 option B'])
# ---------- PREPARE THE SUCCESSION ----------
n('S0', 'Prepare the Succession', 15, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s first goal: Stalin will choose his heir himself. Political power up'], was=['Prepare the Succession'])
n('S1', 'Investigate Malenkov over the March Incident', 12.5, 2, 35, ['S0'], tag='lever', fx=['Why did he wait to call the doctors? Malenkov -10, Kaganovich +5'], was=['Investigate Malenkov Over the March 1953 Incident'])
n('S2', 'Welcome Suslov into the Inner Circle', 14, 2, 35, ['S0'], tag='lever', fx=['The ideologist joins the Bureau: Party content'], was=['Welcome Suslov Into Stalin\'s Inner Circle'])
n('S3', 'The Khrushchev Trial', 15.5, 2, 50, ['S0'], tag='choice', fx=['His Ukrainian years examined: Khrushchev -15, stability down'], was=['The Khrushchev Trial'])
n('S4', 'Kosygin in the Government', 17, 2, 35, ['S0'], tag='lever', fx=['The able manager made deputy premier: productivity up'], was=['Give Kosygin A Place in the Government'])
n('S5a', 'Kaganovich, the Iron Commissar', 12.75, 3, 35, ['S1', 'S2'], ex=['S5b', 'S5c'], tag='choice', hist=1, fx=['Stalin\'s oldest lieutenant runs the Secretariat: Kaganovich +15'], was=['Plan: Lazar Kaganovich'])
n('S5b', 'Malenkov, the Apparatus Man', 13.75, 3, 35, ['S1', 'S2'], ex=['S5a', 'S5c'], tag='choice', alt=1, fx=['Malenkov +15'], was=['New'])
n('S5c', 'Khrushchev, the Farmer', 14.75, 3, 35, ['S1', 'S2'], ex=['S5a', 'S5b'], tag='choice', alt=1, fx=['Khrushchev +15'], was=['New'])
n('S6', 'Shelepin into the Presidium', 16.25, 3, 35, ['S3', 'S4'], tag='lever', fx=['A young Komsomol leader: Khrushchev +5'], was=['Allow Shelepin Into the Presidium'])
n('S7', 'Purge Gromyko and Ponomarenko', 13.25, 4, 50, ['S5a|S5b|S5c'], tag='lever', fx=['Political power up, Malenkov -5'], was=['Purge Gromyko and Ponomarenko'])
n('S8', 'The Golubtsova Affair', 14.75, 4, 35, ['S5a|S5b|S5c', 'S6'], tag='lever', fx=['Malenkov\'s wife\'s circle investigated: Malenkov -10'], was=['The Golubtsova Affair'])
n('S9', 'Zhukov to the Defence Ministry', 16.5, 4, 35, ['S6'], tag='lever', fx=['The marshal back from Odessa: army content, Khrushchev +5'], was=['Appoint Zhukov to the Defense Ministry'])
n('S10', 'The Bureau of the Presidium', 13.75, 5, 35, ['S7', 'S8'], tag='lever', fx=['Whoever sits in it decides the succession: Kaganovich +5'], was=['New'])
n('S11', 'Stalin\'s Testament', 15.5, 5, 50, ['S8', 'S9'], tag='lever', fx=['A letter to the Congress, as Lenin wrote: stability up'], was=['Prepare the Succession'])
n('S12', 'Announce Stalin\'s Retirement', 14.75, 6, 35, ['S10', 'S11'], f='1955.12.21', tag='lever', fx=['On his 76th birthday: the heir in favour is named'], was=['Announce Stalin\'s Retirement'])
n('S13', 'The XX Congress', 14.75, 7, 35, ['S12'], f='1956.02.14', tag='lever', fx=['Stalin retires: the heir with the most favour takes the Union (sov_stalin_lives.20)'], was=['SOV_Stalin_tree: The 20th Congress'])
# ---------- PREPARE THE ECONOMIC PLANS ----------
n('E0', 'Prepare the Economic Plans', 22, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal: the Sixth Five-Year Plan drafted under Stalin. Planning speed up'], was=['Plan: Prepare Economic Plans'])
n('E1', 'The Great Northern River Reversal', 19.5, 2, 50, ['E0'], tag='lever', fx=['Siberian rivers turned south: productivity up, Kaganovich +5'], was=['Begin Construction on the Great Northern River Reversal Project'])
n('E2', 'Revitalise the Caspian Fisheries', 21, 2, 35, ['E0'], tag='lever', fx=['Food up'], was=['Revitalize the Caspian Fisheries'])
n('E3', 'Heavy Industry First', 22.5, 2, 35, ['E0'], tag='lever', fx=['Malenkov\'s consumer turn refused: military production up, Malenkov -5'], was=['New'])
n('E4', 'The Virgin Lands Debated', 24, 2, 35, ['E0'], tag='choice', fx=['Khrushchev\'s plan heard: food up, Khrushchev +5'], was=['New'])
n('E5', 'Divert the Pechora into the Volga', 20, 3, 75, ['E1', 'E2'], tag='lever', fx=['The Volga basin refilled: productivity up'], was=['Divert the Pechora River into the Volga Basin'])
n('E6', 'New Caspian Irrigation', 21.5, 3, 50, ['E2'], tag='lever', fx=['Food up'], was=['New Caspian Irrigation Schemes'])
n('E7a', 'Expand the GULAG Economy', 22.75, 3, 50, ['E3'], ex=['E7b'], tag='choice', hist=1, fx=['Camp labour for the great projects: productivity up, stability down'], was=['Expand the GULAG System'])
n('E7b', 'Release the Short Sentences', 23.75, 3, 35, ['E3', 'E4'], ex=['E7a'], tag='choice', alt=1, fx=['Stability up, Khrushchev +5'], was=['New'])
n('E8', 'The Sixth Plan Drafted', 21, 4, 50, ['E5', 'E6'], tag='lever', fx=['Planning speed up, Kaganovich +5'], was=['SOV_50s_Industry: The Sixth Five-Year Plan'])
n('E9', 'Railways and Canals', 23, 4, 50, ['E6', 'E7a|E7b'], tag='lever', fx=['Kaganovich\'s railways: productivity up, Kaganovich +5'], was=['New'])
n('E10', 'The Plan for 1956-1960', 22, 5, 50, ['E8', 'E9'], f='1955.10.01', tag='lever', fx=['Ready for the Congress: stability up'], was=['New'])
# ---------- THE NATIONALITIES ----------
n('N0', 'The Nationalities Question', 29.5, 1, 35, ['EV0'], tag='unlock', fx=['Stalin, the old Commissar of Nationalities, redraws the map once more'], was=['New'])
n('N1', 'Central Asian Transfers Prepared', 27, 2, 50, ['N0'], tag='lever', fx=['Stability down'], was=['Prepare Central Asian Population Transfers'])
n('N2', 'The Armenian-Azeri Border', 29.5, 2, 35, ['N0'], tag='lever', fx=['Political power up'], was=['The Armenia-Azeri Border Problem'])
n('N3', 'Restructure the Kazakh SSR', 32, 2, 50, ['N0'], tag='lever', fx=['Stability down'], was=['Restructuring the Kazakh SSR'])
n('N4a', 'Deport Chechens to Tajikistan', 26.75, 3, 50, ['N1'], ex=['N4b'], tag='choice', alt=1, fx=['Stability down'], was=['Deport Chechens to Tajikistan'])
n('N4b', 'The Korean SSR', 27.75, 3, 50, ['N1'], ex=['N4a'], tag='choice', hist=1, fx=['The Koryo-saram given a republic: people content'], was=['Establish the Korean SSR'])
n('N5a', 'Karabakh to Armenia', 29, 3, 35, ['N2'], ex=['N5b'], tag='choice', hist=1, fx=['armenian_opinion up, azerbaijani_opinion down'], was=['Transfer Nagorno-Karabakh to Armenia'])
n('N5b', 'Deport the Karabakh Armenians', 30, 3, 50, ['N2'], ex=['N5a'], tag='choice', alt=1, fx=['azerbaijani_opinion up, armenian_opinion down, stability down'], was=['Deport Armenians from Nagorno-Karabakh and Nakhchivan'])
n('N6', 'Northeastern Kazakhstan to Russia', 31.5, 3, 35, ['N3'], tag='lever', fx=['kazakhstani_opinion down, russian_opinion up'], was=['Incorporate Northeastern Kazakhistan into Russia'])
n('N7', 'Karakalpakia to Kazakhstan', 32.75, 3, 35, ['N3'], tag='lever', fx=['kazakhstani_opinion up'], was=['Transfer Karakalpak ASSR to Kazakh SSR'])
n('N8', 'The Turkic SSR Mess', 27.5, 4, 50, ['N4a|N4b', 'N5a|N5b'], tag='lever', fx=['Stability up'], was=['Sorting Out the Turkic SSR Mess'])
n('N9', 'Central Asian Ukrainians Home', 29.75, 4, 35, ['N5a|N5b', 'N6'], tag='lever', fx=['ukrainian_opinion up'], was=['Transfer Central Asian Ukrainians to Ukraine'])
n('N10', 'Central Asian Armenians Home', 31.75, 4, 35, ['N6', 'N7'], tag='lever', fx=['armenian_opinion up'], was=['Send Central Asian Armenians to Armenia'])
n('N11', 'A Settled Map', 29.5, 5, 50, ['N8', 'N9', 'N10'], tag='lever', fx=['Stability up'], was=['New'])
# ---------- THE ORGANS ----------
n('O0', 'After Beria', 36, 1, 35, ['EV0'], tag='unlock', fx=['Beria\'s clique in prison: KGB efficiency up'], was=['New'])
n('O1', 'Merge the GVD and MVD', 35, 2, 35, ['O0'], tag='lever', fx=['KGB efficiency up'], was=['Merge the GVD and MVD'])
n('O2', 'The Trial of the Fourteen', 36.5, 2, 50, ['O0'], tag='lever', fx=['Beria\'s men tried: Malenkov -5, stability down'], was=['Trial of the 14'])
n('O3a', 'Finish the Doctors\' Case', 35, 3, 35, ['O1', 'O2'], ex=['O3b'], tag='choice', alt=1, fx=['Stability down, Kaganovich +5'], was=['SOV_Stalin_tree: Arrest the Treasonous Doctors'])
n('O3b', 'Release the Doctors', 36, 3, 35, ['O1', 'O2'], ex=['O3a'], tag='choice', hist=1, fx=['The case was Beria\'s fabrication: stability up'], was=['New'])
n('O4', 'Deport Traitors in Germany', 37.25, 3, 35, ['O2'], tag='lever', fx=['DDR opinion down'], was=['Deport Traitorous Elements in Germany'])
n('O5', 'A Committee of State Security', 36, 4, 50, ['O3a|O3b', 'O4'], tag='lever', fx=['The KGB under the Party: KGB efficiency up'], was=['New'])
n('O6', 'Abakumov Tried', 37.25, 4, 35, ['O4'], f='1954.12.19', tag='lever', fx=['The former MGB chief shot (real date): stability up'], was=['New'])
# ---------- THE MOLOTOV DOCTRINE ----------
n('F0', 'The Molotov Doctrine', 42.5, 0, 35, ['EV0'], tag='unlock', fx=['The plan\'s foreign line: no retreat anywhere'], was=['Plan: FP Molotov Doctrine'])
n('F1', 'The Korean Armistice', 39.5, 1, 35, ['F0'], f='1953.07.27', tag='choice', fx=['Sign at Panmunjom or keep China fighting: stability up'], was=['New'])
n('F2a', 'Tanks in East Berlin', 41, 1, 35, ['F0'], ex=['F2b'], f='1953.06.17', tag='choice', hist=1, fx=['The uprising crushed: DDR opinion down, stability up'], was=['New'], lk=[['Reads', 'cwu.1 (GDR uprising)']])
n('F2b', 'A New Course for the GDR', 42, 1, 35, ['F0'], ex=['F2a'], f='1953.06.17', tag='choice', alt=1, fx=['Concessions: DDR opinion up'], was=['New'])
n('F3', 'Port Arthur Kept', 43.5, 1, 35, ['F0'], tag='lever', fx=['No concessions to Mao: PRC opinion down'], was=['New'])
n('F4', 'The Hydrogen Bomb', 45, 1, 35, ['F0'], f='1953.08.12', tag='lever', fx=['RDS-6s (real): war support up'], was=['New'])
n('F5', 'Geneva on Indochina', 40, 2, 35, ['F1'], f='1954.04.26', tag='initiative', fx=['VIN opinion up'], was=['New'])
n('F6', 'No Austrian Treaty', 41.5, 2, 35, ['F2a|F2b'], tag='lever', fx=['The Soviet zone stays: Kaganovich +5'], was=['SOV_Stalin_tree: Establish a Socialist Austria'])
n('F7', 'Tito Isolated', 43.5, 2, 35, ['F3'], tag='lever', fx=['No Belgrade Declaration: YUG opinion down'], was=['New'])
n('F8', 'The Warsaw Treaty', 41.75, 3, 35, ['F5', 'F6'], f='1955.02.01', tag='lever', fx=['A pact for the bloc (signed 14 May 1955 in reality): stability up'], was=['SOV_Stalin_tree: Establish the Warsaw Pact'])
n('F9', 'Arms for Egypt', 43.75, 3, 35, ['F7', 'F4'], f='1955.09.27', tag='initiative', fx=['The Czech arms deal (real): EGY opinion up'], was=['New'])
n('F10', 'The Camp Holds', 42.75, 4, 35, ['F8', 'F9'], tag='lever', fx=['Stability up'], was=['New'])
n('EVX', 'The Heir Takes Over', 14.75, 8, 0, ['S13'], tag='event', kind='event', fx=['sov_stalin_lives.20: Kaganovich (the plan), Malenkov or Khrushchev'], was=['SOV_Stalin_tree: 20th Congress'])
START, END = '1953.3.5', '1956.3.31'
ORDER = auto_order(N, START, END)
META = meta('stalin_lives_tree_draft.html', 'Stalin Lives Draft', 'Stalin lives, 1953 to 1956: the heir chosen by Stalin',
    'If Beria\'s clique is arrested before the stroke, Stalin survives March 1953. The leaders plan gives him three more years, the Molotov Doctrine abroad and two goals: prepare the succession and prepare the economic plans. The succession is a contest for his favour among Kaganovich (the plan\'s heir), Malenkov and Khrushchev; at the XX Congress he retires and the favourite takes the Union into the Kaganovich, Malenkov or Khrushchev tree. The old Stalin-lives branch\'s great projects and population transfers are kept as focuses here.',
    'J. V. Stalin · March 1953 to February 1956 · draft 1',
    [['Succession', 12], ['Economy', 19], ['Nationalities', 26.5], ['Organs', 34.5], ['Abroad', 39]], 'S0', 'The XX Congress',
    [['Prepare the Succession', 12.5, 17], ['Prepare the Economic Plans', 19.5, 24], ['The Nationalities', 26.75, 32.75], ['The Organs', 35, 37.25], ['The Molotov Doctrine', 39.5, 45]],
    [], 46, rows=9, foreign=[[39, 45.5]], zones=[['Shared: the Five-Year Plan and the Arsenal (Stalin tree)', 0, 11], ['Clicked tree', 12, 45]],
    panel='<h3>Stalin\'s favour (proposed mechanic)</h3><small>SOV_sl_kag, SOV_sl_mal, SOV_sl_khr</small><p>Kaganovich and Malenkov start at 30, Khrushchev at 20. Focuses raise and lower them; at the XX Congress the highest takes over (ties go to Kaganovich, the plan\'s heir).</p>')
TABLES = dict(EV=[['1953.03.05', 'Stalin survives', 'soviet_leader_change.1 option B', 'Stalin tree'], ['1953.06.17', 'East Berlin', 'Tanks / New Course', 'cwu.1'],
                  ['1953.07.27', 'Korean armistice', 'The Korean Armistice', 'New'], ['1955.05.14', 'Warsaw Treaty', 'The Warsaw Treaty', 'New'], ['1956.02.14', 'XX Congress', 'sov_stalin_lives.20', 'New']],
              MV=[['1956', 'Kaganovich, Malenkov or Khrushchev', 'existing trees']], DF=[['The old branch always made Kaganovich leader at the retirement focus', 'The succession was decided by a hidden completed-focus check', 'Favour decides']],
              INB=[], FLG=[['SOV_sl_route', 'this tree', 'set by option B']])
