"""Exercise the 1985-90 choices against the production dates, triggers and rewards."""
from collections import Counter
from datetime import date, timedelta
import re
import unittest

from check_scripts import MOD, date_bounds, parse, read_text
from check_transition import active, conditions, events, guard_for, option, pulse, script
from native_tests import render


reform = {int(key.split(".")[1]): node for key, node in events.items() if key.startswith("cwic89.")}
monthly = script("common/on_actions/CWIC_Reform_1989.txt").get("on_actions")
german = script("common/scripted_effects/CWIC_1980_calendar_A_F.txt").get("cwic80_calendar_DDR")
bloc = script("common/scripted_effects/CWIC_Reform_1989.txt")
decisions = script("common/decisions/CWIC_Reform_1989.txt").get("cwic89_programme")
ideas = script("common/ideas/CWIC_Reform_1989.txt").get("ideas").get("country")
gorbachev, romanov = "Mikhail Gorbachev", "Grigory Romanov"


def outcome(number, letter):
    return option(f"cwic89.{number}", letter)


def flags(number, letter):
    return {n.value for n in outcome(number, letter).children if n.key in ("set_country_flag", "set_global_flag")}


def ready(number, **context):
    return active(reform[number].get("trigger"), **context)


class Reform(unittest.TestCase):
    def test_calendar(self):
        # One delivery per start. Verify actual offsets and inclusive delivery dates.
        expected = {
            1: ("SOV", "1985-04-23", gorbachev), 2: ("SOV", "1986-07-15", gorbachev),
            3: ("SOV", "1987-06-30", gorbachev), 4: ("SOV", "1988-06-28", gorbachev),
            5: ("SOV", "1988-12-07", gorbachev), 6: ("SOV", "1989-03-26", gorbachev),
            7: ("SOV", "1989-03-26", romanov), 8: ("SOV", "1990-01-15", romanov),
            10: ("HUN", "1989-09-11", "Karoly Grosz"), 11: ("HUN", "1989-10-23", "Karoly Grosz"),
            20: ("DDR", "1989-10-18", "Erich Honecker"), 21: ("DDR", "1989-11-09", "Egon Krenz"),
            30: ("CZE", "1989-11-19", "Gustav Husak"), 31: ("CZE", "1989-12-29", "Gustav Husak"),
            40: ("BUL", "1989-11-10", "Todor Zhivkov"), 41: ("BUL", "1989-12-29", "Petar Mladenov"),
            50: ("ROM", "1989-12-21", "Nicolae Ceausescu"),
        }
        prerequisites = {6: flags(4, "a"), 7: flags(4, "b"), 8: flags(5, "b"), 31: flags(30, "a")}
        delivered = []
        for scope in monthly.children:
            for call in scope.get("effect").getall("if"):
                lower, upper = date_bounds(call.get("limit"))
                target = call.get("country_event")
                number = int(target.scalar("id").split(".")[1])
                delivered.append(number)
                tag, day, leader = expected[number]
                self.assertEqual(scope.key, "on_monthly_" + tag)
                start, end = max(lower), min(upper)
                self.assertEqual((start.day, end.day), (1, 1))
                self.assertIn((end - start).days, range(28, 32))
                delivery = start + timedelta(days=int(target.scalar("days")))
                self.assertEqual(delivery.isoformat(), day)
                self.assertEqual(reform[number].scalar("fire_only_once"), "yes")
                ctx = dict(leader=leader, tag=tag, flags=prerequisites.get(number, set()))
                self.assertTrue(ready(number, day=day, **ctx), number)
                self.assertFalse(ready(number, day=(delivery-timedelta(days=1)).isoformat(), **ctx))
                self.assertFalse(ready(number, day=day, communist=False, **ctx))
        self.assertCountEqual(delivered, expected.keys())
        self.assertEqual(set(reform) - set(delivered), {12, 13, 42, 51, 52})

    def test_mandates_and_guarantees(self):
        reformer = conditions.get("CWIC_collapse_reformer_in_moscow")
        opening = conditions.get("CWIC_eastern_opening")
        for leader in (gorbachev, romanov):
            for letter, contest in (("a", True), ("b", False)):
                ballot = flags(4, letter) | {"CWIC_poland_free"}
                ctx = dict(leader=leader, flags=ballot, day="1989-03-26")
                self.assertEqual(active(reformer, **ctx), contest)
                self.assertEqual(ready(6, **ctx), contest)
                self.assertEqual(ready(7, **ctx), not contest)
                self.assertEqual(active(opening, **ctx), contest)
                self.assertFalse(active(opening, flags=ballot | flags(5, "b"), leader=leader))
        self.assertFalse(active(reformer, leader="Gennady Yanayev", flags=flags(4, "a")))
        self.assertFalse(ready(1, day="1985-04-23", leader="Konstantin Chernenko"))
        stand_down = bloc.get("cwic89_stand_down")
        self.assertEqual(stand_down.scalar("clr_country_flag"), "cwic89_guarantees")
        self.assertEqual(decisions.get("cwic89_recall_orders").get("complete_effect").scalar("cwic89_stand_down"), "yes")
        self.assertEqual(outcome(8, "a").scalar("cwic89_stand_down"), "yes")
        self.assertFalse(ready(8, day="1990-01-15", flags=flags(5, "a")))

    def test_soviet_rewards(self):
        self.assertTrue(active(guard_for(outcome(3, "a"), "add_political_power", "-10"), flags=flags(1, "a")))
        self.assertFalse(active(guard_for(outcome(3, "a"), "add_political_power", "-10"), flags=flags(1, "b")))
        self.assertTrue(active(guard_for(outcome(4, "a"), "add_political_power", "-10"), flags=flags(2, "a")))
        delay = guard_for(outcome(2, "a"), "add_stability", "-0.03")
        self.assertTrue(active(delay, flags={"cwic80_delayed_bulletin"}))
        self.assertFalse(active(delay, flags={"cwic80_public_warning"}))
        union = script("events/cwic80_union.txt")
        talks = next(n for n in union.getall("country_event") if n.scalar("id") == "cwic80_union.1")
        penalty = guard_for(talks, "add_stability", "-0.02")
        self.assertTrue(active(penalty, flags=flags(3, "a") | flags(6, "a")))
        self.assertFalse(active(penalty, flags=flags(3, "a") | flags(6, "b")))
        discount = guard_for(talks, "add_political_power", "-10")
        self.assertTrue(active(discount, flags=flags(3, "a") | {"cwic80_republican_drafts"}))
        self.assertFalse(active(discount, flags=flags(3, "b") | {"cwic80_republican_drafts"}))

    def test_frontier_and_wall(self):
        for letter in "ab":
            transit = flags(10, letter)
            for number, tag in ((12, "AUS"), (13, "WGR")):
                self.assertEqual(ready(number, tag=tag, flags=transit), letter == "a")
            self.assertTrue(ready(11, tag="HUN", leader="János Kádár", day="1989-10-23", flags=transit))
        self.assertNotIn("cwic89_wall_open", flags(20, "a"))
        gate = conditions.get("cwic89_german_opening")
        self.assertFalse(active(gate))
        for letter in "abc":
            self.assertEqual(active(gate, flags=flags(21, letter)), letter == "a")
            self.assertEqual(outcome(21, letter).scalar("country_event") == "flavorger.103", letter == "a")
        self.assertTrue(active(gate, flags={"flavorger_wall"}))
        settlement = script("common/scripted_triggers/CWIC_European_Settlement.txt")
        self.assertEqual(settlement.get("cwic_eu_german_pair").scalar("cwic89_german_opening"), "yes")
        self.assertEqual(guard_for(german, "cwic_eu_implement", "yes").scalar("cwic_eu_can_implement"), "yes")
        self.assertFalse(ready(21, tag="DDR", leader="Egon Krenz", day="1989-11-09", flags={"flavorger_wall"}))
        self.assertFalse(ready(20, tag="DDR", leader="Egon Krenz", day="1989-10-18"))
        self.assertFalse(ready(11, tag="HUN", leader="Different leader", day="1989-10-23"))

    def test_negotiated_outcomes(self):
        for letter in "ab":
            self.assertEqual(ready(31, tag="CZE", leader="Gustav Husak", day="1989-12-29",
                                   flags=flags(30, letter)), letter == "a")
            self.assertTrue(ready(41, tag="BUL", leader="Petar Mladenov" if letter == "a" else "Todor Zhivkov",
                                  day="1989-12-29", flags=flags(40, letter)))
            self.assertEqual(ready(42, tag="TUR", flags=flags(41, letter)), letter == "a")
            self.assertEqual(ready(51, tag="ROM", leader="Nicolae Ceausescu", flags=flags(50, letter)), letter == "a")
        handover = next(n for n in outcome(41, "a").getall("if") if n.get("set_politics"))
        self.assertEqual(handover.get("set_politics").scalar("ruling_party"), "Social_Democratic")
        self.assertEqual(handover.get("set_politics").scalar("elections_allowed"), "yes")
        self.assertEqual(handover.get("create_country_leader").scalar("name"), "Petar Mladenov")
        for letter in "ab":
            self.assertEqual(active(handover.get("limit"), flags=flags(40, letter)), letter == "a")
            self.assertFalse(any(n.key == "set_politics" for n in outcome(40, letter).iter()))
        self.assertFalse(any(n.key == "set_politics" for n in outcome(41, "b").iter()))
        self.assertIn("cwic89_federal_compact", flags(31, "b"))
        self.assertNotIn("cwic89_federal_compact", flags(31, "a"))
        self.assertFalse(ready(51, tag="ROM", leader="Ion Iliescu", flags=flags(50, "a")))
        report = guard_for(reform[52], "news_event", "cwic_collapse.15")
        for letter in "ab":
            ctx = dict(tag="ROM", leader="Ion Iliescu", flags=flags(51, letter))
            self.assertEqual(active(report, day="1989-12-26", **ctx), letter == "a")
            self.assertFalse(active(report, day="1989-12-27", **ctx))

    def test_no_automatic_transfer(self):
        guard = guard_for(pulse, "set_global_flag", "CWIC_autumn_of_nations")
        self.assertFalse(active(guard, flags={"CWIC_poland_free"}))
        combined = {"CWIC_poland_free"} | flags(11, "a")
        self.assertTrue(active(guard, flags=combined))
        self.assertFalse(active(guard, flags=combined | flags(5, "b")))
        self.assertFalse(active(guard, flags=combined | flags(4, "b")))
        for event in reform.values():
            self.assertFalse(any(n.key in {"annex_country","cwic_leave_faction","dismantle_faction","set_autonomy"}
                                 for n in event.iter()))
        self.assertFalse(any(n.key == "create_country_leader" for n in pulse.iter()))
        for suffix, tags in (("A_F", ("DDR", "CZE", "BUL")), ("M_R", ("ROM",))):
            calendar = script(f"common/scripted_effects/CWIC_1980_calendar_{suffix}.txt")
            for tag in tags:
                self.assertFalse(any(n.key == "date" and n.value.startswith("1989.")
                                     for n in calendar.get("cwic80_calendar_"+tag).iter()))

    def test_news_and_successors(self):
        old = script("common/scripted_effects/IC_scripted_effects.txt").get("ic_pulse")
        self.assertFalse(any(n.value == "flavorger.103" for n in old.iter()))
        self.assertFalse(any(n.value in ("flavorger.108", "flavor90.1") for n in old.iter()))
        flavor = script("events/CWIC_Germany_Flavor.txt")
        reunion = next(n for n in flavor.getall("country_event") if n.scalar("id") == "flavorger.108")
        self.assertFalse(any(n.key == "annex_country" for n in reunion.iter()))
        self.assertTrue(any(n.key == "cwic_eu_can_implement" for n in reunion.iter()))
        self.assertTrue(any(n.key == "cwic_started_from_1949_bookmark" for n in reunion.iter()))
        gate = conditions.get("cwic89_german_opening").get("DDR")
        for flag in ("cwic89_border_closed", "cwic89_permits"):
            self.assertTrue(any(n.scalar("has_country_flag") == flag for n in gate.getall("NOT")))
        for filename, leaders in (("ROM - Romania", {"Nicolae Ceausescu"}),
                                  ("CZE - Czechoslovakia", {"Gustav Husak", "Milos Jakes"})):
            history = script("history/countries/" + filename + ".txt")
            incumbents = {n.scalar("name"): n for n in history.iter() if n.key == "create_country_leader"}
            for leader in leaders:
                self.assertIsNone(incumbents[leader].get("expire"))
        self.assertEqual(guard_for(reform[52], "news_event", "cwic_collapse.15").parent.key, "else_if")
        self.assertIsNone(outcome(51, "b").get("country_event"))

    def test_assets_and_observer(self):
        loc = MOD / "localisation/english/CWIC_Reform_1989_l_english.yml"
        self.assertTrue(loc.read_bytes().startswith(b"\xef\xbb\xbf"))
        strings = Counter()
        for line in read_text(loc).splitlines()[1:]:
            match = re.fullmatch(r' ([\w.]+):0 "[^"]+"', line)
            self.assertIsNotNone(match, line)
            strings[match[1]] += 1
        keys = {"cwic89_programme", "cwic89_programme_desc", "cwic89_delegates_tt", "cwic89_drafts_tt"}
        pictures = read_text(MOD / "interface/eventpictures.gfx")
        for event in reform.values():
            if event.scalar("picture"):
                self.assertIn('"'+event.scalar("picture")+'"', pictures)
        for root in [*reform.values(), decisions, bloc]:
            for n in root.iter():
                if n.key in ("title", "desc", "name", "custom_effect_tooltip") and n.value.startswith("cwic89"):
                    keys.add(n.value)
                if n.key == "add_timed_idea":
                    self.assertTrue(ideas.get(n.scalar("idea")))
                    self.assertGreater(int(n.scalar("days")), 0)
                if n.key == "create_country_leader":
                    self.assertTrue((MOD / n.scalar("picture")).is_file(), n.scalar("picture"))
                if n.key == "country_event" and n.parent:
                    call = n.value or n.scalar("id")
                    if call and call.startswith("cwic89."):
                        self.assertIn(call, events)
        for item in ideas.children + decisions.children:
            keys.update((item.key, item.key+"_desc"))
        self.assertEqual(strings, Counter(keys))
        native = render(date(1999, 12, 31))
        self.assertFalse(parse(native)[1])
        self.assertIn("cwic89_civic_president", native)


if __name__ == "__main__":
    unittest.main()
