"""Batch 3: build DIR [--disabled] [--human-speed] or check --mode enabled|disabled FRESH.log RELOAD.log.

Start hands-off USA in 1949 (23 May). Day 1 fires the migrated, repeatable FIN90.2 (2 D, paying option
first, AI 70/30) to AI countries holding -1, 0, exactly 2 and 2.00001 D, and USA80.5 (20 D, paying
option second, no weights) to AI countries at 20 and 20.00001. Reload the day-eight checkpoint as human
USA at human speed and answer by hand:
  h1  FIN90.60 fires at .50001 D (preview the paying option b); h2 cash drops to exactly .5: click b
      (stale answer, must take option a's outcome without posting);
  h3  FIN90.60 fires again at .50001: click b (paid once);
  h4  CIA_ETH.18 fires at 50.00001: click a (paid once; ETH receives CIA_ETH.19's 50 D grant);
  h5  FIN90.2 fires at 2.00001, cash drops to exactly 2 from h6; leave it to time out (13 days): the
      timeout must take option b without posting.
Leave it running to h20, past the June close.
"""
import argparse
import re
import sys
from decimal import Decimal as D
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules

MARK = 'EFR;'
FIN_VARS = '[?FIN_90S_DEPRESSION_SEVERITY|.5];[?FIN_90S_COALITION_SUPPORT|.5];[?FIN_90S_ALIGNMENT|.5]'
STATE = ('[?global.efr_day];[?global.efr_h];[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num];'
         '[?political_power|.5];' + FIN_VARS + ';[?sdiFunds|.5];[?efr_demoscene]')
# AI tag: (event, cash)
AI = {'CAN': ('FIN90.2', '-1'), 'MEX': ('FIN90.2', '0'), 'BRA': ('FIN90.2', '2'), 'ARG': ('FIN90.2', '2.00001'),
      'CHL': ('FIN90.2', '2.00001'), 'PER': ('FIN90.2', '2.00001'), 'COL': ('FIN90.2', '2.00001'),
      'SWE': ('USA80.5', '20'), 'NOR': ('USA80.5', '20.00001'), 'DEN': ('USA80.5', '20.00001'),
      'FIN': ('USA80.5', '20.00001')}
FIN_SETUP = ('set_variable = { FIN_90S_DEPRESSION_SEVERITY = 50 } set_variable = { FIN_90S_COALITION_SUPPORT = 50 } '
             'set_variable = { FIN_90S_ALIGNMENT = 50 } set_variable = { sdiFunds = 0 }')
DEMOSCENE = ('set_variable = { efr_demoscene = 0 } if = { limit = { has_country_flag = FIN90_state_supported_demoscene } '
             'set_variable = { efr_demoscene = 1 } }')


def log(tag, kind):
    return f'{tag} = {{ {DEMOSCENE} log = "{MARK}{kind};{tag};{STATE}" }}'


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
        (out / 'common/defines/zz_efr.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')
    day1 = ' '.join(f'{tag} = {{ {FIN_SETUP} set_variable = {{ currentMoney = {cash} }} country_event = {event} }}'
                    for tag, (event, cash) in AI.items())
    watch = ' '.join(log(tag, 'ai') for tag in AI)
    human = f'''
   add_to_variable = {{ global.efr_h = 1 }}
   {log('USA', 'human')} ETH = {{ log = "{MARK}eth;[?global.efr_h];[?currentMoney|.5];[?currentDebt|.5]" }}
   if = {{ limit = {{ check_variable = {{ global.efr_h = 1 }} }} {log('USA', 'restored')} {FIN_SETUP} set_political_power = 500
    set_variable = {{ currentMoney = 0.50001 }} country_event = FIN90.60 }}
   if = {{ limit = {{ check_variable = {{ global.efr_h = 2 }} }} set_variable = {{ currentMoney = 0.5 }} }}
   if = {{ limit = {{ check_variable = {{ global.efr_h = 3 }} }} clr_country_flag = FIN90_state_supported_demoscene
    set_variable = {{ currentMoney = 0.50001 }} country_event = FIN90.60 }}
   if = {{ limit = {{ check_variable = {{ global.efr_h = 4 }} }} set_variable = {{ currentMoney = 50.00001 }}
    country_event = CIA_ETH.18 }}
   if = {{ limit = {{ check_variable = {{ global.efr_h = 5 }} }} set_variable = {{ currentMoney = 2.00001 }}
    country_event = FIN90.2 }}
   if = {{ limit = {{ check_variable = {{ global.efr_h > 5 }} }} set_variable = {{ currentMoney = 2 }} }}
   if = {{ limit = {{ check_variable = {{ global.efr_h = 20 }} }} log = "{MARK}done;reload" }}'''
    actions = f'''on_actions = {{
 on_startup = {{ effect = {{ USA = {{ set_variable = {{ currentMoney = 0 }} }} }} }}
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.efr_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.efr_day = 1 }} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}
   {day1}
  }}
  if = {{ limit = {{ check_variable = {{ global.efr_day < 9 }} }} {watch} }}
  if = {{ limit = {{ check_variable = {{ global.efr_day = 8 }} }} set_variable = {{ global.efr_ckpt = 1 }} }}
  if = {{ limit = {{ is_ai = no }} {human} }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "{MARK}close;[GetDateText]" }}
  if = {{ limit = {{ is_ai = yes check_variable = {{ global.efr_day = 11 }} }} log = "{MARK}done;fresh" }}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced batch 3 fixture')
    (out / 'common/on_actions/zz_efr.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_efr.txt').write_text('last_date = 1950.1.1\ntests = { efr_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.efr_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Event Option Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


FIELDS = ('day', 'h', 'cash', 'debt', 'rows', 'pp', 'severity', 'coalition', 'alignment', 'sdi', 'demoscene')


def records(path):
    out = []
    for line in Path(path).read_text(errors='replace').splitlines():
        if MARK not in line:
            continue
        parts = line.split(MARK, 1)[1].split(';')
        if parts[0] in ('ai', 'human', 'restored'):
            out.append((parts[0], parts[1], dict(zip(FIELDS, (D(p) for p in parts[2:])))))
        else:
            out.append((parts[0], parts[1] if len(parts) > 1 else '', parts[2:]))
    return out


def check(paths, mode):
    fresh, reload = (records(p) for p in paths)
    failures = []
    full = mode == 'enabled'
    if ('mode', mode, []) not in fresh:
        failures.append(f'fresh log is not {mode}')
    for name, rec in (('fresh', fresh), ('reload', reload)):
        if not any(r[0] == 'done' for r in rec):
            failures.append(f'{name}: no completion marker')
    ai = {}
    for kind, tag, row in fresh:
        if kind == 'ai':
            ai.setdefault(tag, []).append(row)
    for tag, (event, cash) in AI.items():
        rows = ai.get(tag, [])
        if len(rows) < 2:
            failures.append(f'{tag}: no AI observations')
            continue
        start, end = rows[0], rows[-1]
        price = D('2') if event == 'FIN90.2' else D('20')
        paid = (end['coalition'] == 54) if event == 'FIN90.2' else (end['sdi'] == 0)
        if end['debt'] != start['debt'] or end['rows'] != start['rows']:
            failures.append(f'{tag}: debt or rows changed')
        if D(cash) <= price and paid:
            failures.append(f'{tag}: took the paying option at {cash}')
        want = (D(cash) - price if full else D(cash)) if paid else D(cash)
        if end['cash'] != want:
            failures.append(f'{tag}: cash {end["cash"]} != {want} ({"paid" if paid else "free"})')
        if not paid and event == 'FIN90.2' and end['alignment'] != 42:
            failures.append(f'{tag}: free FIN90.2 outcome missing')
    surplus = [t for t, (e, c) in AI.items() if D(c) > (2 if e == 'FIN90.2' else 20)]
    paid_ai = [t for t in surplus if ai.get(t) and (ai[t][-1]['coalition'] == 54 if AI[t][0] == 'FIN90.2'
                                                     else ai[t][-1]['sdi'] == 0)]
    human = {r['h']: r for kind, _, r in reload if kind == 'human'}
    eth = {D(tag): D(p[0]) for kind, tag, p in reload if kind == 'eth'}
    try:
        stale, paid60, cia, after = human[D(3)], human[D(4)], human[D(5)], human[D(20)]
        if not (stale['demoscene'] == 0 and stale['severity'] == 48 and stale['coalition'] == 50
                and stale['cash'] == D('.5')):
            failures.append(f'h2: stale FIN90.60 click did not take option a without posting: {stale}')
        if not (paid60['demoscene'] == 1 and paid60['severity'] == 44 and paid60['coalition'] == 53
                and paid60['cash'] == (D('.00001') if full else D('.50001'))):
            failures.append(f'h3: paid FIN90.60 click wrong: {paid60}')
        if cia['cash'] != (D('.00001') if full else D('50.00001')):
            failures.append(f'h4: CIA_ETH.18 cash {cia["cash"]}')
        if full and eth.get(D(5), 0) - eth.get(D(4), 0) != 50:
            failures.append(f'h4: ETH did not receive 50 once: {eth.get(D(4))} -> {eth.get(D(5))}')
        if not (after['alignment'] == 42 and after['coalition'] == 53 and after['cash'] == 2):
            failures.append(f'FIN90.2 timeout did not take option b without posting: {after}')
        closed = [r for h, r in human.items() if h > 1]
        if len({(r['debt'], r['rows']) for r in closed}) != 1:
            failures.append('human debt or rows changed after the June close')
    except KeyError as missing:
        failures.append(f'missing human tick {missing}')
    print(f'AI surplus answers that paid: {paid_ai}')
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
