"""Run actual lending decisions, buttons, financial closes and text selectors offline."""
import copy
import datetime as dt
import json
import re
import unittest

import lending
from test_banking import (BankCountry, ONE, PACK, SCREEN_GUI, SCREEN_SGUI, TRIGGERS,
                          bb, br, get, getall, load_blocks, parse)


OFFERS = PACK["lending"]["offers"]
CHOICES = load_blocks(bb.DECISIONS)["CWIC_bank_lending"]
SCREEN = get(get(parse(SCREEN_SGUI.read_text(encoding="utf-8")), "scripted_gui"), "cwic_banking_screen")
SELECTORS = {get(b, "name"): getall(b, "text") for b in getall(parse(bb.SLOC.read_text(encoding="utf-8")), "defined_text")}
ENGLISH = dict(re.findall(r'^\s+(\w+):0 "([^"]*)"$', bb.YML.read_text(encoding="utf-8-sig"), re.M))


def country(tag="USA", year=1960, **kw):
    c = BankCountry(tag=tag, year=year, **kw)
    c.saved.update(available_liquidity=10 * ONE, cwic_bank_base_pool=10 * ONE)
    c.run("cwic_bank_init_country")
    return c


def selected(c, suffix):
    rows = SELECTORS["GetCWICBankLoan" + suffix]
    return ENGLISH[next(get(r, "localization_key") for r in rows if c.limit(get(r, "trigger", [])))]


def click(c, key):
    c.execute(get(get(SCREEN, "effects"), f"bank_bl_btn_{key}_click"))


def decision(c, key):
    body = get(CHOICES, f"CWIC_bank_credit_{key}")
    c.execute(get(get(body, "complete_effect"), "hidden_effect"))


def close(c):
    c.temp.clear()
    c.saved["global.num_days"] += 30 * ONE
    c.run("cwic_bl_close_month")


class Lending(unittest.TestCase):
    def test_country_coverage_ui_decisions_and_immutable_ids(self):
        self.assertEqual(set(OFFERS), {"USA", "JAP", "ENG", "WGR", "FRA", "SWI", "default"})
        for i, tag in enumerate(("USA", "ENG", "JAP", "FRA", "WGR", "SWI", "default")):
            for side, row in zip("ab", OFFERS[tag]):
                c = country(tag if tag != "default" else "ETH", year=1980)
                self.assertEqual(row["id"], 2*i + (1 if side == "a" else 2))
                self.assertIn(row["project"], selected(c, side.upper()+"Title"))
                self.assertIn(row["project"].lower(), selected(c, side.upper()+"Decision"))
                self.assertEqual(row["brief"], selected(c, side.upper()+"Brief"))
                self.assertEqual(selected(c, side.upper()+"Cost"), "Lend $" + str(row["treasury_m"]) + "M")
                self.assertIn(f"{row['months']} months", selected(c, side.upper()+"Terms"))
                d = get(CHOICES, "CWIC_bank_credit_"+side)
                self.assertTrue(c.limit(get(d, "visible")))
                self.assertTrue(c.limit(get(get(SCREEN, "triggers"), f"bank_bl_btn_{side}_click_enabled")))
                tooltip = get(get(d, "available"), "custom_trigger_tooltip")
                self.assertTrue(c.limit([r for r in tooltip if r[0] != "tooltip"]))
                self.assertIn(get(tooltip, "tooltip"), ENGLISH)
                other = copy.deepcopy(c)
                click(c, side)
                decision(other, side)
                self.assertEqual(c.saved, other.saved)
                self.assertEqual(c.saved["cwic_bl_case"], row["id"] * ONE)
                self.assertFalse(c.limit(get(d, "visible")))
                self.assertEqual(selected(c, "ActiveTitle"), selected(c, side.upper()+"Title"))
                self.assertEqual(c.saved["currentMoney"], 100 * ONE - row["treasury_m"] * 100)
                self.assertEqual(c.saved["available_liquidity"], 10 * ONE - row["bank_m"] * 100)
                self.assertEqual(c.saved["outcrowding_limit"], c.saved["available_liquidity"])
                signed = c.saved.copy()
                for attempt in "ab":
                    click(c, attempt)
                    decision(c, attempt)
                c.run("cwic_bl_close_month")
                self.assertEqual(signed, c.saved)
                self.assertFalse(any("debt" in k.lower() for k in c.saved))

    def test_all_fourteen_balances_and_cash_through_maturity(self):
        for tag, offers in OFFERS.items():
            for side, row in zip("ab", offers):
                with self.subTest(tag=tag, side=side):
                    c = country(tag if tag != "default" else "PER")
                    cash = c.value("currentMoney")
                    click(c, side)
                    balance = row["treasury_m"] * ONE
                    bank = row["bank_m"] * ONE
                    interest = 0
                    for n in range(row["months"], 0, -1):
                        self.assertEqual(c.value("cwic_bl_left"), n*ONE)
                        self.assertEqual(c.value("cwic_bank_mod_build"), row["construction_pct"]*1000)
                        self.assertEqual(c.value("cwic_bank_mod_ic"), row["output_pct"]*1000)
                        # Repricing a sovereign loan must never reprice these fixed loans.
                        c.saved["cwic_bank_policy_rate"] = 10 * ONE
                        c.run("cwic_bank_sync_stress_and_modifiers")
                        if n == row["months"] // 2:
                            # Only persistent values survive the synthetic reload.
                            fresh = country(c.tag)
                            fresh.saved = json.loads(json.dumps(c.saved))
                            fresh.flags, fresh.modifiers = set(c.flags), set(c.modifiers)
                            c = fresh
                        interest += balance * int(row["apr"]*10) // 12000
                        balance -= balance // n
                        bank -= bank // n
                        close(c)
                        self.assertEqual(c.value("cwic_bl_balance"), balance)
                        self.assertEqual(c.value("cwic_bl_private"), bank)
                        self.assertEqual(c.value("cwic_bl_earned"), interest)
                        self.assertEqual(c.value("cwic_bl_balance")+c.value("cwic_bl_paid"), row["treasury_m"]*ONE)
                        self.assertEqual((c.value("currentMoney")-cash)*1000+c.value("cwic_bl_cash_carry"), interest-balance)
                        self.assertEqual(c.value("outcrowding_limit"), 10*ONE-bank//1000)
                        prev = c.saved.copy()
                        c.run("cwic_bl_close_month")
                        self.assertEqual(c.saved, prev)
                    self.assertEqual(c.value("cwic_bl_left"), 0)
                    self.assertEqual(c.value("cwic_bank_mod_build"), 0)
                    self.assertEqual(c.value("cwic_bank_mod_ic"), 0)
                    self.assertEqual(c.value("cwic_bl_lost"), 0)
                    self.assertTrue(c.limit(TRIGGERS["cwic_bl_open"]))

    def test_loan_losses_and_recovery(self):
        c = country()
        click(c, "a")
        capital = c.value("cwic_bank_capital")
        for npl, loss in ((16, 0.2), (26, 0.5)):
            c.saved["cwic_bank_npl_pct"] = npl*ONE
            c.run("cwic_bank_sync_stress_and_modifiers")
            before = c.value("cwic_bl_lost")
            close(c)
            self.assertEqual(c.value("cwic_bl_lost")-before, br.raw(loss))
            self.assertEqual(c.value("cwic_bl_earned"), 0)
            self.assertIn("Impaired", selected(c, "Status"))
            self.assertIn("suspended", selected(c, "ActiveReturn"))
            self.assertLess(c.value("cwic_bank_mod_ic"), 0)
        self.assertEqual(c.value("cwic_bl_bank_loss"), br.raw(2.8))
        self.assertEqual(capital-c.value("cwic_bank_capital"), br.raw(.0028))
        c.saved["cwic_bank_npl_pct"] = 0
        c.flags.add("CWIC_DEFAULTED")
        c.run("cwic_bank_sync_stress_and_modifiers")
        close(c)
        self.assertEqual(c.value("cwic_bl_lost"), br.raw(1.2))
        self.assertEqual(c.value("cwic_bank_mod_build"), 0)
        c.flags.discard("CWIC_DEFAULTED")
        close(c)
        self.assertGreater(c.value("cwic_bl_earned"), 0)
        self.assertEqual(c.value("cwic_bank_mod_ic"), br.raw(.02))
        for _ in range(20):
            close(c)
        self.assertEqual(c.value("cwic_bl_lost")+c.value("cwic_bl_paid"), 24*ONE)

    def test_fractional_losses_carry_across_repeated_programmes(self):
        c = country("PER")
        cash, capital = c.value("currentMoney"), c.value("cwic_bank_capital")
        loss, income = 0, 0
        for side in "aba":
            c.flags.discard("CWIC_DEFAULTED")
            click(c, side)
            c.flags.add("CWIC_DEFAULTED")
            while c.value("cwic_bl_left"):
                close(c)
            loss += c.value("cwic_bl_bank_loss")
            income += c.value("cwic_bl_earned") - c.value("cwic_bl_lost")
            self.assertEqual((capital-c.value("cwic_bank_capital"))*1000 + c.value("cwic_bl_loss_carry"), loss)
            self.assertEqual((c.value("currentMoney")-cash)*1000 + c.value("cwic_bl_cash_carry"), income)

    def test_dated_openings_and_renames(self):
        for tag, side, first in (("WGR", "a", dt.date(1957, 5, 2)), ("JAP", "b", dt.date(1951, 4, 1))):
            c = country(tag, year=first.year)
            c.today = first - dt.timedelta(days=1)
            click(c, side)
            self.assertIn("Applications open", selected(c, side.upper()+"Return"))
            self.assertEqual(c.value("cwic_bl_left"), 0)
            c.today = first
            click(c, side)
            self.assertGreater(c.value("cwic_bl_left"), 0)
        c = country("JAP", year=1953)
        click(c, "a")
        self.assertIn("Chiyoda", selected(c, "ActiveTitle"))
        c.saved["global.year"] = 1954*ONE
        self.assertIn("Mitsubishi", selected(c, "ActiveTitle"))
        self.assertEqual(c.value("cwic_bl_case"), 5*ONE)
        self.assertEqual(c.value("currentMoney"), br.raw(99.982))
        for tag, suffix, label in (("USA", "B", "United States"), ("SWI", "B", "UBS"), ("FRA", "A", "BNP Paribas"),
                                   ("JAP", "B", "Development Bank of Japan"), ("ENG", "B", "3i Group")):
            self.assertIn(label, selected(country(tag, 2002), suffix+"Title"))

    def test_blocked_and_rechecked_funding(self):
        for reason in ("cash", "credit", "default", "war", "debug", "disabled", "crunch", "not_ready"):
            with self.subTest(reason=reason):
                c = country()
                if reason == "cash":
                    c.saved["currentMoney"] = br.raw(.024)
                elif reason == "credit":
                    c.saved["available_liquidity"] = br.raw(.09599)
                elif reason == "default":
                    c.flags.add("CWIC_DEFAULTED")
                elif reason == "war":
                    c.civil_war = True
                elif reason == "debug":
                    c.global_flags.add("cwic_debug_skip_econ")
                elif reason == "disabled":
                    c.economy = False
                elif reason == "crunch":
                    c.saved["cwic_bank_stress_tier"] = 2*ONE
                else:
                    c.flags.discard("cwic_bank_initialized")
                before = c.saved.copy()
                decision(c, "a")
                click(c, "a")
                self.assertEqual(c.saved, before)
        c = country(money=.02401)
        c.saved["available_liquidity"] = br.raw(.096)
        click(c, "a")
        self.assertEqual(c.value("available_liquidity"), 0)
        self.assertEqual(c.value("currentMoney"), 1)
        c.global_flags.add("cwic_debug_skip_econ")
        close(c)
        self.assertEqual(c.value("cwic_bl_left"), 24*ONE)

    def test_ai_and_legacy_country(self):
        c = country("JAP", 1949)
        c.ai = True
        close(c)
        self.assertEqual(c.value("cwic_bl_case"), 5*ONE)
        for _ in range(18):
            close(c)
        self.assertEqual(c.value("cwic_bl_left"), 0)
        close(c)
        self.assertEqual(c.value("cwic_bl_left"), 0)
        c.saved["global.year"] = 1952*ONE
        close(c)
        self.assertEqual(c.value("cwic_bl_case"), 6*ONE)
        c = country("ETH", money=.2)
        c.ai = True
        close(c)
        self.assertEqual(c.value("cwic_bl_left"), 0)

    def test_incompatible_data_is_rejected(self):
        for field, bad in (("institution_slot", 11), ("id", 2), ("months", 0), ("bank_m", -1), ("opens", "1953-02-30")):
            data = copy.deepcopy(PACK)
            data["lending"]["offers"]["USA"][0][field] = bad
            with self.assertRaises(ValueError):
                lending.validate(data)

    def test_panels_and_localisation(self):
        gui = get(get(parse(SCREEN_GUI.read_text(encoding="utf-8")), "guiTypes"), "containerWindowType")
        tr = get(SCREEN, "triggers")
        c = country()
        c.run("cwic_bank_click_lending")
        self.assertEqual(c.value("cwic_bank_page"), 4*ONE)
        for active in (False, True):
            boxes = []
            for kind, _, widget in gui:
                if kind not in ("buttonType", "instantTextboxType"):
                    continue
                name = get(widget, "name")
                if not c.limit(get(tr, name+"_visible", [])):
                    continue
                pos = get(widget, "position")
                x, y = int(get(pos,"x")), int(get(pos,"y"))
                w, h = int(get(widget,"maxWidth",94)), int(get(widget,"maxHeight",31))
                if get(widget,"quadTextureSprite") == "GFX_button_110x34":
                    w, h = 110, 34
                if name == "bank_close":
                    w, h = 28, 28
                self.assertTrue(x+w <= 520 and y+h <= 470, name)
                for other, x1, y1, w1, h1 in boxes:
                    self.assertFalse(x < x1+w1 and x+w > x1 and y < y1+h1 and y+h > y1, (name, other))
                boxes.append((name,x,y,w,h))
            names = {item[0] for item in boxes}
            self.assertEqual("bank_bl_btn_a" in names, not active)
            self.assertEqual("bank_bl_balance" in names, active)
            self.assertNotIn("bank_exim", names)
            click(c, "a")
        for key in ("CWIC_bank_lending", "CWIC_bank_credit_a", "CWIC_bank_credit_b"):
            for suffix in ("", "_desc"):
                self.assertIn(key+suffix, ENGLISH)
        for value in ENGLISH.values():
            for selector in re.findall(r"\[(GetCWICBankLoan\w+)\]", value):
                self.assertIn(selector, SELECTORS)


if __name__ == "__main__":
    unittest.main()
