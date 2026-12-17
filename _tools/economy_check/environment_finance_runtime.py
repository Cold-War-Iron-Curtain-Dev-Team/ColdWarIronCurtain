"""Build and inspect a disposable environment-campaign runtime overlay.

    python _tools/economy_check/environment_finance_runtime.py build DIR [--disabled]
    python _tools/economy_check/environment_finance_runtime.py check --mode enabled FRESH.log RELOAD.log

Run only in an isolated game profile. The overlay changes USA state pollution, cash and PP.
--disabled writes a BOM-free copy of the game rules with the CWIC_economy option bodies swapped.
"""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import environment_finance_census as census

D = Decimal
STEP = D('0.00001')
BOUNDARIES = ('below', 'exact', 'above', 'zero', 'negative')
MARKER = 'EFA;'
CASE_STATE, CAMPAIGN_STATE = 360, 1742
LEDGER_VARS = ('currentMoney', 'currentDebt', 'currentDebtPayments', 'CWIC_fx_reserves',
               'debtTotalsArray^num', 'debtPaymentArray^num', 'debtOwnerArray^num',
               'debtOwnerDomesticStatusArray^num', 'debtInterestArray^num', 'political_power', 'cwic_elective_cost')
LEDGER = ';'.join(f'[?{name}|.5]' for name in LEDGER_VARS)
ARRAYS = ('debtTotalsArray', 'debtPaymentArray', 'debtOwnerArray', 'debtOwnerDomesticStatusArray', 'debtInterestArray')
RULES = 'common/game_rules/00_game_rules.txt'
TIER_POLLUTION = {'disturbed': 150, 'degraded': 250, 'severe': 350, 'catastrophic': 450, 'deadzone': 550}


def rows():
    return [r for r in census.census(census.ORACLE) if r['family'] in ('land', 'water')]


def boundaries(cost):
    return dict(zip(BOUNDARIES, (cost - STEP, cost, cost + STEP, D(0), D(-1))))


def debt_arrays(key, side):
    return '\n'.join(f'for_each_loop = {{ array = {name} index = efa_ix '
                     f'log = "EFA;array;{key};{side};{name};[?efa_ix];[?{name}^efa_ix|.5]" }}' for name in ARRAYS)


def case(phase, row, label, cash, pp=500, running=False):
    """One call of the production effect on the case state; logs ledger, PP and counter around it."""
    family, tier = row['family'], row['tier']
    counter = f'local_{family}_recovery_initiative'
    key = f'{phase};{family};{tier};{label}'
    prepare = f'set_variable = {{ {counter} = 3 }}' if running else f'clear_variable = {counter}'
    return f'''
{CASE_STATE} = {{ set_variable = {{ state{family}pollution = {TIER_POLLUTION[tier]} }} update_pollution_flags_effect = yes {prepare} }}
set_variable = {{ currentMoney = {cash} }} set_political_power = {pp}
set_temp_variable = {{ cwic_elective_cost = 5 }}
log = "EFA;case;{key};before;{LEDGER};[?{CASE_STATE}.{counter}|0]"
{debt_arrays(f'case;{key}', 'before')}
{CASE_STATE} = {{ start_local_{family}_pollution_campaign = yes }}
log = "EFA;case;{key};after;{LEDGER};[?{CASE_STATE}.{counter}|0]"
{debt_arrays(f'case;{key}', 'after')}'''


def matrix(phase):
    chunks = []
    for row in rows():
        for label, cash in boundaries(row['debit_d']).items():
            chunks.append(case(phase, row, label, cash))
        above = row['debit_d'] + STEP
        chunks.append(case(phase, row, 'running', above, running=True))
        chunks.append(case(phase, row, 'pp_exact', above, pp=int(row['pp'])))
    return ''.join(chunks) + f'\nlog = "EFA;matrix_done;{phase}"\n'


def campaign_log(kind):
    return (f'log = "EFA;tick;{kind};[GetDateText];[?{CAMPAIGN_STATE}.local_land_recovery_initiative|0];'
            f'[?{CAMPAIGN_STATE}.local_water_recovery_initiative|0]"')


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
    (out / 'common/defines/zz_efa.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n',
                                                   encoding='utf-8')
    (out / 'common/on_actions/zz_efa_accept.txt').write_text(f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.efa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.efa_day = 1 }} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "EFA;mode;disabled" }} else = {{ log = "EFA;mode;enabled" }}
   set_variable = {{ efa_cash0 = currentMoney }}
   {matrix('fresh')}
   {CAMPAIGN_STATE} = {{ set_variable = {{ statelandpollution = 250 }} set_variable = {{ statewaterpollution = 250 }}
    update_pollution_flags_effect = yes clear_variable = local_land_recovery_initiative clear_variable = local_water_recovery_initiative }}
   set_variable = {{ currentMoney = 100 }} set_political_power = 500
   {CAMPAIGN_STATE} = {{ start_local_land_pollution_campaign = yes start_local_water_pollution_campaign = yes }}
   set_variable = {{ currentMoney = efa_cash0 }} set_political_power = 100
   set_variable = {{ global.efa_last = {CAMPAIGN_STATE}.local_land_recovery_initiative }}
   {campaign_log('start')}
  }}
  if = {{ limit = {{ check_variable = {{ global.efa_day = 2 }} }} set_variable = {{ global.efa_ckpt = 1 }} log = "EFA;checkpoint;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.efa_day = 3 }} }} set_variable = {{ global.efa_ckpt = 2 }} }}
  if = {{ limit = {{ check_variable = {{ global.efa_day = 5 }} }} set_variable = {{ efa_cash0 = currentMoney }} {matrix('post')} set_variable = {{ currentMoney = efa_cash0 }} set_political_power = 100 }}
  if = {{ limit = {{ NOT = {{ check_variable = {{ {CAMPAIGN_STATE}.local_land_recovery_initiative = global.efa_last }} }} }}
   set_variable = {{ global.efa_last = {CAMPAIGN_STATE}.local_land_recovery_initiative }}
   {campaign_log('change')}
  }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "EFA;gdp;USA;[GetDateText];[?cwic_gdp_monthly|.5]" }}
  if = {{ limit = {{ date > 1949.10.1 date < 1949.10.3 }} log = "EFA;done;[GetDateText]" }}
 }} }}
}}
''', encoding='utf-8')
    (out / 'tests/zz_efa_accept.txt').write_text('''last_date = 1950.1.1
tests = { efa_checkpoint = { success = { always = no } fail = { check_variable = { global.efa_ckpt = 1 } } } }
''', encoding='utf-8')
    (out / 'descriptor.mod').write_text('name="Environment Finance Acceptance"\nsupported_version="1.20.*"\n'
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
            arrays.setdefault(tuple(parts[2:side]), {}).setdefault(parts[side], []).append(tuple(parts[side + 1:]))
        elif kind == 'tick':
            ticks.append(parts[1:])
        else:
            marks[tuple(parts)] += 1
    return pairs, arrays, marks, ticks


def check(paths, mode):
    table = {(r['family'], r['tier']): r for r in rows()}
    failures, total = [], 0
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
            for (family, tier), row in table.items():
                for label in BOUNDARIES + ('running', 'pp_exact'):
                    key = (phase, family, tier, label)
                    if key not in pairs:
                        failures.append(f'{path}: missing {key}')
                        continue
                    pair = pairs[key]
                    if set(pair) != {'before', 'after'}:
                        failures.append(f'{path}: incomplete {key}')
                        continue
                    before, after = pair['before'], pair['after']
                    paid = label == 'above'
                    cost, pp = row['debit_d'], row['pp']
                    start_cash = boundaries(cost).get(label, cost + STEP)
                    start_pp = pp if label == 'pp_exact' else D(500)
                    start_counter = D(3) if label == 'running' else D(0)
                    if (before[0], before[9], before[11]) != (start_cash, start_pp, start_counter):
                        failures.append(f'{path}: {key} wrong setup {before}')
                    cash = before[0] - (cost if paid and mode == 'enabled' else 0)
                    expected = (cash, before[9] - (pp if paid else 0), D(12) if paid else start_counter)
                    if (after[0], after[9], after[11]) != expected:
                        failures.append(f'{path}: {key} cash/PP/counter {after[0]}/{after[9]}/{after[11]}, expected {expected}')
                    if before[1:9] != after[1:9]:
                        failures.append(f'{path}: {key} debt, payments, FX or array counts changed')
                    prechecked = label in ('running', 'pp_exact')
                    if after[10] != (before[10] if prechecked else 0):
                        failures.append(f'{path}: {key} elective cost {before[10]} -> {after[10]}'
                                        + (' (precheck must not reach payment)' if prechecked else ''))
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
        if mode == 'enabled' and index and counters[0] != 11:
            failures.append(f'{path}: reload did not continue the saved campaign: {counters}')
    print(f'cases: {total}')
    print('\n'.join(failures[:100]) or f'environment finance runtime check OK ({mode})')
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
