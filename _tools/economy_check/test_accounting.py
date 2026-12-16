"""Offline A1-A3 accounting examples; these do not prove engine precision."""

import unittest
from decimal import Decimal, ROUND_HALF_UP


D = Decimal
TICK = D('0.001')


def settlement(amount, residual=D('0')):
    """One proposed payable leg, retaining its signed sub-tick difference."""
    exact = amount + residual
    posted = exact.quantize(TICK, rounding=ROUND_HALF_UP)
    return posted, exact - posted


def quote(quantity, price_x, rate_d_per_x):
    if price_x is None or price_x <= 0 or rate_d_per_x is None or rate_d_per_x <= 0:
        raise ValueError('commercial quote requires positive price and exchange rate')
    invoice, _ = settlement(quantity * price_x)
    domestic, _ = settlement(invoice * rate_d_per_x)
    if invoice <= 0 or domestic <= 0:
        raise ValueError('commercial legs must each reach a settlement tick')
    return invoice, domestic


def funded_payment(requested, available):
    funded = min(requested, max(D('0'), available))
    return funded, requested - funded


class AccountingStandardTests(unittest.TestCase):
    def test_annual_output_monthly_base_and_independent_currencies(self):
        annual_real = D('19823.89566')  # observed 1980 USA, not a cash stock
        self.assertEqual(annual_real / 12, D('1651.991305'))
        self.assertEqual(annual_real / 12 * D('1.2') * D('1.5'), D('2973.5843490'))
        invoice_x, buyer_d = quote(D('8'), D('0.1'), D('2'))
        seller_d = settlement(invoice_x * D('3'))[0]
        self.assertEqual((invoice_x, buyer_d, seller_d), (D('.800'), D('1.600'), D('2.400')))
        self.assertEqual(buyer_d / D('2'), invoice_x)
        self.assertEqual(seller_d / D('3'), invoice_x)

    def test_small_and_large_signed_round_trips(self):
        for magnitude in ('.00001', '.0005', '.001', '.3334', '.16799', '19823.89566', '50000'):
            for sign in (1, -1):
                amount = D(magnitude) * sign
                posted, residual = settlement(amount)
                reverse, remainder = settlement(-amount, residual)
                self.assertEqual((posted + reverse, remainder), (0, 0))

    def test_holds_do_not_post_and_shocks_can_make_free_negative(self):
        cash, cash_hold = D('10'), D('4')
        fx, fx_hold = D('5'), D('2')
        self.assertEqual((cash - cash_hold, fx - fx_hold), (D('6'), D('3')))
        cash -= D('8')  # mandatory shock; the hold remains open
        self.assertEqual((cash, cash - cash_hold), (D('2'), D('-2')))
        self.assertEqual(funded_payment(D('1'), cash - cash_hold), (D('0'), D('1')))
        self.assertEqual(funded_payment(D('4'), fx - fx_hold), (D('3'), D('1')))

    def test_closing_stocks_cash_interest_and_principal(self):
        opening_cash, opening_debt, opening_fx = D('100'), D('80'), D('10')
        operating_receipts, operating_outlays = D('20'), D('12')
        draw, principal_repaid, interest, writeoff = D('5'), D('8'), D('2'), D('3')
        closing_cash = opening_cash + operating_receipts - operating_outlays + draw - principal_repaid - interest
        closing_debt = opening_debt + draw - principal_repaid - writeoff
        closing_fx = opening_fx + D('1') - D('4')
        self.assertEqual((closing_cash, closing_debt, closing_fx), (D('103'), D('74'), D('7')))
        self.assertEqual((operating_receipts - operating_outlays) - principal_repaid - interest, D('-2'))
        # Write-off is not a cash payment; interest is not principal repayment.
        self.assertEqual(opening_cash + D('8') + draw - principal_repaid - interest, closing_cash)

    def test_printing_does_not_fund_external_payment(self):
        cash, reserves = D('5'), D('0')
        cash += D('15')  # documented large domestic issue
        funded, unpaid = funded_payment(D('1'), reserves)
        self.assertEqual((cash, reserves - funded, unpaid), (D('20'), D('0'), D('1')))
        self.assertEqual(funded_payment(D('3'), D('2')), (D('2'), D('1')))

    def test_peg_drain_phase_one_examples(self):
        request = D('40') * max(D('.011') - D('.001'), D('0')) + D('8') * D('.10')
        self.assertEqual(request, D('1.2'))
        for opening, closing, unfunded in [(D('10'), D('8.8'), D('0')),
                                          (D('.5'), D('0'), D('.7'))]:
            with self.subTest(opening=opening):
                paid, gap = funded_payment(request, opening)
                self.assertEqual((opening - paid, gap), (closing, unfunded))
                self.assertEqual(paid + gap, request)

    def test_legacy_import_cap_example_is_not_bilateral_settlement(self):
        # Phase 1 legacy valuation, not proposed tick settlement.
        quantity, base_price, sold_ratio, monthly_gdp = D('8'), D('100'), D('.5'), D('2')
        buyer_bill = quantity * base_price / 1000
        seller_imputed = quantity * sold_ratio * base_price / 1000
        cap = monthly_gdp * D('.30')
        charged = min(buyer_bill, cap)
        self.assertEqual((buyer_bill, charged, buyer_bill - charged, seller_imputed),
                         (D('.8'), D('.6'), D('.2'), D('.4')))

    def test_missing_or_incomplete_quote_and_subtick_paid_legs(self):
        for price, rate in [(None, D('1')), (D('0'), D('1')), (D('1'), None),
                            (D('1'), D('0')), (D('1'), D('-1'))]:
            with self.subTest(price=price, rate=rate), self.assertRaises(ValueError):
                quote(D('1'), price, rate)
        with self.assertRaises(ValueError):
            quote(D('1'), D('.0004'), D('1'))
        with self.assertRaises(ValueError):
            quote(D('1'), D('.001'), D('.1'))
        self.assertEqual(quote(D('3'), D('.0004'), D('1')), (D('.001'), D('.001')))

    def test_signed_residual_carry_and_reversal_by_posted_reference(self):
        residual = D('0')
        results = []
        for _ in range(3):
            paid, residual = settlement(D('.3334'), residual)
            results.append((paid, residual))
        self.assertEqual(results, [(D('.333'), D('.0004')), (D('.334'), D('-.0002')),
                                   (D('.333'), D('.0002'))])
        self.assertEqual(sum(p for p, _ in results) + residual, D('.3334') * 3)
        # Reverse the actual booked D amount, not a revaluation at a new rate.
        invoice_x, original_d = quote(D('1'), D('.3334'), D('2'))
        reversed_d = -original_d
        self.assertEqual(original_d + reversed_d, D('0'))
        self.assertNotEqual(reversed_d, -settlement(invoice_x * D('3'))[0])
        self.assertEqual(settlement(D('-.0005')), (D('-.001'), D('.0005')))
        self.assertEqual(settlement(D('.0005')), (D('.001'), D('-.0005')))

    def test_repeated_small_flows_against_large_balance(self):
        balance = D('10000000')
        residual = D('0')
        total_posted = D('0')
        for _ in range(1000):
            posted, residual = settlement(D('.00001'), residual)
            balance -= posted
            total_posted += posted
        self.assertEqual(balance, D('9999999.990'))
        self.assertEqual(total_posted + residual, D('.01000'))
        self.assertEqual(residual, D('0'))


if __name__ == '__main__':
    unittest.main()
