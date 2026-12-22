"""Offline balance-of-payments shadow: what live FX would do if trade, a private pool, foreign loans and aid moved X.

Nothing here changes the game. Inputs are recorder lines of one lineage (trade_settlement.py ledger plus CWIC_M1):
  SVC  tag;bank;owner;principal;interest;remaining   debt service of one foreign loan, or all domestic loans (bank 2)
  ECO  tag;gdp;civilian;mill;military;rgo;food;service;tourism sites;tourism income;reserve issuer;trust;last bank
  AID  tag;source;amount                             IMF programme opening payment

Flows, per monthly close:
  trade      shadow commercial receipts less payments; sums to zero with pending receipts
  private    each country pays rate x GDP / 12 into a pool shared by export strength; sums to zero exactly. With
             --adjust the payment scales with reserves over a target of 2% of GDP (at least 5 X), between 25% and 200%
  loans      draws from, less service to, foreign banks. A commercial bank's home country is the other party and a loan
             from one's own bank is domestic. World Bank and IMF are institutions outside the country accounts
  aid        Marshall aid from the USA (1949 only) and IMF payments
  peg        the live intervention and adoption fees
Trade and the private pools are live since stage 2; this replays them from the logged inputs beside the sources that
are not. Bloc countries (CWIC_M1 POOL share below 1) trade that share in the world pool and the rest in a clearing pool.
IMF payments, adoption fees and loan draws happen once, in their recorded month; the projection repeats the rest.
A reserve-currency issuer pays in its own currency: outflows raise its liabilities instead of lowering its reserves, and
inflows retire those liabilities first.

  python _tools/economy_check/fx_shadow.py FRESH.log [RELOAD.log ...] [--rate .02] [--adjust] [--erp] [--historical]
      [--debt 1] [--months 60] [--json]
"""
import argparse
import json
import sys
from collections import defaultdict
from decimal import Decimal

import trade_settlement as ts

HOST = {3: 'FRA', 4: 'ENG', 5: 'JAP', 6: 'SWI', 7: 'WGR', 8: 'USA'}
OWN = {('FRE', 3), ('GER', 7)}
INSTITUTIONS = {9: 'IMF', 10: 'World Bank'}
CRISIS = (3, 2, 1)
CAUSES = ('trade', 'private', 'loans', 'aid', 'peg')

# US nominal GDP 1949, 272.5 thousand million dollars, against the game's USA target of 6547.479.
X_PER_MILLION = Decimal('6547.479') / 272500
# Statistics and Reports Division, Agency for International Development, 17 November 1975: economic assistance,
# 3 April 1948 to 30 June 1952, millions of dollars, grants and loans. Belgium includes Luxembourg; Italy, Trieste;
# the Netherlands, the East Indies.
ERP_MONTHS = 51
ERP = {'AUS': '677.8', 'BEL': '559.3', 'DEN': '273.0', 'FRA': '2713.6', 'WGR': '1390.6', 'GRE': '706.7', 'ICE': '29.3',
       'IRE': '147.5', 'ITA': '1508.8', 'HOL': '1083.5', 'NOR': '255.3', 'POR': '51.2', 'ENG': '3189.8', 'SWE': '107.3',
       'TUR': '225.1'}
# Federal Reserve Bulletin, March 1950, p. 278: gold reserves plus short-term dollar balances at the end of 1948,
# millions of dollars.
RESERVES_1948 = {'BEL': 821, 'DEN': 77, 'FRA': 797, 'WGR': 179, 'ITA': 424, 'HOL': 361, 'NOR': 130, 'SWE': 130,
                 'SWI': 1886, 'TUR': 180, 'ENG': 2151, 'RAJ': 308, 'SAF': 199, 'CAN': 1183, 'ARG': 357, 'BRA': 441,
                 'CHL': 99, 'CUB': 508, 'PAN': 72, 'PRU': 73, 'VEN': 445, 'INO': 219, 'JAP': 287, 'PHI': 489}
ECO = ('gdp', 'civilian', 'mill', 'military', 'rgo', 'food', 'service', 'sites', 'tourism', 'issuer', 'trust', 'bank')
STRENGTH = {'civilian': 1, 'mill': 1, 'rgo': 1, 'food': 1, 'military': 0, 'service': 0}


def number(text):
    return Decimal(text.replace(',', '') or 0)


def read(paths):
    """{(tag, period): observation} and the ledger failures, with every service row matched to the posted service."""
    ledger = []
    _, failures = ts.check(paths, ledger=ledger)
    closes = {(r['country'], r['period']): dict(ledger=r, service=[], aid=Decimal(0))
              for r in ledger if 'posted_x' in r and 'event' not in r}
    service, economy, aid, share = defaultdict(list), {}, defaultdict(Decimal), {}
    for _, kind, period, v in ts.rows(paths, True):
        if kind == 'SVC':
            service[v[0], period].append((int(v[1]), v[2], *map(number, v[3:6])))
        elif kind == 'ECO':
            economy[v[0], period] = dict(zip(ECO, map(number, v[1:]), strict=True))
        elif kind == 'POOL':
            share[v[0]] = number(v[2])
        elif kind == 'AID':
            aid[v[0], period] += number(v[2])
    for key, row in closes.items():
        row['service'], row['aid'] = service.get(key, []), aid[key]
        if key not in economy:
            failures.append(f'{key}: close without an economy record')
            continue
        row['economy'] = economy[key]
        row['share'] = share.get(key[0], Decimal(1))
        posted = sum((p + i for _, _, p, i, _ in row['service']), Decimal(0))
        if posted != row['ledger']['service_d']:
            failures.append(f'{key}: service rows {posted}, posted {row["ledger"]["service_d"]}')
    return closes, failures


def strength(eco):
    return (sum((eco[k] * w for k, w in STRENGTH.items()), Decimal(0)) + eco['tourism'] * 120).max(0)


def counterparty(tag, bank, owner):
    """None for domestic debt, else (country or institution, is a modelled country)."""
    if bank < 3 or (tag, bank) in OWN or HOST.get(bank) == tag or owner == tag:
        return None
    if bank in HOST:
        return HOST[bank], True
    return (INSTITUTIONS[bank], False) if bank in INSTITUTIONS else (owner, True)


def pool(rows, rate, balances=None, shares=None, clearing=None):
    """{tag: net private X} for one month. rows: {tag: economy}; balances scale payments when given.

    shares: world-pool share of each bloc country; the rest moves its balance in clearing, updated in place."""
    shares, clearing = shares or {}, {} if clearing is None else clearing
    one = Decimal(1)

    def settle(part, stock):
        paid, weight = {}, {}
        for tag, eco in rows.items():
            paid[tag] = rate * eco['gdp'] / 12 * part(tag)
            weight[tag] = strength(eco) * part(tag)
            if balances is not None:
                target = max(eco['gdp'] * Decimal('.02'), Decimal(5))
                paid[tag] *= min(max(stock(tag, target), Decimal('.25')), Decimal(2))
        total, size = sum(weight.values(), Decimal(0)), sum(paid.values(), Decimal(0))
        return {tag: size * weight[tag] / total - paid[tag] if total else Decimal(0) for tag in rows}

    world = settle(lambda tag: shares.get(tag, one), lambda tag, target: balances[tag] / target)
    for tag, net in settle(lambda tag: one - shares.get(tag, one),
                           lambda tag, target: one + clearing.get(tag, Decimal(0)) / target).items():
        clearing[tag] = clearing.get(tag, Decimal(0)) + net
    return world


def flows(closes, erp, debt=Decimal(1)):
    """({period: {tag: {cause: X}}} of repeating flows, the same of one-off flows, institution balances)."""
    periods = defaultdict(dict)
    for (tag, period), row in closes.items():
        periods[period][tag] = row
    out, single, institutions = {}, {}, defaultdict(Decimal)
    for period, rows in sorted(periods.items()):
        moves = {tag: defaultdict(Decimal) for tag in rows}
        once = {tag: defaultdict(Decimal) for tag in rows}

        def between(payer, payee, modelled, cause, amount, moves):
            if payer in moves:
                moves[payer][cause] -= amount
            if modelled and payee in moves:
                moves[payee][cause] += amount
            else:
                institutions[payee] += amount

        for tag, row in rows.items():
            led = row['ledger']
            moves[tag]['trade'] += led['received_x'] - led['paid_x']
            moves[tag]['peg'] -= led['intervention_x']
            once[tag]['peg'] += led['named_x'].get('peg_adoption', Decimal(0))
            for bank, owner, principal, interest, _ in row['service']:
                party = counterparty(tag, bank, owner)
                if party:
                    between(tag, *party, 'loans', (principal + interest) * debt, moves)
            if led['draw_d']:
                party = counterparty(tag, int(row['economy']['bank']), '')
                if party:
                    between(tag, *party, 'loans', -led['draw_d'], once)
            if row['aid'] or led['tranche_d']:
                between(tag, 'IMF', False, 'aid', -row['aid'] - led['tranche_d'], once)
        if erp:
            for tag, dollars in ERP.items():
                if tag in rows and 'USA' in rows:
                    between('USA', tag, True, 'aid', Decimal(dollars) * X_PER_MILLION / ERP_MONTHS, moves)
        out[period], single[period] = moves, once
    return out, single, institutions


def simulate(closes, rate=Decimal('.02'), months=60, erp=False, historical=False, causes=None, adjust=False, debt=Decimal(1)):
    """Replay the recorded closes, then repeat each country's average month. Returns per-country and world results.

    The pool is recomputed every month from the latest recorded economy. Countries that stopped closing keep their
    balance and leave the pool."""
    monthly, single, institutions = flows(closes, erp, debt)
    wanted = CAUSES if causes is None else causes
    periods = sorted(monthly)
    first, last = {}, {}
    for (tag, period), row in sorted(closes.items(), key=lambda kv: kv[0][1]):
        first.setdefault(tag, row)
        last[tag] = period
    issuers = {tag for (tag, _), row in closes.items() if row['economy']['issuer'] > 0}
    countries, average = {}, {}
    for tag, row in first.items():
        opening = Decimal(row['ledger']['opening_x'])
        if historical and tag in RESERVES_1948:
            opening = RESERVES_1948[tag] * X_PER_MILLION
        seen = [monthly[p][tag] for p in periods if tag in monthly[p]]
        average[tag] = {c: sum((m[c] for m in seen), Decimal(0)) / len(seen) for c in wanted if c != 'private'}
        countries[tag] = dict(opening=opening, closing=opening, liability=Decimal(0), low={}, issuer=tag in issuers,
                              flows=defaultdict(Decimal), started_low=[f for f in CRISIS if opening < f])
    clearing = {}
    for month in range(1, months + 1):
        period = periods[min(month, len(periods)) - 1]
        active = {tag: closes[tag, period]['economy'] for tag in countries if (tag, period) in closes}
        balances = {tag: countries[tag]['closing'] - countries[tag]['liability'] for tag in active} if adjust else None
        shares = {tag: closes[tag, period]['share'] for tag in active}
        private = pool(active, rate, balances, shares, clearing) if 'private' in wanted and rate else {}
        for tag in active:
            row = countries[tag]
            if month <= len(periods):
                move = {c: monthly[period][tag][c] + single[period][tag][c] for c in average[tag]}
            else:
                move = dict(average[tag])
            move['private'] = private.get(tag, Decimal(0))
            for cause, amount in move.items():
                row['flows'][cause] += amount
            flow = sum(move.values())
            if tag in issuers:
                row['liability'] -= flow
                if row['liability'] < 0:
                    row['closing'], row['liability'] = row['closing'] - row['liability'], Decimal(0)
            else:
                row['closing'] += flow
            for floor in (*CRISIS, 0):
                if row['closing'] < floor:
                    row['low'].setdefault(floor, month)
    for row in countries.values():
        row['net'] = sum(row['flows'].values(), Decimal(0)) / months
    return dict(countries=countries, clearing=clearing, institutions=dict(institutions))


def summary(result):
    rows = result['countries'].values()
    others = [r for r in rows if not r['issuer']]
    return dict(
        countries=len(others), earners=sum(r['net'] > 0 for r in others), payers=sum(r['net'] < 0 for r in others),
        below={floor: {limit: sum(r['low'].get(floor, 10**6) <= limit for r in others) for limit in (4, 12, 24, 60)}
               for floor in (*CRISIS, 0)},
        opening_x=sum((r['opening'] for r in others), Decimal(0)), closing_x=sum((r['closing'] for r in others), Decimal(0)),
        issuer_liability_x=sum((r['liability'] for r in rows), Decimal(0)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('logs', nargs='+')
    parser.add_argument('--rate', type=Decimal, default=Decimal('.02'), help='private pool payment as a share of GDP')
    parser.add_argument('--months', type=int, default=60)
    parser.add_argument('--adjust', action='store_true', help='private payments follow reserves')
    parser.add_argument('--debt', type=Decimal, default=Decimal(1), help='scale foreign debt service')
    parser.add_argument('--erp', action='store_true', help='pay Marshall aid (1949 campaigns)')
    parser.add_argument('--historical', action='store_true', help='open with 1948 gold and dollar holdings')
    parser.add_argument('--json', action='store_true', help='print every country')
    args = parser.parse_args()
    try:
        closes, failures = read(args.logs)
        if failures:
            print('\n'.join(failures), file=sys.stderr)
            return 1
        result = simulate(closes, args.rate, args.months, args.erp, args.historical, adjust=args.adjust, debt=args.debt)
    except (ValueError, ArithmeticError, LookupError) as exc:
        print(repr(exc), file=sys.stderr)
        return 2
    print(json.dumps(result if args.json else summary(result), default=str, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
