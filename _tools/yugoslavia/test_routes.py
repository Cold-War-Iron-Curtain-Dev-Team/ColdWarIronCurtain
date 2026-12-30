"""Evaluate selected paths directly from the generated script AST.

This narrow interpreter intentionally rejects unrecognised effects. It checks
state propagation and accounting, not engine-specific combat or GUI rendering.
"""

import operator
import unittest
from collections import defaultdict
from copy import deepcopy

from engine import NAMES, STATES
from validate import parsed

ACTIONS = parsed("common/scripted_effects/YU_campaign.txt")
CHOICES = {
    c.scalar("id"): c.getall("option") for c in parsed("events/YU_campaign.txt").getall("country_event")
}
OPS = {"=": operator.eq, ">": operator.gt, "<": operator.lt}


class Run:
    def __init__(self):
        self.v = defaultdict(float)
        self.flags = defaultdict(set)
        self.active = set(NAMES)
        self.subject = {t: "YUG" for t in STATES}
        self.funds = True
        self.messages = []
        self.shares = []
        self.governments = {}
        self.access = set()
        for t in STATES:
            self.flags[t].add("yu_member")
            self.v[t + ".currentMoney"] = 1
            self.v[t + ".grossdomesticproduct"] = 300
        self.v["global.yu_members"] = 6
        self.v["global.yu_cohesion"] = 55
        self.v["global.yu_loyalty"] = 65
        self.v["YUG.currentMoney"] = 100

    def target(self, key, tag):
        return key if "." in key else tag + "." + key

    def number(self, val, tag):
        try:
            return float(val)
        except ValueError:
            return self.v[self.target(val, tag)]

    def test(self, n, tag):
        k, z = n.key, n.value
        if k in ("limit", "AND") or k in NAMES:
            return all(self.test(c, k if k in NAMES else tag) for c in n.children)
        if k == "OR":
            return any(self.test(c, tag) for c in n.children)
        if k == "NOT":
            return not any(self.test(c, tag) for c in n.children)
        if k == "country_exists":
            return z in self.active
        if k == "tag":
            return z == tag
        if k == "is_subject_of":
            return self.subject.get(tag) == z
        if k == "has_character":
            return False
        if k == "gives_military_access_to":
            return (tag, z) in self.access
        if k == "cwic_economy_enabled":
            return self.funds
        if k == "has_country_flag":
            return z in self.flags[tag]
        if k == "has_global_flag":
            return z in self.flags["global"]
        if k == "check_variable":
            a = n.children[0]
            return OPS[a.op](self.number(a.key, tag), self.number(a.value, tag))
        if k == "always":
            return z == "yes"
        raise AssertionError((k, z, tag, n.line))

    def choose(self, tag, num, i):
        self.run(CHOICES[f"yu.{num}"][i], tag)

    def run(self, body, tag="YUG"):
        if isinstance(body, str):
            body = ACTIONS.get("yu_" + body)
        last = False
        for a in body.children:
            k, z = a.key, a.value
            if k == "if":
                last = self.test(a.get("limit"), tag)
                if last:
                    self.run(a, tag)
            elif k == "else":
                if not last:
                    self.run(a, tag)
            elif k in {
                "limit",
                "trigger",
                "name",
                "ai_chance",
                "log",
                "drop_cosmetic_tag",
                "add_stability",
                "add_political_power",
                "set_politics",
                "promote_character",
            }:
                pass
            elif k == "diplomatic_relation":
                if a.scalar("relation") == "military_access":
                    pair = (tag, a.scalar("country"))
                    if a.scalar("active") == "yes":
                        # The game logs an error when a relation is granted twice.
                        assert pair not in self.access, ("access granted twice", pair, a.line)
                        self.access.add(pair)
                    else:
                        self.access.discard(pair)
            elif k == "create_country_leader":
                self.governments[tag] = a.scalar("name").strip('"')
            elif k == "country_event":
                self.enqueue(tag, z or a.scalar("id"), int(a.scalar("days") or 0))
            elif k in NAMES:
                self.run(a, k)
            elif k in ("set_variable", "add_to_variable", "multiply_variable", "subtract_from_variable"):
                op = {
                    "set_variable": lambda _, y: y,
                    "add_to_variable": operator.add,
                    "multiply_variable": operator.mul,
                    "subtract_from_variable": operator.sub,
                }[k]
                c = a.children[0]
                key = self.target(c.key, tag)
                self.v[key] = op(self.v[key], self.number(c.value, tag))
            elif k == "clamp_variable":
                key = self.target(a.scalar("var"), tag)
                self.v[key] = max(float(a.scalar("min")), min(self.v[key], float(a.scalar("max"))))
            elif k in ("set_global_flag", "set_country_flag", "clr_global_flag", "clr_country_flag"):
                fs = self.flags["global" if "global" in k else tag]
                (fs.add if k.startswith("set") else fs.discard)(z or a.scalar("flag"))
                if a.scalar("days"):
                    self.expiry(tag, a.scalar("flag"), int(a.scalar("days")))
            elif k == "transfer_units_fraction":
                self.shares.append((a.scalar("target"), float(a.scalar("army_ratio") or a.scalar("size"))))
            elif k == "set_autonomy":
                if a.scalar("autonomy_state") == "autonomy_free":
                    self.subject.pop(a.scalar("target"))
                else:
                    self.subject[a.scalar("target")] = tag
            elif k.startswith("yu_") and z == "yes":
                self.run(k[3:], tag)
            else:
                self.external(a, tag)

    def expiry(self, tag, flag, days):
        # The short route tests do not advance the calendar.
        pass

    def enqueue(self, tag, event, delay):
        self.messages.append((tag, event))

    def external(self, a, tag):
        raise AssertionError((tag, a.key, a.line))


class Campaign(unittest.TestCase):
    def test_chair_and_replacement(self):
        x = Run()
        x.run("setup_seats")
        x.run("open_motion")
        x.flags["global"].add("yu_emergency_motion")
        y = deepcopy(x)
        x.run("count")
        self.assertEqual((x.v["global.yu_yes"], x.v["global.yu_no"]), (4, 4))
        y.v["global.yu_BOS_pressure"] = 4
        y.v["global.yu_chair"] = 2
        y.run("count")
        self.assertEqual((y.v["global.yu_yes"], y.v["global.yu_no"]), (5, 3))
        before = deepcopy(y.v)
        y.run("chamber_tick")
        self.assertEqual(before, y.v)
        z = Run()
        z.run("setup_seats")
        z.run("open_motion")
        z.flags["global"].add("yu_BOS_vacant")
        z.run("count")
        self.assertEqual(z.v["global.yu_yes"] + z.v["global.yu_no"], 7)

    def test_budget(self):
        x = Run()
        x.flags["CRO"].add("yu_withhold")
        x.v["MNT.currentMoney"] = 0
        x.run("budget")
        self.assertAlmostEqual(x.v["YUG.currentMoney"], 100.6)
        self.assertAlmostEqual(x.v["CRO.yu_arrears"], 0.15)
        self.assertIn("yu_shortfall", x.flags["MNT"])
        self.assertNotIn("yu_shortfall", x.flags["CRO"])
        y = deepcopy(x)
        y.funds = False
        y.run("budget")
        self.assertEqual(y.v, x.v)

    def test_successive_exits(self):
        x = Run()
        x.flags["SLV"].add("yu_negotiated")
        x.run("leave_SLV")
        x = deepcopy(x)
        x.run("leave_SLV")
        x.run("leave_CRO")
        self.assertEqual(x.v["global.yu_members"], 4)
        self.assertEqual(len(x.shares), 2)
        self.assertAlmostEqual(sum(x.v[t + ".currentMoney"] for t in ["YUG", *STATES]), 106)
        self.assertAlmostEqual(x.v["CRO.currentMoney"], 1 + (100 - 9.8) * 0.154)
        self.assertEqual(x.v["YUG.yu_capacity"], 1200)
        x.run("budget")
        self.assertEqual(x.v["CRO.yu_paid"], 0)
        self.assertEqual(x.v["SLV.yu_paid"], 0)

    def test_nomination_and_defeat(self):
        x = Run()
        x.v["BOS.yu_assembly_sds"] = 82
        x.v["BOS.yu_coalition"] = 50
        x.choose("BOS", 104, 0)
        self.assertNotIn("yu_kar_seat", x.flags["global"])
        self.assertIn("yu_lost_bid", x.flags["BOS"])
        x.v["BOS.yu_coalition"] = 68
        x.choose("BOS", 104, 0)
        self.assertIn("yu_kar_seat", x.flags["global"])
        self.assertEqual(x.v["global.yu_BOS_loyalty"], 2)

    def test_dayton_veto_and_replay(self):
        for veto, total in [(0, 6), (1, 0)]:
            x = Run()
            x.flags["global"].add("yu_appropriation")
            x.v["global.yu_veto"] = veto
            x.choose("FBH", 304, 1)
            x = deepcopy(x)
            x.choose("FBH", 304, 0)
            self.assertEqual(x.v["global.yu_delegates"], 1)
            x.choose("SRP", 305, 0)
            x.choose("SRP", 305, 0)
            x.run("appropriation", "BOS")
            self.assertEqual(x.v["global.yu_relief"], total)
            self.assertEqual(len(x.messages), 3)


if __name__ == "__main__":
    unittest.main()
