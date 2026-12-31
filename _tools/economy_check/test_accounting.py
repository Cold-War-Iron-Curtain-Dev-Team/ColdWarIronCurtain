"""Run the shipped loan, display and investment effects with the stock fixed-point fixture."""
import io
import re
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch
from pathlib import Path

import check_snapshots as snapshots

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / "stock_market"))
import fixedpoint as fp
from content_harness import COMMON, ONE, Country, get, parse
from market_data import MarketData

MARKET = MarketData()
DEBT = ("debtTotalsArray", "debtPaymentArray", "debtOwnerArray",
        "debtOwnerDomesticStatusArray", "debtInterestArray")


class Treasury(Country):
    nonaligned = False

    def __init__(self):
        super().__init__(MARKET)
        self.lent = []  # What each other country received as the lender of a loan
        self.lent_exchange = []  # The borrower's reserve change for each repayment to another government
        for name in ("IC_Loans_and_Interest_Rate_Effects", "IncomeGenerator",
                     "pie_chart_scripted_effects", "IC_Financial_Scripted_Effects_for_Content",
                     "CWIC_GDP_Growth_Effects", "IC_Inflation_Effect", "IC_Trade_Scripted_Effects",
                     "IC_FX_Effects", "IC_Arms_Procurement_Effects"):
            path = COMMON / "scripted_effects" / (name + ".txt")
            self.effects.update({k: v for k, _, v in parse(path.read_text(encoding="utf-8-sig"))})
        path = COMMON / "scripted_effects/IC_scripted_effects.txt"
        self.pulse = parse(path.read_text(encoding="utf-8-sig").split("ic_financial_monthly_pulse = {", 1)[1].split("\n}", 1)[0])
        self.saved.update(grossdomesticproduct=100*ONE, Interest_Rate=6*ONE,
                          max_borrowable_modifier=fp.raw("0.1"))

    def condition(self, key, op, arg):
        if key == "is_in_array":
            return self.value(get(arg, "value")) in self.arrays.get(get(arg, "array"), [])
        if key == "cwic_economy_disabled":
            return (not self.economy) == (arg == "yes")
        if key == "has_war":
            return arg == "no"
        if key == "cwic_arms_bloc_nonaligned":
            return self.nonaligned == (arg == "yes")
        return super().condition(key, op, arg)

    def execute(self, block):
        # Let the parent handle entire conditional chains. Extend only the array
        # and rounding commands needed by the economy effects.
        i = 0
        while i < len(block):
            key, _, arg = block[i]
            i += 1
            if key == "for_each_loop":
                for index, amount in enumerate(self.arrays.get(get(arg, "array"), [])):
                    self.temp[get(arg, "index", "index")] = index * ONE
                    self.temp[get(arg, "value", "value")] = amount
                    self.execute([row for row in arg if row[0] not in ("array", "index", "value")])
            elif key == "remove_from_array":
                self.arrays[get(arg, "array")].pop(self.value(get(arg, "index")) // ONE)
            elif key == "resize_array":
                self.arrays[get(arg, "array")] = [self.value(get(arg, "value"))] * (self.value(get(arg, "size")) // ONE)
            elif key in ("round_variable", "round_temp_variable"):
                target = self.temp if key == "round_temp_variable" else self.saved
                target[arg] = fp.round_whole(self.value(arg))
            elif key == "add_offsite_building":
                assert get(arg, "type") == "industrial_complex"
                self.saved["num_of_civilian_factories"] += self.value(get(arg, "level"))
            elif key == "var:debtOwnerArray^i":
                own = self.saved["currentMoney"]
                self.saved["currentMoney"] = 0
                self.execute(arg)
                self.lent.append(self.saved["currentMoney"])
                self.saved["currentMoney"] = own
            elif key == "var:cwic_fxl_owner":
                self.lent_exchange.append(self.temp["cwic_fxl_amt"])
            elif key == "force_update_dynamic_modifier":
                self.refresh.append(key)
            elif key == "cwic_change_money" and key in self.effects:
                self.execute(self.effects[key])  # A test may load the shipped routine over the fixture's.
            else:
                start = i - 1
                if key == "if":
                    while i < len(block) and block[i][0] in ("else", "else_if"):
                        i += 1
                super().execute(block[start:i])


class Trader(Treasury):
    """One side of a trade order. `partner` is the seller; both share the temporary variables, as scopes do in the game."""
    partner = None

    def __init__(self):
        super().__init__()
        # The real monthly block, with every budget line that touches trade. Taxes, industry, loans and banks are left out.
        budget = [row for row in self.effects["income_effect"]
                  if re.search("ic_calc_trade_|cwic_trade_settled_|resource_cost", repr(row))]
        self.effects["income_effect"] = [("set_variable", "=", [("IncomeTotal", "=", "0")])] + budget + [
            ("add_to_variable", "=", [("currentMoney", "=", "IncomeTotal")])]
        for name in ("cwic_update_display_millions", "industrial_pulse", "monthly_borrowing_and_interest_pulse",
                     "cwic_imf_eligibility_update", "cwic_imf_tranche_payout", "cwic_bank_monthly_pulse",
                     "cb_init", "cwic_bl_close_month", "cwic_bank_manage_policy", "cwic_pf_ai_sponsor", "cwic_fx_page_refresh"):
            self.effects[name] = []
        self.saved.update(currentMoney=1000*ONE, CWIC_fx_reserves=500*ONE)

    def condition(self, key, op, arg):
        if key == "var:cwic_trq_cur_seller":
            return True  # The seller exists and the route is open
        if key == "has_country_flag" and isinstance(arg, list):
            return get(arg, "flag") in self.flags  # next_month drops the flags that count days
        return super().condition(key, op, arg)

    def execute(self, block):
        for i, row in enumerate(block):
            if row[0] == "var:cwic_trq_cur_seller":
                self.execute(block[:i])
                self.partner.temp = self.temp
                self.partner.execute(row[2])
                return self.execute(block[i + 1:])
        super().execute(block)

    def next_month(self):
        self.flags.discard("cwic_trade_settled")

    def close(self):
        """Run the monthly block and return the change in cash and in exchange reserves."""
        before = self.value("currentMoney"), self.value("CWIC_fx_reserves")
        self.temp.clear()
        self.execute(self.pulse)
        return self.value("currentMoney") - before[0], self.value("CWIC_fx_reserves") - before[1]


class Accounts(unittest.TestCase):
    def setUp(self):
        self.c = Treasury()

    def test_trade_neutrality_switches_from_export_to_import_and_back(self):
        c = self.c
        c.ai = True
        c.saved.update(num_of_civilian_factories=20*ONE, num_of_military_factories=4*ONE,
                       num_of_naval_factories=ONE, num_of_controlled_factories=21*ONE)
        c.saved["modifier@consumer_goods_expected_value"] = fp.raw("0.25")
        c.saved["modifier@country_resource_cost_oil"] = 20*ONE
        c.run("cwic_update_trade_civ_neutrality")
        self.assertEqual(c.value("cwic_tn_civ_use"), 3*ONE)
        self.assertEqual(c.value("cwic_tn_cg_add"), fp.raw("0.125"))
        self.assertEqual(c.value("cwic_tn_res_oil"), 3*ONE)
        # Native expected value includes the last dynamic adjustment.
        c.saved["modifier@consumer_goods_expected_value"] += c.value("cwic_tn_cg_add")
        c.saved["resource_imported@oil"] = 32*ONE
        c.saved["resource_imported@cg_durable"] = 2*ONE
        c.run("cwic_update_trade_civ_neutrality")
        self.assertEqual(c.value("cwic_tn_cg_add"), 0)
        self.assertEqual(c.value("cwic_tn_civ_use"), 0)
        self.assertEqual(c.value("cwic_tn_offsite"), 3*ONE)
        self.assertEqual(c.value("cwic_tn_fac"), fp.divide(7*ONE, 28*ONE))
        self.assertEqual(c.value("cwic_tn_res_oil"), 5*ONE)
        c.saved["num_of_controlled_factories"] += 3*ONE
        c.saved["modifier@consumer_goods_expected_value"] = fp.raw("0.25")
        c.saved["resource_imported@oil"] = c.saved["resource_imported@cg_durable"] = 0
        c.run("cwic_update_trade_civ_neutrality")
        self.assertEqual(c.value("cwic_tn_offsite"), 0)
        self.assertEqual(c.value("cwic_tn_civ_use"), 3*ONE)
        self.assertEqual(len(c.refresh), 3)

    def test_trade_neutrality_rounds_once_and_skips_redundant_refresh(self):
        c = self.c
        c.ai = True
        c.saved["num_of_civilian_factories"] = c.saved["num_of_controlled_factories"] = 0
        c.run("cwic_update_trade_civ_neutrality")
        self.assertEqual(c.value("cwic_tn_fac"), 0)
        self.assertEqual(c.refresh, [])
        c.saved.update({"resource_imported@coal": ONE, "resource_imported@cg_vehicles": ONE,
                        "resource_imported@cg_basic": ONE, "resource@steel": -ONE,
                        "modifier@consumer_goods_factor": fp.raw("0.01")})
        c.run("cwic_update_trade_civ_neutrality")
        self.assertEqual(c.value("cwic_tn_buffer"), 2*ONE)
        self.assertEqual(c.value("cwic_tn_offsite"), 3*ONE)
        c.saved["num_of_controlled_factories"] = 3*ONE
        c.run("cwic_update_trade_civ_neutrality")
        self.assertEqual(len(c.refresh), 1)

    def test_monthly_debt_skips_cleanup_only_for_intact_books(self):
        c = self.c
        for size, gap in ((0, None), (1, None), (24, None), (24, "paid"), (24, "owner"), (24, "length")):
            with self.subTest(size=size, gap=gap):
                rows = [(str(i + 1), "0.33333", 3, 1+i % 3, "0.05789") for i in range(size)]
                for idx, name in enumerate(DEBT):
                    c.arrays[name] = [fp.raw(row[idx]) for row in rows]
                if gap == "paid":
                    c.arrays["debtTotalsArray"][1] = 0
                elif gap == "owner":
                    c.arrays["debtOwnerArray"][1] = 0
                elif gap == "length":
                    c.arrays["debtOwnerArray"].append(0)
                with patch.object(c, "run", wraps=c.run) as run:
                    c.run("cwic_finish_monthly_debt")
                    calls = [call.args[0] for call in run.call_args_list]
                    self.assertEqual("cwic_compact_debt_arrays" in calls, gap is not None)
                self.assertEqual(c.value("currentDebt"), (sum(range(1, size+1)) -
                                 (2 if gap in ("paid", "owner") else 0)) * ONE)
                totals = ("currentDebt", "domesticTotalDebt", "cwic_next_debt_service", "display_balance")
                monthly = [c.value(k) for k in totals]
                c.run("cwic_compact_debt_arrays")
                self.assertEqual(monthly, [c.value(k) for k in totals])

    def test_debt_service_matches_quote_through_last_installment(self):
        c = self.c
        c.saved.update(cwic_quote_bank=2*ONE, available_liquidity=100*ONE, IncomeCheck=3*ONE)
        c.run("cwic_open_loan_draft")
        c.saved["cwic_quote_amount"] = 60*ONE
        c.run("cwic_quote_loan_draft")
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("cwic_next_debt_service"), fp.raw("1.295"))
        for month in range(60):
            cash = c.value("currentMoney")
            projected = c.value("cwic_next_debt_service")
            c.run("cwic_settle_monthly_debt")
            self.assertEqual(c.value("currentMoney"), cash - projected)
            self.assertEqual(c.value("currentDebtPayments"), projected)
            self.assertEqual(c.value("cwic_service_paid"), projected)
            self.assertEqual(c.value("cwic_monthly_balance"), 3*ONE - projected)
            self.assertEqual(c.value("currentDebt"), (59 - month)*ONE)
            self.assertEqual(c.value("domesticTotalDebt"), (59 - month)*ONE)
        self.assertEqual([len(c.arrays[k]) for k in DEBT], [0] * 5)
        self.assertEqual(c.value("cwic_next_debt_service"), 0)
        self.assertEqual(c.value("display_balance"), 3*ONE)
        self.assertEqual(c.value("available_liquidity"), 40*ONE)

    def test_default_debt_releases_exact_writeoff_and_repairs_legacy_columns(self):
        c = self.c
        rows = [("5.00001", 1, 3, 3, "0.05"), (2, 1, 2, 2, "0.02"), (1, 1, 5, 12, "0.04")]
        for name, column in zip(DEBT, zip(*rows)):
            c.arrays[name] = list(map(fp.raw, column))
        c.arrays["debtOwnerArray"].extend([0, 0])
        c.arrays["debtInterestArray"].pop()
        c.run("cwic_finish_monthly_debt")
        self.assertEqual([len(c.arrays[name]) for name in DEBT], [3] * 5)
        self.assertEqual(c.arrays["debtInterestArray"], [fp.raw("0.05"), fp.raw("0.02"), 0])
        c.run("cwic_restructure_default_debt")
        self.assertEqual(c.value("CurrentParisMaxBorrowable"), fp.raw("2.50001"))
        self.assertEqual(c.value("currentDebt"), 4 * ONE)
        self.assertEqual(c.value("domesticTotalDebt"), ONE)
        self.assertEqual(c.value("available_liquidity"), 0)
        self.assertEqual(c.value("currentMoney"), 100 * ONE)

    def test_capacity_is_a_delta_even_with_cached_ai_months(self):
        c = self.c
        for skip in (False, True, True, False):
            c.temp["cwic_econ_skip"] = ONE if skip else 0
            if not skip:
                c.run("set_international_commercial_rates")
            c.run("set_reserve_rate")
            c.run("monthly_borrowing_and_interest_pulse")
            self.assertEqual(c.value("CurrentReserveMaxBorrowable"), 50*ONE)
            for bank in ("Paris", "Morgan", "World", "IMF", "Barclays", "Deutsche", "Suisse", "Mitsubishi"):
                self.assertEqual(c.value("Current"+bank+"MaxBorrowable"), c.value(bank+"MaxBorrowable"))
        c.saved["CurrentWorldMaxBorrowable"] -= ONE
        c.run("set_international_commercial_rates")
        self.assertEqual(c.value("CurrentWorldMaxBorrowable"), c.value("WorldMaxBorrowable") - ONE)

    def test_different_schedules_survive_compaction_and_paid_history_is_frozen(self):
        c = self.c
        c.saved.update(IncomeCheck=10*ONE, currentDebtPayments=7*ONE, cwic_monthly_balance=3*ONE)
        rows = [(11, 1, 8, 2, "0.12"), (0, 0, 0, 0, 0), (3, 5, 8, 2, "0.03"),
                (4, 1, 0, 1, 0), ("0.00001", 0, 3, 12, 0)]
        for name, column in zip(DEBT, zip(*rows)):
            c.arrays[name] = list(map(fp.raw, column))
        c.run("cwic_compact_debt_arrays")
        self.assertEqual(list(zip(*(c.arrays[k] for k in DEBT))),
                         [tuple(map(fp.raw, rows[i])) for i in (0, 2, 4)])
        self.assertEqual(c.value("cwic_invalid_debt_removed"), 4*ONE)
        self.assertEqual(c.value("currentDebt"), 14*ONE+1)
        self.assertEqual(c.value("domesticTotalDebt"), 14*ONE)
        self.assertEqual(c.value("cwic_next_debt_service"), fp.raw("4.10001"))
        self.assertEqual(c.value("display_balance"), fp.raw("5.89999"))
        self.assertEqual(c.value("currentDebtPayments"), 7*ONE)
        self.assertEqual(c.value("cwic_monthly_balance"), 3*ONE)

    def test_stale_quote_requires_review_and_cannot_be_booked_twice(self):
        c = self.c
        c.saved.update(show_loan_screen=ONE, cwic_quote_amount=60*ONE, cwic_quote_bank=2*ONE,
                       available_liquidity=60*ONE, IncomeCheck=3*ONE)
        c.run("cwic_quote_loan_draft")
        self.assertEqual(c.value("cwic_quote_due"), fp.raw("1.295"))
        for field, new in (("Interest_Rate", 5), ("available_liquidity", 30)):
            c.saved[field] = new*ONE
            c.run("cwic_confirm_loan_draft")
            self.assertEqual(c.value("currentMoney"), 100*ONE)
            self.assertEqual(c.value("debtTotalsArray^num"), 0)
        c.run("cwic_confirm_loan_draft")
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("currentMoney"), 130*ONE)
        self.assertEqual(c.value("currentDebt"), 30*ONE)
        self.assertEqual(c.value("available_liquidity"), 0)
        self.assertEqual(c.value("cwic_next_debt_service"), c.value("cwic_quote_due"))
        self.assertEqual(c.value("currentDebtPayments"), 0)

    def test_a_loan_pays_in_full_but_a_grant_stops_at_a_tenth_of_gdp(self):
        c = self.c
        path = COMMON / "scripted_effects/IC_Economic_Scripted_Effects.txt"
        shipped = {k: v for k, _, v in parse(path.read_text(encoding="utf-8-sig"))}
        c.effects["cwic_change_money"] = shipped["cwic_change_money"]
        c.saved.update(cwic_quote_bank=2*ONE, available_liquidity=100*ONE, grossdomesticproduct=100*ONE)
        c.run("cwic_open_loan_draft")
        c.saved["cwic_quote_amount"] = 60*ONE
        c.run("cwic_quote_loan_draft")
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("currentMoney"), 160*ONE)
        self.assertEqual(c.value("currentDebt"), 60*ONE)
        c.temp["money_change_temp"] = 60*ONE
        c.execute([("cwic_change_money", "=", "yes")])
        self.assertEqual(c.value("currentMoney"), 170*ONE)

    def test_an_arms_sale_and_its_refund_are_not_capped_like_grants(self):
        c = self.c
        path = COMMON / "scripted_effects/IC_Economic_Scripted_Effects.txt"
        shipped = {k: v for k, _, v in parse(path.read_text(encoding="utf-8-sig"))}
        c.effects["cwic_change_money"] = shipped["cwic_change_money"]
        c.saved.update(currentMoney=100*ONE, grossdomesticproduct=100*ONE)
        c.temp["cwic_arms_price"] = 60*ONE
        c.run("cwic_arms_receive")
        self.assertEqual(c.value("currentMoney"), 160*ONE)
        c.saved["cwic_arms_paid_last"] = 60*ONE
        c.run("cwic_arms_refund")
        self.assertEqual(c.value("currentMoney"), 220*ONE)
        c.temp["money_change_temp"] = 60*ONE
        c.execute([("cwic_change_money", "=", "yes")])  # The next grant is capped again.
        self.assertEqual(c.value("currentMoney"), 230*ONE)

    def test_arms_procurement_calls_only_effects_that_exist(self):
        text = (COMMON / "decisions/CWIC_Arms_Procurement.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(set(re.findall(r"\b(cwic_arms_\w+) = yes", text)) - set(self.c.effects) - self.triggers(), set())

    @staticmethod
    def triggers():
        return {k for p in (COMMON / "scripted_triggers").glob("*.txt")
                for k in re.findall(r"(?m)^(cwic_arms_\w+) = \{", p.read_text(encoding="utf-8-sig", errors="replace"))}

    def test_domestic_spread_changes_only_new_contracts(self):
        c = self.c
        c.saved.update(cwic_quote_bank=2 * ONE, available_liquidity=100 * ONE)
        c.run("cwic_open_loan_draft")
        c.saved.update(cwic_quote_amount=10 * ONE, cwic_quote_index=3 * ONE)
        c.run("cwic_quote_loan_draft")
        self.assertEqual(c.value("cwic_quote_apr"), fp.raw("8.64"))
        c.saved["cwic_bank_rate_spread"] = ONE // 2
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("currentDebt"), 0)
        self.assertEqual(c.arrays["currentInterestRateCalc"], list(map(fp.raw, ("6.5", "6.5", "7.8", "9.36"))))
        c.run("cwic_confirm_loan_draft")
        c.saved["cwic_bank_rate_spread"] = -ONE
        c.run("cwic_open_loan_draft")
        c.run("set_reserve_rate")
        self.assertEqual(c.value("cwic_quote_apr"), 5 * ONE)
        self.assertEqual(c.value("ReserveCurrentInterestRate"), fp.raw("4.8"))
        self.assertEqual(c.arrays["debtInterestArray"], [fp.raw("0.0936")])

    def test_emergency_borrowing_uses_remaining_room_and_ten_year_floor(self):
        c = self.c
        c.saved.update(CurrentReserveMaxBorrowable=ONE, available_liquidity=2*ONE,
                       pulse_deficit=2*ONE, currentMoney=-2*ONE)
        c.temp["cwic_loan_need"] = 2*ONE
        c.run("cwic_choose_loan_source")
        self.assertEqual(c.value("bank_name_prompt"), 2*ONE)
        c.run("automatic_loan_setting")
        self.assertEqual(c.value("potential_loan_monthly_length"), 120*ONE)
        self.assertEqual(c.value("currentMoney"), 0)
        self.assertEqual(c.value("currentDebt"), 2*ONE)
        self.assertEqual(c.value("available_liquidity"), 0)

    def test_foreign_loan_moves_reserves_once_when_drawn_and_repaid(self):
        c = self.c
        c.saved.update({"WBK.id": 99*ONE, "cwic_quote_bank": 10*ONE, "CurrentWorldMaxBorrowable": 100*ONE,
                        "CWIC_fx_reserves": 20*ONE})
        c.run("cwic_open_loan_draft")
        c.saved["cwic_quote_amount"] = 60*ONE
        c.run("cwic_quote_loan_draft")
        c.run("cwic_confirm_loan_draft")
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("currentMoney"), 160*ONE)
        self.assertEqual(c.value("CWIC_fx_reserves"), 80*ONE)
        due = c.value("cwic_next_debt_service")
        c.run("cwic_settle_monthly_debt")
        self.assertEqual(c.value("currentMoney"), 160*ONE - due)
        self.assertEqual(c.value("CWIC_fx_reserves"), 80*ONE - due)
        self.assertEqual(c.lent, [ONE])
        # A domestic loan leaves the reserves alone.
        c.saved.update(cwic_quote_bank=2*ONE, available_liquidity=100*ONE)
        c.run("cwic_open_loan_draft")
        c.saved["cwic_quote_amount"] = 10*ONE
        c.run("cwic_quote_loan_draft")
        c.run("cwic_confirm_loan_draft")
        self.assertEqual(c.value("CWIC_fx_reserves"), 80*ONE - due)

    def test_monthly_close_settles_loan_exchange_once(self):
        c = self.c
        c.ai = True  # Skips the player's page refresh
        c.saved.update({"WBK.id": 99*ONE, "CWIC_fx_reserves": 20*ONE})
        for name, amount in zip(DEBT, (60, 1, 99, 10, "0.06")):
            c.arrays[name] = [fp.raw(amount)]
        c.run("cwic_finish_monthly_debt")
        due = c.value("cwic_next_debt_service")
        pulse = [row for row in c.pulse[0][2] if row[0] == "cwic_fx_settle_loans"
                 or row[0] == "set_temp_variable" and get(row[2], "cwic_fx_in_close")]
        self.assertEqual([row[0] for row in pulse], ["set_temp_variable"] * 2 + ["cwic_fx_settle_loans"])
        c.execute(pulse[:1])
        c.run("cwic_settle_monthly_debt")
        self.assertEqual(c.value("CWIC_fx_reserves"), 20*ONE)
        c.execute(pulse[1:])
        self.assertEqual(c.value("CWIC_fx_reserves"), 20*ONE - due)
        self.assertEqual(c.value("cwic_fx_last_loans"), -due)
        self.assertEqual((c.value("cwic_fx_loans_month"), c.value("cwic_fx_loans_pending")), (0, 0))

    def test_monthly_close_bills_delivered_trade_once(self):
        buyer, seller = Trader(), Trader()
        buyer.partner = seller
        # 10 units of steel at $2,000M arrived by land, with 10% freight, which the seller earns on that route.
        order = dict(id=1, seller=99, item=5, qty=10, price=2000, prom=0, resid=0, src=5, age=0, dlv=10, due=10, snt=10,
                     dsp=10, prm=0, los=0, rte=1, frt="0.1", frs=0, **{"class": 1})
        for name, amount in order.items():
            buyer.arrays["cwic_trq_" + name] = [fp.raw(amount)]
        bill = 22*ONE
        self.assertEqual(buyer.close(), (-bill, -bill))
        self.assertEqual(seller.close(), (bill, bill))
        self.assertEqual((buyer.value("steel_imports"), seller.value("steel_exports")), (bill, bill))
        # With nothing new delivered, neither a second close nor the next month bills it again.
        self.assertEqual((buyer.close(), seller.close()), ((0, 0), (0, 0)))
        for country in (buyer, seller):
            country.next_month()
        self.assertEqual((buyer.close(), seller.close()), ((0, 0), (0, 0)))
        # The next delivery is billed at the next close.
        buyer.next_month()
        buyer.arrays["cwic_trq_due"][0] = buyer.arrays["cwic_trq_dsp"][0] = 5*ONE
        self.assertEqual(buyer.close(), (-bill // 2, -bill // 2))
        seller.next_month()
        self.assertEqual(seller.close(), (bill // 2, bill // 2))

    def test_first_close_opens_reserves_once(self):
        c = Trader()
        c.saved.update(CWIC_fx_reserves=0, grossdomesticproduct=500*ONE)
        self.assertEqual(c.close(), (0, 10*ONE))  # 2% of GDP
        c.next_month()
        self.assertEqual(c.close(), (0, 0))

    def test_deferred_loan_waits_for_its_first_payment_year(self):
        c = self.c
        c.saved.update({"IncomeCheck": 3*ONE, "global.year": 1950*ONE})
        rows = [(60, 1, c.tags["USA"] // ONE, 2, "0.06"), (24, 2, c.tags["USA"] // ONE, 1952, "0.02")]
        for name, column in zip(DEBT, zip(*rows)):
            c.arrays[name] = list(map(fp.raw, column))
        c.run("cwic_finish_monthly_debt")
        self.assertEqual(c.value("cwic_next_debt_service"), fp.raw("1.295"))
        c.run("cwic_settle_monthly_debt")
        self.assertEqual(c.value("currentDebtPayments"), fp.raw("1.295"))
        self.assertEqual(c.arrays["debtTotalsArray"], [59*ONE, 24*ONE])
        self.assertEqual(c.value("currentDebt"), 83*ONE)
        c.saved["global.year"] = 1952*ONE
        c.run("cwic_settle_monthly_debt")
        self.assertEqual(c.arrays["debtOwnerDomesticStatusArray"], [2*ONE, 12*ONE])
        self.assertEqual(c.arrays["debtTotalsArray"], [58*ONE, 22*ONE])

    def test_only_government_and_arms_loans_pay_interest_to_the_lender(self):
        for status, received in ((10, "1"), (12, "1.295"), (13, "1.295")):  # A bank, a government, arms credit
            with self.subTest(status=status):
                c = Treasury()
                c.saved["IncomeCheck"] = 3*ONE
                for name, cell in zip(DEBT, (60, 1, 99, status, "0.06")):
                    c.arrays[name] = [fp.raw(cell)]
                c.run("cwic_settle_monthly_debt")
                self.assertEqual(c.lent, [fp.raw(received)])
                self.assertEqual(c.lent_exchange, [] if status == 10 else [-fp.raw("1.295")])
                self.assertEqual(c.value("currentDebtPayments"), fp.raw("1.295"))

    def test_creditor_specific_relief_releases_only_forgiven_principal(self):
        c = self.c
        c.saved.update(CurrentReserveMaxBorrowable=20*ONE, currentDebtPayments=ONE)
        for name, column in zip(DEBT, zip((10, 1, 8, 1, "0.06"), (3, 1, 4, 12, 0))):
            c.arrays[name] = list(map(fp.raw, column))
        c.temp.update(debt_forgive_share_temp=fp.raw("0.4"), debt_forgive_lender_temp=8*ONE)
        c.run("cwic_forgive_debt")
        self.assertEqual(c.value("currentDebt"), 9*ONE)
        self.assertEqual(c.value("CurrentReserveMaxBorrowable"), 24*ONE)
        self.assertEqual(c.value("currentDebtPayments"), ONE)
        self.assertEqual(c.value("cwic_next_debt_service"), fp.raw("1.627"))
        c.temp["debt_forgive_share_temp"] = ONE
        c.run("cwic_forgive_debt")
        self.assertEqual(c.arrays["debtTotalsArray"], [3*ONE])
        self.assertEqual(c.value("CurrentReserveMaxBorrowable"), 30*ONE)
        self.assertEqual(c.value("currentMoney"), 100*ONE)

    def test_growth_flows_to_stocks_in_hundredths_of_a_percent(self):
        c = self.c
        for old, now, monthly, yearly in ((0, 20, 0, 0), (100, 101, 1200, 100), (100, 98, -2400, -200)):
            c.saved.update(cwic_gdp_kept_last_month=old*ONE, cwic_gdp_kept_now=now*ONE,
                           cwic_gdp_kept_last_year=old*ONE, cwic_gdp_kept_now_year=now*ONE)
            c.run("cwic_store_gdp_and_monthly_growth")
            c.run("cwic_update_yearly_gdp_growth")
            self.assertEqual(c.value("CWIC_gdp_growth_mom_annualized"), monthly*ONE)
            self.assertEqual(c.value("CWIC_real_gdp_growth_yoy"), yearly*ONE)

    def test_monthly_tightening_uses_percentage_points(self):
        c = self.c
        pulse = c.effects["cwic_inflation_monthly_pulse"]
        def start(name):
            return next(i for i, (_, _, arg) in enumerate(pulse) if isinstance(arg, list) and arg[0][0] == name)
        for rate, expected in ((0, 0), (1, 0), (4, 250), (13, 833)):
            c.saved["Interest_Rate"] = rate*ONE
            c.temp["t_cap"] = 10*ONE
            c.execute(pulse[start("tight"):start("cred")])
            self.assertEqual(c.temp["td"], expected)

    def test_chart_uses_cumulative_rounding_and_all_expenses(self):
        c = self.c
        c.run("create_pie_chart")
        self.assertEqual(c.value("cwic_chart_expenses"), 0)
        c.saved.update(military_total_exp=ONE, education_expenditure=ONE, policing_expenditure=ONE,
                       public_expenditure_total=ONE, domestic_cost=ONE, development_expenditure=ONE,
                       custom_income=ONE, tourism_infrastructure_total=ONE, trade_income=2*ONE)
        c.run("create_pie_chart")
        self.assertEqual(c.value("cwic_chart_expenses"), 6*ONE)
        self.assertEqual(c.arrays["pie_chart_3"], [ONE]*17 + [2*ONE]*16 + [3*ONE]*17 + [4*ONE]*50)
        self.assertEqual(c.arrays["pie_chart_4"], [3*ONE]*50 + [4*ONE]*50)

    def test_a_state_fund_buys_nothing_without_output_but_may_sell(self):
        c = self.c
        c.saved["cwic_st_fund_cash"] = 1000*ONE

        def order(lots):
            c.temp.clear()
            c.temp.update(cwic_stock_asset=0, cwic_stock_order=lots*ONE)
            c.run("cwic_stock_execute_order")
            return c.arrays["cwic_stock_order_result"][0] // ONE

        self.assertEqual(order(1), 1)
        c.saved.pop("grossdomesticproduct")
        for gdp in (None, 0, -ONE):
            if gdp is not None:
                c.saved["grossdomesticproduct"] = gdp
            c.call("read_portfolio")
            self.assertEqual((c.out("gdp_limit"), c.out("gdp_room")), (0, 0))
            self.assertEqual(order(1), 7)
        self.assertEqual(order(-1), 6)
        self.assertEqual(c.value("currentMoney"), 100*ONE)


class SnapshotTests(unittest.TestCase):
    key = ("USA", "1949", "June", "1")

    def setUp(self):
        self.rows = {kind: [0]*width for kind, width in snapshots.WIDTH.items()}
        for good in snapshots.RAW + snapshots.CG:
            self.rows[good][6] = 3
        self.rows["coal"][:6] = [8, 0, 1, 1, 8, 0]
        self.rows["trade"] = [8, 0, 8, 5, 5, 3, 0, 0, 0, -5]
        # A loss of two consumes one of cash and requires one new loan.
        self.rows["flows"] = [8, 8, 0, 0, 0, 1, 1, 2, 1, 1, 0, 0, 0]
        self.rows["close"] = [1, 1, 20, 3, 0, 20, 3]
        self.rows["gap"] = [5, 20, 3, -4, 0, 0]

    def test_coal_is_counted_and_between_month_cash_changes_are_separate(self):
        self.assertEqual(snapshots.check(self.key, self.rows, (5, 20, 3)), (0, 0, 0))
        self.rows["coal"][4] = 0
        with self.assertRaisesRegex(ValueError, "group cost"):
            snapshots.check(self.key, self.rows, None)

    def run_checker(self, pairs):
        args = ["check_snapshots", "--strict", "--check-quotes", "game.log"]
        with patch.object(snapshots, "records", return_value=pairs), patch.object(sys, "argv", args):
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                snapshots.main()

    def test_strict_rejects_even_an_accurately_reported_residual(self):
        self.rows["close"][4] = 1
        self.rows["reserves"][3] = 1
        with self.assertRaises(SystemExit) as caught:
            self.run_checker([(self.key, self.rows)])
        self.assertEqual(caught.exception.code, 2)

    def test_quote_comparison_checks_countries_in_the_same_month(self):
        other = {**self.rows, "coal": [8, 0, 1, 0, 8, 0, 3]}
        with self.assertRaisesRegex(ValueError, "coal quote"):
            self.run_checker([(self.key, self.rows), (("ENG", *self.key[1:]), other)])


if __name__ == "__main__":
    unittest.main()
