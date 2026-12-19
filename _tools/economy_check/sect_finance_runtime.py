"""Batch 7: build DIR [--disabled] [--human-speed] or check --mode enabled|disabled FRESH.log RELOAD.log.

Start hands-off with -start_tag=VIE in 1949 (day 1 = 23 May); a USA daily counter drives the stages.
Day 1 runs the direct matrix through the production click and eligibility (the bodies the scripted GUI
calls): every paid row at cash -1, 0, price - .00001, exact and + .00001 (PP surplus) and at PP one short,
exact and surplus (cash price + 1); 203/603 also at 9.99999 and 10; stale, wrong-list, alias, inactive,
crushed, integrated, completed, courted, cooldown, bounds, money-flag and same-tick replay cases; the
GUI route for receipt rows 104 and 504. It ends with a paid court (114). Days 2-10 keep PP at 0 so the
AI stays idle while the cooldown (3 days) and the court timer are logged. Day 7 buys 203 so the day-8
HOI4bin checkpoint holds a live cooldown and court timer.
AI: d11 clears the 16 flags, sets 300 PP; cash is logged then pinned to 1000 daily through d39 (funded
window). d41 clears flags again, 300 PP, cash pinned to 1 through d60 (unfunded window). Both windows
re-pin the Cao-Dai list to 202, 203 and 214 daily so each AI pick is a paid row. Fresh ends d61.
Reload the checkpoint as human VIE at human speed: the window opens on Cao-Dai with 100 PP, cash 7.
Stage cash from the console; the daily log reports flags, cash, debt and PP. Reload ends d40.
"""
import argparse
import sys
from decimal import Decimal as D
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules

MARK = 'SFR;'
# row: (PP, price, faction, own loyalty delta)
ROWS = {102: (40, 5, 1, -10), 114: (25, 2, 1, -5), 202: (40, 5, 2, -15), 203: (40, 7, 2, -20), 214: (25, 2, 2, -5),
        303: (40, 10, 3, -20), 314: (25, 2, 3, -5), 402: (35, 5, 4, -8), 403: (40, 10, 4, -25), 414: (25, 2, 4, -5),
        502: (40, 5, 5, -15), 503: (45, 15, 5, -20), 514: (25, 2, 5, -5), 602: (40, 5, 6, -15), 603: (40, 7, 6, -20),
        614: (25, 2, 6, -5)}
FACTIONS = {1: ('binh_xuyen', 'Binh_Xuyen', 1), 2: ('cao_dai', 'Cao_Dai', 2), 3: ('harmonism', 'Harmonism', 3),
            4: ('hoa_hao', 'Hoa_Hao', 4), 5: ('umdc', 'UMDC', 5), 6: ('lien_minh', 'Lien_Minh', 14)}
COURTS = {114, 214, 314, 414, 514, 614}
AI_LIST = (202, 203, 214)
TINY = D('0.00001')
FIELDS = ('elig', 'cash0', 'cash', 'debt0', 'debt', 'rows0', 'rows', 'pp0', 'pp', 'flag', 'recent', 'cost', 'loyalty')
DAY_FIELDS = ('day', 'cash', 'debt', 'rows', 'pp', 'recent', 'court_bx', 'show', 'flags')


def done_flag(row):
    if row in COURTS:
        return f'VIE_Courted_{FACTIONS[ROWS[row][2]][1]}'
    return f'Decision_{row}_Completed'


def builder(row):
    return f'add_{FACTIONS[ROWS[row][2]][0]}_decisions = yes'


def reset(keep=()):
    flags = ' '.join(f'clr_country_flag = {done_flag(r)}' for r in ROWS if r not in keep)
    status = ' '.join(f'clr_country_flag = crushed_{n} clr_country_flag = integrated_{n} '
                      f'set_variable = {{ {v}_Loyalty = 50 }}' for n, v, _ in FACTIONS.values())
    return (f'{flags} {status} clr_country_flag = Recent_VIE_Sect_Decision set_country_flag = activate_sect_menu '
            'set_country_flag = activate_harmonism set_country_flag = activate_lien_minh '
            'clr_country_flag = Five_Money_Requirement_NOT_MET clr_country_flag = Ten_Money_Requirement_NOT_MET '
            'clr_country_flag = Fifteen_Money_Requirement_NOT_MET')


def case(label, row, cash, pp, setup='', display=None, index=None, clicks=1, route=False):
    """One controlled dispatch: reset, stage, record eligibility, click, log."""
    faction = ROWS[row][2] if row in ROWS else row // 100
    display = FACTIONS[faction][2] if display is None else display
    index = row % 100 if index is None else index
    loyalty = FACTIONS[faction][1] + '_Loyalty'
    click = ('if = { limit = { vietnam_sect_paid_row = yes } vietnam_sect_paid_decision_click = yes } '
             'else = { set_country_flag = { flag = Recent_VIE_Sect_Decision days = 3 value = 1 } '
             'vietnam_faction_ui_decision_click = yes }') if route else 'vietnam_sect_paid_decision_click = yes'
    flag = done_flag(row) if row in ROWS else f'Decision_{row}_Completed'
    return (f'{reset()} add_{FACTIONS[faction][0]}_decisions = yes set_variable = {{ FACTION_OVERVIEW_DISPLAY = {display} }} '
            f'set_political_power = {pp} set_variable = {{ currentMoney = {cash} }} {setup} '
            f'set_temp_variable = {{ i = {index} }} set_temp_variable = {{ sfr_e = 0 }} '
            f'if = {{ limit = {{ vietnam_sect_paid_row = yes vietnam_sect_paid_decision_eligible = yes }} '
            f'set_temp_variable = {{ sfr_e = 1 }} }} set_temp_variable = {{ cwic_elective_cost = 0 }} '
            'set_temp_variable = { sfr_c = currentMoney } set_temp_variable = { sfr_d = currentDebt } '
            'set_temp_variable = { sfr_r = debtTotalsArray^num } set_temp_variable = { sfr_p = political_power } '
            + ' '.join([click] * clicks) + ' '
            f'set_temp_variable = {{ sfr_f = 0 }} if = {{ limit = {{ has_country_flag = {flag} }} set_temp_variable = {{ sfr_f = 1 }} }} '
            'set_temp_variable = { sfr_cd = 0 } if = { limit = { has_country_flag = Recent_VIE_Sect_Decision } '
            'set_temp_variable = { sfr_cd = 1 } } '
            f'log = "{MARK}case;{label};{row};[?sfr_e];[?sfr_c|.5];[?currentMoney|.5];[?sfr_d|.5];[?currentDebt|.5];'
            f'[?sfr_r];[?debtTotalsArray^num];[?sfr_p|.3];[?political_power|.3];[?sfr_f];[?sfr_cd];'
            f'[?cwic_elective_cost];[?{loyalty}|.3]"')


def matrix():
    """(label, row, cash, pp, kwargs, expected pass)."""
    cases = []
    for row, (pp, price, _, _) in ROWS.items():
        p = D(price)
        for label, cash in (('neg', -1), ('zero', 0), ('short', p - TINY), ('exact', p), ('above', p + TINY)):
            cases.append((f'{label}', row, cash, pp + 10, {}, cash > p))
        for label, power in (('pp_short', pp - 1), ('pp_exact', pp), ('pp_surplus', pp + 10)):
            cases.append((label, row, p + 1, power, {}, power >= pp))
    for row in (203, 603):
        cases += [('old_short', row, D('9.99999'), 50, {}, True), ('old_exact', row, 10, 50, {}, True)]
    stale = [
        ('completed', 203, {'setup': 'set_country_flag = Decision_203_Completed'}, False),
        ('courted', 214, {'setup': 'set_country_flag = { flag = VIE_Courted_Cao_Dai days = 30 value = 1 }'}, False),
        ('cooldown', 203, {'setup': 'set_country_flag = { flag = Recent_VIE_Sect_Decision days = 3 value = 1 }'}, False),
        ('wrong_faction', 203, {'display': 1}, False),
        ('alias_6', 203, {'display': 6}, True),
        ('alias_13', 203, {'display': 13}, True),
        ('alias_7', 102, {'display': 7}, True),
        ('alias_8', 502, {'display': 8}, True),
        ('alias_12', 403, {'display': 12}, True),
        ('alias_9', 414, {'display': 9}, True),
        ('index_15', 203, {'index': 15}, False),
        ('index_neg', 203, {'index': -1}, False),
        ('no_harmonism', 303, {'setup': 'clr_country_flag = activate_harmonism'}, False),
        ('no_lien_minh', 603, {'setup': 'clr_country_flag = activate_lien_minh'}, False),
        ('crushed', 203, {'setup': 'set_country_flag = crushed_cao_dai'}, False),
        ('integrated_court', 214, {'setup': 'set_country_flag = integrated_cao_dai'}, False),
        ('integrated_project', 203, {'setup': 'set_country_flag = integrated_cao_dai'}, False),
        ('loyalty_zero', 214, {'setup': 'set_variable = { Cao_Dai_Loyalty = 0 }'}, False),
        ('menu_off', 203, {'setup': 'clr_country_flag = activate_sect_menu'}, False),
        ('stale_flag_rich', 203, {'setup': 'set_country_flag = Ten_Money_Requirement_NOT_MET'}, True),
        ('list_changed', 403, {'setup': 'add_hoa_hao_decisions = yes', 'display': 2, 'index': 3}, False),
        ('list_current', 403, {'setup': 'add_hoa_hao_decisions = yes', 'display': 4, 'index': 3}, True),
        ('replay', 203, {'clicks': 2}, True),
        ('replay_court', 214, {'clicks': 2}, True),
        ('gui_route', 203, {'route': True}, True),
        ('gui_route_court', 514, {'route': True}, True),
    ]
    for label, row, kwargs, ok in stale:
        cases.append((label, row, 100, 100, kwargs, ok))
    # Stale money flags cleared at 20 D, then cash removed: the live check refuses.
    cases.append(('stale_flag_poor', 203, 0, 100,
                  {'setup': 'set_variable = { currentMoney = 20 } vietnam_sect_conditions_met_check = yes '
                            'set_variable = { currentMoney = 0 }'}, False))
    return cases


def receipt_cases():
    """Nonpaid neighbours through the GUI route: (label, row, receipt)."""
    return [('receipt', 104, 5), ('receipt', 504, 5)]


def day(d):
    return f'check_variable = {{ global.sfr_day = {d} }}'


def flag_bits():
    bits = ' '.join(f'if = {{ limit = {{ has_country_flag = {done_flag(r)} }} add_to_temp_variable = {{ sfr_bits = {1 << n} }} }}'
                    for n, r in enumerate(sorted(ROWS)))
    return f'set_temp_variable = {{ sfr_bits = 0 }} {bits}'


def day_log(kind):
    return (f'{flag_bits()} set_temp_variable = {{ sfr_cd = 0 }} if = {{ limit = {{ has_country_flag = Recent_VIE_Sect_Decision }} '
            'set_temp_variable = { sfr_cd = 1 } } set_temp_variable = { sfr_ct = 0 } '
            'if = { limit = { has_country_flag = VIE_Courted_Binh_Xuyen } set_temp_variable = { sfr_ct = 1 } } '
            f'log = "{MARK}day;{kind};[?global.sfr_day];[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num];'
            '[?political_power|.3];[?sfr_cd];[?sfr_ct];[?show_vie_sect_gui];[?sfr_bits]"')


def build(directory, disabled, human_speed):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    if not human_speed:
        (out / 'common/defines/zz_sfr.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')
    cases = ' '.join(case(label, row, cash, pp, **kwargs) for label, row, cash, pp, kwargs, _ in matrix())
    cases += ' ' + ' '.join(case(label, row, 100, 100, route=True) for label, row, _ in receipt_cases())
    final = case('final_court', 114, 100, 100)
    # Eligibility only (no click) while the cooldown runs; PP returns to 0 so the AI weight stays 0.
    probe = (f'add_umdc_decisions = yes set_variable = {{ FACTION_OVERVIEW_DISPLAY = 5 }} set_political_power = 100 '
             'set_variable = { currentMoney = 100 } set_temp_variable = { i = 2 } set_temp_variable = { sfr_e = 0 } '
             'if = { limit = { vietnam_sect_paid_decision_eligible = yes } set_temp_variable = { sfr_e = 1 } } '
             f'log = "{MARK}probe;[?global.sfr_day];[?sfr_e]" set_political_power = 0')
    # The checkpoint purchase keeps the day-1 court timer running.
    buy = ('add_cao_dai_decisions = yes set_variable = { FACTION_OVERVIEW_DISPLAY = 2 } set_political_power = 100 '
           'set_variable = { currentMoney = 100 } clr_country_flag = Decision_203_Completed '
           'clr_country_flag = Recent_VIE_Sect_Decision set_temp_variable = { i = 3 } '
           f'vietnam_sect_paid_decision_click = yes log = "{MARK}checkpoint;[?currentMoney|.5];[?political_power|.3]"')
    # The AI windows keep a Cao-Dai list of paid rows only, so every AI pick is a paid row; weights are untouched.
    paid_list = ('clear_array = vietnam_factionalism_decisions_list '
                 + ' '.join(f'add_to_array = {{ vietnam_factionalism_decisions_list = {r} }}' for r in AI_LIST)
                 + ' set_variable = { FACTION_OVERVIEW_DISPLAY = 2 }')
    fresh = f'''
   if = {{ limit = {{ {day(1)} }} {cases} {final} set_political_power = 0 }}
   if = {{ limit = {{ check_variable = {{ global.sfr_day > 1 }} check_variable = {{ global.sfr_day < 11 }} }}
    {probe} }}
   if = {{ limit = {{ {day(7)} }} {buy} set_political_power = 0 }}
   if = {{ limit = {{ {day(11)} }} {reset(keep=(114,))} add_cao_dai_decisions = yes set_variable = {{ FACTION_OVERVIEW_DISPLAY = 2 }}
    set_political_power = 300 set_variable = {{ currentMoney = 1000 }} {paid_list} log = "{MARK}ai;funded" {day_log('ai')} }}
   if = {{ limit = {{ check_variable = {{ global.sfr_day > 11 }} check_variable = {{ global.sfr_day < 40 }} }}
    {day_log('ai')} set_variable = {{ currentMoney = 1000 }} {paid_list} }}
   if = {{ limit = {{ {day(41)} }} {reset(keep=(114,))} set_political_power = 300 set_variable = {{ currentMoney = 1 }}
    {paid_list} log = "{MARK}ai;unfunded" {day_log('ai')} }}
   if = {{ limit = {{ check_variable = {{ global.sfr_day > 41 }} check_variable = {{ global.sfr_day < 61 }} }}
    {day_log('ai')} set_variable = {{ currentMoney = 1 }} {paid_list} }}'''
    human = f'''
   if = {{ limit = {{ NOT = {{ has_global_flag = sfr_human }} }} set_global_flag = sfr_human
    set_variable = {{ show_vie_sect_gui = 1 }} add_cao_dai_decisions = yes set_variable = {{ FACTION_OVERVIEW_DISPLAY = 2 }}
    clr_country_flag = Decision_203_Completed set_political_power = 100 set_variable = {{ currentMoney = 7 }}
    log = "{MARK}human;open" }}'''
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.sfr_day = 1 }}
  if = {{ limit = {{ {day(1)} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}
  }}
  VIE = {{
   if = {{ limit = {{ is_ai = no }} {human} }}
   if = {{ limit = {{ NOT = {{ has_global_flag = sfr_human }} }} {fresh} }}
   {day_log('state')}
  }}
  if = {{ limit = {{ {day(8)} }} set_variable = {{ global.sfr_ckpt = 1 }} }}
  if = {{ limit = {{ NOT = {{ has_global_flag = sfr_human }} {day(61)} }} log = "{MARK}done;fresh" }}
  if = {{ limit = {{ has_global_flag = sfr_human {day(40)} }} log = "{MARK}done;reload" }}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced batch 7 fixture')
    (out / 'common/on_actions/zz_sfr.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_sfr.txt').write_text('last_date = 1951.1.1\ntests = { sfr_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.sfr_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Sect Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def records(path):
    cases, days, other = [], {}, []
    for line in Path(path).read_text(errors='replace').splitlines():
        if MARK not in line:
            continue
        parts = line.split(MARK, 1)[1].split(';')
        if parts[0] == 'case':
            cases.append((parts[1], int(parts[2]), dict(zip(FIELDS, (D(p) for p in parts[3:])))))
        elif parts[0] == 'day':
            row = dict(zip(DAY_FIELDS, (D(p) for p in parts[2:])))
            days.setdefault(parts[1], {})[int(row['day'])] = row
        else:
            other.append(parts)
    return cases, days, other


def check_cases(cases, full, failures):
    expected = [(label, row, ok) for label, row, _, _, _, ok in matrix()]
    expected += [(label, row, None) for label, row, _ in receipt_cases()] + [('final_court', 114, True)]
    seen = [(label, row) for label, row, _ in cases if label != 'checkpoint_buy']
    if seen != [(label, row) for label, row, _ in expected]:
        failures.append(f'direct matrix incomplete: {len(seen)} of {len(expected)} cases logged')
        return
    receipts = dict((row, amount) for _, row, amount in receipt_cases())
    paid = refused = 0
    for (label, row, ok), (_, _, got) in zip(expected, cases):
        name = f'{label} {row}'
        if ok is None:
            want = got['cash0'] + (receipts[row] if full else 0)
            if got['cash'] != want or got['recent'] != 1 or got['debt'] != got['debt0']:
                failures.append(f'{name}: receipt route {got}, expected cash {want} and cooldown')
            continue
        pp, price, _, delta = ROWS[row]
        clicks = 2 if label.startswith('replay') else 1
        if got['elig'] != (1 if ok else 0):
            failures.append(f'{name}: eligibility {got["elig"]}, expected {ok}')
        want_cash = got['cash0'] - price if ok and full else got['cash0']
        want_pp = got['pp0'] - pp if ok else got['pp0']
        want = {'cash': want_cash, 'pp': want_pp, 'flag': 1 if ok else 0, 'recent': 1 if ok else 0,
                'debt': got['debt0'], 'rows': got['rows0'], 'cost': 0,
                'loyalty': D(50 + delta) if ok else (got['loyalty'] if label == 'loyalty_zero' else D(50))}
        if label in ('completed', 'courted'):
            want['flag'] = 1
        if label == 'cooldown':
            want['recent'] = 1
        bad = {k: (got[k], v) for k, v in want.items() if got[k] != v}
        if bad:
            failures.append(f'{name} x{clicks}: {bad} (got, expected)')
        paid += ok
        refused += not ok
    print(f'direct matrix: {paid} paid, {refused} refused, {len(receipt_cases())} receipt routes, '
          f'{"Full" if full else "Disabled"}')


def bits(row):
    return 1 << sorted(ROWS).index(row)


def check_ai(days, full, failures):
    ai = days.get('ai', {})
    funded = {d: r for d, r in ai.items() if d < 40}
    unfunded = {d: r for d, r in ai.items() if d > 40}
    if len(funded) < 25 or len(unfunded) < 18:
        failures.append(f'AI windows incomplete: {len(funded)} funded and {len(unfunded)} unfunded days')
        return
    bought = []
    for window, pin in ((funded, D(1000)), (unfunded, D(1))):
        previous = int(window[min(window)]['flags'])
        for d in sorted(window)[1:]:
            row = window[d]
            flags = int(row['flags'])
            new = [r for r in ROWS if flags & bits(r) and not previous & bits(r)]
            previous = flags
            delta = row['cash'] - pin
            cost = sum(ROWS[r][1] for r in new)
            if pin == 1 and new:
                failures.append(f'AI d{d}: unfunded purchase {new}')
            if row['debt'] != window[min(window)]['debt'] or row['rows'] != window[min(window)]['rows']:
                failures.append(f'AI d{d}: debt or rows moved {row}')
            if not full and delta != 0:
                failures.append(f'AI d{d}: Disabled cash moved by {delta}')
            if full and new and delta not in {-cost + r for r in (0, 5, 6, 10, 11, 12)}:
                failures.append(f'AI d{d}: bought {new} for {cost} but cash moved {delta}')
            bought += [(d, r, delta) for r in new]
    print(f'AI funded window: {len([b for b in bought if b[0] < 40])} paid rows {[(d, r) for d, r, _ in bought]}')


def check(paths, mode):
    (fcases, fdays, fother), (rcases, rdays, rother) = (records(p) for p in paths)
    full = mode == 'enabled'
    failures = []
    if ['mode', mode] not in fother:
        failures.append(f'fresh log is not {mode}')
    for name, other in (('fresh', fother), ('reload', rother)):
        if not any(p[0] == 'done' for p in other):
            failures.append(f'{name}: no completion marker')
    check_cases(fcases, full, failures)
    probes = {int(p[1]): int(p[2]) for p in fother if p[0] == 'probe'}
    print(f'cooldown probe (502 eligibility by day after a d1 purchase): {probes}')
    if probes.get(2) != 0 or probes.get(3) != 0 or probes.get(4) != 1:
        failures.append(f'three-day cooldown not observed: {probes}')
    state = fdays.get('state', {})
    court = next((d for d in sorted(state) if state[d]['court_bx'] == 0), None)
    print(f'fresh court timer (VIE_Courted_Binh_Xuyen from d1) first absent on d{court}')
    if state.get(1, {}).get('court_bx') != 1 or court is None:
        failures.append(f'court timer not observed from day 1 (first absent {court})')
    check_ai(fdays, full, failures)
    reload = rdays.get('state', {})
    if reload:
        first = reload[min(reload)]
        print(f'reload first day d{min(reload)}: {first}')
        if first['recent'] != 1 or first['court_bx'] != 1:
            failures.append(f'reload did not restore cooldown and court timer: {first}')
        expiry = min((d for d, r in reload.items() if r['recent'] == 0), default=None)
        lapse = min((d for d, r in reload.items() if r['court_bx'] == 0), default=None)
        print(f'reload cooldown cleared on d{expiry}; court timer first absent on d{lapse}')
        if lapse != court:
            failures.append(f'reload court expiry d{lapse} differs from fresh d{court}')
    else:
        failures.append('reload: no state log')
    print('\n'.join(failures) or f'check OK ({mode})')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('dir')
    b.add_argument('--disabled', action='store_true')
    b.add_argument('--human-speed', action='store_true')
    c = sub.add_parser('check')
    c.add_argument('--mode', choices=('enabled', 'disabled'), required=True)
    c.add_argument('fresh')
    c.add_argument('reload')
    args = parser.parse_args()
    if args.cmd == 'build':
        build(args.dir, args.disabled, args.human_speed)
        return 0
    return check((args.fresh, args.reload), args.mode)


if __name__ == '__main__':
    sys.exit(main())
