"""Exercise dated CWIC scripts without a game install. AI takes the highest eligible weight.

Uses the actual on-actions, event queue, government and settlement effects. This
models the political timeline only. Combat, supplies, diplomacy, the core CWIC
economy, random choices and focus selection require in-game testing.
"""

import unittest
from collections import defaultdict
from datetime import date, timedelta
from functools import lru_cache
from operator import itemgetter

from engine import STATES
from test_routes import CHOICES, OPS, Run
from validate import parse, parsed

HOOKS = parsed("common/on_actions/YU_campaign.txt").get("on_actions")
DAILY = {a.key[9:]: a.get("effect") for a in HOOKS.children if a.key.startswith("on_daily_")}
RULES = parsed("common/scripted_triggers/YU_campaign.txt")


@lru_cache(None)
def parse_day(iso):
    return date(*map(int, iso.split(".")))


class Timeline(Run):
    def __init__(self, overrides=None):
        super().__init__()
        self.active = {"YUG"}
        self.subject.clear()
        self.flags.clear()
        self.v.clear()
        self.v["YUG.currentMoney"] = 100
        self.map = {sid: "YUG" for group in STATES.values() for sid in group}
        self.map[107] = "YUG"
        self.wars = set()
        self.queue = defaultdict(list)
        self.overrides = overrides or {}
        self.today = date(1980, 1, 1)
        self.ledger = []
        self.expire = {}
        self.players = set()
        self.officer = "YUG"
        self.posted = False
        self.power = 100

    def test(self, n, tag):
        k, z = n.key, n.value
        if k == "date":
            return OPS[n.op](self.today, parse_day(z))
        if k in ("trigger", "modifier", "visible", "available") or (k.startswith("yu_") and RULES.get(k)):
            return (
                all(self.test(c, tag) for c in n.children if c.key != "factor")
                if n.children
                else all(self.test(c, tag) for c in RULES.get(k).children)
            )
        if k == "has_game_rule":
            return n.scalar("option") == "DAYTON"
        if k == "cwic80_historical_ai":
            return True
        if k == "cwic_started_from_1980_bookmark":
            return True
        if k.isdigit():
            return all(self.test(c, k) for c in n.children)
        if k == "is_owned_by":
            return self.map[int(tag)] == z
        if k == "owns_state":
            return self.map[int(z)] == tag
        if k == "has_war_with":
            return frozenset([tag, z]) in self.wars
        if k == "is_subject":
            return (tag in self.subject) == (z == "yes")
        if k == "is_ai":
            return (tag not in self.players) == (z == "yes")
        if k == "has_idea":
            return False
        if k == "has_character":
            return z == "YUG_yu_mladic" and self.officer == tag
        if k == "has_political_power":
            return OPS[n.op](self.power, float(z))
        return super().test(n, tag)

    def expiry(self, tag, flag, days):
        self.expire[tag, flag] = self.today + timedelta(days=days)

    def decide(self, tag, key):
        d = parsed("common/decisions/YU_campaign.txt").get("yu_affairs").get("yu_" + key)
        assert self.test(d.get("visible"), tag) and self.test(d.get("available"), tag), (tag, key, self.today)
        self.run(d.get("complete_effect"), tag)
        self.resolve()

    def enqueue(self, tag, event, delay):
        self.queue[self.today + timedelta(days=delay)].append((tag, event))

    def external(self, a, tag):
        k, z = a.key, a.value
        if k.isdigit():
            self.run(a, k)
        elif k == "add_corps_commander_role":
            assert a.scalar("character") == "YUG_yu_mladic" and self.officer == tag
            self.posted = True
        elif k == "YUG_yu_mladic":
            assert self.posted and tag == self.officer
            if a.scalar("set_nationality"):
                self.officer = a.scalar("set_nationality")
            else:
                assert a.scalar("set_character_flag") == "yu_reserved_officer"
        elif k == "transfer_state_to":
            self.map[int(tag)] = z
            self.active.add(z)
        elif k == "change_tag_from":
            assert z in self.players and tag not in self.players, (z, tag)
            self.players.remove(z)
            self.players.add(tag)
        elif k == "puppet":
            self.subject[z] = tag
        elif k == "declare_war_on":
            self.wars.add(frozenset([tag, a.scalar("target")]))
        elif k == "white_peace":
            self.wars.discard(frozenset([tag, z]))
        elif k == "annex_country":
            src = a.scalar("target")
            self.active.remove(src)
            self.players.discard(src)
            self.map = {i: tag if t == src else t for i, t in self.map.items()}
            self.subject.pop(src, None)
            self.subject = {dependent: master for dependent, master in self.subject.items() if master != src}
        elif k in (
            "retire_character",
            "load_focus_tree",
            "inherit_technology",
            "set_capital",
            "set_cosmetic_tag",
            "load_oob",
            "add_core_of",
            "add_dynamic_modifier",
            "remove_dynamic_modifier",
            "remove_ideas",
            "add_ideas",
            "add_timed_idea",
            "add_tech_bonus",
        ):
            pass
        else:
            super().external(a, tag)

    def resolve(self):
        while self.queue[self.today]:
            tag, event = self.queue[self.today].pop(0)
            if tag not in self.active:
                continue
            weights = {}
            for i, option in enumerate(CHOICES[event]):
                condition = option.get("trigger")
                if condition and not self.test(condition, tag):
                    continue
                chance = option.get("ai_chance")
                w = float(chance.scalar("factor"))
                for mod in chance.getall("modifier"):
                    if self.test(mod, tag):
                        w *= float(mod.scalar("factor"))
                weights[i] = w
            assert weights and max(weights.values()) > 0, (tag, event, self.today, weights)
            idx = self.overrides.get((tag, event), max(weights.items(), key=itemgetter(1))[0])
            assert idx in weights, (tag, event, idx, weights)
            self.ledger.append((self.today, tag, event, idx))
            self.run(CHOICES[event][idx], tag)
        self.queue.pop(self.today)

    def through(self, iso):
        end = parse_day(iso)
        while self.today <= end:
            for key, end_date in list(self.expire.items()):
                if self.today == end_date:
                    tag, flag = key
                    self.flags[tag].discard(flag)
                    del self.expire[key]
            for tag, body in DAILY.items():
                if tag in self.active:
                    self.run(body, tag)
                    self.resolve()
            if self.today.day == 1 and "YUG" in self.active:
                self.run(HOOKS.get("on_monthly_YUG").get("effect"), "YUG")
            self.today += timedelta(days=1)
        return self


class Calendar(unittest.TestCase):
    def test_negotiation_fronts_are_historical_and_ai_only(self):
        rule = parsed("common/ai_strategy/YU_bosnia.txt").get("yu_bosnian_negotiations")
        self.assertEqual(rule.scalar("abort_when_not_enabled"), "yes")
        orders = rule.get("ai_strategy")
        self.assertEqual(orders.scalar("type"), "front_control")
        self.assertEqual(orders.scalar("execute_order"), "no")
        self.assertEqual(orders.scalar("manual_attack"), "no")
        self.assertEqual(
            {int(child.value) for child in orders.children if child.key == "state"},
            {104, 2114, 2115, 923, 1489},
        )
        x = Timeline()
        x.active.update(("BOS", "SRP", "HRB", "FBH", "WBH", "CRO", "SER", "MNT"))
        x.today = date(1993, 1, 1)

        def enabled():
            return all(x.test(n, "SRP") for n in rule.get("enable").children)

        self.assertFalse(enabled())
        x.flags["global"].add("yu_bos_war")
        self.assertTrue(enabled())
        for actor in x.active:
            x.players = {actor}
            self.assertFalse(enabled(), actor)
        x.players = {"USA"}
        self.assertTrue(enabled())
        x.flags["global"].add("yu_settled")
        self.assertFalse(enabled())
        x.flags["global"].remove("yu_settled")
        x.today = date(1996, 1, 1)
        self.assertFalse(enabled())

        class NonHistorical(Timeline):
            def test(self, node, tag):
                if node.key == "yu_historical":
                    return False
                return super().test(node, tag)

        x = NonHistorical()
        x.today = date(1994, 1, 1)
        x.active.update(("SRP", "BOS"))
        x.flags["global"].add("yu_bos_war")
        self.assertFalse(enabled())

    def test_historical(self):
        x = Timeline().through("1990.1.2")
        self.assertEqual(x.active, {"YUG", *STATES})
        self.assertEqual([k for k, v in x.map.items() if v == "YUG"], [107])
        x.through("1991.3.16")
        self.assertEqual((x.v["global.yu_yes"], x.v["global.yu_no"]), (4, 4))
        x.through("1992.5.15")
        self.assertIn("yu_fry", x.flags["global"])
        self.assertEqual(x.subject, {"SER": "YUG", "MNT": "YUG"})
        self.assertIn("yu_bos_war", x.flags["global"])
        self.assertEqual(x.officer, "SRP")
        x.through("1993.10.1")
        self.assertEqual(
            [x.map[i] for i in [104, 923, 1489, 2114, 2115, 1491]], ["BOS", "SRP", "HRB", "BOS", "WBH", "RSK"]
        )
        x.through("1996.1.1")
        self.assertIn("yu_dayton", x.flags["global"])
        self.assertFalse(x.wars)
        self.assertEqual(x.subject, {"SER": "YUG", "MNT": "YUG", "SRP": "BOS", "FBH": "BOS"})
        x.through("1999.3.6")
        self.assertIn("yu_vacancy", x.flags["SRP"])
        self.assertEqual(x.governments["MNT"], "Milo Đukanović")
        x.through("2001.1.26")
        self.assertEqual(x.governments["SRP"], "Mirko Šarović")
        self.assertEqual(x.governments["YUG"], "Vojislav Koštunica")
        self.assertIn("yu_djindjic_cabinet", x.flags["SER"])
        x.through("2008.12.31")
        self.assertIn("yu_common_defence", x.flags["global"])
        self.assertEqual(x.map[107], "SER")
        self.assertNotIn("YUG", x.active)
        for k in ["transition", "srebrenica", "retired", "custody", "kos_declared", "separated"]:
            self.assertIn("yu_" + k, x.flags["global"])
        self.assertEqual(len([row for row in x.ledger if row[2] == "yu.65"]), 1)

    def test_release_and_transfer_are_separate(self):
        # A saved closing union must retain its treasury and units until the offer.
        from copy import deepcopy

        x = Timeline()
        x.active = {"YUG", "SER", "MNT"}
        x.subject = {"SER": "YUG", "MNT": "YUG"}
        x.flags["global"].update({"yu_active", "yu_fry", "yu_district", "yu_state_union"})
        for t in ("SER", "MNT"):
            x.flags[t].add("yu_member")
        x.v["global.yu_members"] = 2
        x.today = parse_day("2006.6.3")
        x.through("2006.6.4")
        self.assertEqual(x.subject, {"SER": "YUG"})
        self.assertEqual(x.map[107], "YUG")
        self.assertIn("yu_ending", x.flags["YUG"])
        self.assertEqual(x.v["global.yu_members"], 1)
        self.assertEqual(x.queue[parse_day("2006.6.6")], [("YUG", "yu.65")])
        waiting = deepcopy(x)
        waiting.through("2006.6.5")
        self.assertEqual(waiting.map[107], "YUG")
        waiting.through("2006.6.9")
        self.assertEqual(waiting.map[107], "SER")
        self.assertFalse(waiting.subject)
        self.assertEqual(waiting.v["global.yu_members"], 0)
        self.assertNotIn("yu_member", waiting.flags["SER"])
        self.assertEqual(len([e for e in waiting.ledger if e[2] == "yu.65"]), 1)
        self.assertAlmostEqual(waiting.v["SER.currentMoney"] + waiting.v["MNT.currentMoney"], 100)

    def test_offices_and_rotation(self):
        x = Timeline(
            {("YUG", "yu.30"): 1, ("BOS", "yu.100"): 0, ("BOS", "yu.102"): 0, ("SER", "yu.210"): 1}
        ).through("1990.1.2")
        x.players.add("BOS")
        x.through("1990.7.13")
        for key in ("organize_0", "organize_1", "bargain"):
            x.decide("BOS", key)
        x.through("1990.10.10")
        x.decide("BOS", "bargain")
        x.through("1990.12.10")
        x.decide("BOS", "cabinet")
        self.assertIn("yu_bos_chair", x.flags["BOS"])
        x.through("1991.1.10")
        x.decide("BOS", "bargain")
        x.decide("BOS", "federal_bid")
        self.assertNotIn("yu_bos_chair", x.flags["BOS"])
        self.assertIn("yu_kar_seat", x.flags["global"])
        x.through("1991.3.16")
        self.assertEqual(x.v["global.yu_yes"], 5)
        x.through("1996.5.16")
        self.assertEqual(x.governments["YUG"], "Radovan Karadžić")
        self.assertEqual(x.v["global.yu_chair"], 4)
        x.through("1997.5.16")
        self.assertNotIn("yu_kar_chair", x.flags["global"])
        self.assertIn("yu_kar_seat", x.flags["global"])

    def test_no_assumed_consent(self):
        options = {(t, "yu.31"): 1 for t in STATES}
        options["YUG", "yu.30"] = 2
        x = Timeline(options).through("1991.6.15")
        self.assertIn("yu_exit_plan", x.flags["global"])
        self.assertNotIn("yu_ratified", x.flags["global"])
        self.assertNotIn("yu_loose", x.flags["global"])

    def test_entity_objection(self):
        x = Timeline({("FBH", "yu.319"): 1}).through("1998.11.10")
        x.decide("SRP", "resolve_cabinet")
        x.through("2006.1.1")
        self.assertNotIn("yu_vacancy", x.flags["SRP"])
        self.assertNotIn("yu_common_defence", x.flags["global"])
        self.assertIn("yu_separate_commands", x.flags["global"])
        self.assertTrue({"yu_defence_consent", "yu_entity_forces"} <= x.flags["SRP"])

    def test_lobbying_script(self):
        x = Timeline().through("1991.3.2")
        gui = parsed("common/scripted_guis/YU_presidency.txt").get("scripted_gui").get("yu_chamber_gui")
        support = gui.get("effects").get("appeal_BOS0_click")
        x.power = 14
        x.run(support, "BOS")
        self.assertEqual(x.v["global.yu_BOS_pressure"], 0)
        x.power = 30
        x.run(support, "BOS")
        x.run(support, "BOS")
        self.assertEqual(x.v["global.yu_BOS_pressure"], 4)
        x.through("1991.3.16")
        self.assertEqual(x.v["global.yu_yes"], 5)
        x.run(support, "BOS")
        self.assertEqual(x.v["global.yu_BOS_pressure"], 4)
        self.assertNotIn("yu_deadlock", x.flags["global"])

    def test_occupied_successors(self):
        # Exercise the offer and final transfer. A full roster has only the explanation.
        for y, destinations in [
            (65, ["YUG", "SER", "MNT"]),
            (125, ["HRB", "FBH", "BOS"]),
            (126, ["WBH", "BOS", "FBH"]),
            (204, ["RSK", "CRO"]),
        ]:
            src, *targets = destinations
            for free in [None, *targets]:
                with self.subTest(event=y, free=free):
                    x = Timeline()
                    x.active = set(destinations)
                    x.players = x.active - {free}
                    x.map = {107: src}
                    x.v[src + ".currentMoney"] = 8
                    x.v[targets[0] + ".currentMoney"] = 2
                    options = CHOICES[f"yu.{y}"]
                    enabled = [
                        index for index, entry in enumerate(options) if x.test(entry.get("trigger"), src)
                    ]
                    if free is None:
                        self.assertEqual(enabled, [len(options) - 1])
                    else:
                        self.assertTrue(enabled)
                        self.assertNotEqual(enabled[0], len(options) - 1)
                    x.choose(src, y, enabled[0])
                    self.assertEqual(x.players, set(targets))
                    self.assertEqual(x.map[107], targets[0])
                    x.run("merge_" + src, targets[0])
                    self.assertEqual(x.v[targets[0] + ".currentMoney"], 10)
                    self.assertEqual(x.v[src + ".currentMoney"], 0)

    def test_early_settlement(self):
        x = Timeline({("SRP", "yu.118"): 1}).through("1996.1.5")
        self.assertTrue({"yu_settled", "yu_provincial"} <= x.flags["global"])
        self.assertTrue({"yu_dayton", "yu_srebrenica", "yu_indictment"}.isdisjoint(x.flags["global"]))
        self.assertEqual(x.subject["HRB"], "BOS")

    def test_wartime_government_annexed(self):
        # The front-holding orders are for AI-only historical games. In any other game
        # a wartime government can lose its last state before a settlement is signed.
        for lost, victor in [("BOS", "SRP"), ("SRP", "BOS")]:
            with self.subTest(lost=lost):
                x = Timeline().through("1993.3.1")
                self.assertTrue({"yu_bos_war", "yu_croat_war"} <= x.flags["global"])
                order, errors = parse(f"annex_country = {{ target = {lost} transfer_troops = no }}")
                self.assertFalse(errors)
                x.run(order, victor)
                x.wars = {war for war in x.wars if lost not in war}
                annexed = x.today
                x.through("1993.3.3")
                self.assertIn("yu_settled", x.flags["global"])
                self.assertTrue({"yu_bos_war", "yu_croat_war"}.isdisjoint(x.flags["global"]))
                x.through("1998.1.1")
                self.assertNotIn(lost, x.active)
                self.assertTrue(
                    {"yu_dayton", "yu_dayton_offer", "yu_srebrenica", "yu_indictment", "yu_provincial"}.isdisjoint(
                        x.flags["global"]
                    )
                )
                self.assertFalse([row for row in x.ledger if row[0] >= annexed and row[1] == lost])

    def test_settlement_ends_a_federal_war(self):
        # The campaign never sends the federal side to war with Bosnia, but a player can.
        x = Timeline().through("1993.3.1")
        self.assertTrue({"YUG", "SER", "BOS"} <= x.active)
        for a, b in [("YUG", "BOS"), ("SER", "BOS"), ("MNT", "BOS"), ("YUG", "HRB"), ("YUG", "FBH")]:
            if {a, b} <= x.active:
                x.wars.add(frozenset([a, b]))
        order, errors = parse("yu_peace = yes")
        self.assertFalse(errors)
        x.run(order, "BOS")
        self.assertFalse(x.wars)
        self.assertIn("yu_settled", x.flags["global"])

    def test_treaties(self):
        for option, flag in enumerate(["reform", "loose", "socialist"], 1):
            with self.subTest(flag=flag):
                x = Timeline({("YUG", "yu.30"): option, ("SER", "yu.210"): 1}).through("2008.12.31")
                self.assertTrue({"yu_" + flag, "yu_ratified", "yu_chamber"} <= x.flags["global"])
                self.assertEqual(x.subject, dict.fromkeys(STATES, "YUG"))
                self.assertTrue(
                    {
                        "yu_bos_war",
                        "yu_cro_war",
                        "yu_fry",
                        "yu_dayton",
                        "yu_custody",
                        "yu_kos_war",
                    }.isdisjoint(x.flags["global"])
                )

    def test_negotiated(self):
        x = Timeline(
            {("SLV", "yu.50"): 0, ("CRO", "yu.200"): 1, ("BOS", "yu.107"): 1, ("SER", "yu.211"): 1}
        ).through("2008.12.31")
        self.assertNotIn("RSK", x.active)
        self.assertNotIn("SRP", x.active)
        self.assertEqual(x.map[1065], "SER")
        self.assertTrue(
            {
                "yu_ten_days",
                "yu_bos_war",
                "yu_srebrenica",
                "yu_indictment",
                "yu_custody",
                "yu_dayton",
                "yu_kos_declared",
            }.isdisjoint(x.flags["global"])
        )
        self.assertIn("yu_united", x.flags["global"])


if __name__ == "__main__":
    unittest.main()
