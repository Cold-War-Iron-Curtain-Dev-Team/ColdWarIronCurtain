"""Offline model and CWIC_TR1 log reconciliation for Phase 2 Trade requests and settlement.

The model mirrors `cwic_trade_settle_buyer` and `cwic_trade_collect_receipts`: inferred receipts in request order,
five-place truncation, a per-request sub-tick carry, one buyer debit and one seller receivable per leg.
SUC rows replay `cwic_trade_succession`: rows of a vanished country are inherited, repointed, extinguished,
written off or cancelled once, and its uncollected receivables move to the successor or are written off.

  python _tools/economy_check/trade_settlement.py check FRESH.log [RELOAD.log ...]
"""
import argparse
import json
import check_snapshots as ft
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_DOWN
import sys

TICK = Decimal('.00001')
REASONS = {0: 'open', 1: 'access lost', 2: 'no receipt', 3: 'expired', 4: 'terminal', 5: 'seller gone'}
SUCCESSION = {1: 'cancelled', 2: 'inherited', 3: 'repointed', 4: 'extinguished', 5: 'written_off'}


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


def rows(paths, ledger=False):
    for path in paths:
        with open(path, encoding='utf-8-sig', errors='replace') as source:
            for n, line in enumerate(source, 1):
                if ledger and 'CWIC_FT1;' in line:
                    payload = line.partition('CWIC_FT1;')[2].rstrip('\r\n')
                    if payload.split(';', 5)[4] in ('settle', 'reserves', 'close', 'flows', 'gap'):
                        if not line.endswith('\n'):
                            raise LogError(f'{path}:{n} unterminated finance record')
                        (tag, period, epoch), kind, row = ft.parse_row(payload, ft.MONTHS)
                        yield f'{path}:{n}', kind, period, (tag, epoch, row)
                    continue
                marker = 'CWIC_M1;' if ledger and 'CWIC_M1;' in line else 'CWIC_TR1;'
                if marker not in line:
                    continue
                if not line.endswith('\n'):
                    raise LogError(f'{path}:{n} unterminated record')
                kind, year, month, *values = line.partition(marker)[2].rstrip('\r\n').split(';')
                if ledger and month in ft.MONTHS:
                    month = f'{ft.MONTHS.index(month) + 1:02}'
                yield f'{path}:{n}', kind, f'{year}-{month}', values


@dataclass
class Account:
    orders: dict = field(default_factory=dict)
    queued_x: Decimal = Decimal(0)
    net_x: Decimal = Decimal(0)
    cost: Decimal = Decimal(0)
    income: Decimal = Decimal(0)
    paid_x: Decimal = Decimal(0)
    received_x: Decimal = Decimal(0)
    last: str = ''
    epoch: int = 0
    finance: dict = field(default_factory=dict)
    previous: dict = field(default_factory=dict)
    key: tuple = ()

    def observe(self, where, period, epoch, kind, row):
        key = period, epoch
        if period <= self.last or kind in self.finance or (self.finance and self.key != key):
            raise LogError(f'{where}: duplicate, interrupted or out-of-order finance close')
        self.key = key
        self.finance[kind] = row
        if kind == 'settle':
            if (row['cost'], row['income'], row['open']) != (self.cost, self.income, len(self.orders)):
                raise LogError(f'{where}: FT1 settlement disagrees with legs, receipts or open orders')
        if kind != 'close':
            return
        if not {'settle', 'reserves', 'flows'} <= self.finance.keys():
            raise LogError(f'{where}: incomplete finance close')
        if self.epoch and self.epoch != epoch:
            raise LogError(f'{where}: ownership epoch changed; outstanding claims require review')
        self.epoch, self.last = epoch, period
        reserves = self.finance['reserves']
        flows = self.finance['flows']

        def equal(section, name, expected):
            if self.finance[section][name] != expected:
                raise LogError(f'{where}: inconsistent {section}.{name}, expected {expected}')

        if row['status'] == 1:
            if not self.previous or 'gap' not in self.finance:
                raise LogError(f'{where}: missing previous close or gap')
            for stock in ft.STOCKS:
                equal('gap', stock, self.previous[stock])
                equal('gap', 'delta_' + stock, row['open_' + stock] - self.previous[stock])
        elif self.previous or 'gap' in self.finance:
            raise LogError(f'{where}: discontinuous finance history')
        if any(ft.finance_checks(self.finance, equal).values()):
            raise LogError(f'{where}: unexplained finance residual')
        self.previous = row
        held = defaultdict(Decimal)
        for req in self.orders.values():
            held[req['src']] += bill(req['qty'] or req['due'], req['price'], req['resid'])[0]
        d = sum(held.values(), Decimal(0))
        x = d - held[4]
        self.net_x += self.received_x - self.paid_x
        posted = row['fx'] + self.net_x
        result = dict(period=period, posted_d=row['cash'], committed_d=d, available_d=row['cash'] - d,
                      reserves_x=row['fx'], posted_x=posted, committed_x=x, available_x=posted - x,
                      pending_x=self.queued_x, paid_x=self.paid_x, received_x=self.received_x,
                      paid_d=self.cost, received_d=self.income, aid_hold_d=held[4],
                      intervention_x=reserves['funded'], service_d=flows['service'],
                      off_cycle_x=self.finance.get('gap', {}).get('delta_fx'))
        self.finance.clear()
        self.cost = self.income = self.paid_x = self.received_x = Decimal(0)
        return result


def check(paths, allow_unseen=False, ledger=None):
    """Replay CWIC_TR1 rows in log order. Returns (summary, failures)."""
    failures, requests, closed, pending = [], {}, set(), defaultdict(Decimal)
    seen = set()
    summary = defaultdict(Decimal)
    shadow = ledger is not None
    accounts = defaultdict(Account)
    allocated = {}
    interrupted = []
    successions = []
    heir = dead = None
    written_x = Decimal(0)
    for where, kind, period, v in rows(paths, shadow):
        if shadow and kind in ('settle', 'reserves', 'flows', 'gap', 'close'):
            tag, epoch, row = v
            snapshot = accounts[tag].observe(where, period, epoch, kind, row)
            if snapshot:
                ledger.append(dict(country=tag, **snapshot))
            continue
        if shadow and kind in ('SUB', 'ALLOC'):
            buyer, rid, *amounts = v
            rid = int(rid)
            req = accounts[buyer].orders.get(rid)
            if not req:
                raise LogError(f'{where}: unknown open request {rid} for {buyer}')
            if kind == 'SUB':
                if req['src'] != 5:
                    raise LogError(f'{where}: non-manual reduction')
                req['qty'] -= 1
                if req['qty'] <= 0:
                    del accounts[buyer].orders[rid]
                    closed.add(rid)
            else:
                qty, got = map(Decimal, amounts)
                if req['src'] == 1 and not qty:
                    req['qty'] = qty
                if qty != req['qty'] or not 0 <= got <= qty:
                    raise LogError(f'{where}: allocation outside request {rid}')
                if got and rid in allocated:
                    failures.append(f'{where}: request {rid} allocated again before billing')
                if got:
                    allocated[rid] = (buyer, period, got)
                    req['due'] += got
            continue
        if kind == 'SUC':
            act, *v = v
            if act == 'BEGIN':
                if dead is not None:
                    raise LogError(f'{where}: nested succession')
                dead, heir = v[0], (None if v[1] == '---' else v[1])
            elif act == 'END':
                if v[0] != dead:
                    raise LogError(f'{where}: succession of {v[0]} ended inside {dead}')
                if pending[dead]:
                    failures.append(f'{where}: {dead} kept receivable {pending[dead]}')
                if shadow:
                    old = accounts[dead]
                    if old.orders or old.queued_x or old.cost or old.income or old.finance:
                        failures.append(f'{where}: {dead} kept open orders or unsettled amounts')
                    accounts[dead] = Account()
                dead = heir = None
            elif dead is None:
                raise LogError(f'{where}: succession row outside BEGIN/END')
            elif act == 'REC':
                amount = Decimal(v[0])
                if amount != pending[dead]:
                    failures.append(f'{where}: {dead} transferred {amount}, queued {pending[dead]}')
                pending[dead] -= amount
                moved = accounts[dead].queued_x if shadow else Decimal(0)
                if shadow:
                    accounts[dead].queued_x = Decimal(0)
                if heir:
                    pending[heir] += amount
                    if shadow:
                        accounts[heir].queued_x += moved
                else:
                    summary['written_off_receivable'] += amount
                    written_x += moved
                if amount:
                    successions.append(dict(country=dead, period=period, receivable=amount, heir=heir))
            elif act == 'ROW':
                code, buyer, seller, rid, item, due, resid, released = v
                code, rid, due = int(Decimal(code)), int(Decimal(rid)), Decimal(due)
                resid, released = Decimal(resid), Decimal(released)
                req = requests.get(rid)
                if code not in SUCCESSION or req is None:
                    raise LogError(f'{where}: unknown succession action {code} or request {rid}')
                name = SUCCESSION[code]
                if buyer != req['buyer'] or int(Decimal(item)) != req['item'] or resid != req['resid']:
                    failures.append(f'{where}: succession of request {rid} changed its terms')
                if dead not in (buyer, seller) or (code == 1) != (due == 0) or (code == 5 and heir) \
                        or (code in (2, 3, 4) and not heir) \
                        or (code == 2 and (buyer != dead or seller == heir)) or (code == 3 and (seller != dead or buyer == heir)) \
                        or (code == 4 and heir not in (buyer, seller)):
                    failures.append(f'{where}: {name} request {rid} does not follow from {dead} -> {heir}')
                if released > req['prom']:
                    failures.append(f'{where}: released {released} of promise {req["prom"]}')
                req['prom'] -= released
                if shadow:
                    unbilled = allocated.get(rid, (None, None, Decimal(0)))[2]
                    if due != unbilled or due != req['due']:
                        failures.append(f'{where}: request {rid} succeeded with {due} unbilled, allocated {unbilled}')
                value = bill(due, req['price'], req['resid'])[0] if due else Decimal(0)
                summary[name] += 1
                summary[name + '_d'] += value
                successions.append(dict(country=buyer, period=period, request=rid, succession=name, seller=seller,
                                        quantity=due, value_d=value, heir=heir))
                if code in (2, 3):
                    req['qty'], req['due'] = Decimal(0), due
                    if code == 2:
                        req['buyer'] = heir
                        if shadow:
                            accounts[heir].orders[rid] = accounts[buyer].orders.pop(rid, req)
                            if rid in allocated:
                                allocated[rid] = (heir,) + allocated[rid][1:]
                else:
                    closed.add(rid)
                    allocated.pop(rid, None)
                    req['due'] = Decimal(0)
                    if shadow:
                        accounts[buyer].orders.pop(rid, None)
            else:
                failures.append(f'{where}: unknown succession row {act}')
            continue
        if kind == 'REQ':
            buyer, rid, seller, item, qty, price, prom, src, armed = v
            rid = int(Decimal(rid))
            if rid in requests or rid in closed:
                failures.append(f'{where}: request {rid} submitted twice')
            requests[rid] = dict(buyer=buyer, item=int(Decimal(item)), qty=Decimal(qty), price=Decimal(price),
                                 prom=Decimal(prom), resid=Decimal(0), due=Decimal(0))
            summary['requests'] += 1
            if shadow:
                if int(src) not in range(1, 6):
                    raise LogError(f'{where}: unknown settlement terms {src}')
                requests[rid]['src'] = int(src)
                accounts[buyer].orders[rid] = requests[rid]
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
                if not 0 <= got <= (req['qty'] or req['due']):
                    failures.append(f'{where}: attributed {got} outside 0..{req["qty"] or req["due"]}')
                want = bill(got, req['price'], req['resid']) if got > 0 else (Decimal(0), req['resid'])
                if (post, resid) != want:
                    failures.append(f'{where}: posted {post} carry {resid}, expected {want[0]} carry {want[1]}')
                req['resid'] = resid
                if released > req['prom']:
                    failures.append(f'{where}: released {released} of promise {req["prom"]}')
                req['prom'] -= released
                if reason and req['prom'] > 0:
                    failures.append(f'{where}: request {rid} closed holding promise {req["prom"]}')
                req['due'] = Decimal(0)
            if reason not in REASONS:
                failures.append(f'{where}: unknown close reason {reason}')
            if reason == 2 and got:
                failures.append(f'{where}: closed for no receipt after receiving {got}')
            if reason == 4 and (not got or req and req['qty']):
                failures.append(f'{where}: terminal close of an open order or without billing')
            if reason:
                closed.add(rid)
                summary['closed_' + REASONS[reason].replace(' ', '_')] += 1
            pending[seller] += post
            if shadow and req:
                account = accounts[buyer]
                account.cost += post
                delivered = allocated.pop(rid, None)
                if delivered and reason in (1, 5) and not got:
                    interrupted.append(dict(country=buyer, period=delivered[1], request=rid, unbilled=delivered[2],
                                            **{'access_lost' if reason == 1 else 'seller_gone': period}))
                elif got != (delivered[2] if delivered else 0):
                    failures.append(f'{where}: request {rid} allocation and billing differ')
                if req['src'] != 4:
                    account.paid_x += post
                    accounts[seller].queued_x += post
                if reason:
                    account.orders.pop(rid, None)
            summary['legs'] += 1
            summary['attributed'] += got
            summary['buyer_debits'] += post
        elif kind == 'RCV':
            seller, amount = v
            amount = Decimal(amount)
            if amount != pending[seller]:
                failures.append(f'{where}: {seller} received {amount}, queued {pending[seller]}')
            pending[seller] -= amount
            if shadow:
                account = accounts[seller]
                account.income += amount
                account.received_x += account.queued_x
                account.queued_x = Decimal(0)
            summary['seller_receipts'] += amount
        else:
            failures.append(f'{where}: unknown row {kind}')
    if dead is not None:
        failures.append(f'succession of {dead} did not end')
    summary['pending_receivable'] = sum(pending.values(), Decimal(0))
    if summary['buyer_debits'] != (summary['seller_receipts'] + summary['pending_receivable']
                                   + summary['written_off_receivable']):
        failures.append('buyer debits do not equal seller receipts plus pending and written-off receivables')
    if shadow:
        if not ledger:
            raise LogError('no finance closes')
        for tag, account in accounts.items():
            if account.finance or account.cost or account.income:
                failures.append(f'{tag}: incomplete finance close')
        paid = sum(row['paid_x'] for row in ledger)
        collected = sum(row['received_x'] for row in ledger)
        if paid != collected + sum(account.queued_x for account in accounts.values()) + written_x:
            failures.append('commercial X debits do not equal receipts plus pending and written-off X')
        last = max(row['period'] for row in ledger)
        ledger.extend(interrupted)
        ledger.extend(successions)
        for rid, (buyer, period, got) in allocated.items():
            ledger.append(dict(country=buyer, period=period, request=rid, unbilled=got,
                               overdue=period < last))
        summary['pending_allocations'] = len(allocated)
    return dict(summary), failures


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    c = sub.add_parser('check', help='reconcile CWIC_TR1 rows in one lineage, oldest log first')
    c.add_argument('logs', nargs='+')
    c.add_argument('--allow-unseen', action='store_true', help='accept legs for requests submitted before the logs')
    l = sub.add_parser('ledger', help='emit shadow D/X balances as JSON lines from a complete recorder lineage')
    l.add_argument('logs', nargs='+')
    args = parser.parse_args()
    try:
        ledger = [] if args.command == 'ledger' else None
        summary, failures = check(args.logs, getattr(args, 'allow_unseen', False), ledger)
    except (ValueError, ArithmeticError, IndexError) as exc:
        print(exc)
        return 2
    if ledger is not None:
        if failures:
            print('\n'.join(failures), file=sys.stderr)
            return 1
        for row in ledger:
            print(json.dumps(row, default=str))
        return 0
    for key, value in sorted(summary.items()):
        print(f'{key}: {value}')
    print('\n'.join(failures) or 'trade settlement OK')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
