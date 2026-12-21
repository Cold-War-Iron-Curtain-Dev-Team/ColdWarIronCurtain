"""Build and inspect a disposable religion-campaign runtime overlay.

    python _tools/economy_check/religion_finance_runtime.py build DIR [--disabled]
    python _tools/economy_check/religion_finance_runtime.py check --mode enabled FRESH.log RELOAD.log

Run only in an isolated game profile. The overlay changes USA cash, PP and ideas, Canada's sphere,
and state categories, HDI and missions. --disabled writes a BOM-free copy of the game rules with
the CWIC_economy option bodies swapped.
"""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import religion_finance_census as census

D = Decimal
STEP = D('0.00001')
MARKER = 'RFA;'
CASE_STATE, SPHERE_STATE, CAMPAIGN_STATE = 360, 1610, 1742
RULES = 'common/game_rules/00_game_rules.txt'
CELLS = (('rural', '0.2', D(10), D('0.5')), ('city', '0.5', D(34), D('1.8')),
         ('megalopolis', '0.98', D('168.75'), D(9)))
BOUNDARIES = ('below', 'exact', 'above', 'zero', 'negative')
REFUSALS = ('pp_exact', 'running', 'bad_selection', 'stale_price', 'lost_entry')
LEDGER_VARS = ('currentMoney', 'currentDebt', 'currentDebtPayments', 'CWIC_fx_reserves',
               'debtTotalsArray^num', 'debtPaymentArray^num', 'debtOwnerArray^num',
               'debtOwnerDomesticStatusArray^num', 'debtInterestArray^num', 'political_power', 'cwic_elective_cost',
               'pros_cost_money', 'pros_cost_pp', 'current_missionary_options_selected', 'religion_conversion_open')
LEDGER = ';'.join(f'[?USA.{name}|.5]' for name in LEDGER_VARS)
OWNER = '[?CAN.currentMoney|.5];[?CAN.currentDebt|.5];[?CAN.political_power|.3]'
ARRAYS = ('debtTotalsArray', 'debtPaymentArray', 'debtOwnerArray', 'debtOwnerDomesticStatusArray', 'debtInterestArray')
CASH, PP, COST, STORED_D, SELECTED, OPEN = 0, 9, 10, 11, 13, 14


def boundaries(cost):
    return dict(zip(BOUNDARIES, (cost - STEP, cost, cost + STEP, D(0), D(-1))))


def debt_arrays(key, side):
    return '\n'.join(f'for_each_loop = {{ array = USA.{name} index = rfa_ix '
                     f'log = "RFA;array;{key};{side};{name};[?rfa_ix];[?USA.{name}^rfa_ix|.5]" }}' for name in ARRAYS)


def case(phase, cell, label, state=CASE_STATE):
    """One confirm on a prepared state: stored price from the production price effect, then finalize."""
    category, hdi, pp_price, d_price = cell
    key = f'{phase};{category};{label}'
    cash = boundaries(d_price).get(label, d_price + STEP)
    pp = pp_price if label == 'pp_exact' else 500
    mission = 3 if label == 'running' else 0
    selected = 21 if label == 'bad_selection' else 1
    prepare = f'{state} = {{ set_state_category = {category} set_variable = {{ State_HDI = {hdi} }} ' \
              f'set_variable = {{ ReligionChristianityCatholicMission = {mission} }} ' \
              f'ROOT = {{ set_variable = {{ religion_conversion_state = PREV }} }} religion_proselytization_cost = yes }}'
    stale = f'set_variable = {{ pros_cost_money = {d_price - D("0.1")} }}' if label == 'stale_price' else ''
    entry = 'add_ideas = policy_religion_temp_3' if label == 'lost_entry' else ''
    return f'''
{prepare}
add_all_missionary_options = yes set_variable = {{ current_missionary_options_selected = {selected} }}
set_variable = {{ religion_conversion_open = 1 }} {stale} {entry}
set_variable = {{ currentMoney = {cash} }} set_political_power = {pp} set_temp_variable = {{ cwic_elective_cost = 5 }}
log = "RFA;case;{key};before;{LEDGER};[?{state}.ReligionChristianityCatholicMission|0];{OWNER}"
{debt_arrays(key, 'before')}
finalize_religion_campaign_effect = yes
log = "RFA;case;{key};after;{LEDGER};[?{state}.ReligionChristianityCatholicMission|0];{OWNER}"
{debt_arrays(key, 'after')}
remove_ideas = policy_religion_temp_3'''


def matrix(phase):
    chunks = [case(phase, cell, label) for cell in CELLS for label in BOUNDARIES + REFUSALS]
    chunks.append(case(phase, CELLS[0], 'sphere', SPHERE_STATE))
    return ''.join(chunks) + f'\nlog = "RFA;matrix_done;{phase}"\n'


def campaign_log(kind):
    return f'log = "RFA;tick;{kind};[GetDateText];[?{CAMPAIGN_STATE}.ReligionChristianityCatholicMission|0]"'


def build(directory, disabled):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    mod = Path(__file__).resolve().parents[2] / census.MOD
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((mod / bookmark).read_bytes())
    rules = (mod / RULES).read_bytes()
    if rules.startswith(b'\xef\xbb\xbf'):
        raise ValueError('game rules unexpectedly carry a BOM')
    if disabled:
        text = rules.decode('ascii')
        full = ('default = {\r\n\t\tname = FULL\r\n\t\ttext = "RULE_OPTION_CWIC_ECONOMY_FULL"\r\n'
                '\t\tdesc = "RULE_CWIC_ECONOMY_FULL_DESC"\r\n\t}')
        off = ('option = {\r\n\t\tname = DISABLED\r\n\t\ttext = "RULE_OPTION_CWIC_DISABLED"\r\n'
               '\t\tdesc = "RULE_CWIC_ECONOMY_DISABLED_DESC"\r\n\t\tallow_achievements = no\r\n\t}')
        if text.count(full + '\r\n\t' + off) != 1:
            raise ValueError('CWIC_economy rule bodies not found exactly once')
        text = text.replace(full + '\r\n\t' + off,
                            'default = ' + off[len('option = '):] + '\r\n\toption = ' + full[len('default = '):])
        rules = text.encode('ascii')
    (out / RULES).write_bytes(rules)
    (out / 'common/defines/zz_rfa.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n',
                                                   encoding='utf-8')
    (out / 'common/on_actions/zz_rfa_accept.txt').write_text(f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.rfa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.rfa_day = 1 }} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "RFA;mode;disabled" }} else = {{ log = "RFA;mode;enabled" }}
   CAN = {{ set_variable = {{ Sphere_Leader = USA.id }} }}
   remove_ideas = policy_religion_temp_3
   set_variable = {{ rfa_cash0 = currentMoney }}
   {matrix('fresh')}
   {CAMPAIGN_STATE} = {{ clear_variable = ReligionChristianityCatholicMission ROOT = {{ set_variable = {{ religion_conversion_state = PREV }} }} religion_proselytization_cost = yes }}
   add_all_missionary_options = yes set_variable = {{ current_missionary_options_selected = 1 }}
   set_variable = {{ currentMoney = 100 }} set_political_power = 500
   finalize_religion_campaign_effect = yes
   set_variable = {{ currentMoney = rfa_cash0 }} set_political_power = 100
   set_variable = {{ global.rfa_last = {CAMPAIGN_STATE}.ReligionChristianityCatholicMission }}
   {campaign_log('start')}
  }}
  if = {{ limit = {{ check_variable = {{ global.rfa_day = 2 }} }} set_variable = {{ global.rfa_ckpt = 1 }} log = "RFA;checkpoint;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.rfa_day = 3 }} }} set_variable = {{ global.rfa_ckpt = 2 }} }}
  if = {{ limit = {{ check_variable = {{ global.rfa_day = 5 }} }} set_variable = {{ rfa_cash0 = currentMoney }} {matrix('post')} set_variable = {{ currentMoney = rfa_cash0 }} set_political_power = 100 }}
  if = {{ limit = {{ NOT = {{ check_variable = {{ {CAMPAIGN_STATE}.ReligionChristianityCatholicMission = global.rfa_last }} }} }}
   set_variable = {{ global.rfa_last = {CAMPAIGN_STATE}.ReligionChristianityCatholicMission }}
   {campaign_log('change')}
  }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "RFA;gdp;USA;[GetDateText];[?cwic_gdp_monthly|.5]" }}
  if = {{ limit = {{ date > 1949.8.1 date < 1949.8.3 }} log = "RFA;done;[GetDateText]" }}
 }} }}
}}
''', encoding='utf-8')
    (out / 'tests/zz_rfa_accept.txt').write_text('''last_date = 1950.1.1
tests = { rfa_checkpoint = { success = { always = no } fail = { check_variable = { global.rfa_ckpt = 1 } } } }
''', encoding='utf-8')
    (out / 'descriptor.mod').write_text('name="Religion Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n', encoding='utf-8')
    print(out.resolve())


def parse_log(path):
    pairs, arrays, marks, ticks = {}, {}, Counter(), []
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if MARKER not in line:
            continue
        parts = line.split(MARKER, 1)[1].split(';')
        kind = parts[0]
        if kind == 'case':
            side = parts.index('before') if 'before' in parts else parts.index('after')
            pair = pairs.setdefault(tuple(parts[1:side]), {})
            if parts[side] in pair:
                raise ValueError(f'{path}: duplicate case {parts[1:side]} {parts[side]}')
            pair[parts[side]] = [D(v.replace(',', '')) for v in parts[side + 1:]]
        elif kind == 'array':
            side = parts.index('before') if 'before' in parts else parts.index('after')
            arrays.setdefault(tuple(parts[1:side]), {}).setdefault(parts[side], []).append(tuple(parts[side + 1:]))
        elif kind == 'tick':
            ticks.append(parts[1:])
        else:
            marks[tuple(parts)] += 1
    return pairs, arrays, marks, ticks


def expected(label, cell, before, mode):
    """Expected after-row values for one case: cash, PP, cost, stored D, selection, open, mission."""
    _, _, pp_price, d_price = cell
    paid = label in ('above', 'sphere')
    prechecked = label in REFUSALS
    return (before[CASH] - (d_price if paid and mode == 'enabled' else 0),
            before[PP] - (pp_price if paid else 0),
            before[COST] if prechecked else D(0),
            d_price if label == 'stale_price' else before[STORED_D],
            D(0) if paid else before[SELECTED],
            D(0) if paid else before[OPEN],
            D(12) if paid else before[15])


def check(paths, mode):
    failures, total = [], 0
    labels = [(cell, label) for cell in CELLS for label in BOUNDARIES + REFUSALS] + [(CELLS[0], 'sphere')]
    for index, path in enumerate(paths):
        pairs, arrays, marks, ticks = parse_log(path)
        phases = ('post',) if index else ('fresh', 'post')
        if not index and marks['mode', mode] != 1:
            failures.append(f'{path}: missing mode {mode}')
        if index and (any(k[0] == 'fresh' for k in pairs) or marks['mode', mode]):
            failures.append(f'{path}: fresh campaign repeated during reload')
        for phase in phases:
            if marks['matrix_done', phase] != 1:
                failures.append(f'{path}: missing {phase} matrix')
            for cell, label in labels:
                key = (phase, cell[0], label)
                pair = pairs.get(key, {})
                if set(pair) != {'before', 'after'}:
                    failures.append(f'{path}: missing or incomplete {key}')
                    continue
                before, after = pair['before'], pair['after']
                setup = (boundaries(cell[3]).get(label, cell[3] + STEP), cell[2] if label == 'pp_exact' else D(500),
                         cell[3] - D('0.1') if label == 'stale_price' else cell[3], D(3) if label == 'running' else D(0))
                if (before[CASH], before[PP], before[STORED_D], before[15]) != setup:
                    failures.append(f'{path}: {key} wrong setup {before}')
                got = (after[CASH], after[PP], after[COST], after[STORED_D], after[SELECTED], after[OPEN], after[15])
                want = expected(label, cell, before, mode)
                if got != want:
                    failures.append(f'{path}: {key} cash/PP/cost/stored/selected/open/mission {got}, expected {want}')
                if before[1:9] != after[1:9] or before[16:] != after[16:]:
                    failures.append(f'{path}: {key} debt, payments, FX, array counts or owner ledger changed')
                snapshot = arrays.get(key, {})
                if snapshot.get('before', []) != snapshot.get('after', []) or \
                        len(snapshot.get('before', [])) != sum(before[4:9]):
                    failures.append(f'{path}: {key} debt array entries changed or incomplete')
                total += 1
        counters = [D(t[2]) for t in ticks if t[0] in ('start', 'change')]
        if (not counters and not (index and mode == 'disabled')) or counters != sorted(counters, reverse=True):
            failures.append(f'{path}: campaign counter missing or not decreasing: {counters}')
        if mode == 'disabled' and any(c != 12 for c in counters):
            failures.append(f'{path}: Disabled campaign counter moved: {counters}')
        if mode == 'enabled' and index and (not counters or counters[0] != 11):
            failures.append(f'{path}: reload did not continue the saved campaign: {counters}')
        if not index and mode == 'enabled' and (not counters or counters[0] != 12):
            failures.append(f'{path}: campaign did not start at 12: {counters}')
    print(f'cases: {total}')
    print('\n'.join(failures[:100]) or f'religion finance runtime check OK ({mode})')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    build_parser = sub.add_parser('build')
    build_parser.add_argument('directory')
    build_parser.add_argument('--disabled', action='store_true')
    check_parser = sub.add_parser('check')
    check_parser.add_argument('--mode', required=True, choices=('enabled', 'disabled'))
    check_parser.add_argument('logs', nargs=2, metavar=('FRESH', 'RELOAD'))
    args = parser.parse_args()
    try:
        if args.command == 'build':
            build(args.directory, args.disabled)
            return 0
        return int(check(args.logs, args.mode))
    except (OSError, ValueError, InvalidOperation, KeyError) as exc:
        print(f'ERROR {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
