"""Phase 2 Trade engine fixture (T4 signed delivery): build DIR [--disabled] or check --mode enabled|disabled FRESH.log RELOAD.log.

Hands-off USA, 1949 (day 1 = 23 May). Day 2 submits content-style requests through `cwic_trade_record_request` only:
  SGP steel 3 <- USA, JAP steel 2 <- USA (competing buyers), ENG steel 2 <- USA (interrupted),
  SGP steel 2 <- CAN (second request, same buyer and item), SGP basic goods 5 <- USA (price .09, rounding),
  FRA steel 1000000 <- ENG (ordinary, larger than any surplus) and then one ENG subject steel 1000000 <- ENG
  (class 1, submitted later but allocated first).
UNS allocates every request monthly; deliveries are the signed `cwic_trade_delivery` modifier, so `resource_imported@`
and `resource_exported@` stay 0. Day 5 USA embargoes ENG through the CWIC array only. Day 12 calls the buyer settlement
again unarmed and, in Full, armed (duplicate guard). Day 20 is the binary checkpoint. Day 38 SGP cash is set to 0
(content requests stay compulsory). Day 45 USA embargoes SGP: the next allocation gives SGP's USA rows 0 and the next
close ends them with reason 1. The reload runs to day 75.
"""
import argparse
import sys
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules
import trade_settlement as ts

MARK = 'TRR;'
CHECKPOINT, DONE = 20, 75
REQUESTS = (('SGP', 'USA', 5, 3), ('JAP', 'USA', 5, 2), ('ENG', 'USA', 5, 2),
            ('SGP', 'CAN', 5, 2), ('SGP', 'USA', 7, 5), ('FRA', 'ENG', 5, 1000000))
BUYERS = ('SGP', 'JAP', 'ENG', 'FRA')
CONTROLLED = set(BUYERS)
FIXTURE = {(b, s, i) for b, s, i, _ in REQUESTS}
STATE_DAYS = (1, 9, 11, 13, 30, 39, 41, 44, 50, 70, 72)


def request(buyer, seller, item, qty):
    return (f'{buyer} = {{ set_temp_variable = {{ cwic_trq_in_seller = {seller}.id }} '
            f'set_temp_variable = {{ cwic_trq_in_item = {item} }} set_temp_variable = {{ cwic_trq_in_qty = {qty} }} '
            f'set_temp_variable = {{ cwic_trq_in_src = 3 }} cwic_trade_record_request = yes }}')


SUBJECT = ('random_country = { limit = { is_subject_of = ENG NOT = { tag = SGP tag = JAP tag = FRA } } '
           'save_event_target_as = trr_sub set_country_flag = trr_sub '
           'set_temp_variable = { cwic_trq_in_seller = ENG.id } set_temp_variable = { cwic_trq_in_item = 5 } '
           'set_temp_variable = { cwic_trq_in_qty = 1000000 } set_temp_variable = { cwic_trq_in_src = 3 } '
           'cwic_trade_record_request = yes }')
ROWS = ('set_temp_variable = { trr_i = 0 } while_loop_effect = { limit = { check_variable = { trr_i < cwic_trq_id^num } } '
        'set_variable = { trr_s = cwic_trq_seller^trr_i } '
        f'log = "{MARK}row;[?global.trr_day];[THIS.GetTag];[?var:trr_s.GetTag];[?cwic_trq_item^trr_i|.0];'
        '[?cwic_trq_qty^trr_i|.2];[?cwic_trq_dlv^trr_i|.2];[?cwic_trq_class^trr_i|.0];[?cwic_trq_src^trr_i|.0]" '
        'add_to_temp_variable = { trr_i = 1 } }')


def state(tag):
    return (f'log = "{MARK}state;[?global.trr_day];[THIS.GetTag];[?currentMoney|.5];[?cwic_trq_id^num];'
            '[?cwic_trade_receivable|.5];[?resource@steel|.3];[?resource_imported@steel|.3];[?resource_exported@steel|.3];'
            '[?cwic_td_steel|.3];[?resource@cg_basic|.3];[?cwic_td_cg_basic|.3];[?resource_exported@oil|.3];'
            '[?resource_exported@cg_basic|.3]"')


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
    tags = BUYERS + ('USA', 'CAN')
    snapshot = (' '.join(f'{t} = {{ {state(t)} {ROWS} }}' for t in tags)
                + f' every_country = {{ limit = {{ has_country_flag = trr_sub }} {state("SUB")} {ROWS} }}')
    days = ' '.join(f'check_variable = {{ global.trr_day = {d} }}' for d in STATE_DAYS)
    embargo = ('if = { limit = { NOT = { is_in_array = { array = cwic_embargoes value = %s.id } } } '
               'add_to_array = { cwic_embargoes = %s.id } }')
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'set_global_flag = cwic_ft_obs_enabled if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}')}
  {at(2, ' '.join(request(*r) for r in REQUESTS) + ' ' + SUBJECT)}
  {at(5, embargo % ('ENG', 'ENG'))}
  {at(12, ' '.join(f'{t} = {{ cwic_trade_settle_buyer = yes if = {{ limit = {{ cwic_economy_enabled = yes }} set_temp_variable = {{ cwic_trade_settle_armed = 1 }} cwic_trade_settle_buyer = yes }} }}' for t in ('SGP', 'JAP', 'ENG')))}
  {at(38, 'SGP = { set_variable = { currentMoney = 0 } }')}
  {at(45, embargo % ('SGP', 'SGP'))}
  {at(CHECKPOINT, f'log = "{MARK}checkpoint" set_variable = {{ global.trr_ckpt = 1 }}')}
  if = {{ limit = {{ OR = {{ {days} }} }} {snapshot} }}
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


def records(rows, kind):
    """{(day, tag): [fields]} for TRR state rows, or [(day, buyer, fields)] for request rows."""
    out = {} if kind == 'state' else []
    for line in rows:
        if f'{MARK}{kind};' not in line:
            continue
        v = line.split(f'{MARK}{kind};', 1)[1].strip().split(';')
        day = int(float(v[0]))
        if kind == 'state':
            out[day, v[1]] = [float(x) if x not in ('', '-') else 0.0 for x in v[2:]]
        else:
            out.append((day, v[1], v[2:]))
    return out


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
    states = {**records(fresh, 'state'), **{k: v for k, v in records(reload, 'state').items() if k[0] > CHECKPOINT}}
    rows = records(fresh, 'row') + [r for r in records(reload, 'row') if r[0] > CHECKPOINT]
    # state fields: 0 money, 1 rows, 2 receivable, 3 steel, 4 steel imported, 5 steel exported, 6 td steel,
    # 7 cg_basic, 8 td cg_basic, 9 oil exported, 10 cg_basic exported
    for (day, tag), s in sorted(states.items()):
        if day > 1 and (s[4] or s[5] or s[9] or s[10]):
            failures.append(f'day {day} {tag}: native trade not closed (imported/exported {s[4]} {s[5]} {s[9]} {s[10]})')
    legs = [l.split('CWIC_TR1;LEG;', 1)[1].strip().split(';') for l in fresh if 'CWIC_TR1;LEG;' in l]
    delivered = [(d, b, v) for d, b, v in rows if float(v[3]) > 0]
    if not full:
        if legs or any('CWIC_TR1;RCV;' in l for l in fresh + reload) or delivered:
            failures.append('Disabled settled or delivered a trade leg')
        if any(s[6] or s[8] for s in states.values()):
            failures.append('Disabled carries a delivery modifier value')
    else:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / 'prefix.log'
            prefix.write_text(''.join(fresh[:cut]))
            for name, logs in (('fresh', paths[:1]), ('reload', (str(prefix), paths[1]))):
                summary, errors = ts.check(logs)
                failures += [f'{name}: {e}' for e in errors]
                print(name, {k: str(v) for k, v in sorted(summary.items())})
        first = min((d for d, b, v in rows if b == 'SGP' and v[0] == 'USA' and v[1] == '5' and float(v[3]) == 3), default=None)
        if first is None:
            failures.append('SGP steel 3 <- USA was never allocated exactly 3')
        else:
            after = min((d for d, t in states if t == 'SGP' and d > first), default=None)
            before = max((d for d, t in states if t == 'SGP' and 1 < d < first), default=1)
            if after is None or states[after, 'SGP'][6] > -3:
                failures.append(f'SGP cwic_td_steel after first allocation (day {first}): {states.get((after, "SGP"))}')
            else:
                print(f'SGP steel delivered from day {first}: td {states[after, "SGP"][6]}, '
                      f'stock {states[before, "SGP"][3]} (day {before}) -> {states[after, "SGP"][3]} (day {after})')
        for (day, tag), s in states.items():
            if tag == 'CAN' and s[6] < -0.001:
                failures.append(f'day {day} {tag}: seller with incoming steel {s[6]}')
        big = lambda b, v: v[0] == 'ENG' and v[1] == '5' and float(v[2]) == 1000000 and float(v[3]) >= 0
        cap = [(d, v) for d, b, v in rows if b == 'FRA' and big(b, v)]
        sub = [(d, v) for d, b, v in rows if b not in CONTROLLED and big(b, v)]
        if not cap or not sub:
            failures.append(f'capacity fixture not allocated: FRA {cap[:1]} subject {sub[:1]}')
        else:
            for (d, k), (_, s) in zip(cap, sub):
                if float(k[3]) >= 1000000 or float(s[3]) >= 1000000:
                    failures.append(f'day {d}: uncapped allocation FRA {k[3]} subject {s[3]}')
                if s[4] != '1' or k[4] != '3':
                    failures.append(f'day {d}: classes subject {s[4]} FRA {k[4]}, expected 1 and 3')
                if float(k[3]) > 0 and float(s[3]) < float(s[2]):
                    failures.append(f'day {d}: ordinary FRA got {k[3]} before subject was filled ({s[3]} of {s[2]})')
        june = [l for l in legs if l[0] == '1949' and l[1] == 'June' and l[2] in CONTROLLED]
        eng = [l for l in legs if l[2] == 'ENG' and l[3] == 'USA']
        if not eng or eng[0][-1] != '1' or float(eng[0][7]) != 0:
            failures.append(f'ENG embargoed request did not close unbilled: {eng[:1]}')
        if not any(l[2] == 'SGP' and l[3] == 'USA' and l[5] == '5' and float(l[6]) == 3 and float(l[7]) > 0 for l in legs):
            failures.append(f'no SGP steel leg billed for 3 from USA: {june}')
        if not any(l[2] == 'SGP' and l[3] == 'USA' and l[5] == '5' and l[-1] == '1' for l in legs):
            failures.append('SGP steel <- USA did not close for access after the day-45 embargo')
        late = [s for (d, t), s in states.items() if t == 'SGP' and d >= 72]
        if late and any(abs(s[6] + 2) > 0.001 for s in late):
            failures.append(f'SGP td_steel after the embargo should be -2 (CAN only): {[s[6] for s in late]}')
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
