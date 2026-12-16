"""Offline comparison fixtures for the proposed D2-D4 contract rules."""

from copy import deepcopy
from decimal import Decimal
import unittest


D = Decimal
ZERO = D('0')


def allocate_scarce(available, requests):
    """Allocate one equal-priority pool, returning units by stable request ID."""
    result = {request_id: 0 for _, request_id, _, _ in requests}
    active = [r for r in requests if r[2] > 0 and r[3] <= available]
    while active:
        total = sum(r[2] for r in active)
        if total <= available:
            result.update({r[1]: r[2] for r in active})
            break
        shares = [(r, divmod(available * r[2], total)) for r in active]
        allocations = {r[1]: share[0] for r, share in shares}
        remainder = available - sum(allocations.values())
        ranked = sorted(shares, key=lambda pair: (-pair[1][1], pair[0][0], pair[0][1]))
        for r, _ in ranked[:remainder]:
            allocations[r[1]] += 1
        failed = {r[1] for r in active if allocations[r[1]] < r[3]}
        if not failed:
            result.update(allocations)
            break
        active = [r for r in active if r[1] not in failed]
    return result


class Sale:
    """Small independent ledger for one proposed public shipment, not a market."""

    def __init__(self, domestic, fx, stock, price, freight=ZERO, premium=ZERO):
        self.domestic, self.fx, self.stock = domestic, fx, stock
        self.price, self.freight, self.premium = price, freight, premium
        self.held_d = self.held_x = ZERO
        self.held_stock = self.dispatched = self.arrived = self.applied = 0
        self.paid = {'seller': ZERO, 'carrier': ZERO, 'insurer': ZERO}
        self.blocked = ZERO
        self.receipts = set()
        self.accepted = False
        self.finished = False

    def reserve(self, quantity, minimum=1, partial=True):
        if self.accepted or self.price is None or self.price <= 0:
            return 0
        for count in range(min(quantity, self.stock), 0, -1):
            cost = count * (self.price + self.freight) + self.premium
            if count >= minimum and (partial or count == quantity) and cost <= self.fx and cost * 2 <= self.domestic:
                self.held_x, self.held_d, self.held_stock = cost, cost * 2, count
                self.accepted = True
                return count
        return 0

    def dispatch(self, quantity):
        if quantity > self.held_stock:
            raise ValueError('stock is already reserved or dispatched')
        self.held_stock -= quantity
        self.stock -= quantity
        self.dispatched += quantity

    def receive(self, quantity):
        if quantity > self.dispatched - self.arrived:
            raise ValueError('arrival exceeds dispatch')
        self.arrived += quantity

    def apply(self, receipt):
        if receipt not in self.receipts:
            self.applied += self.arrived - self.applied
            self.receipts.add(receipt)

    def settle(self, restricted=False):
        if self.finished:
            return
        amounts = {'seller': self.arrived * self.price,
                   'carrier': self.dispatched * self.freight,
                   'insurer': self.premium}
        total = sum(amounts.values(), ZERO)
        if restricted:
            self.blocked = total
            return
        self.fx -= total
        self.domestic -= total * 2
        self.paid = amounts
        self.held_d = self.held_x = ZERO
        self.held_stock = 0
        self.blocked = ZERO
        self.finished = True


def clearing_order(requested, price, ceiling, debit, credit, partial):
    affordable = min(requested, int((ceiling - debit) // price))
    quantity = affordable if partial or affordable == requested else 0
    amount = quantity * price
    return quantity, debit + amount, credit + amount


def invoice_incidence(invoice, rate, public_share, donor=False):
    if donor:
        return ZERO, ZERO, invoice, ZERO
    return (invoice * (1 - public_share) * rate,
            invoice * public_share * rate, ZERO, invoice)


class Advance:
    def __init__(self, paid):
        self.paid = paid
        self.applied = ZERO
        self.refunded = ZERO
        self.closed = False

    def cancel(self, earned, penalty=ZERO):
        if self.closed:
            return
        if earned < 0 or penalty < 0 or earned + penalty > self.paid:
            raise ValueError('refund exceeds unused advance')
        self.applied = earned
        self.refunded = self.paid - earned - penalty
        self.closed = True


class Credit:
    def __init__(self, invoice, deposit):
        self.cash = deposit
        self.principal = invoice - deposit
        self.posted = set()

    def pay(self, reference, amount, available):
        if reference in self.posted or amount > available:
            return
        if amount > self.principal:
            raise ValueError('repayment exceeds principal')
        self.principal -= amount
        self.cash += amount
        self.posted.add(reference)


class ContractCases(unittest.TestCase):
    def sale(self):
        return Sale(D('5'), D('2'), 8, D('.100'), D('.020'), D('.040'))

    def test_commercial_sale_holds_and_balanced_postings(self):
        sale = self.sale()
        self.assertEqual(sale.reserve(8), 8)
        self.assertEqual((sale.held_d, sale.held_x), (D('2'), D('1')))
        self.assertEqual((sale.domestic - sale.held_d, sale.fx - sale.held_x), (D('3'), D('1')))
        sale.dispatch(8)
        sale.receive(8)
        sale.apply('receipt')
        sale.settle()
        self.assertEqual(sale.paid, {'seller': D('.800'), 'carrier': D('.160'), 'insurer': D('.040')})
        self.assertEqual(sale.paid['seller'] * 3, D('2.400'))
        self.assertEqual((sale.domestic, sale.fx, sale.stock, sale.applied), (D('3'), D('1'), 0, 8))
        self.assertEqual(D('2') - sale.fx, sum(sale.paid.values()))
        sale.apply('receipt')
        sale.settle()
        self.assertEqual((sale.applied, sale.fx), (8, D('1')))

    def test_partial_loss_releases_unused_holds(self):
        sale = self.sale()
        sale.reserve(8)
        sale.dispatch(6)
        sale.receive(5)
        sale.apply('arrival')
        sale.settle()
        self.assertEqual((sale.stock, sale.applied), (2, 5))
        self.assertEqual(sale.paid, {'seller': D('.500'), 'carrier': D('.120'), 'insurer': D('.040')})
        self.assertEqual((D('2') - sale.fx, D('5') - sale.domestic), (D('.660'), D('1.320')))
        self.assertEqual((D('1') - sum(sale.paid.values()), D('2') - (D('5') - sale.domestic)), (D('.340'), D('.680')))
        self.assertEqual((sale.held_stock, sale.held_x, sale.held_d), (0, ZERO, ZERO))

    def test_budget_partial_consent_and_insufficient_funds(self):
        for domestic, fx, consent, expected in [(D('.55'), D('1'), True, 2), (D('.55'), D('1'), False, 0), (D('5'), D('.05'), True, 0), (ZERO, ZERO, True, 0)]:
            with self.subTest(domestic=domestic, fx=fx, consent=consent):
                sale = Sale(domestic, fx, 3, D('.100'))
                self.assertEqual(sale.reserve(3, partial=consent), expected)
                self.assertEqual((sale.held_d, sale.held_x), (D('.200') * expected, D('.100') * expected))
                self.assertEqual((sale.domestic, sale.fx, sale.stock), (domestic, fx, 3))

    def test_rivals_and_minimum_reallocation_ignore_registration_order(self):
        requests = [('A', 'a', 4, 1), ('B', 'b', 4, 1)]
        for order in (requests, list(reversed(requests))):
            self.assertEqual(allocate_scarce(5, order), {'a': 3, 'b': 2})
        self.assertEqual(allocate_scarce(5, [('A', 'a', 4, 4), ('B', 'b', 4, 1)]), {'a': 0, 'b': 4})
        self.assertEqual(allocate_scarce(3, [('A', 'a', 4, 4), ('B', 'b', 4, 1)]), {'a': 0, 'b': 3})

    def test_clearing_ceiling_does_not_move_fx(self):
        self.assertEqual(clearing_order(3, D('1'), D('10'), D('8'), D('8'), True),
                         (2, D('10'), D('10')))
        self.assertEqual(clearing_order(3, D('1'), D('10'), D('8'), D('8'), False),
                         (0, D('8'), D('8')))

    def test_advance_refund_is_limited_and_idempotent(self):
        advance = Advance(D('1'))
        earned = advance.paid / 10 * 4
        advance.cancel(earned)
        self.assertEqual((advance.applied, advance.refunded), (D('.400'), D('.600')))
        advance = deepcopy(advance)
        advance.cancel(D('0'))
        self.assertEqual((advance.applied, advance.refunded), (D('.400'), D('.600')))
        with self.assertRaises(ValueError):
            Advance(D('1')).cancel(D('.8'), D('.3'))

    def test_mixed_payer_and_external_donor(self):
        self.assertEqual(invoice_incidence(D('1'), D('2'), D('.25')),
                         (D('1.500'), D('.500'), ZERO, D('1')))
        self.assertEqual(invoice_incidence(D('1'), D('2'), D('.25'), donor=True),
                         (ZERO, ZERO, D('1'), ZERO))

    def test_credit_deposit_and_single_principal_payment(self):
        invoice = D('4')
        credit = Credit(invoice, invoice * D('.25'))
        self.assertEqual((credit.cash, credit.principal), (D('1'), D('3')))
        due = credit.principal / 12
        credit.pay(1, due, ZERO)
        self.assertEqual((credit.cash, credit.principal), (D('1'), D('3')))
        for month in range(1, 13):
            credit.pay(month, due, invoice)
            credit.pay(month, due, invoice)
            self.assertEqual(credit.principal, D('3') - month * D('.250'))
            self.assertEqual(credit.cash + credit.principal, invoice)
        with self.assertRaises(ValueError):
            credit.pay('excess', due, invoice)

    def test_blocked_earned_claim_and_missing_consideration(self):
        sale = self.sale()
        sale.reserve(8)
        sale.dispatch(6)
        sale.receive(5)
        sale.settle(restricted=True)
        self.assertEqual((sale.blocked, sale.fx, sum(sale.paid.values())), (D('.660'), D('2'), ZERO))
        sale.settle()
        self.assertEqual((sale.blocked, sale.fx), (ZERO, D('1.340')))
        for price in (None, ZERO, D('-.1')):
            missing = Sale(D('5'), D('2'), 8, price)
            self.assertEqual(missing.reserve(8), 0)
            self.assertEqual((missing.held_stock, missing.held_x), (0, ZERO))

    def test_reserved_stock_cannot_be_reused(self):
        sale = self.sale()
        self.assertEqual(sale.reserve(8), 8)
        self.assertEqual(sale.reserve(8), 0)
        sale.dispatch(8)
        with self.assertRaises(ValueError):
            sale.dispatch(1)
        self.assertEqual(sale.stock, 0)


if __name__ == '__main__':
    unittest.main()
