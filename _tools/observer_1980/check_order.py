"""Run the production diplomatic scripts on top of the treaty fixture."""
from copy import deepcopy
from datetime import date
import re
import unittest

from check_scripts import MOD, REPUBLICS, read_text
from check_transition import script
from check_union import Union, events, effects

NAME = "CWIC_World_Order.txt"
rules = script("common/scripted_triggers/" + NAME)
actions = script("common/on_actions/" + NAME).get("on_actions")
procedures = script("common/scripted_effects/" + NAME)
dossier = script("common/decisions/" + NAME).get("cwic92_desk")
meetings = script("events/" + NAME).getall("country_event")
extra = {n.scalar("id"): n for n in meetings}
powers = {"USA", "ENG", "PRC", "WGR", "POL", "DDR", "FRA"}
founders = {"RUS", "KAZ", "ARM", "KYR", "UZB", "TAJ"}
lisbon = {"RUS", "KAZ", "BLR", "UKR", "USA"}
sponsors = {"USA", "RUS", "ENG"}


class World(Union):
    effect_library = {**effects, **{n.key: n for n in procedures.children}}

    def __init__(self, direct=True):
        super().__init__(direct)
        self.factions = {}
        self.guarantees = set()
        self.wars = set()
        self.actor = None

    def check(self, n, t):
        k, v = n.key, n.value
        if k in powers or k == "PREV":
            target = self.actor if k == "PREV" else k
            return target in self.tags and all(self.check(c, target) for c in n.children)
        if k == "has_war_with":
            return frozenset([t, {"PREV": self.actor, "FROM": self.origin}.get(v, v)]) in self.wars
        if k == "is_in_faction":
            return (t in self.factions) == (v == "yes")
        if k == "is_in_faction_with":
            return t in self.factions and self.factions[t] == self.factions.get(self.origin if v == "FROM" else v)
        if k == "has_faction_template":
            return self.factions.get(t) == v
        if k == "is_guaranteed_by":
            return (v, t) in self.guarantees
        if k == "has_guaranteed":
            return (t, v) in self.guarantees
        if k == "has_idea":
            return v in self.ideas[t]
        if k == "has_war":
            return any(t in pair for pair in self.wars) == (v == "yes")
        if rules.get(k):
            return all(self.check(c, t) for c in rules.get(k).children) == (v == "yes")
        return super().check(n, t)

    def extra_effect(self, n, t, prev):
        if n.key == "diplomatic_relation":
            target = n.scalar("country")
            assert n.scalar("relation") == "guarantee"
            pair = (t, prev if target == "PREV" else target)
            if n.scalar("active") == "yes":
                assert pair not in self.guarantees, pair
                self.guarantees.add(pair)
            else:
                self.guarantees.remove(pair)
        elif n.key == "add_timed_idea":
            self.ideas[t].add(n.scalar("idea"))
        elif n.key in ("add_opinion_modifier", "add_war_support"):
            self.calls[t, n.key] += 1
        else:
            super().extra_effect(n, t, prev)

    def weighted(self, tag, key):
        eligible = set()
        for choice in (extra.get(key) or events[key]).getall("option"):
            if choice.get("trigger") and not self.check(choice.get("trigger"), tag):
                continue
            ai = choice.get("ai_chance")
            weight = float(ai.scalar("factor"))
            for modifier in ai.getall("modifier"):
                if all(self.check(c, tag) for c in modifier.children if c.key != "factor"):
                    weight *= float(modifier.scalar("factor"))
            if weight > 0:
                eligible.add(choice.scalar("name").split(".")[-1])
        return eligible

    def resolve(self, tag, key, letter="a", origin=None):
        self.origin = origin
        e = extra.get(key) or events[key]
        assert self.calls[tag, key], (tag, key)
        self.calls[tag, key] -= 1
        if e.get("trigger"):
            assert self.check(e.get("trigger"), tag), (tag, key)
        if e.get("immediate"):
            self.apply(e.get("immediate"), tag)
        option = next(x for x in e.getall("option") if x.scalar("name") == key+"."+letter)
        if option.get("trigger"):
            assert self.check(option.get("trigger"), tag), (tag, key, letter)
        self.apply(option, tag)

    def pulse(self, day, tag="RUS", period="monthly"):
        self.day = date.fromisoformat(day)
        self.actor = tag
        self.apply(actions.get(f"on_{period}_{tag}").get("effect"), tag)

    def breakup(self, declined=()):
        self.start(REPUBLICS, exit_russia=True)
        self.tags |= powers
        for tag in REPUBLICS - {"EST", "LIT", "LAT", "GEO"}:
            self.resolve(tag, "cwic80_union.6", "b" if tag in declined else "a")
        return self

    def answers(self, key, tags, refuse=()):
        for tag in sorted(tags):
            self.resolve(tag, key, "b" if tag in refuse else "a")


class WorldOrder(unittest.TestCase):
    def test_localisation_and_routing(self):
        loc = MOD / "localisation/english/CWIC_World_Order_l_english.yml"
        self.assertTrue(loc.read_bytes().startswith(b"\xef\xbb\xbf"))
        lines = read_text(loc).splitlines()[1:]
        keys = set(re.findall(r'^ (\S+):0 "[^"]+"$', "\n".join(lines), re.M))
        self.assertEqual(len(lines), len(keys))
        self.assertEqual(len(extra), len(meetings))
        ideas = script("common/ideas/"+NAME).get("ideas").get("country")
        cat = script("common/decisions/categories/"+NAME)
        display = script("common/scripted_localisation/"+NAME)
        gfx = read_text(MOD / "interface/decisions.gfx")
        for item in dossier.children:
            self.assertIn('GFX_decision_'+item.scalar("icon")+'"', gfx)
        for item in [dossier, *dossier.children, *ideas.children]:
            self.assertIn(item.key, keys)
            self.assertIn(item.key+"_desc", keys)
        for e in meetings:
            self.assertIn(e.scalar("title"), keys)
            for d in e.getall("desc"):
                self.assertIn(d.value or d.scalar("text"), keys)
            for choice in e.getall("option"):
                self.assertIn(choice.scalar("name"), keys)
                self.assertTrue(choice.get("ai_chance"))
        calls = set()
        for root in [actions, procedures, rules, dossier, display, cat, *meetings]:
            for n in root.iter():
                if n.key == "localization_key":
                    self.assertIn(n.value, keys)
                if n.key == "country_event" and n.value and n.value.startswith("cwic92."):
                    calls.add(n.value)
                if (n.key or "").startswith("cwic92_") and n.value in ("yes", "no"):
                    self.assertTrue(rules.get(n.key) or procedures.get(n.key), n.key)
        self.assertEqual(calls, set(extra))
        loc_functions = set(re.findall(r"\.(CWIC92\w+)\]", read_text(loc)))
        self.assertEqual(loc_functions, {n.scalar("name") for n in display.children})

    def test_reports_are_observers(self):
        for file, ids in [("Russia_1990s.txt", {"CSTO.1", "CSTO.2"}),
                          ("CIS_1990s.txt", {"CIS_90.1", "CIS_90.2", "CIS_90.6"})]:
            rows = {n.scalar("id"): n for n in script("events/"+file).getall("news_event")}
            for key in ids:
                for immediate in rows[key].getall("immediate"):
                    self.assertFalse(immediate.children)
                for opt in rows[key].getall("option"):
                    self.assertEqual([n.key for n in opt.children], ["name"])
        for path in (MOD / "common/scripted_effects").glob("CWIC_1980_calendar_*.txt"):
            self.assertNotIn("cwic80_union.8", read_text(path))
        old = read_text(MOD / "common/scripted_effects/CWIC_1990s_effects.txt")
        self.assertNotRegex(old, r"news_event\s*=\s*(?:CSTO\.[12]|CIS_90\.[126])\b")

    def test_historical_and_open_ai(self):
        for direct in (True, False):
            s = World(direct).breakup()
            s.historical = True
            for tag in founders | {"GEO","AZR","BLR"}:
                self.assertEqual(s.weighted(tag, "cwic80_union.6"), {"a"})
                self.assertEqual(s.weighted(tag, "cwic80_union.8"), {"a"})
                self.assertEqual(s.weighted(tag, "cwic92.10"), {"b"} if tag in {"GEO","UZB","AZR"} else {"a"})
            for num, group in [(7, lisbon), (8, sponsors), (9, {"BLR","KAZ","UKR"}), (13, {"RUS","BLR"})]:
                for tag in group:
                    self.assertEqual(s.weighted(tag, f"cwic92.{num}"), {"a"})
            self.assertEqual(s.weighted("USA", "cwic92.1"), {"a"})
            self.assertEqual(s.weighted("PRC", "cwic92.2"), {"a"})
            s.historical = False
            for tag in founders:
                self.assertEqual(s.weighted(tag, "cwic80_union.8"), {"a", "b"})
                self.assertEqual(s.weighted(tag, "cwic92.10"), {"a", "b"})

    def test_grant_needs_host_and_current_command(self):
        s = World()
        s.tags |= powers
        s.factions = dict.fromkeys(["SOV","POL"], "faction_template_Warsaw_Treaty_Organization")
        s.pulse("1992-01-01", "SOV")
        d = dossier.get("cwic92_support_host")
        s.origin = "POL"
        self.assertTrue(all(s.check(n, "SOV") for n in d.get("target_trigger").children))
        s.apply(d.get("complete_effect"), "SOV")
        self.assertEqual(s.values["SOV"]["currentMoney"], 1000)
        lost = deepcopy(s)
        lost.factions.clear()
        lost.origin = "SOV"
        self.assertEqual(lost.weighted("POL","cwic92.14"), {"b"})
        s.resolve("POL", "cwic92.14", origin="SOV")
        self.assertEqual(s.values["SOV"]["currentMoney"], 997)
        self.assertEqual(s.values["POL"]["currentMoney"], 3)
        s.origin = "POL"
        self.assertFalse(all(s.check(n, "SOV") for n in d.get("target_trigger").children))

    def test_federal_cabinet_survives_autonomy_and_handover(self):
        parties = re.findall(r"^\t(\w+) = \{", read_text(MOD/"common/ideologies/00_ideologies.txt"), re.M)
        self.assertEqual(len(parties), 19)
        for party in parties:
            s = World()
            s.parties["RUS"] = party
            s.flags["RUS"]["cwic80_russian_president"] = s.day
            s.start({"BLR", "KAZ"})
            self.assertEqual(s.parties["RUS"], party)
            s.do("depart", "RUS")
            self.assertEqual(s.parties["RUS"], party)

    def test_four_outcomes_from_each_bookmark(self):
        for direct in (True, False):
            for charter in "abc":
                for signers in (REPUBLICS, {"BLR", "KAZ"}):
                    s = World(direct)
                    s.start(signers, charter)
                    s.tags |= powers
                    s.pulse("1992-01-01", "SOV")
                    s.pulse("1992-02-01", "SOV")
                    s.pulse("1992-05-15", period="daily")
                    self.assertIn("cwic92_central" if charter == "a" else "cwic92_negotiated", s.flags["SOV"])
                    self.assertEqual("cwic92_partial" in s.flags["SOV"], signers != REPUBLICS)
                    for tag, n in (("USA",1),("PRC",2),("POL",3),("WGR",4)):
                        self.assertEqual(s.calls[tag, f"cwic92.{n}"], 1)
                    self.assertFalse(s.calls["RUS", "cwic80_union.8"])
                    self.assertFalse(s.calls["RUS", "cwic92.11"])
                    s.do("depart", "RUS")
                    s.pulse("1992-06-01")
                    self.assertEqual(s.calls["USA", "cwic92.5"], 1)
                    self.assertEqual(s.calls["USA", "cwic92.1"], 1)
                    self.assertEqual(s.calls["USA", "cwic92.7"], int(signers == REPUBLICS))
            s = World(direct).breakup()
            s.pulse("1992-01-01")
            self.assertIn("cwic92_breakup", s.flags["RUS"])

    def test_unfinished_talks_and_escrow(self):
        s = World()
        s.start({"BLR"})
        s.pulse("1992-01-01", "SOV")
        self.assertNotIn("cwic92_review_open", s.g)
        s.mark("liquidating")
        s.g["Soviet_Dissolution"] = s.day
        s.pulse("1992-05-15", period="daily")
        self.assertFalse(s.calls["RUS", "cwic80_union.8"])
        self.assertNotIn("cwic92_review_open", s.g)

    def test_nonleading_union_and_live_partners(self):
        for allies in (False, True):
            s = World()
            s.tags |= powers
            s.flags["SOV"]["cwic89_retained_earnings"] = s.day
            if allies:
                s.factions = dict.fromkeys(["POL", "SOV"], "faction_template_Warsaw_Treaty_Organization")
            s.pulse("1992-01-01", "SOV")
            self.assertEqual("cwic92_command_at_review" in s.g, allies)
            self.assertIn("cwic92_intact", s.flags["SOV"])
            self.assertIn("cwic92_enterprise_example", s.g)
            self.assertNotIn("cwic92_successor_review", s.g)
            s.resolve("USA", "cwic92.1")
            s.resolve("PRC", "cwic92.2")
            self.assertEqual(s.calls["USA", "add_war_support"], int(allies))
            self.assertIn("cwic92_local_trials", s.flags["PRC"])

    def test_transit_with_an_independent_neighbour(self):
        s = World()
        s.start({"BLR", "KAZ"}, "c")
        s.wars.add(frozenset(["SOV", "MOL"]))
        s.pulse("1992-01-01", "SOV")
        s.resolve("SOV", "cwic92.11")
        self.assertFalse(s.calls["BLR", "cwic92.12"])
        self.assertFalse(s.calls["MOL", "cwic92.12"])
        s.resolve("UKR", "cwic92.12", origin="SOV")
        self.assertIn("cwic92_waybills", s.ideas["UKR"])
        s.do("enrol", "UKR")
        s.apply(actions.get("on_monthly").get("effect"), "UKR")
        self.assertNotIn("cwic92_waybills", s.ideas["UKR"])

    def test_joint_office_and_one_sided_refusal(self):
        for first, second in [("POL", "WGR"), ("WGR", "POL")]:
            s = World().breakup()
            s.pulse("1992-01-01")
            keys = {"POL": "cwic92.3", "WGR": "cwic92.4"}
            s.resolve(first, keys[first])
            self.assertNotIn("cwic92_rail_open", s.g)
            s.resolve(second, keys[second], "b")
            self.assertNotIn("cwic92_rail_open", s.g)
            d = dossier.get("cwic92_reconsider_rail")
            self.assertTrue(all(s.check(x, second) for x in d.get("visible").children))
            s.apply(d.get("complete_effect"), second)
            for tag in keys:
                self.assertIn("cwic92_clearing", s.ideas[tag])

    def test_staff_and_defence_are_separate(self):
        for direct in (True, False):
            s = World(direct).breakup({"ARM"})
            s.pulse("1992-01-10", period="daily")
            self.assertFalse(s.calls["ARM", "cwic92.6"])
            s.answers("cwic92.6", {"RUS", "UKR", "KAZ"}, {"KAZ"})
            s.pulse("1992-01-11", period="daily")
            self.assertIn("cwic92_liaison", s.ideas["UKR"])
            self.assertNotIn("cwic92_liaison", s.ideas["KAZ"])
            s.pulse("1992-05-15", period="daily")
            self.assertEqual({t for t in s.tags if s.calls[t, "cwic80_union.8"]}, founders - {"ARM"})
            s.answers("cwic80_union.8", founders - {"ARM"}, {"TAJ"})
            s.pulse("1992-05-17", period="daily")
            s.pulse("1992-06-01")
            self.assertEqual(s.calls["RUS", "CSTO.1"], 1)
            self.assertEqual(s.calls["RUS", "CSTO.2"], 1)
            self.assertEqual(s.guarantees, {(t,"RUS") for t in ("KAZ","KYR","UZB")} |
                             {("RUS",t) for t in ("KAZ","KYR","UZB")})

    def test_russia_refuses_or_other_factions_intervene(self):
        for kind in ("refusal", "war", "subject", "faction"):
            s = World().breakup()
            s.pulse("1992-05-15", period="daily")
            s.answers("cwic80_union.8", {"RUS", "KAZ"}, {"RUS"} if kind == "refusal" else set())
            if kind == "war":
                s.wars.add(frozenset(["RUS", "KAZ"]))
            if kind == "subject":
                s.subject.add("KAZ")
            if kind == "faction":
                s.factions["RUS"] = "existing"
            s.pulse("1992-06-01")
            self.assertFalse(s.guarantees)
            self.assertNotIn("CSTO_tashkent_treaty_signed", s.g)

    def test_renewal_preserves_prior_guarantee(self):
        s = World().breakup()
        s.guarantees.add(("UZB","RUS"))
        s.pulse("1992-05-15", period="daily")
        s.answers("cwic80_union.8", founders)
        s.pulse("1992-06-01")
        s.pulse("1993-09-01")
        s.resolve("GEO", "cwic80_union.6")
        s.pulse("1993-10-01")
        s.answers("cwic80_union.8", {"GEO","BLR","AZR"})
        s.pulse("1993-11-01")
        s.pulse("1999-04-02", period="daily")
        s.answers("cwic92.10", founders | {"GEO","BLR","AZR"}, {"UZB","AZR","GEO"})
        s.pulse("1999-05-03", period="daily")
        self.assertIn(("UZB","RUS"), s.guarantees)
        self.assertNotIn(("RUS","UZB"), s.guarantees)
        self.assertIn(("RUS","BLR"), s.guarantees)
        self.assertNotIn(("RUS","GEO"), s.guarantees)

    def test_lisbon_reservation_and_separate_memoranda(self):
        s = World().breakup({"UKR"})
        s.pulse("1992-05-23", period="daily")
        s.answers("cwic92.7", lisbon, {"UKR"})
        s.pulse("1992-06-01")
        self.assertNotIn("CIS_lisbon_protocol_signed", s.g)
        saved = deepcopy(s)
        for game in [s, saved]:
            game.apply(dossier.get("cwic92_reopen").get("complete_effect"), "UKR")
            game.pulse("1992-07-01")
            self.assertEqual(game.calls["RUS", "CIS_90.1"], 1)
            game.pulse("1994-12-05", period="daily")
            game.answers("cwic92.8", sponsors)
            game.pulse("1994-12-06", period="daily")
            game.answers("cwic92.9", {"BLR","UKR","KAZ"}, {"BLR"})
            self.assertNotIn("CIS_budapest_memorandum_guarantee", game.ideas["BLR"])
            self.assertIn("CIS_budapest_memorandum_guarantee", game.ideas["UKR"])
            self.assertEqual(sum(game.calls[t, "CIS_90.2"] for t in game.tags), 1)
            self.assertFalse(game.guarantees)

    def test_absent_party_and_sponsor_veto(self):
        s = World().breakup()
        s.tags.remove("KAZ")
        s.pulse("1992-05-23", period="daily")
        self.assertFalse(s.calls["USA", "cwic92.7"])
        s.tags.add("KAZ")
        s.pulse("1992-06-01")
        s.answers("cwic92.7", lisbon)
        s.pulse("1992-07-01")
        s.pulse("1994-12-05", period="daily")
        s.answers("cwic92.8", sponsors, {"ENG"})
        s.pulse("1995-01-01")
        self.assertFalse(s.calls["UKR", "cwic92.9"])

    def test_belarus_and_treaty_with_russia(self):
        s = World()
        s.start({"KAZ", "UZB"})
        s.pulse("1994-08-01", "BLR")
        s.pulse("1994-09-01", "BLR")
        self.assertEqual(s.calls["BLR", "belarus_elections.1"], 1)
        s.pulse("1995-06-01", "BLR")
        self.assertEqual(s.calls["BLR", "CIS_90.5"], 1)
        s.flags["BLR"]["BLR_referendum_1995_passed"] = s.day
        s.pulse("1999-12-08", period="daily")
        self.assertFalse(s.calls["BLR", "cwic92.13"])
        s.do("depart", "RUS")
        s.pulse("1999-12-09", period="daily")
        s.resolve("BLR", "cwic92.13")
        refused = deepcopy(s)
        refused.resolve("RUS", "cwic92.13", "b")
        self.assertNotIn("RUS_BLR_union_state_established", refused.g)
        s.resolve("RUS", "cwic92.13")
        self.assertIn("RUS_BLR_union_state_established", s.g)

    def test_no_delayed_conference_dump(self):
        s = World().breakup()
        s.pulse("1998-02-01")
        self.assertTrue(s.calls["USA", "cwic92.1"])
        for key in ("cwic92.6", "cwic92.7", "cwic92.8", "cwic80_union.8"):
            self.assertFalse(s.calls["RUS", key])


if __name__ == "__main__":
    unittest.main()
