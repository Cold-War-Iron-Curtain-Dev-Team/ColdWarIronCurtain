"""Reconcile the religion campaign Finance census with the oracle."""

import re
import unittest
from decimal import Decimal as D

import religion_finance_census as census

CALL = re.compile(r'\bcwic_change_money\s*=\s*yes')


def literal_lines(path):
    text = re.sub(r'#[^\n]*', '', census.read(census.ORACLE, path))
    return {text.count('\n', 0, m.start()) + 1 for m in CALL.finditer(text)}


class ReligionFinanceCensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = census.census()
        cls.prices = census.prices(census.ORACLE)
        cls.entries = census.entries(census.ORACLE)
        cls.confirm = census.confirm(census.ORACLE)

    def test_parser_accounts_for_every_literal_call(self):
        for path, lines in ((census.LIVE, {380}), (census.DECISIONS, {305})):
            self.assertEqual(literal_lines(path), lines, path)
            self.assertEqual({r['line'] for r in self.rows if r['file'] == path}, lines, path)
        self.assertEqual(len(self.rows), 2)

    def test_classes_payer_and_api(self):
        live, grant = self.rows
        self.assertEqual((live['class'], live['payer'], live['api']), ('elective_purchase', 'ROOT', 'legacy'))
        self.assertIn('pros_cost_pp', live['pp'])
        self.assertEqual(live['ai'], 'always = no')
        self.assertEqual((grant['class'], grant['payer'], grant['definition']),
                         ('grant', None, 'Religious_Decisions.Sunni_Missionaries'))
        self.assertIn('random x 10', grant['reward'])

    def test_price_table(self):
        self.assertEqual(len(self.prices), 64)
        bands = sorted({(r['pp'], r['d']) for r in self.prices})
        self.assertEqual(bands, [(D(10), D('0.5')), (D(15), D('0.7')), (D(20), D('0.9')), (D(25), D(1)),
                                 (D(30), D('1.2')), (D(35), D('1.5')), (D(40), D('1.75')), (D(45), D('2.0'))])
        cell = {(r['d'], tuple(r['categories'])): (r['price_pp'], r['price_d']) for r in self.prices}
        self.assertEqual(cell[D('0.9'), ('city',)], (D('34.0'), D('1.8')))
        self.assertEqual(cell[D('2.0'), ('megalopolis',)], (D('168.75'), D('9.00')))
        self.assertEqual(min(r['price_d'] for r in self.prices), D('0.5'))
        fallthrough = {tuple(r['categories']) for r in self.prices if r['fallthrough']}
        self.assertEqual(fallthrough, {('enclave', 'remote_desert', 'wasteland')})

    def test_confirm_gate_is_inclusive_and_unrefreshed(self):
        self.assertEqual(self.confirm['relations'], [('pp', 'inclusive', 'var:pros_cost_pp'),
                                                     ('currentMoney', 'inclusive', 'pros_cost_money')])
        self.assertEqual((self.confirm['context'], self.confirm['dirty']), ('player_context', None))
        self.assertEqual(self.confirm['exit'], 'set_variable = { religion_conversion_open = 0 }')
        self.assertTrue(self.confirm['confirm'].startswith('finalize_religion_campaign_effect = yes'))
        self.assertIn('current_missionary_options_selected = 0', self.confirm['confirm'])

    def test_entries_share_gate_price_and_position(self):
        self.assertEqual(len({e['enabled'] for e in self.entries.values()}), 1)
        self.assertEqual({e['position'] for e in self.entries.values()}, {(640, 95)})
        self.assertTrue(all(e['prices'] and not e['resets_selection'] for e in self.entries.values()))
        self.assertEqual({b: e['options'] for b, e in self.entries.items()},
                         {'Religion_Prosyletize': 'add_all_missionary_options',
                          'Religion_Prosyletizea': 'add_all_missionary_options',
                          'Religion_Prosyletizeb': 'add_state_atheist_missionary_options'})
        enabled = self.entries['Religion_Prosyletize']['enabled']
        self.assertIn('NOT = { ROOT = { has_idea = policy_religion_temp_3 } } is_owned_by = ROOT', enabled)
        self.assertIn('check_variable = { Sphere_Leader = ROOT.id }', enabled)
        self.assertNotIn('currentMoney', enabled)
        self.assertNotIn('political_power', enabled)

    def test_missions_and_countdown(self):
        mapping, counted, gated, empty_else = census.missions(census.ORACLE)
        self.assertEqual(sorted(mapping), list(range(1, 15)) + [20, 21])
        self.assertEqual({a for _, a in mapping.values()}, {D(12)})
        self.assertEqual(counted, gated)
        self.assertEqual(len(counted), 16)
        self.assertTrue(empty_else)
        self.assertEqual(census.builders(census.ORACLE), {'add_all_missionary_options': list(range(1, 15)),
                                                          'add_state_atheist_missionary_options': [20, 21]})
        self.assertEqual(census.pulse(census.ORACLE), {'gate': 'cwic_economy_enabled = yes', 'drift_call': True,
                                                       'ai_replay': 2})

    def test_callers_and_stored_writes(self):
        sites = census.callers(census.ORACLE, ('religion_proselytization_cost', 'finalize_religion_campaign_effect'))
        self.assertEqual(sites['finalize_religion_campaign_effect'], ['common/scripted_guis/State_Category.txt:28'])
        self.assertEqual(len(sites['religion_proselytization_cost']), 3)
        writes = census.stored_writes(census.ORACLE)
        self.assertEqual(writes['pros_cost_pp'], [f'{census.LIVE}:350'])
        self.assertEqual(writes['pros_cost_money'], [f'{census.LIVE}:351'])
        self.assertEqual(writes['current_missionary_options_selected'],
                         ['common/scripted_guis/State_Category.txt:29', 'common/scripted_guis/State_Category.txt:37'])

    def test_worktree_matches_approved_migration(self):
        self.assertEqual(census.compare(census.sources(census.ORACLE), census.sources(None)), [])
        old, new = census.invariants(census.ORACLE), census.invariants(None)
        for key in ('prices', 'builders', 'missions', 'select', 'pulse'):
            self.assertEqual(new[key], old[key], key)
        for button, entry in new['entries'].items():
            self.assertEqual(entry['enabled'], 'religion_campaign_target_allowed = yes', button)
            self.assertTrue(entry['resets_selection'], button)
            for key in ('visible', 'prices', 'options', 'tooltip', 'position'):
                self.assertEqual(entry[key], old['entries'][button][key], (button, key))
        live, grant = census.census(None)
        self.assertEqual((live['api'], live['payer'], live['gate_relation']),
                         ('elective', 'ROOT', 'pp strict currentMoney strict'))
        self.assertEqual(grant, self.rows[1])
        self.assertEqual(literal_lines(census.LIVE), {380})
        self.assertNotRegex(census.read(None, census.LIVE), CALL)

    def test_compare_rejects_unsafe_migrations(self):
        old, work = census.sources(census.ORACLE), census.sources(None)
        live, gui = work[census.LIVE], work[census.STATE_GUI]
        effect_mutants = {
            'free': live.replace('cwic_try_elective_spend = yes', '', 1),
            'legacy': live.replace('cwic_try_elective_spend = yes',
                                   'set_temp_variable = { money_change_temp = -1 } cwic_change_money = yes', 1),
            'stored_price_paid': live.replace('check_variable = { pros_cost_money = religion_shown_money }', '', 1),
            'no_recompute': live.replace('var:religion_conversion_state = { religion_proselytization_cost = yes }',
                                         '', 1),
            'pp_inclusive': live.replace('has_political_power > var:pros_cost_pp',
                                         'NOT = { has_political_power < var:pros_cost_pp }', 1),
            'no_recheck': live.replace('religion_campaign_target_allowed = yes', '', 1),
            'stale_selection': live.replace('is_in_array = { array = current_missionary_options '
                                            'value = current_missionary_options_selected }', '', 1),
            'mission_first': live.replace('set_temp_variable = { cwic_elective_cost = pros_cost_money }',
                                          'var:religion_conversion_state = { add_to_variable = '
                                          '{ ReligionHinduMission = 12 } } '
                                          'set_temp_variable = { cwic_elective_cost = pros_cost_money }', 1),
        }
        gui_mutants = {
            'inclusive_cash': gui.replace('check_variable = { currentMoney > pros_cost_money }',
                                          'NOT = { check_variable = { currentMoney < pros_cost_money } }', 1),
            'exit_keeps_selection': gui.replace(
                'exit_button_click = {\n\t\t\t\tset_variable = { current_missionary_options_selected = 0 }',
                'exit_button_click = {', 1),
            'click_keeps_selection': gui.replace(
                'add_state_atheist_missionary_options = yes\n\t\t\t\t\t\tset_variable = '
                '{ current_missionary_options_selected = 0 }', 'add_state_atheist_missionary_options = yes', 1),
            'confirm_resets_unpaid': gui.replace('finalize_religion_campaign_effect = yes',
                                                 'finalize_religion_campaign_effect = yes '
                                                 'set_variable = { religion_conversion_open = 0 }', 1),
        }
        trigger = work[census.CAMPAIGN_TRIGGER].replace('NOT = { tag = ISR }', 'always = yes', 1)
        cases = [(name, census.LIVE, source) for name, source in effect_mutants.items()]
        cases += [(name, census.STATE_GUI, source) for name, source in gui_mutants.items()]
        cases.append(('trigger_changed', census.CAMPAIGN_TRIGGER, trigger))
        for name, path, source in cases:
            with self.subTest(name):
                self.assertNotEqual(source, work[path])
                self.assertTrue(census.compare(old, {**work, path: source}))


if __name__ == '__main__':
    unittest.main()
