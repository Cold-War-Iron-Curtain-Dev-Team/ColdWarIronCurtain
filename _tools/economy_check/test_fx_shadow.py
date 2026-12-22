import unittest
from decimal import Decimal as D

import fx_shadow as fx


def close(gdp=1200, service=(), draw=0, bank=2, opening=5, paid=0, received=0, issuer=0, strength=100, **ledger):
    eco = dict.fromkeys(fx.ECO, D(0))
    eco.update(gdp=D(gdp), civilian=D(strength), issuer=D(issuer), bank=D(bank))
    led = dict(opening_x=D(opening), paid_x=D(paid), received_x=D(received), named_x={}, intervention_x=D(0),
               draw_d=D(draw), tranche_d=D(0))
    led.update(ledger)
    return dict(share=D(1), ledger=led, economy=eco, service=[(b, o, D(p), D(i), D(0)) for b, o, p, i in service], aid=D(0))


class Shadow(unittest.TestCase):
    def world(self):
        return {('USA', '1949-06'): close(6000, issuer=1, opening=1000, received='.5', strength=500),
                ('ENG', '1949-06'): close(960, [(4, 'BRC', 1, 1), (8, 'JPM', 1, '.5'), (2, 'ENG', 3, 3)], paid='.5'),
                ('GHA', '1949-06'): close(120, [(4, 'BRC', '.1', 0), (10, 'WBK', '.2', '.1')], draw=1, bank=3, strength=30),
                ('FRA', '1949-06'): close(1000, draw=2, bank=3, strength=90)}

    def test_every_flow_has_a_counterparty(self):
        monthly, single, institutions = fx.flows(self.world())
        moves, once = monthly['1949-06'], single['1949-06']
        self.assertAlmostEqual(sum(m['trade'] for m in moves.values()), 0, places=18)
        self.assertAlmostEqual(sum(m['loans'] for m in (*moves.values(), *once.values()))
                               + sum(institutions.values()), 0, places=18)
        aid = fx.simulate(self.world(), D(0), months=40, erp=True, causes=('aid',))['countries']
        self.assertAlmostEqual(sum(r['flows']['aid'] for r in aid.values()), 0, places=18)

    def test_private_pool_is_zero_sum_and_follows_reserves(self):
        rows = {tag: row['economy'] for (tag, _), row in self.world().items()}
        plain = fx.pool(rows, D('.03'))
        self.assertAlmostEqual(sum(plain.values()), 0, places=18)
        balances = {'USA': D(1000), 'ENG': D('1.92'), 'GHA': D(5), 'FRA': D(20)}
        adjusted = fx.pool(rows, D('.03'), balances)
        self.assertAlmostEqual(sum(adjusted.values()), 0, places=18)
        size = D('.03') / 12 * (6000 * 2 + 960 // 4 + 120 + 1000)
        self.assertAlmostEqual(adjusted['ENG'], size * 100 / 720 - D('.03') / 12 * 240, places=18)

    def test_bloc_trade_clears_apart(self):
        rows = {tag: row['economy'] for (tag, _), row in self.world().items()}
        clearing = {}
        world = fx.pool(rows, D('.03'), None, {'GHA': D('.2'), 'FRA': D('.2')}, clearing)
        self.assertAlmostEqual(sum(world.values()), 0, places=18)
        self.assertAlmostEqual(sum(clearing.values()), 0, places=18)
        self.assertEqual((clearing['USA'], clearing['ENG']), (0, 0))
        self.assertAlmostEqual(clearing['GHA'], D('.03') / 12 * D('.8') * (D(1120) * 30 / 120 - 120), places=18)

    def test_own_bank_is_domestic_and_others_pay_the_host(self):
        monthly, single, _ = fx.flows(self.world())
        moves, once = monthly['1949-06'], single['1949-06']
        self.assertEqual(moves['ENG']['loans'], D('-1.5') + D('.1'))   # pays JP Morgan, not Barclays; GHA pays Barclays
        self.assertEqual(moves['USA']['loans'], D('1.5'))
        self.assertEqual(moves['GHA']['loans'], D('-.4'))
        self.assertEqual((once['GHA']['loans'], once['FRA']['loans']), (1, -1))   # FRA's own draw is domestic

    def test_issuer_pays_with_liabilities(self):
        world = self.world()
        world['USA', '1949-06']['ledger'].update(paid_x=D(4), received_x=D(1))
        usa = fx.simulate(world, D(0), months=3, causes=('trade',))['countries']['USA']
        self.assertEqual((usa['closing'], usa['liability']), (1000, 9))
        world['USA', '1949-06']['ledger'].update(paid_x=D(0))
        usa = fx.simulate(world, D(0), months=3, causes=('trade',))['countries']['USA']
        self.assertEqual((usa['closing'], usa['liability']), (1003, 0))

    def test_thresholds_and_history(self):
        eng = fx.simulate(self.world(), D(0), months=12, causes=('trade', 'loans'))['countries']['ENG']
        self.assertEqual(eng['net'], D('-1.9'))
        self.assertEqual(eng['low'], {3: 2, 2: 2, 1: 3, 0: 3})
        gha = fx.simulate(self.world(), D(0), months=12, causes=('loans',))['countries']['GHA']
        self.assertEqual(gha['closing'], 5 + 1 - 12 * D('.4'))        # the draw is not repeated

    def test_aid_follows_fiscal_years_and_ends(self):
        self.assertAlmostEqual(fx.aid_month('ENG', '1949-06'), D('2.778'), places=3)
        self.assertAlmostEqual(fx.aid_month('ENG', '1949-07'), D('1.917'), places=3)
        self.assertGreater(fx.aid_month('ENG', '1952-06'), 0)
        self.assertEqual((fx.aid_month('ENG', '1952-07'), fx.aid_month('SWI', '1949-06')), (0, 0))
        self.assertEqual([fx.later('1949-06', n) for n in (0, 6, 7, 37)], ['1949-06', '1949-12', '1950-01', '1952-07'])

    def test_limits_change_only_what_they_name(self):
        world = self.world()
        world['ENG', '1949-06']['ledger'].update(intervention_x=D(1), opening_x=D(6))
        run = lambda **k: fx.simulate(world, D(0), months=12, causes=('trade', 'peg'), **k)
        free, floated, both = run(), run(float_below=D(4)), run(float_below=D(4), limit=True)
        eng = [r['countries']['ENG'] for r in (free, floated, both)]
        self.assertEqual([r['flows']['peg'] for r in eng], [-12, -2, -2])
        self.assertEqual([r['closing'] for r in eng], [-12, -2, D('.5')])
        self.assertEqual(both['refused'], {'ENG': [5, D('2.5')]})
        for r in (free, floated, both):
            self.assertEqual(sum(c['flows']['trade'] for c in r['countries'].values()), 0)

    def test_private_floor_holds_every_month(self):
        world = {('GHA', '1949-06'): close(6000, opening=1, strength=0), ('USA', '1949-06'): close(1200, issuer=1, opening=1000)}
        run = lambda months, **k: -fx.simulate(world, months=months, causes=('private',), adjust=True, **k)['countries']['GHA']['flows']['private']
        self.assertAlmostEqual(run(12), 12 * D('2.5'), places=15)          # a quarter of 10 X a month, even below zero
        self.assertLess(run(12, private_floor=D(0)), 1)

    def test_strength_never_negative(self):
        eco = dict.fromkeys(fx.ECO, D(0))
        eco['civilian'] = D(-5)
        self.assertEqual(fx.strength(eco), 0)


if __name__ == '__main__':
    unittest.main()
