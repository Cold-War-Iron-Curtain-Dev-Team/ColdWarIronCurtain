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

    def test_worktree_keeps_oracle_invariants(self):
        self.assertEqual(census.invariants(None), census.invariants(census.ORACLE))
        self.assertEqual(census.census(None), self.rows)


if __name__ == '__main__':
    unittest.main()
