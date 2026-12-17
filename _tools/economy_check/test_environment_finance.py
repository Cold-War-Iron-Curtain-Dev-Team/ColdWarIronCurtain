"""Reconcile the environment Finance census with the oracle."""

import re
import unittest
from decimal import Decimal as D

import environment_finance_census as census

CALL = re.compile(r'\bcwic_change_money\s*=\s*yes')


class EnvironmentFinanceCensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = census.census()
        cls.by_family = {f: [r for r in cls.rows if r['family'] == f] for f in ('land', 'water', 'religion')}

    def test_parser_accounts_for_every_literal_call(self):
        text = re.sub(r'#[^\n]*', '', census.read(census.ORACLE, census.ENVIRONMENT))
        literal = {text.count('\n', 0, m.start()) + 1 for m in CALL.finditer(text)}
        parsed = {r['money_line'] for r in self.rows}
        self.assertEqual(len(literal), 18)
        self.assertEqual(parsed, literal)
        self.assertTrue(all(r['debit_d'] > 0 and r['pp'] > 0 for r in self.rows))

    def test_classes_and_reachability(self):
        self.assertEqual({f: len(g) for f, g in self.by_family.items()}, {'land': 5, 'water': 5, 'religion': 8})
        self.assertEqual({r['class'] for r in self.by_family['land'] + self.by_family['water']}, {'elective_purchase'})
        self.assertEqual({r['class'] for r in self.by_family['religion']}, {'unreachable_dead_definition'})
        self.assertEqual(self.by_family['land'][0]['callers'], ['common/scripted_guis/State_Category.txt:87'])
        self.assertEqual(self.by_family['water'][0]['callers'], ['common/scripted_guis/State_Category.txt:90'])
        self.assertEqual(self.by_family['religion'][0]['callers'], [])
        live = census.read(census.ORACLE, census.LIVE_RELIGION)
        self.assertIn('religion_proselytization_cost = {', live)
        self.assertNotIn('religion_prosyletization_cost', live)

    def test_gates_prices_and_text_match_debits(self):
        for row in self.by_family['land'] + self.by_family['water']:
            self.assertEqual(row['gate_relation'], 'strict_equal', row['tier'])
            self.assertEqual((row['text_d'], row['text_pp']), (row['debit_d'], row['pp']), row['tier'])
        self.assertEqual([r['debit_d'] for r in self.by_family['land']], [D('0.3'), D('0.7'), D('1.5'), D(3), D(5)])
        self.assertEqual([r['debit_d'] for r in self.by_family['water']],
                         [D('0.2'), D('0.6'), D('1.2'), D('2.5'), D('4.5')])
        self.assertEqual([r['debit_d'] for r in self.by_family['religion']],
                         [D(x) for x in ('0.1', '0.2', '0.3', '0.5', '0.7', '1', '1.5', '2')])

    def test_payer_reward_and_cooldown(self):
        self.assertEqual({r['payer'] for r in self.rows}, {'var:owner'})
        land_ops = [r['initiative_op'] for r in self.by_family['land']]
        self.assertEqual(land_ops, ['add_to_variable'] + ['set_variable'] * 4)
        self.assertEqual({r['initiative_op'] for r in self.by_family['water']}, {'add_to_variable'})
        self.assertEqual({r['initiative'] for r in self.by_family['land'] + self.by_family['water']}, {D(12)})
        self.assertTrue(all(r['other'] == [] for r in self.rows))
        gates = census.click_gates(census.ORACLE)
        self.assertEqual({g['cooldown'] for k, g in gates.items() if k[0] == 'land'},
                         {'check_variable = { local_land_recovery_initiative > 0 }'})

    def test_worktree_matches_approved_migration(self):
        self.assertEqual(census.compare(census.sources(census.ORACLE), census.sources(None)), [])
        rows = census.census(None)
        self.assertEqual({r['family'] for r in rows}, {'land', 'water'})
        self.assertEqual({r['api'] for r in rows}, {'elective'})
        keys = ('tier', 'payer', 'debit_d', 'pp', 'initiative_op', 'initiative', 'gate_relation', 'text_d')
        self.assertEqual([tuple(r[k] for k in keys) for r in rows],
                         [tuple(r[k] for k in keys) for r in self.rows if r['family'] != 'religion'])

    def test_compare_rejects_unsafe_migrations(self):
        old, work = census.sources(census.ORACLE), census.sources(None)
        text = work[census.ENVIRONMENT]
        mutants = {
            'free': text.replace('cwic_try_elective_spend = yes', '', 1),
            'repriced': text.replace('cwic_elective_cost = 0.3', 'cwic_elective_cost = 0.2', 1),
            'legacy': text.replace('cwic_try_elective_spend = yes',
                                   'set_temp_variable = { money_change_temp = -0.3 } cwic_change_money = yes', 1),
            'pp_first': text.replace('set_temp_variable = { cwic_elective_cost = 0.3 }',
                                     'add_political_power = -15 set_temp_variable = { cwic_elective_cost = 0.3 }', 1),
            'no_recheck': text.replace('has_political_power > 15 ', '', 1),
            'religion_kept': text + '\nreligion_prosyletization_cost = { }\n',
        }
        for name, source in mutants.items():
            with self.subTest(name):
                self.assertNotEqual(source, text)
                self.assertTrue(census.compare(old, {**work, census.ENVIRONMENT: source}))
        gui = work[census.STATE_GUI].replace('ROOT.currentMoney > 0.3', 'ROOT.currentMoney > 0.2', 1)
        self.assertTrue(census.compare(old, {**work, census.STATE_GUI: gui}))

    def test_countdown_runs_only_in_full_economy(self):
        facts = census.countdown(census.ORACLE)
        self.assertEqual(facts['decrements'], {'local_land_recovery_initiative': D(-1),
                                               'local_water_recovery_initiative': D(-1)})
        self.assertEqual(facts['pulse_gate'], 'cwic_economy_enabled = yes')
        self.assertTrue(facts['state_pollution_calls_recovery'])


if __name__ == '__main__':
    unittest.main()
