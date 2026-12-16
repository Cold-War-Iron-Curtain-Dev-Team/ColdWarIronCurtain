"""Build and inspect a disposable, in-engine Finance acceptance overlay.

    python _tools/economy_check/finance_runtime.py build DIR
    python _tools/economy_check/finance_runtime.py check --mode enabled FRESH.log RELOAD.log

The overlay mutates DDR and must only be used in an isolated scratch profile.
"""
import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import sys

MARKER = 'CWIC_FIN_ACCEPT;'
FIELDS = ('cash', 'debt', 'payment', 'fx', 'totals_n', 'totals_0', 'payments_n',
          'payments_0', 'owners_n', 'owners_0', 'status_n', 'status_0',
          'interest_n', 'interest_0', 'pp', 'stability', 'pop', 'deck_n',
          'deck_0', 'decisions_n', 'decision_0', 'selected', 'modifier', 'bop', 'preview')
EXPRESSIONS = ('currentMoney', 'currentDebt', 'currentDebtPayments', 'CWIC_fx_reserves',
               'debtTotalsArray^num', 'debtTotalsArray^0', 'debtPaymentArray^num',
               'debtPaymentArray^0', 'debtOwnerArray^num', 'debtOwnerArray^0',
               'debtOwnerDomesticStatusArray^num', 'debtOwnerDomesticStatusArray^0',
               'debtInterestArray^num', 'debtInterestArray^0', 'political_power',
               'stability', 'party_popularity@communism', 'CURRENT_GDR_CARD_DECK^num',
               'CURRENT_GDR_CARD_DECK^0', 'ddr_current_card_decisions^num',
               'ddr_current_card_decisions^0', 'GDR_CURRENT_CARD_VALUE', 'fin_accept_modifier',
               'fin_accept_bop', 'fin_accept_preview_now')


def snap(case, phase):
    values = ';'.join(f'[?{v}|.5]' for v in EXPRESSIONS)
    return f'''set_temp_variable = {{ fin_accept_modifier = 0 }}
if = {{ limit = {{ has_dynamic_modifier = {{ modifier = gdr_african_education_program_modifier }} }} set_temp_variable = {{ fin_accept_modifier = 1 }} }}
set_temp_variable = {{ fin_accept_bop = 2 }}
if = {{ limit = {{ power_balance_value = {{ id = GDR_Government_Support value > -0.00001 }} power_balance_value = {{ id = GDR_Government_Support value < 0.00001 }} }} set_temp_variable = {{ fin_accept_bop = 0 }} }}
if = {{ limit = {{ power_balance_value = {{ id = GDR_Government_Support value > 0.03999 }} power_balance_value = {{ id = GDR_Government_Support value < 0.04001 }} }} set_temp_variable = {{ fin_accept_bop = 1 }} }}
set_temp_variable = {{ i = 0 }}
set_temp_variable = {{ fin_accept_preview_now = 0 }}
if = {{ limit = {{ gdr_card_decision_enabled = yes }} set_temp_variable = {{ fin_accept_preview_now = 1 }} }}
log = "{MARKER}row;{case};{phase};{values}"
'''


def prep(cash='1', pp=True):
    return f'''set_variable = {{ currentMoney = {cash} }}
set_variable = {{ CWIC_fx_reserves = 91 }}
set_variable = {{ currentDebt = 7 }}
set_variable = {{ currentDebtPayments = 0.2 }}
clear_array = debtTotalsArray
clear_array = debtPaymentArray
clear_array = debtOwnerArray
clear_array = debtOwnerDomesticStatusArray
clear_array = debtInterestArray
add_to_array = {{ debtTotalsArray = 7 }}
add_to_array = {{ debtPaymentArray = 0.2 }}
add_to_array = {{ debtOwnerArray = 1 }}
add_to_array = {{ debtOwnerDomesticStatusArray = 2 }}
add_to_array = {{ debtInterestArray = 0.05 }}
set_variable = {{ show_gdr_gui = 1 }}
set_variable = {{ DDR_Map_View = 0 }}
set_variable = {{ GDR_CURRENT_CARD_VALUE = 1 }}
clear_array = CURRENT_GDR_CARD_DECK
add_to_array = {{ CURRENT_GDR_CARD_DECK = 1 }}
add_card_id_1_decisions = yes
set_temp_variable = {{ i = 0 }}
remove_dynamic_modifier = {{ modifier = gdr_african_education_program_modifier }}
add_power_balance_value = {{ id = GDR_Government_Support value = -2 }}
add_power_balance_value = {{ id = GDR_Government_Support value = 1 }}
set_political_power = {500 if pp else 15}
'''


def action(case, before='', after='', setup='', index=0):
    return setup + before + snap(case, 'before') + f'''set_temp_variable = {{ i = {index} }}
gdr_card_state_pseudo_decision_effect = yes
''' + snap(case, 'after') + after


def build(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    for sub in ('events', 'common/on_actions', 'tests'):
        (directory / sub).mkdir(parents=True, exist_ok=True)
    cases = [
        action('below', setup=prep('0.09999')),
        action('exact', setup=prep('0.10000')),
        action('above', setup=prep('0.10001')),
        action('zero', setup=prep('0')),
        action('negative', setup=prep('-1')),
        action('poor', setup=prep('0.05')),
        action('pp', setup=prep('1', False)),
        action('wrong', setup=prep(), before='set_variable = { GDR_CURRENT_CARD_VALUE = 2 }\n'),
        action('missing_hand', setup=prep(), before='clear_array = CURRENT_GDR_CARD_DECK\nadd_to_array = { CURRENT_GDR_CARD_DECK = -1 }\n'),
        action('hidden', setup=prep(), before='set_variable = { show_gdr_gui = 0 }\n'),
        action('map', setup=prep(), before='set_variable = { DDR_Map_View = 1 }\n'),
        action('stale', setup=prep('1'), before='set_variable = { fin_accept_preview = 0 }\nif = { limit = { gdr_card_decision_enabled = yes } set_variable = { fin_accept_preview = 1 } }\nlog = "CWIC_FIN_ACCEPT;preview;[?fin_accept_preview|.0]"\nset_variable = { currentMoney = 0.05 }\n'),
        action('retry', before='set_variable = { currentMoney = 1 }\n'),
        action('success', setup=prep()),
        action('duplicate', after=snap('native_reward', 'before') + '''add_stability = 0.01
add_popularity = { ideology = communism popularity = 0.01 }
''' + snap('native_reward', 'after')),
        action('repeat', setup=prep()),
        action('nonpilot', setup=prep(), index=2),
    ]
    direct = prep('0') + snap('mandatory', 'before') + '''set_variable = { ReserveMaxBorrowable = 10 }
set_variable = { ReserveCurrentInterestRate = 5 }
set_temp_variable = { money_change_temp = -0.5 }
cwic_change_money = yes
''' + snap('mandatory', 'after') + '''set_variable = { currentMoney = 1 }
''' + snap('api', 'before') + '''set_temp_variable = { cwic_elective_cost = 0.1 }
cwic_try_elective_spend = yes
log = "CWIC_FIN_ACCEPT;api;first;[?currentMoney|.5];[?cwic_elective_cost|.5];[?cwic_elective_paid|.5]"
cwic_try_elective_spend = yes
log = "CWIC_FIN_ACCEPT;api;again;[?currentMoney|.5];[?cwic_elective_cost|.5];[?cwic_elective_paid|.5]"
set_temp_variable = { cwic_elective_cost = 2 }
cwic_try_elective_spend = yes
log = "CWIC_FIN_ACCEPT;api;poor;[?currentMoney|.5];[?cwic_elective_cost|.5];[?cwic_elective_paid|.5]"
''' + snap('api', 'after') + '''set_variable = { currentMoney = 1 }
''' + snap('grant', 'before') + '''set_temp_variable = { money_change_temp = 0.25 }
cwic_change_money = yes
log = "CWIC_FIN_ACCEPT;grant;[?currentMoney|.5]"
''' + snap('grant', 'after')
    legacy = prep('0.1') + snap('legacy_exact', 'before') + '''set_temp_variable = { money_change_temp = -0.1 }
cwic_change_money = yes
''' + snap('legacy_exact', 'after')
    fresh = '''if = { limit = { cwic_economy_disabled = yes } log = "CWIC_FIN_ACCEPT;mode;disabled" }
else = { log = "CWIC_FIN_ACCEPT;mode;enabled" }
if = { limit = { is_ai = yes } log = "CWIC_FIN_ACCEPT;actor;[THIS.GetTag];[GetDateText];ai" }
else = { log = "CWIC_FIN_ACCEPT;actor;[THIS.GetTag];[GetDateText];human" }
''' + '\n'.join(cases) + '\n' + direct + legacy + action('pre_save', setup=prep()) + '''
set_variable = { fin_accept_reload_ready = 1 }
log = "CWIC_FIN_ACCEPT;fresh_done"
'''
    reload = action('reload_duplicate') + action('reload', setup=prep()) + 'log = "CWIC_FIN_ACCEPT;reload_done"\n'
    events = f'''add_namespace = cwic_fin_accept
country_event = {{
 id = cwic_fin_accept.1
 hidden = yes
 is_triggered_only = yes
 immediate = {{
{fresh}
 }}
}}
country_event = {{
 id = cwic_fin_accept.2
 hidden = yes
 is_triggered_only = yes
 immediate = {{
{reload}
 }}
}}
'''
    hooks = '''on_actions = {
 on_daily_USA = {
  effect = {
   add_to_variable = { global.fin_accept_day = 1 }
   if = { limit = { check_variable = { global.fin_accept_day = 1 } country_exists = DDR } DDR = { country_event = { id = cwic_fin_accept.1 } } }
   if = { limit = { check_variable = { global.fin_accept_day = 4 } country_exists = DDR } DDR = { country_event = { id = cwic_fin_accept.2 } } }
  }
 }
}
'''
    tests = '''last_date = 1950.1.1
tests = {
 finance_checkpoint = {
  success = { always = no }
  fail = { check_variable = { global.fin_accept_day = 2 } }
 }
}
'''
    (directory / 'events/cwic_finance_acceptance.txt').write_text(events, encoding='utf-8')
    (directory / 'common/on_actions/cwic_finance_acceptance.txt').write_text(hooks, encoding='utf-8')
    (directory / 'tests/cwic_finance_acceptance.txt').write_text(tests, encoding='utf-8')
    print(directory)


def parse(paths):
    rows, api, markers, grants, modes, previews = {}, {}, [], [], [], []
    actors = []
    for path in paths:
        for line in Path(path).read_text(encoding='utf-8-sig', errors='replace').splitlines():
            if MARKER not in line:
                continue
            pieces = line.split(MARKER, 1)[1].split(';')
            kind = pieces[0]
            if kind == 'row':
                if len(pieces) != 3 + len(FIELDS):
                    raise ValueError(f'{path}: malformed row: {line}')
                key = tuple(pieces[1:3])
                if key in rows:
                    raise ValueError(f'duplicate row {key}')
                rows[key] = dict(zip(FIELDS, (Decimal(x.replace(',', '')) for x in pieces[3:])))
            elif kind == 'api':
                if len(pieces) != 5 or pieces[1] in api:
                    raise ValueError(f'{path}: malformed or duplicate API row')
                api[pieces[1]] = tuple(Decimal(x.replace(',', '')) for x in pieces[2:])
            elif kind == 'grant':
                grants.append(Decimal(pieces[1].replace(',', '')))
            elif kind == 'mode':
                modes.append(pieces[1])
            elif kind == 'preview':
                previews.append(Decimal(pieces[1]))
            elif kind == 'actor':
                actors.append(pieces[1:])
            elif kind in ('fresh_done', 'reload_done'):
                markers.append(kind)
            else:
                raise ValueError(f'{path}: unknown marker {kind}')
    return rows, api, markers, grants, modes, previews, actors


def check(paths, mode):
    rows, api, markers, grants, modes, previews, actors = parse(paths)
    failures = []
    if len(paths) != 2:
        failures.append('require separate fresh and reload log segments')
    else:
        first = Path(paths[0]).read_text(encoding='utf-8-sig', errors='replace')
        second = Path(paths[1]).read_text(encoding='utf-8-sig', errors='replace')
        if MARKER + 'fresh_done' not in first or MARKER + 'reload_done' in first or MARKER + 'reload_done' not in second or MARKER + 'fresh_done' in second:
            failures.append('fresh and reload markers not separated by log segment')
    if len(actors) != 1 or actors[0][0] != 'DDR' or actors[0][-1] not in ('ai', 'human'):
        failures.append(f'unexpected actor: {actors}')
    else:
        print('actor:', ';'.join(actors[0]))
    if modes != [mode]:
        failures.append(f'game rule mode {modes}, expected {mode}')
    if previews != [Decimal(1)]:
        failures.append(f'stale preview was not eligible: {previews}')
    rejects = ('below', 'exact', 'zero', 'negative', 'poor', 'pp', 'wrong', 'missing_hand', 'hidden', 'map', 'stale', 'duplicate', 'reload_duplicate')
    accepts = ('above', 'retry', 'success', 'repeat', 'pre_save', 'reload')
    if markers != ['fresh_done', 'reload_done']:
        failures.append(f'incomplete or duplicate markers: {markers}')
    for case in rejects + accepts:
        before, after = rows.get((case, 'before')), rows.get((case, 'after'))
        if before is None or after is None:
            failures.append(f'{case}: missing before/after')
            continue
        if case in rejects:
            for field in FIELDS:
                if before[field] != after[field]:
                    failures.append(f'{case}: {field} changed {before[field]} -> {after[field]}')
        else:
            for field in FIELDS[1:14]:
                if before[field] != after[field]:
                    failures.append(f'{case}: {field} changed')
            expected_cash = before['cash'] - (Decimal('.1') if mode == 'enabled' else 0)
            if after['cash'] != expected_cash:
                failures.append(f'{case}: cash {after["cash"]} expected {expected_cash}')
            if after['pp'] != before['pp'] - 15:
                failures.append(f'{case}: PP did not decrease by 15')
            if after['modifier'] != 1 or before['modifier'] != 0:
                failures.append(f'{case}: modifier not applied')
            if before['bop'] != 0 or after['bop'] != 1:
                failures.append(f'{case}: government support was not 0 -> 0.04')
            if after['stability'] <= before['stability'] or after['pop'] <= before['pop']:
                failures.append(f'{case}: stability/popularity did not increase')
            if after['decisions_n'] != 0 or after['selected'] != -1 or after['deck_0'] != -1:
                failures.append(f'{case}: card not consumed')
    control_before, control_after = rows.get(('native_reward', 'before')), rows.get(('native_reward', 'after'))
    success_before, success_after = rows.get(('success', 'before')), rows.get(('success', 'after'))
    if not all((control_before, control_after, success_before, success_after)):
        failures.append('native reward control: missing snapshot')
    else:
        for field in ('stability', 'pop'):
            native = control_after[field] - control_before[field]
            actual = success_after[field] - success_before[field]
            if actual != native:
                failures.append(f'native reward control: {field} delta {native}, pilot {actual}')
    for case, cash in (('below', '.09999'), ('exact', '.10000'), ('above', '.10001')):
        row = rows.get((case, 'before'))
        if row is None or row['cash'] != Decimal(cash):
            failures.append(f'{case}: opening cash was not {cash}')
    for case, expected in (('below', 0), ('exact', 0), ('above', 1), ('pp', 0)):
        row = rows.get((case, 'before'))
        if row is not None and row['preview'] != expected:
            failures.append(f'{case}: preview {row["preview"]}, expected {expected}')
    if rows.get(('pp', 'before'), {}).get('pp') != 15:
        failures.append('PP boundary setup did not reach exactly 15')
    saved, loaded = rows.get(('pre_save', 'after')), rows.get(('reload_duplicate', 'before'))
    if saved and loaded:
        for field in ('modifier', 'deck_n', 'deck_0', 'decisions_n', 'selected', 'totals_n', 'totals_0', 'payments_n', 'payments_0', 'owners_n', 'owners_0', 'status_n', 'status_0', 'interest_n', 'interest_0'):
            if saved[field] != loaded[field]:
                failures.append(f'reload: persisted {field} changed')
    before, after = rows.get(('nonpilot', 'before')), rows.get(('nonpilot', 'after'))
    if before is None or after is None or after['pp'] != before['pp'] - 15 or after['cash'] != before['cash'] or after['selected'] != -1:
        failures.append('nonpilot: legacy card 3 cost or consumption differs')
    before, after = rows.get(('legacy_exact', 'before')), rows.get(('legacy_exact', 'after'))
    if before is None or after is None:
        failures.append('legacy exact: missing before/after')
    else:
        expected = Decimal(0) if mode == 'enabled' else before['cash']
        if after['cash'] != expected or after['debt'] != before['debt'] or after['totals_n'] != before['totals_n'] or after['fx'] != before['fx']:
            failures.append('legacy exact: unexpected cash, debt or FX')
    before, after = rows.get(('mandatory', 'before')), rows.get(('mandatory', 'after'))
    if before is None or after is None:
        failures.append('mandatory: missing before/after')
    elif mode == 'enabled':
        if after['debt'] != before['debt'] + Decimal('.5'):
            failures.append('mandatory: expected 0.5 principal')
        for field in ('totals_n', 'payments_n', 'owners_n', 'status_n', 'interest_n'):
            if after[field] != before[field] + 1:
                failures.append(f'mandatory: {field} did not grow by one')
        for field in ('totals_0', 'payments_0', 'owners_0', 'status_0', 'interest_0', 'fx'):
            if before[field] != after[field]:
                failures.append(f'mandatory: existing {field} changed')
    elif any(before[field] != after[field] for field in FIELDS):
        failures.append('mandatory: Disabled changed state')
    for case in ('api', 'grant'):
        before, after = rows.get((case, 'before')), rows.get((case, 'after'))
        if before is None or after is None:
            failures.append(f'{case}: missing financial snapshots')
        elif any(before[field] != after[field] for field in FIELDS[1:14]):
            failures.append(f'{case}: debt schedule or FX changed')
    expected_first = Decimal('.9') if mode == 'enabled' else Decimal('1')
    expected_api = {'first': (expected_first, Decimal(0), Decimal(1)),
                    'again': (expected_first, Decimal(0), Decimal(0)),
                    'poor': (expected_first, Decimal(0), Decimal(0))}
    if api != expected_api:
        failures.append(f'API rows {api}, expected {expected_api}')
    if grants != [Decimal('1.25') if mode == 'enabled' else Decimal('1')]:
        failures.append(f'grant {grants}')
    for failure in failures:
        print('FAIL', failure)
    if not failures:
        print(f'PASS {mode}: {len(rejects)} rejected, {len(accepts)} accepted, API and grant; reload marker present')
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
    except (OSError, ValueError, InvalidOperation) as exc:
        print(f'ERROR {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
