"""Reconcile the Malaya/VIE conflict Finance census with the oracle."""

import re
import unittest
from decimal import Decimal as D

import conflict_finance_census as census

CALL = re.compile(r'\bcwic_change_money\s*=\s*yes')


class ConflictFinanceCensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = census.census()
        cls.malaya = [r for r in cls.rows if r['system'] == 'malaya']
        cls.vie = [r for r in cls.rows if r['system'].startswith('vie_')]

    def test_parser_accounts_for_every_literal_call(self):
        for path, expected in ((census.MALAYA, 79), (census.VIE, 74)):
            text = re.sub(r'#[^\n]*', '', census.read(census.ORACLE, path))
            literal = sorted(text.count('\n', 0, m.start()) + 1 for m in CALL.finditer(text))
            parsed = sorted(line for r in self.rows if r['file'] == path for line in r['money_lines'])
            self.assertEqual(len(literal), expected)
            self.assertEqual(len(parsed), expected)

    def test_malaya_families_and_reachability(self):
        self.assertEqual(len(self.malaya), 79)
        actors = {r['id'] // 100 * 100: r['actors'] for r in self.malaya}
        self.assertEqual(actors, {1000: 'MLA', 1100: 'ENG MAL', 1200: 'NBO', 1300: '-', 1400: '-', 1500: '-',
                                  1600: 'MLA', 1700: '-', 1800: 'SRM', 1900: 'SIA'})
        classes = {}
        for row in self.malaya:
            classes[row['class']] = classes.get(row['class'], 0) + 1
        self.assertEqual(classes, {'elective_purchase': 55, 'unreachable_purchase': 22, 'free_action': 2})
        self.assertEqual({r['id'] for r in self.malaya if r['class'] == 'free_action'}, {1010, 1110})

    def test_malaya_gates_and_other_legs(self):
        relations = {}
        for row in self.malaya:
            if row['debit_d']:
                relations[row['gate_relation']] = relations.get(row['gate_relation'], 0) + 1
        self.assertEqual(relations, {'none': 17, 'equal': 16, 'above_debit': 24, 'below_debit': 20})
        texts = [r for r in self.malaya if r['text_d'] is not None]
        self.assertEqual(len(texts), 54)
        self.assertTrue(all(r['text_d'] == r['gate_d'] for r in texts))
        legs = {r['id']: r['other_legs'] for r in self.malaya if r['other_legs']}
        self.assertEqual(legs, {1000: [('else/MLA', D('0.06'))], 1104: [('MLA', D('-0.08'))]})
        row = next(r for r in self.malaya if r['id'] == 1000)
        self.assertEqual(row['debit_d'], D('0.12'))

    def test_vie_actions_are_gated_and_never_borrow(self):
        self.assertEqual(len(self.vie), 72)
        self.assertTrue(all(r['class'] == 'gated_purchase' for r in self.vie))
        self.assertTrue(all(r['gate_d'] >= r['debit_d'] for r in self.vie))
        prices = {(r['system'], r['debit_d'], r['gate_d']) for r in self.vie}
        self.assertEqual(prices, {('vie_open_diplomacy', D('0.25'), D('0.25')),
                                  ('vie_open_diplomacy', D('0.499999'), D('0.50')),
                                  ('vie_promise_funds', D('0.0499999'), D('0.05')),
                                  ('vie_promise_funds', D('0.15'), D('0.15'))})
        self.assertTrue(census.struggle_recheck(census.ORACLE))

    def test_worktree_matches_approved_migration(self):
        self.assertEqual(census.compare(census.sources(census.ORACLE), census.sources(None)), [])

    def test_compare_rejects_unsafe_migrations(self):
        old, work = census.sources(census.ORACLE), census.sources(None)
        body = census.definition(work[census.MALAYA], 'mla_malaya_state_pseudo_decision_effect')
        _, clause, offset = next(census.malaya_branches(body))
        end = next((off for _, _, off in census.malaya_branches(body) if off > offset), len(work[census.MALAYA]))
        row = work[census.MALAYA][offset:end]
        mutations = {
            'free': row.replace('cwic_try_elective_spend = yes', 'cwic_try_elective_spend = no', 1),
            'repriced': re.sub(r'(cwic_elective_cost\s*=\s*)[\d.]+', r'\g<1>9', row, count=1),
            'legacy': row.replace('cwic_try_elective_spend = yes', 'cwic_change_money = yes', 1),
        }
        for label, changed in mutations.items():
            with self.subTest(label=label):
                self.assertNotEqual(row, changed)
                mutant = dict(work, **{census.MALAYA: work[census.MALAYA][:offset] + changed +
                                       work[census.MALAYA][end:]})
                self.assertTrue(any('Malaya 1000:' in failure for failure in census.compare(old, mutant)))

        vie = work[census.VIE]
        start = vie.index('VIE_OpenDiplomacy_effect =')
        end = vie.index('VIE_PromiseFunds_effect =', start)
        section = vie[start:end]
        mutations = {
            'free': section.replace('cwic_try_elective_spend = yes', 'cwic_try_elective_spend = no', 1),
            'repriced': re.sub(r'(cwic_elective_cost\s*=\s*)0\.25', r'\g<1>9', section, count=1),
            'legacy': section.replace('cwic_try_elective_spend = yes', 'cwic_change_money = yes', 1),
        }
        for label, changed in mutations.items():
            with self.subTest(system='VIE', label=label):
                self.assertNotEqual(section, changed)
                mutant = dict(work, **{census.VIE: vie[:start] + changed + vie[end:]})
                self.assertTrue(any('VIE_OpenDiplomacy_effect:' in failure
                                    for failure in census.compare(old, mutant)))

    def test_remittance_and_wealth_gates(self):
        remit = next(r for r in self.rows if r['system'] == 'trp_remittance')
        self.assertEqual(remit['other_legs'], [('if/if', 'trp_remit'), ('if/if/VIE', 'trp_remit')])
        gates = census.wealth_gates(census.ORACLE)
        self.assertEqual(len(gates), 9)
        self.assertEqual({amount for _, amount in gates}, {D(5), D(10), D(15)})


if __name__ == '__main__':
    unittest.main()
