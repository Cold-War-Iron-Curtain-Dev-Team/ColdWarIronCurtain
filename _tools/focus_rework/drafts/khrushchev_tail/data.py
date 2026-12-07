# Khrushchev 1964-1971 (SOV_Khruschev_extended) ran out around 1968. This branch is added to that tree to reach his death in
# September 1971. Leaders plan: Khrushchev (1964-1971), FP Cooperation; goals: land a man on the Moon, reform the economy.
# The succession branch sets who soviet_leader_change.10 favours: Mikoyan, Shelepin or Shelest.
from kit import new, meta, auto_order
n, N = new()
n('EV0', 'The Second Khrushchev Era', 21, 0, 0, tag='event', kind='event', fx=['SOV_Khruschev_extended'], was=[])
n('L0', 'A Man on the Moon', 17, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s first goal: research up'], was=['Plan: Land a Man on the Moon'])
n('L1', 'The N1 Rocket', 16, 2, 75, ['L0'], tag='lever', fx=['Korolev\'s heavy launcher finished: research up'], was=['New'])
n('L2', 'Soyuz Docking', 17.5, 2, 50, ['L0'], f='1969.01.16', tag='lever', fx=['Soyuz 4 and 5 dock in orbit (real): stability up'], was=['New'])
n('L3', 'The LK Lander', 16.25, 3, 75, ['L1', 'L2'], tag='lever', fx=['The lunar lander tested: research up'], was=['New'])
n('L4', 'Lunokhod', 17.75, 3, 50, ['L2'], f='1970.11.17', tag='lever', fx=['A rover on the Moon (real): people content'], was=['New'])
n('L5', 'A Soviet Cosmonaut on the Moon', 17, 4, 75, ['L3', 'L4'], tag='lever', fx=['The race won or lost honourably: stability up, war support up'], was=['Plan: Land a Man on the Moon'])
n('C0', 'Peaceful Coexistence in Practice', 21, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s foreign line: trade up'], was=['Plan: FP Cooperation'])
n('C1', 'Let Prague Reform', 20, 2, 35, ['C0'], f='1968.08.01', tag='choice', fx=['No invasion; Dubcek kept in the bloc by treaty: CZE opinion up'], was=['New'])
n('C2', 'SALT Talks in Helsinki', 21.5, 2, 35, ['C0'], f='1969.11.17', tag='initiative', fx=['USA opinion up'], was=['New'])
n('C3', 'Talks with China after Zhenbao', 20.25, 3, 35, ['C1', 'C2'], f='1969.12.01', tag='initiative', fx=['PRC opinion up'], was=['New'])
n('C4', 'The Moscow Treaty with Bonn', 21.75, 3, 35, ['C2'], f='1970.08.12', tag='initiative', fx=['WGR opinion up, trade up'], was=['New'])
n('C5', 'A Pan-European Conference', 21, 4, 35, ['C3', 'C4'], tag='initiative', fx=['Proposed for Helsinki: stability up'], was=['New'])
n('S0', 'Who Comes after Khrushchev?', 25, 1, 35, ['EV0'], tag='unlock', fx=['At seventy-five he must name an heir: Party content'], was=['Plan: Mikoyan, Shelest, Shelepin'])
n('S1a', 'Mikoyan, the Reformer', 24, 2, 35, ['S0'], ex=['S1b', 'S1c'], tag='choice', hist=1, fx=['The succession favours Mikoyan'], was=['soviet_leader_change.10'])
n('S1b', 'Shelepin, the Komsomol Man', 25, 2, 35, ['S0'], ex=['S1a', 'S1c'], tag='choice', alt=1, fx=['The succession favours Shelepin'], was=['New'])
n('S1c', 'Shelest, the Ukrainian', 26, 2, 35, ['S0'], ex=['S1a', 'S1b'], tag='choice', alt=1, fx=['The succession favours Shelest'], was=['New'])
n('S2', 'Kosygin\'s Last Reform', 24.25, 3, 50, ['S1a|S1b|S1c'], tag='lever', fx=['Productivity up'], was=['Plan: Reform the Economy'])
n('S3', 'The Lenin Centenary', 25.75, 3, 35, ['S1a|S1b|S1c'], f='1970.04.22', tag='lever', fx=['Stability up'], was=['New'])
n('S4', 'A Testament to the Party', 25, 4, 50, ['S2', 'S3'], tag='lever', fx=['Khrushchev\'s memoirs and his last report: stability up'], was=['New'])
n('L6', 'Zond Circles the Moon', 18.75, 2, 35, ['L0'], f='1968.09.15', tag='lever', fx=['Zond 5 returns from the Moon (real): research up'], was=['SOV_Khruschev_extended: Expand Zond for Lunar Flyby'])
n('L7', 'Salyut', 18.5, 4, 50, ['L4'], f='1971.04.19', tag='lever', fx=['The first space station (real): research up'], was=['New'])
n('C6', 'Erfurt and Kassel', 22.75, 2, 35, ['C0'], f='1970.03.19', tag='initiative', fx=['The two German states talk: DDR opinion up'], was=['New'])
n('C7', 'The Berlin Agreement', 22.25, 4, 35, ['C4'], f='1971.09.03', tag='initiative', fx=['West Berlin settled: WGR opinion up'], was=['New'])
n('S5', 'Pensions for the Old Guard', 26.75, 3, 35, ['S1a|S1b|S1c'], tag='lever', fx=['Party content'], was=['New'])
START, END = '1964.10.15', '1971.9.11'
ORDER = auto_order(N, START, END)
META = meta('khrushchev_tail_draft.html', 'Khrushchev 1968-71 Branch', 'Khrushchev\'s last years, 1968 to 1971', 'An added branch for SOV_Khruschev_extended, which ran out around 1968.',
            'N. S. Khrushchev · 1968 to 1971', [['Branch', 15]], 'L0', 'Khrushchev dies',
            [['A Man on the Moon', 16, 18.75], ['Coexistence', 20, 22.75], ['Succession', 24, 26.75]], [], 28, rows=6, zones=[['Added branch', 15, 27]])
TABLES = dict(EV=[['1971.09.11', 'Khrushchev dies', 'soviet_leader_change.10', 'IC_scripted_effects']])
