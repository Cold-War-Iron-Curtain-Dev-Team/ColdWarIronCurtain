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

    def test_joined_order(self):
        order = line('REQ', 'SGP', 1, 7, 5, 3, 1, 0, 5, 0)
        leg = line('LEG', 'SGP', 'USA', 1, 5, 5, '.005', 0, 0, 0)
        joined = order + 'CWIC_M1;ADD;1949;June;SGP;1;2\n' + leg
        outside = [any('outside 0..' in f for f in ts.check([self.write(text)])[1]) for text in (joined, order + leg)]
        self.assertEqual(outside, [False, True])

    def test_commitments(self):
        def m1(kind, *values, month='June'):
            return f'CWIC_M1;{kind};1949;{month};' + ';'.join(map(str, values)) + '\n'

        def close(month, bill, cash, end, fx, rows, gap=''):
            prefix = f'CWIC_FT1;SGP;1949;{month};1;'
            net = end - cash
            status = 1 if gap else 0
            return ''.join(prefix + r + '\n' for r in (
                *([gap] if gap else []), f'settle;{bill};0;{rows}', f'flows;0;{-net};0;0;{net}' + ';0' * 8,
                'reserves;0;0;0;0;0;0', f'close;{status};{cash};0;{fx};{end};0;{fx}'))

        good = (line('REQ', 'SGP', 1, 7, 5, 2, 1, 0, 2, 0) + m1('BAL', 'SGP', 1, 1, '.0035', '.002', 0)
                + m1('REJ', 'SGP', 7, 7, 5, 1, 5, 2, '.0035', '.002', 0, 6, '.002', 0)
                + line('REQ', 'SGP', 3, 7, 5, 1, 1, 0, 5, 0) + m1('BAL', 'SGP', 1, 3, '.0035', '.003', 0)
                + line('REQ', 'SGP', 2, 7, 5, 2, 1, 0, 3, 0) + m1('BAL', 'SGP', 1, 2, '.0035', '.005', 0)
                + m1('ALLOC', 'SGP', 1, 2, '1.5') + m1('ALLOC', 'SGP', 2, 2, 2) + m1('ALLOC', 'SGP', 3, 1, 1)
                + m1('BAL', 'SGP', 3, 0, '.003', '.0045', 0)
                + m1('SUB', 'SGP', 3) + m1('BAL', 'SGP', 2, 0, '.003', '.0045', 0)
                + line('LEG', 'SGP', 'USA', 1, 5, '1.5', '.0015', 0, 0, 0)
                + line('LEG', 'SGP', 'USA', 2, 5, 2, '.002', 0, 0, 0)
                + line('LEG', 'SGP', 'USA', 3, 5, 1, '.001', 0, 0, 4) + m1('BAL', 'SGP', 4, 0, '.003', '.004', 1)
                + close('June', '.0045', D('.003'), D('-.0015'), 6, 2)
                + m1('FX', 'SGP', 'trade', '-.0045', 0)
                + m1('FX', 'SGP', 'peg_adoption', -2, month='July')
                + line('LEG', 'SGP', 'USA', 1, 5, 0, 0, 0, 0, 1, period=('1949', 'July'))
                + line('LEG', 'SGP', 'USA', 2, 5, 0, 0, 0, 0, 1, period=('1949', 'July'))
                + close('July', 0, D('-.0015'), D('-.0015'), D('3.9955'), 0, 'gap;-.0015;0;6;0;0;-2.0045'))
        ledger = []
        self.assertEqual(ts.check([self.write(good)], ledger=ledger)[1], [])
        out = ts.commitments(ledger)
        self.assertEqual((out['cg_auto']['orders'], out['cg_auto']['overcommitted'], out['cg_auto']['rejections'],
                          out['cg_auto']['refused_promise'], out['content']['overcommitted']), (1, 0, 1, 5, 1))
        self.assertEqual(out['cancelled_billed'], dict(requests=1, value_d=D('.001')))
        self.assertEqual((out['closes']['trade_shortfalls'], out['closes']['shortfall_d']), (1, D('.0015')))
        self.assertEqual(out['fx_by_cause']['peg_adoption'], -2)
        for old, new in (('3;0;.003;.0045', '3;0;.003;.005'),                 # full order held after a partial delivery
                         ('2;0;.003;.0045', '2;0;.003;.0035'),                # delivered goods cancelled free
                         ('SGP;3;1;1\n', 'SGP;3;1;1;.5;.5;USA\n'),            # goods lost in peace
                         (';0;6;.002;0', ';0;6;.003;0'),                      # refusal holding the wrong reserves
                         ('7;7;5;1;5;2;', '7;7;1;1;5;2;'),                    # refused an order it could pay
                         ('1;3;.0035;.003', '1;3;.003;.003'),                 # manual order beyond the available cash
                         (m1('FX', 'SGP', 'peg_adoption', -2, month='July'), '')):  # reserves moved without a cause
            self.assertIn(old, good)
            self.assertNotEqual(ts.check([self.write(good.replace(old, new, 1))], ledger=[])[1], [], old)
        early = good[:good.index(line('LEG', 'SGP', 'USA', 1, 5, 0, 0, 0, 0, 1, period=('1949', 'July')))]
        early += (line('REQ', 'SGP', 4, 7, 5, 4000, 1, 0, 5, 0, period=('1949', 'July'))
                  + m1('BAL', 'SGP', 1, 4, 10, '4.004', 0, month='July'))      # 4 D and X, 3.9955 X of reserves
        eco = m1('ECO', 'SGP', *(0,) * 9, 1, 0, 0)
        beyond = lambda text: [f for f in ts.check([self.write(text)], ledger=[])[1] if 'available reserves' in f]
        self.assertEqual(len(beyond(early)), 1)
        self.assertEqual(beyond(eco + early), [])                             # an issuer needs only cash
        self.assertEqual(beyond(early.replace('5;4000;', '5;3000;').replace('4.004', '3.004')), [])
        unbilled = '3;5;1;.001;0;0;4'                                         # cancelled delivery never billed
        self.assertIn(unbilled, good)
        with self.assertRaises(ts.LogError):
            ts.check([self.write(good.replace(unbilled, '3;5;0;0;0;0;4', 1))], ledger=[])
        posted = m1('FX', 'SGP', 'trade', '-.0045', 0)
        self.assertNotEqual(ts.check([self.write(good.replace(posted, posted.replace('45', '44')))], ledger=[])[1], [])
        with self.assertRaises(ts.LogError):                                  # settled but never moved reserves
            ts.check([self.write(good.replace(posted, ''))], ledger=[])

    def test_private_pools(self):
        # World pool: 9 X over strengths 60 + 24 + 20 + 4. Bloc pool: 2 X over 20 + 36.
        def run(change=None):
            rows = [['USA', '60', '1', '8', '5', '0', '0', '0', '1000', '3'],
                    ['GHA', '24', '1', '1', '2', '0', '0', '0', '6', '0'],
                    ['SOV', '40', '.5', '0', '1.66667', '1.5', '.71429', '-.78571', '22', '0'],
                    ['POL', '40', '.1', '0', '.33333', '.5', '1.28571', '.78571', '5', '0']]
            moves = {'USA': D(-3), 'GHA': D(1), 'SOV': D('1.66667'), 'POL': D('.33333')}
            accounts = {tag: ts.Account() for tag in moves}
            accounts['USA'].liability_x = D(3)
            if change:
                change(rows, moves)
            return ts.check_pools('x', rows, moves, (D(0), D(0)), (D(0), D(0)), accounts)

        self.assertEqual(run(), [])
        for change in (lambda r, m: r[1].__setitem__(4, '2.1'),               # pays out more than it took in
                       lambda r, m: (r[0].__setitem__(4, '4'), r[1].__setitem__(4, '3')),  # not by export strength
                       lambda r, m: m.update(GHA=D(2)),                       # posted something else
                       lambda r, m: r[3].__setitem__(7, '0'),                 # clearing balance lost
                       lambda r, m: r[1].__setitem__(7, '1'),                 # clearing outside the bloc
                       lambda r, m: r[0].__setitem__(9, '0')):                # issuer paid with nothing owed
            self.assertNotEqual(run(change), [])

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

    def test_freight(self):
        # .003 D of steel by sea at 10% through a closed Suez (15%), and .002 D by land at 3% to the seller.
        def frt(*rows, carry='.00001;.00001', weight=9):
            return (''.join(line('FRT', *r, period=('1949', 'July')) for r in rows)
                    + line('FRC', carry, weight, period=('1949', 'July')))

        good = (line('REQ', 'RAJ', 1, 7, 5, 3, 1, 0, 3, 0, 3, '.1') + line('REQ', 'MEX', 2, 8, 5, 2, 1, 0, 3, 0, 1, '.03')
                + line('LEG', 'RAJ', 'ENG', 1, 5, 3, '.003', 0, 0, 0, '.15', '.00045', 0)
                + line('LEG', 'MEX', 'USA', 2, 5, 2, '.002', 0, 0, 0, '.03', '.00006', 0)
                + frt(('NOR', '.00039', '.00039', 8), ('ENG', '.00005', '.00005', 1))
                + line('RCV', 'ENG', '.00305', period=('1949', 'July')) + line('RCV', 'USA', '.00206', period=('1949', 'July')))
        summary, failures = ts.check([self.write(good)])
        self.assertEqual(failures, [])
        self.assertEqual((summary['buyer_debits'], summary['sea_freight'], summary['land_freight'], summary['freight_pool'],
                          summary['pending_receivable']), (D('.00551'), D('.00045'), D('.00006'), D('.00001'), D('.00039')))
        for old, new in (('.03;.00006;0', '.03;.00005;0'),                    # freight not at the billed rate
                         ('.15;.00045;0', '.2;.0006;0'),                      # a rate the order never had
                         ('NOR;.00039;.00039;8', 'NOR;.0004;.0004;8'),        # pool pays more than it took in
                         ('NOR;.00039;.00039;8', 'NOR;.00039;.00039;4'),      # not by convoy stock
                         ('RCV;1949;July;USA;.00206', 'RCV;1949;July;USA;.002')):  # land freight not collected
            self.assertIn(old, good)
            self.assertNotEqual(ts.check([self.write(good.replace(old, new, 1))])[1], [], old)
        order = dict(src=3, qty=D(2), due=D(3), dsp=D(3), prm=D(0), price=D(1), resid=D(0), rte=3, frt=D('.1'), frs=D('.004'))
        self.assertEqual((ts.hold(order), ts.hold(order, True), ts.hold({**order, 'rte': 2}, True)),
                         (D('.0033'), D('.00345'), D('.0033')))
        self.assertEqual(ts.freight(3, 1, '.0333', '.0002'), (D('.0001'), D('.0001')))

    def test_losses(self):
        # Ten units at threat .68: 6.6 arrive, the premium is 17% of them, freight is due on all ten.
        calm, war, shut = (D(0), 1), (D('.68'), 1), (D(0), 2)
        self.assertEqual(ts.at_sea(D(10), calm, war), (D('6.6'), D('.34'), D('1.122')))
        self.assertEqual(ts.at_sea(D(10), (D('.04999'), 1), calm), (10, 0, 0))
        self.assertEqual(ts.at_sea(D(10), (D('.05'), 1), calm)[:2], (D('9.75'), D('.025')))
        self.assertEqual(ts.at_sea(D(0), war, shut), (0, -1, 0))
        good = line('REQ', 'COL', 1, 7, 5, 10, 10, 0, 3, 0, 2, '.1') + line('SEA', 'COL', '.68', 1)
        leg = line('LEG', 'COL', 'USA', 1, 5, '6.6', '.07722', 0, 0, 0, '.1', '.01', 0, 10, '1.122', period=('1949', 'July'))
        self.assertEqual(ts.check([self.write(good + leg)])[1], [])
        for old, new in (('6.6;.07722', '10;.1'),                             # billed for lost goods
                         ('.01;0;10;', '.0066;0;10;'),                        # freight only on arrivals
                         ('1.122', '3'), ('.07722', '.066')):                 # premium above a quarter, or not paid
            self.assertIn(old, leg)
            self.assertNotEqual(ts.check([self.write(good + leg.replace(old, new, 1))])[1], [], old)
        order = dict(src=3, qty=D(10), due=D('6.6'), dsp=D(10), prm=D('1.122'), price=D(10), resid=D(0), rte=2, frt=D('.1'), frs=D(0))
        self.assertEqual(ts.hold(order), D('.08722'))
        self.assertLess(ts.hold(order), ts.hold({**order, 'dsp': D(0)}))      # an order's full bill covers any loss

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


class Succession(unittest.TestCase):
    July, August, September = ('1949', 'July'), ('1949', 'August'), ('1949', 'September')

    def write(self, text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / 'game.log'
        path.write_text(text)
        return str(path)

    def frame(self, dead, heir, rows, receivable=0, period=July):
        return (line('SUC', 'BEGIN', dead, heir, period=period)
                + ''.join(line('SUC', 'ROW', *row, period=period) for row in rows)
                + line('SUC', 'REC', receivable, receivable, period=period) + line('SUC', 'END', dead, period=period))

    def log(self):
        return (line('REQ', 'PAN', 1, 'USA', 5, 3, 1, 0, 3, 0)
                + line('REQ', 'SGP', 2, 'KUW', 1, 2, 2, 0, 3, 0)
                + line('REQ', 'NIC', 3, 'BOL', 2, 2, 1, 0, 3, 0)
                + line('REQ', 'IRQ', 4, 'USA', 5, 2, 1, 0, 3, 0)
                + line('REQ', 'YEM', 5, 'IRQ', 1, 2, 1, 0, 3, 0)
                + line('LEG', 'SGP', 'KUW', 2, 1, 2, '.004', 0, 0, 0)
                + line('LEG', 'YEM', 'IRQ', 5, 1, 2, '.002', 0, 0, 0)
                + self.frame('PAN', 'MEX', [(2, 'PAN', 'USA', 1, 5, 3, 0, 0)])
                + self.frame('KUW', 'SAU', [(3, 'SGP', 'KUW', 2, 1, 2, 0, 0)], '.004')
                + self.frame('BOL', 'PAR', [(3, 'NIC', 'BOL', 3, 2, 1, 0, 0)])
                + self.frame('NIC', 'PAR', [(4, 'NIC', 'PAR', 3, 2, 1, 0, 0)])
                + line('LEG', 'MEX', 'USA', 1, 5, 3, '.003', 0, 0, 4, period=self.August)
                + line('LEG', 'SGP', 'SAU', 2, 1, 2, '.004', 0, 0, 4, period=self.August)
                + line('LEG', 'YEM', 'IRQ', 5, 1, 0, 0, 0, 0, 5, period=self.August)
                + self.frame('IRQ', '---', [(5, 'IRQ', 'USA', 4, 5, 2, 0, 0)], '.002', period=self.August)
                + line('RCV', 'SAU', '.008', period=self.September))

    def test_unbilled_quantity_and_receivables_move_once(self):
        summary, failures = ts.check([self.write(self.log())])
        self.assertEqual(failures, [])
        self.assertEqual((summary['inherited'], summary['repointed'], summary['extinguished'], summary['written_off']),
                         (1, 2, 1, 1))
        self.assertEqual((summary['closed_terminal'], summary['closed_seller_gone']), (2, 1))
        self.assertEqual((summary['seller_receipts'], summary['pending_receivable'], summary['written_off_receivable']),
                         (D('.008'), D('.003'), D('.002')))

    def test_mutations_fail(self):
        good = self.log()
        for old, new in (('REC;.004;.004', 'REC;.003;.003'),                  # receivable not the one queued
                         ('ROW;4;NIC;PAR', 'ROW;3;NIC;PAR'),                  # repointed to the buyer itself
                         ('BEGIN;PAN;MEX', 'BEGIN;PAN;---'),                  # inherited without a successor
                         ('MEX;USA;1;5;3;.003;0;0;4', 'MEX;USA;1;5;0;0;0;0;4'),  # terminal close without billing
                         ('ROW;2;PAN;USA;1;5;3', 'ROW;1;PAN;USA;1;5;3')):     # unbilled quantity cancelled
            self.assertNotEqual(ts.check([self.write(good.replace(old, new, 1))])[1], [], old)
        again = good + line('LEG', 'MEX', 'USA', 1, 5, 3, '.003', 0, 0, 4, period=self.September)
        self.assertIn('closed', ' '.join(ts.check([self.write(again)])[1]))
        after = good + line('LEG', 'NIC', 'PAR', 3, 2, 1, '.001', 0, 0, 4, period=self.September)
        self.assertIn('closed', ' '.join(ts.check([self.write(after)])[1]))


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

    def test_commitment_contract(self):
        for old, new in (('cwic_trq_avail > cwic_trq_bill', 'currentMoney > cwic_trq_bill'),
                         ('\t\t\tcwic_trade_row_stop = yes\n\t\t}\n\t\telse = {\n\t\t\tset_temp_variable = { cwic_trq_reason = 6 }',
                          '\t\t}\n\t\telse = {\n\t\t\tset_temp_variable = { cwic_trq_reason = 6 }')):
            settle = census.appended(self.worktree[census.TRADE], census.MARKER)[1]
            self.assertIn(old, settle, old)
            self.assertNotEqual(census.check_settlement(settle.replace(old, new, 1)), [], old)
        for old, new in (('\tcwic_trade_held = yes\n\tset_temp_variable = { cwic_tp_free = currentMoney }',
                          '\tset_temp_variable = { cwic_tp_free = currentMoney }'),
                         ('var:cwic_trq_cur_seller = { cwic_trade_item_add_promise = yes }', ''),
                         ('add_to_temp_variable = { cwic_trq_g = 3 }', ''),
                         ('set_temp_variable = { cwic_cg_k = 7 }\n\t\t\tcwic_trade_cg_free = yes',
                          'set_temp_variable = { cg_free = cg_basic_offer_applied }')):
            texts = dict(self.worktree)
            self.assertIn(old, texts[census.TRADE], old)
            texts[census.TRADE] = texts[census.TRADE].replace(old, new, 1)
            self.assertNotEqual(census.check_purchasing(texts), [], old)

    def test_succession_contract(self):
        settle = census.appended(self.worktree[census.TRADE], census.MARKER)[1]
        self.assertEqual(census.check_settlement(settle), [])
        for old, new in (('set_variable = { cwic_trq_due^cwic_trq_i = 0 }\n', ''),        # billed twice
                         ('add_to_array = { cwic_trq_due = cwic_tsc_v_due }', 'add_to_array = { cwic_trq_due = 0 }'),
                         ('set_variable = { cwic_trade_receivable = 0 }\n\tset_variable = { cwic_trade_rcv_raw = 0 }',
                          'set_variable = { cwic_trade_rcv_raw = 0 }')):
            self.assertIn(old, settle, old)
            self.assertNotEqual(census.check_settlement(settle.replace(old, new, 1)), [], old)
        self.assertEqual(census.check_purchasing(self.worktree), [])
        for old in ('\t\t\t\t\tcwic_trade_succession_sweep = yes\n', 'set_variable = { cwic_tsc_heir = ROOT.id }'):
            texts = dict(self.worktree)
            self.assertIn(old, texts[census.ACTIONS], old)
            texts[census.ACTIONS] = texts[census.ACTIONS].replace(old, '', 1)
            self.assertNotEqual(census.check_purchasing(texts), [], old)


if __name__ == '__main__':
    unittest.main()
