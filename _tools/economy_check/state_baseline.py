#!/usr/bin/env python3
"""State output at both starts, from the game, with the economy rule on and off.

  state_baseline.py build DIR [--start 1980] [--disabled]        overlay that logs every owned state on day 2
  state_baseline.py save  --start 1949 FULL.game.log DISABLED.game.log   write sim/state_baseline_1949.csv
  state_baseline.py check --start 1949 [--disabled] GAME.log     list states that differ from the saved file

Run an overlay with: sandbox.sh go NAME DIR -hands_off -start_tag=USA -start_speed=5
check compares the figures the state formula stored at startup, which were the same in every run. Building levels are read
live on day 2, when content may already have moved some, so they are saved for reference and not compared.
"""
import argparse
import csv
import sys
from pathlib import Path

from trade_runtime import BOOKMARKS, MARK, at, skeleton, write_actions

BUILDINGS = ('industrial_complex', 'arms_factory', 'dockyard', 'office_park', 'steel_factory', 'tungsten_factory', 'agri_industrial_complex',
             'state_infrastructure', 'infrastructure', 'water_infrastructure')
INPUTS = ('cwic_ru', 'state_population_k', 'state_development', 'cwic_pi', 'cwic_jobs', 'cwic_E', 'cwic_idle')
OUTPUTS = ('cwic_s_civ', 'cwic_s_srv', 'cwic_s_mic', 'cwic_s_mill', 'cwic_s_rgo', 'cwic_s_food', 'cwic_state_output')
FIELDS = ('owner', 'controller') + BUILDINGS + INPUTS + OUTPUTS
DISABLED = [f'disabled_{f}' for f in FIELDS]


def build(directory, start, disabled):
    out = Path(directory)
    skeleton(out, disabled, start, f'{int(start) + 1}.1.1')
    numbers = [f'building_level@{b}' for b in BUILDINGS] + list(INPUTS + OUTPUTS)
    write_actions(out, f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.trr_day = 1 }}
  {at(1, f'if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;{start};disabled" }} else = {{ log = "{MARK}mode;{start};full" }}')}
  {at(2, 'every_state = { limit = { owner = { exists = yes } } owner = { set_temp_variable = { trr_o = THIS.id } } '
         'controller = { set_temp_variable = { trr_c = THIS.id } } '
         f'log = "{MARK}state;[THIS.GetID];[?var:trr_o.GetTag];[?var:trr_c.GetTag];' + ';'.join(f'[?{n}|.5]' for n in numbers) + '" }')}
  {at(3, f'log = "{MARK}done"')}
 }} }}
}}
''')


def load(log, start, disabled):
    states, mode = {}, None
    for line in Path(log).read_text(encoding='utf-8', errors='replace').splitlines():
        kind, _, rest = line.partition(MARK)[2].partition(';')
        if kind == 'mode':
            mode = rest.strip()
        elif kind == 'state':
            state, *row = rest.strip().split(';')
            if len(row) != len(FIELDS) or state in states:
                raise SystemExit(f'{log}: bad or repeated row for state {state}')
            states[state] = row
    want = f'{start};{"disabled" if disabled else "full"}'
    if mode != want or not states:
        raise SystemExit(f'{log}: expected a {want} run, found {mode} with {len(states)} states')
    return states


def baseline(start):
    return Path(__file__).parent / 'sim' / f'state_baseline_{start}.csv'


def save(start, full, disabled):
    full, disabled = load(full, start, False), load(disabled, start, True)
    if full.keys() != disabled.keys():
        raise SystemExit('the two runs do not hold the same states')
    with open(baseline(start), 'w', newline='') as f:
        rows = csv.writer(f, lineterminator='\n')
        rows.writerow(['state', *FIELDS, *DISABLED])
        # Disabled columns are blank where they equal the full run.
        rows.writerows([s, *full[s], *('' if d == v else d for d, v in zip(disabled[s], full[s]))] for s in sorted(full, key=int))
    print(f'{baseline(start).name}: {len(full)} states')


def check(start, disabled, log):
    seen, wrong = load(log, start, disabled), []
    with open(baseline(start), newline='') as f:
        saved = {r['state']: [(r[f'disabled_{n}'] if disabled else '') or r[n] for n in FIELDS] for r in csv.DictReader(f)}
    for state in sorted(saved.keys() | seen.keys(), key=int):
        old, new = saved.get(state), seen.get(state)
        if old is None or new is None:
            wrong.append(f'state {state}: {"new" if old is None else "missing"}')
        else:
            wrong += [f'state {state} {n}: {a} -> {b}' for n, a, b in zip(FIELDS, old, new) if a != b and n not in BUILDINGS]
    print('\n'.join(wrong[:40]))
    print(f'{start} {"disabled" if disabled else "full"}: {len(seen)} states, {len(wrong)} differences')
    return bool(wrong)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='command', required=True)
    for name in ('build', 'save', 'check'):
        c = sub.add_parser(name)
        c.add_argument('--start', choices=tuple(BOOKMARKS), default='1949')
        if name != 'save':
            c.add_argument('--disabled', action='store_true')
        for arg in {'build': ('directory',), 'save': ('full', 'disabled_log'), 'check': ('log',)}[name]:
            c.add_argument(arg)
    a = p.parse_args()
    if a.command == 'build':
        build(a.directory, a.start, a.disabled)
    elif a.command == 'save':
        save(a.start, a.full, a.disabled_log)
    else:
        return check(a.start, a.disabled, a.log)


if __name__ == '__main__':
    sys.exit(main())
