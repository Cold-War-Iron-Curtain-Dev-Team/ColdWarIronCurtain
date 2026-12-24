"""The cash the market, the ledgers and the vehicles may spend: CWIC_Finance_Cash.txt and what stands on it.

The economy sets cash aside for trade bills that are not yet paid; nothing of the market's or the venture
module's may spend it (the user's ruling of 2026-12-23). Here the shipped steps run in the fixed-point country
fixture, where the economy's own sum is a stand-in (content_harness.Country.trade_held), and the market's
orders are compared with the reference model. Each ledger's own test file carries its own cases.
"""
import random
import re
import unittest
from copy import deepcopy
from datetime import date

import engine_reference as er
import fixedpoint as fp
from content_harness import COMMON, FINANCE, FINANCE_CHECKS, ONE, Country
from history_path import game_day
from market_data import MarketData

MARKET = MarketData()
MOD = COMMON.parent
START = date(1949, 5, 23)
IBM = "constant:cwic_stock_id.ibm"
IBM_SLOT = 2
NEW_FILES = ("common/scripted_effects/CWIC_Finance_Cash.txt", "common/scripted_triggers/CWIC_Finance_Cash_Triggers.txt",
             "common/on_actions/CWIC_Finance_Cash_on_actions.txt", "localisation/english/CWIC_Finance_Cash_l_english.yml")
# Every script file of the market, the venture module and the ledgers.
MINE = ("CWIC_Stock_Market", "CWIC_Venture_Capital", "CWIC_Covert_Book", "CWIC_Sponsor", "CWIC_Finance_Cash", "CWIC_Workbench")


def my_scripts():
    found = []
    for folder in ("common", "events"):
        for path in sorted((MOD / folder).rglob("*.txt")):
            if path.name.startswith(MINE):
                found.append(path)
    return found


def code_of(path):
    """A script without its comments and its quoted texts (a log line may print any figure)."""
    return re.sub(r'#[^\n]*|"[^"]*"', "", path.read_text(encoding="utf-8-sig"))


def treasury_reads(code, helper=False):
    """How often a script reads the treasury, apart from the reads that are allowed: a trigger's own free cash,
    a ledger's log line and, in the finance file alone, the step that takes the economy's sum from it."""
    allowed = [r"\{ value = currentMoney subtract = cwic_fin_held \}",
               r"set_variable = \{ global\.cwic_(cb|sp)_log_money = currentMoney \}"]
    if helper:
        allowed.append(r"\{ value = currentMoney subtract = cwic_trq_held \}")
    for pattern in allowed:
        code = re.sub(pattern, "", code)
    return code.count("currentMoney")


def snapshot(c):
    return deepcopy((c.saved, c.arrays, c.flags, c.global_flags))


def country(money, held):
    c = Country(MARKET)
    c.saved["currentMoney"] = fp.raw(money)
    c.trade_held = fp.raw(held)
    return c


def can_spend(c, cost):
    c.temp["cwic_fin_cost"] = fp.raw(cost)
    return c.limit(FINANCE_CHECKS["cwic_fin_can_spend"])


def charge(c, cost):
    c.temp.clear()
    c.temp["cwic_fin_cost"] = fp.raw(cost) if isinstance(cost, str) else cost
    c.run("cwic_fin_charge")


class FreeCash(unittest.TestCase):
    def test_free_cash_is_the_treasury_less_the_held_cash(self):
        for money, held, free in (("100", "0", "100"), ("100", "30.5", "69.5"), ("12.00001", "12", "0.00001"),
                                  ("5", "5", "0"), ("5", "8.25", "-3.25"), ("-2", "1", "-3")):
            c = country(money, held)
            before = snapshot(c)
            c.run("cwic_fin_free_cash")
            self.assertEqual(c.temp["cwic_fin_free"], fp.raw(free), (money, held))
            self.assertEqual(snapshot(c), before, "a price or a preview may call it: it writes nothing")

    def test_the_held_sum_is_kept_for_triggers(self):
        c = country("10", "9.6")
        self.assertTrue(c.limit(FINANCE_CHECKS["cwic_fin_has_free_cash"]), "nothing kept yet: the trigger sees none held")
        self.assertTrue(can_spend(c, "5"))
        c.run("cwic_fin_keep_held")
        self.assertEqual(c.saved["cwic_fin_held"], fp.raw("9.6"))
        self.assertEqual(c.temp["cwic_fin_free"], fp.raw("0.4"))
        self.assertTrue(c.limit(FINANCE_CHECKS["cwic_fin_has_free_cash"]))
        self.assertTrue(can_spend(c, "0.39999"))
        self.assertFalse(can_spend(c, "0.4"), "strictly more than the cost")
        self.assertFalse(can_spend(c, "5"))
        c.trade_held = fp.raw("10")
        c.run("cwic_fin_keep_held")
        self.assertFalse(c.limit(FINANCE_CHECKS["cwic_fin_has_free_cash"]))
        self.assertFalse(can_spend(c, "0"))

    def test_a_trigger_reads_the_last_figure_kept_and_the_charge_reads_its_own_moment(self):
        c = country("10", "0")
        c.run("cwic_fin_keep_held")
        c.trade_held = fp.raw("9.9")                    # a trade order placed since the day's refresh
        self.assertTrue(can_spend(c, "0.5"), "the trigger is a day behind")
        charge(c, "0.5")
        self.assertEqual(c.saved["currentMoney"], fp.raw("9.9"), "the held cash is not spent")
        self.assertEqual(c.saved["cwic_fin_owed"], fp.raw("0.4"))
        self.assertFalse(can_spend(c, "0.5"), "the charge kept the figure: the trigger knows at once")

    def test_a_charge_is_paid_from_free_cash_and_the_rest_is_owed(self):
        c = country("10", "9.7")
        charge(c, "0.5")
        self.assertEqual((c.saved["currentMoney"], c.saved["cwic_fin_owed"]), (fp.raw("9.7"), fp.raw("0.2")))
        c.run("cwic_fin_collect")
        self.assertEqual((c.saved["currentMoney"], c.saved["cwic_fin_owed"]), (fp.raw("9.7"), fp.raw("0.2")), "nothing is free")
        c.trade_held = fp.raw("9.6")                    # a bill was paid: a tenth is free again
        c.run("cwic_fin_collect")
        self.assertEqual((c.saved["currentMoney"], c.saved["cwic_fin_owed"]), (fp.raw("9.6"), fp.raw("0.1")))
        c.trade_held = 0
        c.run("cwic_fin_collect")
        self.assertEqual((c.saved["currentMoney"], c.saved["cwic_fin_owed"]), (fp.raw("9.5"), 0))
        c.run("cwic_fin_collect")
        self.assertEqual(c.saved["currentMoney"], fp.raw("9.5"), "nothing owed, nothing taken")

    def test_a_charge_with_the_cash_free_is_paid_at_once(self):
        c = country("10", "2")
        charge(c, "1.5")
        self.assertEqual((c.saved["currentMoney"], c.saved["cwic_fin_owed"]), (fp.raw("8.5"), 0))
        charge(c, "0")
        charge(c, "-3")
        self.assertEqual((c.saved["currentMoney"], c.saved["cwic_fin_owed"]), (fp.raw("8.5"), 0), "no charge, no credit")

    def test_no_charge_takes_held_cash_or_opens_a_loan(self):
        rng = random.Random(19491223)
        for _ in range(40):
            c = country(f"{rng.uniform(-1, 20):.5f}", f"{rng.uniform(0, 12):.5f}")
            charged = paid = 0
            for _ in range(60):
                move = rng.random()
                money, held = c.saved["currentMoney"], c.trade_held
                if move < 0.25:
                    c.trade_held = fp.raw(f"{rng.uniform(0, 12):.5f}")
                    continue
                if move < 0.4:
                    c.saved["currentMoney"] = money + fp.raw(f"{rng.uniform(-2, 3):.5f}")   # the economy's own month
                    continue
                if move < 0.8:
                    cost = fp.raw(f"{rng.uniform(0, 1.5):.5f}")
                    charge(c, cost)
                    charged += cost
                else:
                    c.run("cwic_fin_collect")
                after = c.saved["currentMoney"]
                self.assertLessEqual(after, money)
                paid += money - after
                if money - held > 0:
                    self.assertGreaterEqual(after, held, "the payment stopped at the held cash")
                else:
                    self.assertEqual(after, money, "nothing free, nothing paid")
                self.assertGreaterEqual(c.saved.get("cwic_fin_owed", 0), 0)
                self.assertEqual(paid + c.saved.get("cwic_fin_owed", 0), charged, "every unit charged is paid or owed, once")


class Orders(unittest.TestCase):
    """The market's order steps: a purchase is tested against the free cash, and the model agrees."""

    def rate(self, lots):
        return er.fee_rate(MARKET, "ibm-common", game_day(START), lots > 0)

    def test_a_purchase_the_treasury_could_pay_is_refused_when_the_cash_is_held(self):
        c = Country(MARKET)
        c.array("quote")[IBM_SLOT] = fp.raw("50.123")
        money = c.saved["currentMoney"]
        self.assertEqual(c.call("preview_order", asset=IBM, lots=10), er.BOUGHT)
        cost = -c.out("cash_change")
        self.assertGreater(cost, 0)
        c.trade_held = money - cost + fp.raw("0.001")   # one thousandth short of free
        before = snapshot(c)
        self.assertEqual(c.call("preview_order", asset=IBM, lots=10), er.NO_CASH)
        self.assertEqual(snapshot(c), before, "the preview writes nothing")
        self.assertEqual(c.call("submit_order", asset=IBM, lots=10), er.NO_CASH)
        self.assertEqual(c.saved["currentMoney"], money)
        self.assertEqual(c.arrays["cwic_stock_lots"][IBM_SLOT], 0)
        self.assertEqual(c.arrays["cwic_stock_order_amount"][IBM_SLOT], ONE, "short by one thousandth of a unit")
        c.trade_held = money - cost
        self.assertEqual(c.call("submit_order", asset=IBM, lots=10), er.BOUGHT)
        self.assertEqual(c.saved["currentMoney"], money - cost, "the treasury is left with exactly the held cash")

    def test_orders_match_the_model_whatever_is_held(self):
        rng = random.Random(1987)
        c = Country(MARKET)
        book = er.Portfolio(c.saved["currentMoney"], len(c.array("quote")))
        seen = set()
        for _ in range(120):
            price = fp.raw(f"{rng.uniform(20, 90):.3f}")
            c.array("quote")[IBM_SLOT] = price
            lots = rng.randint(1, 12)
            if book.lots[IBM_SLOT] and rng.random() < 0.35:
                lots = -rng.randint(1, book.lots[IBM_SLOT])
            c.trade_held = book.trade_held = fp.raw(f"{rng.choice((0, 0.2, 0.9, 0.999, 1, 1.3)) * book.cash / ONE:.5f}")
            result, fill = book.order(IBM_SLOT, lots, price, self.rate(lots), 20 * ONE)
            self.assertEqual(c.call("submit_order", asset=IBM, lots=lots), result)
            self.assertEqual(c.saved["currentMoney"], book.cash)
            self.assertEqual(c.saved.get("cwic_stock_carry", 0), book.carry)
            self.assertEqual(c.arrays["cwic_stock_lots"][IBM_SLOT], book.lots[IBM_SLOT] * ONE)
            if result == er.NO_CASH:
                self.assertEqual(c.arrays["cwic_stock_order_amount"][IBM_SLOT], fill.shortfall)
                self.assertGreater(fill.shortfall, 0)
            if result == er.BOUGHT:
                self.assertGreaterEqual(book.cash, book.trade_held, "a purchase never reaches the held cash")
            seen.add(result)
        self.assertEqual(seen, {er.BOUGHT, er.SOLD, er.NO_CASH}, "the run met a fill, a sale and a refusal")

    def test_a_sale_is_paid_whatever_is_held(self):
        c = Country(MARKET)
        c.array("quote")[IBM_SLOT] = fp.raw("40")
        self.assertEqual(c.call("submit_order", asset=IBM, lots=5), er.BOUGHT)
        money = c.saved["currentMoney"]
        c.trade_held = money * 3
        self.assertEqual(c.call("submit_order", asset=IBM, lots=-5), er.SOLD)
        self.assertGreater(c.saved["currentMoney"], money)

    def test_the_ai_spends_a_tenth_of_its_free_cash_and_none_when_none_is_free(self):
        for held, lots in (("0", 1), ("99.99", 0), ("100", 0), ("250", 0)):
            c = Country(MARKET)
            c.ai = True
            c.trade_held = fp.raw(held)
            for slot in c.array("listed_slots"):
                c.array("quote")[slot // ONE] = 100 * ONE
            c.run("cwic_stock_ai_trade")
            self.assertEqual(sum(c.arrays.get("cwic_stock_lots", [])), lots * ONE, held)
            if not lots:
                self.assertEqual(c.saved["currentMoney"], 100 * ONE)

    def test_an_option_is_bought_from_free_cash_in_the_model(self):
        # The option steps have no script fixture (test_engine compares the model alone); the guard below
        # keeps their script from reading the whole treasury.
        tables = er.build_option_tables(MARKET.catalog["engine"])
        terms = (0, er.OPT_CALL, fp.raw("100"), 112, 1, fp.raw("100"), fp.raw("0.03"), fp.raw("0.01"), fp.raw("10"), 100, 0, tables)
        book = er.Portfolio(fp.raw("10"), 1)
        book.trade_held = fp.raw("10")
        result, fill = book.buy_option(*terms)
        self.assertEqual(result, er.NO_CASH)
        self.assertEqual(book.cash, fp.raw("10"))
        book.trade_held = fp.subtract(fp.raw("10"), fp.divide(fill.shortfall, er.THOUSAND))
        self.assertEqual(book.buy_option(*terms)[0], er.BOUGHT, "with exactly the premium free it is bought")
        self.assertEqual(book.cash, book.trade_held)


class Guard(unittest.TestCase):
    """What keeps the rule: no script of mine tests or spends against the whole treasury."""

    def test_the_scripts_are_found(self):
        names = {path.name for path in my_scripts()}
        self.assertGreater(len(names), 60)
        for name in ("CWIC_Stock_Market_Orders.txt", "CWIC_Venture_Capital_Engine.txt", "CWIC_Covert_Book.txt", "CWIC_Sponsor.txt",
                     "CWIC_Venture_Capital_Vehicles.txt", "CWIC_Venture_Capital_Soviet_Decisions.txt", "CWIC_Finance_Cash.txt",
                     "CWIC_Venture_Capital_Events.txt", "CWIC_Venture_Capital_Vehicle_Events.txt"):
            self.assertIn(name, names)

    def test_no_script_reads_the_treasury_but_to_take_the_held_cash_from_it(self):
        for path in my_scripts():
            helper = path.name == "CWIC_Finance_Cash.txt"
            self.assertEqual(treasury_reads(code_of(path), helper), 0, f"{path.name} tests or spends against the whole treasury")
            if helper:
                self.assertEqual(code_of(path).count("currentMoney"), 1, "one step reads the treasury against the economy's sum")

    def test_the_guard_catches_planted_faults(self):
        good = ("set_temp_variable = { cwic_fin_free = { value = currentMoney subtract = cwic_fin_held } }\n"
                "set_variable = { global.cwic_cb_log_money = currentMoney }\n")
        self.assertEqual(treasury_reads(good), 0)
        for fault in ("check_variable = { currentMoney > 0.5 }", "set_temp_variable = { x = { value = currentMoney multiply = 0.1 } }",
                      "NOT = { check_variable = { cwic_cb_cash > currentMoney } }",
                      "set_temp_variable = { x = { value = currentMoney subtract = cwic_trq_held } }",
                      "set_variable = { cwic_cb_spare = currentMoney }"):
            self.assertEqual(treasury_reads(good + fault), 1, fault)

    def test_no_script_takes_a_fixed_sum_without_the_test(self):
        """A fixed sum leaves the treasury only through cwic_fin_charge, or straight after its own test of the
        same sum against free cash (the two dilemma answers of the venture engine)."""
        tested = 0
        for path in my_scripts():
            code = code_of(path)
            for found in re.finditer(r"set_temp_variable = \{ money_change_temp = -\s*([\d.]+) \}", code):
                before = code[:found.start()].rstrip()
                test = "limit = { NOT = { check_variable = { cwic_fin_free < " + found[1] + " } } }"
                self.assertTrue(before.endswith(test), f"{path.name} pays {found[1]} straight from the treasury: use cwic_fin_charge")
                tested += 1
        self.assertEqual(tested, 2)

    def test_only_the_finance_file_names_the_economys_routine(self):
        for path in my_scripts():
            if path.name != "CWIC_Finance_Cash.txt":
                self.assertNotIn("cwic_trade_held", code_of(path), path.name)
        self.assertEqual(code_of(MOD / NEW_FILES[0]).count("cwic_trade_held = yes"), 1)

    def test_every_payment_step_reads_free_cash_first(self):
        """Each step that compares a sum with cwic_fin_free has, in its own file, a call that sets it."""
        for path in my_scripts():
            code = code_of(path)
            if "cwic_fin_free" in code.replace("cwic_fin_free_cash", ""):
                self.assertTrue(re.search(r"cwic_fin_(free_cash|keep_held) = yes|cwic_vc_price_debit = yes"
                                          r"|\{ value = currentMoney subtract = cwic_fin_held \}", code), path.name)

    def test_the_economys_routine_still_gives_what_the_step_reads(self):
        text = (COMMON / "scripted_effects" / "IC_Trade_Scripted_Effects.txt").read_text(encoding="utf-8-sig", errors="replace")
        body = text.split("\ncwic_trade_held = {", 1)
        self.assertEqual(len(body), 2, "the economy renamed its routine: change CWIC_Finance_Cash.txt")
        self.assertIn("set_temp_variable = { cwic_trq_held = 0 }", body[1].split("\n}", 1)[0])

    def test_mine_collide_with_none_of_the_economys_temporaries(self):
        taken = ("cwic_trq_held", "cwic_trq_held_x", "cwic_trq_held_f", "cwic_trq_held_fx", "cwic_frt_canal",
                 "cwic_thd_i", "cwic_thd_v", "cwic_thd_f", "cwic_thd_r")
        for path in my_scripts():
            if path.name == "CWIC_Finance_Cash.txt":
                continue
            code = code_of(path)
            for name in taken:
                self.assertIsNone(re.search(rf"\b{name}\b", code), f"{path.name} uses {name}, which cwic_trade_held overwrites")

    def test_new_files_line_ends_and_characters(self):
        for rel in NEW_FILES:
            data = (MOD / rel).read_bytes()
            self.assertEqual(data.startswith(b"\xef\xbb\xbf"), rel.endswith(".yml"), rel)
            text = data.decode("utf-8-sig")
            self.assertNotIn("\n", text.replace("\r\n", ""), f"{rel}: CRLF throughout")
            self.assertTrue(text.isascii(), rel)
            self.assertNotIn("$", text, rel)
            if rel.endswith(".txt"):
                code = re.sub(r'#[^\n]*|"[^"]*"', "", text)
                self.assertEqual(code.count("{"), code.count("}"), rel)
                for inner in re.findall(r"NOT = \{((?:[^{}]|\{[^{}]*\})*)\}", code):
                    self.assertEqual(len(re.findall(r"\w+ [=<>] (?:\{[^{}]*\}|\S+)", inner)), 1, f"{rel}: one condition per NOT")

    def test_the_steps_are_the_ones_the_fixture_runs(self):
        self.assertEqual(sorted(FINANCE), ["cwic_fin_charge", "cwic_fin_collect", "cwic_fin_free_cash", "cwic_fin_keep_held"])
        self.assertEqual(sorted(FINANCE_CHECKS), ["cwic_fin_can_spend", "cwic_fin_has_free_cash"])

    def test_the_text_key_the_decisions_use_exists(self):
        text = (MOD / NEW_FILES[3]).read_text(encoding="utf-8-sig")
        self.assertIn(' CWIC_fin_tt_can_spend:0 "', text)
        used = sum(code_of(path).count("tooltip = CWIC_fin_tt_can_spend") for path in my_scripts())
        self.assertEqual(used, 20, "the two hub decisions and the Soviet desk's eighteen conditions")


if __name__ == "__main__":
    unittest.main()
