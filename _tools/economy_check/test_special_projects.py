"""Reconcile the special-project Finance census with the pre-migration oracle."""

import collections
import re
import unittest
from decimal import Decimal as D

import special_project_census as census

CALL = re.compile(r'\bcwic_change_money\s*=\s*yes')
EXCEPTIONS = {
    'sp_ev_usa_four_inch_flight': ('sp_crew_suborbital_capsule', 'original_tag = USA',
                                   [('refusal_fallback', D('0'), [D('-0.05')], True),
                                    ('elective_funded', D('0.3'), [], False)]),
    'sp_ev_sov_n1_design': ('sp_crew_lunar_capsule', 'original_tag = SOV',
                            [('default_expenditure', D('1.5'), [D('-0.15')], True),
                             ('unpaid_alternative', D('0'), [D('0.05')], False)]),
    'sp_ev_sov_n1_failures': ('sp_crew_lunar_capsule', 'original_tag = SOV',
                              [('default_expenditure', D('1'), [D('-0.1')], True),
                               ('unpaid_alternative', D('0'), [D('-0.15')], False)]),
    'sp_ev_usa_apollo13': ('sp_outpost_lunar', 'original_tag = USA',
                           [('default_expenditure', D('1'), [], True),
                            ('refusal_fallback', D('0'), [D('-0.1')], False)]),
}


class SpecialProjectCensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = census.census()
        cls.rewards = collections.defaultdict(list)
        for row in cls.rows:
            cls.rewards[row['reward']].append(row)
        cls.paid = [r for r in cls.rows if r['money_lines']]

    def test_parser_accounts_for_every_literal_call(self):
        for path, expected in ((census.COMPLICATIONS, 395), (census.PROJECTS, 4)):
            text = re.sub(r'#[^\n]*', '', census.read(census.ORACLE, path))
            literal = sorted(text.count('\n', 0, m.start()) + 1 for m in CALL.finditer(text))
            parsed = sorted(line for r in self.paid if r['file'] == path for line in r['money_lines'])
            self.assertEqual(len(literal), expected)
            self.assertEqual(parsed, literal)
        self.assertTrue(all(len(r['money_lines']) == 1 and r['money_d'] > 0 for r in self.paid))

    def test_complication_family_is_uniform(self):
        complications = {k: v for k, v in self.rewards.items() if v[0]['file'] == census.COMPLICATIONS}
        self.assertEqual(len(complications), 395)
        prices = collections.Counter()
        for reward, (paid, pp, fallback) in complications.items():
            with self.subTest(reward=reward):
                self.assertEqual([r['class'] for r in (paid, pp, fallback)],
                                 ['elective_funded', 'pp_alternative', 'refusal_fallback'])
                self.assertEqual((paid['default'], pp['default'], fallback['default']), (False, False, True))
                self.assertEqual((paid['once'], paid['allowed']), ('no', 'always'))
                self.assertEqual(paid['tooltip_d'], paid['money_d'])
                self.assertEqual((paid['pp'], paid['progress'], paid['other']), (0, [], []))
                self.assertTrue(pp['pp'] < 0 and not pp['progress'] and not pp['other'])
                self.assertEqual((fallback['progress'], fallback['pp'], fallback['other']), ([D('-0.05')], 0, []))
                self.assertTrue(paid['projects'])
                prices[paid['money_d']] += 1
        self.assertEqual((min(prices), max(prices), sum(prices.values())), (D('0.05'), D('1.5'), 395))

    def test_project_exceptions(self):
        exceptions = {k: v for k, v in self.rewards.items()
                      if v[0]['file'] == census.PROJECTS and any(r['money_lines'] for r in v)}
        self.assertEqual(set(exceptions), set(EXCEPTIONS))
        for reward, (project, allowed, expected) in EXCEPTIONS.items():
            with self.subTest(reward=reward):
                rows = exceptions[reward]
                self.assertEqual([(r['class'], r['money_d'], r['progress'], r['default']) for r in rows], expected)
                self.assertEqual({(r['project'], r['allowed'], r['once']) for r in rows}, {(project, allowed, 'yes')})
                self.assertTrue(all(r['tooltip_d'] is None for r in rows))

    def test_worktree_matches_approved_migration(self):
        work = census.census(None)
        helpers, loc = census.read(None, census.HELPERS), census.read(None, census.LOCALISATION)
        self.assertEqual(census.compare(self.rows, work, helpers, loc), [])
        legacy = [r['option'] for r in work if r['api'] == 'legacy']
        self.assertEqual(legacy, ['sp_ev_sov_n1_design_a'])

    def test_compare_rejects_unsafe_migrations(self):
        work = census.census(None)
        helpers, loc = census.read(None, census.HELPERS), census.read(None, census.LOCALISATION)
        target = next(i for i, r in enumerate(work) if r['option'] == 'sp_cwic_space_cx_1001_a')
        free = census.render(census.parse('''iteration_output = { country_effects = {
            custom_effect_tooltip = cwic_space_costs_0_2_tt
            hidden_effect = { set_temp_variable = { cwic_elective_cost = 0.2 } cwic_try_elective_spend = yes } } }'''))
        cases = {
            'free progress': dict(work[target], body=free),
            'repriced': dict(work[target], body=work[target]['body'].replace('= 0.2 }', '= 0.25 }'), money_d=D('0.25')),
            'legacy kept': dict(work[target], body=self.rows[target]['body'], api='legacy'),
        }
        for name, row in cases.items():
            with self.subTest(name):
                mutated = work[:target] + [row] + work[target + 1:]
                self.assertTrue(census.compare(self.rows, mutated, helpers, loc))
        no_fallback = helpers.replace('FROM = { add_project_progress_ratio = constant:sp_progress.loss.low }', '')
        self.assertTrue(census.compare(self.rows, work, no_fallback, loc))
        self.assertTrue(census.compare(self.rows, work, helpers, loc.replace('cwic_space_unfunded_apollo13_tt', 'x')))

    def test_complications_reach_only_superpower_space_projects(self):
        used = {r['reward'] for r in self.rows if r['file'] == census.COMPLICATIONS}
        self.assertTrue(all(self.rewards[r][0]['projects'] for r in used))
        gates = {g for r in self.paid for g in r['project_allowed']}
        self.assertEqual(gates, {'OR = { tag = USA tag = SOV }', 'tag = USA', 'tag = SOV'})


if __name__ == '__main__':
    unittest.main()
