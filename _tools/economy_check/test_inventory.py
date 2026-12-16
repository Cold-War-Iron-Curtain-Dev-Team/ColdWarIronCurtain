"""Offline B19/B20 evidence and a separate, hypothetical D2 comparison.

These are accounting fixtures, not an implementation of physical delivery or a
proof that scripted inventory can return to native production. Historical cash
is deliberately not rounded to the proposed settlement tick.
"""

import json
import unittest
from decimal import Decimal as D

from test_contracts import allocate_scarce


PRICE = D('0.01')


def reserve_once(available, reservations, reservation_id, quantity):
    if reservation_id in reservations:
        return available
    reserved = min(available, quantity)
    reservations[reservation_id] = reserved
    return available - reserved


def apply_once(inventory, applications, application_id, requested):
    """Record an actual consumer application, not a claim or a receipt."""
    if application_id in applications:
        return inventory, D('0')
    used = min(inventory, requested)
    applications[application_id] = used
    return inventory - used, used


def settle_once(postings, payment_id, applied):
    if payment_id in postings:
        return D('0')
    amount = applied * PRICE
    postings[payment_id] = amount
    return amount


class HistoricalInventoryTests(unittest.TestCase):
    def test_b19_exclusive_claim_interruption_and_reload(self):
        # Registration order and price changed together in the original runs.
        for order, paid in ((('SGP', 'KUW'), False), (('KUW', 'SGP'), True)):
            with self.subTest(order=order, paid=paid):
                applications, postings = {}, {}
                cash = D('0')
                winner = min(order)
                self.assertEqual(winner, 'KUW')
                kuw_output = (0, 2, 0, 2)
                remainders = []
                for close, units in zip(('June', 'July', 'August', 'September'), kuw_output):
                    # August was interrupted before dispatch. Other closes use a
                    # fresh capped offer; B19 did not prove reusable stock.
                    dispatched = D('0') if close == 'August' else D('1')
                    receipts = {tag: dispatched if tag == winner else D('0') for tag in order}
                    self.assertEqual(receipts['SGP'], 0)
                    inventory, used = apply_once(receipts['KUW'], applications, close, D(units) * D('0.03'))
                    remainders.append(None if close == 'August' else inventory)
                    if paid and used:
                        cash += settle_once(postings, close + ':KUW', used)
                        cash += settle_once(postings, close + ':KUW', used)
                    self.assertEqual(cash, (
                        D('.00060') if close in ('July', 'August') else
                        D('.00120') if close == 'September' else D('0')
                    ) if paid else D('0'))
                    if close == 'August':
                        # Persist the actual saved identities and values across reload.
                        state = json.loads(json.dumps({
                            'applications': {k: str(v) for k, v in applications.items()},
                            'postings': {k: str(v) for k, v in postings.items()},
                        }))
                        applications = {k: D(v) for k, v in state['applications'].items()}
                        postings = {k: D(v) for k, v in state['postings'].items()}
                self.assertEqual(remainders, [D('1'), D('.94'), None, D('.94')])
                self.assertEqual(sum(applications.values()), D('.12'))
                self.assertEqual(cash, D('.00120') if paid else D('0'))
                self.assertEqual(sum(postings.values()), cash)
                if paid:
                    self.assertEqual(settle_once(postings, 'September:KUW', D('.06')), D('0'))

    def test_b20_shared_lot_both_registration_orders(self):
        for order in (('SGP', 'KUW'), ('KUW', 'SGP')):
            with self.subTest(order=order):
                origin_open, domestic_hold = D('9868'), D('0')
                reservations = {}
                origin_after_dispatch = reserve_once(origin_open, reservations, 'june-lot', D('1'))
                origin_after_dispatch = reserve_once(origin_after_dispatch, reservations, 'june-lot', D('1'))
                dispatch = reservations['june-lot']
                self.assertEqual(origin_after_dispatch, D('9867'))
                self.assertEqual(dispatch, D('1'))
                inventory = dispatch  # seller-owned custody, not native return
                applications, postings = {}, {}
                totals = {'SGP': D('0'), 'KUW': D('0')}
                for close, expected_inventory in (('June', D('1')), ('July', D('.79')), ('August', D('.58'))):
                    # Requests are claims; they do not deplete stock before application.
                    claims = {'SGP': D('5') * D('.03'), 'KUW': D('2') * D('.03')}
                    self.assertLessEqual(sum(claims.values()), inventory)
                    for buyer in order:
                        key = close + ':' + buyer
                        recipe = D('0') if close == 'June' else claims[buyer]
                        inventory, used = apply_once(inventory, applications, key, recipe)
                        domestic_hold += recipe - used
                        totals[buyer] += settle_once(postings, key, used)
                        totals[buyer] += settle_once(postings, key, used)
                        inventory, duplicate = apply_once(inventory, applications, key, claims[buyer])
                        self.assertEqual(duplicate, D('0'))
                    self.assertEqual(inventory, expected_inventory)
                    self.assertEqual(sum(postings[k] for k in postings if k.startswith(close)),
                                     D('0') if close == 'June' else D('.00210'))
                    self.assertEqual(inventory + sum(applications.values()), dispatch)
                self.assertEqual(domestic_hold, D('0'))
                self.assertEqual(totals, {'SGP': D('.00300'), 'KUW': D('.00120')})
                self.assertEqual(sum(totals.values()), D('.00420'))
                self.assertEqual(sum(postings.values()), D('.00420'))
                # No later dispatch or automatic return of the remaining custody.
                self.assertEqual(origin_after_dispatch, D('9867'))
                self.assertEqual(inventory, D('.58'))
                # Control has no dispatch, buyer receipt or cash transfer.
                control, used = apply_once(D('0'), {}, 'control', sum(claims.values()))
                self.assertEqual((control, settle_once({}, 'control', used)), (0, 0))
                self.assertEqual([D(n) * D('.04') for n in (719, 720, 720)],
                                 [D('28.76'), D('28.80'), D('28.80')])


class ProposedScarcityComparisonTests(unittest.TestCase):
    def test_equal_priority_pro_rata_interruption_and_retry(self):
        # Hypothetical D2 comparison in hundredths of one steel unit, not a
        # historical B20 result or an approved fractional allocation policy.
        claims = [('SGP', 's', 15, 0), ('KUW', 'k', 6, 0)]
        for ordered in (claims, list(reversed(claims))):
            with self.subTest(order=ordered):
                allocation = allocate_scarce(12, ordered)
                self.assertEqual(allocation, {'s': 9, 'k': 3})
                inventory = D('.12')
                applications, postings = {}, {}
                # Interruption before application is neither a receipt nor a payment.
                self.assertEqual(inventory, D('.12'))
                self.assertEqual(postings, {})
                for index, (buyer, request_id, _, _) in enumerate(ordered):
                    amount = D(allocation[request_id]) / 100
                    inventory, used = apply_once(inventory, applications, request_id, amount)
                    self.assertEqual(used, amount)
                    settle_once(postings, 'batch:' + buyer, used)
                    if index == 0:
                        # Persist midway through the close, then retry the completed leg.
                        state = json.loads(json.dumps({
                            'inventory': str(inventory),
                            'applications': {k: str(v) for k, v in applications.items()},
                            'postings': {k: str(v) for k, v in postings.items()},
                        }))
                        inventory = D(state['inventory'])
                        applications = {k: D(v) for k, v in state['applications'].items()}
                        postings = {k: D(v) for k, v in state['postings'].items()}
                        inventory, repeated = apply_once(inventory, applications, request_id, amount)
                        self.assertEqual(repeated, D('0'))
                        self.assertEqual(settle_once(postings, 'batch:' + buyer, amount), D('0'))
                self.assertEqual(inventory, D('0'))
                self.assertEqual(sum(applications.values()), D('.12'))
                self.assertEqual(sum(postings.values()), D('.0012'))
                state = json.loads(json.dumps({
                    'applications': {k: str(v) for k, v in applications.items()},
                    'postings': {k: str(v) for k, v in postings.items()},
                }))
                applications = {k: D(v) for k, v in state['applications'].items()}
                postings = {k: D(v) for k, v in state['postings'].items()}
                for buyer, request_id, _, _ in ordered:
                    inventory, used = apply_once(inventory, applications, request_id, D('.15'))
                    self.assertEqual(used, D('0'))
                    self.assertEqual(settle_once(postings, 'batch:' + buyer, applications[request_id]), D('0'))
                inventory, extra = apply_once(inventory, applications, 'new-claim', D('.01'))
                self.assertEqual(extra, D('0'))
                self.assertEqual(inventory, D('0'))
                self.assertEqual(sum(postings.values()), D('.0012'))


if __name__ == '__main__':
    unittest.main()
