"""Exercise the production US calendar, field, conventions and handover without HOI4."""
from collections import Counter
from datetime import date
import operator
import re
import unittest

from check_scripts import MOD, parse, read_text


def load(path):
    root, errors = parse(read_text(MOD / path))
    if errors:
        raise ValueError(path, errors)
    return root


FILE = "CWIC_US_Primaries.txt"
FX = load("common/scripted_effects/" + FILE)
USA90 = load("common/scripted_effects/CWIC_1990s_effects.txt")
TR = load("common/scripted_triggers/" + FILE)
DAY = load("common/on_actions/" + FILE).get("on_actions").get("on_daily_USA").get("effect")
DEC = load("common/decisions/" + FILE).get("us88_campaign")
EV = {int(e.scalar("id").split(".")[1]): e for e in load("events/" + FILE).getall("country_event")}
DATES = {1988: 8, 1992: 3, 1996: 5}
IDS = {"trump_d": 8, "trump_r": 14, "biden": 7}
OPS = {"=": operator.eq, ">": operator.gt, "<": operator.lt}
RULES = {1988: "CWIC_1980_USA_1988", 1992: "USA_1992_ELECTION", 1996: "USA_1996_ELECTION"}


class Campaign:
    """Small, strict effect runner. Choose the neutral random branch unless specified."""

    def __init__(self, start=1980, ai=False, hist=False):
        self.start, self.ai, self.hist = start, ai, hist
        self.vars, self.rules = Counter(), {}
        self.flags = {"reagen_80", "reagen_84"}
        self.leader, self.party = "Ronald Reagan", "conservative"
        self.tree = None
        self.oaths, self.events, self.ideas = [], [], set()
        self.war, self.stability = False, 0.6
        self.options = {}
        self.today = date(1987, 9, 2)

    def v(self, key):
        return self.vars["us88_" + key]

    def number(self, value):
        if value.startswith("token:"):
            return value
        return float(value) if re.fullmatch(r"-?\d+(\.\d+)?", value) else self.vars[value]

    @staticmethod
    def sub(value, args):
        return re.sub(r"\$(\w+)\$", lambda m: args[m[1]], value) if value else value

    def condition(self, node, args):
        k, v = self.sub(node.key, args), self.sub(node.value, args)
        if k in ("AND", "limit", "trigger", "visible"):
            return all(self.condition(n, args) for n in node.children)
        if k in ("NOT", "OR"):
            return any(self.condition(n, args) for n in node.children) == (k == "OR")
        if k == "date":
            return OPS[node.op](self.today, date(*map(int, v.split("."))))
        if k == "check_variable":
            a, = node.children
            return OPS[a.op](self.vars[self.sub(a.key, args)], self.number(self.sub(a.value, args)))
        if k == "has_game_rule":
            return self.rules.get(node.scalar("rule"), "DEFAULT") == node.scalar("option")
        if k in ("has_country_flag", "has_global_flag"):
            return v in self.flags
        if k == "has_idea":
            return v in self.ideas
        if k == "has_country_leader":
            return self.leader == node.scalar("name")
        if k == "has_government":
            return self.party == v
        if k == "has_stability":
            return OPS[node.op](self.stability, float(v))
        if k == "tag":
            return v == "USA"
        if k == "is_in_array":
            return node.scalar("value") in self.flags
        env = {"is_ai": self.ai, "has_war": self.war, "is_subject": False,
               "has_capitulated": False, "is_historical_focus_on": self.hist,
               "cwic_started_from_1949_bookmark": self.start == 1949,
               "cwic_started_from_1980_bookmark": self.start == 1980,
               "cwic80_historical_ai": self.start == 1980 and self.hist}
        if k in env:
            return env[k] == (v == "yes")
        if TR.get(k):
            return all(self.condition(n, {}) for n in TR.get(k).children) == (v == "yes")
        raise ValueError(k, node.line)

    def play(self, node, args=None):
        args = args or {}
        taken = False
        for n in node.children:
            k, v = self.sub(n.key, args), self.sub(n.value, args)
            if k in ("limit", "trigger", "ai_chance", "name", "custom_effect_tooltip", "log"):
                continue
            if k in ("if", "else_if", "else"):
                if k == "if":
                    taken = False
                if not taken and (k == "else" or self.condition(n.get("limit"), args)):
                    taken = True
                    self.play(n, args)
            elif k in ("set_country_flag", "set_global_flag"):
                self.flags.add(v)
            elif k in ("clr_country_flag", "clr_global_flag"):
                self.flags.discard(v)
            elif k in ("set_variable", "add_to_variable", "subtract_from_variable"):
                a, = n.children
                key = self.sub(a.key, args)
                val = self.number(self.sub(a.value, args))
                if k == "set_variable":
                    self.vars[key] = val
                else:
                    self.vars[key] += val if k == "add_to_variable" else -val
            elif k == "hidden_effect":
                self.play(n, args)
            elif k == "random_list":
                self.play(max(n.children, key=lambda x: int(x.key)), args)
            elif k in ("random", "retire_country_leader", "add_political_power", "add_war_support"):
                continue
            elif k == "add_stability":
                self.stability += float(v)
            elif k == "country_event":
                event = int(v.split(".")[1])
                e = EV[event]
                if e.get("trigger") and not self.condition(e.get("trigger"), {}):
                    raise AssertionError(("bad dispatch", event))
                self.events.append(event)
                opts = [o for o in e.getall("option") if not o.get("trigger") or self.condition(o.get("trigger"), {})]
                chosen = self.options.get(event, 0)
                self.play(opts[chosen])
            elif k == "create_country_leader":
                self.leader = n.scalar("name")
                self.oaths.append((self.today, self.leader))
            elif k == "set_politics":
                self.party = n.scalar("ruling_party")
            elif k == "load_focus_tree":
                self.tree = v
            elif k in ("USA90_finish_1992_election", "USA90_finish_1996_election"):
                year = k.split("_")[2]
                self.flags.add(f"USA90_{year}_election_resolved")
                self.play(USA90.get(f"USA90_clear_{year}_nominees"))
            elif k.startswith("USA90_clear_"):
                self.play(USA90.get(k))
            elif FX.get(k):
                self.play(FX.get(k), {x.key: self.sub(x.value, args) for x in n.children or []})
            else:
                raise ValueError(k, n.line)

    def decide(self, key):
        dec = DEC.get("us88_" + key)
        if not self.condition(dec.get("visible"), {}):
            raise AssertionError(("unavailable", self.today, key))
        self.play(dec.get("complete_effect"))
        if self.condition(dec.get("visible"), {}):
            raise AssertionError(("repeatable", key))

    def tick(self, y, m, d):
        self.today = date(y, m, d)
        self.play(DAY)

    def file(self, y, who=None, both=False):
        self.options = {1: {"trump_r": 1, "trump_d": 2}.get(who, 0),
                        2: int(who == "biden" or both)}
        self.tick(y - 1, 9, 2)
        self.tick(y - 1, 9, 23)
        self.tick(y - 1, 11, 15)

    def nominate(self, y, who=None):
        if who:
            self.decide("office_" + who)
        self.tick(y, 2, 25)
        if who:
            self.decide("deal_" + who)
        self.tick(y, 7, 15)
        self.tick(y, 9, 10)
        self.assert_ballots()

    def assert_ballots(self):
        assert self.v("d_nom") and self.v("r_nom")
        assert not (self.v("d_nom") == 8 and self.v("r_nom") == 14)
        assert len([f for f in self.flags if "_nominee_" in f]) == 2

    def elect(self, y, support=None):
        if support:
            self.decide("turnout_" + support)
            self.decide("debate_" + support)
        prior = (self.party, self.leader, self.tree)
        self.tick(y, 11, DATES[y]-1)
        assert not self.v("winner")
        self.tick(y, 11, DATES[y])
        assert self.v("winner") in (self.v("d_nom"), self.v("r_nom"))
        self.tick(y+1, 1, 19)
        assert (self.party, self.leader, self.tree) == prior
        n = len(self.oaths)
        self.tick(y+1, 1, 20)
        self.tick(y+1, 1, 21)
        assert len(self.oaths) == n + 1 and self.oaths[-1][0] == date(y+1, 1, 20)
        assert not any("_nominee_" in f for f in self.flags)
        assert self.tree


class TestPrimaries(unittest.TestCase):
    def test_historical(self):
        for start in (1949, 1980):
            g = Campaign(start, ai=True, hist=True)
            for y, d, r, winner, protest in [(1988, 1, 9, 9, 0), (1992, 4, 9, 4, 8), (1996, 4, 10, 4, 4)]:
                g.file(y)
                g.nominate(y)
                self.assertEqual((g.v("d_nom"), g.v("r_nom"), g.v("perot")), (d, r, protest))
                g.elect(y)
                self.assertEqual(g.v("winner"), winner)

    def test_outcomes(self):
        for start in (1949, 1980):
            for y in DATES:
                for k, ident in IDS.items():
                    p = "r" if k == "trump_r" else "d"
                    for stage in ("primary", "general", "win"):
                        with self.subTest(start=start, year=y, candidate=k, outcome=stage):
                            g = Campaign(start, hist=True)
                            g.rules[RULES[y]] = "CHALLENGER" if y == 1988 else "USA_199%d_DOLE" % (y % 10)
                            g.file(y, k)
                            self.assertGreater(g.v(k), 0)
                            g.nominate(y, k if stage != "primary" else None)
                            self.assertEqual(g.v(p+"_nom") == ident, stage != "primary")
                            g.elect(y, p if stage == "win" else {"d": "r", "r": "d"}[p])
                            self.assertEqual(g.v("winner") == ident, stage == "win")
                            record = g.v("record_" + k)
                            self.assertIn(record, {"primary": (2, 5), "general": (3,), "win": (4,)}[stage])
                            if stage == "win":
                                self.assertEqual(g.party, "conservative" if p == "r" else "Social_Democratic")
                                self.assertIn("us88_vp_" + ("gingrich" if p == "r" else "bradley"), g.flags)
                                self.assertEqual(g.tree, ("USA_" + ("Biden" if k == "biden" else "Trump") +
                                                          "_1988_First_Term") if y == 1988 else
                                                 f"USA_{y}_" + ("DEMOCRATIC" if p == "d" else "REPUBLICAN"))

    def test_rules(self):
        for start in (1949, 1980):
            for y, rule in RULES.items():
                path = "CWIC_1980_campaign" if y == 1988 else "00_game_rules"
                for choice in load(f"common/game_rules/{path}.txt").get(rule).getall("option"):
                    opt = choice.scalar("name")
                    with self.subTest(start=start, year=y, option=opt):
                        g = Campaign(start, ai=True, hist=True)
                        g.rules[rule] = opt
                        g.file(y)
                        g.nominate(y)
                        g.elect(y)
                        key = opt.replace(f"USA_{y}_", "").lower()
                        key = {"challenger": "dukakis", "historical": "bushsr", "bush": "bushsr",
                               "kennedy": "kennedy_jr"}.get(key, key)
                        self.assertIn(key+"_"+str(y)[2:], g.flags)

    def test_return_and_switch(self):
        for pick in ("trump_d", "biden"):
            g = Campaign()
            g.file(1988, "trump_r")
            g.nominate(1988)
            g.elect(1988, "r")
            self.assertEqual(g.v("record_biden"), 1)
            self.assertEqual(g.v("record_trump_r"), 2)
            g.file(1992, "trump_d", both=True)
            self.assertIn("us88_switched", g.flags)
            self.assertEqual((g.v("trump_d"), g.v("trump_r"), g.v("biden")), (14, 0, 20))
            g.nominate(1992, pick)
            g.elect(1992, "d")
            self.assertEqual(g.v("winner"), IDS[pick])

    def test_limit(self):
        for first, second in (("trump_d", "trump_r"), ("biden", "biden"), ("trump_r", "trump_d")):
            g = Campaign()
            for y, k in ((1988, first), (1992, second)):
                g.file(y, k)
                g.nominate(y, k)
                g.elect(y, "r" if k == "trump_r" else "d")
                self.assertEqual(g.v("winner"), IDS[k])
            g.ai = True
            g.rules[RULES[1996]] = "USA_1996_" + first.upper()
            g.file(1996)
            self.assertEqual(g.v(first), 0)
            self.assertEqual(g.v(second), 0)
            g.nominate(1996)
            g.elect(1996)
            self.assertNotIn(g.v("winner"), (IDS[first], IDS[second]))
        for who in ("biden", "trump_d"):
            g = Campaign()
            for y in (1988, 1992):
                g.file(y, who)
                g.nominate(y, who)
                g.elect(y, "d")
            g.flags.add("us88_crime_passed")
            g.ideas.add("NAFTA_USA")
            g.ai = True
            g.rules[RULES[1996]] = "USA_1996_DOLE"
            g.file(1996)
            self.assertIn("us88_guided", g.flags)
            self.assertEqual(g.v(who), 0)
            self.assertNotIn("us88_filed_" + who, g.flags)

    def test_1984_record(self):
        g = Campaign(ai=True, hist=True)
        g.leader = "George H. W. Bush"
        g.flags = {"bushsr_80", "bushsr_84"}
        g.rules[RULES[1988]] = "HISTORICAL"
        g.file(1988)
        self.assertEqual(g.v("bushsr"), 0)
        g.nominate(1988)
        self.assertNotEqual(g.v("r_nom"), 9)

    def test_floor_and_withdrawal(self):
        g = Campaign()
        g.file(1988, "trump_d", both=True)
        g.decide("office_biden")
        g.tick(1988, 2, 25)
        g.decide("exit_trump_d")
        self.assertEqual(g.v("trump_d"), 0)
        self.assertEqual(g.v("record_trump_d"), 1)
        self.assertEqual(g.v("biden"), 33)
        g.tick(1988, 7, 15)
        self.assertFalse(g.condition(EV[5].getall("option")[1].get("trigger"), {}))
        g = Campaign()
        g.file(1992, "biden")
        g.decide("office_biden")
        g.tick(1992, 2, 25)
        g.decide("deal_gore")
        g.options[5] = 1
        g.tick(1992, 7, 15)
        self.assertEqual((g.v("d_first"), g.v("d_nom")), (3, 7))
        g.tick(1992, 9, 10)
        self.assertEqual(g.v("record_gore"), 5)
        self.assertIn("us88_d_broker", g.flags)

    def test_vote_record(self):
        for passed in (1, 2):
            g = Campaign()
            g.file(1988, "trump_d")
            g.nominate(1988, "trump_d")
            g.elect(1988, "d")
            self.assertIn("us88_jobs_vote", g.flags)
            g.vars["usa_last_bill"] = "token:American_Manufacturing_Modernization_Act_Vote"
            g.vars["usa_last_bill_result"] = passed
            g.play(FX.get("us88_bill_record"))
            g.file(1992, "trump_d")
            self.assertEqual(g.v("trump_d"), 31 if passed == 1 else 18)

    def test_calendar_guard_and_catchup(self):
        g = Campaign(1936)
        g.tick(1988, 11, 8)
        self.assertFalse(g.events)
        g = Campaign()
        g.tick(1996, 10, 2)
        self.assertEqual(g.events, [7])
        g.elect(1996, "d")
        g.tick(1997, 10, 23)
        g.tick(1999, 3, 24)
        self.assertEqual(g.events[-2:], [17, 18])

    def test_pending_old_save(self):
        for y, path, leader in [(1988, "historical", "George H. W. Bush"),
                                (1988, "alternative", "Michael Dukakis"),
                                (1992, "historical", "Bill Clinton"),
                                (1996, "historical", "Bill Clinton")]:
            g = Campaign(ai=True, hist=True)
            token = f"cwic80_ballot_{y}_{path}"
            g.flags.update({f"us_elections_{y}", token})
            g.tick(y, 12, 1)
            self.assertFalse(g.events)
            self.assertNotIn(token, g.flags)
            g.tick(y+1, 1, 20)
            self.assertEqual(g.leader, leader)
            self.assertEqual(g.events, [9])

    def test_open_ai_and_march_count(self):
        g = Campaign(ai=True)
        g.file(1988, "trump_r", both=True)
        self.assertNotIn("us88_guided", g.flags)
        self.assertEqual((g.v("biden"), g.v("trump_r")), (17, 17))
        g.tick(1988, 2, 25)
        before = g.v("jackson")
        g.tick(1988, 3, 15)
        self.assertEqual(g.v("jackson"), before)
        g.tick(1988, 3, 16)
        g.tick(1988, 3, 17)
        self.assertEqual(g.v("jackson"), before + 2)
        g.tick(1988, 7, 15)
        g.tick(1988, 9, 10)
        g.elect(1988)

    def test_defense_and_perot(self):
        g = Campaign()
        g.file(1996, "trump_r")
        g.decide("office_trump_r")
        g.nominate(1996)
        self.assertEqual(g.v("r_pledge"), 2)
        self.assertEqual(g.v("perot"), 2)
        g.elect(1996, "r")
        self.assertEqual(g.v("mandate"), 2)
        g.tick(1997, 10, 23)
        g.options[18] = 1
        g.tick(1999, 3, 24)
        self.assertIn("us88_broken_promise", g.flags)
        self.assertNotIn("us88_kept_promise", g.flags)

    def test_focus_routes(self):
        trees = {tree.scalar("id"): tree for tree in
                 load("common/national_focus/USA_1990s_Administrations.txt").getall("focus_tree")}
        for y in (1992, 1996):
            for key in IDS:
                g = Campaign(ai=True)
                g.rules[RULES[y]] = f"USA_{y}_" + key.upper()
                g.file(y)
                g.nominate(y)
                g.elect(y)
                tree = trees[g.tree]
                agendas = [f for f in tree.getall("focus") if f.scalar("y") == "1"]
                active = []
                for f in agendas:
                    guard = f.get("available").get("custom_trigger_tooltip")
                    if all(g.condition(c, {}) for c in guard.children if c.key != "tooltip"):
                        active.append(f.scalar("id"))
                self.assertEqual(active, [f"USA90{('R' if key == 'trump_r' else 'D')}{y%100}_{key}_program"])
                cabinet = next(f for f in tree.getall("focus") if f.scalar("y") == "2")
                self.assertIn(active[0], [n.value for n in cabinet.get("prerequisite").children])

    def test_wiring(self):
        for path in ["events/USA.txt", "common/on_actions/00_on_actions.txt",
                     "common/scripted_effects/IC_scripted_effects.txt",
                     "common/scripted_effects/CWIC_1980_calendar_USA.txt"]:
            self.assertNotRegex(read_text(MOD / path), r"usa\.19(?:88|92|96)[123]\b|cwic80_ballot_19(?:88|92|96)")
        loc = MOD / "localisation/english/CWIC_US_Primaries_l_english.yml"
        self.assertTrue(loc.read_bytes().startswith(b"\xef\xbb\xbf"))
        keys = re.findall(r'^ (\S+):0 "', read_text(loc), re.M)
        self.assertEqual(len(keys), len(set(keys)))
        for item in DEC.children:
            self.assertIn(item.key, keys)
            self.assertIn(item.key + "_desc", keys)
        for e in EV.values():
            for n in e.iter():
                if n.key in ("title", "desc", "text", "name", "custom_effect_tooltip") and n.value:
                    self.assertIn(n.value, keys)
        sl = load("common/scripted_localisation/" + FILE)
        for n in sl.iter():
            if n.key == "localization_key":
                self.assertIn(n.value, keys)
        self.assertEqual({n.scalar("name") for n in sl.children},
                         set(re.findall(r"\[(GetUS88\w+)\]", read_text(loc))))
        for tree in load("common/national_focus/USA_1990s_Administrations.txt").getall("focus_tree"):
            focuses = tree.getall("focus")
            links = {n.value for f in focuses for pr in f.getall("prerequisite") for n in pr.getall("focus")}
            for f in focuses:
                if f.scalar("id").endswith("_program") and f.get("available"):
                    self.assertIn(f.scalar("id"), links)
                    self.assertIn(f.scalar("id"), keys)


if __name__ == "__main__":
    unittest.main()
