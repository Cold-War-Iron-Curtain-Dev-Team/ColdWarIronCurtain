"""Batch 5: build DIR [--disabled] [--human-speed] or check --mode enabled|disabled FRESH.log RELOAD.log.

Start hands-off as SOV in 1949 (day 1 = 23 May). The day-12 checkpoint (3 June) falls after the June close and
before any batch 5 event fires; the three events are fire_only_once, so the fresh run and the reload each
fire them once. Fresh, day 14, AI answers at exactly the cheapest price, so every paying option is hidden:
  sov_jvs.5 to SOV at 10 D (b: +5 D, Dalian to PRC), KMT_50s_Mainland.25 to CHI at 190 D (c: +50 D) and
  Ollenhauer57.4 to WGR at 5 D (a: +10 D, BGS performance).
Reload the checkpoint as human SOV at human speed (h counts days after the reload):
  h1   sov_jvs.5 fires at 45.00001 D: pause, hover a (cost line, green), click a: paid once.
  h5   KMT_50s_Mainland.25 fires to SOV at 190.00001 D; h6 cash drops to exactly 190: pause, click a
       (stale answer): no post, the c outcome (+50 D in Full), education unchanged.
  h10  Ollenhauer57.4 fires to SOV at exactly 5 D: hover it (b hidden), leave it to time out (13 days):
       option a without posting the debit (+10 D in Full).
Leave it running past h24. SOV's unchanged sov_jvs.4 may also fire and post 30 D in that window.
"""
import argparse
import sys
from decimal import Decimal as D
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules

MARK = 'RER;'
CHECKPOINT, AI_DAY = 12, 14
STATE = ('[?global.rer_day];[?global.rer_h];[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num];'
         '[?rer_dalian];[?rer_610];[?education_level_value|.5];[?WGR_BGS_factor_var|.5]')
FIELDS = ('day', 'h', 'cash', 'debt', 'rows', 'dalian', 'owner', 'education', 'bgs')
# AI tag: (event, cash at firing, receiving option's grant)
AI = {'SOV': ('sov_jvs.5', '10', 5), 'CHI': ('KMT_50s_Mainland.25', '190', 50), 'WGR': ('Ollenhauer57.4', '5', 10)}
MARKERS = ('set_variable = { rer_dalian = 0 } if = { limit = { has_country_flag = SOV_Dalian_Administered } '
           'set_variable = { rer_dalian = 1 } } set_variable = { rer_610 = 0 } '
           'if = { limit = { 610 = { is_owned_by = MAN } } set_variable = { rer_610 = 1 } } '
           'if = { limit = { 610 = { is_owned_by = PRC } } set_variable = { rer_610 = 2 } } '
           'if = { limit = { 610 = { is_owned_by = SOV } } set_variable = { rer_610 = 3 } }')


def log(tag, kind):
    return f'{tag} = {{ {MARKERS} log = "{MARK}{kind};{tag};{STATE}" }}'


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
        (out / 'common/defines/zz_rer.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')
    fire = ' '.join(f'{tag} = {{ set_variable = {{ currentMoney = {cash} }} {log(tag, "fired")} country_event = {event} }}'
                    for tag, (event, cash, _) in AI.items())
    watch = ' '.join(log(tag, 'ai') for tag in AI)

    def at(h, body):
        return f'if = {{ limit = {{ check_variable = {{ global.rer_h = {h} }} }} {body} }}'
    human = ' '.join((
        'add_to_variable = { global.rer_h = 1 }', log('SOV', 'human'),
        at(1, 'set_variable = { currentMoney = 45.00001 } country_event = sov_jvs.5'),
        at(5, 'set_variable = { currentMoney = 190.00001 } country_event = KMT_50s_Mainland.25'),
        at(6, 'set_variable = { currentMoney = 190 }'),
        at(10, 'set_variable = { currentMoney = 5 } country_event = Ollenhauer57.4'),
        at(25, f'log = "{MARK}done;reload"')))
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.rer_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.rer_day = 1 }} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}
  }}
  if = {{ limit = {{ check_variable = {{ global.rer_day = {CHECKPOINT} }} }} set_variable = {{ global.rer_ckpt = 1 }} }}
  if = {{ limit = {{ SOV = {{ is_ai = yes }} }}
   if = {{ limit = {{ check_variable = {{ global.rer_day > {AI_DAY - 2} }} check_variable = {{ global.rer_day < {AI_DAY + 16} }} }} {watch} }}
   if = {{ limit = {{ check_variable = {{ global.rer_day = {AI_DAY} }} }} {fire} }}
   if = {{ limit = {{ check_variable = {{ global.rer_day = {AI_DAY + 16} }} }} log = "{MARK}done;fresh" }}
  }}
  SOV = {{ if = {{ limit = {{ is_ai = no }} {human} }} }}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced batch 5 fixture')
    (out / 'common/on_actions/zz_rer.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_rer.txt').write_text('last_date = 1950.1.1\ntests = { rer_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.rer_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Receiving Event Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def records(path):
    out = []
    for line in Path(path).read_text(errors='replace').splitlines():
        if MARK not in line:
            continue
        parts = line.split(MARK, 1)[1].split(';')
        if parts[0] in ('ai', 'human', 'fired'):
            out.append((parts[0], parts[1], dict(zip(FIELDS, (D(p) for p in parts[2:])))))
        else:
            out.append((parts[0], parts[1] if len(parts) > 1 else '', parts[2:]))
    return out


def answered(rows, before, tag):
    """First row after firing whose markers or cash differ from the firing row."""
    keys = ('cash', 'dalian', 'owner', 'education', 'bgs')
    return next((r for r in rows if r['day'] > before['day'] and any(r[k] != before[k] for k in keys)), None)


def check(paths, mode):
    fresh, reload = (records(p) for p in paths)
    failures = []
    full = mode == 'enabled'
    if ('mode', mode, []) not in fresh:
        failures.append(f'fresh log is not {mode}')
    for name, rec in (('fresh', fresh), ('reload', reload)):
        if not any(r[0] == 'done' for r in rec):
            failures.append(f'{name}: no completion marker')
    for tag, (event, cash, grant) in AI.items():
        fired = next((r for k, t, r in fresh if k == 'fired' and t == tag), None)
        rows = [r for k, t, r in fresh if k == 'ai' and t == tag]
        if fired is None or not rows:
            failures.append(f'{tag}: {event} not fired or not observed')
            continue
        after = answered(rows, fired, tag)
        if after is None:
            if full:
                failures.append(f'{tag}: no answer observed')
            after = rows[-1]
        if after['cash'] != D(cash) + (grant if full else 0):
            failures.append(f'{tag}: cash {after["cash"]} after {event}, want the receiving option only')
        if after['debt'] != fired['debt'] or after['rows'] != fired['rows']:
            failures.append(f'{tag}: borrowed at {cash} D')
        if tag == 'SOV' and (after['dalian'] or after['owner'] != 2):
            failures.append(f'SOV: Dalian not returned to PRC ({after["dalian"]}, owner {after["owner"]})')
        if tag == 'CHI' and after['education'] != fired['education']:
            failures.append('CHI: education raised without payment')
        if tag == 'WGR' and after['bgs'] - fired['bgs'] != D('0.015'):
            failures.append(f'WGR: option a outcome missing ({fired["bgs"]} -> {after["bgs"]})')
    human = {r['h']: r for k, _, r in reload if k == 'human'}
    try:
        h1, h2, h6, h7 = human[D(1)], human[D(2)], human[D(6)], human[D(7)]
        if h2['cash'] != (D('.00001') if full else D('45.00001')) or not h2['dalian'] or h2['owner'] != 1:
            failures.append(f'h1: paid sov_jvs.5.a wrong: {h2}')
        if h2['debt'] != h1['debt'] or h2['rows'] != h1['rows']:
            failures.append('h1: sov_jvs.5.a borrowed')
        if h7['cash'] != (D('240') if full else D('190')) or h7['education'] != h6['education']:
            failures.append(f'h6: stale KMT_50s_Mainland.25.a did not take option c without posting: {h7}')
        # SOV's own sov_jvs.4 (scheduled at startup, unchanged) may time out in the window and post 30 D,
        # so the timeout is judged on the day the BGS marker moves.
        moved = next((h for h in sorted(human) if h > 10 and human[h]['bgs'] != human[h - 1]['bgs']), None)
        if moved is None or human[moved]['bgs'] - human[moved - 1]['bgs'] != D('0.015') \
                or human[moved]['cash'] - human[moved - 1]['cash'] != (10 if full else 0) \
                or human[moved]['debt'] != human[moved - 1]['debt']:
            failures.append(f'h10: Ollenhauer57.4 timeout did not take option a: {moved and human[moved]}')
        if len({(r['debt'], r['rows']) for h, r in human.items() if h <= 10}) != 1:
            failures.append('human debt or rows changed while the batch 5 events were answered')
    except KeyError as missing:
        failures.append(f'missing human tick {missing}')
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
