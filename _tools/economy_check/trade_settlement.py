"""Offline model and CWIC_TR1 log reconciliation for Phase 2 Trade requests and settlement.

The model mirrors `cwic_trade_settle_buyer` and `cwic_trade_collect_receipts`: inferred receipts in request order,
five-place truncation, a per-request sub-tick carry, one buyer debit and one seller receivable per leg.
SUC rows replay `cwic_trade_succession`: rows of a vanished country are inherited, repointed, extinguished,
written off or cancelled once, and its uncollected receivables move to the successor or are written off.
A REJ row names why an automatic or manual order was refused: cash first, else reserves.
Freight is a second leg on the same units with its own carry: by land the seller earns it, by sea the world pool, which
FRT rows pay out by convoy stock and FRC closes.
At sea half the higher convoy threat of buyer and seller is lost (nothing below 0.05). The seller gives up what it
dispatched, the buyer pays for what arrived plus half the share lost on it, and freight on everything dispatched. SEA rows
give each month's threats and lost ports; an order by sea waits while either side has lost its last port.
A country holds what its next close bills: the unbilled allocation of each request, or one month of its order when
nothing is unbilled, with freight. An arms contract (source 7) holds its unbilled batch and the next one. ARM rows give the
units it still keeps out of the seller's stockpile, ARC rows its cancellation. On credit the next batch counts a fifth, and
ARL gives the loan of four fifths drawn when it ships. Joint production (terms 3) ships units the buyer owes the seller: ARJ gives those
that came out of the buyer's stockpile, only the rest is billed, and ARE the loan for what is left when it ends early. Aid costs the buyer nothing; ARF is the sea freight the donor pays
and ART its bill for technical help given as aid. ARG is a scripted weapon gift: units given, units taken from the donor and
its bill for the rest. `ledger` and `commitments` compare every balance the game logs (CWIC_M1 BAL/REJ) with that hold.

  python _tools/economy_check/trade_settlement.py check FRESH.log [RELOAD.log ...]
  python _tools/economy_check/trade_settlement.py commitments FRESH.log [RELOAD.log ...]
"""
import argparse
import json
import check_snapshots as ft
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
import sys

TICK = Decimal('.00001')
REASONS = {0: 'open', 1: 'access lost', 2: 'no receipt', 3: 'expired', 4: 'terminal', 5: 'seller gone'}
EVENTS = {1: 'order', 2: 'reduction', 3: 'allocation', 4: 'billing', 5: 'succession'}
SOURCES = {1: 'raw_auto', 2: 'cg_auto', 3: 'content', 4: 'aid', 5: 'manual', 6: 'rights', 7: 'arms'}
COMPULSORY = (3, 4, 6)
SUCCESSION = {1: 'cancelled', 2: 'inherited', 3: 'repointed', 4: 'extinguished', 5: 'written_off'}


LOAN_CAUSES = ('loans', 'loan_event', 'lending')
COMPANY_CAUSES = ('profits', 'dividends', 'capital')


def trunc(value):
    return Decimal(value).quantize(TICK, rounding=ROUND_DOWN)


def bill(got, price, resid):
    """(posted D, new carry in D x 1000) for one attributed leg."""
    acc = trunc(trunc(Decimal(got) * Decimal(price)) + Decimal(resid))
    post = trunc(acc / 1000)
    return post, trunc(acc - post * 1000)


def freight(got, price, rate, carry):
    """(posted D, new carry in D x 1000) for the freight of one leg."""
    acc = trunc(trunc(trunc(Decimal(got) * Decimal(price)) * Decimal(rate)) + Decimal(carry))
    post = trunc(acc / 1000)
    return post, trunc(acc - post * 1000)


def rate_now(req, canal):
    """Locked rate, half as much again through Suez while the canal is closed."""
    return trunc(req['frt'] * Decimal('1.5')) if canal and req['rte'] == 3 else req['frt']


def hold(req, canal=False):
    """D the next close bills for one open request."""
    sent, paid = req['dsp'], req['due'] + req['prm']
    if req['src'] == 7:
        batch = min(req['qty'], req['lft'])
        sent, paid = sent + batch, paid + (batch * Decimal('.2') if req['trm'] == 1 else batch)
    elif sent <= 0:
        sent = paid = req['qty']
    if sent <= 0:
        return Decimal(0)
    return bill(paid, req['price'], req['resid'])[0] + freight(sent, req['price'], rate_now(req, canal), req['frs'])[0]


def at_sea(sent, buyer, seller):
    """(units that arrive, share lost, premium in units) of `sent` units between two countries' (threat, port state)."""
    if 2 in (buyer[1], seller[1]):
        return Decimal(0), Decimal(-1), Decimal(0)
    threat = max(buyer[0], seller[0])
    if not sent or threat < Decimal('.05'):
        return sent, Decimal(0), Decimal(0)
    share = trunc(threat / 2)
    left = sent - trunc(sent * share)
    left = max(Decimal(0), (left * 100 - Decimal('.499')).quantize(Decimal(1), rounding=ROUND_HALF_UP) / 100)
    return left, share, trunc(trunc(left * share) / 2)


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
                marker = 'CWIC_M1;' if ('CWIC_M1;' if ledger else 'CWIC_M1;ADD;') in line else 'CWIC_TR1;'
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
    settled_x: Decimal = Decimal(0)
    liability_x: Decimal = Decimal(0)
    clearing_x: Decimal = Decimal(0)
    cost: Decimal = Decimal(0)
    income: Decimal = Decimal(0)
    paid_x: Decimal = Decimal(0)
    received_x: Decimal = Decimal(0)
    last: str = ''
    epoch: int = 0
    issuer: bool = False
    finance: dict = field(default_factory=dict)
    previous: dict = field(default_factory=dict)
    key: tuple = ()
    canal: bool = False
    named_x: dict = field(default_factory=lambda: defaultdict(Decimal))

    def holds(self):
        """(D held, of which aid that never moves X)."""
        d = aid = Decimal(0)
        for req in self.orders.values():
            value = hold(req, self.canal)
            d += value
            aid += value if req['src'] == 4 else 0
        return d, aid

    def balance(self, where, cash, held):
        """Posted, held and available D and X at an event between closes, and any disagreement with the game."""
        d, aid = self.holds()
        row = dict(posted_d=cash, held_d=d, available_d=cash - d, held_x=d - aid)
        if self.previous:
            posted = (self.previous['fx'] + sum(self.named_x.values(), Decimal(0)) - self.liability_x + self.settled_x
                      + self.received_x - self.paid_x)
            row.update(posted_x=posted, available_x=posted - (d - aid))
        return row, [] if held == d else [f'{where}: the game holds {held} D, the open requests {d}']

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
        gap = self.finance.get('gap', {})
        opening = self.previous
        self.previous = row
        d, aid = self.holds()
        x = d - aid
        named = dict(self.named_x) if opening else {}
        self.named_x.clear()
        if self.settled_x:
            raise LogError(f'{where}: trade of {self.settled_x} X settled in the previous close was never posted')
        self.settled_x = self.received_x - self.paid_x
        posted = row['fx'] - self.liability_x + self.settled_x
        result = dict(period=period, posted_d=row['cash'], committed_d=d, available_d=row['cash'] - d,
                      reserves_x=row['fx'], posted_x=posted, committed_x=x, available_x=posted - x,
                      liability_x=self.liability_x, clearing_x=self.clearing_x, pending_x=self.queued_x, paid_x=self.paid_x, received_x=self.received_x,
                      paid_d=self.cost, received_d=self.income, aid_hold_d=aid,
                      intervention_x=reserves['funded'], service_d=flows['service'],
                      off_cycle_x=gap.get('delta_fx'), named_x=named,
                      unexplained_x=gap.get('delta_fx', Decimal(0)) - sum(named.values(), Decimal(0)),
                      opening_x=row['open_fx'], opening_d=row['open_cash'], off_cycle_d=gap.get('delta_cash'),
                      operating_d=flows['operating'], draw_d=flows['draw'], tranche_d=flows['tranche'],
                      shortfall_d=max(Decimal(0), self.cost - max(row['open_cash'], Decimal(0))))
        self.finance.clear()
        self.cost = self.income = self.paid_x = self.received_x = Decimal(0)
        return result


def check_pools(where, rows, moves, carry, closing, accounts):
    """Recompute one month's private pools from the inputs the game logged for each country."""
    failures = []
    names = ('strength', 'share', 'pay', 'got', 'bloc_pay', 'bloc_got', 'clearing', 'reserves', 'liability')
    rows = {tag: dict(zip(names, map(Decimal, values), strict=True)) for tag, *values in rows}
    one = Decimal(1)
    for index, (paid, got, weight) in enumerate((('pay', 'got', lambda r: r['strength'] * r['share']),
                                                 ('bloc_pay', 'bloc_got', lambda r: r['strength'] * (one - r['share'])))):
        size = sum((r[paid] for r in rows.values()), carry[index])
        if size - sum((r[got] for r in rows.values()), Decimal(0)) != closing[index]:
            failures.append(f'{where}: {got} does not sum to the payments, {size} less carry {closing[index]}')
        total = sum(map(weight, rows.values()), Decimal(0))
        for tag, r in rows.items():
            want = size * weight(r) / total if total else Decimal(0)
            if abs(r[got] - want) > max(want * Decimal('.002'), Decimal('.00005')):
                failures.append(f'{where}: {tag} {got} {r[got]}, expected {want:.5f}')
        if abs(closing[index]) > max(size * Decimal('.002'), Decimal('.01')):
            failures.append(f'{where}: carry {closing[index]} is more than rounding')
    for tag, r in rows.items():
        account = accounts[tag]
        if moves.get(tag) != r['got'] - r['pay']:
            failures.append(f'{where}: {tag} posted {moves.get(tag)} private X, pools gave {r["got"] - r["pay"]}')
        if r['clearing'] != account.clearing_x + r['bloc_got'] - r['bloc_pay']:
            failures.append(f'{where}: {tag} clearing balance {r["clearing"]} does not follow from {account.clearing_x}')
        if r['share'] == 1 and (r['bloc_pay'] or r['bloc_got'] or r['clearing']):
            failures.append(f'{where}: {tag} is outside the bloc but holds a clearing balance')
        if r['liability'] != account.liability_x:
            failures.append(f'{where}: {tag} liability {r["liability"]}, posted {account.liability_x}')
        account.clearing_x = r['clearing']
    return failures


def check_freight_pool(where, paid, pool, closing, weight):
    """One payout of the sea freight pool by convoy stock. paid: [(tag, D, X, convoys)]."""
    failures = []
    for index, name in enumerate(('D', 'X')):
        left = pool[index] - sum((row[1 + index] for row in paid), Decimal(0))
        if left != closing[index]:
            failures.append(f'{where}: freight pool keeps {closing[index]} {name}, expected {left}')
        for row in paid:
            want = pool[index] * row[3] / weight if weight else Decimal(0)
            if abs(row[1 + index] - want) > Decimal('.00005'):
                failures.append(f'{where}: {row[0]} got {row[1 + index]} {name} of freight, expected {want:.5f}')
    if paid and any(closing) and max(closing) > Decimal('.005'):
        failures.append(f'{where}: freight pool keeps more than rounding: {closing}')
    return failures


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
    events = []
    pools, moves, carry = [], {}, (Decimal(0), Decimal(0))
    sea, payout = (Decimal(0), Decimal(0)), []
    heir = dead = donor_freight = None
    danger, danger_month = {}, ''
    written_x = aid_x = lent_x = company_x = Decimal(0)
    company_cash = None
    for where, kind, period, v in rows(paths, shadow):
        if shadow and kind in ('settle', 'reserves', 'flows', 'gap', 'close'):
            tag, epoch, row = v
            snapshot = accounts[tag].observe(where, period, epoch, kind, row)
            if snapshot:
                if snapshot['unexplained_x']:
                    failures.append(f'{where}: {tag} reserves moved {snapshot["unexplained_x"]} X without a named cause')
                ledger.append(dict(country=tag, **snapshot))
            continue
        if shadow and kind == 'ECO':
            accounts[v[0]].issuer = Decimal(v[10]) > 0
            continue
        if shadow and kind in ('SVC', 'AID', 'PRJ', 'FRM', 'CRP', 'OWN'):
            continue
        if shadow and kind == 'INST':
            lent_x -= Decimal(v[2])
            continue
        if shadow and kind == 'FX':
            tag, cause, amount, *owed = v
            account, amount, owed = accounts[tag], Decimal(amount), Decimal(owed[0]) if owed else Decimal(0)
            account.named_x[cause] += amount
            account.liability_x += owed
            if cause == 'aid_freight':
                donor_freight = tag, amount - owed
            if account.liability_x < 0:
                failures.append(f'{where}: {tag} retired more reserve currency than it owes')
            if cause == 'trade':
                if amount - owed != account.settled_x:
                    failures.append(f'{where}: {tag} posted {amount - owed} X of trade, settled {account.settled_x}')
                account.settled_x = Decimal(0)
            elif cause == 'private':
                moves[tag] = amount - owed
            elif cause == 'aid':
                aid_x += amount - owed
            elif cause in LOAN_CAUSES:
                lent_x += amount - owed
            elif cause in COMPANY_CAUSES:
                company_x += amount - owed
            continue
        if shadow and kind == 'COR':                          # what all companies hold after the month's investment
            cash = Decimal(v[0])
            if cash < 0:
                failures.append(f'{where}: companies hold {cash} X')
            if company_cash is not None and cash - company_cash != -company_x:
                failures.append(f'{where}: company cash moved {cash - company_cash} X, countries posted {company_x}')
            company_cash, company_x = cash, Decimal(0)
            continue
        if shadow and kind == 'POOL':
            pools.append(v)
            continue
        if shadow and kind == 'CARRY':
            closing = tuple(map(Decimal, v))
            failures += check_pools(where, pools, moves, carry, closing, accounts)
            pools, moves, carry = [], {}, closing
            if aid_x:
                failures.append(f'{where}: aid received and paid differ by {aid_x} X')
            aid_x = Decimal(0)
            continue
        if shadow and kind == 'CLR':
            tag, amount = v
            if Decimal(amount) != accounts[tag].clearing_x:
                failures.append(f'{where}: {tag} wrote off {amount} of clearing, held {accounts[tag].clearing_x}')
            accounts[tag].clearing_x = Decimal(0)
            events.append(dict(country=tag, period=period, event='clearing_written_off', amount=Decimal(amount)))
            continue
        if shadow and kind == 'REM':
            for req in accounts[v[0]].orders.values():
                if req['src'] == 1:
                    req['qty'] = Decimal(0)
            continue
        if shadow and kind == 'STP':                          # stopped by the player's import controls
            req = accounts[v[0]].orders[int(v[1])]
            if req['src'] not in (1, 2):
                failures.append(f'{where}: import controls stopped request {v[1]}, which is not automatic')
            req['qty'] = Decimal(0)
            continue
        if shadow and kind == 'BAL':
            tag, event, rid, cash, held, armed, *canal = v
            accounts[tag].canal = canal == ['1']
            row, errors = accounts[tag].balance(where, Decimal(cash), Decimal(held))
            failures += errors
            row = dict(country=tag, period=period, event=EVENTS[int(event)], in_close=armed == '1', **row)
            if row['event'] == 'order':
                req = accounts[tag].orders[int(rid)]
                row.update(request=int(rid), source=SOURCES[req['src']], value_d=hold(req, accounts[tag].canal),
                           overcommitted=row['available_d'] <= 0)
                if row['overcommitted'] and req['src'] not in COMPULSORY and req['trm'] < 2:
                    failures.append(f'{where}: request {rid} accepted beyond the available cash {row["available_d"] + row["value_d"]}')
                if row.get('available_x', 1) <= 0 and not accounts[tag].issuer and req['src'] not in COMPULSORY and req['trm'] < 2:
                    failures.append(f'{where}: {tag} request {rid} accepted beyond the available reserves {row["available_x"] + row["value_d"]}')
            events.append(row)
            continue
        if shadow and kind == 'REJ':
            tag, seller, item, qty, price, prom, src, cash, held, armed, fx, held_x, issuer, *extra = v
            accounts[tag].canal = extra[1:] == ['1']
            row, errors = accounts[tag].balance(where, Decimal(cash), Decimal(held))
            failures += errors
            if Decimal(held_x) != row['held_x']:
                failures.append(f'{where}: the game holds {held_x} X for {tag}, the open requests {row["held_x"]}')
            value = bill(qty, price, 0)[0] + freight(qty, price, extra[0] if extra else 0, 0)[0]
            reason = ('cash' if row['available_d'] <= value else
                      'reserves' if Decimal(fx) - row['held_x'] <= value and Decimal(issuer) <= 0 else None)
            if reason is None:
                failures.append(f'{where}: {tag} refused an order of {value} it could pay')
            events.append(dict(reason=reason, posted_fx=Decimal(fx), country=tag, period=period, event='rejected', in_close=armed == '1',
                               source=SOURCES[int(src)], seller_id=int(seller), item=int(item), quantity=Decimal(qty),
                               value_d=value, promise=Decimal(prom), **row))
            continue
        if shadow and kind == 'ARM':
            req, left = requests[int(v[1])], Decimal(v[2])
            if req['src'] != 7:
                raise LogError(f'{where}: request {v[1]} holds units but is no arms contract')
            if 'shipped' in req:
                if left not in (req['lft'] - req['shipped'], 0):
                    failures.append(f'{where}: contract {v[1]} keeps {left} of {req["lft"]} after shipping {req["shipped"]}')
                if req['shipped'] == 0:
                    summary['arms_returned'] += req['lft'] - left
            else:
                summary['arms_contracts'] += 1
                summary['arms_on_credit'] += req['trm'] == 1
                summary['arms_as_aid'] += req['trm'] == 2
                summary['arms_joint'] += req['trm'] == 3
                summary['arms_signed'] += left
            req['lft'], req['shipped'] = left, Decimal(0)
            continue
        if shadow and kind == 'ARL':
            req, want = requests[int(v[1])], Decimal(0)
            want = trunc(trunc(trunc(req['batch'] * req['price']) * Decimal('.8')) / 1000)
            if req['trm'] != 1 or Decimal(v[2]) != want:
                failures.append(f'{where}: contract {v[1]} drew a loan of {v[2]}, expected {want}')
            summary['arms_credit_d'] += want
            continue
        if shadow and kind == 'ARJ':
            req, units = requests[int(v[1])], Decimal(v[2])
            if req['trm'] != 3 or not 0 <= units <= req['batch']:
                failures.append(f'{where}: contract {v[1]} took {units} of a batch of {req["batch"]} from the stockpile')
            if units:
                buyer, period_, arrived = allocated.pop(int(v[1]))
                if arrived > units:
                    allocated[int(v[1])] = buyer, period_, arrived - units
                req['due'] -= units
                req['dsp'] -= units
            summary['arms_joint_units'] += units
            continue
        if shadow and kind == 'ARE':
            req = requests[int(v[1])]
            want = trunc(trunc(req['lft'] * req['price']) / 1000)
            if req['trm'] != 3 or Decimal(v[2]) != want:
                failures.append(f'{where}: contract {v[1]} left a loan of {v[2]}, expected {want}')
            summary['arms_joint_debt_d'] += want
            continue
        if kind == 'ARF':
            paid = Decimal(v[1])
            if shadow and donor_freight != (v[0], -paid):
                failures.append(f'{where}: {v[0]} paid {paid} of aid freight without posting it')
            sea = sea[0] + paid, sea[1] + paid
            summary['aid_freight_d'] += paid
            donor_freight = None
            continue
        if shadow and kind == 'ARG':
            summary['gift_units'] += Decimal(v[3])
            summary['gift_units_taken'] += Decimal(v[4])
            summary['gift_bills_d'] += Decimal(v[5])
            continue
        if shadow and kind == 'ART':
            summary['aid_technical_d'] += Decimal(v[1])
            continue
        if shadow and kind == 'ARC':
            orders = accounts[v[0]].orders
            req = orders[int(v[1])]
            if req['src'] != 7 or req['lft']:
                failures.append(f'{where}: cancelled contract {v[1]} still holds units')
            if req['dsp'] > 0:
                req['qty'], req['cancelled'] = Decimal(0), True
            else:
                del orders[int(v[1])]
                closed.add(int(v[1]))
            continue
        if kind == 'ADD' and not shadow:
            requests[int(v[1])]['qty'] += Decimal(v[2])
            continue
        if shadow and kind in ('ADD', 'SUB', 'ALLOC'):
            buyer, rid, *amounts = v
            rid = int(rid)
            req = accounts[buyer].orders.get(rid)
            if not req:
                raise LogError(f'{where}: unknown open request {rid} for {buyer}')
            if kind == 'ADD':
                if req['src'] != 5 or req['dsp']:
                    raise LogError(f'{where}: units added to order {rid}, which is not a waiting manual one')
                req['qty'] += Decimal(amounts[0])
            elif kind == 'SUB':
                if req['src'] != 5:
                    raise LogError(f'{where}: non-manual reduction')
                req['qty'] -= 1
                if req['qty'] <= 0:
                    if req['dsp'] > 0:
                        req['cancelled'] = True
                    else:
                        del accounts[buyer].orders[rid]
                        closed.add(rid)
            else:
                qty, got, arrived, lost = map(Decimal, amounts[:4] if len(amounts) > 2 else (*amounts, amounts[1], 0))
                if len(amounts) > 2:
                    calm = (Decimal(0), 1)
                    sides = [danger.get(tag, calm) if danger_month == period else calm for tag in (buyer, amounts[4])]
                    want = at_sea(got, *sides) if req['rte'] > 1 and req['src'] != 7 else (got, Decimal(0), Decimal(0))
                    if req['src'] == 7 and lost == -1:
                        want = at_sea(got, *sides)
                    if want[1] == -1 and lost != -1 and not got:
                        want = got, lost, Decimal(0)              # closed for access before the port mattered
                    if (arrived, lost) != want[:2] or lost == -1 and got:
                        failures.append(f'{where}: request {rid} sent {got}, arrived {arrived}, lost {lost}, expected {want}')
                    premium = want[2]
                    summary['lost_at_sea'] += got - arrived
                    summary['stopped_without_port'] += lost == -1
                else:
                    premium = Decimal(0)
                if req['src'] == 1 and not qty or req['src'] == 6:      # a royalty row follows the state's output
                    req['qty'] = qty
                if qty != req['qty'] or not 0 <= got <= qty:
                    raise LogError(f'{where}: allocation outside request {rid}')
                if req['src'] == 7:
                    if got not in (0, min(req['qty'], req['lft'])) and req['trm'] != 3:
                        failures.append(f'{where}: contract {rid} shipped {got}, not its whole batch')
                    req['shipped'] = req['batch'] = got
                    summary['arms_shipped'] += got
                if got and rid in allocated:
                    failures.append(f'{where}: request {rid} allocated again before billing')
                if got:
                    allocated[rid] = (buyer, period, arrived)
                    req['due'] += arrived
                    req['dsp'] += got
                    req['prm'] += premium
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
                    if old.settled_x:
                        failures.append(f'{where}: {dead} vanished with {old.settled_x} X of trade unposted')
                    if old.orders or old.queued_x or old.cost or old.income or old.finance:
                        failures.append(f'{where}: {dead} kept open orders or unsettled amounts')
                    accounts[dead] = Account(liability_x=old.liability_x, clearing_x=old.clearing_x)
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
                code, buyer, seller, rid, item, due, resid, released, *sea_terms = v
                code, rid, due = int(Decimal(code)), int(Decimal(rid)), Decimal(due)
                sent, premium = map(Decimal, sea_terms or (due, 0))
                resid, released = Decimal(resid), Decimal(released)
                req = requests.get(rid)
                if code not in SUCCESSION or req is None:
                    raise LogError(f'{where}: unknown succession action {code} or request {rid}')
                name = SUCCESSION[code]
                if buyer != req['buyer'] or int(Decimal(item)) != req['item'] or resid != req['resid']:
                    failures.append(f'{where}: succession of request {rid} changed its terms')
                if dead not in (buyer, seller) or (code == 1) != (sent == 0) or (code == 5 and heir) \
                        or (code in (2, 3, 4) and not heir) \
                        or (code == 2 and (buyer != dead or seller == heir)) or (code == 3 and (seller != dead or buyer == heir)) \
                        or (code == 4 and heir not in (buyer, seller)):
                    failures.append(f'{where}: {name} request {rid} does not follow from {dead} -> {heir}')
                if released > req['prom']:
                    failures.append(f'{where}: released {released} of promise {req["prom"]}')
                req['prom'] -= released
                if shadow:
                    unbilled = allocated.get(rid, (None, None, Decimal(0)))[2]
                    if due != unbilled or (due, sent, premium) != (req['due'], req['dsp'], req['prm']):
                        failures.append(f'{where}: request {rid} succeeded with {due} unbilled, allocated {unbilled}')
                value = bill(due + premium, req['price'], req['resid'])[0] if sent else Decimal(0)
                summary[name] += 1
                summary[name + '_d'] += value
                successions.append(dict(country=buyer, period=period, request=rid, succession=name, seller=seller,
                                        quantity=due, value_d=value, heir=heir))
                if code in (2, 3):
                    req['qty'], req['due'], req['dsp'], req['prm'] = Decimal(0), due, sent, premium
                    if code == 2:
                        req['buyer'] = heir
                        if shadow:
                            accounts[heir].orders[rid] = accounts[buyer].orders.pop(rid, req)
                            if rid in allocated:
                                allocated[rid] = (heir,) + allocated[rid][1:]
                else:
                    closed.add(rid)
                    allocated.pop(rid, None)
                    req['due'] = req['dsp'] = req['prm'] = Decimal(0)
                    if shadow:
                        accounts[buyer].orders.pop(rid, None)
            else:
                failures.append(f'{where}: unknown succession row {act}')
            continue
        if kind == 'SEA':
            if danger_month != period:
                danger, danger_month = {}, period
            danger[v[0]] = Decimal(v[1]), int(v[2])
            summary['countries_threatened'] += Decimal(v[1]) > 0
            continue
        if kind == 'FRT':
            tag, d, x, convoys = v
            payout.append((tag, Decimal(d), Decimal(x), Decimal(convoys)))
            pending[tag] += Decimal(d)
            summary['sea_freight_paid_out'] += Decimal(d)
            if shadow:
                accounts[tag].queued_x += Decimal(x)
            continue
        if kind == 'FRC':
            closing = tuple(map(Decimal, v[:2]))
            failures += check_freight_pool(where, payout, sea if shadow else (sea[0], sum((r[2] for r in payout), closing[1])),
                                           closing, Decimal(v[2]))
            sea, payout = closing, []
            continue
        if kind == 'REQ':
            buyer, rid, seller, item, qty, price, prom, src, armed, *terms = v
            rid = int(Decimal(rid))
            if rid in requests or rid in closed:
                failures.append(f'{where}: request {rid} submitted twice')
            requests[rid] = dict(buyer=buyer, item=int(Decimal(item)), qty=Decimal(qty), price=Decimal(price),
                                 prom=Decimal(prom), resid=Decimal(0), due=Decimal(0), dsp=Decimal(0), prm=Decimal(0), rte=int(terms[0]) if terms else 2,
                                 frt=Decimal(terms[1]) if terms else Decimal(0), frs=Decimal(0), src=int(src), lft=Decimal(0),
                                 trm=int(terms[2]) if len(terms) > 2 else 0)
            if terms:
                summary['land_orders' if terms[0] == '1' else 'sea_orders'] += 1
            summary['requests'] += 1
            if shadow:
                if int(src) not in range(1, 8):
                    raise LogError(f'{where}: unknown settlement terms {src}')
                accounts[buyer].orders[rid] = requests[rid]
        elif kind == 'LEG':
            buyer, seller, rid, item, got, post, resid, released, reason, *terms = v
            rate, carried, frs = map(Decimal, terms[:3] or (0, 0, 0))
            land = False
            rid, got, post, resid = int(Decimal(rid)), Decimal(got), Decimal(post), Decimal(resid)
            sent, premium = map(Decimal, terms[3:] or (got, 0))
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
                # A royalty row's quantity follows the state's output each month, so its REQ quantity is no bound.
                cap = sent if req['src'] == 6 else req['qty'] or req['dsp']
                if not 0 <= got <= sent <= cap or not 0 <= premium <= got / 4 or premium and req['rte'] == 1:
                    failures.append(f'{where}: attributed {got} of {sent} with premium {premium} outside 0..{cap}')
                if shadow and sent and (sent, premium) != (req['dsp'], req['prm']):
                    failures.append(f'{where}: billed {sent} dispatched with premium {premium}, allocated {req["dsp"]} and {req["prm"]}')
                want = bill(got + premium, req['price'], req['resid']) if sent > 0 else (Decimal(0), req['resid'])
                if (post, resid) != want:
                    failures.append(f'{where}: posted {post} carry {resid}, expected {want[0]} carry {want[1]}')
                want = freight(sent, req['price'], rate, req['frs']) if sent > 0 else (Decimal(0), req['frs'])
                if (carried, frs) != want or rate not in (req['frt'], rate_now(req, True)):
                    failures.append(f'{where}: freight {carried} carry {frs} at {rate}, expected {want[0]} carry {want[1]} at {req["frt"]}')
                req['resid'], req['frs'] = resid, frs
                land = req['rte'] == 1
                if released > req['prom']:
                    failures.append(f'{where}: released {released} of promise {req["prom"]}')
                req['prom'] -= released
                if reason and req['prom'] > 0:
                    failures.append(f'{where}: request {rid} closed holding promise {req["prom"]}')
                req['due'] = req['dsp'] = req['prm'] = Decimal(0)
                summary['premium_d_x_1000'] += premium * req['price']
            if reason not in REASONS:
                failures.append(f'{where}: unknown close reason {reason}')
            if reason == 2 and sent:
                failures.append(f'{where}: closed for no receipt after receiving {got}')
            if reason == 4 and (not sent and not (req and req['trm'] == 3) or req and (req['lft'] if req['src'] == 7 else req['qty'])):
                failures.append(f'{where}: terminal close of an open order or without billing')
            if shadow and reason and req and req.get('cancelled'):
                events.append(dict(country=buyer, period=period, event='cancelled_billed', request=rid, value_d=post + carried,
                                   reason=REASONS[reason]))
            if reason:
                closed.add(rid)
                summary['closed_' + REASONS[reason].replace(' ', '_')] += 1
            free = req is not None and req.get('src') == 4
            if land:
                pending[seller] += carried
            else:
                sea = sea[0] + carried, sea[1] + (0 if free else carried)
            pending[seller] += post
            if shadow and req:
                account = accounts[buyer]
                account.cost += post + carried
                delivered = allocated.pop(rid, None)
                if delivered and reason in (1, 5) and not sent:
                    interrupted.append(dict(country=buyer, period=delivered[1], request=rid, unbilled=delivered[2],
                                            **{'access_lost' if reason == 1 else 'seller_gone': period}))
                elif got != (delivered[2] if delivered else 0):
                    failures.append(f'{where}: request {rid} allocation and billing differ')
                if req['src'] != 4:
                    account.paid_x += post + carried
                    accounts[seller].queued_x += post + (carried if land else 0)
                if reason:
                    account.orders.pop(rid, None)
            summary['legs'] += 1
            summary['attributed'] += got
            summary['buyer_debits'] += post + carried
            summary['land_freight' if land else 'sea_freight'] += carried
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
    if summary['arms_signed'] != (summary['arms_shipped'] + summary['arms_returned']
                                  + sum(r['lft'] for r in requests.values())):
        failures.append('units signed for do not equal units shipped, returned and still held')
    summary['pending_receivable'] = sum(pending.values(), Decimal(0))
    summary['freight_pool'] = sea[0]
    if summary['buyer_debits'] + summary['aid_freight_d'] != (summary['seller_receipts'] + summary['pending_receivable']
                                   + summary['written_off_receivable'] + summary['freight_pool']):
        failures.append('buyer debits do not equal seller receipts plus pending and written-off receivables')
    if shadow:
        if not ledger:
            raise LogError('no finance closes')
        for tag, account in accounts.items():
            if account.finance or account.cost or account.income:
                failures.append(f'{tag}: incomplete finance close')
        paid = sum(row['paid_x'] for row in ledger)
        collected = sum(row['received_x'] for row in ledger)
        if paid + summary['aid_freight_d'] != collected + sum(account.queued_x for account in accounts.values()) + written_x + sea[1]:
            failures.append('commercial X debits do not equal receipts plus pending and written-off X')
        if lent_x:
            failures.append(f'loan X differs by {lent_x} between borrowers, lenders and institutions')
        last = max(row['period'] for row in ledger)
        ledger.extend(interrupted)
        ledger.extend(successions)
        ledger.extend(events)
        for rid, (buyer, period, got) in allocated.items():
            ledger.append(dict(country=buyer, period=period, request=rid, unbilled=got,
                               overdue=period < last))
        summary['pending_allocations'] = len(allocated)
    return dict(summary), failures


def commitments(ledger):
    """Count over-commitment, rejection, bills after cancellation, shortfalls and FX causes in one replayed lineage."""
    out = {}
    orders = [r for r in ledger if r.get('event') == 'order']
    rejected = [r for r in ledger if r.get('event') == 'rejected']
    closes = [r for r in ledger if 'posted_x' in r and 'event' not in r]
    for source in SOURCES.values():
        mine = [r for r in orders if r['source'] == source]
        over = [r for r in mine if r['overcommitted']]
        refused = [r for r in rejected if r['source'] == source]
        out[source] = dict(orders=len(mine), value_d=sum((r['value_d'] for r in mine), Decimal(0)),
                           overcommitted=len(over), overcommitted_d=sum((r['value_d'] for r in over), Decimal(0)),
                           overcommitted_countries=sorted({r['country'] for r in over}),
                           rejections=len(refused),
                           rejections_by_reason={k: sum(r['reason'] == k for r in refused) for k in ('cash', 'reserves')},
                           rejected_buyer_item_months=len({(r['country'], r['period'], r['item']) for r in refused}),
                           rejected_countries=len({r['country'] for r in refused}),
                           refused_promise=sum((r['promise'] for r in refused), Decimal(0)))
    billed = [r for r in ledger if r.get('event') == 'cancelled_billed']
    out['cancelled_billed'] = dict(requests=len(billed), value_d=sum((r['value_d'] for r in billed), Decimal(0)))
    last, short = {}, []
    for r in closes:
        before = last.get(r['country'])
        if r['shortfall_d']:
            covered = before is not None and before['available_d'] >= 0
            short.append(dict(country=r['country'], period=r['period'], bill_d=r['paid_d'], opening_d=r['opening_d'],
                              shortfall_d=r['shortfall_d'], draw_d=r['draw_d'], off_cycle_d=r['off_cycle_d'],
                              covered_at_last_close=covered))
        last[r['country']] = r
    out['closes'] = dict(
        count=len(closes), trade_bills_d=sum((r['paid_d'] for r in closes), Decimal(0)),
        with_trade_bill=sum(r['paid_d'] > 0 for r in closes), trade_shortfalls=len(short),
        shortfall_d=sum((r['shortfall_d'] for r in short), Decimal(0)),
        shortfalls_covered_at_last_close=sum(r['covered_at_last_close'] for r in short),
        negative_available_d=sum(r['available_d'] < 0 for r in closes),
        negative_available_x=sum(r['available_x'] < 0 for r in closes),
        lowest_available_x=min((r['available_x'], r['country'], r['period']) for r in closes))
    causes = defaultdict(Decimal)
    for r in closes:
        causes['intervention'] -= r['intervention_x']
        causes['trade_paid'] -= r['paid_x']
        causes['trade_received'] += r['received_x']
        for cause, amount in r['named_x'].items():
            if cause != 'trade':
                causes[cause] += amount
        causes['unexplained'] += r['unexplained_x']
    out['fx_by_cause'] = dict(causes)
    out['shortfalls'] = short
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    c = sub.add_parser('check', help='reconcile CWIC_TR1 rows in one lineage, oldest log first')
    c.add_argument('logs', nargs='+')
    c.add_argument('--allow-unseen', action='store_true', help='accept legs for requests submitted before the logs')
    l = sub.add_parser('ledger', help='emit shadow D/X balances as JSON lines from a complete recorder lineage')
    l.add_argument('logs', nargs='+')
    m = sub.add_parser('commitments', help='summarise held and available balances of a complete recorder lineage')
    m.add_argument('logs', nargs='+')
    args = parser.parse_args()
    try:
        ledger = None if args.command == 'check' else []
        summary, failures = check(args.logs, getattr(args, 'allow_unseen', False), ledger)
    except (ValueError, ArithmeticError, IndexError) as exc:
        print(exc)
        return 2
    if ledger is not None:
        if failures:
            print('\n'.join(failures), file=sys.stderr)
            return 1
        if args.command == 'commitments':
            print(json.dumps(commitments(ledger), default=str, indent=1))
            return 0
        for row in ledger:
            print(json.dumps(row, default=str))
        return 0
    for key, value in sorted(summary.items()):
        print(f'{key}: {value}')
    print('\n'.join(failures) or 'trade settlement OK')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
