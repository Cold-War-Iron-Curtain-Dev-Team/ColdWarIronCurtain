"""Check CWIC_FT1 game.log records. Supply consecutive log segments of one run in order."""
import argparse
from collections import Counter
from decimal import Decimal

RAW = ('oil', 'steel', 'aluminium', 'tungsten', 'chromium', 'rubber', 'coal')
CG = ('cg_basic', 'cg_durable', 'cg_vehicles', 'cg_electronics')
WIDTH = {**dict.fromkeys(RAW, 7), **dict.fromkeys(CG, 11),
         'trade': 10, 'flows': 13, 'reserves': 6, 'capacity': 7, 'close': 7, 'gap': 6}


def records(paths, legacy_coal=False):
    pending = {}
    seen = set()
    for path in paths:
        with open(path, encoding='utf-8-sig', errors='replace') as source:
            for n, line in enumerate(source, 1):
                _, marker, payload = line.partition('CWIC_FT1;')
                if not marker:
                    continue
                tag, year, month, epoch, kind, *values = payload.strip().split(';')
                key = (tag, year, month, epoch)
                rows = pending.setdefault(key, {})
                width = 2 if legacy_coal and kind == 'coal' else WIDTH.get(kind)
                if (key in seen or kind in rows or width != len(values)
                        or not tag or not month or not year.isdigit() or Decimal(epoch) < 1):
                    raise ValueError(f'{path}:{n}: duplicate or malformed {key} {kind}')
                rows[kind] = tuple(Decimal(v.replace(',', '')) for v in values)
                if kind == 'close':
                    status = rows['close'][0]
                    required = set(WIDTH) - (set() if status == 1 else {'gap'})
                    if status not in range(4) or rows.keys() != required:
                        raise ValueError(f'{key}: invalid status or rows {rows.keys() ^ required}')
                    seen.add(key)
                    yield key, pending.pop(key)
    if pending or not seen:
        raise ValueError(f'incomplete or absent observations: {list(pending)[:3]}')


def check(key, rows, previous):
    def equal(label, actual, expected):
        if actual != expected:
            raise ValueError(f'{key} {label}: {actual} != {expected}')

    status, cash, debt, fx, end, owed, reserves = rows['close']
    if status == 1:
        *prior, dc, dd, dx = rows['gap']
        if previous is not None:
            equal('prior close', tuple(prior), previous)
        equal('gap', (dc, dd, dx), tuple(a-b for a, b in zip((cash, debt, fx), prior)))
    raw, cg, bill, cap, charge, relief, sales, goods, total, net = rows['trade']
    for group, cost, income in ((RAW, raw, sales), (CG, cg, goods)):
        for side, (name, actual) in enumerate((('cost', cost), ('income', income))):
            known = sum(rows[k][4 + side] for k in group if len(rows[k]) > 2)
            # Old logs recorded only coal quantities. Never infer its price
            # from the same aggregate we are checking.
            if group == RAW and len(rows['coal']) == 2 and rows['coal'][side]:
                if actual < known:
                    raise ValueError(f'{key}: {name} below known non-coal amount')
            else:
                equal(group[0] + ' group ' + name, actual, known)
    equal('bill', bill, raw + cg)
    equal('charge', charge, min(cap, bill))
    equal('relief', relief, bill - charge)
    equal('seller', total, sales + goods)
    equal('net', net, total - charge)
    (gross, expense, reparations, subsidy, op, principal, interest, service,
     draw, booked, tranche, discarded, inherited) = rows['flows']
    request, peg, unfunded, cash_error, debt_error, fx_error = rows['reserves']
    equal('operating', op, gross - expense + reparations + subsidy)
    equal('service', service, principal + interest)
    equal('cash borrowed versus principal issued', draw, booked)
    equal('unfunded', unfunded, request - peg)
    equal('cash residual', cash_error, end - cash - op + service - draw - tranche)
    equal('debt residual', debt_error, owed - debt + principal - booked + discarded - inherited)
    equal('FX residual', fx_error, reserves - fx + peg)
    return cash_error, debt_error, fx_error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('logs', nargs='+')
    parser.add_argument('--strict', action='store_true',
                        help='Fail on any unexplained in-pulse cash, debt or FX change. '
                             'Between-month changes are validated separately.')
    parser.add_argument('--check-quotes', action='store_true',
                        help='Require complete prices and identical world quotes within each month.')
    parser.add_argument('--legacy-coal', action='store_true',
                        help='Read older two-field coal records. Only lower bounds can be '
                             'checked for the affected import and export totals.')
    args = parser.parse_args()
    if args.legacy_coal and args.check_quotes:
        parser.error('legacy coal records do not include world quotes')
    quotes = {}
    previous = {}
    counts = Counter()
    for key, rows in records(args.logs, args.legacy_coal):
        owner = key[0], key[3]
        errors = check(key, rows, previous.get(owner))
        previous[owner] = rows['close'][4:]
        counts['closes'] += 1
        counts['continuous'] += int(rows['close'][0] == 1)
        counts['cached'] += int(rows['capacity'][-1] == 1)
        counts['incomplete_quotes'] += sum(len(rows[k]) < 7 or rows[k][6] != 3 for k in RAW + CG)
        if args.legacy_coal:
            counts['legacy_coal_partial_totals'] += sum(bool(v) for v in rows['coal'])
        if args.check_quotes:
            _, year, month, _ = key
            for good in RAW + CG:
                price, sold = rows[good][2:4]
                if rows[good][6] != 3:
                    raise ValueError(f'{key}: missing price or sold ratio for {good}')
                expected = quotes.setdefault((year, month, good), (price, sold))
                if (price, sold) != expected:
                    raise ValueError(f'{key}: {good} quote {(price, sold)} differs from {expected}')
        if any(errors):
            print(*key, 'residuals D/debt/X:', *errors)
            counts['with_residuals'] += 1
    print(dict(counts))
    if args.strict and counts['with_residuals']:
        parser.error('unreconciled monthly accounts')


if __name__ == '__main__':
    main()
