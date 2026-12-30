"""Execute the production treaty clauses with explicit player choices and a small state fixture.

The fixture deliberately stubs UI, leaders and combat. Use native_union.py for engine scopes.
"""
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date, timedelta
import operator
import re
import unittest

from check_scripts import MOD, REPUBLICS, read_text
from check_transition import script

UT = "CWIC_Union_Treaty.txt"
rules = script("common/scripted_triggers/"+UT)
order = script("common/scripted_triggers/CWIC_1990s_triggers.txt")
scripts = [script("common/scripted_effects/"+f) for f in
           (UT, "CWIC_Union_Settlement.txt", "CWIC_1980_republics.txt")]
effects = {e.key: e for root in scripts for e in root.children}
events = {e.scalar("id"): e for f in (UT, "cwic80_union.txt", "CWIC_Soviet_Collapse.txt")
          for e in script("events/"+f).getall("country_event")}
decisions = script("common/decisions/"+UT).get("cwic_ut_congress")
hooks = script("common/on_actions/"+UT).get("on_actions")
compare = {"=": operator.eq, ">": operator.gt, "<": operator.lt}


class Union:
    effect_library = effects

    def __init__(self, direct=True):
        self.direct = direct
        self.game_rules = {}
        self.historical = False
        self.parties = defaultdict(lambda: "communism")
        self.day = date(1991, 12, 26 if direct else 25)
        self.tags = REPUBLICS | {"SOV"}
        self.subject = set(REPUBLICS)
        self.flags = defaultdict(dict)
        self.values = defaultdict(Counter)
        self.calls = Counter()
        self.ideas = defaultdict(set)
        self.targets = {}
        self.origin = None
        self.humans = set(REPUBLICS)
        self.owner = {"137": "UKR", "1037": "UKR", "219": "SOV"}
        self.values["SOV"]["currentMoney"] = 1000
        self.values["global"]["cwic_ut_version"] = 1
        for t in REPUBLICS:
            self.flags[t]["cwic80_sovereignty"] = self.day
        self.g = self.flags["global"]

    def mark(self, *flags):
        for flag in flags:
            self.g["cwic_ut_"+flag] = self.day

    def variable(self, name, t):
        if "." in name:
            t, name = name.split(".")
            if t == "FROM":
                t = self.origin
        return self.values[t][name]

    def number(self, val, t):
        try:
            return float(val)
        except ValueError:
            return self.variable(val, t)

    def check(self, n, t):
        k, v = n.key, n.value
        if k in ("AND", "trigger", "limit", "modifier"):
            return all(self.check(c, t) for c in n.children)
        if k == "NOT":
            assert len(n.children) == 1
            return not self.check(n.children[0], t)
        if k == "OR":
            return any(self.check(c, t) for c in n.children)
        if k == "any_country":
            return any(all(self.check(c, u) for c in n.children) for u in self.tags)
        if k == "FROM":
            return all(self.check(c, self.origin) for c in n.children)
        if k in REPUBLICS or k == "SOV":
            return k in self.tags and all(self.check(c, k) for c in n.children)
        if k in ("has_global_flag", "has_country_flag"):
            flags = self.g if k == "has_global_flag" else self.flags[t]
            name = v or n.scalar("flag")
            return name in flags and (not n.get("days") or
                                      (self.day-flags[name]).days > int(n.scalar("days")))
        if k == "check_variable":
            x, = n.children
            return compare[x.op](self.variable(x.key, t), self.number(x.value, t))
        if k == "date":
            return compare[n.op](self.day, date(*map(int, v.split("."))))
        if k == "has_government":
            return self.parties[t] == v
        if k == "has_game_rule":
            return self.game_rules.get(n.scalar("rule"), "DEFAULT") == n.scalar("option")
        if k == "tag":
            return t == v
        if k == "country_exists":
            return v in self.tags
        if k == "has_country_leader":
            return t == "RUS" and n.scalar("name") == "Boris Yeltsin"
        if k == "owns_state":
            return self.owner.get(v) == t
        if k == "is_subject_of":
            return t in self.subject and v == "SOV"
        if k in ("is_in_faction_with", "has_war_with"):
            return False
        bools = {"CWIC_transition_historical": self.historical,
                 "cwic_started_from_1980_bookmark": self.direct, "cwic_started_from_1949_bookmark": not self.direct,
                 "is_ai": t not in self.humans, "is_subject": t in self.subject, "is_in_faction": False,
                 "exists": t in self.tags, "CWIC_collapse_reformer_in_moscow": False, "always": True}
        if k in bools:
            return bools[k] == (v == "yes")
        rule = rules.get(k) or order.get(k)
        if rule:
            return all(self.check(c, t) for c in rule.children) == (v == "yes")
        raise AssertionError((k, v, n.line))

    def apply(self, node, t="SOV", prev=None):
        taken = False
        for n in node.children:
            k, v = n.key, n.value
            if k in ("trigger", "limit", "ai_chance", "name", "log", "add_stability",
                     "promote_character", "add_political_power", "load_focus_tree", "set_capital",
                     "create_country_leader", "Super_Event_Fall_of_Soviet_Union_Play"):
                continue
            if k in ("if", "else_if", "else"):
                if k == "if":
                    taken = False
                if not taken and (k == "else" or self.check(n.get("limit"), t)):
                    self.apply(n, t, prev)
                    taken = True
            elif k == "every_country":
                for u in sorted(self.tags):
                    if self.check(n.get("limit"), u):
                        self.apply(n, u, t)
            elif k == "FROM":
                self.apply(n, self.origin, t)
            elif k in self.tags or k.startswith("event_target:"):
                self.apply(n, self.targets[k.split(":")[1]] if ":" in k else k, t)
            elif k in self.effect_library:
                self.apply(self.effect_library[k], t, prev)
            elif k in ("set_global_flag", "clr_global_flag", "set_country_flag", "clr_country_flag"):
                flags = self.g if "global" in k else self.flags[t]
                if k.startswith("clr"):
                    flags.pop(v, None)
                else:
                    flags[v or n.scalar("flag")] = self.day
            elif k in ("country_event", "news_event"):
                self.calls[t, v or n.scalar("id")] += 1
            elif k in ("add_ideas", "remove_ideas"):
                (self.ideas[t].add if k == "add_ideas" else self.ideas[t].discard)(v)
            elif k == "save_global_event_target_as":
                self.targets[v] = t
            elif k == "clear_global_event_target":
                self.targets.pop(v, None)
            elif k == "set_politics":
                if n.scalar("ruling_party"):
                    self.parties[t] = n.scalar("ruling_party")
            elif k == "puppet":
                self.subject.add(prev if v == "PREV" else v)
            elif k == "set_autonomy":
                target = n.scalar("target")
                u = prev if target == "PREV" else target
                if n.scalar("autonomy_state") == "autonomy_free":
                    self.subject.discard(u)
                else:
                    self.subject.add(u)
                    self.parties[u] = self.parties[t]
            elif k == "transfer_units_fraction":
                assert t == "SOV" and n.scalar("target") == "RUS" and n.scalar("size") == "1"
                self.calls["RUS", "forces"] += 1
            elif k == "annex_country":
                assert self.calls["RUS","forces"] == 1 and n.scalar("transfer_troops") == "no"
                self.tags.remove(n.scalar("target"))
                self.owner["219"] = t
            elif k == "clamp_variable":
                name = n.scalar("var")
                self.values[t][name] = max(float(n.scalar("min")), min(float(n.scalar("max")), self.values[t][name]))
            elif k.endswith("_variable"):
                x, = n.children
                dest, key = x.key.split(".") if "." in x.key else (t, x.key)
                value = self.number(x.value.replace("PREV.", str(prev)+"."), t)
                op = {"set_variable": lambda a,b: b, "multiply_variable": operator.mul,
                      "add_to_variable": operator.add, "subtract_from_variable": operator.sub}[k]
                self.values[dest][key] = op(self.values[dest][key], value)
            else:
                self.extra_effect(n, t, prev)

    def extra_effect(self, n, t, prev):
        raise AssertionError((n.key, n.value, n.line))

    def do(self, key, t="SOV"):
        self.apply(effects["cwic_ut_"+key], t)

    def vote(self, name, letter, tag):
        event = events[name]
        assert self.calls[tag, name] > 0, (tag, name)
        self.calls[tag, name] -= 1
        opt = next(x for x in event.getall("option") if x.scalar("name") == name+"."+letter)
        for n in (event, opt):
            assert not n.get("trigger") or self.check(n.get("trigger"), tag), (name, letter, tag)
        self.apply(opt, tag)

    def respond(self, yes, model, exit_russia=False):
        for t in sorted(self.subject - {"RUS"}):
            self.vote("cwic_ut.12", model if t in yes else "d", t)
        self.vote("cwic_ut.13", "d" if exit_russia else model, "RUS")

    def start(self, yes, model="b", exit_russia=False):
        self.mark("talks", "drafting")
        self.calls["SOV","cwic_ut.11"] += 1
        self.vote("cwic_ut.11", model, "SOV")
        self.do("call_votes")
        self.respond(yes, model, exit_russia)
        if self.direct:
            cal = script("common/scripted_effects/CWIC_1980_calendar_SOV.txt")
            end = next(n.parent for n in cal.iter() if n.key == "cwic_ut_deadline")
            assert self.check(end.get("limit"), "SOV")
            self.apply(end)
        else:
            self.apply(events["cwic_collapse.101"].get("immediate"))
        self.do("founding_tick")

    def advance(self, days):
        for _ in range(days):
            self.day += timedelta(days=1)
            if "SOV" in self.tags:
                self.apply(hooks.get("on_daily_SOV").get("effect"))

    def cast(self, *tags):
        for t in tags:
            self.apply(decisions.get("cwic_ut_accept").get("complete_effect"), t)


class TreatyTests(unittest.TestCase):
    def test_scripts_and_text(self):
        loc = MOD/"localisation/english/CWIC_Union_Treaty_l_english.yml"
        self.assertTrue(loc.read_bytes().startswith(b"\xef\xbb\xbf"))
        lines = read_text(loc).splitlines()[1:]
        keys = re.findall(r'^ (\S+):0 "[^"]+"$', "\n".join(lines), re.M)
        self.assertEqual(len(lines), len(set(keys)))
        files = [*scripts, rules, hooks, decisions, script("events/"+UT),
                 script("common/ideas/"+UT), script("common/autonomous_states/"+UT),
                 script("common/decisions/categories/"+UT)]
        for n in files[-4].getall("country_event"):
            if n.scalar("hidden") != "yes":
                self.assertIn(n.scalar("title"), keys)
                for desc in n.getall("desc"):
                    self.assertIn(desc.value or desc.scalar("text"), keys)
                names = {choice.scalar("name") for choice in n.getall("option")}
                for desc in n.getall("desc"):
                    self.assertNotIn(desc.value or desc.scalar("text"), names)
                for choice in n.getall("option"):
                    self.assertIn(choice.scalar("name"), keys)
                    self.assertIsNotNone(choice.get("ai_chance"))
        for d in decisions.children:
            self.assertIn(d.key, keys)
            self.assertIn(d.key+"_desc", keys)
        for root in files:
            for n in root.iter():
                if n.key and n.key.startswith("cwic_ut_") and n.value in ("yes", "no"):
                    self.assertTrue(n.key in effects or rules.get(n.key), n.key)
                if n.key == "country_event":
                    eid = n.value or n.scalar("id")
                    if eid.startswith("cwic_ut."):
                        self.assertIn(eid, events)
                if n.key == "create_country_leader":
                    self.assertTrue((MOD/n.scalar("picture")).is_file())

    def test_both_calendars_all_outcomes(self):
        for direct in (True, False):
            for model in "abc":
                with self.subTest(direct=direct, model=model):
                    s = Union(direct)
                    s.start({"BLR", "KAZ", "UZB"}, model)
                    expected = {"BLR", "KAZ", "UZB", "RUS"}
                    self.assertEqual(s.subject, set() if model == "c" else expected)
                    self.assertEqual({t for t in s.tags if "cwic_ut_member" in s.flags[t]}, expected)
                    self.assertEqual(s.values["global"]["cwic_ut_members"], 4)
                    self.assertTrue(all(s.check(c, "SOV") for c in order.get("CWIC_90S_CONTINUED_BIPOLAR_ORDER").children))
                    s.do("depart", "UZB")
                    self.assertNotIn("cwic_ut_rescue", s.g)
                    self.assertEqual(s.values["global"]["cwic_ut_members"], 3)
                    s.do("depart", "RUS")
                    self.assertNotIn("SOV", s.tags)
                    self.assertNotIn("cwic_ut_rescue", s.g)
                    self.assertEqual(s.values["UKR"]["currentMoney"], 0)
                    self.assertEqual(s.values["UZB"]["currentMoney"], 0)
                    self.assertEqual(s.calls["RUS", "Soviet_End.1"], 1)
            s = Union(direct)
            s.start(REPUBLICS, exit_russia=True)
            self.assertNotIn("SOV", s.tags)
            self.assertEqual(s.owner["219"], "RUS")
            self.assertIn("Soviet_Dissolution", s.g)
            self.assertFalse(s.subject)
            self.assertEqual(s.values["UKR"]["currentMoney"], 180)
            self.assertAlmostEqual(sum(s.values[t]["currentMoney"] for t in REPUBLICS), 1000)
            s.do("dissolve")
            self.assertEqual(s.calls["RUS","Soviet_End.1"], 1)

    def test_emergency_and_revision(self):
        for direct in (True, False):
            s = Union(direct)
            s.start({"BLR"})
            self.assertIn("cwic_ut_emergency", s.g)
            s.advance(42)
            grant = deepcopy(s)
            grant.flags["KAZ"]["cwic_ut_offer"] = grant.day
            grant.calls["KAZ","cwic_ut.15"] += 1
            grant.vote("cwic_ut.15","a","KAZ")
            grant.advance(1)
            self.assertEqual(grant.values["KAZ"]["currentMoney"], 3)
            self.assertEqual(grant.values["SOV"]["currentMoney"], 997)
            self.assertIn("cwic_ut_renewed", grant.g)
            self.assertIn("cwic_ut_member", grant.flags["BLR"])
            s.do("choose_draft")
            s.vote("cwic_ut.11","c","SOV")
            self.assertEqual(s.values["global"]["cwic_ut_signatures"], 0)
            self.assertNotIn("cwic_ut_signed",s.flags["RUS"])
            self.assertNotIn("cwic_ut_signed",s.flags["BLR"])
            leave = deepcopy(s)
            leave.respond(REPUBLICS, "c", True)
            self.assertNotIn("SOV", leave.tags)
            ok = deepcopy(s)
            ok.respond({"KAZ","UZB"}, "c")
            ok.advance(1)
            self.assertIn("cwic_ut_renewed", ok.g)
            self.assertNotIn("cwic_ut_member",ok.flags["BLR"])
            s.respond({"KAZ"}, "c")
            s.advance(47)
            self.assertIn("SOV", s.tags)
            self.assertEqual(s.values["global"]["cwic_ut_days"], 1)
            deepcopy_save = deepcopy(s)
            deepcopy_save.advance(1)
            self.assertNotIn("SOV",deepcopy_save.tags)

    def test_common_tax_amendment(self):
        s = Union()
        s.start({"BLR"})
        s.advance(12)
        s.apply(decisions.get("cwic_ut_amend").get("complete_effect"))
        self.assertEqual(s.values["global"]["cwic_ut_signatures"], 0)
        self.assertEqual(s.values["global"]["cwic_ut_days"], 78)
        s.respond({"BLR", "KAZ"}, "b")
        s.advance(1)
        s.values["KAZ"]["currentMoney"] = 100
        s.do("budget", "KAZ")
        self.assertEqual(s.values["KAZ"]["currentMoney"], 99)

    def test_ai_preferences_and_bookmark_rules(self):
        def available(s, number, tag):
            options = []
            for opt in events[f"cwic_ut.{number}"].getall("option"):
                if opt.get("trigger") and not s.check(opt.get("trigger"), tag):
                    continue
                chance = opt.get("ai_chance")
                weight = float(chance.scalar("factor"))
                for mod in chance.getall("modifier"):
                    if all(s.check(c, tag) for c in mod.children if c.key != "factor"):
                        weight *= float(mod.scalar("factor"))
                if weight > 0:
                    options.append(opt.scalar("name").split(".")[-1])
            return "".join(options)

        for direct in (False, True):
            for model, letter in (("central", "a"), ("federal", "b"), ("confederal", "c")):
                s = Union(direct)
                s.mark("talks", model)
                s.flags["SOV"].update(cwic_ut_ministries=s.day, cwic_ut_demonstrations=s.day)
                s.historical = True
                self.assertEqual(available(s, 7, "SOV"), "a")
                self.assertEqual(available(s, 13, "RUS"), "d")
                s.game_rules["CWIC_1980_COUP"] = "HARDLINE"
                s.game_rules["CWIC_1980_TREATY"] = "UNION"
                self.assertEqual(available(s, 7, "SOV"), "b" if direct else "a")
                self.assertEqual(available(s, 13, "RUS"), letter if direct else "d")
                if direct:
                    for t in ("KAZ","BLR","UZB"):
                        self.assertEqual(available(s, 12, t), letter)
                s.game_rules.clear()
                s.historical = False
                self.assertEqual(available(s, 7, "SOV"), "abc")
                self.assertEqual(available(s, 13, "RUS"), letter+"d")
                s.game_rules["CWIC_1980_TREATY"] = "DISSOLUTION"
                self.assertEqual(available(s, 13, "RUS"), "d" if direct else letter+"d")

    def test_independent_ukraine(self):
        s = Union()
        s.start({"KAZ", "BLR"})
        s.day = date(1994,8,1)
        s.do("month")
        s.do("month")
        self.assertEqual(s.calls["UKR", "CIS_90.3"],1)
        s.day = date(1997,6,1)
        s.do("month")
        self.assertEqual(s.calls["UKR", "cwic_ut.35"],1)
        s.mark("fleet_refused")
        s.g.pop("cwic_ut_fleet_pending")
        s.do("month")
        self.assertEqual(s.calls["UKR", "cwic_ut.35"],1)

    def test_admissions(self):
        for model, voter, pass_vote in (("a",["SOV"],True), ("b",["RUS","KAZ"],True),
                                       ("c",["RUS","KAZ"],False), ("c",["RUS","KAZ","UZB"],True)):
            s = Union()
            s.start({"KAZ","UZB"}, model)
            s.do("apply","BLR")
            s.cast(*voter)
            s.advance(21)
            self.assertEqual("cwic_ut_member" in s.flags["BLR"], pass_vote)
            self.assertNotIn("cwic_ut_poll",s.g)
            self.assertNotIn("cwic_ut_booked",s.g)

    def test_rescue_after_new_year(self):
        for direct in (True, False):
            s = Union(direct)
            s.start({"BLR","KAZ"})
            s.day = date(1999,12,27)
            s.do("depart","KAZ")
            s.advance(65)
            s.do("apply","UZB")
            s.cast("RUS")
            s.advance(4)
            self.assertNotIn("cwic_ut_member",s.flags["UZB"])
            rescue = deepcopy(s)
            rescue.cast("BLR")
            rescue.advance(30)
            self.assertIn("cwic_ut_member",rescue.flags["UZB"])
            self.assertNotIn("cwic_ut_rescue", rescue.g)
            s.advance(17)
            s.do("apply","UKR")
            s.advance(3)
            self.assertIn("cwic_ut_rescue",s.g)
            s.advance(1)
            self.assertNotIn("SOV", s.tags)
            self.assertNotIn("cwic_ut_poll", s.g)

    def test_fleet_and_budget(self):
        s = Union()
        s.start({"BLR","KAZ"})
        s.values["KAZ"]["currentMoney"] = 100
        s.flags["KAZ"]["cwic_ut_exception"] = s.day
        s.do("budget","KAZ")
        self.assertEqual(s.values["KAZ"]["currentMoney"], 99)
        self.assertEqual(s.values["SOV"]["currentMoney"], 1001)
        s.mark("fleet_pending","lease_premium")
        refused = deepcopy(s)
        refused.mark("fleet_refused")
        refused.do("fleet_settle")
        self.assertNotIn("CIS_black_sea_fleet_partitioned", refused.g)
        s.do("fleet_settle")
        s.do("fleet_settle")
        self.assertEqual(s.values["UKR"]["currentMoney"], 5)
        s.do("depart","RUS")
        self.assertIn("RUS_sevastopol_naval_lease", s.ideas["RUS"])
        self.assertEqual(s.values["UKR"]["currentMoney"], 5)

    def test_republican_withdrawal_routes(self):
        for tag in ("RUS", "KAZ"):
            for model, number in (("a", 24), ("b", 26), ("c", 28)):
                with self.subTest(model=model, republic=tag):
                    s = Union()
                    s.start({"KAZ", "BLR", "UZB"}, model)
                    s.apply(decisions.get("cwic_ut_leave").get("complete_effect"), tag)
                    target = "SOV" if model == "a" else tag
                    self.assertEqual(s.calls[target, f"cwic_ut.{number}"], 1)
                    self.assertIn("SOV", s.tags)
                    self.assertIn("cwic_ut_member", s.flags[tag])
                    if model == "a":
                        s.origin = tag
                        veto = deepcopy(s)
                        veto.vote("cwic_ut.24", "c", "SOV")
                        self.assertIn("cwic_ut_member", veto.flags[tag])
                        self.assertEqual(veto.calls[tag,"cwic_ut.25"], 1)
                        s.vote("cwic_ut.24", "a", "SOV")
                    if model == "b":
                        # Test both edges of the actual binding result, independently
                        # of which campaign was chosen and the random swing.
                        s.calls[tag,"cwic_ut.27"] += 1
                        tied = deepcopy(s)
                        tied.values[tag]["cwic_ut_support"] = 50
                        tied.vote("cwic_ut.27", "b", tag)
                        self.assertIn("cwic_ut_member", tied.flags[tag])
                        s.values[tag]["cwic_ut_support"] = 51
                        s.vote("cwic_ut.27", "a", tag)
                    if model == "c":
                        s.vote("cwic_ut.28", "a", tag)
                    self.assertEqual("SOV" in s.tags, tag != "RUS")
                    self.assertNotIn("cwic_ut_member", s.flags[tag])

    def test_commission_and_military_inheritance(self):
        s = Union()
        s.start({"BLR","KAZ"})
        s.origin = "UKR"
        s.values["UKR"]["cwic_ut_receivable"] = 4
        s.do("settle_cash")
        s.do("settle_cash")
        self.assertEqual(s.values["SOV"]["currentMoney"], 996)
        self.assertEqual(s.values["UKR"]["currentMoney"], 4)
        self.assertIn("cwic_ut_pensions", s.flags["UKR"])
        s.do("depart", "RUS")
        self.assertEqual(s.values["UKR"]["currentMoney"], 4)
        self.assertEqual(s.values["SOV"]["currentMoney"], 0)
        self.assertAlmostEqual(sum(s.values[t]["currentMoney"] for t in REPUBLICS),1000)

    def test_party_pledge_and_charter_costs(self):
        s = Union(False)
        s.mark("talks","drafting","emergency_powers")
        s.flags["SOV"]["cwic_ut_pledge"] = s.day
        compact = next(o for o in events["cwic_ut.11"].getall("option") if o.scalar("name").endswith(".c"))
        self.assertFalse(s.check(compact.get("trigger"),"SOV"))
        s.apply(decisions.get("cwic_ut_civil").get("complete_effect"))
        self.assertTrue(s.check(compact.get("trigger"),"SOV"))
        s.flags["SOV"]["cwic_ut_pavlov"] = s.day
        s.calls["SOV","cwic_ut.11"] += 1
        s.vote("cwic_ut.11","b","SOV")
        self.assertEqual(s.values["SOV"]["currentMoney"],995)

    def test_approval_thresholds(self):
        for count in range(2,15):
            for yes in range(count+1):
                s = Union()
                members = ["RUS"]+sorted(REPUBLICS-{"RUS"})[:count-1]
                s.mark("federal")
                for tag in members:
                    s.flags[tag]["cwic_ut_member"] = s.day
                s.cast(*members[:yes])
                s.do("recount")
                check = rules.get("cwic_ut_ballot_passes")
                self.assertEqual(all(s.check(c, "SOV") for c in check.children), yes*3 >= count*2)
                del s.g["cwic_ut_federal"]
                s.mark("confederal")
                self.assertEqual(all(s.check(c, "SOV") for c in check.children), yes == count)

    def test_no_deadline_extension_and_no_resurrection(self):
        s = Union()
        s.start({"BLR"})
        s.advance(89)
        s.do("choose_draft")
        s.vote("cwic_ut.11","c","SOV")
        self.assertIn("cwic_ut_pending",s.flags["RUS"])
        s.advance(1)
        self.assertIn("Soviet_Dissolution",s.g)
        self.assertNotIn("cwic_ut_pending", s.flags["RUS"])
        s.do("apply","KAZ")
        self.assertNotIn("cwic_ut_poll",s.g)
        s.do("ratify")
        self.assertNotIn("cwic_ut_renewed",s.g)

    def test_committee_recognition_and_leadership(self):
        for tag,letter in (("KAZ","a"),("UKR","b")):
            s = Union()
            s.mark("emergency_powers")
            s.flags[tag]["cwic80_exit_vote"] = s.day
            s.calls[tag,"cwic80_union.9"] += 1
            s.vote("cwic80_union.9",letter,tag)
            self.assertIn("cwic80_exit_vote",s.flags[tag])
            self.assertNotIn("cwic_ut_signed",s.flags[tag])
        for outcome in "abc":
            s = Union()
            s.mark("talks","emergency_powers")
            s.flags["SOV"].update(cwic_ut_ministries=s.day,cwic_ut_demonstrations=s.day)
            s.calls["SOV","cwic_ut.7"] += 1
            s.vote("cwic_ut.7",outcome,"SOV")
            if outcome == "b":
                s.vote("cwic_ut.8","a","SOV")
                for choice,flag in zip("abc",("yanayev","kryuchkov","pavlov")):
                    run = deepcopy(s)
                    run.vote("cwic_ut.9",choice,"SOV")
                    self.assertIn("cwic_ut_"+flag, run.flags["SOV"])
                    self.assertNotIn("cwic_ut_"+flag, run.flags["RUS"])
            else:
                self.assertNotIn("cwic_ut_emergency_powers", s.g)
                self.assertIn("cwic80_coup_failed" if outcome == "a" else "cwic_ut_compromise", s.g)


if __name__ == "__main__":
    unittest.main()
