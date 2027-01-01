"""Phase 2 calibration report from `sandbox.sh calibration` logs (build DIR --calibration YEARS).

    python calibration_report.py LOG [LOG ...]

Logs of the same bookmark are repetitions; the report gives each measure per run and, for several runs, their mean and
range. Measures, all monthly: demand, free supply, deliveries and shortfall by good and priority class; shortage streaks
by class and country; CG coverage and crisis; world prices against their bounds and sellers left with no free surplus;
cash, debt, reserves, refusals and countries below 0 X; GDP, factories and population of the spec cases against
1950-1980 history; ms per day and the monthly close. Accounts are reconciled separately with `trade_settlement.py check`.
"""
import argparse
import collections
import re
import statistics
import sys
from pathlib import Path

from trade_runtime import CAL_CASES, CAL_CG, CAL_LOG, CAL_RAW, CATEGORIES

ITEMS = ('oil', 'aluminium', 'rubber', 'tungsten', 'steel', 'chromium', 'cg_basic', 'cg_durable', 'cg_vehicles', 'cg_electronics',
         'arms', 'coal')
CLASSES = {1: 'subject', 2: 'targeted', 3: 'ordinary'}
# Annual growth 1950-1980, Maddison Project 2023 (economy_industrial_capacity_spec.md section 9) where it gives one.
HISTORY = {'USA': 3.61, 'RAJ': 3.74, 'KUW': 5.13, 'SGP': 7.66}
STAMP = re.compile(r'^\[(\d\d):(\d\d):(\d\d)\]\[(\d+)\.(\d+)\.(\d+)\.(\d+)\]: (.*)$')


def rows(path):
    """(seconds, date, body) for every line, with wall seconds made monotonic across midnight."""
    last, offset = 0, 0
    with open(path, encoding='utf-8-sig', errors='replace') as source:
        for line in source:
            m = STAMP.match(line.rstrip('\r\n'))
            if not m:
                continue
            seconds = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + offset
            if seconds < last:
                offset += 86400
                seconds += 86400
            last = seconds
            yield seconds, (int(m[4]), int(m[5]), int(m[6])), m[8]


def run(path):
    """Every monthly measure of one run."""
    cal = collections.defaultdict(dict)           # (year, month) -> tag -> {field: value}
    prices, pops, ticks = [], collections.defaultdict(list), {}
    req, alloc = {}, collections.defaultdict(list)  # rid -> (buyer, item, src); rid -> [(month, asked, got, class)]
    rej, exhausted = collections.Counter(), collections.defaultdict(set)
    for seconds, date, body in rows(path):
        if body.startswith('TRR;tick;'):
            ticks[int(body.split(';')[2])] = (seconds, date)
        elif body.startswith('TRR;cal;'):
            v = body.split(';')[2:]
            cal[int(v[1]), v[2]][v[3]] = dict(zip(CAL_LOG, map(float, v[4:])))
        elif body.startswith('TRR;price;'):
            prices.append(list(map(float, body.split(';')[5:])))
        elif body.startswith('TRR;pop;'):
            v = body.split(';')
            pops[v[3]].append(float(v[4]))
        elif body.startswith('CWIC_TR1;REQ;'):
            v = body.split(';')[2:]
            req[int(v[3])] = (v[2], int(v[5]), int(v[9]))
        elif body.startswith('CWIC_M1;ALLOC;'):
            v = body.split(';')[2:]
            rid, asked, got, group = int(v[3]), float(v[4]), float(v[5]), int(v[9])
            if asked > 0 and group > 0:
                alloc[rid].append(((int(v[0]), v[1]), asked, got, (group - 1) % 3 + 1))
                if got < asked - 1e-6 and rid in req:
                    exhausted[int(v[0]), v[1], req[rid][1]].add(v[8])
        elif body.startswith('CWIC_M1;REJ;'):
            v = body.split(';')[2:]
            rej[int(v[8])] += 1
    months = sorted(cal, key=lambda k: (k[0], MONTHS.index(k[1])))
    return dict(exhausted=exhausted, cal=cal, months=months, prices=prices, pops=pops, ticks=ticks, req=req, alloc=alloc, rej=rej)


MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
          'December')


def supply(r):
    """Per item and class: asked, delivered and short per month, and the share of rows that got nothing."""
    n = max(len(r['months']), 1)
    out = collections.defaultdict(lambda: collections.Counter())
    for rid, legs in r['alloc'].items():
        if rid not in r['req']:
            continue
        item = ITEMS[r['req'][rid][1] - 1]
        for _, asked, got, cls in legs:
            for key in (item, f'{item}/{CLASSES[cls]}'):
                out[key]['asked'] += asked
                out[key]['got'] += got
                out[key]['zero'] += asked if got == 0 else 0
    return {k: {'asked': c['asked'] / n, 'delivered': c['got'] / n, 'short %': 100 * (1 - c['got'] / c['asked']),
                'on rows given 0 %': 100 * c['zero'] / c['asked']} for k, c in sorted(out.items()) if c['asked']}


def streaks(r):
    """Longest run of short months per (buyer, item), by class, and the buyers with the longest."""
    best, worst = collections.defaultdict(list), []
    by_key = collections.defaultdict(dict)
    for rid, legs in r['alloc'].items():
        if rid not in r['req']:
            continue
        buyer, item, _ = r['req'][rid]
        for month, asked, got, cls in legs:
            short = got < asked - 1e-6
            key = (buyer, item, cls)
            by_key[key][month] = by_key[key].get(month, False) or short
    order = {m: i for i, m in enumerate(r['months'])}
    for (buyer, item, cls), months in by_key.items():
        run_, top, previous = 0, 0, None
        for month in sorted(months, key=lambda m: order.get(m, 0)):
            i = order.get(month, 0)
            run_ = run_ + 1 if months[month] and previous is not None and i == previous + 1 and run_ else int(months[month])
            previous, top = i, max(top, run_)
        best[CLASSES[cls]].append(top)
        worst.append((top, buyer, ITEMS[item - 1], CLASSES[cls]))
    summary = {cls: {'pairs': len(v), 'never short %': 100 * sum(1 for x in v if x == 0) / len(v),
                     '3+ months %': 100 * sum(1 for x in v if x >= 3) / len(v), 'longest': max(v)}
               for cls, v in sorted(best.items())}
    return summary, sorted(worst, reverse=True)[:8]


def goods(r):
    """World CG coverage per category and countries in crisis 2+, mean over months, plus each year's last month."""
    out = {}
    for name, var in CATEGORIES.items():
        cover = []
        for month in r['months']:
            rows_ = r['cal'][month].values()
            demand = sum(c[f'{var}_demand'] for c in rows_)
            made = sum(min(c[f'{var}_produced_this_month'], c[f'{var}_demand']) for c in rows_)
            cover.append(100 * made / demand if demand else 100)
        out[f'{name} coverage %'] = statistics.mean(cover)
    out['crisis 2+'] = statistics.mean(sum(1 for c in r['cal'][m].values() if c['cg_crisis_severity'] >= 2)
                                       for m in r['months'])
    return out


def price_table(r):
    """Per good: first and last price, the range seen and months at a bound."""
    out = {}
    if not r['prices']:
        return out
    for i, name in enumerate(CAL_RAW):
        series = [p[3 * i] for p in r['prices']]
        low, high = r['prices'][0][3 * i + 1], r['prices'][0][3 * i + 2]
        out[name] = {'first': series[0], 'last': series[-1], 'min seen': min(series), 'max seen': max(series),
                     'months at floor': sum(1 for x in series if x <= low + 1e-3),
                     'months at ceiling': sum(1 for x in series if x >= high - 1e-3)}
    base = 3 * len(CAL_RAW)
    for i, name in enumerate(CAL_CG):
        series = [p[base + 2 * i] for p in r['prices']]
        out[name] = {'first': series[0], 'last': series[-1], 'min seen': min(series), 'max seen': max(series),
                     'start price': r['prices'][0][base + 2 * i + 1]}
    return out


def sellers_out(r):
    """Per item: sellers a month that could not fill every row allocated to them (their free surplus ran out)."""
    n = max(len(r['months']), 1)
    return {item: sum(len(v) for (y, m, k), v in r['exhausted'].items() if k == i + 1) / n
            for i, item in enumerate(ITEMS)}


def money(r):
    """Cash, debt, reserves and refusals, worldwide."""
    first, last = r['cal'][r['months'][0]], r['cal'][r['months'][-1]]
    below = [sum(1 for c in r['cal'][m].values() if c['CWIC_fx_reserves'] < 0) for m in r['months']]
    ratio = lambda rows_: statistics.median(c['currentDebt'] / c['grossdomesticproduct']
                                            for c in rows_.values() if c['grossdomesticproduct'] > 0)
    return {'countries': f'{len(first)} -> {len(last)}',
            'cash total': f'{sum(c["currentMoney"] for c in first.values()):.0f} -> {sum(c["currentMoney"] for c in last.values()):.0f}',
            'reserves total': f'{sum(c["CWIC_fx_reserves"] for c in first.values()):.0f} -> {sum(c["CWIC_fx_reserves"] for c in last.values()):.0f}',
            'median debt/GDP': f'{ratio(first):.3f} -> {ratio(last):.3f}',
            'countries below 0 X, mean / max': f'{statistics.mean(below):.1f} / {max(below)}',
            'refusals by source': ', '.join(f'{k}: {v}' for k, v in sorted(r['rej'].items())) or 'none'}


def growth(r):
    """Spec cases: annual GDP, factory and population growth over the run, with history where known."""
    first, last = r['cal'][r['months'][0]], r['cal'][r['months'][-1]]
    years = (len(r['months']) - 1) / 12 or 1
    rate = lambda a, b: 100 * ((b / a) ** (1 / years) - 1) if a > 0 and b > 0 else float('nan')
    out = {}
    for tag in CAL_CASES:
        if tag not in first or tag not in last:
            out[tag] = 'absent'
            continue
        a, b = first[tag], last[tag]
        pop = r['pops'].get(tag, [])
        out[tag] = {'GDP': f'{a["grossdomesticproduct"]:.0f} -> {b["grossdomesticproduct"]:.0f}',
                    'GDP %/yr': rate(a['grossdomesticproduct'], b['grossdomesticproduct']),
                    'history %/yr': HISTORY.get(tag),
                    'pop %/yr': rate(pop[0], pop[-1]) if len(pop) > 1 else None,
                    'civ/mil/dock': '/'.join(f'{int(a[k])}->{int(b[k])}' for k in (
                        'num_of_civilian_factories', 'num_of_military_factories', 'num_of_naval_factories')),
                    'cash': f'{a["currentMoney"]:.1f} -> {b["currentMoney"]:.1f}',
                    'X': f'{a["CWIC_fx_reserves"]:.1f} -> {b["CWIC_fx_reserves"]:.1f}',
                    'debt': f'{a["currentDebt"]:.1f} -> {b["currentDebt"]:.1f}'}
    return out


def timing(r):
    """Median ms per day for each year of the run, and the median extra time of the day with the monthly close."""
    days = sorted(r['ticks'])
    step = {d: r['ticks'][d][0] - r['ticks'][d - 1][0] for d in days if d - 1 in r['ticks']}
    out = {}
    for year in sorted({r['ticks'][d][1][0] for d in days}):
        ys = [s for d, s in step.items() if r['ticks'][d][1][0] == year]
        if len(ys) > 20:
            out[f'{year} ms/day'] = 1000 * sum(ys) / len(ys)
    closes = [s for d, s in step.items() if r['ticks'][d][1][2] in (1, 2)]
    ordinary = [s for d, s in step.items() if r['ticks'][d][1][2] not in (1, 2)]
    if closes and ordinary:
        out['1st and 2nd, extra ms'] = 1000 * (statistics.mean(closes) - statistics.mean(ordinary))
    return out


def fmt(value):
    if isinstance(value, float):
        return f'{value:,.2f}' if abs(value) < 100 else f'{value:,.0f}'
    return str(value)


def table(title, per_run):
    """Markdown table of one nested measure across runs: rows are keys, one column per run plus mean and range."""
    keys = list(dict.fromkeys(k for r in per_run for k in r))
    print(f'\n### {title}\n')
    sub = list(dict.fromkeys(s for r in per_run for v in r.values() if isinstance(v, dict) for s in v))
    if not sub:
        print('| | ' + ' | '.join(f'run {i + 1}' for i in range(len(per_run))) + ' |')
        print('|---|' + '---:|' * len(per_run))
        for k in keys:
            print(f'| {k} | ' + ' | '.join(fmt(r.get(k, '')) for r in per_run) + ' |')
        return
    numeric = lambda x: isinstance(x, (int, float)) and x == x
    print('| | ' + ' | '.join(sub) + ' |')
    print('|---|' + '---:|' * len(sub))
    for k in keys:
        cells = []
        for s in sub:
            vals = [r[k][s] for r in per_run if isinstance(r.get(k), dict) and s in r[k]]
            if vals and all(numeric(v) for v in vals) and len(vals) > 1:
                cells.append(f'{fmt(statistics.mean(vals))} ({fmt(min(vals))}-{fmt(max(vals))})')
            else:
                cells.append(' / '.join(fmt(v) for v in vals))
        print(f'| {k} | ' + ' | '.join(cells) + ' |')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('logs', nargs='+', type=Path)
    args = parser.parse_args()
    runs = [run(p) for p in args.logs]
    print(f'## {", ".join(p.name for p in args.logs)}')
    print(f'\nMonths sampled: {", ".join(str(len(r["months"])) for r in runs)}')
    table('Supply by good and class (units a month)', [supply(r) for r in runs])
    st = [streaks(r) for r in runs]
    table('Shortage streaks, (buyer, good) pairs', [s[0] for s in st])
    print('\nLongest streaks, run 1: ' + '; '.join(f'{b} {i} ({c}) {n} months' for n, b, i, c in st[0][1]))
    table('Consumer goods', [goods(r) for r in runs])
    table('Prices', [price_table(r) for r in runs])
    table('Sellers that ran out, mean a month', [sellers_out(r) for r in runs])
    table('Money', [money(r) for r in runs])
    table('Spec cases', [growth(r) for r in runs])
    table('Timing', [timing(r) for r in runs])
    return 0


if __name__ == '__main__':
    sys.exit(main())
