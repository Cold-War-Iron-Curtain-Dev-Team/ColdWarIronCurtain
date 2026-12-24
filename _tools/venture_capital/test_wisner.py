"""Wisner's grant accounts. Run the generated tables and the campaign's actual event branches offline."""
import datetime as dt
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_covert as tc  # noqa: E402
from test_covert import BOOK, HOLDING, ONE, SLOT, Pair, bc, cr, fp, get, parse  # noqa: E402

DECISIONS = get(parse(bc.DECISIONS.read_text(encoding="utf-8")), bc.CATEGORY)
EVENTS = {get(row, "id"): row for kind, _, row in
          parse((tc.MOD / "events/CWIC_Venture_Capital_Events.txt").read_text(encoding="utf-8-sig")) if kind == "country_event"}
GRANTS = BOOK["design"]["network"]["grants"]
GRANT_TEXT = tc.MOD / "common/scripted_localisation/CWIC_Covert_Book_Grants.txt"


def selected_text(country, selector):
    path = bc.SLOC if selector == "GetCWICAsiaGrant" else GRANT_TEXT
    defined = next(row for kind, _, row in parse(path.read_text(encoding="utf-8"))
                   if kind == "defined_text" and get(row, "name") == selector)
    return next(get(entry, "localization_key") for key, _, entry in defined
                if key == "text" and country.limit(get(entry, "trigger", [])))


def shown(country, key, today):
    country.today = dt.date.fromisoformat(today)
    return country.limit(get(get(DECISIONS, "CWIC_cb_open_" + key), "visible"))


def options(country, event):
    return {get(row, "name"): row for key, _, row in EVENTS[event] if key == "option" and country.limit(get(row, "trigger", []))}


class Grants(unittest.TestCase):
    def test_dates_and_company_refusal_are_independent(self):
        country = Pair(self).country
        country.global_flags.add("cwic_vc_wisner_refused")
        country.arrays["cwic_cb_state"][5] = ONE
        for key, start, end in (("free_asia", "1951-03-12", "1967-02-14"), ("afme", "1951-05-01", "1967-02-14"),
                                ("usnsa", "1952-01-01", "1967-02-14"), ("encounter", "1953-10-01", "1964-01-01")):
            self.assertFalse(shown(country, key, (dt.date.fromisoformat(start) - dt.timedelta(days=1)).isoformat()))
            self.assertTrue(shown(country, key, start), key)
            self.assertFalse(shown(country, key, end))
            self.assertFalse(shown(country, key, "1980-01-01"))
        self.assertFalse(shown(country, "cat", "1953-01-01"))
        country.global_flags.add("cwic_vc_church_committee_ban")
        self.assertFalse(shown(country, "free_asia", "1953-01-01"))

    def test_rename_and_agreement_share_a_slot(self):
        p = Pair(self)
        p.open(16, 1951)
        for year, name in ((1953, "first"), (1954, "later"), (1960, "later")):
            p.country.saved["global.year"] = year * ONE
            self.assertEqual(selected_text(p.country, "GetCWICAsiaGrant"), "CWIC_cb_asia_" + name)
            self.assertFalse(shown(p.country, "free_asia", f"{year}-05-01"))
            self.assertEqual(p.country.arrays["cwic_cb_since"][16], 1951 * ONE)

    def test_student_withdrawal_waits_for_the_final_settlement(self):
        p = Pair(self)
        p.open(18, 1952)
        c = p.country
        decision = get(DECISIONS, "CWIC_cb_end_usnsa")
        blocks = [row for key, _, row in get(decision, "ai_will_do") if key == "modifier"]
        for day, settled, blocked in (("1966-12-31", 1966, True), ("1967-01-01", 1966, True), ("1967-01-01", 1967, False)):
            c.today = dt.date.fromisoformat(day)
            c.saved["global.cwic_cb_year"] = settled * ONE
            self.assertEqual(any(c.limit([rule for rule in row if rule[0] != "factor"]) for row in blocks), blocked)

    def test_budget_series_and_full_student_total(self):
        p = Pair(self)
        p.open(16, 1951)
        self.assertEqual(p.twin.paid, fp.raw("0.15"))
        for year, amount in enumerate(("1.4", "3.9", "3.1", "5.1", "5.6", "6.5", "6.8", "6.8"), 1952):
            before = p.twin.paid
            p.settle(year)
            self.assertEqual(p.twin.paid - before, fp.raw(amount))
        self.assertEqual(p.twin.since[16], 1951 * ONE)
        self.assertEqual([HOLDING["afme"].flow(y) for y in (1952, 1958, 1960)], [-ONE // 2, -3 * ONE // 4, -ONE])
        p = Pair(self)
        p.open(18, 1952)
        for year in range(1952, 1967):
            p.settle(year)
        self.assertEqual(p.twin.paid, fp.raw("3.5"))
        self.assertEqual(p.twin.paid_tech, 0)
        self.assertIn("cwic_cb_funded_usnsa", p.country.flags)

    def test_the_journal_requires_the_congress_and_shares_its_budget(self):
        p = Pair(self)
        self.assertFalse(p.open(19, 1953))
        self.assertFalse(shown(p.country, "encounter", "1953-10-01"))
        p.open(5, 1950)
        self.assertTrue(shown(p.country, "encounter", "1953-10-01"))
        p.open(19, 1953)
        self.assertTrue(p.country.limit(get(get(DECISIONS, "CWIC_cb_end_congress"), "visible")))
        self.assertIsNone(get(get(DECISIONS, "CWIC_cb_end_congress"), "available"))
        for year in range(1953, 1964):
            before = p.twin.paid
            p.settle(year)
            self.assertEqual(p.twin.paid - before, fp.raw("0.5"))
        self.assertIn("cwic_cb_funded_encounter", p.country.flags)
        p.close(5, 1964)
        self.assertEqual((p.twin.state[19], p.twin.held()), (2 * ONE, 0))
        self.assertFalse(p.open(19, 1964))
        p = Pair(self)
        p.open(5, 1950)
        p.open(19, 1953)
        p.country.today = dt.date(1964, 1, 1)
        p.country.step("cwic_cb_maybe_ask")
        p.twin.review_calendar(p.country.today, p.k)
        p.same("divestment")
        self.assertEqual(p.twin.state[19], 2 * ONE)
        self.assertEqual(p.twin.state[5], ONE)
        self.assertEqual(HOLDING["congress"].flow(1964), -ONE // 2)

    def test_legacy_save_retains_its_original_line_and_answers_until_withdrawal(self):
        p = Pair(self)
        self.assertEqual([SLOT[key] for key in GRANTS], [16, 17, 18, 19])
        self.assertEqual(cr.lines_of_record(BOOK, False), 11)
        for name in bc.ARRAYS + bc.QUESTION_ARRAYS:
            p.country.arrays["cwic_cb_" + name] = [0] * (1 if name in bc.QUESTION_ARRAYS else 16)
        for name, index, value in (("state", 6, ONE), ("since", 6, 1950 * ONE), ("asked", 0, ONE), ("answered", 0, 2 * ONE)):
            p.country.arrays["cwic_cb_" + name][index] = getattr(p.twin, name)[index] = value
        p.country.step("cwic_cb_sync")
        p.same("old account")
        p.settle(1952)
        self.assertEqual(p.twin.paid, 2 * ONE)
        for key in GRANTS:
            self.assertFalse(shown(p.country, key, "1956-06-01"))
            self.assertFalse(p.open(SLOT[key], 1956))
        p.close(6, 1956)
        self.assertFalse(p.open(6, 1956))
        self.assertTrue(shown(p.country, "afme", "1956-06-01"))
        self.assertTrue(p.open(17, 1956))
        p.settle(1957)
        self.assertEqual(p.twin.paid, fp.raw("2.5"))
        self.assertEqual(p.twin.answered, [2 * ONE, 0])

    def test_transmitters_need_cash_and_a_current_grant(self):
        day = dt.date(1953, 4, 15)
        for scenario in ("buy", "stop", "cash", "withdraw", "lapse", "ai"):
            p = Pair(self, k="20", exposure="20")
            p.open(16, 1951)
            self.assertEqual(p.ask(day - dt.timedelta(days=1)), [])
            self.assertEqual(p.ask(day, human=scenario != "ai"), [2])
            self.assertEqual(p.ask(day), [])
            self.assertEqual(p.country.pages, [] if scenario == "ai" else ["cwic_cb.2"])
            if scenario == "withdraw":
                p.close(16, 1953)
            if scenario == "cash":
                p.money("10")
                p.trade_held("10")
            if scenario == "lapse":
                p.ask(dt.date(1953, 5, 1))
            before, meter = p.twin.paid, p.twin.exposure
            p.answer(2, 1 if scenario == "stop" else 2)
            self.assertFalse(p.answer(2, 2))
            success = scenario == "buy"
            self.assertEqual(p.twin.paid - before, ONE // 2 if success else 0)
            self.assertEqual(p.twin.exposure - meter, 3 * ONE if success else 0)
            self.assertEqual(p.twin.transmitters, success)
            self.assertEqual(p.twin.effects()["propaganda_mission_factor"], fp.raw("0.05") if success else 0)
            if success:
                p.money("0")
                p.settle(1954)
                self.assertEqual(p.twin.effects()["propaganda_mission_factor"], 0)
                p.money("10")
                p.settle(1955)
                self.assertEqual(p.twin.effects()["propaganda_mission_factor"], fp.raw("0.05"))
                p.close(16, 1956)
                self.assertEqual(p.twin.effects()["propaganda_mission_factor"], 0)
        late = Pair(self)
        self.assertFalse(late.answer(2, 3))
        late.open(16, 1954)
        self.assertEqual(late.ask(dt.date(1954, 1, 1)), [])
        self.assertEqual(late.twin.answered, [0, 0])


class Disclosure(unittest.TestCase):
    def day(self, p, iso):
        c = p.country
        c.global_flags.add("cwic_vc_era_booted")
        c.today = dt.date.fromisoformat(iso)
        c.saved["global.year"] = c.today.year * ONE
        # Dates here jump over settlements. Refresh the UI before exercising the daily step.
        c.step("cwic_cb_sync")
        before = len(c.pages)
        c.step("cwic_cb_usa_calendar")
        expected = p.twin.review_calendar(c.today, p.k)
        self.assertEqual(c.pages[before:], expected)
        del c.pages[before:]  # National events have just been checked separately from book notices.
        p.same(iso)
        return expected

    def test_wurlitzer_and_jewels_use_the_us_book_after_refusal(self):
        # Execute each US block in country scope, after the outer date and existence checks.
        milestones = tc.blocks(tc.VC_ENGINE, only=("cwic_vc_check_milestones",))["cwic_vc_check_milestones"]
        def dispatch(country, flag):
            block = next(body for key, _, body in milestones if key == "if" and get(body, "set_global_flag") == flag)
            country.execute(get(get(block, "if"), "USA"))

        for slot, example in ((16, "asia"), (17, "afme"), (18, "student"), (5, "congress"), (3, None)):
            p = Pair(self)
            c = p.country
            c.global_flags.add("cwic_vc_wisner_refused")
            p.open(slot, 1952)
            dispatch(c, "cwic_vc_ms_wurlitzer_1952")
            self.assertEqual(c.pages, ["cwic_vc.18"] if example else [])
            if example:
                self.assertEqual(selected_text(c, "GetCWICWisnerExample"), "cwic_vc.18." + example)
            c.pages.clear()
            p.settle(1953)
            p.close(slot, 1966)
            dispatch(c, "cwic_vc_ms_jewels_1973")
            self.assertEqual(c.pages, ["cwic_vc.23"] if example else [])

    def test_no_receipts_no_story(self):
        for choice in ("empty", "unpaid", "radio", "firm"):
            p = Pair(self)
            if choice == "unpaid":
                p.open(18, 1952)
                p.money("0")
                p.settle(1953)
                self.assertFalse(p.twin.funded)
                p.close(18, 1954)
            elif choice == "radio":
                p.open(3, 1950)
            elif choice == "firm":
                p.open(0, 1950)
            self.assertEqual(self.day(p, "1967-02-14"), [])
            self.assertEqual(self.day(p, "1967-03-29"), [])
            self.assertEqual(self.day(p, "1980-01-01"), [])

    def test_previous_receipts_survive_closure_and_exposure_is_frozen_at_publication(self):
        for slot, amount in ((18, 39), (17, 40)):
            p = Pair(self)
            p.open(slot, 1952)
            p.settle(1953)
            p.close(slot, 1966)
            p.meter(amount * ONE)
            self.assertEqual(self.day(p, "1967-02-13"), [])
            self.assertEqual(self.day(p, "1967-02-14"), ["cwic_vc.5"])
            self.assertEqual(self.day(p, "1967-02-15"), [])
            page = EVENTS["cwic_vc.5"]
            p.country.execute(get(page, "immediate"))
            p.meter(0)
            desc = [get(row, "text") for k, _, row in page if k == "desc" and p.country.limit(get(row, "trigger"))]
            self.assertEqual(desc, ["cwic_vc.5.d" if slot == 18 else "cwic_vc.5.d_grants"])
            self.assertEqual(list(options(p.country, "cwic_vc.5")), ["cwic_vc.5.a" if amount > 39 else "cwic_vc.5.b"])
            self.assertEqual(self.day(p, "1967-03-29"), ["cwic_vc.22"])
            self.assertEqual(list(options(p.country, "cwic_vc.22")), ["cwic_vc.22.c"])

    def test_the_review_closes_only_covered_accounts_and_only_once(self):
        for comply in (True, False):
            p = Pair(self, money="1000")
            p.country.global_flags.add("cwic_vc_wisner_refused")
            for slot in (3, 4, 5, 16, 17, 18):
                p.open(slot, 1952)
            p.settle(1966)
            self.assertEqual(self.day(p, "1967-02-14"), ["cwic_vc.5"])
            self.assertEqual(self.day(p, "1967-03-28"), [])
            self.assertEqual(self.day(p, "1967-03-29"), ["cwic_vc.22"])
            self.assertEqual(self.day(p, "1967-03-30"), [])
            page = options(p.country, "cwic_vc.22")
            self.assertEqual(set(page), {"cwic_vc.22.a", "cwic_vc.22.b"})
            p.meter(50 * ONE)
            for decision in (comply, comply, not comply):
                p.country.execute(get(page["cwic_vc.22.a" if decision else "cwic_vc.22.b"], "hidden_effect"))
                p.twin.review(decision)
                p.same("policy is taken once")
            self.assertEqual(p.twin.exposure, (35 if comply else 65) * ONE)
            self.assertEqual(selected_text(p.country, "GetCWICGrantReview"),
                             "cwic_vc.23.complied" if comply else "cwic_vc.23.continued")
            self.day(p, "1967-12-30")
            for key in ("congress", "free_asia", "afme", "usnsa"):
                visible = get(get(DECISIONS, "CWIC_cb_end_" + key), "visible")
                self.assertEqual(p.country.limit(visible), not comply)
            self.assertTrue(p.twin.active_grants())
            if comply:
                self.assertFalse(p.open(19, 1967))
            self.day(p, "1967-12-31")
            self.assertEqual(p.twin.active_grants(), not comply)
            self.assertEqual(p.twin.exposure, (35 if comply else 65) * ONE)
            self.assertEqual(p.twin.state[3:5], [ONE, ONE])
            before = p.twin.paid
            p.settle(1967)
            self.assertEqual(p.twin.paid - before, sum(-h.flow(1967) for h in p.twin.holdings if p.twin.state[h.slot] == ONE))
            self.day(p, "1968-01-02")
            if not comply:
                self.assertIn("cwic_cb_katzenbach_continued", p.country.flags)
                for key in ("cwic_vc.7.a", "cwic_vc.7.b"):
                    row = next(r for k, _, r in EVENTS["cwic_vc.7"] if k == "option" and get(r, "name") == key)
                    p.country.execute(get(row, "hidden_effect"))
                    for grant in BOOK["design"]["network"]["review"]:
                        p.twin.close(SLOT[grant], 1975, p.k, relief=False)
                    p.same("1975 inquiry")
                    self.assertFalse(p.twin.active_grants())

    def test_late_start_and_existing_milestones_are_silent(self):
        c = Pair(self).country
        c.global_flags.update(["cwic_vc_era_booted", "cwic_vc_ms_katzenbach_1967", "cwic_vc_ms_ramparts_1967"])
        c.step("cwic_cb_open", slot=16, open_year=1951)
        for year in (1967, 1980):
            c.today = dt.date(year, 5, 1)
            c.saved["global.year"] = year * ONE
            c.step("cwic_cb_maybe_ask")
        self.assertEqual(c.pages, [])
        text = tc.VC_ENGINE.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"id = cwic_vc\.(5|22) \}")
        self.assertIn("cwic_cb_usa_active_grants = yes", text)
        self.assertIn("cwic_cb_katzenbach_continued", text)

    def test_event_branches_resolve_to_english(self):
        english = (tc.MOD / "localisation/english/CWIC_Venture_Capital_Events_l_english.yml").read_text(encoding="utf-8-sig")
        loc = dict(re.findall(r'^ ([\w.]+):0 "([^"]*)"$', english, re.MULTILINE))
        script = GRANT_TEXT.read_text(encoding="utf-8")
        self.assertIn(get(get(options(Pair(self).country, "cwic_vc.18")["cwic_vc.18.a"], "add_tech_bonus"), "name"), loc)
        selectors = {get(row, "name") for kind, _, row in parse(script) if kind == "defined_text"}
        self.assertEqual(set(re.findall(r"\[(GetCWIC(?:Grant|Wisner)\w+)\]", english)), selectors)
        self.assertTrue(set(re.findall(r"localization_key = ([\w.]+)", script)) <= loc.keys())
        for number in (1, 5, 7, 18, 22, 23):
            for key in re.findall(r"cwic_vc\.\d+\.[a-z_.]+", str(EVENTS[f"cwic_vc.{number}"])):
                self.assertIn(key, loc)


if __name__ == "__main__":
    unittest.main()
