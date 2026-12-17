"""Build and inspect a disposable, in-engine special-project Finance acceptance overlay.

    python _tools/economy_check/special_project_runtime.py build DIR
    python _tools/economy_check/special_project_runtime.py check --mode enabled FRESH.log RELOAD.log

The overlay adds a fast USA/SOV fixture project that lists every paid generic complication,
re-hosts the four paid project-reward options verbatim, and resolves each one on the running
program at the five cash boundaries with complete_prototype_reward_option. It also watches
natural AI resolutions and writes a checkpoint for a binary save. Use it only in an isolated
scratch profile with the Gotterdammerung DLC active.
"""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import special_project_census as census  # noqa: E402

MARKER = 'SPA;'
LEDGER_VARS = ('currentMoney', 'currentDebt', 'currentDebtPayments', 'CWIC_fx_reserves', 'debtTotalsArray^num',
               'debtPaymentArray^num', 'debtOwnerArray^num', 'debtOwnerDomesticStatusArray^num',
               'debtInterestArray^num', 'political_power', 'stability', 'cwic_elective_cost')
LEDGER = ';'.join(f'[?{name}|.5]' for name in LEDGER_VARS)
CASH, DEBT, PP, STABILITY, TEMP = 0, 1, 9, 10, 11
DEBT_STATE = range(1, 9)
D = Decimal
STEP = D('0.00001')
BOUNDARIES = ('below', 'exact', 'above', 'zero', 'negative')
COMPULSORY = 'sp_ev_sov_n1_design_a'
WATCH_COST = D('0.2')
WATCH_CASH = {1: '0.19999', 2: '0.2', 3: '0.20001', 4: '0', 0: '-1'}


def tables():
    rows = census.census(None)
    cx = [r for r in rows if r['file'] == census.COMPLICATIONS and r['class'] == 'elective_funded']
    exceptions = {r['option']: r for r in rows if r['file'] == census.PROJECTS and r['money_lines']}
    if len(cx) != 395 or len(exceptions) != 4:
        raise ValueError(f'expected 395 complications and 4 project options, found {len(cx)} and {len(exceptions)}')
    return cx, exceptions


def boundary_cash(cost):
    return dict(zip(BOUNDARIES, (cost - STEP, cost, cost + STEP, D(0), D(-1))))


def option_text(source, token):
    start = source.index('iteration_output', source.index(f'token = {token}'))
    depth = 0
    for end in range(source.index('{', start), len(source)):
        depth += {'{': 1, '}': -1}.get(source[end], 0)
        if depth == 0:
            return source[start:end + 1]
    raise ValueError(f'unbalanced option {token}')


def watch(option, extra=''):
    return f'''set_temp_variable = {{ fa_ai = 0 }}
if = {{ limit = {{ is_ai = yes }} set_temp_variable = {{ fa_ai = 1 }} }}
log = "SPA;nat;{option};[THIS.GetTag];[GetDateText];[?fa_ai];[?global.fa_day];{LEDGER}"
{extra}'''


def forced(phase, reward, option, case, cash, pp=None):
    setpp = f'set_political_power = {pp}\n' if pp is not None else ''
    return f'''set_variable = {{ currentMoney = {cash} }}
{setpp}log = "SPA;f;{phase};{reward};{case};0;{LEDGER}"
sp:fa_fixture_project = {{ complete_prototype_reward_option = {{ prototype_reward = {reward} prototype_reward_option = {option} }} }}
log = "SPA;f;{phase};{reward};{case};1;{LEDGER}"
'''


def matrix(phase, cx, exceptions):
    body = ''
    for r in cx:
        for case, cash in boundary_cash(r['money_d']).items():
            body += forced(phase, r['reward'], r['option'], case, cash)
    for token, r in exceptions.items():
        for case, cash in boundary_cash(r['money_d']).items():
            body += forced(phase, f'fa_x_{token}', f'fa_x_{token}_a', case, cash, 500)
    body += forced(phase, 'sp_cwic_space_cx_1001', 'sp_cwic_space_cx_1001_a', 'repeat1', 1)
    body += f'''log = "SPA;f;{phase};sp_cwic_space_cx_1001;repeat2;0;{LEDGER}"
sp:fa_fixture_project = {{ complete_prototype_reward_option = {{ prototype_reward = sp_cwic_space_cx_1001 prototype_reward_option = sp_cwic_space_cx_1001_a }} }}
log = "SPA;f;{phase};sp_cwic_space_cx_1001;repeat2;1;{LEDGER}"
'''
    body += forced(phase, 'sp_cwic_space_cx_1001', 'sp_cwic_space_cx_1001_b', 'pp_low', 1, 10)
    body += forced(phase, 'fa_legacy', 'fa_legacy_spend', 'legacy_short', '0.1')
    body += forced(phase, 'fa_legacy', 'fa_legacy_grant', 'legacy_grant', 1)
    return body + f'set_variable = {{ currentMoney = 50 }}\nset_political_power = 500\nlog = "SPA;matrix_done;{phase}"\n'


def build(directory):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/script_constants', 'common/special_projects/projects', 'common/on_actions', 'tests'):
        (out / sub).mkdir(parents=True)
    cx, exceptions = tables()
    cases = '\n'.join(f'if = {{ limit = {{ check_variable = {{ fa_k = {k} }} }} set_variable = {{ currentMoney = {cash} }} }}'
                      for k, cash in WATCH_CASH.items())
    nat_a = watch('a', f'''add_to_variable = {{ fa_na = 1 }}
set_temp_variable = {{ fa_k = fa_na }}
modulo_temp_variable = {{ fa_k = 5 }}
{cases}
''') + f'''log = "SPA;nat_before;a;[THIS.GetTag];[?fa_k];{LEDGER}"
custom_effect_tooltip = cwic_space_costs_0_2_tt
custom_effect_tooltip = cwic_space_unfunded_setback_low_tt
hidden_effect = {{ set_temp_variable = {{ cwic_elective_cost = {WATCH_COST} }} cwic_space_pay_complication = yes }}
log = "SPA;nat_after;a;[THIS.GetTag];[?fa_k];[?cwic_elective_paid];{LEDGER}"
set_variable = {{ currentMoney = 50 }}
'''
    uniques = f'''		fa_watch = {{
			fire_only_once = no
			force_reward_if_available = yes
			threshold = {{ min = 0 max = 100 }}
			weight = {{ base = 1000 }}
			option = {{ token = fa_watch_a iteration_output = {{ country_effects = {{
{nat_a} }} }} }}
			option = {{ token = fa_watch_b iteration_output = {{ country_effects = {{
{watch('b', 'add_political_power = -25' + chr(10))} }} }} }}
			option = {{ token = fa_watch_c default = yes iteration_output = {{ country_effects = {{
{watch('c', 'FROM = { add_project_progress_ratio = constant:sp_progress.loss.low }' + chr(10))} }} }} }}
		}}
		fa_legacy = {{
			fire_only_once = no
			threshold = {{ min = 0 max = 100 }}
			weight = {{ base = 0 }}
			option = {{ token = fa_legacy_spend iteration_output = {{ country_effects = {{ set_temp_variable = {{ money_change_temp = -0.2 }} cwic_change_money = yes }} }} }}
			option = {{ token = fa_legacy_grant iteration_output = {{ country_effects = {{ set_temp_variable = {{ money_change_temp = 0.25 }} cwic_change_money = yes }} }} }}
		}}
'''
    source = census.read(None, census.PROJECTS)
    for token in exceptions:
        uniques += f'''		fa_x_{token} = {{
			fire_only_once = no
			threshold = {{ min = 0 max = 100 }}
			weight = {{ base = 0 }}
			option = {{ token = fa_x_{token}_a {option_text(source, token)} }}
			option = {{ token = fa_x_{token}_z default = yes iteration_output = {{ country_effects = {{ log = "SPA;x_default" }} }} }}
		}}
'''
    generic = '\n'.join(f'\t\t{r["reward"]}' for r in cx)
    (out / 'common/script_constants/zz_fa_constants.txt').write_text('''fa_sp_complexity = {
    schema = { any_key = yes data = { { key = min data = int } { key = max data = int } } }
    fast = { min = 5 max = 5 }
}
''', encoding='utf-8')
    (out / 'common/special_projects/projects/zz_fa_fixture.txt').write_text(f'''fa_fixture_project = {{
	specialization = specialization_space
	allowed = {{ OR = {{ tag = USA tag = SOV }} }}
	prototype_time = 1
	complexity = fa_sp_complexity.fast
	breakthrough_cost = {{ specialization_space = 0 }}
	ai_will_do = {{ base = 1000 }}
	empty_reward_weight = {{ base = 0 }}
	project_output = {{ country_effects = {{ log = "SPA;complete;[THIS.GetTag];[GetDateText]" }} }}
	unique_prototype_rewards = {{
{uniques}	}}
	generic_prototype_rewards = {{
{generic}
	}}
}}
''', encoding='utf-8')
    (out / 'common/on_actions/zz_fa_accept.txt').write_text(f'''on_actions = {{
	on_daily_USA = {{
		effect = {{
			add_to_variable = {{ global.fa_day = 1 }}
			if = {{ limit = {{ check_variable = {{ global.fa_day = 1 }} }}
				if = {{ limit = {{ cwic_economy_disabled = yes }} log = "SPA;mode;disabled" }} else = {{ log = "SPA;mode;enabled" }}
				if = {{ limit = {{ has_dlc = "Gotterdammerung" }} log = "SPA;dlc;yes" }} else = {{ log = "SPA;dlc;no" }}
			}}
			every_country = {{
				limit = {{ OR = {{ tag = USA tag = SOV }} }}
				if = {{
					limit = {{ is_special_project_being_researched = sp:fa_fixture_project NOT = {{ has_country_flag = fa_started }} }}
					set_country_flag = fa_started
					log = "SPA;started;[THIS.GetTag];[GetDateText];[?global.fa_day]"
				}}
				if = {{
					limit = {{ has_country_flag = fa_started NOT = {{ has_country_flag = fa_matrix }} is_special_project_being_researched = sp:fa_fixture_project }}
					set_country_flag = fa_matrix
					set_variable = {{ fa_m = global.fa_day }}
					if = {{ limit = {{ tag = USA }} {matrix('fresh', cx, exceptions)} }}
				}}
				if = {{
					limit = {{ tag = USA has_country_flag = fa_matrix }}
					set_temp_variable = {{ fa_since = global.fa_day }}
					subtract_from_temp_variable = {{ fa_since = fa_m }}
					if = {{ limit = {{ check_variable = {{ fa_since = 3 }} }} set_variable = {{ global.fa_ckpt = 1 }} log = "SPA;checkpoint;[GetDateText]" }}
					if = {{ limit = {{ check_variable = {{ fa_since = 4 }} }} set_variable = {{ global.fa_ckpt = 2 }} }}
					if = {{ limit = {{ check_variable = {{ fa_since = 6 }} is_special_project_being_researched = sp:fa_fixture_project }} log = "SPA;post;[GetDateText]" {matrix('post', cx, exceptions)} }}
					if = {{ limit = {{ check_variable = {{ fa_since = 40 }} }} log = "SPA;done;[GetDateText]" }}
				}}
			}}
			if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "SPA;gdp;USA;[GetDateText];[?cwic_gdp_monthly|.5]" }}
			if = {{ limit = {{ check_variable = {{ global.fa_day = 500 }} NOT = {{ has_country_flag = fa_matrix }} }} log = "SPA;never" log = "SPA;done" }}
		}}
	}}
}}
''', encoding='utf-8')
    (out / 'tests/zz_fa_accept.txt').write_text('''last_date = 1951.1.1
tests = {
	fa_checkpoint = {
		success = { always = no }
		fail = { check_variable = { global.fa_ckpt = 1 } }
	}
}
''', encoding='utf-8')
    print(out)


def numbers(fields):
    return [D(value.replace(',', '')) for value in fields]


def parse(path):
    lines = [line.split(MARKER, 1)[1].rstrip('\n').split(';')
             for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines() if MARKER in line]
    forced_rows, natural, picks, markers = {}, [], Counter(), Counter()
    pending = {}
    for parts in lines:
        kind = parts[0]
        if kind == 'f':
            phase, reward, case, side = parts[1:5]
            forced_rows.setdefault((phase, reward, case), [None, None])[int(side)] = numbers(parts[5:])
        elif kind == 'nat':
            picks[(parts[2], parts[1], parts[4])] += 1
        elif kind == 'nat_before':
            pending[parts[2]] = (int(parts[3]), numbers(parts[4:]))
        elif kind == 'nat_after':
            k, before = pending.pop(parts[2])
            natural.append((parts[2], k, int(parts[4]), before, numbers(parts[5:])))
        else:
            markers[';'.join(parts[:2]) if kind in ('mode', 'dlc', 'matrix_done') else kind] += 1
    return forced_rows, natural, picks, markers


def expected(reward, case, before, mode, costs):
    """Return the expected ledger after one forced resolution, or None for a free-form check."""
    after = list(before)
    after[TEMP] = D(0)
    enabled = mode == 'enabled'
    if reward == 'sp_cwic_space_cx_1001' and case.startswith('repeat'):
        after[CASH] -= costs[reward] if enabled else 0
    elif case == 'pp_low':
        after[PP] -= 25
    elif case == 'legacy_short':
        if enabled:
            after[CASH], after[DEBT] = D(0), before[DEBT] + D('0.2') - before[CASH]
            return after, 'borrow'
    elif case == 'legacy_grant':
        after[CASH] += D('0.25') if enabled else 0
    elif reward == f'fa_x_{COMPULSORY}':
        cost = costs[reward]
        if enabled and before[CASH] >= cost:
            after[CASH] -= cost
        elif enabled:
            after[CASH], after[DEBT] = D(0), before[DEBT] + cost - before[CASH]
            return after, 'borrow'
    else:
        paid = case == 'above'
        if paid and enabled:
            after[CASH] -= costs[reward]
        if reward == 'fa_x_sp_ev_sov_n1_failures_a' and not paid:
            after[PP] += 50
        if reward == 'fa_x_sp_ev_usa_apollo13_a' and paid:
            return after, 'stability_up'
    return after, ''


def compare_ledger(label, before, after, want, special, failures):
    for index, name in enumerate(LEDGER_VARS):
        if index == STABILITY and special == 'stability_up':
            if not after[index] >= before[index] or (before[index] < 1 and after[index] == before[index]):
                failures.append(f'{label}: stability {before[index]} -> {after[index]}, expected a rise')
            continue
        if special == 'borrow' and index in DEBT_STATE and index != DEBT:
            grew = after[index] >= before[index] if index == 2 else after[index] == before[index] + (1 if index > 3 else 0)
            if not grew:
                failures.append(f'{label}: {name} {before[index]} -> {after[index]} after borrowing')
            continue
        if after[index] != want[index]:
            failures.append(f'{label}: {name} {before[index]} -> {after[index]}, expected {want[index]}')


def check(paths, mode):
    cx, exceptions = tables()
    costs = {r['reward']: r['money_d'] for r in cx}
    costs.update({f'fa_x_{token}': r['money_d'] for token, r in exceptions.items()})
    expected_keys = {(reward, case) for reward in costs for case in BOUNDARIES}
    expected_keys |= {('sp_cwic_space_cx_1001', 'repeat1'), ('sp_cwic_space_cx_1001', 'repeat2'),
                      ('sp_cwic_space_cx_1001', 'pp_low'), ('fa_legacy', 'legacy_short'), ('fa_legacy', 'legacy_grant')}
    failures, total = [], Counter()
    for index, path in enumerate(paths):
        forced_rows, natural, picks, markers = parse(path)
        reload = index > 0
        if not reload and (markers[f'mode;{mode}'] != 1 or markers['dlc;yes'] != 1):
            failures.append(f'{path}: missing mode {mode} or active Gotterdammerung marker')
        phases = ('post',) if reload else ('fresh', 'post')
        if reload and (markers['started'] or markers['matrix_done;fresh']):
            failures.append(f'{path}: reload repeated the fixture start or fresh matrix')
        for phase in phases:
            if markers[f'matrix_done;{phase}'] != 1:
                failures.append(f'{path}: {phase} matrix did not finish once')
            keys = {(reward, case) for p, reward, case in forced_rows if p == phase}
            if keys != expected_keys:
                failures.append(f'{path}: {phase} matrix covers {len(keys)} of {len(expected_keys)} cases')
        for (phase, reward, case), (before, after) in forced_rows.items():
            label = f'{path}:{phase}:{reward}:{case}'
            if before is None or after is None:
                failures.append(f'{label}: incomplete before/after pair')
                continue
            want, special = expected(reward, case, before, mode, costs)
            compare_ledger(label, before, after, want, special, failures)
            total['forced'] += 1
        for tag, k, paid, before, after in natural:
            label = f'{path}:natural:{tag}:k{k}'
            if paid != (k == 3):
                failures.append(f'{label}: paid {paid} at cash {WATCH_CASH[k]}')
            want = list(before)
            want[TEMP] = D(0)
            if paid and mode == 'enabled':
                want[CASH] -= WATCH_COST
            compare_ledger(label, before, after, want, '', failures)
            total[f'natural_k{k}'] += 1
        for (tag, option, ai), count in sorted(picks.items()):
            print(f'{Path(path).name}: {tag} ai={ai} option {option}: {count}')
    print(f'forced resolutions {total["forced"]}; natural paid-path cases '
          + ', '.join(f'{k}={total[k]}' for k in sorted(total) if k.startswith('natural')))
    print('\n'.join(failures[:50]) or f'special-project runtime check OK ({mode})')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    b = subs.add_parser('build')
    b.add_argument('directory')
    c = subs.add_parser('check')
    c.add_argument('--mode', required=True, choices=('enabled', 'disabled'))
    c.add_argument('logs', nargs='+')
    args = parser.parse_args()
    try:
        if args.command == 'build':
            build(args.directory)
            return 0
        return int(check(args.logs, args.mode))
    except (OSError, ValueError, InvalidOperation, KeyError) as exc:
        print(f'ERROR {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
