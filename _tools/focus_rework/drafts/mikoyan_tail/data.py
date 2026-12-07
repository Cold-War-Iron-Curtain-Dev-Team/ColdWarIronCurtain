# Mikoyan 1971-1978 (SOV_Mikoyan) ran out around 1975. This branch is added to that tree to reach Baibakov in October 1978.
# Leaders plan: Mikoyan (1971-1978), FP Cooperation; goals: economic reforms, democratic reforms. Then Baibakov (1978-1991).
from kit import new, meta, auto_order
n, N = new()
n('EV0', 'Comrade Mikoyan', 25, 0, 0, tag='event', kind='event', fx=['SOV_Mikoyan'], was=[])
n('C0', 'Cooperation', 21, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s foreign line: trade up'], was=['Plan: FP Cooperation'])
n('C1', 'Nixon in Moscow', 20, 2, 35, ['C0'], f='1972.05.22', tag='initiative', fx=['SALT I signed: USA opinion up'], was=['New'])
n('C2', 'The Grain Deal', 21.5, 2, 35, ['C0'], f='1972.07.08', tag='initiative', fx=['American wheat on credit: food up'], was=['New'])
n('C3', 'Apollo-Soyuz', 20.25, 3, 35, ['C1'], f='1975.07.15', tag='initiative', fx=['People content, USA opinion up'], was=['New'])
n('C4', 'Helsinki with Basket Three', 21.75, 3, 35, ['C1', 'C2'], f='1975.08.01', tag='lever', fx=['Human rights signed and meant: people content, Party irritated'], was=['New'])
n('C5', 'Trade with the Common Market', 20.5, 4, 50, ['C3', 'C4'], tag='initiative', fx=['Trade up'], was=['New'])
n('C6', 'SALT II Negotiated', 21.75, 4, 35, ['C4'], f='1977.09.01', tag='initiative', fx=['USA opinion up'], was=['New'])
n('R0', 'Democratic Reforms', 25, 1, 35, ['EV0'], tag='unlock', fx=['The plan\'s second goal: people content'], was=['Plan: Democratic Reforms'])
n('R1', 'Two Candidates per Seat', 24, 2, 50, ['R0'], tag='lever', fx=['Local soviets elected with a choice: people content, Party irritated'], was=['New'])
n('R2', 'The Helsinki Groups Tolerated', 25.5, 2, 35, ['R0', 'C4'], tag='lever', fx=['People content'], was=['New'])
n('R3', 'Factory Councils', 24.25, 3, 50, ['R1'], tag='lever', fx=['Productivity up'], was=['New'])
n('R4', 'The 1977 Constitution', 25.75, 3, 50, ['R1', 'R2'], f='1977.10.07', tag='lever', fx=['Rights written in: stability up'], was=['New'])
n('R5', 'Economic Reform Commission', 24.5, 4, 50, ['R3', 'R4'], tag='lever', fx=['Baibakov\'s Gosplan reformed: planning speed up'], was=['Plan: Economic Reforms'])
n('R6', 'Baibakov Groomed', 25.75, 4, 35, ['R4'], f='1978.06.01', tag='lever', fx=['Gosplan\'s chairman readied to take over: Party content'], was=['Plan: Nikolai Baibakov'])
n('C7', 'The Vladivostok Accord', 22.75, 2, 35, ['C0'], f='1974.11.23', tag='initiative', fx=['SALT II ceilings agreed with Ford: USA opinion up'], was=['New'])
n('R7', 'Freedom of Emigration', 26.75, 3, 35, ['R2'], tag='lever', fx=['Exit visas without a diploma tax: trade up, Party irritated'], was=['New'])
START, END = '1971.9.11', '1978.10.21'
ORDER = auto_order(N, START, END)
META = meta('mikoyan_tail_draft.html', 'Mikoyan 1975-78 Branch', 'Mikoyan\'s last years, 1975 to 1978', 'An added branch for SOV_Mikoyan, which ran out around 1975.',
            'A. I. Mikoyan · 1975 to 1978', [['Branch', 19]], 'C0', 'Baibakov',
            [['Cooperation', 20, 22.75], ['Democratic Reforms', 24, 26.75]], [], 28, rows=6, zones=[['Added branch', 19, 27]])
TABLES = dict(EV=[['1978.10.21', 'Baibakov', 'soviet_leader_change.11', 'IC_scripted_effects']])
