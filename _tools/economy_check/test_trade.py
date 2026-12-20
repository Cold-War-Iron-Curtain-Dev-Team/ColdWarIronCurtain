import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

import ordinary_finance_census as ordinary
import trade_finance_census as census
import trade_settlement as ts


def line(kind, *values, period=('1949', 'June')):
    return f'[effectimplementation.cpp:1] CWIC_TR1;{kind};{period[0]};{period[1]};' + ';'.join(map(str, values)) + '\n'


class Model(unittest.TestCase):
    def test_conservation_and_carry_over_closes(self):
        w = ts.World()
        w.submit('SGP', 'USA', 5, 3, '1.5')
        w.submit('KUW', 'USA', 5, 2, '1.5')
        debits = receipts = D(0)
        for period, imports in (('06', D('2.66664')), ('07', D(3)), ('08', D(3))):
            receipts += w.collect('USA')              # seller closes first: last month's legs arrive now
            cost, legs, bases = w.settle('SGP', period, {5: imports})
            debits += cost
            self.assertGreaterEqual(bases[5], 0)
            cost, _, _ = w.settle('KUW', period, {5: D(2)})
            debits += cost
        receipts += w.collect('USA')
        self.assertEqual(debits, receipts)
        # 2.66664 x 1.5 = 3.99996 -> .00399 posted, .00996 carried into July
        self.assertEqual(ts.bill('2.66664', '1.5', 0), (D('.00399'), D('.00996')))
        self.assertEqual(ts.bill(3, '1.5', '.00996'), (D('.00450'), D('.00996')))

    def test_inferred_receipt_in_request_order_and_remainder_to_legacy(self):
        w = ts.World()
        first = w.submit('SGP', 'USA', 5, 4, 1)
        second = w.submit('SGP', 'JAP', 5, 4, 1)
        cost, legs, bases = w.settle('SGP', '06', {5: D(5)})
        self.assertEqual([(l['id'], l['got']) for l in legs], [(first, 4), (second, 1)])
        self.assertEqual(bases[5], 0)
        cost, legs, bases = w.settle('SGP', '07', {5: D(10)})
        self.assertEqual(bases[5], D(2))              # unattributed native imports stay legacy-billed
        self.assertEqual(cost, D('.008'))

    def test_competing_buyers_bill_only_their_own_imports(self):
        w = ts.World()
        w.submit('SGP', 'USA', 5, 4, 1)
        w.submit('KUW', 'USA', 5, 4, 1)
        a, _, _ = w.settle('SGP', '06', {5: D(3)})
        b, legs, _ = w.settle('KUW', '06', {5: D(0)})
        self.assertEqual((a, b, legs[0]['reason']), (D('.003'), 0, 2))
        self.assertEqual(w.collect('USA'), D('.003'))

    def test_duplicate_close_and_in_close_submission(self):
        w = ts.World()
        w.submit('SGP', 'USA', 7, 5, '.09', prom=5, in_close=True)
        cost, legs, _ = w.settle('SGP', '06', {7: D(5)})
        self.assertEqual((cost, legs), (0, []))      # submitted during this close: waits
        cost, legs, _ = w.settle('SGP', '07', {7: D(5)})
        again, legs2, _ = w.settle('SGP', '07', {7: D(5)})
        self.assertEqual((again, legs2), (0, []))
        self.assertEqual(w.collect('USA'), cost)

    def test_interruption_releases_promise_without_billing(self):
        w = ts.World()
        w.submit('SGP', 'USA', 8, 4, '.24', prom=4)
        cost, legs, bases = w.settle('SGP', '06', {8: D(4)}, allowed=lambda s: False)
        self.assertEqual((cost, legs[0]['reason'], legs[0]['released'], bases[8]), (0, 1, 4, 4))
        self.assertEqual(w.promised['USA', 8], 0)

    def test_promise_released_on_second_close_and_expiry(self):
        w = ts.World()
        w.submit('SGP', 'USA', 7, 5, '.09', prom=5)
        released = [w.settle('SGP', str(m), {7: D(5)})[1][0]['released'] for m in range(1, 13)]
        self.assertEqual(released, [0, 5] + [0] * 10)
        self.assertEqual(w.requests['SGP'], [])       # expired after 12 closes


class Log(unittest.TestCase):
    def write(self, text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / 'game.log'
        path.write_text(text)
        return str(path)

    def good(self):
        return (line('REQ', 'SGP', 1, 7, 5, 3, '1.5', 0, 1, 0)
                + line('LEG', 'SGP', 'USA', 1, 5, '2.66664', '.00399', '.00996', 0, 0)
                + line('RCV', 'USA', '.00399', period=('1949', 'July'))
                + line('LEG', 'SGP', 'USA', 1, 5, 3, '.0045', '.00996', 0, 0, period=('1949', 'July'))
                + line('LEG', 'SGP', 'USA', 1, 5, 0, 0, '.00996', 0, 2, period=('1949', 'August')))

    def test_reconciles(self):
        summary, failures = ts.check([self.write(self.good())])
        self.assertEqual(failures, [])
        self.assertEqual((summary['buyer_debits'], summary['seller_receipts'], summary['pending_receivable']),
                         (D('.00849'), D('.00399'), D('.0045')))

    def test_mutations_fail(self):
        good = self.good()
        for old, new in (('.00399;.00996', '.004;.00996'),                    # wrong rounding
                         ('RCV;1949;July;USA;.00399', 'RCV;1949;July;USA;.004'),  # unmatched receipt
                         ('August', 'July')):                                 # duplicate settlement
            self.assertNotEqual(ts.check([self.write(good.replace(old, new, 1))])[1], [], old)
        extra = good + line('LEG', 'SGP', 'USA', 1, 5, 1, '.0015', '.00996', 0, 0, period=('1949', 'September'))
        self.assertIn('closed', ' '.join(ts.check([self.write(extra)])[1]))


class Census(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = ordinary.read_many(census.ORACLE, census.FILES)
        cls.worktree = ordinary.read_many(None, census.FILES)

    def test_worktree_matches_contract(self):
        self.assertEqual(census.compare(self.oracle, self.worktree), [])

    def test_mutations_detected(self):
        cases = {
            census.GOODS: ('\t\t\t\tcwic_trade_record_request = yes\n', ''),
            census.PRC: ('limit = { PRC = { cwic_trade_route_allowed = yes } }', 'limit = { always = yes }'),
            census.TRADE: ('days < 20', 'days < 0'),
            census.PULSE: ('set_temp_variable = { cwic_trade_settle_armed = 1 }', ''),
            census.BUDGET: ('\tsubtract_from_variable = { IncomeTotal = cwic_trade_settled_cost }\n',
                            '\tsubtract_from_variable = { IncomeTotal = cwic_trade_settled_cost }\n' * 2),
        }
        texts = dict(self.worktree)
        texts[census.TRADE] = texts[census.TRADE].replace('\t\t\tcheck_variable = { cwic_trade_settle_armed = 1 }\n', '', 1)
        self.assertNotEqual(census.compare(self.oracle, texts), [])
        for path, (old, new) in cases.items():
            texts = dict(self.worktree)
            self.assertIn(old, texts[path], path)
            texts[path] = texts[path].replace(old, new, 1)
            self.assertNotEqual(census.compare(self.oracle, texts), [], path)
        texts = dict(self.worktree)
        texts[census.TRADE] = texts[census.TRADE].replace(
            'add_to_variable = { cwic_trade_receivable = cwic_trq_post }',
            'add_to_variable = { cwic_trade_receivable = cwic_trq_got }')
        self.assertNotEqual(census.compare(self.oracle, texts), [])


if __name__ == '__main__':
    unittest.main()
