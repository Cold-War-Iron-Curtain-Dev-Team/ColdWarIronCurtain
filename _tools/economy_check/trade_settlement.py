"""Offline model and CWIC_TR1 log reconciliation for Phase 2 Trade requests and settlement.

The model mirrors `cwic_trade_settle_buyer` and `cwic_trade_collect_receipts`: inferred receipts in request order,
five-place truncation, a per-request sub-tick carry, one buyer debit and one seller receivable per leg.

  python _tools/economy_check/trade_settlement.py check FRESH.log [RELOAD.log ...]
"""
import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_DOWN
import sys

TICK = Decimal('.00001')
REASONS = {0: 'open', 1: 'access lost', 2: 'no receipt', 3: 'expired'}


def trunc(value):
    return Decimal(value).quantize(TICK, rounding=ROUND_DOWN)


def bill(got, price, resid):
    """(posted D, new carry in D x 1000) for one attributed leg."""
    acc = trunc(trunc(Decimal(got) * Decimal(price)) + Decimal(resid))
    post = trunc(acc / 1000)
    return post, trunc(acc - post * 1000)


@dataclass
class Request:
    id: int
    seller: str
    item: int
    qty: Decimal
    price: Decimal
    prom: Decimal = Decimal(0)
    resid: Decimal = Decimal(0)
    age: int = 0


@dataclass
class World:
    requests: dict = field(default_factory=lambda: defaultdict(list))
    receivable: dict = field(default_factory=lambda: defaultdict(Decimal))
    promised: dict = field(default_factory=lambda: defaultdict(Decimal))
    settled: dict = field(default_factory=dict)
    next_id: int = 0

    def submit(self, buyer, seller, item, qty, price, prom=0, in_close=False):
        self.next_id += 1
        self.promised[seller, item] += Decimal(prom)
        self.requests[buyer].append(Request(self.next_id, seller, item, Decimal(qty), Decimal(price), Decimal(prom),
                                            age=-1 if in_close else 0))
        return self.next_id

    def settle(self, buyer, period, imports, allowed=lambda seller: True):
        """Buyer close. imports: {item: national import}; returns (cost, legs, legacy bases)."""
        bases = {k: Decimal(v) for k, v in imports.items()}
        if self.settled.get(buyer) == period:
            return Decimal(0), [], bases
        self.settled[buyer] = period
        cost, legs, keep = Decimal(0), [], []
        for r in self.requests[buyer]:
            if r.age < 0:
                r.age = 0
                keep.append(r)
                continue
            r.age += 1
            ok = allowed(r.seller)
            got = min(r.qty, bases.get(r.item, Decimal(0))) if ok else Decimal(0)
            got = max(got, Decimal(0))
            post = Decimal(0)
            if got > 0:
                bases[r.item] -= got
                post, r.resid = bill(got, r.price, r.resid)
                cost += post
                self.receivable[r.seller] += post
            reason = 1 if not ok else 2 if got == 0 else 3 if r.age > 11 else 0
            released = Decimal(0)
            if r.prom > 0 and (reason or r.age > 1):
                released, r.prom = r.prom, Decimal(0)
                self.promised[r.seller, r.item] = max(Decimal(0), self.promised[r.seller, r.item] - released)
            legs.append(dict(id=r.id, buyer=buyer, seller=r.seller, item=r.item, got=got, post=post,
                             resid=r.resid, released=released, reason=reason))
            if not reason:
                keep.append(r)
        self.requests[buyer] = keep
        return cost, legs, bases

    def collect(self, seller):
        amount, self.receivable[seller] = self.receivable[seller], Decimal(0)
        return amount


# ---------------------------------------------------------------------------- runtime log

class LogError(ValueError):
    pass


def rows(paths):
    for path in paths:
        with open(path, encoding='utf-8-sig', errors='replace') as source:
            for n, line in enumerate(source, 1):
                if 'CWIC_TR1;' not in line:
                    continue
                if not line.endswith('\n'):
                    raise LogError(f'{path}:{n} unterminated record')
                kind, year, month, *values = line.partition('CWIC_TR1;')[2].rstrip('\r\n').split(';')
                yield f'{path}:{n}', kind, f'{year}-{month}', values


def check(paths, allow_unseen=False):
    """Replay CWIC_TR1 rows in log order. Returns (summary, failures)."""
    failures, requests, closed, pending = [], {}, set(), defaultdict(Decimal)
    seen = set()
    summary = defaultdict(Decimal)
    for where, kind, period, v in rows(paths):
        if kind == 'REQ':
            buyer, rid, seller, item, qty, price, prom, src, armed = v
            rid = int(Decimal(rid))
            if rid in requests or rid in closed:
                failures.append(f'{where}: request {rid} submitted twice')
            requests[rid] = dict(buyer=buyer, item=int(Decimal(item)), qty=Decimal(qty), price=Decimal(price),
                                 prom=Decimal(prom), resid=Decimal(0))
            summary['requests'] += 1
        elif kind == 'LEG':
            buyer, seller, rid, item, got, post, resid, released, reason = v
            rid, got, post, resid = int(Decimal(rid)), Decimal(got), Decimal(post), Decimal(resid)
            released, reason = Decimal(released), int(Decimal(reason))
            if rid in closed:
                failures.append(f'{where}: request {rid} settled after it closed')
            if (rid, period) in seen:
                failures.append(f'{where}: request {rid} settled twice in {period}')
            seen.add((rid, period))
            req = requests.get(rid)
            if req is None:
                if not allow_unseen:
                    failures.append(f'{where}: leg for unseen request {rid}')
            else:
                if buyer != req['buyer'] or int(Decimal(item)) != req['item']:
                    failures.append(f'{where}: request {rid} buyer or item changed')
                if not 0 <= got <= req['qty']:
                    failures.append(f'{where}: attributed {got} outside 0..{req["qty"]}')
                want = bill(got, req['price'], req['resid']) if got > 0 else (Decimal(0), req['resid'])
                if (post, resid) != want:
                    failures.append(f'{where}: posted {post} carry {resid}, expected {want[0]} carry {want[1]}')
                req['resid'] = resid
                if released > req['prom']:
                    failures.append(f'{where}: released {released} of promise {req["prom"]}')
                req['prom'] -= released
                if reason and req['prom'] > 0:
                    failures.append(f'{where}: request {rid} closed holding promise {req["prom"]}')
            if reason not in REASONS:
                failures.append(f'{where}: unknown close reason {reason}')
            if reason == 2 and got:
                failures.append(f'{where}: closed for no receipt after receiving {got}')
            if reason:
                closed.add(rid)
                summary['closed_' + REASONS[reason].replace(' ', '_')] += 1
            pending[seller] += post
            summary['legs'] += 1
            summary['attributed'] += got
            summary['buyer_debits'] += post
        elif kind == 'RCV':
            seller, amount = v
            amount = Decimal(amount)
            if amount != pending[seller]:
                failures.append(f'{where}: {seller} received {amount}, queued {pending[seller]}')
            pending[seller] -= amount
            summary['seller_receipts'] += amount
        else:
            failures.append(f'{where}: unknown row {kind}')
    summary['pending_receivable'] = sum(pending.values(), Decimal(0))
    if summary['buyer_debits'] != summary['seller_receipts'] + summary['pending_receivable']:
        failures.append('buyer debits do not equal seller receipts plus pending receivables')
    return dict(summary), failures


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    c = sub.add_parser('check', help='reconcile CWIC_TR1 rows in one lineage, oldest log first')
    c.add_argument('logs', nargs='+')
    c.add_argument('--allow-unseen', action='store_true', help='accept legs for requests submitted before the logs')
    args = parser.parse_args()
    try:
        summary, failures = check(args.logs, args.allow_unseen)
    except LogError as exc:
        print(exc)
        return 2
    for key, value in sorted(summary.items()):
        print(f'{key}: {value}')
    print('\n'.join(failures) or 'trade settlement OK')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
