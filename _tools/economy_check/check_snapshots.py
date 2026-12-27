"""Reconcile CWIC_FT1 game.log segments in order, one campaign branch per invocation."""
import argparse
from collections import Counter
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_DOWN, localcontext
import json
import re
import sys

RAW = ('oil', 'steel', 'aluminium', 'tungsten', 'chromium', 'rubber')
CG = ('cg_basic', 'cg_durable', 'cg_vehicles', 'cg_electronics')
ITEM = 'imports offers price ratio buyer seller mask'
FIELDS = {
    **dict.fromkeys(RAW, ITEM),
    **dict.fromkeys(CG, ITEM + ' coverage_now coverage produced demand'),
    'coal': 'imports offers',
    'trade': 'raw cg bill cap charged relief raw_sales cg_sales sales net',
    'settle': 'cost income open',
    'flows': 'gross expense reparations subsidy operating principal interest service draw booked tranche discarded inherited',
    'reserves': 'requested funded unfunded cash_error debt_error fx_error',
    'capacity': 'held export buffer cg_add civ_use share cached',
    'gap': 'cash debt fx delta_cash delta_debt delta_fx',
    'close': 'status open_cash open_debt open_fx cash debt fx',
}
COLUMNS = {k: v.split() for k, v in FIELDS.items()}
STATUS = ('first', 'continuous', 'missed', 'rebased')
STOCKS = ('cash', 'debt', 'fx')
MONTHS = 'January February March April May June July August September October November December'.split()
NUMBER = re.compile(r'-?(?:\.[0-9]{1,5}|(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]{1,5})?)')
PERIOD = r'[1-9][0-9]{3}-(?:0[1-9]|1[012])'
TAG = r'[A-Z0-9]{3}'


@dataclass
class Observation:
    tag: str
    period: str
    epoch: int
    rows: dict = field(default_factory=dict)
    sources: dict = field(default_factory=dict)

    @property
    def month_index(self):
        return int(self.period[:4]) * 12 + int(self.period[-2:])


class InputError(ValueError):
    def __init__(self, kind, message):
        self.kind = kind
        super().__init__(message)


def number(text):
    if len(text) > 32 or not NUMBER.fullmatch(text):
        raise ValueError(f'invalid fixed point value {text!r}')
    return Decimal(text.replace(',', ''))


def parse_row(payload, months):
    tag, year, month, epoch, kind, *values = payload.split(';')
    if not re.fullmatch(TAG, tag) or not re.fullmatch('[1-9][0-9]{3}', year):
        raise ValueError('invalid country or year')
    if month in months:
        m = months.index(month) + 1
    elif re.fullmatch('0?[1-9]|1[012]', month):
        m = int(month)
    else:
        raise ValueError(f'unknown month {month!r}; specify --months')
    generation = number(epoch)
    if generation < 1 or generation != int(generation):
        raise ValueError('invalid epoch')
    if kind not in COLUMNS or len(values) != len(COLUMNS[kind]):
        raise ValueError(f'unknown row or wrong width: {kind}')
    row = dict(zip(COLUMNS[kind], map(number, values)))
    for name, limit in (('mask', 4), ('status', 4), ('cached', 2)):
        if name in row and row[name] not in range(limit):
            raise ValueError(f'invalid {name}: {row[name]}')
    for name in ('imports', 'offers', 'cap', 'requested', 'funded', 'unfunded',
                 'discarded', 'inherited', 'draw', 'booked', 'tranche', 'cost', 'income', 'open'):
        if name in row and row[name] < 0:
            raise ValueError(f'negative {name}')
    if 'mask' in row:
        if row['price'] < 0 or not 0 <= row['ratio'] <= 1:
            raise ValueError('invalid price or sold ratio')
        for bit, name in ((1, 'price'), (2, 'ratio')):
            if not int(row['mask']) & bit and row[name]:
                raise ValueError(f'absent {name} has nonzero value')
    if kind == 'close' and ((row['status'] == 0 and generation != 1) or
                            (row['status'] == 3 and generation == 1)):
        raise ValueError('status incompatible with epoch')
    return (tag, f'{year}-{m:02}', int(generation)), kind, row


def records(paths, months=MONTHS):
    latest = ''
    completed = set()
    for path in paths:
        pending = None
        found = False
        with open(path, encoding='utf-8-sig', errors='replace') as source:
            for n, line in enumerate(source, 1):
                if 'CWIC_FT1;' not in line and not line.rstrip().endswith('CWIC_FT1'):
                    continue
                where = f'{path}:{n}'
                if not line.endswith('\n'):
                    raise InputError('partial', f'{where} unterminated record: {line[:100]}')
                payload = line.partition('CWIC_FT1;')[2].rstrip('\r\n')
                try:
                    key, kind, row = parse_row(payload, months)
                except ValueError as exc:
                    raise InputError('malformed', f'{where} {payload[:80]}: {exc}') from exc
                tag, period, epoch = key
                if pending is None:
                    if period < latest:
                        raise InputError('chronology', f'{where} {key} before {latest}')
                    if period != latest:
                        latest = period
                        completed.clear()
                    if tag in completed:
                        raise InputError('duplicate', f'{where} repeated country period {key}')
                    pending = Observation(*key)
                elif key != (pending.tag, pending.period, pending.epoch):
                    raise InputError('partial', f'{where} {key} interrupts {pending.tag} {pending.period} epoch {pending.epoch}')
                if kind in pending.rows:
                    raise InputError('duplicate', f'{where} {key} duplicate {kind}')
                pending.rows[kind] = row
                pending.sources[kind] = where
                if kind == 'close':
                    required = COLUMNS.keys() - (set() if row['status'] == 1 else {'gap'})
                    if pending.rows.keys() != required:
                        raise InputError('partial', f'{where} {key} missing {sorted(required-pending.rows.keys())}, unexpected {sorted(pending.rows.keys()-required)}')
                    completed.add(tag)
                    found = True
                    yield pending
                    pending = None
        if pending:
            raise InputError('partial', f'{path}:{n} incomplete {pending.tag} {pending.period} epoch {pending.epoch}')
        if not found:
            raise InputError('absent', f'{path}: no CWIC_FT1 closes')


def truncate(value):
    return value.quantize(Decimal('.00001'), rounding=ROUND_DOWN)


def valuation(quantity, price):
    return truncate(truncate(quantity * price) / 1000)


def trade_checks(rows, equal, monthly_gdp):
    missing = {}
    trade = rows['trade']
    for group, name in ((RAW, 'raw'), (CG, 'cg')):
        for item in group:
            q = rows[item]
            mask = int(q['mask'])
            if mask != 3:
                missing[item] = [k for bit, k in ((1, 'price'), (2, 'ratio')) if not mask & bit]
            equal(item, 'buyer', valuation(q['imports'], q['price']))
            sold = truncate(q['offers'] * q['ratio'])
            equal(item, 'seller', valuation(sold, q['price']))
        equal('trade', name, sum(rows[k]['buyer'] for k in group))
        equal('trade', name + '_sales', sum(rows[k]['seller'] for k in group))
    if monthly_gdp is not None:
        equal('trade', 'cap', truncate(monthly_gdp * Decimal('.3')))
    equal('trade', 'bill', trade['raw'] + trade['cg'])
    equal('trade', 'charged', min(trade['cap'], trade['bill']))
    equal('trade', 'relief', trade['bill'] - trade['charged'])
    equal('trade', 'sales', trade['raw_sales'] + trade['cg_sales'])
    equal('trade', 'net', trade['sales'] - trade['charged'])
    return missing


def finance_checks(rows, equal):
    c, f, x = rows['close'], rows['flows'], rows['reserves']
    equal('flows', 'operating', f['gross'] - f['expense'] + f['reparations'] + f['subsidy'])
    equal('flows', 'service', f['principal'] + f['interest'])
    equal('flows', 'booked', f['draw'])
    equal('reserves', 'funded', max(min(c['open_fx'], x['requested']), 0))
    equal('reserves', 'unfunded', x['requested'] - x['funded'])
    expected = {
        'cash': c['open_cash'] + f['operating'] - f['service'] + f['draw'] + f['tranche'],
        'debt': c['open_debt'] - f['principal'] + f['booked'] - f['discarded'] + f['inherited'],
        'fx': c['open_fx'] - x['funded'],
    }
    residuals = {}
    for stock, balance in expected.items():
        residuals[stock] = c[stock] - balance
        equal('reserves', stock + '_error', residuals[stock])
    return residuals


def check(obs, prior=None, monthly_gdp=None):
    rows = obs.rows
    close = rows['close']
    failures = []

    def equal(kind, name, expected):
        actual = rows[kind][name]
        if actual != expected:
            failures.append(dict(source=obs.sources[kind], identity=f'{kind}.{name}',
                                 expected=expected, observed=actual))

    status = STATUS[int(close['status'])]
    skipped = None
    if prior:
        skipped = obs.month_index - prior.month_index - 1
        if obs.epoch < prior.epoch:
            raise InputError('chronology', f"{obs.sources['close']} {obs.tag} {obs.period}: epoch regressed {prior.epoch} to {obs.epoch}")
        if not skipped:
            equal('close', 'status', 3 if obs.epoch != prior.epoch else 1)
        elif status == 'first' or (status == 'rebased' and obs.epoch == prior.epoch):
            raise InputError('chronology', f"{obs.sources['close']} {obs.tag} {obs.period}: repeated {status} epoch {obs.epoch}")
    if status == 'continuous':
        for stock in STOCKS:
            if prior and not skipped and prior.epoch == obs.epoch:
                equal('gap', stock, prior.rows['close'][stock])
            equal('gap', 'delta_' + stock, close['open_' + stock] - rows['gap'][stock])
    verified = bool(prior and not skipped and prior.epoch == obs.epoch
                    and status == 'continuous' and not failures)
    missing = trade_checks(rows, equal, monthly_gdp)
    residuals = finance_checks(rows, equal)
    if not prior:
        link = 'unseen_prior' if status == 'continuous' else status
    elif skipped:
        link = 'missing_periods'
    elif verified:
        link = 'verified'
    else:
        link = 'rebased' if status == 'rebased' and obs.epoch > prior.epoch else 'inconsistent'
    return dict(country=obs.tag, period=obs.period, epoch=obs.epoch, status=status,
                source=obs.sources['close'], missing_periods=skipped,
                link=link, previous_verified=verified,
                cached=bool(rows['capacity']['cached']), unavailable=missing,
                monthly_gdp=monthly_gdp, observed=rows, residuals=residuals, failures=failures)


def reconcile(args):
    counts = Counter(closes=0, continuous=0, full=0, cached=0, incomplete_quotes=0,
                     missing_periods=0, failed_identities=0, with_residuals=0)
    report = dict(run=args.run, bookmark=args.bookmark, counts=counts, observations=[])
    previous = {}
    failed = False
    try:
        for obs in records(args.logs, args.months):
            selected = (not args.country or obs.tag == args.country) and (not args.period or obs.period == args.period)
            result = check(obs, previous.get(obs.tag), args.monthly_gdp if selected else None)
            previous[obs.tag] = obs
            residual = any(result['residuals'].values())
            if result['failures'] or residual:
                failed = True
                if not selected:
                    counts['other_failed_closes'] += 1
            if not selected:
                continue
            counts['closes'] += 1
            counts[result['status']] += 1
            if result['link'] in ('unseen_prior', 'verified'):
                counts[result['link']] += 1
            counts['cached' if result['cached'] else 'full'] += 1
            counts['missing_periods'] += result['missing_periods'] or 0
            counts['incomplete_quotes'] += len(result['unavailable'])
            counts['failed_identities'] += len(result['failures'])
            counts['with_residuals'] += int(residual)
            for stock, value in result['residuals'].items():
                if value:
                    counts[stock + '_residuals'] += 1
            if (args.json or args.country or args.period or residual or result['failures']
                    or result['missing_periods'] or result['status'] in ('rebased', 'missed')):
                report['observations'].append(result)
        if not counts['closes']:
            raise InputError('absent', 'no matching observations')
    except (InputError, OSError) as exc:
        report['error'] = dict(kind=getattr(exc, 'kind', 'io'), message=str(exc))
        return report, 2
    return report, int(failed)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('logs', nargs='+')
    parser.add_argument('--run', help='unique campaign/branch label; required for multiple segments')
    parser.add_argument('--bookmark', choices=('1949', '1980'), help='declared start, not inferred from date')
    parser.add_argument('--country')
    parser.add_argument('--period', help='YYYY-MM')
    parser.add_argument('--monthly-gdp', type=number, help='independent monthly cap base for one country and period')
    parser.add_argument('--months', type=lambda s: s.split(','), default=MONTHS, help='12 comma-separated GetMonth labels from January')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    if not args.run:
        if len(args.logs) > 1:
            parser.error('declare one branch with --run for ordered reload segments')
        args.run = args.logs[0]
    if len(args.months) != 12 or len(set(args.months)) != 12 or any(not m.strip() or m.isdigit() for m in args.months):
        parser.error('expected 12 distinct month names')
    if args.country is not None and not re.fullmatch(TAG, args.country):
        parser.error('invalid country')
    if args.period is not None and not re.fullmatch(PERIOD, args.period):
        parser.error('invalid period')
    if args.monthly_gdp is not None and not (args.country and args.period and args.monthly_gdp >= 0):
        parser.error('nonnegative --monthly-gdp requires --country and --period')
    with localcontext() as ctx:
        ctx.prec = 80
        report, code = reconcile(args)
    if args.json:
        print(json.dumps(report, default=str, sort_keys=True, allow_nan=False))
    else:
        print(args.run, args.bookmark or 'unknown bookmark', dict(report['counts']))
        for result in report['observations']:
            rows = result['observed']
            print(result['source'], result['country'], result['period'], result['epoch'], result['status'],
                  result['link'], 'skipped:', result['missing_periods'], 'missing quotes:', result['unavailable'],
                  'bill/relief/sales D:', *(rows['trade'][k] for k in ('bill', 'relief', 'sales')),
                  'draw/booked/IMF D:', *(rows['flows'][k] for k in ('draw', 'booked', 'tranche')),
                  'funded/unfunded X:', rows['reserves']['funded'], rows['reserves']['unfunded'],
                  'residuals D/debt/X:', *result['residuals'].values())
            for error in result['failures']:
                print(error['source'], error['identity'], 'expected', error['expected'], 'observed', error['observed'])
        if 'error' in report:
            print(report['error']['kind'], report['error']['message'], file=sys.stderr)
    return code


if __name__ == '__main__':
    sys.exit(main())
