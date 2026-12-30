"""Replay the European settlement scripts with small country fixtures, without HOI4.

Interpret only the triggers and effects these scenarios need. Engine behaviour
such as the player handover, UI and faction side effects still needs a native run.
"""
from collections import Counter, defaultdict
from datetime import date, timedelta
import re
import unittest

from check_scripts import MOD, read_text
from check_transition import conditions, guard_for, moscow, script


gates = script("common/scripted_triggers/CWIC_European_Settlement.txt")
effects = script("common/scripted_effects/CWIC_1980_europe.txt")
hooks = script("common/on_actions/CWIC_European_Settlement.txt").get("on_actions")
decisions = script("common/decisions/CWIC_European_Settlement.txt").get("cwic_eu_settlement")
german = script("common/scripted_effects/CWIC_1980_calendar_A_F.txt").get("cwic80_calendar_DDR")
prague = guard_for(moscow, "cwic_eu_prague", "yes").parent
events = {}
for file in ("CWIC_European_Settlement", "cwic80_world", "CWIC_Germany_Flavor"):
    for item in script("events/" + file + ".txt").children:
        if item.key in ("country_event", "news_event"):
            key = item.scalar("id")
            if key in events:
                raise ValueError(key)
            events[key] = item

PACT = "faction_template_Warsaw_Treaty_Organization"


class Scenario:
    def __init__(self, direct=True, choices=None, rule="DEFAULT", human=()):
        self.direct = direct
        self.choices = choices or {}
        self.rule = rule
        self.human = set(human)
        self.countries = set("USA ENG FRA SOV WGR DDR POL HUN BUL CZE ROM RUS".split())
        self.gov = {tag: "communism" for tag in ("SOV", "DDR", "BUL")}
        self.names = {"SOV": "Mikhail Gorbachev", "DDR": "Egon Krenz"}
        self.pact = set("SOV DDR POL HUN BUL CZE ROM RUS".split())
        self.nato = set("USA WGR ENG FRA".split())
        self.subjects = {"DDR", "POL", "HUN", "CZE", "BUL", "RUS"}
        self.war = set()
        self.owner = {"742": "WGR", "744": "DDR"}
        self.global_flags = {"cwic89_wall_open", "CWIC_poland_free", "CWIC_autumn_of_nations"}
        self.local = defaultdict(set)
        self.ideas = defaultdict(set)
        self.pending = defaultdict(list)
        self.fired = Counter()
        self.pp = Counter()
        self.today = date(1990, 3, 1)
        self.log = []

    def check(self, n, tag):
        k, v = n.key, n.value
        if k in ("AND", "limit", "trigger", "modifier"):
            return all(self.check(c, tag) for c in n.children)
        if k == "OR":
            return any(self.check(c, tag) for c in n.children)
        if k == "NOT":
            assert len(n.children) == 1
            return not self.check(n.children[0], tag)
        if k == "any_country":
            return any(all(self.check(c, t) for c in n.children) for t in self.countries)
        if k == "factor":
            return True
        if k == "date":
            assert n.op == "<"
            return self.today < date(*map(int, v.split(".")))
        if k == "has_game_rule":
            assert n.scalar("rule") == "CWIC_1980_GERMANY"
            return self.rule == n.scalar("option")
        if k == "has_country_leader":
            return self.names.get(tag) == n.scalar("name")
        if k in ("controls_state", "owns_state"):
            return self.owner.get(v) == tag
        if k == "has_global_flag":
            return v in self.global_flags
        if k == "has_country_flag":
            return v in self.local[tag]
        if k == "country_exists":
            return v in self.countries
        if k == "tag":
            return v == tag
        if k == "has_idea":
            return v in self.ideas[tag]
        if k == "has_government":
            return self.gov.get(tag) == v
        if k == "has_autonomy_state":
            return tag == "RUS" and v == "autonomy_ssr"
        if k == "has_faction_template":
            return tag in self.pact and v == PACT
        if k == "is_in_faction_with":
            return tag in self.pact and v in self.pact
        if k == "is_subject_of":
            return tag in self.subjects and v == "SOV"
        if k == "has_war_with":
            return tag in self.war and v in self.war
        if k.isupper() and len(k) == 3:
            return k in self.countries and all(self.check(c, k) for c in n.children)
        boolean = {"cwic_started_from_1980_bookmark": self.direct, "cwic_started_from_1949_bookmark": not self.direct,
                   "cwic80_historical_ai": self.direct, "is_historical_focus_on": True,
                   "is_faction_leader": tag == "SOV" and tag in self.pact,
                   "is_ai": tag not in self.human, "is_subject": tag in self.subjects,
                   "has_war": tag in self.war, "has_capitulated": False,
                   "is_in_faction": tag in self.nato or tag in self.pact, "is_nato_member": tag in self.nato}
        if k in boolean:
            return boolean[k] == (v == "yes")
        gate = gates.get(k) or conditions.get(k)
        if gate:
            return all(self.check(c, tag) for c in gate.children) == (v == "yes")
        raise ValueError((k, v, n.line))

    def fire(self, eid, tag):
        event = events[eid]
        trigger = event.get("trigger")
        if tag not in self.countries or (trigger and not self.check(trigger, tag)):
            return
        self.fired[eid, tag] += 1
        if event.scalar("fire_only_once") == "yes":
            assert self.fired[eid, tag] == 1, (eid, tag)
        if event.get("immediate"):
            self.apply(event.get("immediate"), tag)
        opts = event.getall("option")
        if not opts:
            return
        available = {}
        weighted = []
        for opt in opts:
            if opt.get("trigger") and not self.check(opt.get("trigger"), tag):
                continue
            key = opt.scalar("name").split(".")[-1]
            available[key] = opt
            ai = opt.get("ai_chance")
            score = float(ai.scalar("factor"))
            for mod in ai.getall("modifier"):
                if self.check(mod, tag):
                    score *= float(mod.scalar("factor"))
            if score:
                weighted.append(key)
        pick = self.choices.get((eid, tag), self.choices.get(eid))
        if pick is None:
            assert len(weighted) == 1, (eid, tag, weighted)
            pick = weighted[0]
        assert pick in available, (eid, tag, pick)
        self.log.append((self.today.isoformat(), eid, tag, pick))
        self.apply(available[pick], tag)

    def apply(self, node, tag):
        taken = False
        for n in node.children:
            k, v = n.key, n.value
            if k in ("limit", "trigger", "name", "ai_chance", "custom_effect_tooltip", "log",
                     "add_stability", "add_war_support", "add_opinion_modifier", "add_popularity", "set_cosmetic_tag"):
                continue
            if k in ("if", "else_if", "else"):
                if k == "if":
                    taken = False
                if not taken and (k == "else" or self.check(n.get("limit"), tag)):
                    self.apply(n, tag)
                    taken = True
            elif k == "every_other_country":
                for t in sorted(self.countries - {tag}):
                    if self.check(n.get("limit"), t):
                        self.apply(n, t)
            elif k.isupper() and len(k) == 3:
                assert k in self.countries, (k, n.line)
                self.apply(n, k)
            elif k == "country_event":
                key = v or n.scalar("id")
                if n.scalar("days"):
                    self.pending[self.today + timedelta(days=int(n.scalar("days")))].append((key, tag))
                else:
                    self.fire(key, tag)
            elif k == "news_event":
                self.fired[v, tag] += 1
            elif k in ("set_country_flag", "clr_country_flag", "set_global_flag", "clr_global_flag"):
                flags = self.global_flags if "global" in k else self.local[tag]
                (flags.add if k.startswith("set") else flags.discard)(v)
            elif k == "add_timed_idea":
                self.ideas[tag].add(n.scalar("idea"))
            elif k == "remove_ideas":
                self.ideas[tag].discard(v)
            elif k == "set_autonomy":
                assert tag == "SOV" and n.scalar("autonomy_state") == "autonomy_free"
                self.subjects.remove(n.scalar("target"))
            elif k in ("cwic_leave_faction", "NATO_leave"):
                (self.nato if k == "NATO_leave" else self.pact).remove(tag)
            elif k == "dismantle_faction":
                assert tag == "SOV"
                self.pact.clear()
            elif k == "set_capital":
                assert self.owner[n.scalar("state")] == tag
            elif k == "annex_country":
                assert tag == "WGR" and n.scalar("target") == "DDR" and "DDR" not in self.human
                self.countries.remove("DDR")
                self.owner["744"] = tag
            elif k == "change_tag_from":
                assert tag not in self.human
                self.human.remove(v)
                self.human.add(tag)
            elif k == "create_country_leader":
                self.names[tag] = n.scalar("name")
            elif k == "set_politics":
                self.gov[tag] = n.scalar("ruling_party")
            elif k == "add_political_power":
                self.pp[tag] += int(v)
            elif effects.get(k):
                self.apply(effects.get(k), tag)
            else:
                raise ValueError((k, v, n.line))

    def through(self, end):
        while self.today <= date.fromisoformat(end):
            if self.today.day == 1:
                for hook in hooks.children:
                    tag = hook.key.removeprefix("on_monthly_")
                    if tag in self.countries:
                        self.apply(hook.get("effect"), tag)
            if self.direct and self.today == date(1990, 10, 3) and "DDR" in self.countries:
                self.apply(german, "DDR")
            if self.direct and self.today == date(1991, 7, 1) and self.check(prague.get("limit"), "SOV"):
                self.apply(prague, "SOV")
            for eid, tag in self.pending.pop(self.today, ()):
                self.fire(eid, tag)
            self.today += timedelta(days=1)
        return self


class Settlement(unittest.TestCase):
    def test_historical_dates(self):
        for direct in (True, False):
            s = Scenario(direct).through("1990-09-12")
            self.assertIn("cwic_eu_signed", s.global_flags)
            self.assertIn("DDR", s.countries)
            self.assertEqual(s.owner["744"], "DDR")
            s.through("1990-10-03")
            self.assertNotIn("DDR", s.countries)
            self.assertEqual(s.owner["744"], "WGR")
            self.assertIn("WGR", s.nato)
            self.assertEqual(s.fired["flavor90.1", "WGR"], 1)
            self.assertNotIn("cwic_eu_border_confirmed", s.global_flags)
            s.through("1990-11-14")
            self.assertIn("cwic_eu_border_confirmed", s.global_flags)
            s.through("1991-03-30")
            self.assertNotIn("cwic_eu_command_closed", s.global_flags)
            s.through("1991-03-31")
            self.assertIn("cwic_eu_command_closed", s.global_flags)
            self.assertIn("POL", s.pact)
            s.through("1991-07-01")
            self.assertFalse(s.pact)
            self.assertIn("cwic80_warsaw_protocol", s.global_flags)
            self.assertEqual(s.subjects, {"RUS"})
            self.assertEqual(s.fired["cwic_europe.21", "RUS"], 0)
            s.through("1994-08-31")
            self.assertIn("cwic_eu_withdrawn", s.global_flags)
            self.assertEqual(s.fired["cwic80_world.15", "SOV"], 1)
            self.assertEqual(s.fired["cwic80_world.1", "DDR"], 1)

    def test_reservations_and_late_signature(self):
        for n, tag in ((4, "USA"), (5, "FRA"), (6, "ENG"), (7, "SOV"), (8, "POL"), (12, "SOV")):
            s = Scenario(choices={f"cwic_europe.{n}": "b" if n == 12 else "c"}).through("1990-10-20")
            self.assertNotIn("cwic_eu_signed", s.global_flags)
            self.assertIn("DDR", s.countries)
            self.assertIn("cwic_eu_reservation", s.local[tag])
            s.choices.clear()
            s.apply(decisions.get("cwic_eu_accept_terms").get("complete_effect"), tag)
            s.through("1991-01-01")
            self.assertEqual(s.fired["flavor90.1","WGR"], 1)
            self.assertNotIn("DDR", s.countries)

    def test_currency_and_budget(self):
        s = Scenario(choices={"cwic_europe.3": "b", "cwic_europe.11": "b"}).through("1990-10-31")
        self.assertNotIn("cwic_eu_currency_union", s.global_flags)
        self.assertNotIn("cwic_eu_signed", s.global_flags)
        budget = decisions.get("cwic_eu_budget_vote").get("complete_effect")
        s.apply(budget, "WGR")
        paid = s.pp["WGR"]
        s.apply(budget, "WGR")
        self.assertEqual(s.pp["WGR"], paid)
        s.through("1990-11-03")
        self.assertIn("cwic_eu_currency_union", s.global_flags)
        self.assertNotIn("DDR", s.countries)

    def test_charter_and_human_seats(self):
        for direct in (True, False):
            for humans in (set(), {"DDR", "WGR"}):
                s = Scenario(direct, choices={"cwic_europe.1": "b"}, human=humans).through("1990-12-01")
                self.assertIn("cwic_eu_confederation", s.global_flags)
                self.assertIn("DDR", s.countries)
                self.assertNotIn("WGR", s.nato)
                self.assertNotIn("DDR", s.pact | s.subjects)
                self.assertEqual(s.human, humans)
                self.assertEqual(s.fired["flavor90.1", "WGR"], 0)
            s = Scenario(direct, human={"DDR"}).through("1990-12-01")
            self.assertEqual(s.human, {"WGR"})
        veto = Scenario(choices={"cwic_europe.1": "b", "cwic_europe.4": "c"}).through("1990-12-01")
        self.assertIn("DDR", veto.pact)
        self.assertIn("WGR", veto.nato)
        self.assertNotIn("cwic_eu_confederation", veto.global_flags)

    def test_blocked_and_separate_routes(self):
        for reason in ("cwic89_border_closed", "cwic89_permits"):
            s = Scenario(rule="UNITY")
            s.local["DDR"].add(reason)
            s.through("1990-12-01")
            self.assertNotIn("cwic_eu_mandate", s.global_flags)
            self.assertIn("DDR", s.countries)
        for direct, separate in ((True, True), (False, False)):
            s = Scenario(direct, rule="SEPARATE").through("1990-12-01")
            self.assertEqual("cwic80_german_treaty" in s.global_flags, separate)
            self.assertEqual("DDR" in s.countries, separate)
        for stage in ("cwic_europe.3", "cwic_europe.10", "cwic80_world.1"):
            s = Scenario(choices={stage:"b" if stage == "cwic80_world.1" else "c"}).through("1990-12-01")
            self.assertIn("cwic80_german_treaty", s.global_flags)
            self.assertIn("DDR", s.countries)
            self.assertEqual(s.fired["flavor90.1","WGR"], 0)

    def test_recheck_between_signature_and_accession(self):
        for case in ("war", "missing", "lost_capital", "nato", "second_human"):
            s = Scenario().through("1990-09-20")
            if case == "war":
                s.war.add("DDR")
            elif case == "missing":
                s.countries.remove("FRA")
            elif case == "lost_capital":
                s.owner["742"] = "USA"
            elif case == "nato":
                s.nato.remove("WGR")
            else:
                s.human.update(["DDR","WGR"])
            s.through("1990-10-20")
            self.assertIn("DDR", s.countries)
            self.assertEqual(s.fired["flavor90.1", "WGR"], 0)
        s = Scenario()
        s.countries.remove("DDR")
        s.through("1990-12-31")
        self.assertEqual(s.fired["flavor90.1", "WGR"], 0)

    def test_council_and_reduced_command(self):
        s = Scenario(choices={"cwic_europe.20":"b"}, human={"POL"}).through("1991-07-03")
        self.assertFalse(s.pact)
        self.assertIn("cwic_eu_council_member", s.local["POL"])
        self.assertIn("cwic_eu_liaison", s.ideas["POL"])
        self.assertNotIn("cwic_eu_council_member", s.local["RUS"])
        s.apply(decisions.get("cwic_eu_close_desk").get("complete_effect"), "POL")
        self.assertNotIn("cwic_eu_liaison", s.ideas["POL"])
        s = Scenario(False, choices={"cwic_europe.20":"c", ("cwic_europe.21","POL"):"b",
                                     ("cwic_europe.21","HUN"):"c"}).through("1991-08-01")
        self.assertEqual(s.pact, {"SOV","BUL","HUN","RUS"})
        self.assertIn("cwic_eu_council_member", s.local["POL"])
        self.assertNotIn("cwic_eu_command_closed", s.global_flags)
        self.assertIn("cwic_eu_command_renewed", s.global_flags)
        self.assertNotIn("cwic80_warsaw_protocol", s.global_flags)
        self.assertEqual(s.fired["cwic_europe.24","SOV"], 1)

    def test_membership_and_war(self):
        s = Scenario().through("1991-03-31")
        s.pact.add("ALB")
        s.countries.add("ALB")
        s.war.add("HUN")
        s.through("1991-07-01")
        self.assertEqual(s.fired["cwic_europe.21","ALB"], 1)
        self.assertIn("POL", s.pact)
        s.war.clear()
        s.through("1991-08-02")
        self.assertFalse(s.pact)
        self.assertEqual(s.fired["cwic80_world.15","SOV"], 1)
        s = Scenario().through("1991-02-28")
        s.pact.clear()
        s.through("1991-08-02")
        self.assertNotIn("cwic80_warsaw_protocol", s.global_flags)
        self.assertIn("POL", s.subjects)

    def test_hardline_presidium(self):
        for direct in (True, False):
            s = Scenario(direct)
            s.names["SOV"] = "Grigory Romanov"
            s.local["SOV"].add("cwic89_party_control")
            s.through("1991-07-03")
            self.assertNotIn("cwic_eu_mandate", s.global_flags)
            self.assertIn("cwic_eu_command_renewed", s.global_flags)
            self.assertEqual(s.pact, {"SOV","DDR","BUL","RUS"})
            self.assertNotIn("cwic80_warsaw_protocol", s.global_flags)

    def test_expired_draft(self):
        s = Scenario(choices={"cwic_europe.7":"c"}).through("1991-11-03")
        self.assertIn("cwic_eu_lapsed", s.global_flags)
        self.assertIn("DDR", s.countries)
        self.assertIn("WGR", s.nato)
        self.assertNotIn("cwic80_german_treaty", s.global_flags)
        self.assertEqual(s.fired["flavor90.1","WGR"], 0)
        self.assertEqual(s.fired["cwic_europe.25","WGR"], 1)

    def test_signature_dialogue_interrupted(self):
        s = Scenario().through("1990-09-11")
        s.global_flags.add("cwic_eu_signature_pending")
        s.war.add("WGR")
        s.apply(events["cwic_europe.12"].getall("option")[0], "SOV")
        self.assertNotIn("cwic_eu_signed", s.global_flags)
        self.assertNotIn("cwic_eu_signature_pending", s.global_flags)
        self.assertEqual(s.fired["cwic_europe.18","WGR"], 0)
        s.through("1990-10-10")
        s.war.clear()
        s.through("1990-11-03")
        self.assertEqual(s.fired["cwic_europe.18","WGR"], 1)
        self.assertNotIn("DDR", s.countries)

    def test_outstanding_reply(self):
        s = Scenario(human={"POL"}).through("1991-03-01")
        s.local["POL"].remove("cwic_eu_exit")
        s.through("1991-07-02")
        self.assertNotIn("cwic_eu_military_reviewed", s.global_flags)
        self.assertNotIn("cwic80_warsaw_protocol", s.global_flags)
        self.assertIn("POL", s.pact)
        s.local["POL"].add("cwic_eu_exit")
        s.through("1991-08-02")
        self.assertEqual(s.fired["cwic_europe.21","POL"], 1)
        self.assertIn("cwic80_warsaw_protocol", s.global_flags)
        self.assertFalse(s.pact)

    def test_english_and_assets(self):
        path = MOD / "localisation/english/CWIC_European_Settlement_l_english.yml"
        self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))
        keys = Counter()
        for line in read_text(path).splitlines()[1:]:
            match = re.fullmatch(r' ([\w.]+):0 "[^"]+"', line)
            self.assertIsNotNone(match, line)
            keys[match[1]] += 1
        ideas = script("common/ideas/CWIC_European_Settlement.txt").get("ideas").get("country")
        category = script("common/decisions/categories/CWIC_European_Settlement.txt")
        used = set()
        for obj in ideas.children + category.children + decisions.children:
            used.update((obj.key, obj.key + "_desc"))
        pictures = read_text(MOD / "interface/eventpictures.gfx")
        for root in [effects, hooks, decisions, *events.values()]:
            for n in root.iter():
                if n.key in ("name","desc","title","custom_effect_tooltip","tooltip") and (n.value or "").startswith("cwic_e"):
                    used.add(n.value)
                if n.key == "add_timed_idea" and n.scalar("idea").startswith("cwic_eu_"):
                    self.assertTrue(ideas.get(n.scalar("idea")))
                if n.key == "country_event" and n.parent is not None:
                    call = n.value or n.scalar("id")
                    if call and call.startswith("cwic_europe."):
                        self.assertIn(call, events)
            if (root.scalar("id") or "").startswith("cwic_europe.") and root.scalar("picture"):
                self.assertIn('"'+root.scalar("picture")+'"', pictures)
                for n in root.iter():
                    if n.key == "create_country_leader":
                        self.assertTrue((MOD / n.scalar("picture")).is_file())
        self.assertEqual(keys, Counter(used))


if __name__ == "__main__":
    unittest.main()
