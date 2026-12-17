"""Reconcile the ordinary focus, event and decision spending census with the oracle."""

import collections
import re
import unittest
from decimal import Decimal as D

import ordinary_finance_census as census


def literal_count(mod, name):
    pattern = re.compile(rf'\b{name}\s*=\s*yes')
    return sum(len(pattern.findall(re.sub(r'#[^\n]*', '', mod.texts[p]))) for p in mod.paths)


class OrdinaryFinanceCensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = census.Mod(census.ORACLE)
        cls.rows = census.census(census.ORACLE, cls.mod)
        cls.sites = census.sites(cls.mod, cls.rows)
        cls.space = census.space(cls.mod)

    def test_every_literal_call_has_one_queue(self):
        for name in census.POSTING:
            found = [s for s in self.sites if s['posting'] == name]
            self.assertEqual(len(found), literal_count(self.mod, name), name)
        literal = collections.Counter(s['queue'] for s in self.sites if s['posting'] == census.LITERAL)
        self.assertEqual(sum(literal.values()), 586)
        self.assertEqual(literal['ordinary'], 496)
        self.assertEqual({q for s in self.sites for q in [s['queue']]} & {'unclassified', 'scripted effect without caller'},
                         set())
        wrappers = {s['queue'] for s in self.sites if s['posting'] != census.LITERAL}
        self.assertEqual(wrappers, {'ordinary'})

    def test_rows_are_the_ordinary_sites(self):
        self.assertEqual(len(self.rows), 908)
        ordinary = {(s['file'], s['line']) for s in self.sites if s['queue'] == 'ordinary'}
        self.assertEqual({(r['file'], r['line']) for r in self.rows}, ordinary)
        self.assertEqual(collections.Counter(r['posting'] for r in self.rows),
                         {census.LITERAL: 496, 'add_money_with_tooltip_effect': 404,
                          'PRC_50s_spend_money_tt': 5, 'cwic_space_pay_launch': 3})
        for row in self.rows:
            self.assertTrue(row['class'] and row['batch'], row)
            self.assertIn(row['direction'], ('debit', 'receipt', 'receipt?'), row)

    def test_out_of_scope_queues_are_kept(self):
        queues = collections.Counter(s['queue'] for s in self.sites if s['posting'] == census.LITERAL)
        self.assertEqual(queues['MNC corporate books and seizures'], 67)
        self.assertEqual(queues['Finance tab payoff and loans'], 2)
        self.assertEqual(queues['Sunni missionaries grant (keep)'], 1)
        self.assertEqual(queues['paired transfer (TRP)'], 2)
        self.assertEqual(queues['special projects (N1 test stand compulsory)'], 1)
        files = {r['file'] for r in self.rows}
        for path in ('common/scripted_effects/IncomeGenerator.txt', 'common/scripted_guis/Finance_Tab.txt',
                     'common/decisions/Religious_Decisions.txt', 'common/scripted_effects/CWIC_MNC_Generated_Effects.txt'):
            self.assertNotIn(path, files)

    def test_known_religion_co_located_spenders_are_rows(self):
        by_file = collections.Counter(r['file'] for r in self.rows)
        self.assertEqual(by_file['common/national_focus/SWK_RAJ_50s.txt'], 28)
        self.assertEqual(by_file['common/national_focus/GPLA_1950s.txt'], 5)
        self.assertEqual(by_file['common/scripted_effects/VIE_Effects.txt'], 23)
        vie = {r['container'] for r in self.rows if r['file'] == 'common/scripted_effects/VIE_Effects.txt'}
        self.assertEqual(vie, {'vietnam_faction_ui_decision_click'})

    def test_batch_one_is_the_space_family(self):
        batch = [r for r in self.rows if r['batch'] == '1 space']
        self.assertEqual([r['container'] for r in batch], ['cwic_space_launch_satellite', 'cwic_space_launch_crewed',
                                                           'cwic_space_launch_probe', 'cwic_space_joint.1'])
        for row, var in zip(batch, ('sat', 'crew', 'probe')):
            self.assertEqual(row['formula'], f'=cwic_space_cost_{var}')
            self.assertEqual(row['cash_relation'], f'strict-variable:cwic_space_cost_{var}')
            self.assertEqual(row['class'], 'elective decision purchase')
            self.assertTrue(row['hidden'])
            self.assertEqual(row['tooltips'], [f'cwic_space_cost_{var}_tt'])
        joint = batch[3]
        self.assertEqual((joint['amount'], joint['cash_relation'], joint['class']),
                         (D('-0.5'), 'missing', 'elective event option (free alternative)'))
        self.assertEqual(joint['tooltip_d'], [D('0.5')])
        self.assertEqual(joint['alternatives'], '2 options, paying [0], this 0')

    def test_space_prices_writers_and_gates(self):
        prices = {var: [(k, a) for k, a, _, _ in writes] for var, writes in self.space['prices'].items()}
        self.assertEqual(prices, {'cwic_space_cost_sat': [('set_variable', '2')],
                                  'cwic_space_cost_crew': [('set_variable', '5')],
                                  'cwic_space_cost_probe': [('set_variable', '3')]})
        self.assertEqual(self.space['halving'], ['cwic_space_cost_crew', 'cwic_space_cost_sat'])
        self.assertEqual(len(self.space['reusable_callers']), 2)
        for name, launch in self.space['launches'].items():
            self.assertIn('cwic_economy_disabled = yes', launch['cost_trigger'])
            self.assertEqual(launch['repeat'], ('no', '365'))
            self.assertIn('factor = 0 NOT = { cwic_can_afford_upkeep = yes }', launch['ai'])
            self.assertIsNone(launch['cost'])
        self.assertIn('hidden_effect = { cwic_change_money = yes }', self.space['pay_launch'])
        options = self.space['joint']['options']
        self.assertEqual([o['trigger'] for o in options], ['', ''])
        self.assertEqual(options[1]['body'], '')
        self.assertEqual(self.space['joint']['senders'],
                         ['common/decisions/cwic_space_debug_decisions.txt:388',
                          'common/special_projects/projects/cwic_space_special_projects.txt:245'])

    def test_cash_relations(self):
        self.assertEqual(census.relation([('>', '0.5', False, 'currentMoney')], D('0.5')), 'strict-equal')
        self.assertEqual(census.relation([('<', '0.5', True, 'currentMoney')], D('0.5')), 'inclusive-equal')
        self.assertEqual(census.relation([('>', '0.49', False, 'currentMoney')], D('0.5')), 'strict-near-below:0.49')
        self.assertEqual(census.relation([('>', '0.1', False, 'currentMoney')], D('0.5')), 'strict-below:0.1')
        self.assertEqual(census.relation([('>', '10', False, 'currentMoney')], D('0.5')), 'strict-above:10')
        self.assertEqual(census.relation([], D('0.5')), 'missing')

    def mutated(self, path, old, new):
        mod = census.Mod.__new__(census.Mod)
        mod.rev, mod.paths, mod._parsed = None, self.work.paths, {}
        self.assertIn(old, self.work.texts[path])
        mod.texts = {**self.work.texts, path: self.work.texts[path].replace(old, new, 1)}
        return mod

    def test_worktree_matches_approved_batch_one(self):
        self.work = census.Mod(None)
        self.assertEqual(census.compare(self.mod, self.work, census.english_file(census.ORACLE),
                                        census.english_file(None)), [])
        for path in census.BATCH_ONE_FILES:
            self.assertNotRegex(self.work.texts[path], r'\bcwic_change_money\s*=\s*yes')
        literal = [s for s in census.sites(self.work, census.census(None, self.work)) if s['posting'] == census.LITERAL]
        self.assertEqual(len(literal), 584)

    def test_compare_rejects_unsafe_batch_one(self):
        self.work = census.Mod(None)
        pay = census.SPACE_EFFECTS
        decisions, joint = census.SPACE_DECISIONS, census.JOINT_EVENTS
        paid = 'limit = { check_variable = { cwic_elective_paid = 1 } }'
        cases = {
            'free launch': (pay, 'cwic_try_elective_spend = yes', ''),
            'legacy launch': (pay, 'set_temp_variable = { cwic_elective_cost = cwic_space_launch_cost }\n\tcwic_try_elective_spend = yes',
                              'set_temp_variable = { money_change_temp = cwic_space_launch_cost }\n\t'
                              'multiply_temp_variable = { money_change_temp = -1 }\n\tcwic_change_money = yes'),
            'ungated launch reward': (decisions, paid, 'limit = { always = yes }'),
            'inclusive launch gate': (decisions, 'check_variable = { currentMoney > cwic_space_cost_sat }',
                                      'NOT = { check_variable = { currentMoney < cwic_space_cost_sat } }'),
            'disabled bypass kept': (decisions, 'check_variable = { currentMoney > cwic_space_cost_crew }',
                                     'OR = { cwic_economy_disabled = yes check_variable = { currentMoney > cwic_space_cost_crew } }'),
            'repriced joint': (joint, 'cwic_elective_cost = 0.5', 'cwic_elective_cost = 0.4'),
            'free joint': (joint, 'cwic_try_elective_spend = yes', ''),
            'joint reward first': (joint, paid, 'limit = { always = yes }'),
            'joint AI unchanged': (joint, 'modifier = { factor = 0 NOT = { check_variable = { currentMoney > 0.5 } } }', ''),
            'decline changed': (joint, 'name = cwic_space_joint.1.b', 'name = cwic_space_joint.1.b\n\t\tadd_political_power = 1'),
        }
        for label, (path, old, new) in cases.items():
            with self.subTest(label):
                self.assertTrue(census.compare(self.mod, self.mutated(path, old, new)))
        loc = census.english_file(None)
        self.assertTrue(census.compare(self.mod, self.work, census.english_file(census.ORACLE),
                                       loc.replace('stay out of the programme', 'decline')))

    def test_flags_reported(self):
        flags = collections.Counter(f for r in self.rows for f in r['flags'])
        self.assertEqual(flags['price-text-mismatch'], 17)
        self.assertEqual(flags['preview-only'], 9)
        mismatch = {r['container'] for r in self.rows if 'price-text-mismatch' in r['flags']}
        self.assertIn('PRC_Develope_the_DPRK', mismatch)


if __name__ == '__main__':
    unittest.main()
