"""Synthetic FT1 rows, with Phase 1 USA financial observations and independent prices."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal as D
from pathlib import Path

import check_snapshots as ft


JUNE = '0;433;6,539;1,046;439.72885;6525.92167;1046'
JULY = '1;439.72885;6525.92167;1046;447.7601;6512.84334;1046'
PRIOR = '439.72885;6525.92167;1046;0;0;0'


def log(month='June', tag='USA', year=1949, epoch=1, **changes):
    rows = {
        'oil': '8;8;100;.5;.8;.4;3', 'steel': '1;10;1;0;.001;0;1',
        'aluminium': '2;4;0;.5;0;0;2', 'tungsten': '4;2;0;0;0;0;0',
        'chromium': '0;10;10;0;0;0;3', 'rubber': '2;2;.5;1;.001;.001;3',
        'cg_basic': '5;10;.09;.5;.00045;.00045;3;1;1;20;10',
        'cg_durable': '2;4;.24;.5;.00048;.00048;3;1;1;10;5',
        'cg_vehicles': '2;4;.8;.5;.0016;.0016;3;1;1;10;5',
        'cg_electronics': '2;4;.75;.5;.0015;.0015;3;1;1;10;5',
        'coal': '0;0;.6;0;0;0;3', 'trade': '.802;.00403;.80603;.6;.6;.20603;.401;.00403;.40503;-.19497',
        'flows': '109.12398;83.15237;0;0;25.97161;13.07833;6.16443;19.24276;0;0;0;0;0',
        'settle': '0;0;0', 'reserves': '0;0;0;0;0;0', 'capacity': '1;0;1;0;0;.8;0', 'gap': None, 'close': JUNE,
    }
    rows.update(changes)
    return ''.join(f'[game] CWIC_FT1;{tag};{year};{month};{epoch};{kind};{row}\n'
                   for kind, row in rows.items() if row is not None)


def continuation(month='July', **kwargs):
    return log(month, gap=PRIOR, close=JULY,
               flows='110.52156;83.2591;0;0;27.26246;13.07833;6.15288;19.23121;0;0;0;0;0', **kwargs)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def invoke(self, segments, *options):
        paths = []
        for i, data in enumerate(segments):
            path = self.folder / f'{i}.log'
            path.write_text(data, encoding='utf-8-sig')
            paths.append(str(path))
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(io.StringIO()):
            code = ft.main([*paths, *options])
        return code, output.getvalue()

    def report(self, *segments, code=0, options=()):
        actual, output = self.invoke(segments, '--json', '--run', 'branch-a', *options)
        self.assertEqual(actual, code, output[:600])
        return json.loads(output)

    def test_legacy_cli_and_stable_filtered_reload(self):
        start = 'startup: seed only\n' + log() + log(tag='ENG')
        self.assertEqual(self.invoke([start])[0], 0)
        args = ([start, continuation()], '--run', 'a', '--bookmark', '1949', '--period', '1949-07', '--country', 'USA', '--json')
        run = self.invoke(*args)
        self.assertEqual(run, self.invoke(*args))
        self.assertEqual(run[0], 0)
        report = json.loads(run[1])
        self.assertEqual(report['counts']['closes'], 1)
        self.assertTrue(report['observations'][0]['previous_verified'])
        self.assertEqual(report['observations'][0]['observed']['close']['cash'], '447.7601')
        self.assertEqual(self.report(start)['counts']['full'], 2)
        with self.assertRaises(SystemExit):
            self.invoke([start, continuation()])

    def test_1980_cached_pass(self):
        data = log('February', year=1980, capacity='0;0;0;0;0;.9;1',
                   close='0;1508;7513.25645;3172;1584.73253;7481.95122;3172',
                   flows='374.74867;258.95463;0;0;115.79404;31.30523;7.75628;39.06151;0;0;0;0;0')
        report = self.report(data, options=['--bookmark', '1980'])
        self.assertEqual(report['counts']['cached'], 1)
        self.assertEqual(report['observations'][0]['period'], '1980-02')

    def test_malformed_inputs(self):
        for data in (log(tag='US'), log(year='bad'), log(month='Juin'), log(month=13),
                     log(epoch=0), log(epoch='1.5'), log(epoch=2), log(close='3'+JUNE[1:]),
                     log(close='4'+JUNE[1:]), log(capacity='1;1;1;1;1;1;2'), log(unknown='1'),
                     log(coal='1'), log(coal='1;2;3'), log(coal='-1;2;3;0;0;0;3'), log(oil='1;2;3;0;0;0;4'),
                     log(oil='1;2;3;0;0;0;1.5'), log(oil='1;2;3;.1;0;0;1'), log(oil='1;2;3;0;0;0;2'),
                     log(oil='1;2;3;1.1;0;0;3'), log(oil='1;2;-3;1;0;0;3'), 'CWIC_FT1;USA;1949;\n',
                     *(log(coal=f'{v};1;0;0;0;0;3') for v in ('', 'NaN', 'Infinity', '1e9', '1,23', '1.000001'))):
            with self.subTest(data=data[:70]):
                error = self.report(data, code=2)['error']
                self.assertEqual(error['kind'], 'malformed')
                self.assertIn('.log:', error['message'])

    def test_missing_partial_and_duplicate(self):
        for data in ('startup only', 'debug skip', 'disabled'):
            self.assertEqual(self.report(data, code=2)['error']['kind'], 'absent')
        for data in (log()[:-2], log(close=None), log(gap=PRIOR), log(close=JULY), log().replace('USA', 'ENG', 1),
                     *(log(**{item: None}) for item in ft.RAW + ft.CG)):
            self.assertEqual(self.report(data, code=2)['error']['kind'], 'partial')
        for data in (log()+log(), log().splitlines(True)[0]+log(), log()+log('06')):
            self.assertEqual(self.report(data, code=2)['error']['kind'], 'duplicate')
        self.assertEqual(self.report(log(), continuation(), continuation(), code=2)['error']['kind'], 'duplicate')
        self.assertEqual(self.report(log(), code=2, options=['--country', 'BUL'])['error']['kind'], 'absent')

    def test_calendar_and_localisation(self):
        dec, jan = log('December'), continuation('January', year=1950)
        self.assertTrue(self.report(dec, jan)['observations'][1]['previous_verified'])
        self.assertEqual(self.report(jan, dec, code=2)['error']['kind'], 'chronology')
        names = 'Janvier,Février,Mars,Avril,Mai,Juin,Juillet,Août,Septembre,Octobre,Novembre,Décembre'
        self.assertEqual(self.report(log('Juin'), options=['--months', names])['observations'][0]['period'], '1949-06')

    def test_unseen_predecessor_missed_collection_and_rebase(self):
        self.assertFalse(self.report(continuation())['observations'][0]['previous_verified'])
        for data in (log('August', close='2'+JUNE[1:]), continuation('August')):
            result = self.report(log(), data)['observations'][1]
            self.assertEqual(result['missing_periods'], 1)
            self.assertFalse(result['previous_verified'])
        rebase = log('July', epoch=2, close='3'+JUNE[1:])
        self.assertEqual(self.report(log(), rebase)['counts']['rebased'], 1)
        self.assertEqual(self.report(rebase, continuation('August'), code=2)['error']['kind'], 'chronology')
        for bad in (continuation(epoch=2), log('July'), log('July', close='2'+JUNE[1:])):
            self.assertEqual(self.report(log(), bad, code=1)['observations'][1]['failures'][0]['identity'], 'close.status')

    def test_off_pulse_and_divergent_branch(self):
        moved = continuation().replace('1;439.72885;', '1;440.72885;').replace('447.7601;', '448.7601;').replace(PRIOR, '439.72885;6525.92167;1046;1;0;0')
        self.assertEqual(self.report(log(), moved)['observations'][1]['observed']['gap']['delta_cash'], '1')
        wrong = continuation().replace(PRIOR, '440.72885;6525.92167;1046;-1;0;0')
        error = self.report(log(), wrong, code=1)['observations'][1]['failures'][0]
        self.assertEqual((error['identity'], error['expected'], error['observed']), ('gap.cash', '439.72885', '440.72885'))
        wrong_delta = continuation().replace(PRIOR, '439.72885;6525.92167;1046;1;0;0')
        failure = self.report(log(), wrong_delta, code=1)['observations'][1]['failures'][0]
        self.assertEqual(failure['identity'], 'gap.delta_cash')

    def test_known_adjustments_and_peg_floor(self):
        data = log(flows='10;8;-1;2;3;1;.5;1.5;9.48665;9.48665;4;.00068;.86628',
                   reserves='.760;.001;.759;0;0;0', close='0;-10;2;.001;4.98665;11.35225;0')
        self.assertEqual(self.report(data)['counts']['with_residuals'], 0)
        bad = data.replace('.760;.001;.759', '.760;0;.760')
        self.assertEqual(self.report(bad, code=1)['observations'][0]['failures'][0]['identity'], 'reserves.funded')

    def test_omitted_segment_and_unselected_errors_are_not_hidden(self):
        data = log() + log(tag='ENG', reserves='0;0;0;0;1;0')
        report = self.report(data, options=['--country', 'USA'], code=1)
        self.assertEqual(report['counts']['other_failed_closes'], 1)
        self.assertEqual(self.report(log(), 'no records', continuation(), code=2)['error']['kind'], 'absent')

    def test_zero_fx_and_transfer_discard_cancel_without_cash(self):
        data = log(tag='VIE', flows='0;0;0;0;0;0;0;0;0;0;0;.00068;.00068',
                   reserves='.760;0;.760;0;0;0', close='0;5;0;0;5;0;0')
        self.assertEqual(self.report(data)['counts']['with_residuals'], 0)

    def test_residual_not_malformed_or_false_control(self):
        data = log(close='0;433;6539;1046;439.72886;6525.92165;1049', reserves='0;0;0;.00001;-.00002;3')
        result = self.report(data, code=1)['observations'][0]
        self.assertEqual(result['failures'], [])
        self.assertEqual(result['residuals'], {'cash': '0.00001', 'debt': '-0.00002', 'fx': '3'})
        bad = self.report(log(reserves='0;0;0;1;0;0'), code=1)
        self.assertEqual(bad['counts']['with_residuals'], 0)
        self.assertEqual(bad['observations'][0]['failures'][0]['identity'], 'reserves.cash_error')

    def test_individual_prices_and_aggregates(self):
        options = ['--country', 'USA', '--period', '1949-06', '--monthly-gdp', '2']
        result = self.report(log(), options=options)['observations'][0]
        self.assertEqual(result['unavailable'], {'steel': ['ratio'], 'aluminium': ['price'], 'tungsten': ['price', 'ratio']})
        self.assertEqual(self.report(log(), options=options[:-1]+['3'], code=1)['observations'][0]['failures'][0]['identity'], 'trade.cap')
        for kind, indexes in [(k, (4, 5)) for k in ft.RAW + ft.CG] + [('trade', range(10)), ('flows', range(13)), ('reserves', range(6))]:
            for i in indexes:
                with self.subTest(kind=kind, index=i):
                    line = next(l for l in log().splitlines() if f';{kind};' in l)
                    values = line.split(';')[6:]
                    values[i] = str(D(values[i]) + D('.00001'))
                    result = self.report(log(**{kind: ';'.join(values)}), options=options, code=1)
                    self.assertGreater(result['counts']['failed_identities'], 0)

    def test_intermediate_truncation_changes_seller_value(self):
        data = log(oil='0;1.5;1000.02;.33333;0;.49999;3',
                   trade='.002;.00403;.00603;.6;.00603;0;.50099;.00403;.50502;.49899')
        self.assertEqual(self.report(data)['counts']['failed_identities'], 0)
        self.assertEqual(ft.truncate(D('1.5') * D('.33333') * D('1000.02') / 1000), D('.50000'))
        self.assertEqual(ft.truncate(D('-.123459')), D('-.12345'))


if __name__ == '__main__':
    unittest.main()
