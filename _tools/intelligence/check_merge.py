"""Source and behavioral regression checks for the intelligence merge.

The small interpreter below executes the actual effect AST for state migration,
calculation and launch/closeout contracts. It is deliberately not an HOI4 engine
or a substitute for the native acceptance matrix in MERGE_ACCEPTANCE.md.
"""
from __future__ import annotations

import copy
import math
from pathlib import Path
import re
import subprocess
import unittest

MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
TOKEN = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|>=|<=|!=|[{}=<>]|[^\s{}=<>!#]+')


def parse(text):
    tokens = [m[0] for m in TOKEN.finditer(text) if not m[0].startswith('#')]
    pos = 0

    def block(nested=False):
        nonlocal pos
        result = []
        while pos < len(tokens) and tokens[pos] != '}':
            key = tokens[pos].strip('"')
            pos += 1
            if pos >= len(tokens) or tokens[pos] not in ('=', '>', '<', '>=', '<=', '!='):
                # Clausewitz also permits bare lists (traits, filters, mouse
                # buttons). Variable/effect blocks are checked separately.
                result.append(('__value__', '=', key))
                continue
            op = tokens[pos]
            pos += 1
            if tokens[pos] == '{':
                pos += 1
                value = block(True)
            elif (
                tokens[pos].strip('"').lower() in ('rgb', 'hsv')
                and pos + 1 < len(tokens)
                and tokens[pos + 1] == '{'
            ):
                pos += 2
                value = block(True)
            else:
                value = tokens[pos].strip('"')
                pos += 1
            result.append((key, op, value))
        if nested:
            if pos >= len(tokens):
                raise ValueError('Unclosed block')
            pos += 1
        return result

    result = block()
    if pos != len(tokens):
        raise ValueError(f'Unexpected closing brace at token {pos}')
    return result


def definitions(*names):
    result = {}
    for name in names:
        result.update({k: v for k, _, v in parse((MOD / name).read_text(encoding='utf-8-sig'))})
    return result


class ScriptState:
    def __init__(self, defs, variables=None, flags=(), missions=()):
        self.defs = defs
        self.variables = dict(variables or {})
        self.flags = set(flags)
        self.missions = set(missions)
        self.arrays = {}
        self.calls = []
        self.stubs = set()
        self.random = 0.5
        self.tag = 'USA'
        self.rule_off = False
        self.owns_fbk_core = False

    def key(self, key):
        if '^' in key:
            stem, index = key.split('^', 1)
            return f'{stem}^{int(self.value(index))}'
        return key

    def value(self, value):
        try:
            return float(value)
        except ValueError:
            if '^' in value:
                stem, index = value.split('^', 1)
                if index == 'num':
                    return len(self.arrays.get(stem, []))
                if stem in self.arrays:
                    i = int(self.value(index))
                    return self.arrays[stem][i] if 0 <= i < len(self.arrays[stem]) else 0
            return self.variables.get(self.key(value), 0)

    def condition(self, entries):
        def one(key, op, value):
            if key in ('AND', 'limit'):
                return self.condition(value)
            if key == 'OR':
                return any(one(*item) for item in value)
            if key == 'NOT':
                return not self.condition(value)
            if key == 'check_variable':
                return all({'=': a == b, '>': a > b, '<': a < b,
                            '>=': a >= b, '<=': a <= b, '!=': a != b}[cmp]
                           for left, cmp, right in value
                           for a, b in [(self.value(left), self.value(right))])
            if key == 'has_variable':
                return self.key(value) in self.variables
            if key == 'has_country_flag':
                return value in self.flags
            if key == 'has_active_mission':
                return value in self.missions
            if key == 'is_in_array':
                data = {k: v for k, _, v in value}
                if set(data) == {'array', 'value'}:
                    array, item = data['array'], data['value']
                else:
                    (array, item), = data.items()
                return self.value(item) in self.arrays.get(array, [])
            if key == 'always':
                return value == 'yes'
            if key == 'exists':
                return True
            if key == 'CWIC_espionage_enabled_trigger':
                return (value == 'yes') != self.rule_off
            if key == 'tag':
                return value == self.tag
            if key == 'any_owned_state':
                return self.owns_fbk_core
            if re.fullmatch(r'[A-Z]{3}', key):
                return self.condition(value)  # another country's scope, read from the same state
            if key.startswith('var:'):
                return self.condition(value)
            if key in self.defs:
                return self.condition(self.defs[key]) == (value == 'yes')
            raise NotImplementedError(('trigger', key))
        return all(one(*entry) for entry in entries)

    def run(self, name):
        self.calls.append(name)
        if name not in self.stubs:
            self.execute(self.defs[name])

    def execute(self, entries):
        previous_if = None
        for key, _, value in entries:
            if key in ('if', 'else_if', 'else'):
                cond = key == 'else' or self.condition([x for x in value if x[0] == 'limit'])
                run = cond and (key == 'if' or previous_if is False)
                if key == 'if':
                    previous_if = False
                if run:
                    self.execute([x for x in value if x[0] != 'limit'])
                    previous_if = True
                continue
            if key in ('set_variable', 'set_temp_variable', 'add_to_variable',
                       'add_to_temp_variable', 'subtract_from_variable',
                       'subtract_from_temp_variable', 'multiply_variable',
                       'multiply_temp_variable', 'divide_variable',
                       'divide_temp_variable'):
                for target, _, source in value:
                    target = self.key(target)
                    a, b = self.variables.get(target, 0), self.value(source)
                    self.variables[target] = {
                        'set_variable': lambda: b,
                        'set_temp_variable': lambda: b,
                        'add_to_variable': lambda: a + b,
                        'add_to_temp_variable': lambda: a + b,
                        'subtract_from_variable': lambda: a - b,
                        'subtract_from_temp_variable': lambda: a - b,
                        'multiply_variable': lambda: a * b,
                        'multiply_temp_variable': lambda: a * b,
                        'divide_variable': lambda: a / b,
                        'divide_temp_variable': lambda: a / b,
                    }[key]()
            elif key in ('clamp_variable', 'clamp_temp_variable'):
                data = {k: v for k, _, v in value}
                target = self.key(data['var'])
                self.variables[target] = min(self.value(data['max']), max(self.value(data['min']), self.value(data['var'])))
            elif key == 'round_variable':
                self.variables[self.key(value)] = math.floor(self.value(value) + 0.5)
            elif key == 'set_variable_to_random':
                target = value if isinstance(value, str) else dict((k, v) for k, _, v in value)['var']
                result = self.random
                if isinstance(value, list):
                    data = dict((k, v) for k, _, v in value)
                    low, high = float(data.get('min', 0)), float(data.get('max', 1))
                    result = low + result * (high-low)
                    if data.get('integer') == 'yes':
                        result = min(high-1, math.floor(result))
                self.variables[self.key(target)] = result
            elif key == 'set_country_flag':
                self.flags.add(value if isinstance(value, str) else dict((k, v) for k, _, v in value)['flag'])
            elif key == 'clr_country_flag':
                self.flags.discard(value)
            elif key == 'activate_mission':
                self.missions.add(value)
            elif key == 'remove_mission':
                self.missions.discard(value)
            elif key == 'clear_array':
                self.arrays[value] = []
            elif key in ('add_to_array', 'remove_from_array'):
                data = {k: v for k, _, v in value}
                if key == 'remove_from_array' and 'array' in data and 'index' in data:
                    items = self.arrays.setdefault(data['array'], [])
                    idx = int(self.value(data['index']))
                    if 0 <= idx < len(items):
                        items.pop(idx)
                elif key == 'remove_from_array' and 'array' in data and 'value' in data:
                    items = self.arrays.setdefault(data['array'], [])
                    item = self.value(data['value'])
                    if item in items:
                        items.remove(item)
                else:
                    for array, _, source in value:
                        items = self.arrays.setdefault(array, [])
                        item = self.value(source)
                        if key == 'add_to_array':
                            items.append(item)
                        elif item in items:
                            items.remove(item)
            elif key == 'for_each_loop':
                data = dict((k, v) for k, _, v in value)
                # the engine's defaults: the value is "v" and the index "i" unless named
                for index, elem in enumerate(list(self.arrays.get(data['array'], []))):
                    self.variables[data.get('index', 'i')] = index
                    self.variables[data.get('value', 'v')] = elem
                    self.execute([x for x in value if x[0] not in ('array', 'index', 'value')])
            elif key.startswith('var:'):
                self.execute(value)
            elif key in ('add_opinion_modifier', 'add_political_power', 'country_event', 'log', 'custom_effect_tooltip'):
                self.calls.append(key)
            elif re.fullmatch(r'[A-Z]{3}', key):
                self.execute(value)  # another country's scope, written to the same state
            elif key in self.defs or key in self.stubs:
                self.run(key)
            else:
                raise NotImplementedError(('effect', key))


DEFS = definitions('common/scripted_effects/CWIC_Espionage_lifecycle_effects.txt',
    'common/scripted_effects/IC_Espionage_effects.txt',
    'common/scripted_effects/IC_Espionage_Trait_Effects.txt',
    'common/scripted_effects/Espionage_Scripting_Special_Effects.txt',
    'common/scripted_effects/USA_MKUltra_mknaomi_effects.txt',
    'common/scripted_effects/Espionage_WIA_Pulse.txt',
    'common/scripted_effects/CWIC_Espionage_completion_effects.txt',
    'common/scripted_effects/CWIC_Espionage_projects_effects.txt',
    'common/scripted_triggers/CWIC_Espionage_lifecycle_triggers.txt',
    'common/scripted_triggers/CWIC_Espionage_completion_triggers.txt',
    'common/scripted_effects/CWIC_Espionage_api_effects.txt',
    'common/scripted_triggers/CWIC_Espionage_api_triggers.txt')


class MergeContracts(unittest.TestCase):
    def state(self, **values):
        defaults = dict(current_page=1, selected_squad_origin=1,
            num_espionage_paramilitary_squads=2, currentMoney=1000,
            selected_operation_index_id_token=7, selected_operation_index_mission_type=11,
            selected_operation_index_risk=3, selected_operation_base_cost=100,
            selected_operation_base_duration=60, selected_operation_index_target=2,
            **{'paramilitary_squad_id_status^0': 1})
        for member in range(1, 6):
            defaults[f'paramilitary_operative_squad_unit_{member}_casualty_exposure_rate^1'] = 4
        defaults.update(values)
        state = ScriptState(DEFS, defaults)
        # Use the shipped member defaults, including their legacy sentinels.
        count = state.value('num_espionage_paramilitary_squads')
        state.variables['num_espionage_paramilitary_squads'] = 1
        state.variables['CWIC_espionage_trait_page'] = 1  # defaults index by the trait page (stage 2)
        for member in range(1, 6):
            state.run(f'generate_skill_traits_default_member_{member}')
        state.variables['num_espionage_paramilitary_squads'] = count
        return state

    def test_archived_legacy_reports_never_reopen_or_reward(self):
        cases = [('mknaomi', 'assay_only', 4), ('mknaomi', 'stockpiled', 5),
                 ('mknaomi', 'reference_only', 4), ('mkoften', 'toxicology_only', 4),
                 ('mkoften', 'anomaly_canvass', 5)]
        for dossier, disposition, terminal in cases:
            with self.subTest(dossier=dossier, disposition=disposition):
                prefix = f'USA_mkultra_{dossier}'
                s = self.state(**{prefix+'_state': 3, 'USA_mkultra_progress': 43})
                s.flags.update([prefix+'_archived', prefix+'_'+disposition])
                s.missions.add(prefix+'_review')
                s.run('USA_mkultra_migrate_mknaomi_archives')
                self.assertEqual(s.value(prefix+'_state'), terminal)
                self.assertNotIn(prefix+'_review', s.missions)
                self.assertEqual(s.value('USA_mkultra_progress'), 43)
                before = copy.deepcopy((s.variables, s.flags, s.missions))
                s.run('USA_mkultra_migrate_mknaomi_archives')
                self.assertEqual(before, (s.variables, s.flags, s.missions))

    def test_cancelled_foreclosed_and_active_files_remain_distinct(self):
        for dossier, old in [('mknaomi', 5), ('mkoften', 4)]:
            prefix = f'USA_mkultra_{dossier}'
            for cancelled, expected in [(True, 9), (False, 10)]:
                s = self.state(**{prefix+'_state': old})
                if cancelled:
                    s.flags.add(prefix+'_cancelled')
                s.run('USA_mkultra_migrate_mknaomi_archives')
                self.assertEqual(s.value(prefix+'_state'), expected)
            for active in (2, 3, 6, 7):
                s = self.state(**{prefix+'_state': active})
                s.run('USA_mkultra_migrate_mknaomi_archives')
                self.assertEqual(s.value(prefix+'_state'), active)

    def test_correct_squad_and_applicable_bonuses(self):
        base = self.state()
        base.run('CWIC_espionage_calculate_selected_operation')
        improved = self.state()
        improved.variables.update({
            'paramilitary_operative_squad_unit_1_installation_demolition_success^1': .15,
            'paramilitary_operative_squad_synergy_sabotage_stealth_bonus^1': .2,
            'paramilitary_operative_squad_synergy_covert_logistics_bonus^1': .1,
            'paramilitary_operative_squad_synergy_operation_planning_speed^1': .25,
            'paramilitary_operative_squad_synergy_airfield_sabotage_efficiency^1': .2,
            'paramilitary_operative_squad_synergy_installation_demolition_success^2': .9})
        improved.run('CWIC_espionage_calculate_selected_operation')
        self.assertGreater(improved.value('selected_operation_success'), base.value('selected_operation_success'))
        self.assertLess(improved.value('selected_operation_detection'), base.value('selected_operation_detection'))
        self.assertAlmostEqual(improved.value('selected_operation_cost_millions'), 90)
        self.assertAlmostEqual(improved.value('selected_operation_index_cost'), 0.09)
        self.assertEqual(improved.value('selected_operation_index_mission_duration'), 39)
        self.assertGreater(improved.value('selected_operation_strength'), base.value('selected_operation_strength'))

    def test_probability_bounds_and_repeatable_preview(self):
        s = self.state()
        s.variables['paramilitary_operative_squad_synergy_installation_demolition_success^1'] = 20
        s.variables['paramilitary_operative_squad_synergy_sabotage_stealth_bonus^1'] = 20
        s.variables['paramilitary_operative_squad_synergy_operation_planning_speed^1'] = 20
        s.run('CWIC_espionage_calculate_selected_operation')
        self.assertLessEqual(s.value('selected_operation_success'), 0.95)
        self.assertGreaterEqual(s.value('selected_operation_detection'), 0.05)
        self.assertEqual(s.value('selected_operation_index_mission_duration'), 1)
        before = copy.deepcopy(s.variables)
        s.run('CWIC_espionage_calculate_selected_operation')
        self.assertEqual(before, s.variables)

    def test_all_base_mission_tables_are_bounded(self):
        for family in range(1, 27):
            for risk in range(1, 7):
                with self.subTest(family=family, risk=risk):
                    s = self.state(selected_operation_index_mission_type=family,
                                   selected_operation_index_risk=risk)
                    s.run('CWIC_espionage_calculate_selected_operation')
                    for field in ('success', 'detection', 'casualty'):
                        self.assertGreaterEqual(s.value('selected_operation_'+field), 0)
                        self.assertLessEqual(s.value('selected_operation_'+field), 1)

    def test_launch_snapshots_survive_selection_changes_and_double_callbacks(self):
        s = self.state()
        s.run('launch_operation_effect')
        self.assertAlmostEqual(s.value('currentMoney'), 999.9)
        self.assertIn('Espionage_Operation_Slot_1', s.missions)
        snapshots = {k: v for k, v in s.variables.items() if k.startswith('slot_one_')}
        s.variables.update(current_page=2, selected_squad_origin=2,
            selected_operation_index_target=99, selected_operation_index_id_token=3,
            selected_operation_base_cost=10000, selected_operation_index_risk=6)
        s.run('launch_operation_effect')
        self.assertAlmostEqual(s.value('currentMoney'), 999.9)
        self.assertEqual(snapshots, {k: v for k, v in s.variables.items() if k.startswith('slot_one_')})
        s.stubs.update(('CWIC_espionage_dispatch_operation_outcome', 'CWIC_espionage_resolve_casualties'))
        s.run('operation_closeout_effect')
        s.run('operation_closeout_effect')
        self.assertEqual(s.calls.count('CWIC_espionage_dispatch_operation_outcome'), 1)
        self.assertEqual(s.calls.count('CWIC_espionage_resolve_casualties'), 1)
        self.assertEqual(s.value('history_target'), 2)
        self.assertAlmostEqual(s.value('currentMoney'), 999.9)
        self.assertEqual(s.value('current_operations'), 0)
        self.assertEqual(s.value('paramilitary_squad_id_status^0'), 1)

    def test_service_ledger_counts_each_closed_operation_once(self):
        for roll, succeeded in ((0.0, 1), (0.999, 0)):
            s = self.state()
            s.run('launch_operation_effect')
            s.stubs.update(('CWIC_espionage_dispatch_operation_outcome', 'CWIC_espionage_resolve_casualties'))
            s.random = roll
            s.run('operation_closeout_effect')
            s.run('operation_closeout_effect')
            self.assertEqual(s.value('CWIC_esp_ledger_completed'), 1)
            self.assertEqual(s.value('CWIC_esp_ledger_succeeded'), s.value('slot_one_successful'))
            self.assertEqual(s.value('CWIC_esp_ledger_detected'), s.value('slot_one_detected'))
            self.assertEqual(s.value('CWIC_esp_ledger_failed'), 1 - s.value('slot_one_successful'))
            self.assertEqual(s.value('CWIC_esp_ledger_unseen'), 1 - s.value('slot_one_detected'))
            self.assertLessEqual(s.value('CWIC_esp_ledger_succeeded'), 1)

    def test_unready_operations_do_not_charge_or_launch(self):
        cases = [dict(selected_operation_index_id_token=token) for token in (0, 9999, 20055)]
        cases += [dict(currentMoney=0), dict(selected_squad_origin=3),
                  {'operative_1_wia^1': 1}, {'paramilitary_squad_id_status^0': 2}]
        for values in cases:
            with self.subTest(values=values):
                s = self.state(**values)
                balance = s.value('currentMoney')
                s.run('launch_operation_effect')
                self.assertEqual(s.value('currentMoney'), balance)
                self.assertNotIn('Espionage_Operation_Slot_1', s.missions)

    def test_casualties_use_the_launched_squad_and_probability_endpoints(self):
        for chance, roll, fate in [(0, .8, 'safe'), (1, .8, 'wia'), (1, 0, 'kia')]:
            s = self.state()
            s.run('launch_operation_effect')
            s.variables['current_page'] = 2
            s.random = roll
            for member in range(1, 6):
                s.variables[f'slot_one_member_{member}_casualty'] = chance
                s.stubs.add(f'remove_current_operative_{member}')
            s.run('CWIC_espionage_resolve_casualties')
            for member in range(1, 6):
                self.assertEqual(s.value(f'operative_{member}_wia^2'), 0)
                self.assertEqual(s.value(f'operative_{member}_wia^1'), 3 if fate == 'wia' else 0)
                self.assertEqual(s.value(f'operative_{member}_kia^1'), int(fate == 'kia'))

    def test_recovery_uses_stored_squad_ids(self):
        s = self.state(**{'operative_1_wia^1': 3, 'operative_2_wia^4': 1})
        s.arrays['paramilitary_squad_id'] = [1, 4]
        s.run('wia_recovery_effect')
        self.assertEqual(s.value('operative_1_wia^1'), 2)
        self.assertEqual(s.value('operative_2_wia^4'), 0)
        self.assertEqual(s.value('operative_1_wia^0'), 0)

    def test_existing_inflight_save_migrates_without_another_payment(self):
        s = self.state(current_page=2, slot_one_mission_token=7,
            slot_one_risk=3, slot_one_time_duration=60,
            selected_squad_slot_1_Current_Page_Ref=1)
        s.missions.add('Espionage_Operation_Slot_1')
        s.arrays['local_possible_operations_id_token'] = [7]
        s.arrays['local_possible_operations_operation_type'] = [11]
        s.run('CWIC_espionage_reconcile_operation')
        self.assertEqual(s.value('slot_one_operation_active'), 1)
        self.assertEqual(s.value('slot_one_snapshot_version'), 1)
        self.assertEqual(s.value('currentMoney'), 1000)
        self.assertEqual(s.value('current_page'), 2)
        self.assertIn('Espionage_Operation_Slot_1', s.missions)
        before = copy.deepcopy(s.variables)
        s.run('CWIC_espionage_reconcile_operation')
        self.assertEqual(before, s.variables)

    def test_changed_source_structure_and_variable_assignments(self):
        repo = MOD.parent
        mb = subprocess.check_output(['git', 'merge-base', 'origin/development-branch', 'HEAD'],
            cwd=repo, text=True).strip()
        tracked = subprocess.check_output(['git', '-c', 'core.safecrlf=false', 'diff',
            '--name-only', mb], cwd=repo, text=True).splitlines()
        untracked = subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'],
            cwd=repo, text=True).splitlines()

        def walk(body):
            for key, _, value in body:
                if isinstance(value, list):
                    if key in ('set_variable', 'set_temp_variable', 'add_to_variable',
                               'subtract_from_variable', 'multiply_variable', 'divide_variable'):
                        self.assertNotIn('__value__', [x[0] for x in value], key)
                    walk(value)
        for name in set(tracked + untracked):
            path = repo / name
            if not path.is_file() or MOD not in path.parents or path.suffix not in ('.txt', '.gui', '.gfx', '.yml'):
                continue
            with self.subTest(path=name):
                data = path.read_bytes()
                self.assertNotIn(b'\0', data)
                if path.suffix == '.yml':
                    self.assertTrue(data.startswith(b'\xef\xbb\xbf'), name)
                else:
                    walk(parse(data.decode('utf-8-sig')))

    def test_engine_comparison_and_building_damage_syntax(self):
        # Engine-generated documentation allows only =, < and > in shorthand
        # check_variable blocks. damage_building's damage takes a literal.
        for name in ('common/scripted_effects/CWIC_Espionage_lifecycle_effects.txt',
                     'common/scripted_triggers/CWIC_Espionage_lifecycle_triggers.txt'):
            text = (MOD / name).read_text(encoding='utf-8-sig')
            self.assertNotRegex(text, r'check_variable\s*=\s*\{[^{}]*(?:<=|>=)')
        text = (MOD / 'common/scripted_effects/IC_Espionage_effects.txt').read_text(encoding='utf-8-sig')
        self.assertFalse('damage = ROOT.slot_one_damage' in text,
                         'damage_building requires a literal damage amount')

    def test_multi_slot_reconcile_preserves_slots_2_and_3(self):
        s = self.state(
            esp_s1_active=1, esp_s1_selected_squad_slot_1=0, esp_s1_slot_one_mission_token=7,
            esp_s2_active=1, esp_s2_selected_squad_slot_1=1, esp_s2_slot_one_mission_token=8,
            esp_s3_active=1, esp_s3_selected_squad_slot_1=2, esp_s3_slot_one_mission_token=9,
            current_operations=1,
            **{'paramilitary_squad_id_status^0': 2,
               'paramilitary_squad_id_status^1': 2,
               'paramilitary_squad_id_status^2': 2},
        )
        s.missions.update(('Espionage_Operation_Slot_1', 'Espionage_Operation_Slot_2', 'Espionage_Operation_Slot_3'))
        s.arrays['current_operation_list'] = [7, 8, 9]
        s.run('CWIC_espionage_reconcile_operation')
        self.assertEqual(s.value('current_operations'), 3)
        self.assertEqual(s.value('esp_s2_active'), 1)
        self.assertEqual(s.value('esp_s3_active'), 1)
        before = copy.deepcopy(s.variables)
        s.run('CWIC_espionage_reconcile_operation')
        self.assertEqual(before, s.variables)
        # Dropping Slot 2's mission releases only Slot 2 and its squad.
        s.missions.remove('Espionage_Operation_Slot_2')
        s.run('CWIC_espionage_reconcile_operation')
        self.assertEqual(s.value('esp_s2_active'), 0)
        self.assertEqual(s.value('paramilitary_squad_id_status^1'), 1)
        self.assertEqual(s.value('current_operations'), 2)
        self.assertEqual(s.value('esp_s1_active'), 1)
        self.assertEqual(s.value('esp_s3_active'), 1)
        self.assertNotIn(8, s.arrays['current_operation_list'])

    def test_abort_slots_release_mission_and_squad_without_refund(self):
        s = self.state(
            esp_s1_active=1, esp_s1_selected_squad_slot_1=0, esp_s1_slot_one_mission_token=7,
            esp_s2_active=1, esp_s2_selected_squad_slot_1=1, esp_s2_slot_one_mission_token=8,
            esp_s3_active=1, esp_s3_selected_squad_slot_1=2, esp_s3_slot_one_mission_token=9,
            current_operations=3, currentMoney=999.5,
            **{'paramilitary_squad_id_status^0': 2,
               'paramilitary_squad_id_status^1': 2,
               'paramilitary_squad_id_status^2': 2},
        )
        s.missions.update(('Espionage_Operation_Slot_1', 'Espionage_Operation_Slot_2', 'Espionage_Operation_Slot_3'))
        s.arrays['current_operation_list'] = [7, 8, 9]
        s.run('CWIC_espionage_abort_slot_2')
        self.assertNotIn('Espionage_Operation_Slot_2', s.missions)
        self.assertEqual(s.value('esp_s2_active'), 0)
        self.assertEqual(s.value('paramilitary_squad_id_status^1'), 1)
        self.assertEqual(s.value('current_operations'), 2)
        self.assertNotIn(8, s.arrays['current_operation_list'])
        self.assertAlmostEqual(s.value('currentMoney'), 999.5)
        s.run('CWIC_espionage_abort_slot_1')
        s.run('CWIC_espionage_abort_slot_3')
        self.assertEqual(s.value('current_operations'), 0)
        self.assertEqual(s.value('paramilitary_squad_id_status^0'), 1)
        self.assertEqual(s.value('paramilitary_squad_id_status^2'), 1)
        self.assertEqual(s.arrays['current_operation_list'], [])
        self.assertAlmostEqual(s.value('currentMoney'), 999.5)

    def test_mia_fifo_queue_preserves_captures_across_squads(self):
        s = self.state(
            CWIC_espionage_aar_pending=1,
            selected_squad_slot_1_Current_Page_Ref=1,
            history_target=2,
            slot_one_successful=1,
            **{'operative_1_mia^1': 1, 'operative_1_mia^2': 1},
        )
        s.run('CWIC_espionage_after_action')
        self.assertEqual(s.value('CWIC_esp_mia_pending_1'), 1)
        self.assertEqual(s.value('CWIC_esp_mia_page_1'), 1)
        self.assertEqual(s.value('CWIC_esp_mia_target_1'), 2)
        self.assertEqual(s.calls.count('country_event'), 1)
        # Second capture on the same seat in squad 2 queues instead of overwriting.
        s.variables.update(
            CWIC_espionage_aar_pending=1,
            selected_squad_slot_1_Current_Page_Ref=2,
            history_target=3,
        )
        s.run('CWIC_espionage_after_action')
        self.assertEqual(s.value('CWIC_esp_mia_page_1'), 1)
        self.assertEqual(s.value('CWIC_esp_mia_target_1'), 2)
        self.assertEqual(s.arrays['CWIC_esp_mia_q_page_1'], [2])
        self.assertEqual(s.arrays['CWIC_esp_mia_q_target_1'], [3])
        self.assertEqual(s.calls.count('country_event'), 1)
        # Exchanging the first promotes the second and notifies.
        s.variables['CWIC_esp_seat'] = 1
        s.run('CWIC_espionage_exchange_operative')
        self.assertEqual(s.value('operative_1_mia^1'), 0)
        self.assertEqual(s.value('CWIC_esp_mia_pending_1'), 1)
        self.assertEqual(s.value('CWIC_esp_mia_page_1'), 2)
        self.assertEqual(s.value('CWIC_esp_mia_target_1'), 3)
        self.assertEqual(s.calls.count('country_event'), 2)
        s.variables['CWIC_esp_seat'] = 1
        s.run('CWIC_espionage_exchange_operative')
        self.assertEqual(s.value('operative_1_mia^2'), 0)
        self.assertEqual(s.value('CWIC_esp_mia_pending_1'), 0)
        self.assertEqual(s.arrays['CWIC_esp_mia_q_page_1'], [])

    def test_mknaomi_1970_order_guards_and_terminal_preservation(self):
        stubs = (
            'USA_mkultra_clamp_variables', 'USA_mkultra_recompute_slot_states',
            'USA_mkultra_gui_reconcile', 'USA_mkultra_mark_gui_dirty',
            'USA_mkultra_evaluate_basic_inquiry',
        )
        # Uncommissioned (state 1) forecloses to 10 and never sets cache_retained.
        for fn in ('USA_mkultra_resolve_1970_cbrn_comply', 'USA_mkultra_resolve_1970_cbrn_conceal'):
            s = self.state(USA_mkultra_mknaomi_state=1)
            s.stubs.update(stubs)
            s.run(fn)
            self.assertEqual(s.value('USA_mkultra_mknaomi_state'), 10, fn)
            self.assertNotIn('USA_mkultra_mknaomi_cache_retained', s.flags, fn)
        # Review states (3, 7) archive cleanly, free the slot, and remove review missions.
        for start in (3, 7):
            s = self.state(USA_mkultra_mknaomi_state=start, USA_mkultra_mknaomi_slot=1)
            s.missions.update(('USA_mkultra_mknaomi_review', 'USA_mkultra_mknaomi_final_review'))
            s.stubs.update(stubs)
            s.run('USA_mkultra_resolve_1970_cbrn_comply')
            self.assertEqual(s.value('USA_mkultra_mknaomi_state'), 4)
            self.assertEqual(s.value('USA_mkultra_mknaomi_slot'), 0)
            self.assertFalse(s.missions)
            s2 = self.state(USA_mkultra_mknaomi_state=start, USA_mkultra_mknaomi_slot=2)
            s2.missions.update(('USA_mkultra_mknaomi_review', 'USA_mkultra_mknaomi_final_review'))
            s2.stubs.update(stubs)
            s2.run('USA_mkultra_resolve_1970_cbrn_conceal')
            self.assertEqual(s2.value('USA_mkultra_mknaomi_state'), 5)
            self.assertEqual(s2.value('USA_mkultra_mknaomi_slot'), 0)
            self.assertIn('USA_mkultra_mknaomi_cache_retained', s2.flags)
            self.assertFalse(s2.missions)
        # Terminal states 8, 9, 10 are never overwritten.
        for terminal in (8, 9, 10):
            for fn in ('USA_mkultra_resolve_1970_cbrn_comply', 'USA_mkultra_resolve_1970_cbrn_conceal'):
                s = self.state(USA_mkultra_mknaomi_state=terminal)
                s.stubs.update(stubs)
                s.run(fn)
                self.assertEqual(s.value('USA_mkultra_mknaomi_state'), terminal, (terminal, fn))
        # Artichoke apply trigger & Grill Flame timeout/cancel invariants.
        mk_trig = (MOD / 'common/scripted_triggers/USA_MKUltra_mknaomi_triggers.txt').read_text('utf-8-sig')
        self.assertRegex(mk_trig, r'USA_mkultra_can_apply_artichoke_finding_trigger\s*=\s*\{[^}]*USA_mkultra_charter_active_trigger\s*=\s*yes')
        self.assertRegex(mk_trig, r'USA_mkultra_can_apply_artichoke_finding_trigger\s*=\s*\{[^}]*USA_mkultra_artichoke_stage\s*=\s*3')
        mk_dec = (MOD / 'common/decisions/USA_MKUltra_mknaomi_decisions.txt').read_text('utf-8-sig')
        self.assertIn('USA_mkultra_resolve_grill_flame_skeptical = yes', mk_dec)
        self.assertNotIn('timeout_effect = {\n\t\t\talways = no', mk_dec)
        mk_oa = (MOD / 'common/on_actions/USA_MKUltra_on_actions.txt').read_text('utf-8-sig')
        self.assertIn('set_variable = { USA_mkultra_mknaomi_state = 10 }', mk_oa)


    # ----------------------------------------------------------------- Content API
    API_EFFECTS = ('cwic_esp_grant_service', 'cwic_esp_add_project', 'cwic_esp_remove_project',
                   'cwic_esp_change_network_strength', 'cwic_esp_change_blackmail_tokens',
                   'cwic_esp_add_squad_experience', 'cwic_esp_launch_operation',
                   'cwic_esp_abort_operation')
    API_TRIGGERS = ('cwic_esp_has_service', 'cwic_esp_has_squad', 'cwic_esp_has_ready_squad',
                    'cwic_esp_has_project', 'cwic_esp_slot_active', 'cwic_esp_has_free_slot',
                    'cwic_esp_operation_running', 'cwic_esp_network_at_least',
                    'cwic_esp_blackmail_at_least')

    def test_api_projects_respect_sponsors_and_are_idempotent(self):
        s = self.state()
        s.arrays['black_ops_project_list'] = [100]
        for pid in (1000, 1000, 1, 20000, 20050):
            s.variables['esp_project_id_temp'] = pid
            s.run('cwic_esp_add_project')
        self.assertEqual(s.arrays['black_ops_project_list'], [100, 1000, 1, 20000, 20050])
        for pid in (500, 501, 2, 6, 99999):  # Soviet, title-only and unknown projects
            s.variables['esp_project_id_temp'] = pid
            s.run('cwic_esp_add_project')
        self.assertEqual(s.arrays['black_ops_project_list'], [100, 1000, 1, 20000, 20050])
        self.assertEqual(s.calls.count('log'), 5)
        sov = self.state()
        sov.tag = 'SOV'
        sov.arrays['black_ops_project_list'] = []
        for pid in (500, 501, 1000):
            sov.variables['esp_project_id_temp'] = pid
            sov.run('cwic_esp_add_project')
        self.assertEqual(sov.arrays['black_ops_project_list'], [500])  # 501 needs an FBK core
        sov.owns_fbk_core = True
        sov.variables['esp_project_id_temp'] = 501
        sov.run('cwic_esp_add_project')
        self.assertEqual(sov.arrays['black_ops_project_list'], [500, 501])
        s.variables['esp_project_id_temp'] = 1000
        s.run('cwic_esp_remove_project')
        self.assertNotIn(1000, s.arrays['black_ops_project_list'])
        self.assertIn('CWIC_espionage_reset_project_views', s.calls)

    def test_api_does_nothing_with_the_rule_off(self):
        s = self.state(esp_project_id_temp=1000, esp_network_target_temp=7, esp_network_change_temp=0.5,
                       esp_squad_page_temp=1, esp_experience_change_temp=500, esp_slot_temp=1)
        s.rule_off = True
        s.arrays['black_ops_project_list'] = []
        before = dict(s.variables)
        for name in self.API_EFFECTS[1:]:
            s.run(name)
        self.assertEqual(s.arrays['black_ops_project_list'], [])
        self.assertEqual(s.calls.count('cwic_esp_inactive_tooltip'), len(self.API_EFFECTS) - 1)
        changed = {k for k in s.variables if s.variables[k] != before.get(k)} - {'esp_launch_ok_temp'}
        self.assertEqual(changed, set())
        for name in self.API_TRIGGERS:
            self.assertFalse(s.condition([(name, '=', 'yes')]), name)

    def test_api_network_strength_establishes_and_clamps(self):
        s = self.state(esp_network_target_temp=7, esp_network_change_temp=0.5)
        s.run('cwic_esp_change_network_strength')
        self.assertEqual(s.value('espionage_network_status^7'), 1)
        self.assertAlmostEqual(s.value('network_strength^7'), 0.5)
        s.variables.update(esp_network_change_temp=0.8)
        s.run('cwic_esp_change_network_strength')
        self.assertAlmostEqual(s.value('network_strength^7'), 1)
        s.variables.update(esp_network_change_temp=-3)
        s.run('cwic_esp_change_network_strength')
        self.assertAlmostEqual(s.value('network_strength^7'), 0)
        s.variables.update(esp_network_min_temp=0.4)
        self.assertFalse(s.condition([('cwic_esp_network_at_least', '=', 'yes')]))
        s.variables.update(esp_network_change_temp=0.4)
        s.run('cwic_esp_change_network_strength')
        self.assertTrue(s.condition([('cwic_esp_network_at_least', '=', 'yes')]))
        fresh = self.state(esp_network_target_temp=9, esp_network_change_temp=-0.2)
        fresh.run('cwic_esp_change_network_strength')  # a fall never establishes a network
        self.assertEqual(fresh.value('espionage_network_status^9'), 0)

    def test_api_blackmail_only_for_gladio_members(self):
        s = self.state(Gladio_Blackmail_Tokens=98, esp_blackmail_change_temp=5)
        s.arrays['GLADIO_MEMBER'] = [11, 12]
        s.variables['PREV.id'] = 13
        s.run('cwic_esp_change_blackmail_tokens')
        self.assertEqual(s.value('Gladio_Blackmail_Tokens'), 98)
        self.assertIn('log', s.calls)
        s.variables['PREV.id'] = 12
        s.run('cwic_esp_change_blackmail_tokens')
        self.assertEqual(s.value('Gladio_Blackmail_Tokens'), 99)
        s.variables.update(esp_blackmail_change_temp=-200)
        s.run('cwic_esp_change_blackmail_tokens')
        self.assertEqual(s.value('Gladio_Blackmail_Tokens'), 0)

    def test_api_squad_experience_levels_up_and_restores_slot_one(self):
        values = {'selected_squad_slot_1_Current_Page_Ref': 2, 'esp_squad_page_temp': 1,
                  'esp_experience_change_temp': 350,
                  'paramilitary_operative_squad_leader_type^1': 160,
                  'operative_3_mia^1': 1}
        for m in range(2, 6):
            values[f'paramilitary_operative_squad_unit_{m}_type^1'] = 161
        for m in range(1, 6):
            values[f'paramilitary_operative_squad_unit_{m}_level^1'] = 1
        s = self.state(**values)
        s.run('cwic_esp_add_squad_experience')
        # 350 experience: level 1 -> 2 at 100, 2 -> 3 at 200, 50 left over
        self.assertEqual(s.value('paramilitary_operative_squad_unit_1_level^1'), 3)
        self.assertAlmostEqual(s.value('operative_1_current_experience^1'), 50)
        self.assertEqual(s.value('paramilitary_operative_squad_unit_3_level^1'), 1)  # missing operative
        self.assertEqual(s.value('operative_3_current_experience^1'), 0)
        self.assertEqual(s.value('selected_squad_slot_1_Current_Page_Ref'), 2)
        for bad in (0, 3):
            b = self.state(**dict(values, esp_squad_page_temp=bad))
            b.run('cwic_esp_add_squad_experience')
            self.assertEqual(b.value('operative_1_current_experience^1'), 0)
            self.assertIn('log', b.calls)

    def test_api_launch_uses_the_launch_gate_and_restores_the_selection(self):
        selection = dict(current_page=2, selected_squad_origin=2, selected_operation_index_id_token=3,
                         selected_operation_index_target=5, selected_operation_index_risk=4)
        call = dict(esp_squad_page_temp=1, esp_op_token_temp=7, esp_op_index_temp=0,
                    esp_op_target_temp=2, esp_op_personnel_target_temp=0, esp_op_family_temp=11,
                    esp_op_risk_temp=3, esp_op_cost_temp=100)
        # The slot cap reads the native agency_upgrade_number; one slot is free either way.
        s = self.state(**selection, **call)
        s.stubs.add('CWIC_espionage_update_counter_intelligence')
        s.run('cwic_esp_launch_operation')
        self.assertEqual(s.value('esp_launch_ok_temp'), 1)
        self.assertIn('Espionage_Operation_Slot_1', s.missions)
        self.assertEqual(s.value('slot_one_mission_token'), 7)
        self.assertEqual(s.value('slot_one_target'), 2)
        self.assertEqual(s.value('slot_one_personnel_target'), 2)  # defaulted to the target
        self.assertLess(s.value('currentMoney'), 1000)
        for k, v in selection.items():
            self.assertEqual(s.value(k), v, k)
        refused = [dict(currentMoney=0), dict(esp_op_token_temp=9999), {'operative_1_wia^1': 1},
                   dict(esp_squad_page_temp=3), dict(esp_op_family_temp=27), dict(esp_op_risk_temp=0)]
        for values in refused:
            with self.subTest(values=values):
                r = self.state(**selection, **dict(call, **values))
                r.stubs.add('CWIC_espionage_update_counter_intelligence')
                balance = r.value('currentMoney')
                r.run('cwic_esp_launch_operation')
                self.assertEqual(r.value('esp_launch_ok_temp'), 0)
                self.assertNotIn('Espionage_Operation_Slot_1', r.missions)
                self.assertEqual(r.value('currentMoney'), balance)
                for k, v in selection.items():
                    self.assertEqual(r.value(k), v, k)

    def test_api_abort_and_slot_triggers(self):
        s = self.state(esp_s1_active=0, slot_one_mission_token=7, selected_squad_slot_1=0,
                       current_operations=1, esp_slot_temp=1, esp_op_token_temp=7,
                       **{'paramilitary_squad_id_status^0': 2})
        s.missions.add('Espionage_Operation_Slot_1')
        s.arrays['current_operation_list'] = [7]
        self.assertTrue(s.condition([('cwic_esp_slot_active', '=', 'yes')]))
        self.assertTrue(s.condition([('cwic_esp_operation_running', '=', 'yes')]))
        s.run('cwic_esp_abort_operation')
        self.assertNotIn('Espionage_Operation_Slot_1', s.missions)
        self.assertEqual(s.value('paramilitary_squad_id_status^0'), 1)
        self.assertFalse(s.condition([('cwic_esp_slot_active', '=', 'yes')]))
        s.variables['esp_slot_temp'] = 4
        s.run('cwic_esp_abort_operation')
        self.assertIn('log', s.calls)

    def test_api_contract_matches_the_system(self):
        api = (MOD / 'common/scripted_effects/CWIC_Espionage_api_effects.txt').read_text(encoding='utf-8')
        trig = (MOD / 'common/scripted_triggers/CWIC_Espionage_api_triggers.txt').read_text(encoding='utf-8')
        defined = {k for k, _, _ in parse(api)} | {k for k, _, _ in parse(trig)}
        for name in self.API_EFFECTS + self.API_TRIGGERS:
            self.assertIn(name, defined)
        # Every changing helper checks the game rule first.
        for name, _, body in parse(api):
            if name in self.API_EFFECTS[1:]:
                first = [b for k, _, b in body if k in ('if', 'else_if')][0]
                self.assertIn(('CWIC_espionage_enabled_trigger', '=', 'no'), dict((k, v) for k, _, v in first)['limit'], name)
        # The sponsor list covers exactly the projects the project list can open.
        gui = (MOD / 'common/scripted_guis/IC_Espionage_Expansion.txt').read_text(encoding='utf-8-sig')
        start = gui.index('black_ops_projects_entry_button_click')
        clickable = {int(x) for x in re.findall(r'ROOT\.black_ops_project_list\^i = (\d+)', gui[start:start + 12000])}
        allowed = {int(x) for x in re.findall(r'esp_project_id_temp = (\d+)', trig[trig.index('cwic_esp_project_id_allowed_trigger = {'):])}
        self.assertEqual(allowed, clickable)
        # Launch writes every register the row click writes, and puts each one back.
        click = gui[gui.index('entry_button_click = {', gui.index('country_special_operations_selection_list')):]
        click = click[:click.index('CWIC_espionage_calculate_selected_operation')]
        written = set(re.findall(r'\b(selected_operation_[a-z_]+) = ', click))
        launch = api[api.index('cwic_esp_launch_operation = {'):api.index('cwic_esp_abort_operation = {')]
        for reg in written:
            self.assertIn(f'set_variable = {{ {reg} = ', launch, reg)
            self.assertRegex(launch, r'esp_api_saved_\w+ = ' + reg + r' \}', reg)
        # Tooltips exist in English.
        loc = (MOD / 'localisation/english/CWIC_Espionage_api_l_english.yml').read_text(encoding='utf-8-sig')
        for key in set(re.findall(r'custom_effect_tooltip = (\w+)', api)):
            self.assertIn(f' {key}:0 "', loc, key)

    def test_content_uses_the_api_not_raw_espionage_variables(self):
        raw = re.compile(r'\b(add_to_array|remove_from_array|set_variable|add_to_variable|subtract_from_variable)\s*=\s*\{\s*'
                         r'(?:array\s*=\s*)?(?:[A-Z]{3}\.)?(black_ops_project_list|network_strength\^|Gladio_Blackmail_Tokens|operative_\d_current_experience)')
        own = re.compile(r'(?i)espionage|gladio|mkultra|psychotron')
        offenders = []
        for folder in ('common/national_focus', 'common/decisions', 'events'):
            for path in sorted((MOD / folder).glob('*.txt')):
                if own.search(path.name):
                    continue
                text = re.sub(r'#[^\n]*', '', path.read_text(encoding='utf-8-sig', errors='replace'))
                if raw.search(text):
                    offenders.append(str(path.relative_to(MOD)))
        self.assertEqual(offenders, [], 'Content writes Black Operations variables directly; use the cwic_esp_* API')

if __name__ == '__main__':
    unittest.main(verbosity=2)
