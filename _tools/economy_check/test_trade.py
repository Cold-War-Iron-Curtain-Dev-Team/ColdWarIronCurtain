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

    def test_shadow_reload(self):
        def close(tag, cost, income, count):
            prefix = f'CWIC_FT1;{tag};1949;June;1;'
            return ''.join(prefix + row + '\n' for row in (
                f'settle;{cost};{income};{count}', 'flows;' + ';'.join(['0'] * 13),
                'reserves;1;1;0;0;0;0', 'close;0;0;0;1;0;0;0'))

        start = (line('REQ', 'SGP', 1, 7, 5, 3, '1.5', 0, 1, 0)
                 + line('REQ', 'SGP', 2, 7, 3, 30, 1, 0, 4, 0)
                 + line('REQ', 'SGP', 3, 7, 1, 1, 1, 0, 5, 0)
                 + 'CWIC_M1;ALLOC;1949;June;SGP;1;3;2.66664\n')
        end = ('CWIC_M1;SUB;1949;June;SGP;3\n'
               + line('LEG', 'SGP', 'USA', 1, 5, '2.66664', '.00399', '.00996', 0, 0)
               + close('SGP', '.00399', 0, 2)
               + line('RCV', 'USA', '.00399') + close('USA', 0, '.00399', 0))
        ledger = []
        _, failures = ts.check([self.write(start), self.write(end)], ledger=ledger)
        self.assertEqual(failures, [])
        buyer, seller = ledger
        self.assertEqual(buyer['available_d'], D('-.03450'))
        self.assertEqual(buyer['available_x'], D('-.00849'))
        self.assertEqual(seller['posted_x'], D('.00399'))
        with self.assertRaises(ts.LogError):
            ts.check([self.write(start + end.replace('settle;.00399', 'settle;0'))], ledger=[])

    def test_rematch_and_aid(self):
        prefix = 'CWIC_FT1;SGP;1949;June;1;'
        log = (line('REQ', 'SGP', 1, 7, 5, 1, 10, 0, 1, 0)
               + line('REQ', 'SGP', 2, 7, 5, 2, 10, 0, 1, 0)
               + line('REQ', 'SGP', 3, 7, 3, 30, 1, 0, 4, 0)
               + 'CWIC_M1;ALLOC;1949;June;SGP;1;0;0\n'
               + 'CWIC_M1;ALLOC;1949;June;SGP;2;2;2\n'
               + 'CWIC_M1;ALLOC;1949;June;SGP;3;30;30\n'
               + line('LEG', 'SGP', 'USA', 1, 5, 0, 0, 0, 0, 2)
               + line('LEG', 'SGP', 'USA', 3, 3, 30, '.03', 0, 0, 3)
               + prefix + 'settle;.03;0;1\n'
               + prefix + 'flows;0;.03;0;0;-.03;0;0;0;0;0;0;0;0\n'
               + prefix + 'reserves;0;0;0;0;0;0\n'
               + prefix + 'close;0;.05;0;.02;.02;0;.02\n')
        ledger = []
        _, failures = ts.check([self.write(log)], ledger=ledger)
        self.assertEqual(failures, [])
        balance, claim = ledger
        self.assertEqual((balance['available_x'], balance['available_d']), (0, 0))
        self.assertEqual((balance['paid_x'], balance['paid_d']), (0, D('.03')))
        self.assertEqual((claim['request'], claim['unbilled']), (2, 2))
        lost = line('LEG', 'SGP', 'USA', 2, 5, 0, 0, 0, 0, 1)
        ledger = []
        _, failures = ts.check([self.write(log + lost)], ledger=ledger)
        self.assertEqual(failures, [])
        self.assertEqual(ledger[-1]['access_lost'], '1949-06')
        self.assertEqual(ledger[-1]['unbilled'], 2)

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
        cls.worktree = ordinary.read_many(None, census.FILES + (census.ACTIONS,))

    def test_worktree_matches_contract(self):
        self.assertEqual(census.compare(self.oracle, self.worktree), [])

    def test_mutations_detected(self):
        cases = {
            census.GOODS: ('\t\t\t\tcwic_trade_record_request = yes\n', ''),
            census.PRC: ('limit = { PRC = { cwic_trade_route_allowed = yes } }', 'limit = { always = yes }'),
            census.TRADE: ('days < 20', 'days < 0'),
            census.PULSE: ('set_temp_variable = { cwic_trade_settle_armed = 1 }', ''),
            census.BUDGET: ('\tadd_to_variable = { totalexp = resource_cost }\n',
                            '\tadd_to_variable = { totalexp = resource_cost }\n' * 2),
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
