"""Census of Finance outcomes in CWIC environment and religion spending.

Reads the three paid effects in CWIC_Enviroment.txt at a git revision (default: the
pre-migration oracle), their callers, the State view click gates and the English price
text, and lists every branch with its payer, debit, PP, prerequisite, campaign reward,
callers and the proposed Finance class.

  python _tools/economy_check/environment_finance_census.py            # families and totals
  python _tools/economy_check/environment_finance_census.py --rows     # one TSV row per branch
  python _tools/economy_check/environment_finance_census.py --rows --rev worktree
  python _tools/economy_check/environment_finance_census.py --compare   # worktree against the oracle
"""
import argparse
import collections
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from special_project_census import MOD, first, parse, read, render  # noqa: E402

ORACLE = '62e6a99a4f'
ENVIRONMENT = 'common/scripted_effects/CWIC_Enviroment.txt'
STATE_GUI = 'common/scripted_guis/State_Category.txt'
PULSE = 'common/scripted_effects/IC_Industrial_Pulse.txt'
LOCALISATION = 'localisation/english/CWIC_Culture_l_english.yml'
LIVE_RELIGION = 'common/scripted_effects/CWIC_Religion_GUI.txt'
EFFECTS = {'start_local_land_pollution_campaign': ('land', 'local_land_recovery_initiative'),
           'start_local_water_pollution_campaign': ('water', 'local_water_recovery_initiative'),
           'religion_prosyletization_cost': ('religion', None)}
CALLER_ROOTS = ('common', 'events', 'interface', 'history')
COLUMNS = ('family', 'tier', 'file', 'line', 'money_line', 'api', 'payer', 'debit_d', 'pp', 'initiative_op',
           'initiative', 'gate_d', 'gate_pp', 'gate_relation', 'text_d', 'text_pp', 'callers', 'other', 'class')
D = Decimal


def line_of(text, offset):
    return text.count('\n', 0, offset) + 1


def definitions(text):
    return {name: (value, offset) for name, _, value, offset in parse(text) if name in EFFECTS}


def tier(limit):
    """Pollution flag, or the State_HDI interval, that selects a branch."""
    flag = first(limit, 'has_state_flag')
    if flag:
        return flag.split('_', 2)[2]
    bounds = {op: D(v) for check in (v for n, _, v, _ in limit if n == 'check_variable')
              for n, op, v, _ in check if n == 'State_HDI'}
    return f'HDI({bounds.get(">", "-")},{bounds.get("<", "-")})'


def branch_row(family, effect, clause, text):
    limit = first(clause, 'limit')
    row = {'family': family, 'tier': tier(limit), 'file': ENVIRONMENT, 'payer': None, 'debit_d': None,
           'pp': None, 'initiative_op': None, 'initiative': None, 'money_line': None, 'api': None}
    counter = EFFECTS[effect][1]
    other = []
    for name, operator, value, offset in clause:
        if name == 'limit':
            continue
        if name in ('set_variable', 'add_to_variable') and isinstance(value, list) and first(value, counter):
            row['initiative_op'], row['initiative'] = name, D(first(value, counter))
        elif name.startswith('var:') or name in ('owner', 'ROOT'):
            row['payer'] = name
            for inner, _, item, inner_offset in value:
                if inner == 'set_temp_variable' and first(item, 'money_change_temp') is not None:
                    row['debit_d'] = -D(first(item, 'money_change_temp'))
                elif inner == 'cwic_change_money':
                    row['money_line'], row['api'] = line_of(text, inner_offset), 'legacy'
                elif inner == 'if' and first(item, 'cwic_try_elective_spend'):
                    elective_branch(row, counter, item, text)
                elif inner == 'add_political_power':
                    row['pp'] = -D(item)
                else:
                    other.append(render([(inner, '=', item, inner_offset)]))
        else:
            other.append(render([(name, operator, value, offset)]))
    row['line'] = line_of(text, clause[0][3]) if clause else None
    row['other'] = other
    return row


def elective_branch(row, counter, gate, text):
    """Fill row from the migrated form: owner gate, elective payment, then paid-only PP and counter."""
    row['api'] = 'elective'
    row['debit_d'] = D(first(first(gate, 'set_temp_variable'), 'cwic_elective_cost'))
    row['money_line'] = line_of(text, next(o for n, _, _, o in gate if n == 'cwic_try_elective_spend'))
    paid = first(gate, 'if')
    row['pp'] = -D(first(paid, 'add_political_power'))
    write = first(first(paid, 'PREV'), 'set_variable'), first(first(paid, 'PREV'), 'add_to_variable')
    for name, value in zip(('set_variable', 'add_to_variable'), write):
        if value is not None:
            row['initiative_op'], row['initiative'] = name, D(first(value, counter))


def expected_effect(rows, counter):
    """Approved migrated body for one campaign effect, built from the oracle rows."""
    chunks = []
    for index, row in enumerate(rows):
        chunks.append(f'''{'if' if index == 0 else 'else_if'} = {{
 limit = {{ has_state_flag = {row['family']}_pollution_{row['tier']} }}
 var:owner = {{ if = {{
  limit = {{ has_political_power > {row['pp']} PREV = {{ NOT = {{ check_variable = {{ {counter} > 0 }} }} }} }}
  set_temp_variable = {{ cwic_elective_cost = {row['debit_d']} }}
  cwic_try_elective_spend = yes
  if = {{ limit = {{ check_variable = {{ cwic_elective_paid = 1 }} }}
   PREV = {{ {row['initiative_op']} = {{ {counter} = {row['initiative']} }} }}
   add_political_power = -{row['pp']} }} }} }} }}''')
    return render(parse('\n'.join(chunks)))


def compare(old, new):
    """Check the worktree migration against the oracle sources and the approved shape."""
    failures = []
    oracle_rows = census(ORACLE)
    old_defs = {n: render(v) for n, _, v, _ in parse(old[ENVIRONMENT])}
    new_items = parse(new[ENVIRONMENT])
    new_defs = {n: render(v) for n, _, v, _ in new_items}
    names = [n for n, _, _, _ in new_items]
    if len(names) != len(set(names)):
        failures.append('duplicate top-level definitions in CWIC_Enviroment.txt')
    if 'religion_prosyletization_cost' in new_defs:
        failures.append('dead religion_prosyletization_cost still defined')
    for name, body in old_defs.items():
        if name in EFFECTS:
            continue
        if new_defs.get(name) != body:
            failures.append(f'{name} changed')
    for name in set(new_defs) - set(old_defs):
        failures.append(f'unexpected new definition {name}')
    for effect in ('start_local_land_pollution_campaign', 'start_local_water_pollution_campaign'):
        family, counter = EFFECTS[effect]
        rows = [r for r in oracle_rows if r['family'] == family]
        if new_defs.get(effect) != expected_effect(rows, counter):
            failures.append(f'{effect} does not match the approved elective form')
    if CALL.search(re.sub(r'#[^\n]*', '', new[ENVIRONMENT])):
        failures.append('cwic_change_money remains in CWIC_Enviroment.txt')
    pulse = new[PULSE].replace('\t\tcwic_crops_food = yes\n', '', 1)  # phase 4 step 7: export crops take land from food
    if render(parse(old[PULSE])) != render(parse(pulse)):
        failures.append(f'{PULSE} changed')
    if environment_entries(old[STATE_GUI]) != environment_entries(new[STATE_GUI]):
        failures.append(f'{STATE_GUI} environment campaign entries changed')
    if price_lines(old[LOCALISATION]) != price_lines(new[LOCALISATION]):
        failures.append('campaign price text changed')
    return failures


def environment_entries(text):
    """Rendered land and water campaign effects and triggers of the State view window."""
    window = first(first(parse(text), 'scripted_gui'), 'sd_window_access')
    return [render([item]) for section in ('effects', 'triggers') for item in first(window, section)
            if item[0].startswith(('land_pollution', 'water_pollution'))]


def price_lines(text):
    return re.findall(r'^ (?:land|water|LAND|WATER)_\w*(?:CAMPAIGN|campaign)\w*:.*$', text, re.M)


def branches(effect, body, text):
    for name, _, clause, _ in body:
        if name in ('if', 'else_if'):
            yield branch_row(EFFECTS[effect][0], effect, clause, text)


def click_gates(rev):
    """Pollution tier -> (cash gate, PP gate, comparison) from the State view click triggers."""
    triggers = first(first(first(parse(read(rev, STATE_GUI)), 'scripted_gui'), 'sd_window_access'), 'triggers')
    gates = {}
    for family in ('land', 'water'):
        enabled = first(triggers, f'{family}_pollution_campaign_click_enabled')
        for alternative in first(enabled, 'OR'):
            clause = alternative[2]
            flag = first(clause, 'has_state_flag')
            cash = next((op, D(v)) for n, op, v, _ in first(clause, 'check_variable') if n == 'ROOT.currentMoney')
            pp = next((op, D(v)) for n, op, v, _ in first(clause, 'ROOT') if n == 'has_political_power')
            gates[family, flag.split('_', 2)[2]] = {'gate_d': cash[1], 'gate_pp': pp[1], 'ops': cash[0] + pp[0],
                                                    'cooldown': render(first(enabled, 'NOT'))}
    return gates


def price_text(rev):
    text = read(rev, LOCALISATION)
    pattern = re.compile(r'^ (land|water)_pollution_campaign_(\w+?)_tt:\d* ".*?Cost:\xa7! (\d+) PP, ([\d.]+)B\$"', re.M)
    return {(m.group(1), m.group(2)): (D(m.group(4)), D(m.group(3))) for m in pattern.finditer(text)}


def callers(rev):
    """Effect -> sorted call sites outside its definition, from tracked files at rev."""
    root = Path(__file__).resolve().parents[2]
    names = '|'.join(EFFECTS)
    if rev is None:
        command = ['git', 'grep', '-n', '-E', rf'\b({names})\s*=\s*yes', '--', *(f'{MOD}/{p}' for p in CALLER_ROOTS)]
    else:
        command = ['git', 'grep', '-n', '-E', rf'\b({names})\s*=\s*yes', rev, '--',
                   *(f'{MOD}/{p}' for p in CALLER_ROOTS)]
    if rev is None:
        command.insert(2, '--untracked')
    found = collections.defaultdict(list)
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    for line in result.stdout.splitlines():
        if rev is not None:
            line = line.split(':', 1)[1]
        path, number, source = line.split(':', 2)
        if source.lstrip().startswith('#'):
            continue
        name = re.search(rf'\b({names})\b', source).group(1)
        found[name].append(f'{path.removeprefix(MOD + "/")}:{number}')
    return {name: sorted(found.get(name, [])) for name in EFFECTS}


def countdown(rev):
    """Facts about the monthly campaign countdown and its economy-rule gate."""
    environment = read(rev, ENVIRONMENT)
    recovery = next(v for n, _, v, _ in parse(environment) if n == 'apply_pollution_recovery_effect')
    decrements = {first(first(c, 'limit'), 'check_variable')[0][0]: first(first(c, 'add_to_variable'), first(
        first(c, 'limit'), 'check_variable')[0][0]) for n, _, c, _ in recovery if n == 'if'
        and first(c, 'add_to_variable') is not None and first(first(c, 'limit'), 'check_variable')}
    pulse = next(v for n, _, v, _ in parse(read(rev, PULSE)) if n == 'industrial_pulse')
    gate = render(first(first(pulse, 'if'), 'limit'))
    return {'decrements': {k: D(v) for k, v in decrements.items()},
            'pulse_gate': gate,
            'state_pollution_calls_recovery': 'apply_pollution_recovery_effect = yes' in render(
                next(v for n, _, v, _ in parse(environment) if n == 'calc_state_pollution_effect'))}


def census(rev=ORACLE):
    text = read(rev, ENVIRONMENT)
    gates, prices, sites = click_gates(rev), price_text(rev), callers(rev)
    rows = []
    for effect, (body, _) in definitions(text).items():
        for row in branches(effect, body, text):
            key = (row['family'], row['tier'])
            gate = gates.get(key, {})
            row['gate_d'], row['gate_pp'] = gate.get('gate_d'), gate.get('gate_pp')
            row['text_d'], row['text_pp'] = prices.get(key, (None, None))
            if row['gate_d'] is None:
                row['gate_relation'] = 'none'
            elif gate['ops'] == '>>' and row['gate_d'] == row['debit_d'] and row['gate_pp'] == row['pp']:
                row['gate_relation'] = 'strict_equal'
            else:
                row['gate_relation'] = f'{gate["ops"]} {row["gate_d"]}/{row["gate_pp"]}'
            row['callers'] = sites[effect]
            reachable = bool(sites[effect])
            row['class'] = 'elective_purchase' if reachable else 'unreachable_dead_definition'
            rows.append(row)
    return rows


def sources(rev):
    """Source files a later --compare migration check needs, keyed by path."""
    return {path: read(rev, path) for path in (ENVIRONMENT, STATE_GUI, LOCALISATION, PULSE)}


CALL = re.compile(r'\bcwic_change_money\s*=\s*yes')


def cell(value):
    if isinstance(value, list):
        return ' | '.join(value)
    return '' if value is None else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rev', default=ORACLE, help=f'git revision (default {ORACLE}); "worktree" for files on disk')
    parser.add_argument('--rows', action='store_true', help='print one TSV row per paid branch')
    parser.add_argument('--compare', action='store_true', help='check the worktree against the oracle migration')
    args = parser.parse_args()
    if args.compare:
        failures = compare(sources(ORACLE), sources(None))
        print('\n'.join(failures) or 'compare OK: environment campaigns match the approved migration')
        return bool(failures)
    rev = None if args.rev == 'worktree' else args.rev
    rows = census(rev)
    if args.rows:
        print('\t'.join(COLUMNS))
        for row in rows:
            print('\t'.join(cell(row[c]) for c in COLUMNS))
        return 0
    print(f'treasury calls {Path(ENVIRONMENT).name} {sum(1 for r in rows if r["money_line"])}')
    for family in ('land', 'water', 'religion'):
        group = [r for r in rows if r['family'] == family]
        if not group:
            print(f'{family}: not defined')
            continue
        classes = collections.Counter(r['class'] for r in group)
        relations = collections.Counter(f'{r["api"]} {r["gate_relation"]}' for r in group)
        ops = collections.Counter(f'{r["initiative_op"]} {r["initiative"]}' for r in group if r['initiative_op'])
        print(f'{family}: {len(group)} branches, classes {dict(classes)}, gate vs debit {dict(relations)}, '
              f'D {min(r["debit_d"] for r in group)}..{max(r["debit_d"] for r in group)}, '
              f'PP {min(r["pp"] for r in group)}..{max(r["pp"] for r in group)}, payer {group[0]["payer"]}'
              + (f', reward {dict(ops)}' if ops else '')
              + f', callers {cell(group[0]["callers"]) or "none"}')
        mismatched = [r['tier'] for r in group if (r['text_d'], r['text_pp']) != (r['debit_d'], r['pp'])
                      and r['family'] != 'religion']
        if mismatched:
            print(f'  price text differs from debit: {mismatched}')
    facts = countdown(rev)
    print(f'countdown: {facts["decrements"]} per industrial pulse; pulse gate {facts["pulse_gate"]}; '
          f'state pollution pass calls recovery: {facts["state_pollution_calls_recovery"]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
