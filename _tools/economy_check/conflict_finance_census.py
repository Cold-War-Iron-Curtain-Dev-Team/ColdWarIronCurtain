"""Census of Finance outcomes in the Malayan Emergency and South Vietnam state actions.

Classifies every treasury call in IC_Malaya_Effects.txt and VIE_Effects.txt against the
oracle revision: who pays, the price, the gate the action shows, other parties' legs,
reachability and class. Reproduce from the repository root:

  python _tools/economy_check/conflict_finance_census.py            # summary
  python _tools/economy_check/conflict_finance_census.py --rows     # one TSV row per action
  python _tools/economy_check/conflict_finance_census.py --rev worktree
  python _tools/economy_check/conflict_finance_census.py --compare
 """
import argparse
import collections
import re
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ordinary_finance_census import TIMED_FLAG  # noqa: E402
from special_project_census import first, parse, read, render  # noqa: E402

ORACLE = 'd2976ac85c'
MALAYA = 'common/scripted_effects/IC_Malaya_Effects.txt'
MALAYA_TRIGGERS = 'common/scripted_triggers/MLA_scripted_triggers.txt'
MALAYA_GUI = 'common/scripted_guis/MLA_gui.txt'
MALAYA_AI = 'common/scripted_effects/MLA_scripted_effects.txt'
STARTUP = 'common/on_actions/on_startup_defines.txt'
MLA_FOCUS = 'common/national_focus/MLA_50s.txt'
VIE = 'common/scripted_effects/VIE_Effects.txt'
VIE_TRIGGERS = 'common/scripted_triggers/VIE_Triggers.txt'
REQ_FILES = ('MLA_misc_l_english.yml', 'ENG_misc_l_english.yml', 'NBO_misc_l_english.yml',
             'SIA_misc_l_english.yml', 'SWK_misc_l_english.yml')
# List builders in IC_Malaya_Effects.txt and the decision families they add.
BUILDERS = {'add_islamist_state_decisions': 1800, 'add_nbo_state_decisions': 1200,
            'add_openg_abang_state_decisions': 1300, 'add_tungku_rahman_state_decisions': 1400,
            'add_white_rajah_state_decisions': 1500, 'add_mla_borneo_state_decisions': 1600,
            'add_mla_religion_state_decisions': 1700, 'add_thai_state_decisions': 1900}
COLUMNS = ('system', 'id', 'actors', 'file', 'line', 'debit_d', 'gate_d', 'text_d', 'gate_pp', 'row_pp',
           'other_legs', 'gate_relation', 'class')
D = Decimal


def line_of(text, offset):
    return text.count('\n', 0, offset) + 1


def definition(text, name):
    return next(v for n, _, v, _ in parse(text) if n == name)


def malaya_branches(body):
    for name, _, clause, offset in body:
        if name != 'if':
            continue
        limit = render(first(clause, 'limit', []))
        match = re.search(r'ROOT\.malaya_gui_decisions_list\^i = (\d+)', limit)
        if match:
            yield int(match.group(1)), clause, offset
        elif 'malaya_state_decision_enabled = yes' in limit:
            yield from malaya_branches(clause)


def money_legs(items, text, scope=()):
    """Return signed legacy and elective amounts, excluding entry resets."""
    legs = []
    for index, (name, _, value, offset) in enumerate(items):
        if not isinstance(value, list):
            continue
        if name == 'set_temp_variable':
            for key, _, amount, _ in value:
                if key == 'cwic_elective_cost' and D(amount):
                    legs.append(('/'.join(scope) or 'THIS', -D(amount), line_of(text, offset)))
                elif key == 'money_change_temp' and re.fullmatch(r'-?[\d.]+', amount):
                    legs.append(('/'.join(scope) or 'THIS', D(amount), line_of(text, offset)))
                elif key == 'money_change_temp':
                    legs.append(('/'.join(scope) or 'THIS', amount, line_of(text, offset)))
        else:
            legs += money_legs(value, text, scope + (name,))
    return legs


def malaya_actors(rev):
    """Decision family -> countries whose list receives it, from startup and focus callers."""
    actors = collections.defaultdict(set)
    startup = parse(read(rev, STARTUP))

    def walk(items, tag=None):
        for name, _, value, _ in items:
            if not isinstance(value, list):
                continue
            if name == 'add_to_array':
                for key, _, number, _ in value:
                    if key == 'malaya_gui_decisions_list' and tag:
                        actors[int(number) // 100 * 100].add(tag)
            walk(value, name if re.fullmatch(r'[A-Z]{3}', name or '') else tag)

    def builders(items, tag):
        for name, _, value, _ in items:
            if name in BUILDERS and value == 'yes':
                actors[BUILDERS[name]].add(tag)
            elif isinstance(value, list):
                builders(value, name if re.fullmatch(r'[A-Z]{3}', name or '') else tag)

    walk(startup)
    builders(parse(read(rev, MLA_FOCUS)), 'MLA')
    return actors


def malaya_rows(rev):
    text = read(rev, MALAYA)
    body = next(v for n, _, v, _ in parse(text) if n == 'mla_malaya_state_pseudo_decision_effect')
    triggers = read(rev, MALAYA_TRIGGERS)
    enabled = next(v for n, _, v, _ in parse(triggers) if n == 'malaya_state_decision_enabled')
    gates = {}
    for _, _, clause, offset in first(enabled, 'OR'):
        rendered = render(clause)
        number = int(re.search(r'ROOT\.malaya_gui_decisions_list\^i = (\d+)', rendered).group(1))
        cash = re.findall(r'ROOT\.currentMoney > ([\d.]+)', rendered)
        power = re.findall(r'has_political_power > ([\d.]+)', rendered)
        gates[number] = (D(cash[0]) if cash else None, D(power[0]) if power else None, line_of(triggers, offset))
    texts = {}
    for name in REQ_FILES:
        loc = read(rev, f'localisation/english/{name}')
        for key, number, value in re.findall(r'^ (\w+_StateDec_REQ_(\d{4})):\d* "(.*)"$', loc, re.M):
            funds = re.search(r'Funds\S*\s+above\s+\S*\$([\d.]+)([MB])', value)
            texts[int(number)] = D(funds.group(1)) / (1000 if funds.group(2) == 'M' else 1) if funds else None
    actors = malaya_actors(rev)
    rows = []
    for number, clause, offset in malaya_branches(body):
        effects = [item for item in clause if item[0] != 'limit']
        legs = money_legs(effects, text)
        root = [amount for scope, amount, _ in legs if scope == 'ROOT']
        others = [(scope, amount) for scope, amount, _ in legs if scope != 'ROOT']
        debit = -root[0] if root else D(0)
        if first(effects, 'ROOT') and 'cwic_try_elective_spend' in render(first(effects, 'ROOT')):
            effects = first(effects, 'if')
        gate, gate_pp, gate_line = gates[number]
        power = sum((D(v) for n, _, v, _ in effects if n == 'add_political_power'), D(0))
        if gate is None:
            relation = 'none'
        else:
            relation = 'equal' if gate == debit else ('below_debit' if gate < debit else 'above_debit')
        family = number // 100 * 100
        row_actors = sorted(actors.get(family, ()))
        if not debit:
            kind = 'free_action'
        elif not row_actors:
            kind = 'unreachable_purchase'
        else:
            kind = 'elective_purchase'
        rows.append({'system': 'malaya', 'id': number, 'actors': ' '.join(row_actors) or '-', 'file': MALAYA,
                     'line': line_of(text, offset), 'debit_d': debit, 'gate_d': gate, 'text_d': texts.get(number),
                     'gate_pp': gate_pp, 'row_pp': power, 'other_legs': others, 'gate_relation': relation,
                     'class': kind, 'money_lines': [line for _, _, line in legs], 'gate_line': gate_line})
    return rows


def vie_rows(rev):
    text = read(rev, VIE)
    triggers = read(rev, VIE_TRIGGERS)
    effects, gates = parse(text), parse(triggers)
    rows = []
    for action, effect, trigger in (('open_diplomacy', 'VIE_OpenDiplomacy_effect', 'VIE_Can_Open_Diplomacy_trigger'),
                                    ('promise_funds', 'VIE_PromiseFunds_effect', 'VIE_Can_Promise_Funds_trigger')):
        gate = {}
        for _, _, clause, offset in first(next(v for n, _, v, _ in gates if n == trigger), 'OR'):
            rendered = render(clause)
            display = int(re.search(r'VIE_STATE_DISPLAY = (\d+)', rendered).group(1))
            gate[display] = (D(re.search(r'currentMoney > ([\d.]+)', rendered).group(1)),
                             D(re.search(r'has_political_power > ([\d.]+)', rendered).group(1)))
        body = next(v for n, _, v, _ in effects if n == effect)
        for name, _, clause, offset in body:
            rendered = render(clause)
            display = re.search(r'VIE_STATE_DISPLAY = (\d+)', rendered)
            if not display:
                continue
            display = int(display.group(1))
            legs = money_legs(clause, text)
            cash, power_gate = gate[display]
            debit = -legs[0][1] if legs else D(0)
            rewards = first(clause, 'if', clause)
            limit = render(first(clause, 'limit', []))
            relation = 'equal' if cash == debit else ('below_debit' if cash < debit else 'above_debit')
            rows.append({'system': f'vie_{action}', 'id': display, 'actors': 'VIE', 'file': VIE,
                         'line': line_of(text, offset), 'debit_d': debit, 'gate_d': cash, 'text_d': None,
                         'gate_pp': power_gate,
                         'row_pp': sum((D(v) for n, _, v, _ in rewards if n == 'add_political_power'), D(0)),
                         'other_legs': [], 'gate_relation': relation,
                         'class': 'gated_purchase' if (f'{trigger} = yes' in limit or
                                                      'vie_open_eligible = 1' in limit) else 'ungated_purchase',
                         'money_lines': [line for _, _, line in legs]})
    remit = next(v for n, _, v, _ in effects if n == 'TRP_pay_commissariat_remittance')
    legs = money_legs(remit, text)
    rows.append({'system': 'trp_remittance', 'id': 0, 'actors': 'TRP->VIE', 'file': VIE,
                 'line': legs[0][2], 'debit_d': None, 'gate_d': None, 'text_d': None, 'gate_pp': None,
                 'row_pp': D(0), 'other_legs': [(scope, amount) for scope, amount, _ in legs],
                 'gate_relation': 'none', 'class': 'paired_transfer', 'money_lines': [line for _, _, line in legs]})
    return rows


def struggle_recheck(rev):
    """True when the Open Diplomacy struggle award re-evaluates the purchase gate after paying."""
    body = next(v for n, _, v, _ in parse(read(rev, VIE)) if n == 'VIE_OpenDiplomacy_effect')
    return any(name == 'if' and 'VIE_Can_Open_Diplomacy_trigger = yes' in render(first(clause, 'limit', []))
               and 'indochina_struggle_grant_pro_ethnic' in render(clause) for name, _, clause, _ in body)


def wealth_gates(rev):
    """Sect pseudo-decisions that require cash but never spend it."""
    triggers = read(rev, VIE_TRIGGERS)
    enabled = next(v for n, _, v, _ in parse(triggers) if n == 'vietnam_sect_pseudo_decision_enabled')
    gates = []
    for group in (v for n, _, v, _ in enabled if n == 'OR'):
        for _, _, clause, _ in group:
            rendered = render(clause)
            for amount in re.findall(r'currentMoney > ([\d.]+)', rendered):
                gates.append((int(re.search(r'list\^i = (\d+)', rendered).group(1)), D(amount)))
    return sorted(gates)


def census(rev=ORACLE):
    return malaya_rows(rev) + vie_rows(rev)


def sources(rev):
    paths = (MALAYA, MALAYA_TRIGGERS, MALAYA_GUI, MALAYA_AI, VIE, VIE_TRIGGERS)
    paths += tuple(f'localisation/english/{name}' for name in REQ_FILES)
    texts = {path: read(rev, path) for path in paths}
    if rev is None:
        texts[MALAYA] = TIMED_FLAG.sub(r'\1', texts[MALAYA])
    return texts


def canonical(text):
    return render(parse(text))


def normalize_cost(text):
    return re.sub(r'(cwic_elective_cost = )([\d.]+)',
                  lambda m: m.group(1) + str(D(m.group(2)).normalize()), text)


def normalize_award(items):
    result = []
    for name, op, value, offset in items:
        if isinstance(value, list) and 'indochina_struggle_grant_pro_ethnic' in render(value):
            value = [(n, o, sorted(v, key=lambda item: render([item])) if n == 'limit' else v, pos)
                     for n, o, v, pos in value]
        result.append((name, op, value, offset))
    return render(result)


def compare(old, new):
    """Compare the migration with oracle source, including the payment boundary."""
    failures = []

    def check(condition, message):
        if not condition:
            failures.append(message)

    for path, caller in ((MALAYA_GUI, 'malaya_state_decisions'), (MALAYA_AI, 'MAL_emergency_ai_turn')):
        def caller_body(source):
            items = parse(source[path])
            return render(first(first(items, 'scripted_gui', items), caller))

        expected = caller_body(old).replace('add_political_power = -25 ', '').replace(
            'set_country_flag = { flag = Recent_MLA_State_Decision days = 5 value = 1 } ', '')
        check(caller_body(new) == expected, f'{caller}: shared entry or wrapper changed')
    for path, count in ((MALAYA, 1), (VIE, 2)):
        check(canonical(new[path]).count('cwic_change_money = yes') == count, f'{path}: unexpected legacy call')

    old_malaya = definition(old[MALAYA], 'mla_malaya_state_pseudo_decision_effect')
    new_malaya = definition(new[MALAYA], 'mla_malaya_state_pseudo_decision_effect')
    old_rows = list(malaya_branches(old_malaya))
    new_rows = list(malaya_branches(new_malaya))
    check([n for n, _, _ in old_rows] == [n for n, _, _ in new_rows], 'Malaya row set or order changed')
    wrapper = first(new_malaya, 'if', [])
    check(render([item for item in wrapper if item[0] == 'limit']) ==
          canonical('limit = { malaya_state_decision_enabled = yes }') and
          len(new_malaya) == 2 and
          render(new_malaya[:1]) == canonical('set_temp_variable = { cwic_elective_cost = 0 }') and
          len(wrapper) == len(new_rows) + 1,
          'Malaya entry must reset cost and revalidate before rows')
    check(render(definition(new[MALAYA], 'mla_malaya_apply_decision')) ==
          canonical('ROOT = { add_political_power = -25 set_country_flag = '
                    '{ flag = Recent_MLA_State_Decision days = 5 value = 1 } }'),
          'Malaya PP and cooldown helper changed')
    check(render(definition(new[MALAYA], 'mla_malaya_recount_after_decision')) ==
          render([item for item in old_malaya if item[0] == 'hidden_effect']),
          'Malaya recount changed')

    old_by_id = {n: clause for n, clause, _ in old_rows}
    new_by_id = {n: clause for n, clause, _ in new_rows}
    prices = {}
    for number, clause in old_by_id.items():
        legs = money_legs(clause, old[MALAYA])
        root = [-amount for scope, amount, _ in legs if scope == 'ROOT']
        price = root[0] if root else D(0)
        prices[number] = price
        limit = render([item for item in clause if item[0] == 'limit'])
        rewards = render([item for item in clause if item[0] != 'limit'])
        if price:
            legacy = re.search(r'ROOT = \{ set_temp_variable = \{ money_change_temp = -[\d.]+ \} '
                               r'cwic_change_money = yes \}', rewards)
            if not legacy or len(root) != 1:
                failures.append(f'Malaya {number}: unexpected oracle debit')
                continue
            rewards = rewards[:legacy.start()] + rewards[legacy.end():]
        if number == 1104:
            rewards = re.sub(r'MLA = \{ set_temp_variable = \{ money_change_temp = -0\.08 \} '
                             r'cwic_change_money = yes \}',
                             'MLA = { set_temp_variable = { cwic_elective_cost = 0.08 } '
                             'cwic_try_elective_spend = yes }', rewards)
        rewards = canonical('mla_malaya_apply_decision = yes ' + rewards +
                            ' mla_malaya_recount_after_decision = yes')
        if price:
            expected = canonical(f'{limit} ROOT = {{ set_temp_variable = {{ cwic_elective_cost = {price} }} '
                                 f'cwic_try_elective_spend = yes }} if = {{ limit = '
                                 f'{{ check_variable = {{ cwic_elective_paid = 1 }} }} {rewards} }}')
        else:
            expected = canonical(f'{limit} {rewards}')
        check(number in new_by_id and normalize_cost(render(new_by_id[number])) == normalize_cost(expected),
              f'Malaya {number}: payment, order or rewards changed')

    gates = definition(new[MALAYA_TRIGGERS], 'malaya_state_decision_enabled')
    gate_rows = {}
    for _, _, clause, _ in first(gates, 'OR', []):
        match = re.search(r'ROOT\.malaya_gui_decisions_list\^i = (\d+)', render(clause))
        if match:
            gate_rows[int(match.group(1))] = clause
    texts = {}
    for filename in REQ_FILES:
        for _, number, value in re.findall(r'^ (\w+_StateDec_REQ_(\d{4})):\d* "(.*)"$',
                                           new[f'localisation/english/{filename}'], re.M):
            funds = re.findall(r'Funds\S*\s+above\s+\S*\$([\d.]+)([MB])', value)
            texts[int(number)] = [D(amount) / (1000 if unit == 'M' else 1) for amount, unit in funds]
    for number, price in prices.items():
        clause = gate_rows.get(number, [])
        cash = [v for n, _, v, _ in clause if n == 'check_variable' and isinstance(v, list)
                and any(k == 'ROOT.currentMoney' for k, _, _, _ in v)]
        all_cash = re.findall(r'ROOT\.currentMoney\s*([=<>])\s*([\d.]+)', render(clause))
        check((len(cash) == 1 and len(all_cash) == 1 and all_cash[0][0] == '>' and
               D(all_cash[0][1]) == price) if price else not all_cash,
              f'Malaya {number}: cash gate differs from debit')
        if price:
            check(texts.get(number) == [price], f'Malaya {number}: displayed funds differ from debit')

    old_vie = old[VIE]
    new_vie = new[VIE]
    check(render(definition(old_vie, 'TRP_pay_commissariat_remittance')) ==
          render(definition(new_vie, 'TRP_pay_commissariat_remittance')), 'TRP remittance changed')
    # Batch 7 (approved 2026-12-18) removed the nine sect cash gates and their money flags; nothing else may change.
    cash_gate = re.compile(r' check_variable = \{ currentMoney > \d+ \} NOT = \{ has_country_flag = '
                           r'(Five|Ten|Fifteen)_Money_Requirement_NOT_MET \}')
    old_sect = render(definition(old[VIE_TRIGGERS], 'vietnam_sect_pseudo_decision_enabled'))
    check(len(cash_gate.findall(old_sect)) == 9 and cash_gate.sub('', old_sect) ==
          render(definition(new[VIE_TRIGGERS], 'vietnam_sect_pseudo_decision_enabled')), 'sect wealth gates changed')
    for effect, trigger, is_open in (
            ('VIE_OpenDiplomacy_effect', 'VIE_Can_Open_Diplomacy_trigger', True),
            ('VIE_PromiseFunds_effect', 'VIE_Can_Promise_Funds_trigger', False)):
        before, after = definition(old_vie, effect), definition(new_vie, effect)
        gate_def = definition(old[VIE_TRIGGERS], trigger)
        check(render(gate_def) == render(definition(new[VIE_TRIGGERS], trigger)), f'{effect}: trigger changed')
        gate = {}
        for _, _, clause, _ in first(gate_def, 'OR', []):
            text = render(clause)
            match = re.search(r'VIE_STATE_DISPLAY = (\d+)', text)
            if match:
                gate[int(match.group(1))] = D(re.search(r'currentMoney > ([\d.]+)', text).group(1))
        expected_parts = [canonical('set_temp_variable = { cwic_elective_cost = 0 }')]
        if is_open:
            expected_parts.append(canonical('set_temp_variable = { vie_open_eligible = 0 } '
                'if = { limit = { VIE_Can_Open_Diplomacy_trigger = yes } '
                'set_temp_variable = { vie_open_eligible = 1 } }'))
        for name, _, clause, _ in before:
            text = render(clause)
            match = re.search(r'VIE_STATE_DISPLAY = (\d+)', render(first(clause, 'limit', [])))
            if match:
                display = int(match.group(1))
                limit = render([item for item in clause if item[0] == 'limit'])
                if is_open:
                    limit = limit.replace(f'{trigger} = yes', 'check_variable = { vie_open_eligible = 1 }')
                rewards = render([item for item in clause if item[0] != 'limit'])
                rewards = re.sub(r'set_temp_variable = \{ money_change_temp = -[\d.]+ \} '
                                 r'cwic_change_money = yes', '', rewards)
                expected_parts.append(canonical(f'{name} = {{ {limit} '
                    f'set_temp_variable = {{ cwic_elective_cost = {gate[display]} }} '
                    f'cwic_try_elective_spend = yes if = {{ limit = '
                    f'{{ check_variable = {{ cwic_elective_paid = 1 }} }} {rewards} }} }}'))
            else:
                if is_open:
                    text = text.replace(f'{trigger} = yes', 'check_variable = { vie_open_eligible = 1 }')
                    text = text.replace('limit = {', 'limit = { check_variable = { cwic_elective_paid = 1 }', 1)
                expected_parts.append(canonical(f'{name} = {{ {text} }}'))
        check(normalize_cost(normalize_award(after)) ==
              normalize_cost(normalize_award(parse(' '.join(expected_parts)))),
              f'{effect}: branches, award or payment changed')
    return failures


def cell(value):
    if isinstance(value, list):
        return ','.join(f'{s}:{a}' if isinstance(s, str) else str(s) for s, a in value) if value and \
            isinstance(value[0], tuple) else ','.join(map(str, value))
    return '' if value is None else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rev', default=ORACLE, help=f'git revision (default {ORACLE}); "worktree" for files on disk')
    parser.add_argument('--rows', action='store_true', help='print one TSV row per action')
    parser.add_argument('--compare', action='store_true', help='check the worktree against the oracle migration')
    args = parser.parse_args()
    if args.compare:
        failures = compare(sources(ORACLE), sources(None))
        print('\n'.join(failures) or 'compare OK: Malaya and VIE migrations match the oracle')
        return bool(failures)
    rev = None if args.rev == 'worktree' else args.rev
    rows = census(rev)
    if args.rows:
        print('\t'.join(COLUMNS))
        for row in rows:
            print('\t'.join(cell(row[c]) for c in COLUMNS))
        return 0
    calls = collections.Counter()
    for row in rows:
        calls[row['file']] += len(row['money_lines'])
    print('treasury calls ' + ', '.join(f'{Path(f).name} {n}' for f, n in calls.items()))
    for system in ('malaya', 'vie_open_diplomacy', 'vie_promise_funds', 'trp_remittance'):
        group = [r for r in rows if r['system'] == system]
        classes = collections.Counter(r['class'] for r in group)
        relations = collections.Counter(r['gate_relation'] for r in group if r['debit_d'])
        prices = sorted({r['debit_d'] for r in group if r['debit_d']})
        print(f'{system}: {len(group)} actions, classes {dict(classes)}, gate vs debit {dict(relations)}'
              + (f', D {prices[0]}..{prices[-1]}' if prices else ''))
    malaya = [r for r in rows if r['system'] == 'malaya']
    families = collections.defaultdict(list)
    for row in malaya:
        families[(row['id'] // 100 * 100, row['actors'])].append(row)
    for (family, actors), group in sorted(families.items()):
        ungated = sum(1 for r in group if r['debit_d'] and r['gate_d'] is None)
        print(f'  malaya {family}: actors {actors}, {len(group)} actions, {ungated} paid without a cash gate')
    print('  other legs: ' + '; '.join(f'{r["id"]} {cell(r["other_legs"])}' for r in malaya if r['other_legs']))
    print(f'  REQ funds text equals gate: '
          f'{sum(1 for r in malaya if r["text_d"] is not None and r["text_d"] == r["gate_d"])}, '
          f'differs: {sum(1 for r in malaya if r["text_d"] is not None and r["text_d"] != r["gate_d"])}')
    print(f'Open Diplomacy struggle award rechecks the purchase gate after paying: {struggle_recheck(rev)}')
    print(f'VIE sect wealth gates (no debit): {wealth_gates(rev)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
