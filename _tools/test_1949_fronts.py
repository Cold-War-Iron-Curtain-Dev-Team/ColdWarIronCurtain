"""Regression checks for Greece and the 1949 Indochina command.

Run python _tools/test_1949_fronts.py. The engine's division totals and
reciprocal front sections still need a campaign run through May 30.
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / 'mio'))
from validate_mios import MOD, parse, walk


class FrontTests(unittest.TestCase):
    def test_greek_civil_war_requests(self):
        strategy, = parse(MOD / 'common/ai_strategy/GRE.txt').children('annex_commigreece')
        requests = [(n.get('tag'), int(n.get('value'))) for n in strategy.children('ai_strategy')
                    if n.get('type') == 'front_unit_request']
        # The previous +/-5000 weights demanded 1,850 divisions on May 24.
        self.assertCountEqual(requests, [('PDG', 75), ('BUL', -75)])

    def test_montagnard_unification(self):
        events = parse(MOD / 'events/VIE_Events.txt').children('country_event')
        event, = [e for e in events if e.get('id') == 'FUL_Unification.1']
        option, = event.children('option')
        # Recreating the same subject on May 30 briefly breaks both Cambodian
        # fronts. Still integrate FUL if either its overlord or its level differs.
        change, = [n for n in walk(option) if n.key == 'set_autonomy']
        self.assertNotIn(change, option.children('set_autonomy'))
        gate, = [n for n in option.children('if') if change in n.children('set_autonomy')]
        scope, = gate.children('limit')[0].children('FUL')
        alternatives, = scope.children('OR')
        checks = [(c.key, c.value) for n in alternatives.children('NOT') for c in n.children()]
        self.assertCountEqual(checks, [('is_subject_of', 'VIE'),
                                       ('has_autonomy_state', 'autonomy_integrated_puppet')])
        self.assertEqual(change.get('target'), 'FUL')
        self.assertEqual(change.get('autonomous_state'), 'autonomy_integrated_puppet')
        self.assertEqual(change.get('end_wars'), 'no')
        self.assertEqual(change.get('end_civil_wars'), 'no')

        # The political settlement and Da Lat transfer always happen.
        domain, = option.children('FUL')
        self.assertEqual(domain.get('set_cosmetic_tag'), 'FUL_VIE_FRA')
        self.assertEqual(domain.children('set_politics')[0].get('ruling_party'), 'monarchism')
        self.assertEqual(option.children('1757')[0].get('transfer_state_to'), 'VIE')


if __name__ == '__main__':
    unittest.main()
