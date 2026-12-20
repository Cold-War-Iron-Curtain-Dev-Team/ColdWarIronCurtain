"""Phase 2 Trade engine fixture: build DIR [--disabled] or check --mode enabled|disabled FRESH.log RELOAD.log.

Hands-off USA, 1949 (day 1 = 23 May; closes on days 10, 40 and 71). Day 2 submits five content-style requests
through `cwic_trade_record_request` and a real `create_import`:
  SGP steel 3 <- USA, JAP steel 2 <- USA (competing buyers), ENG steel 2 <- USA (interrupted),
  SGP steel 2 <- CAN (second request, same buyer and item), SGP basic goods 5 <- USA (price .09, rounding).
Day 3 logs each access term for SGP's two sellers. Day 5 USA embargoes ENG through the CWIC flag only. Day 12
calls the buyer settlement again unarmed for SGP, JAP and ENG (no effect), and in Full also armed as in a close
(duplicate guard). Day 20 is the binary checkpoint. Day 38 SGP cash is set to 0 before the July close
(insufficient funds: the settled debit stays compulsory, as the legacy import bill was); the reload runs to day 75.
"""
import argparse
import sys
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules
import trade_settlement as ts

MARK = 'TRR;'
CHECKPOINT, DONE = 20, 75
REQUESTS = (('SGP', 'USA', 5, 'steel', 3), ('JAP', 'USA', 5, 'steel', 2), ('ENG', 'USA', 5, 'steel', 2),
            ('SGP', 'CAN', 5, 'steel', 2), ('SGP', 'USA', 7, 'cg_basic', 5))
CONTROLLED = {'SGP', 'JAP', 'ENG'}
FIXTURE = {(b, s, i) for b, s, i, _, _ in REQUESTS}


def request(buyer, seller, item, resource, qty):
    return (f'{buyer} = {{ set_temp_variable = {{ cwic_trq_in_seller = {seller}.id }} '
            f'set_temp_variable = {{ cwic_trq_in_item = {item} }} set_temp_variable = {{ cwic_trq_in_qty = {qty} }} '
            f'set_temp_variable = {{ cwic_trq_in_src = 3 }} cwic_trade_record_request = yes '
            f'create_import = {{ resource = {resource} amount = {qty} exporter = {seller} }} }}')


def build(directory, disabled):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    (out / 'common/defines/zz_trr.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')

    def at(day, body):
        return f'if = {{ limit = {{ check_variable = {{ global.trr_day = {day} }} }} {body} }}'
    state = ' '.join(f'{t} = {{ log = "{MARK}state;[?global.trr_day];[THIS.GetTag];[?currentMoney|.5];'
                     f'[?cwic_trq_id^num];[?cwic_trade_receivable|.5];[?resource_imported@steel|.5]" }}'
                     for t in ('SGP', 'JAP', 'ENG', 'USA', 'CAN'))
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}')}
  {at(2, ' '.join(request(*r) for r in REQUESTS))}
  {at(5, 'if = { limit = { NOT = { is_in_array = { array = cwic_embargoes value = ENG.id } } } add_to_array = { cwic_embargoes = ENG.id } }')}
  {at(3, ' '.join(f'SGP = {{ {s} = {{ log = "{MARK}access;[PREV.GetTag];[THIS.GetTag]" ' + ' '.join(f'if = {{ limit = {{ {c} }} log = "{MARK}{n};[PREV.GetTag];[THIS.GetTag]" }}' for n, c in (('war', 'has_war_with = PREV'), ('buyer_flag', 'is_in_array = { array = PREV.cwic_embargoes value = THIS.id }'), ('seller_flag', 'is_in_array = { array = cwic_embargoes value = PREV.id }'), ('allowed', 'cwic_trade_route_allowed = yes'))) + ' } }' for s in ('USA', 'CAN')))}
  {at(12, ' '.join(f'{t} = {{ cwic_trade_settle_buyer = yes if = {{ limit = {{ cwic_economy_enabled = yes }} set_temp_variable = {{ cwic_trade_settle_armed = 1 }} cwic_trade_settle_buyer = yes }} }}' for t in ('SGP', 'JAP', 'ENG')))}
  {at(38, 'SGP = { set_variable = { currentMoney = 0 } }')}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  if = {{ limit = {{ OR = {{ check_variable = {{ global.trr_day = 9 }} check_variable = {{ global.trr_day = 11 }}
   check_variable = {{ global.trr_day = 39 }} check_variable = {{ global.trr_day = 41 }}
   check_variable = {{ global.trr_day = 70 }} check_variable = {{ global.trr_day = 72 }} }} }} {state} }}
  {at(DONE, f'log = "{MARK}done"')}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced trade fixture')
    (out / 'common/on_actions/zz_trr.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_trr.txt').write_text('last_date = 1950.1.1\ntests = { trr_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.trr_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Trade Settlement Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def lines(path):
    return Path(path).read_text(errors='replace').splitlines(keepends=True)


def controlled(rows):
    """Settlement rows of the fixture's buyers, without request IDs (AI requests interleave the counter)."""
    out = []
    for line in rows:
        if 'CWIC_TR1;LEG;' in line:
            v = line.split('CWIC_TR1;LEG;', 1)[1].strip().split(';')
            if (v[2], v[3], int(v[5])) in FIXTURE:
                out.append(tuple(v[:4] + v[5:]))
    return out


def check(paths, mode):
    fresh, reload = (lines(p) for p in paths)
    failures = []
    full = mode == 'enabled'
    if not any(f'{MARK}mode;{mode}' in l for l in fresh):
        failures.append(f'fresh log is not {mode}')
    for name, rows in (('fresh', fresh), ('reload', reload)):
        if not any(f'{MARK}done' in l for l in rows):
            failures.append(f'{name}: no completion marker')
    cut = next((i for i, l in enumerate(fresh) if f'{MARK}checkpoint' in l), None)
    if cut is None:
        failures.append('fresh: no checkpoint marker')
        cut = len(fresh)
    reqs = [l.split('CWIC_TR1;REQ;', 1)[1].split(';') for l in fresh if 'CWIC_TR1;REQ;' in l]
    mine = [r for r in reqs if r[2] in CONTROLLED and r[-2] == '3']
    if len(mine) != len(REQUESTS):
        failures.append(f'expected {len(REQUESTS)} fixture requests, logged {len(mine)}')
    legs = [l.split('CWIC_TR1;LEG;', 1)[1].strip().split(';') for l in fresh if 'CWIC_TR1;LEG;' in l]
    if not full:
        if legs or any('CWIC_TR1;RCV;' in l for l in fresh + reload):
            failures.append('Disabled settled a trade leg')
    else:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / 'prefix.log'
            prefix.write_text(''.join(fresh[:cut]))
            for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
                summary, errors = ts.check(logs)
                failures += [f'{name}: {e}' for e in errors]
                print(name, {k: str(v) for k, v in sorted(summary.items())})
        june = [l for l in legs if l[0] == '1949' and l[1] == 'June' and l[2] in CONTROLLED]
        eng = [l for l in june if l[2] == 'ENG']
        if not eng or eng[0][-1] != '1' or float(eng[0][7]) != 0:
            failures.append(f'ENG embargoed request did not close unbilled in June: {eng}')
        if not any(l[2] == 'SGP' and l[3] == 'USA' and l[5] == '5' and float(l[7]) > 0 for l in june):
            failures.append(f'June leg missing for SGP steel from USA: {june}')
        july = [l for l in legs if l[1] == 'July' and l[2] == 'SGP' and l[5] == '5' and float(l[7]) > 0]
        if not july:
            failures.append('no July SGP steel leg after cash was set to zero')
        after = lambda rows: [r for r in controlled(rows) if (r[0], r[1]) != ('1949', 'June')]
        if after(fresh[cut:]) != after(reload):
            failures.append('reload settlement differs from the uninterrupted run after the checkpoint')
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
        build(args.dir, args.disabled)
        return 0
    return check((args.fresh, args.reload), args.mode)


if __name__ == '__main__':
    sys.exit(main())
