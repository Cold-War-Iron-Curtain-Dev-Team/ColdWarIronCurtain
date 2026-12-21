"""Census of Finance outcomes in the live CWIC religion campaign.

Reads the State view religion buttons, the confirmation window, the price and finalize
effects in CWIC_Religion_GUI.txt and the other religion treasury paths at a git revision
(default: the pre-migration oracle), and reports every treasury, PP and stored-price write
with its scope, payer, amount, gate, timing and proposed Finance class.

  python _tools/economy_check/religion_finance_census.py            # summary
  python _tools/economy_check/religion_finance_census.py --rows     # one TSV row per treasury call
  python _tools/economy_check/religion_finance_census.py --prices   # one TSV row per HDI band and category
  python _tools/economy_check/religion_finance_census.py --rows --rev worktree
"""
import argparse
import collections
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from special_project_census import MOD, first, parse, read, render, values  # noqa: E402

ORACLE = 'af97e64201'
LIVE = 'common/scripted_effects/CWIC_Religion_GUI.txt'
STATE_GUI = 'common/scripted_guis/State_Category.txt'
CAMPAIGN_TRIGGER = 'common/scripted_triggers/CWIC_state_campaign_triggers.txt'
DRIFT = 'common/scripted_effects/pop_effects.txt'
PULSE = 'common/scripted_effects/IC_literacy_calculations.txt'
DECISIONS = 'common/decisions/Religious_Decisions.txt'
SCRIPTED_LOC = 'common/scripted_localisation/IC_Enviromental.txt'
LOCALISATION = 'localisation/english/CWIC_Culture_l_english.yml'
GUI_LAYOUT = 'interface/money.gui'
CATEGORY_DIR = 'common/state_category'
FILES = (LIVE, STATE_GUI, CAMPAIGN_TRIGGER, DRIFT, PULSE, DECISIONS, SCRIPTED_LOC, LOCALISATION, GUI_LAYOUT)
BUTTONS = ('Religion_Prosyletize', 'Religion_Prosyletizea', 'Religion_Prosyletizeb')
STORED = ('pros_cost_pp', 'pros_cost_money', 'prosyletization_cost_pp', 'prosyletization_cost_money',
          'religion_conversion_state', 'current_missionary_options_selected', 'religion_conversion_open',
          'current_missionary_options')
SEARCH_ROOTS = ('common', 'events', 'interface', 'history', 'localisation/english')
CALL = re.compile(r'\bcwic_change_money\s*=\s*yes')
COLUMNS = ('family', 'file', 'line', 'definition', 'entry', 'scope', 'payer', 'debit', 'pp', 'api', 'timing',
           'gate', 'gate_relation', 'reward', 'ai', 'class')
D = Decimal


def line_of(text, offset):
    return text.count('\n', 0, offset) + 1


def definition(text, name):
    return next((value, offset) for key, _, value, offset in parse(text) if key == name)


def gui(rev, name):
    return first(first(parse(read(rev, STATE_GUI)), 'scripted_gui'), name)


def prices(rev):
    """HDI band and category rows from religion_proselytization_cost: base price times multiplier."""
    body, _ = definition(read(rev, LIVE), 'religion_proselytization_cost')
    bands, multipliers = [], []
    for name, _, clause, _ in body:
        if name not in ('if', 'else_if'):
            continue
        limit = first(clause, 'limit')
        temps = {k: D(v) for item in values(clause, 'set_temp_variable') for k, _, v, _ in item}
        if temps:
            bounds = {op: D(v) for check in values(limit, 'check_variable') for _, op, v, _ in check}
            bands.append({'hdi_above': bounds.get('>'), 'hdi_below': bounds.get('<'),
                          'pp': temps['prosyletization_cost_pp'], 'd': temps['prosyletization_cost_money']})
            continue
        factors = {k: D(v) for item in values(clause, 'multiply_temp_variable') for k, _, v, _ in item}
        categories = [v for k, _, v, _ in limit if k == 'has_state_category'] + \
                     [v for k, _, v, _ in first(limit, 'OR', []) if k == 'has_state_category']
        multipliers.append((categories, factors['prosyletization_cost_pp'], factors['prosyletization_cost_money']))
    priced = {c for cats, _, _ in multipliers for c in cats}
    other = sorted(categories_defined(rev) - priced)
    if other:
        multipliers.append((other, D(1), D(1)))
    rows = []
    for band in bands:
        for categories, pp_factor, d_factor in multipliers:
            rows.append({**band, 'categories': categories, 'pp_factor': pp_factor, 'd_factor': d_factor,
                         'price_pp': band['pp'] * pp_factor, 'price_d': band['d'] * d_factor,
                         'fallthrough': categories is other})
    return rows


def categories_defined(rev):
    root = Path(__file__).resolve().parents[2]
    if rev is None:
        names = [p.name for p in (root / MOD / CATEGORY_DIR).glob('*.txt')]
    else:
        out = subprocess.run(['git', 'ls-tree', '--name-only', f'{rev}:{MOD}/{CATEGORY_DIR}'], cwd=root,
                             capture_output=True, text=True, check=True).stdout
        names = out.split()
    found = set()
    for name in names:
        for key, _, value, _ in first(parse(read(rev, f'{CATEGORY_DIR}/{name}')), 'state_categories', []):
            if isinstance(value, list):
                found.add(key)
    return found


def stored_writes(rev):
    """Every write of the stored price, selection and window variables, by variable and site."""
    root = Path(__file__).resolve().parents[2]
    names = '|'.join(STORED)
    pattern = rf'\b(set_variable|set_temp_variable|add_to_variable|multiply_temp_variable|multiply_variable|' \
              rf'clear_variable|clear_array|add_to_array)\s*=\s*\{{?\s*(ROOT\.)?({names})\b'
    command = ['git', 'grep', '-n', '-E', pattern]
    command += ['--untracked'] if rev is None else [rev]
    command += ['--', *(f'{MOD}/{p}' for p in SEARCH_ROOTS)]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    writes = collections.defaultdict(list)
    for line in result.stdout.splitlines():
        if rev is not None:
            line = line.split(':', 1)[1]
        path, number, source = line.split(':', 2)
        if source.lstrip().startswith('#'):
            continue
        for match in re.finditer(pattern, source):
            writes[match.group(3)].append(f'{path.removeprefix(MOD + "/")}:{number}')
    return {name: sorted(set(sites)) for name, sites in writes.items()}


def callers(rev, names):
    """Effect -> sorted call sites outside its own definition."""
    root = Path(__file__).resolve().parents[2]
    joined = '|'.join(names)
    command = ['git', 'grep', '-n', '-E', rf'\b({joined})\s*=\s*yes']
    command += ['--untracked'] if rev is None else [rev]
    command += ['--', *(f'{MOD}/{p}' for p in ('common', 'events', 'interface', 'history'))]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    found = collections.defaultdict(list)
    for line in result.stdout.splitlines():
        if rev is not None:
            line = line.split(':', 1)[1]
        path, number, source = line.split(':', 2)
        if source.lstrip().startswith('#'):
            continue
        found[re.search(rf'\b({joined})\b', source).group(1)].append(f'{path.removeprefix(MOD + "/")}:{number}')
    return {name: sorted(found.get(name, [])) for name in names}


def entries(rev):
    """The three State view buttons: visibility, enabled trigger, click effect, tooltip and position."""
    window = gui(rev, 'sd_window_access')
    triggers, effects = first(window, 'triggers'), first(window, 'effects')
    layout = read(rev, GUI_LAYOUT)
    rows = {}
    for button in BUTTONS:
        click = first(effects, f'{button}_click')
        block = re.search(r'buttonType\s*=\s*\{\s*name\s*=\s*"' + button + r'"(.*?)\n\t\t\}', layout, re.S).group(1)
        position = re.search(r'position\s*=\s*\{\s*x\s*=\s*(\d+)\s*y\s*=\s*(\d+)', block).groups()
        root_effects = first(first(click, 'hidden_effect'), 'ROOT')
        rows[button] = {
            'visible': render(first(triggers, f'{button}_visible')),
            'enabled': render(first(triggers, f'{button}_click_enabled')),
            'prices': 'religion_proselytization_cost = yes' in render(click),
            'options': next(n for n, _, _, _ in root_effects if n.startswith('add_')),
            'stores': render([i for i in root_effects if i[0] == 'set_variable']),
            'resets_selection': 'current_missionary_options_selected' in render(click),
            'tooltip': re.search(r'pdx_tooltip\s*=\s*(\w+)', block).group(1),
            'position': tuple(int(v) for v in position),
        }
    return rows


def confirm(rev):
    """The player_context confirmation window: gate, confirm, exit and selection effects."""
    window = gui(rev, 'religion_list_selection')
    gate = first(first(window, 'triggers'), 'religion_button_confirm_click_enabled')
    effects = first(window, 'effects')
    relations = []
    for name, operator, value, _ in gate:
        if name == 'NOT' and len(value) == 1:
            inner, inner_op, inner_value, _ = value[0]
            if inner == 'has_political_power':
                relations.append(('pp', 'inclusive' if inner_op == '<' else inner_op, inner_value))
            elif inner == 'check_variable':
                key, op, amount, _ = inner_value[0]
                relations.append((key, 'inclusive' if op == '<' else op, amount))
        elif name == 'has_political_power':
            relations.append(('pp', 'strict' if operator == '>' else operator, value))
        elif name == 'check_variable' and value[0][0] == 'currentMoney':
            key, op, amount, _ = value[0]
            relations.append((key, 'strict' if op == '>' else op, amount))
    return {'context': first(window, 'context_type'), 'dirty': first(window, 'dirty'),
            'ai': render(first(window, 'ai_enabled')), 'gate': render(gate), 'relations': relations,
            'confirm': render(first(effects, 'religion_button_confirm_click')),
            'exit': render(first(effects, 'exit_button_click')),
            'select': render(first(effects, 'religion_button_click'))}


def mission_chain(items):
    """The var:religion_conversion_state block that adds the mission counters, wherever it is nested."""
    for name, _, value, _ in items:
        if not isinstance(value, list):
            continue
        if name == 'var:religion_conversion_state' and first(value, 'else') is not None:
            return value
        found = mission_chain(value)
        if found is not None:
            return found
    return None


def missions(rev):
    """Selection value -> mission counter and amount added by finalize, and their monthly countdown."""
    body, _ = definition(read(rev, LIVE), 'finalize_religion_campaign_effect')
    target = mission_chain(body)
    mapping = {}
    for name, _, clause, _ in target:
        if name not in ('if', 'else_if'):
            continue
        value = first(first(first(clause, 'limit'), 'check_variable'), 'ROOT.current_missionary_options_selected')
        (counter, _, amount, _), = first(clause, 'add_to_variable')
        mapping[int(value)] = (counter, D(amount))
    drift = render(definition(read(rev, DRIFT), 'mission_drift')[0])
    campaign = render(definition(read(rev, CAMPAIGN_TRIGGER), 'state_has_religion_campaign')[0])
    counted = {c for c, _ in mapping.values() if f'subtract_from_variable = {{ {c} = 1 }}' in drift}
    gated = {c for c, _ in mapping.values() if f'{c} > 0' in campaign}
    return mapping, counted, gated, 'else = {  }' in render(target)


def builders(rev):
    """Option list builder -> selection values it can add."""
    text = read(rev, LIVE)
    found = {}
    for name in ('add_all_missionary_options', 'add_state_atheist_missionary_options'):
        found[name] = sorted({int(v) for v in re.findall(r'current_missionary_options\s*=\s*(\d+)',
                                                          render(definition(text, name)[0]))})
    return found


def pulse(rev):
    body = render(definition(read(rev, PULSE), 'monthly_education_pulse')[0])
    gate = re.match(r'if = \{ limit = \{ ([^}]*) \}', body).group(1).strip()
    return {'gate': gate, 'drift_call': 'religous_drift_every_state_call = yes' in body,
            'ai_replay': body.count('religous_drift_every_state_call = yes') - 1}


def payments(rev):
    """Every literal cwic_change_money in the live campaign and the religion decisions."""
    rows = []
    text = read(rev, LIVE)
    body, start = definition(text, 'finalize_religion_campaign_effect')
    elective = 'cwic_try_elective_spend = yes' in render(body)
    call = re.compile(r'\bcwic_try_elective_spend\s*=\s*yes' if elective else r'\bcwic_change_money\s*=\s*yes')
    money_offset = call.search(text, start).start()
    pp_expression = re.search(r'set_temp_variable = \{ religion_campaign_pp_payment = \{ [^}]* \} \}',
                              render(body)).group(0)
    gate = confirm(rev)
    relation = ' '.join(f'{k} {r}' for k, r, _ in gate['relations'])
    rows.append({'family': 'religion_campaign', 'file': LIVE, 'line': line_of(text, money_offset),
                 'definition': 'finalize_religion_campaign_effect',
                 'entry': 'religion_list_selection religion_button_confirm_click',
                 'scope': 'ROOT (player_context country)', 'payer': 'ROOT',
                 'debit': 'ROOT.pros_cost_money ' + ('(recomputed at confirm, must equal the stored price)' if elective
                                                     else '(stored at the State view click)'),
                 'pp': pp_expression, 'api': 'elective' if elective else 'legacy',
                 'timing': 'confirm click, ' + ('before the mission write' if elective else 'after the mission write'),
                 'gate': gate['gate'], 'gate_relation': relation,
                 'reward': 'var:religion_conversion_state mission counter +12', 'ai': gate['ai'],
                 'class': 'elective_purchase'})
    text = read(rev, DECISIONS)
    for match in CALL.finditer(re.sub(r'#[^\n]*', lambda m: ' ' * len(m.group(0)), text)):
        owner = [(category, name, value) for category, _, block, _ in parse(text) if isinstance(block, list)
                 for name, _, value, offset in block if isinstance(value, list) and offset <= match.start()][-1]
        rows.append(decision_row(text, line_of(text, match.start()), owner))
    return rows


def decision_row(text, line, owner):
    category, name, value = owner
    timeout = render(first(value, 'timeout_effect'))
    expression = re.search(r'money_change_temp = (\w+)', timeout).group(1)
    sources = re.findall(rf'{expression} = (\w+)', timeout)
    return {'family': 'religious_decisions', 'file': DECISIONS, 'line': line, 'definition': f'{category}.{name}',
            'entry': 'mission timeout_effect (days_mission_timeout ' + first(value, 'days_mission_timeout') + ')',
            'scope': 'country taking the mission', 'payer': None, 'debit': None,
            'pp': None, 'api': 'legacy receipt', 'timing': 'every mission timeout while active',
            'gate': None, 'gate_relation': 'none',
            'reward': f'+{expression} D ({" x ".join(sources)}); Sunni mission +1 per owned state',
            'ai': 'invite ai_will_do factor 0', 'class': 'grant'}


def census(rev=ORACLE):
    return payments(rev)


def sources(rev):
    """Source files a later --compare migration check needs, keyed by path."""
    return {path: read(rev, path) for path in FILES}


def invariants(rev):
    """Everything a migration must keep token-identical besides the payment itself."""
    mapping, counted, gated, empty_else = missions(rev)
    gate = confirm(rev)
    return {'prices': [(r['hdi_above'], r['hdi_below'], tuple(r['categories']), r['price_pp'], r['price_d'])
                       for r in prices(rev)],
            'entries': entries(rev), 'builders': builders(rev), 'missions': mapping,
            'exit': gate['exit'], 'select': gate['select'], 'pulse': pulse(rev)}


SHARED_TRIGGER = 'religion_campaign_target_allowed'
TARGET_CHECK = (f'var:religion_conversion_state = {{ NOT = {{ state_has_religion_campaign = yes }} '
                f'{SHARED_TRIGGER} = yes }}')
SELECTION_CHECK = ('check_variable = { current_missionary_options_selected > 0 } is_in_array = { array = '
                   'current_missionary_options value = current_missionary_options_selected }')
RESET = 'set_variable = { current_missionary_options_selected = 0 }'


def expected_finalize(old_body):
    """Approved finalize body built from the oracle mission chain and PP payment."""
    chain = render(first(old_body, 'var:religion_conversion_state'))
    pp = render(first(old_body, 'ROOT')[:2])
    return render(parse(f'''ROOT = {{ if = {{ limit = {{ {SELECTION_CHECK} {TARGET_CHECK} }}
 set_temp_variable = {{ religion_shown_pp = pros_cost_pp }}
 set_temp_variable = {{ religion_shown_money = pros_cost_money }}
 var:religion_conversion_state = {{ religion_proselytization_cost = yes }}
 if = {{ limit = {{ check_variable = {{ pros_cost_pp = religion_shown_pp }}
   check_variable = {{ pros_cost_money = religion_shown_money }} has_political_power > var:pros_cost_pp }}
  set_temp_variable = {{ cwic_elective_cost = pros_cost_money }}
  cwic_try_elective_spend = yes
  if = {{ limit = {{ check_variable = {{ cwic_elective_paid = 1 }} }}
   var:religion_conversion_state = {{ {chain} }}
   ROOT = {{ {pp} {RESET} set_variable = {{ religion_conversion_state = 0 }}
    set_variable = {{ religion_conversion_open = 0 }} }} }} }} }} }}'''))


def expected_gui(old_text):
    """Approved State_Category.txt render built from the oracle by the approved substitutions."""
    text = render(parse(old_text))
    window = first(first(parse(old_text), 'scripted_gui'), 'religion_list_selection')
    gate = render(first(first(window, 'triggers'), 'religion_button_confirm_click_enabled'))
    effects = first(window, 'effects')
    enabled = render(first(first(first(first(parse(old_text), 'scripted_gui'), 'sd_window_access'), 'triggers'),
                           'Religion_Prosyletize_click_enabled'))
    swaps = [(gate, f'{SELECTION_CHECK} {TARGET_CHECK} has_political_power > var:pros_cost_pp '
                    'check_variable = { currentMoney > pros_cost_money }', 1),
             (render(first(effects, 'religion_button_confirm_click')), 'finalize_religion_campaign_effect = yes', 1),
             ('exit_button_click = { set_variable = { religion_conversion_open = 0 } }',
              f'exit_button_click = {{ {RESET} set_variable = {{ religion_conversion_open = 0 }} }}', 1),
             (enabled, f'{SHARED_TRIGGER} = yes', 3),
             ('_missionary_options = yes set_variable = { religion_conversion_open = 1 }',
              f'_missionary_options = yes {RESET} set_variable = {{ religion_conversion_open = 1 }}', 3)]
    for old, new, count in swaps:
        if text.count(old) != count:
            raise ValueError(f'oracle GUI shape changed: {old[:60]}')
        text = text.replace(old, new)
    return text, enabled


def compare(old, new):
    """Check the worktree migration against the oracle sources and the approved shape."""
    failures = []
    old_defs = {n: v for n, _, v, _ in parse(old[LIVE])}
    new_items = parse(new[LIVE])
    new_defs = {n: v for n, _, v, _ in new_items}
    if len(new_items) != len(new_defs) or set(new_defs) != set(old_defs):
        failures.append('CWIC_Religion_GUI.txt definitions added, removed or duplicated')
    for name, body in old_defs.items():
        if name != 'finalize_religion_campaign_effect' and render(new_defs.get(name, [])) != render(body):
            failures.append(f'{name} changed')
    if render(new_defs.get('finalize_religion_campaign_effect', [])) != \
            expected_finalize(old_defs['finalize_religion_campaign_effect']):
        failures.append('finalize_religion_campaign_effect does not match the approved elective form')
    if CALL.search(re.sub(r'#[^\n]*', '', new[LIVE])):
        failures.append('cwic_change_money remains in CWIC_Religion_GUI.txt')
    gui_text, enabled = expected_gui(old[STATE_GUI])
    if render(parse(new[STATE_GUI])) != gui_text:
        failures.append('State_Category.txt does not match the approved religion gates and resets')
    old_triggers = {n: render(v) for n, _, v, _ in parse(old[CAMPAIGN_TRIGGER])}
    new_triggers = {n: render(v) for n, _, v, _ in parse(new[CAMPAIGN_TRIGGER])}
    if new_triggers != {**old_triggers, SHARED_TRIGGER: enabled}:
        failures.append(f'{CAMPAIGN_TRIGGER} must add only {SHARED_TRIGGER} with the oracle entry body')
    for path in (DRIFT, PULSE, DECISIONS, SCRIPTED_LOC):
        if render(parse(old[path])) != render(parse(new[path])):
            failures.append(f'{path} changed')
    for path in (LOCALISATION, GUI_LAYOUT):
        if old[path] != new[path]:
            failures.append(f'{path} changed')
    return failures


def cell(value):
    if isinstance(value, (list, tuple)):
        return ' | '.join(map(cell, value))
    if isinstance(value, Decimal):
        return f'{value.normalize():f}'
    return '' if value is None else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rev', default=ORACLE, help=f'git revision (default {ORACLE}); "worktree" for files on disk')
    parser.add_argument('--rows', action='store_true', help='print one TSV row per treasury call')
    parser.add_argument('--prices', action='store_true', help='print one TSV row per HDI band and category group')
    parser.add_argument('--compare', action='store_true', help='check the worktree against the approved migration')
    args = parser.parse_args()
    if args.compare:
        failures = compare(sources(ORACLE), sources(None))
        print('\n'.join(failures) or 'compare OK: religion campaign matches the approved migration')
        return bool(failures)
    rev = None if args.rev == 'worktree' else args.rev
    if args.rows:
        print('\t'.join(COLUMNS))
        for row in census(rev):
            print('\t'.join(cell(row[c]) for c in COLUMNS))
        return 0
    if args.prices:
        print('hdi_above\thdi_below\tcategories\tbase_pp\tbase_d\tpp_factor\td_factor\tprice_pp\tprice_d')
        for r in prices(rev):
            print('\t'.join(cell(r[k]) for k in ('hdi_above', 'hdi_below', 'categories', 'pp', 'd', 'pp_factor',
                                                 'd_factor', 'price_pp', 'price_d')))
        return 0
    rows = census(rev)
    print(f'treasury calls: {len(rows)} ' + str(dict(collections.Counter(r['class'] for r in rows))))
    for row in rows:
        print(f'  {row["file"]}:{row["line"]} {row["definition"]} payer {row["payer"]} class {row["class"]}')
    table = prices(rev)
    print(f'prices: {len(table)} band x category cells, D {min(r["price_d"] for r in table)}..'
          f'{max(r["price_d"] for r in table)}, PP {min(r["price_pp"] for r in table)}..'
          f'{max(r["price_pp"] for r in table)}; unpriced categories x1: '
          f'{next((r["categories"] for r in table if r["fallthrough"]), [])}')
    gate = confirm(rev)
    print(f'confirm: {gate["context"]}, dirty {gate["dirty"]}, ai {gate["ai"]}, relations {gate["relations"]}')
    print(f'exit: {gate["exit"]}')
    for button, entry in entries(rev).items():
        print(f'{button}: visible [{entry["visible"]}] options {entry["options"]} tooltip {entry["tooltip"]} '
              f'position {entry["position"]} resets selection {entry["resets_selection"]}')
    enabled = {e['enabled'] for e in entries(rev).values()}
    print(f'enabled triggers identical: {len(enabled) == 1}')
    mapping, counted, gated, empty_else = missions(rev)
    print(f'missions: {len(mapping)} selections, amounts {sorted({a for _, a in mapping.values()})}, '
          f'counted down {len(counted)}, in running trigger {len(gated)}, empty else {empty_else}')
    print(f'pulse: {pulse(rev)}')
    print(f'callers: {callers(rev, ("religion_proselytization_cost", "finalize_religion_campaign_effect"))}')
    for name, sites in stored_writes(rev).items():
        print(f'writes {name}: {cell(sites)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
