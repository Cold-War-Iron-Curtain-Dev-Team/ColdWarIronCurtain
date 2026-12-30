"""Census of Finance outcomes in CWIC special-project rewards.

Reads the space project and complication reward files at a git revision (default: the
pre-migration oracle) and lists every prototype-reward option with its treasury debit,
displayed price, PP, project progress and other effects, the projects that can roll it and
the proposed Finance class.

  python _tools/economy_check/special_project_census.py            # families and totals
  python _tools/economy_check/special_project_census.py --rows     # one TSV row per option
  python _tools/economy_check/special_project_census.py --rows --money --rev HEAD
  python _tools/economy_check/special_project_census.py --compare   # worktree against the oracle
"""
import argparse
import collections
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import retired_rule

ORACLE = '57a001e474'
MOD = 'Cold War Iron Curtain'
COMPLICATIONS = 'common/special_projects/prototype_rewards/cwic_space_complication_rewards.txt'
PROJECTS = 'common/special_projects/projects/cwic_space_special_projects.txt'
PROGRESS = {f'constant:sp_progress.{kind}.{size}': Decimal(value) * sign
            for kind, sign in (('gain', 1), ('loss', -1))
            for size, value in (('low', '0.05'), ('medium', '0.1'), ('high', '0.15'))}
TOKEN = re.compile(r'"[^"]*"|[{}=<>]|[^\s{}=<>"]+')
COLUMNS = ('file', 'line', 'project', 'reward', 'option', 'index', 'options', 'default', 'once', 'allowed',
           'api', 'money_d', 'tooltip_d', 'money_lines', 'pp', 'progress', 'other', 'projects', 'class')
HELPERS = 'common/scripted_effects/CWIC_space_race_effects.txt'
LOCALISATION = 'localisation/english/CWIC_space_race_l_english.yml'
HELPER = 'cwic_space_pay_complication'
LOW_SETBACK = 'FROM = { add_project_progress_ratio = constant:sp_progress.loss.low }'
# Approved 2026-12-16: options whose unfunded outcome is the alternative option's, inline.
APPROVED = {
    'sp_ev_sov_n1_failures_a': '''iteration_output = { country_effects = {
        effect_tooltip = { FROM = { add_project_progress_ratio = constant:sp_progress.loss.medium } }
        custom_effect_tooltip = cwic_space_costs_1_tt
        custom_effect_tooltip = cwic_space_unfunded_n1_failures_tt
        hidden_effect = {
            set_temp_variable = { cwic_elective_cost = 1 }
            cwic_try_elective_spend = yes
            if = { limit = { check_variable = { cwic_elective_paid = 1 } }
                FROM = { add_project_progress_ratio = constant:sp_progress.loss.medium } }
            else = { FROM = { add_project_progress_ratio = constant:sp_progress.loss.high } add_political_power = 50 }
        } } }''',
    'sp_ev_usa_apollo13_a': '''iteration_output = { country_effects = {
        custom_effect_tooltip = cwic_space_costs_1_tt
        effect_tooltip = { add_stability = 0.02 }
        custom_effect_tooltip = cwic_space_unfunded_apollo13_tt
        hidden_effect = {
            set_temp_variable = { cwic_elective_cost = 1 }
            cwic_try_elective_spend = yes
            if = { limit = { check_variable = { cwic_elective_paid = 1 } } add_stability = 0.02 }
            else = { FROM = { add_project_progress_ratio = constant:sp_progress.loss.medium } }
        } } }''',
}
COMPULSORY = {'sp_ev_sov_n1_design_a'}
UNFUNDED_KEYS = ('cwic_space_unfunded_setback_low_tt', 'cwic_space_unfunded_n1_failures_tt',
                 'cwic_space_unfunded_apollo13_tt')


def read(rev, relative):
    path = f'{MOD}/{relative}'
    if rev is None:
        return retired_rule.read(relative).decode('utf-8-sig').replace('\r\n', '\n')
    root = Path(__file__).resolve().parents[2]
    raw = subprocess.run(['git', 'show', f'{rev}:{path}'], cwd=root, capture_output=True, check=True).stdout
    return raw.decode('utf-8-sig')


def parse(text):
    """Parse Clausewitz script into nested [key, op, value, offset] lists, comments removed."""
    text = re.sub(r'#[^\n]*', lambda m: ' ' * len(m.group(0)), text)
    tokens = [(m.group(0), m.start()) for m in TOKEN.finditer(text)]
    position = 0

    def block():
        nonlocal position
        items = []
        while position < len(tokens):
            token, offset = tokens[position]
            if token == '}':
                position += 1
                return items
            if position + 1 < len(tokens) and tokens[position + 1][0] in '=<>':
                operator = tokens[position + 1][0]
                position += 2
                if tokens[position][0] == '{':
                    position += 1
                    items.append((token, operator, block(), offset))
                else:
                    items.append((token, operator, tokens[position][0], offset))
                    position += 1
            elif token == '{':
                position += 1
                items.append((None, '', block(), offset))
            else:
                items.append((token, '', None, offset))
                position += 1
        return items

    return block()


def values(items, key):
    return [value for name, _, value, _ in items if name == key]


def first(items, key, default=None):
    found = values(items, key)
    return found[0] if found else default


def render(items):
    parts = []
    for name, operator, value, _ in items:
        if isinstance(value, list):
            parts.append(f'{name} = {{ {render(value)} }}' if name else f'{{ {render(value)} }}')
        else:
            parts.append(f'{name} {operator} {value}' if operator else name)
    return ' '.join(parts)


def effects(items, text):
    found = {'money': [], 'elective': [], 'lines': [], 'tooltips': [], 'pp': Decimal(0), 'progress': [],
             'other': []}

    def walk(block):
        for name, _, value, offset in block:
            if name == 'set_temp_variable' and isinstance(value, list):
                for key, _, amount, _ in value:
                    if key in ('money_change_temp', 'cwic_elective_cost'):
                        found['money' if key == 'money_change_temp' else 'elective'].append(Decimal(amount))
                    else:
                        found['other'].append(f'temp {key} = {amount}')
            elif name in ('cwic_change_money', HELPER, 'cwic_try_elective_spend'):
                found['lines'].append(text.count('\n', 0, offset) + 1)
                found.setdefault('api', 'legacy' if name == 'cwic_change_money' else 'elective')
            elif name == 'custom_effect_tooltip':
                found['tooltips'].append(value)
            elif name == 'add_political_power':
                found['pp'] += Decimal(value)
            elif name == 'hidden_effect':
                walk(value)
            elif name == 'FROM' and isinstance(value, list):
                for key, _, amount, _ in value:
                    if key == 'add_project_progress_ratio':
                        found['progress'].append(PROGRESS.get(amount, amount))
                    else:
                        found['other'].append(f'FROM.{key}')
            else:
                found['other'].append(name if not isinstance(value, list) else f'{name} {{...}}')

    walk(items)
    return found


def displayed(tooltips):
    prices = [Decimal(m.group(1).replace('_', '.', 1)) for t in tooltips
              for m in [re.fullmatch(r'cwic_space_costs_(\d+(?:_\d+)?)_tt', t)] if m]
    return prices[0] if prices else None


def classify(row, siblings):
    money = row['money_d']
    if not row['money_lines']:
        if any(s['money_lines'] for s in siblings):
            if row['pp'] < 0 and not row['progress']:
                return 'pp_alternative'
            if row['progress'] and all(p < 0 for p in row['progress']) and row['pp'] <= 0 and not row['other']:
                return 'refusal_fallback'
            return 'unpaid_alternative'
        return 'no_finance'
    if row['default'] and row['options'] > 1:
        return 'default_expenditure'
    return 'elective_funded'


def census(rev=ORACLE):
    sources = {COMPLICATIONS: read(rev, COMPLICATIONS), PROJECTS: read(rev, PROJECTS)}
    rewards, uses, allowed = {}, collections.defaultdict(list), {}
    for name, _, value, offset in parse(sources[COMPLICATIONS]):
        if isinstance(value, list) and values(value, 'option'):
            rewards[name] = (COMPLICATIONS, value, offset, None)
    for project, _, body, _ in parse(sources[PROJECTS]):
        if not isinstance(body, list):
            continue
        allowed[project] = render(first(body, 'allowed', []))
        for block in values(body, 'generic_prototype_rewards'):
            for reward, _, _, _ in block:
                uses[reward].append(project)
        for block in values(body, 'unique_prototype_rewards'):
            for name, _, value, offset in block:
                if isinstance(value, list) and values(value, 'option'):
                    rewards[name] = (PROJECTS, value, offset, project)
    rows = []
    for reward, (path, body, _, owner) in rewards.items():
        text = sources[path]
        options = [(value, offset) for name, _, value, offset in body if name == 'option']
        explicit = [i for i, (option, _) in enumerate(options) if first(option, 'default') == 'yes']
        default = explicit[0] if explicit else 0
        projects = [owner] if owner else uses.get(reward, [])
        group = []
        for index, (option, offset) in enumerate(options):
            output = first(option, 'iteration_output', [])
            found = effects(first(output, 'country_effects', []), text)
            paid = Decimal(0)
            if found.get('api') == 'legacy':
                paid = -sum(found['money'], Decimal(0))
            elif found.get('api') == 'elective':
                paid = sum(found['elective'], Decimal(0))
            group.append({
                'file': path, 'line': text.count('\n', 0, offset) + 1, 'project': owner or '',
                'reward': reward, 'option': first(option, 'token'), 'index': index, 'options': len(options),
                'default': index == default, 'once': first(body, 'fire_only_once', 'no'),
                'allowed': render(first(body, 'allowed', [])) or 'always', 'api': found.get('api', ''),
                'body': render([item for item in option if item[0] not in ('token', 'default', 'narrative')]),
                'header': render([item for item in body if item[0] != 'option']),
                'money_d': paid,
                'tooltip_d': displayed(found['tooltips']), 'money_lines': found['lines'], 'pp': found['pp'],
                'progress': found['progress'],
                'other': found['other'] + [k for k, _, _, _ in output if k != 'country_effects'],
                'projects': projects, 'project_allowed': sorted({allowed[p] for p in projects})})
        for row in group:
            row['class'] = classify(row, group)
        rows.extend(group)
    return rows


def signature(rows):
    return tuple((r['class'], 'D' if r['money_lines'] else '', 'PP' if r['pp'] else '',
                  ','.join(str(p) for p in r['progress']), bool(r['other']), r['default']) for r in rows)


def families(rows):
    grouped = collections.defaultdict(list)
    for row in rows:
        grouped[row['reward']].append(row)
    result = collections.defaultdict(list)
    for reward, group in grouped.items():
        if any(r['money_lines'] for r in group):
            result[(group[0]['file'], group[0]['once'], signature(group))].append(reward)
    return result


def helper_fallback(text):
    for name, _, value, _ in parse(text):
        if name == HELPER:
            return value
    return None


def compare(oracle, work, helpers, localisation):
    """Return failures of the worktree census against the oracle and the approved migration."""
    failures = []
    if [(r['reward'], r['option']) for r in oracle] != [(r['reward'], r['option']) for r in work]:
        return ['reward or option set or order changed']
    expected_helper = render(parse(f'''cwic_try_elective_spend = yes
        if = {{ limit = {{ check_variable = {{ cwic_elective_paid = 0 }} }} {LOW_SETBACK} }}'''))
    body = helper_fallback(helpers)
    if body is None or render(body) != expected_helper:
        failures.append(f'{HELPER} body differs from the approved fallback')
    keys = dict(re.findall(r'^ (\w+):\d* "(.*)"$', localisation, re.M))
    for key in UNFUNDED_KEYS:
        if key not in keys or not keys[key].isascii():
            failures.append(f'missing or non-ASCII localisation {key}')
    grouped = collections.defaultdict(list)
    for old, new in zip(oracle, work):
        grouped[old['reward']].append((old, new))
    migrated = 0
    for reward, pairs in grouped.items():
        if pairs[0][0]['header'] != pairs[0][1]['header']:
            failures.append(f'{reward}: reward header changed')
        refusal = [old for old, _ in pairs if old['class'] == 'refusal_fallback']
        for old, new in pairs:
            expected = old['body']
            if old['option'] in APPROVED:
                expected = render(parse(APPROVED[old['option']]))
            elif old['class'] == 'elective_funded' and old['option'] not in COMPULSORY:
                if len(refusal) != 1 or refusal[0]['body'] != render(parse(
                        f'iteration_output = {{ country_effects = {{ {LOW_SETBACK} }} }}')):
                    failures.append(f'{old["option"]}: refusal is not the helper fallback')
                amount = old['money_d']
                legacy = f'set_temp_variable = {{ money_change_temp = -{amount} }} cwic_change_money = yes'
                price = f'custom_effect_tooltip = cwic_space_costs_{str(amount).replace(".", "_")}_tt '
                replacement = (f'custom_effect_tooltip = {UNFUNDED_KEYS[0]} hidden_effect = {{ set_temp_variable = '
                               f'{{ cwic_elective_cost = {amount} }} {HELPER} = yes }}')
                if f'hidden_effect = {{ {legacy} }}' in expected:
                    expected = expected.replace(f'hidden_effect = {{ {legacy} }}', replacement)
                else:
                    expected = expected.replace(legacy, price + replacement)
            if new['body'] != expected:
                failures.append(f'{old["option"]}: body differs from the approved migration')
            if new['api'] == 'elective':
                migrated += 1
                if new['money_d'] != old['money_d'] or new['tooltip_d'] != old['money_d']:
                    failures.append(f'{old["option"]}: price or displayed price changed')
            elif new['api'] == 'legacy' and old['option'] not in COMPULSORY:
                failures.append(f'{old["option"]}: legacy cwic_change_money remains')
    if migrated != 398:
        failures.append(f'{migrated} elective options, expected 398')
    return failures


def cell(value):
    if isinstance(value, list):
        return ','.join(map(str, value))
    return str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rev', default=ORACLE, help=f'git revision (default {ORACLE}); "worktree" for files on disk')
    parser.add_argument('--rows', action='store_true', help='print one TSV row per option')
    parser.add_argument('--money', action='store_true', help='with --rows: only options that pay treasury D')
    parser.add_argument('--compare', action='store_true', help='check the worktree against the oracle migration')
    args = parser.parse_args()
    if args.compare:
        failures = compare(census(ORACLE), census(None), read(None, HELPERS), read(None, LOCALISATION))
        print('\n'.join(failures) or 'compare OK: 398 elective options, 1 compulsory, all other options unchanged')
        return 1 if failures else 0
    rows = census(None if args.rev == 'worktree' else args.rev)
    if args.rows:
        print('\t'.join(COLUMNS))
        for row in rows:
            if not args.money or row['money_lines']:
                print('\t'.join(cell(row[c]) for c in COLUMNS), flush=True)
        return 0
    calls = sum(len(r['money_lines']) for r in rows)
    print(f'rewards {len({r["reward"] for r in rows})}, options {len(rows)}, treasury calls {calls}')
    for path in (COMPLICATIONS, PROJECTS):
        paid = [r for r in rows if r['file'] == path and r['money_lines']]
        if paid:
            costs = sorted({r['money_d'] for r in paid})
            print(f'{path}: {sum(len(r["money_lines"]) for r in paid)} calls, D {costs[0]}..{costs[-1]}')
    print('classes', dict(collections.Counter(r['class'] for r in rows if r['class'] != 'no_finance')))
    for (path, once, sig), rewards in sorted(families(rows).items(), key=lambda item: -len(item[1])):
        print(f'{len(rewards):4d} {Path(path).name} once={once} {rewards[0]}: {sig}')
    mismatch = [r for r in rows if r['money_lines'] and r['tooltip_d'] is not None and r['tooltip_d'] != r['money_d']]
    print('displayed price mismatches', len(mismatch))
    return 0


if __name__ == '__main__':
    sys.exit(main())
