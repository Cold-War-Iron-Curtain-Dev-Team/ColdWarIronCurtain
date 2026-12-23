"""Project campaign checks: Cuban Regime Change (100-116), Western Ukraine
(500-506), Baltics / Forest Brothers (510-516), CIA Tibetan Program (20000-20009),
Operation Valuable / Albania (20050-20054, 20056-20061), and Operation Gladio
(351-3518).

Run from the repository root:
    python -I "_tools/intelligence/check_projects.py"

The interpreter here is deliberately small. It executes the project effects and
the real current_entry_visible_trigger, so a prerequisite that can never be met
(the kind of dead end that stopped these chains before) fails a test.
"""
import math
import pathlib
import re
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_merge import MOD, parse  # noqa: E402

PROJECTS = 'common/scripted_effects/CWIC_Espionage_projects_effects.txt'
DOCS = pathlib.Path('G:/steamlbirary/steamapps/common/Hearts of Iron IV/documentation')


def load(*names):
    out = {}
    for name in names:
        out.update({k: v for k, _, v in parse((MOD / name).read_text(encoding='utf-8-sig'))})
    return out


DEFS = load(PROJECTS,
            'common/scripted_triggers/IC_Espionage.txt',
            'common/scripted_triggers/CWIC_Espionage_projects_triggers.txt',
            'common/scripted_triggers/CWIC_Espionage_lifecycle_triggers.txt')

SCOPE = re.compile(r'^(?:[A-Z]{3}|ROOT|THIS|PREV|FROM|var:.+|every_owned_state|every_core_state)$')
VAR_OPS = ('set_variable', 'set_temp_variable', 'add_to_variable', 'add_to_temp_variable',
           'subtract_from_variable', 'subtract_from_temp_variable',
           'multiply_variable', 'multiply_temp_variable',
           'divide_variable', 'divide_temp_variable')


class Game:
    """One country's variables, arrays and flags."""

    def __init__(self, tag):
        self.tag = tag
        self.vars = {}
        self.arrays = {}
        self.flags = set()
        self.global_flags = set()
        self.engine_effects = []      # (scope chain, effect name)
        self.events = []              # (effect name, event id)
        self.calls = []
        self.random = 0.5
        self.cuba_communist = True

    # --- values -----------------------------------------------------------
    @staticmethod
    def strip(name):
        for prefix in ('ROOT.', 'USA.', 'SOV.', 'THIS.'):
            if name.startswith(prefix):
                return name[len(prefix):]
        return name

    def value(self, raw):
        try:
            return float(raw)
        except (TypeError, ValueError):
            pass
        raw = self.strip(raw)
        if raw.endswith('.id'):
            return hash(raw) % 1000 + 5000          # an opaque, stable scope id
        if '^' in raw:
            stem, index = raw.split('^', 1)
            items = self.arrays.get(stem, [])
            if index == 'num':
                return len(items)
            i = int(self.value(index))
            return items[i] if 0 <= i < len(items) else 0
        return self.vars.get(raw, 0)

    def assign(self, raw, value):
        raw = self.strip(raw)
        if '^' in raw:
            stem, index = raw.split('^', 1)
            items = self.arrays.setdefault(stem, [])
            i = int(self.value(index))
            if not 0 <= i < len(items):
                raise IndexError(f'{stem}^{i} written outside 0..{len(items) - 1}')
            items[i] = value
        else:
            self.vars[raw] = value

    # --- triggers ---------------------------------------------------------
    def test(self, entries):
        return all(self.test_one(k, v) for k, _, v in entries)

    def test_one(self, key, value):
        if key in ('AND', 'limit'):
            return self.test(value)
        if key == 'OR':
            return any(self.test_one(k, v) for k, _, v in value)
        if key == 'NOT':
            return not self.test(value)
        if key == 'check_variable':
            return all({'=': a == b, '>': a > b, '<': a < b}[op]
                       for left, op, right in value
                       for a, b in [(self.value(left), self.value(right))])
        if key == 'has_country_flag':
            return value in self.flags
        if key == 'has_global_flag':
            return value in self.global_flags
        if key == 'tag':
            return value == self.tag
        if key == 'is_in_array':
            data = {k: v for k, _, v in value}
            if set(data) == {'array', 'value'}:
                array, item = data['array'], data['value']
            else:
                (array, item), = data.items()
            return self.value(item) in self.arrays.get(self.strip(array), [])
        if key == 'has_government':
            return self.cuba_communist
        if key == 'exists':
            return value == 'yes'
        if key in ('is_in_faction_with', 'is_subject_of'):
            return False
        if key in ('has_resistance', 'has_active_resistance', 'has_state_flag', 'state',
                   'is_core_of', 'always'):
            return value == 'yes' if value in ('yes', 'no') else True
        if SCOPE.match(key):
            return self.test(value)
        if key in DEFS:
            return self.test(DEFS[key]) == (value == 'yes')
        raise NotImplementedError(('trigger', key))

    # --- effects ----------------------------------------------------------
    def run(self, name):
        self.calls.append(name)
        self.execute(DEFS[name], ())

    def execute(self, entries, scope):
        took = None
        for key, _, value in entries:
            if key in ('if', 'else_if', 'else'):
                cond = key == 'else' or self.test([x for x in value if x[0] == 'limit'])
                run = cond and (key == 'if' or took is False)
                if key == 'if':
                    took = False
                if run:
                    self.execute([x for x in value if x[0] != 'limit'], scope)
                    took = True
                continue
            if key == 'limit':
                continue
            if key in VAR_OPS:
                for target, _, source in value:
                    a, b = self.value(target), self.value(source)
                    self.assign(target, {
                        'set_variable': b, 'set_temp_variable': b,
                        'add_to_variable': a + b, 'add_to_temp_variable': a + b,
                        'subtract_from_variable': a - b, 'subtract_from_temp_variable': a - b,
                        'multiply_variable': a * b, 'multiply_temp_variable': a * b,
                        'divide_variable': a / b if b else 0,
                        'divide_temp_variable': a / b if b else 0,
                    }[key])
            elif key == 'clamp_variable':
                data = {k: v for k, _, v in value}
                self.assign(data['var'], min(self.value(data['max']),
                                             max(self.value(data['min']), self.value(data['var']))))
            elif key == 'round_variable':
                self.assign(value, math.floor(self.value(value) + 0.5))
            elif key == 'set_variable_to_random':
                self.assign(value, self.random)
            elif key == 'clear_array':
                self.arrays[self.strip(value)] = []
            elif key == 'resize_array':
                data = {k: v for k, _, v in value}
                self.arrays[self.strip(data['array'])] = [0] * int(self.value(data['size']))
            elif key == 'add_to_array':
                for array, _, source in value:
                    self.arrays.setdefault(self.strip(array), []).append(self.value(source))
            elif key == 'remove_from_array':
                data = {k: v for k, _, v in value}
                if 'array' in data and 'index' in data:
                    items = self.arrays.setdefault(self.strip(data['array']), [])
                    idx = int(self.value(data['index']))
                    if 0 <= idx < len(items):
                        items.pop(idx)
                elif 'array' in data and 'value' in data:
                    items = self.arrays.setdefault(self.strip(data['array']), [])
                    item = self.value(data['value'])
                    if item in items:
                        items.remove(item)
                else:
                    for array, _, source in value:
                        items = self.arrays.setdefault(self.strip(array), [])
                        item = self.value(source)
                        if item in items:
                            items.remove(item)
            elif key == 'for_each_loop':
                data = {k: v for k, _, v in value}
                body = [x for x in value if x[0] not in ('array', 'index', 'value')]
                items = self.arrays.get(self.strip(data['array']), [])
                for index, elem in enumerate(list(items)):
                    # the engine's defaults: the value is "v" and the index "i" unless named
                    self.vars[data.get('index', 'i')] = index
                    self.vars[data.get('value', 'v')] = elem
                    self.execute(body, scope)
            elif key in ('news_event', 'country_event'):
                ev_id = value if isinstance(value, str) else {k: v for k, _, v in value}.get('id')
                self.events.append((key, ev_id))
                self.engine_effects.append((scope, key))
            elif key == 'set_country_flag':
                if scope:
                    self.engine_effects.append((scope, key))
                else:
                    self.flags.add(value if isinstance(value, str)
                                   else {k: v for k, _, v in value}['flag'])
            elif key == 'clr_country_flag':
                self.flags.discard(value)
            elif key == 'set_global_flag':
                self.global_flags.add(value)
            elif SCOPE.match(key):
                self.execute(value, scope + (key,))
            elif key in DEFS:
                self.run(key)
            elif key in ('slot_1_operation_success_shared_effect', 'slot_1_operation_failure_effect'):
                self.calls.append(key)
            else:
                self.engine_effects.append((scope, key))

    # --- helpers ----------------------------------------------------------
    def resolve(self, token, success=True, detected=False):
        self.vars.update(current_token=token, slot_one_successful=int(success),
                         slot_one_detected=int(detected))
        if token == 100:        # handled in IC_Espionage_effects.txt
            if success:
                self.flags.add('Cuban_Emigre_Contacts_Token')
            return
        self.run('CWIC_espionage_dispatch_project_outcome')

    def open_project(self, builder, prefix, view):
        self.run(builder)
        self.vars[view] = 1
        for column, source in (('', ''), ('_id_token', '_id_tokens'),
                               ('_operation_type', '_type'),
                               ('_repeatable_condition', '_repeatable_condition')):
            self.arrays['local_possible_operations' + column] = list(
                self.arrays[prefix + 'operation' + source])

    def visible_tokens(self):
        out = []
        for i, token in enumerate(self.arrays['local_possible_operations_id_token']):
            self.vars['i'] = i
            if self.test(DEFS['current_entry_visible_trigger']):
                out.append(int(token))
        return out


def names_in(body, effects, triggers, in_trigger=False):
    for key, _, value in body:
        here = in_trigger or key == 'limit'
        if key in ('if', 'else_if', 'else', 'limit', 'AND', 'OR', 'NOT') or SCOPE.match(key):
            pass
        elif key not in DEFS:
            (triggers if here else effects).add(key)
        if isinstance(value, list) and key not in VAR_OPS + ('check_variable', 'clamp_variable',
                'add_to_array', 'remove_from_array', 'resize_array', 'add_opinion_modifier',
                'add_dynamic_modifier', 'add_equipment_to_stockpile', 'add_popularity',
                'damage_building', 'set_politics', 'start_civil_war', 'set_country_flag',
                'is_in_array', 'for_each_loop'):
            names_in(value, effects, triggers, here)


class ProjectContracts(unittest.TestCase):
    def test_every_engine_name_is_documented(self):
        if not DOCS.is_dir():
            self.skipTest('engine documentation not found')
        effects, triggers = set(), set()
        names_in(parse((MOD / PROJECTS).read_text(encoding='utf-8-sig')), effects, triggers)
        effects -= {'slot_1_operation_success_shared_effect', 'slot_1_operation_failure_effect',
                    'CWIC_espionage_dispatch_project_outcome'}
        known_effects = set(re.findall(r'^## (\w+)$', (DOCS / 'effects_documentation.md').read_text(
            encoding='utf-8', errors='replace'), re.M))
        known_triggers = set(re.findall(r'^## (\w+)$', (DOCS / 'triggers_documentation.md').read_text(
            encoding='utf-8', errors='replace'), re.M))
        self.assertFalse(sorted(effects - known_effects), 'undocumented effects')
        self.assertFalse(sorted(triggers - known_triggers - {'tag'}), 'undocumented triggers')

    def test_every_offered_token_can_launch_and_has_an_outcome(self):
        text = (MOD / PROJECTS).read_text(encoding='utf-8-sig')
        offered = {int(x) for x in re.findall(r'(?:_id_tokens|local_possible_operations_id_token) = (\d+)', text)}
        expected = (set(range(100, 117)) | set(range(500, 507)) | set(range(510, 517))
                    | set(range(20000, 20010))
                    | {20050, 20051, 20052, 20053, 20054, 20056, 20057, 20058, 20059, 20060, 20061})
        self.assertEqual(offered, expected)
        for token in sorted(offered):
            with self.subTest(token=token):
                g = Game('USA')
                g.vars.update(selected_operation_index_id_token=token,
                              selected_operation_index_mission_type=8, selected_operation_index_risk=3)
                self.assertTrue(g.test(DEFS['CWIC_espionage_selected_operation_supported_trigger']))
                if token != 100:
                    for success in (True, False):
                        g = Game('USA' if token < 500 or token >= 20000 else 'SOV')
                        g.random = 0.0 if success else 0.99     # 116 rolls its own odds
                        g.resolve(token, success)
                        self.assertIn('slot_1_operation_success_shared_effect' if success
                                      else 'slot_1_operation_failure_effect', g.calls)

    def test_builders_repair_a_doubled_table(self):
        g = Game('USA')
        # The state found in a live 1950 save: the old setup appended risk twice.
        g.arrays['bay_of_pigs_operation_risk_level'] = [1] * 34
        g.arrays['bay_of_pigs_operation'] = list(range(1, 18))
        for _ in range(2):
            g.run('CWIC_espionage_build_bay_of_pigs_operations')
            for column in ('', '_target', '_id_tokens', '_risk_level', '_type',
                           '_repeatable_condition', '_cost'):
                self.assertEqual(len(g.arrays['bay_of_pigs_operation' + column]), 17, column)
            self.assertEqual(len(g.arrays['bay_of_pigs_operation_list_verification']), 8)
        self.assertEqual(g.arrays['bay_of_pigs_operation_id_tokens'], list(range(100, 117)))

    def test_cuban_chain_reaches_the_landing(self):
        g = Game('USA')
        g.open_project('CWIC_espionage_build_bay_of_pigs_operations', 'bay_of_pigs_', 'show_bay_of_pigs')
        launched, steps = [], 0
        self.assertEqual(g.visible_tokens(), [100])
        while 'Bay_of_Pigs_Start_Token' not in g.flags:
            steps += 1
            self.assertLess(steps, 80, f'chain stalled; launched {launched}, visible {g.visible_tokens()}')
            visible = g.visible_tokens()
            self.assertTrue(visible, f'nothing to launch after {launched}')
            fresh = [t for t in visible if t not in launched]
            # New operations first; otherwise work on whichever material is short.
            if fresh:
                token = fresh[0]
            else:
                need = [(103, g.vars.get('Bay_of_Pigs_Aircraft', 0) < 25),
                        (102, g.vars.get('Bay_of_Pigs_Pilots', 0) < 100),
                        (110, g.vars.get('Bay_of_Pigs_Ships', 0) < 10),
                        (108, g.vars.get('Bay_of_Pigs_Infantry_Equipment', 0) < 5000),
                        (109, g.vars.get('Bay_of_Pigs_Trained_Recruits', 0) < 1500
                         and g.vars.get('Bay_of_Pigs_Recruits', 0) > 100),
                        (107, g.vars.get('Bay_of_Pigs_Trained_Recruits', 0) < 1500)]
                token = next((t for t, short in need if short and t in visible), None)
                self.assertIsNotNone(token, f'materials short but no way to add them; visible {visible}')
            g.random = 0.0      # the landing rolls its own odds
            g.resolve(token)
            launched.append(token)
        self.assertEqual(set(launched), set(range(100, 117)))
        self.assertEqual(g.vars['CWIC_esp_bop_outcome'], 2)
        self.assertEqual(g.arrays['bay_of_pigs_operation_list_verification'], [1] * 8)
        self.assertIn('bay_of_pigs_successful', g.global_flags)
        self.assertNotIn(116, g.visible_tokens())

    def test_failures_never_leave_negative_materials(self):
        g = Game('USA')
        for token in list(range(101, 117)) * 2:
            g.resolve(token, success=False, detected=True)
        for name, value in g.vars.items():
            if name.startswith('Bay_of_Pigs_'):
                self.assertGreaterEqual(value, 0, name)
        self.assertEqual(g.vars['CWIC_esp_bop_outcome'], 1)
        self.assertIn('bay_of_pigs_disaster', g.global_flags)

    def test_landing_odds_follow_preparation(self):
        g = Game('USA')
        g.run('CWIC_espionage_bop_roll_liberation')
        self.assertAlmostEqual(g.vars['CWIC_esp_bop_chance'], 0.10)
        g.vars['Bay_of_Pigs_Experience'] = 100
        g.flags |= {'Operation_Puma_Token', 'Diversionary_Strikes_Cuba_Project_Token',
                    'Contacted_Insurgents_Cuba_Project_Token'}
        g.run('CWIC_espionage_bop_roll_liberation')
        self.assertAlmostEqual(g.vars['CWIC_esp_bop_chance'], 0.75)
        g.random = 0.74
        g.run('CWIC_espionage_bop_roll_liberation')
        self.assertEqual(g.vars['slot_one_successful'], 1)
        g.random = 0.76
        g.run('CWIC_espionage_bop_roll_liberation')
        self.assertEqual(g.vars['slot_one_successful'], 0)

    def test_row_markers_show_progress_and_completion(self):
        g = Game('USA')
        g.open_project('CWIC_espionage_build_bay_of_pigs_operations', 'bay_of_pigs_', 'show_bay_of_pigs')
        g.arrays['current_operation_list'] = [101]
        g.flags.add('Cuban_Emigre_Contacts_Token')      # a save from before this stage
        g.run('CWIC_espionage_refresh_operation_status')
        status = g.arrays['local_possible_operations_completed_status']
        self.assertEqual(len(status), 17)
        self.assertEqual(status[:3], [2, 1, 0])
        g.arrays['current_operation_list'] = []
        g.resolve(101)
        g.resolve(102)                                  # repeatable: never ticked
        self.assertEqual(g.arrays['local_possible_operations_completed_status'][:3], [2, 2, 0])
        # Another project's list must not inherit these rows.
        g.vars['show_bay_of_pigs'] = 0
        g.run('CWIC_espionage_refresh_operation_status')
        self.assertEqual(g.arrays['local_possible_operations_completed_status'], [])

    def test_ukraine_chain_ends_the_project(self):
        g = Game('SOV')
        g.flags.add('ukranian_seccessionism')
        g.open_project('CWIC_espionage_build_uia_operations', 'uia_', 'show_uia')
        self.assertEqual(sorted(set(g.arrays['uia_operation_id_tokens'])), list(range(500, 507)))
        # Every row targets the USSR: the UIA is not a country, and the launch
        # gate needs a target that exists.
        self.assertEqual(set(g.arrays['uia_operation_target']), {g.value('ROOT.id')})
        visible = g.visible_tokens()
        self.assertIn(503, visible)
        self.assertNotIn(504, visible)
        g.resolve(503)
        self.assertTrue({504, 505} <= set(g.visible_tokens()))
        for token in (500, 504, 505):
            self.assertIn('ukranian_seccessionism', g.flags)
            g.resolve(token)
        self.assertNotIn('ukranian_seccessionism', g.flags)
        self.assertIn('CWIC_esp_uia_pacified', g.flags)
        g.resolve(501)
        self.assertNotIn(501, g.visible_tokens())      # raids pause after one

    def test_baltics_chain_ends_the_project(self):
        g = Game('SOV')
        g.flags.add('fbk_target')
        g.arrays['black_ops_project_list'] = [100, 500, 501]
        g.open_project('CWIC_espionage_build_fbk_operations', 'fbk_', 'show_fbk')
        self.assertEqual(sorted(set(g.arrays['fbk_operation_id_tokens'])), list(range(510, 517)))
        self.assertEqual(set(g.arrays['fbk_operation_target']), {g.value('ROOT.id')})
        visible = g.visible_tokens()
        self.assertIn(513, visible)
        self.assertNotIn(514, visible)
        self.assertNotIn(515, visible)
        g.resolve(513)
        self.assertTrue({514, 515} <= set(g.visible_tokens()))
        for token in (510, 514, 515):
            self.assertNotIn('CWIC_esp_fbk_pacified', g.flags)
            g.resolve(token)
        self.assertIn('CWIC_esp_fbk_pacified', g.flags)
        self.assertNotIn('fbk_target', g.flags)
        self.assertNotIn(501, g.arrays['black_ops_project_list'])
        g.resolve(511)
        self.assertNotIn(511, g.visible_tokens())

    def test_tibet_chain_reaches_uprising(self):
        g = Game('USA')
        g.arrays['black_ops_project_list'] = [100, 20000]
        g.run('CWIC_espionage_build_tibet_operations')
        g.vars['show_tibet'] = 1
        self.assertEqual(g.visible_tokens(), [20000])
        g.resolve(20000)
        self.assertEqual(set(g.visible_tokens()), {20001, 20002, 20006, 20007})
        g.resolve(20001)
        self.assertIn(20005, g.visible_tokens())
        self.assertNotIn(20009, g.visible_tokens())
        g.resolve(20002)
        self.assertIn(20003, g.visible_tokens())
        g.resolve(20003)
        self.assertIn(20004, g.visible_tokens())
        g.resolve(20004)
        self.assertTrue({20008, 20009} <= set(g.visible_tokens()))
        g.resolve(20007)
        self.assertIn('dalai_lama_in_exile', g.global_flags)
        g.resolve(20009)
        self.assertIn('CIA_Tibet_Uprising_Done', g.flags)
        self.assertIn('cia_tibet_uprising_succeeded', g.global_flags)
        self.assertNotIn(20000, g.arrays['black_ops_project_list'])
        self.assertNotIn(20009, g.visible_tokens())

    def test_valuable_chain_branching_and_uprising(self):
        for branch_token, other_token, flag in (
            (20056, 20057, 'Op_Valuable_Faction_Monarchist'),
            (20057, 20056, 'Op_Valuable_Faction_Republican'),
        ):
            with self.subTest(branch=branch_token):
                g = Game('USA')
                g.arrays['black_ops_project_list'] = [100, 20050]
                g.run('CWIC_espionage_build_valuable_operations')
                g.vars['show_albania'] = 1
                self.assertEqual(g.visible_tokens(), [20050])
                g.resolve(20050)
                self.assertEqual(set(g.visible_tokens()), {20051, 20052, 20053})
                g.resolve(20051)
                g.resolve(20052)
                g.resolve(20053)
                self.assertTrue({20054, 20058, 20059} <= set(g.visible_tokens()))
                self.assertNotIn(20056, g.visible_tokens())
                g.resolve(20054)
                self.assertTrue({20056, 20057, 20060} <= set(g.visible_tokens()))
                self.assertNotIn(20061, g.visible_tokens())
                g.resolve(branch_token)
                self.assertIn(flag, g.flags)
                self.assertNotIn(other_token, g.visible_tokens())
                self.assertIn(20061, g.visible_tokens())
                g.resolve(20061)
                self.assertIn('Op_Valuable_Uprising_Done', g.flags)
                self.assertIn('op_valuable_uprising_succeeded', g.global_flags)
                self.assertNotIn(20050, g.arrays['black_ops_project_list'])
                self.assertNotIn(20061, g.visible_tokens())

    def test_gladio_alignment_index_and_coup_3518(self):
        startup = (MOD / 'common/on_actions/on_startup_defines.txt').read_text(encoding='utf-8-sig')
        members = re.findall(r'add_to_array\s*=\s*\{\s*GLADIO_MEMBER\s*=\s*(\w+\.id)\s*\}', startup)
        self.assertEqual(len(members), 15)
        self.assertEqual(members[9], 'LUX.id')
        for arr in ('GLADIO_INFILITRATION_STRENGTH', 'GLADIO_STAY_BEHIND_STRENGTH'):
            entries = re.findall(rf'add_to_array\s*=\s*\{{\s*{arr}\s*=', startup)
            self.assertEqual(len(entries), 15, arr)
        # Index resolver finds LUX (index 9) from history_target.
        g = Game('USA')
        g.arrays['GLADIO_MEMBER'] = list(range(10, 25))
        g.vars['history_target'] = 19
        g.run('CWIC_espionage_resolve_gladio_index')
        self.assertEqual(g.vars['GLADIO_MEMBER_POSITION_HISTORY'], 9)
        # Token 3518 is supported.
        g.vars.update(selected_operation_index_id_token=3518,
                      selected_operation_index_mission_type=8, selected_operation_index_risk=6)
        self.assertTrue(g.test(DEFS['CWIC_espionage_selected_operation_supported_trigger']))
        # Italian coups fire Italy_Gladio_Coup.1 / .2; non-ITA sets Gladio_Coup_Succeeded cleanly.
        for tag, leader, expected_event in (
            ('ITA', 1, 'Italy_Gladio_Coup.1'),
            ('ITA', 2, 'Italy_Gladio_Coup.2'),
            ('FRA', 1, None),
        ):
            with self.subTest(tag=tag, leader=leader):
                target = Game(tag)
                target.vars['Coup_Leader_Selection'] = leader
                target.flags.add('Gladio_Coup_Preperations_Done')
                target.run('run_gladio_coup_script_effect')
                self.assertIn('Gladio_Coup_Succeeded', target.flags)
                self.assertNotIn('Gladio_Coup_Preperations_Done', target.flags)
                if expected_event:
                    self.assertIn(('news_event', expected_event), target.events)
                else:
                    self.assertEqual(target.events, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
