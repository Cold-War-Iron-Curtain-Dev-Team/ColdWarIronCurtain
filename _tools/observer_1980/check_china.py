"""CWIC China campaign checks. Run with python -B _tools/observer_1980/check_china.py.

The small interpreter below executes only the indicated scripted effects. This
is a simulation, not a replacement for native or two-player testing.
"""
from pathlib import Path
from collections import defaultdict
import math
import os
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "Cold War Iron Curtain"
sys.path.insert(0, str(ROOT / "_tools" / "bug_crawl"))
from xref_check import parse, read_text


def load(path):
    result, errors = parse(read_text(MOD / path))
    assert not errors, (path, errors)
    return result


effects = load("common/scripted_effects/CWIC_China.txt")
conditions = load("common/scripted_triggers/CWIC_China.txt")
events = load("events/CWIC_China.txt")
old = load("events/PRC_post_mao.txt")
tree = load("common/national_focus/PRC_80s.txt").get("focus_tree")
districts = {int(n.key.split("_")[-1]) for n in effects.get("cn_roll").iter() if (n.key or "").startswith("cn_district_")}
external = {int(n.key.split("_")[-1]) for n in effects.get("cn_external").iter() if (n.key or "").startswith("cn_external_seat_")}


def date(s):
    return tuple(map(int, s.split(".")))


class China:
    def __init__(self, year=1980):
        self.today = (year, 1, 1)
        self.flags = set()
        self.v = defaultdict(float)
        self.owned = set(districts)
        self.held = self.owned.copy()
        self.finished = set()
        self.countries = {"PRC", "CHI", "SOV"}
        self.economy = True
        self.stability = 0.6
        self.calls = []
        self.run("cn_setup")

    def value(self, raw):
        if re.match(r"^\d+\.cwic_state_output", raw):
            return 2
        if re.fullmatch(r"-?[0-9.]+", raw):
            return float(raw)
        return self.v[raw.split("?")[0]]

    def test(self, node):
        key, value = node.key, node.value
        if key in ("AND", "limit", "trigger"):
            return all(self.test(c) for c in node.children)
        if key == "OR":
            return any(self.test(c) for c in node.children)
        if key == "NOT":
            return not any(self.test(c) for c in node.children)
        if key == "check_variable":
            arg = node.children[0]
            x, y = self.value(arg.key), self.value(arg.value)
            return {"=": x == y, ">": x > y, "<": x < y}[arg.op]
        if key in ("has_country_flag", "has_global_flag"):
            return value in self.flags
        if key == "has_variable":
            return value in self.v
        if key == "has_completed_focus":
            return value in self.finished
        if key == "owns_state":
            return int(value) in self.owned
        if key == "controls_state":
            return int(value) in self.held
        if key == "country_exists":
            return value in self.countries
        if key == "cwic_economy_enabled":
            return self.economy == (value == "yes")
        if key == "date":
            return self.today < date(value) if node.op == "<" else self.today > date(value)
        if key == "has_stability":
            return self.stability < float(value) if node.op == "<" else self.stability > float(value)
        if key in ("has_civil_war", "has_capitulated"):
            return value == "no"
        if key in ("CHI", "HOK", "MCA"):
            return False
        if key == "has_government":
            return self.government == value
        if key == "tag":
            return value == "PRC"
        if key == "always":
            return value == "yes"
        if key.startswith("cn_"):
            return self.meets(key) == (value == "yes")
        raise AssertionError((key, value))

    def meets(self, key):
        return all(self.test(n) for n in conditions.get(key).children)

    def run(self, key, params=None):
        block = effects.get(key)
        assert block, key
        assert not params, key
        self.apply(block)

    def apply(self, block):
        taken = False
        for n in block.children:
            k, val = n.key, n.value
            if k == "limit" or (block.key == "option" and k in ("name", "ai_chance")):
                continue
            if k in ("if", "else_if", "else"):
                if k == "if":
                    taken = False
                if not taken and (k == "else" or self.test(n.get("limit"))):
                    self.apply(n)
                    taken = True
            elif k in ("add_to_variable", "set_variable", "divide_variable", "multiply_variable", "subtract_from_variable"):
                arg = n.children[0]
                x, y = self.v[arg.key], self.value(arg.value)
                if k == "divide_variable":
                    self.v[arg.key] = x / y
                else:
                    self.v[arg.key] = {"add_to_variable": x+y, "set_variable": y, "multiply_variable": x*y, "subtract_from_variable": x-y}[k]
            elif k == "round_variable":
                self.v[val] = math.floor(self.v[val]+0.5)
            elif k == "clamp_variable":
                var = n.scalar("var")
                self.v[var] = max(float(n.scalar("min")), min(float(n.scalar("max")), self.v[var]))
            elif k == "set_country_flag":
                self.flags.add(val or n.scalar("flag"))
            elif k == "clr_country_flag":
                self.flags.discard(val)
            elif k == "clear_variable":
                self.v.pop(val, None)
            elif k == "set_politics":
                self.government = n.scalar("ruling_party")
            elif k == "add_stability":
                self.stability += float(val)
            elif k == "add_political_power":
                self.v["pp"] += float(val)
            elif k == "country_event":
                self.calls.append(val or n.scalar("id"))
            elif k in ("custom_effect_tooltip", "news_event"):
                continue
            elif k.startswith("cn_"):
                self.run(k, {p.key: p.value for p in n.children or []})
            else:
                raise AssertionError(k)


class Campaign(unittest.TestCase):
    def test_registration(self):
        files = list((MOD / "common").glob("*/CWIC_China.txt"))
        files += [MOD / "common/decisions/categories/CWIC_China.txt", MOD / "events/CWIC_China.txt"]
        self.assertGreaterEqual(len(files), 7)
        for file in files:
            for node in load(file.relative_to(MOD)).iter():
                if node.key in ("set_country_flag", "set_global_flag") and node.children:
                    self.assertEqual(node.scalar("value"), "1")
                if (node.key or "").startswith("cn_") and node.parent.key is not None and node.children and effects.get(node.key):
                    self.assertFalse(node.children, (node.key, file))
        keys = re.findall(r'(?m)^\s*([^ :]+):0 "', read_text(MOD / "localisation/english/CWIC_China_l_english.yml"))
        self.assertEqual(len(keys), len(set(keys)))
        ids = [e.scalar("id") for e in events.getall("country_event")]
        self.assertEqual(len(set(ids)), len(ids))
        uses = set()
        for p in files:
            for node in load(p.relative_to(MOD)).iter():
                if node.key == "country_event" and node.value:
                    uses.add(node.value)
                if node.key == "id" and node.parent.key == "country_event":
                    uses.add(node.value)
                if node.key in ("title", "desc", "name", "localization_key") and (node.value or "").startswith(("china90.", "cn_")):
                    self.assertIn(node.value, keys)
        self.assertFalse({i for i in uses if i.startswith("china90.")} - set(ids))
        for directory in ["decisions", "decisions/categories"]:
            doc = load("common/" + directory + "/CWIC_China.txt")
            entries = doc.children if "/" in directory else [n for cat in doc.children for n in cat.children]
            for entry in entries:
                self.assertIn(entry.key, keys)
                self.assertIn(entry.key + "_desc", keys)

    def test_power_token(self):
        tokens = [line.split("#", 1)[0].strip()
                  for path in (MOD / "common/synchronized_dynamic_tokens").glob("*.txt")
                  for line in read_text(path).splitlines()]
        self.assertEqual(tokens.count("commercial_nuclear_reactor"), 1)

    def test_contract_support(self):
        contracts = next(n for n in effects.get("cn_calendar_PRC").children
                         if n.scalar("set_country_flag") == "cn_contracts")
        for start, expected in [(50, (60, 55)), (93, (100, 98)), (100, (100, 100))]:
            with self.subTest(start=start):
                c = China()
                c.v["cn_support_Anhui"] = c.v["cn_support_Sichuan"] = start
                c.finished.add("PRC_80s_Let_Anhui_Go_First")
                c.today = (1980, 1, 31)
                self.assertFalse(c.test(contracts.get("limit")))
                c.today = (1980, 2, 1)
                self.assertTrue(c.test(contracts.get("limit")))
                c.apply(contracts)
                self.assertEqual((c.v["cn_support_Anhui"], c.v["cn_support_Sichuan"]), expected)
                self.assertFalse(c.test(contracts.get("limit")))

    def test_provincial_support_bounds(self):
        c = China()
        c.v["cn_support_Anhui"] = 110  # A save from before the contracts cap.
        c.v["cn_support_Sichuan"] = -1
        c.run("cn_roll")
        self.assertEqual((c.v["cn_support_Anhui"], c.v["cn_support_Sichuan"]), (100, 0))
        c.economy = False
        c.v["cn_index"] = 12  # Anhui
        for offer in (1, 2, 3):
            c.v["cn_support_Anhui"] = 99
            c.v["cn_offer"] = offer
            c.run("cn_accept_offer")
            self.assertEqual(c.v["cn_support_Anhui"], 100)

    def test_reform_support(self):
        event = next(e for e in events.getall("country_event") if e.scalar("id") == "china90.3")
        option = next(o for o in event.getall("option") if o.scalar("name") == "china90.3.option_a")
        c = China()
        c.v["cn_support_Anhui"] = c.v["cn_support_Guangdong"] = 99
        c.apply(option)
        self.assertEqual((c.v["cn_support_Anhui"], c.v["cn_support_Guangdong"]), (100, 100))

    def test_map(self):
        self.assertFalse(districts & external)
        self.assertEqual(external, {593, 524, 1547, 1648, 2032, 1006, 326, 729})
        provinces = [n.key[12:] for n in effects.get("cn_roll").iter() if (n.key or "").startswith("cn_province_")]
        self.assertEqual(len(set(provinces)), 31)
        self.assertEqual(len(provinces), 31)
        for year, gd, sc in [(1980, 6, 10), (1992, 3, 10), (1998, 3, 9)]:
            china = China(year)
            china.run("cn_roll")
            self.assertEqual(china.v["cn_total"], len(districts) + len(external))
            self.assertEqual(china.v["cn_eligible"], len(districts))
            for name, size in {"Jiangsu": 3, "Shanghai": 1, "Anhui": 2, "Guangdong": gd, "Sichuan": sc}.items():
                self.assertEqual(china.v["cn_size_"+name], size)
            self.assertEqual(china.v["cn_remitted"], len(districts))

    def test_legacy(self):
        c = China()
        c.v["PRC_party_discipline"] = 31
        c.v["PRC_party_unity"] = 29
        c.flags.add("cn_trial_Guangdong")
        c.flags.discard("cn_ready")
        c.run("cn_setup")
        c.run("cn_setup")
        self.assertEqual((c.v["PRC_party_discipline"], c.v["PRC_party_unity"]), (31, 29))
        self.assertIn("cn_trial_Guangdong", c.flags)
        self.assertNotIn("prc_un_recognized", c.flags)
        self.assertNotIn("cn_plenum", c.flags)

    def test_hu(self):
        for support, cost in [(0, 60), (8, 15)]:
            c = China(1987)
            c.v["cn_allies"] = support
            c.run("cn_keep_hu")
            self.assertIn("cn_hu_kept", c.flags)
            self.assertEqual(c.v["pp"], -cost)
        chain = {e.scalar("id"): e for e in old.getall("country_event")}
        self.assertIn("cn_offices", {n.key for n in chain["PRC_post_mao.20"].iter()})
        self.assertNotIn("start_civil_war", {n.key for n in chain["PRC_post_mao.28"].iter()})
        for n in ("Deng_Gives_Up_the_Gun", "Pudong", "A_Stock_Exchange_in_a_Ballroom"):
            focus = next(f for f in tree.getall("focus") if f.scalar("id") == "PRC_80s_"+n)
            self.assertFalse(focus.getall("prerequisite"))
            self.assertIn("PRC_quiet_spring", {x.value for x in focus.get("available").iter()})

    def test_emergency(self):
        c = China(1989)
        c.run("cn_rival")
        self.assertFalse(c.meets("cn_fracture"))
        c.run("cn_rival")
        self.assertTrue(c.meets("cn_fracture"))
        c.v["cn_loyalty"] += 3
        self.assertFalse(c.meets("cn_fracture"))

    def test_ballot(self):
        c = China(1992)
        c.today = (1992, 10, 12)
        self.assertFalse(c.meets("cn_exceptional"))
        c.flags.update(("PRC_quiet_spring", "cn_tour"))
        c.v["cn_allies"] = 8
        self.assertTrue(c.meets("cn_exceptional"))
        c.v["cn_system"] = 2
        c.held.remove(606)
        c.owned.remove(613)
        c.stability = 0.19
        c.run("cn_ballot")
        self.assertNotIn("cn_term", c.flags)
        c.stability = 0.5
        c.run("cn_ballot")
        self.assertEqual(c.v["cn_filled"], len(districts)-2)
        self.assertEqual(c.v["cn_out_Anhui"], 2)
        self.assertEqual(c.v["cn_out_Shanghai"], 0)
        self.assertEqual(c.calls[-1], "china90.15")
        before = c.v["cn_choice_1785"]
        c.held.add(606)
        c.v["cn_support_Anhui"] = 0
        c.run("cn_roll")
        c.run("cn_supplementary")
        self.assertEqual(c.v["cn_choice_1785"], before)
        self.assertEqual(c.v["cn_choice_606"], 2)
        self.assertEqual(c.v["cn_filled"], len(districts)-1)
        self.assertEqual(c.v["cn_ballots"], 1)
        self.assertFalse(c.meets("cn_live_poll"))
        term = next(n for n in effects.get("cn_ballot").iter() if n.key == "set_country_flag" and n.scalar("flag") == "cn_term")
        self.assertEqual(int(term.scalar("days")), 5 * 365)
        self.assertEqual(term.scalar("value"), "1")
        c.today = (1997, 10, 12)
        c.flags.remove("cn_term")
        c.v["cn_system"] = 4
        self.assertTrue(c.meets("cn_live_poll"))
        c.run("cn_ballot")
        self.assertEqual(c.calls[-1], "china90.14")
        self.assertEqual(c.v["cn_ballots"], 2)

    def test_majorities(self):
        c = China()
        for seats in range(1, 201):
            c.v["cn_filled"] = seats
            c.run("cn_confidence")
            self.assertEqual(c.v["cn_majority"], seats//2+1)

    def test_crisis(self):
        for enabled in (True, False):
            c = China(1997)
            c.economy = enabled
            c.v.update(CWIC_fx_reserves=10, Credit_Rating=4)
            c.flags.add("cn_layoffs")
            c.run("cn_crisis")
            before = c.v.copy()
            c.run("cn_crisis")
            self.assertEqual(c.v, before)
            self.assertEqual(c.v["CWIC_fx_reserves"], 10-int(enabled))
            self.assertEqual(c.v["Credit_Rating"], 4-int(enabled))
            self.assertIn("cn_hit_Liaoning", c.flags)
            self.assertLess(c.v["cn_support_Guangdong"], c.v["cn_support_Anhui"])
            self.assertEqual(c.calls.count("china90.22"), 1)

    def test_optional_links(self):
        c = China(1992)
        c.countries.add("RUS")
        self.assertFalse(c.meets("cn_soviet_end"))
        c.flags.add("Soviet_Dissolution")
        self.assertTrue(c.meets("cn_soviet_end"))
        c.flags = {"cwic92_local_trials"}
        c.apply(next(n for n in effects.get("cn_calendar_PRC").children if n.scalar("set_country_flag") == "cn_legacy"))
        self.assertIn("cn_open", c.flags)
        self.assertTrue(c.v["cn_reformers"] > 3)




    def test_policy_ownership(self):
        choices = ["cwic92_ministry", "cwic92_local_trials"]
        if os.environ.get("CWIC_PHASE1"):
            source = Path(os.environ["CWIC_PHASE1"]) / "Cold War Iron Curtain"
            document, errors = parse(read_text(source / "events/CWIC_World_Order.txt"))
            self.assertFalse(errors)
            event = next(e for e in document.getall("country_event") if e.scalar("id") == "cwic92.2")
            choices = sorted(o.scalar("set_country_flag") for o in event.getall("option"))
            self.assertEqual(choices, ["cwic92_local_trials", "cwic92_ministry"])
        for choice in [None, *choices]:
            c = China(1992)
            c.today = (1992, 9, 5)
            if choice:
                c.flags.update((choice, "cwic92_briefed"))
            for _ in range(2):
                for item in effects.get("cn_calendar_PRC").children:
                    if item.scalar("set_country_flag") in {"cn_investment", "cn_legacy"} and c.test(item.get("limit")):
                        c.apply(item)
            if choice:
                self.assertEqual(c.calls, [])
                self.assertEqual("cn_open" in c.flags, choice == "cwic92_local_trials")
                self.assertEqual(c.v["cn_elders"]+c.v["cn_reformers"], 10)
            else:
                self.assertEqual(c.calls, ["china90.8"])

    def test_provincial_agreement(self):
        c = China(1995)
        c.economy = False
        c.run("cn_roll")
        c.v["cn_offer"] = 1
        c.run("cn_terms_Anhui")
        c.run("cn_terms_Anhui")
        self.assertEqual(c.v["pp"], -30)
        c.run("cn_annual")
        c.run("cn_annual")
        self.assertEqual(c.v["cn_evidence"], 1)
        c.v["cn_offer"] = 3
        c.run("cn_terms_Anhui")
        c.run("cn_terms_Anhui")
        self.assertEqual(c.v["cn_fund"], 1)
        self.assertEqual(c.v["cn_remitted"], 0)



    def test_chronology(self):
        spans = {
            "PRC": {"rural": "1982.3.1", "prices": "1988.8.1", "lesson": "1992.1.18",
                    "congress": "1992.10.12", "tax": "1994.1.1", "visit": "1995.6.9",
                    "restructure": "1996.8.1", "asia": "1997.7.2", "premier": "1998.3.17",
                    "talks_HOK": "1982.9.22", "proposal_HOK": "1984.12.19",
                    "talks_MCA": "1986.6.30", "proposal_MCA": "1987.4.13"},
            "CHI": {"park": "1980.12.15", "organize": "1986.9.28", "foundry": "1987.2.21",
                    "martial": "1987.7.15", "succession": "1988.1.13", "lily": "1990.3.16",
                    "revision": "1991.5.1", "ticket": "1995.10.1", "voted": "1996.3.23",
                    "asia": "1997.7.2", "tech": "1998.6.1"},
        }
        for country, schedule in spans.items():
            rows = effects.get("cn_calendar_" + country).children
            for key, when in schedule.items():
                with self.subTest(country=country, key=key):
                    flag = "cn_" + key
                    chain, = [n for n in rows if n.scalar("set_country_flag") == flag]
                    exclusions = chain.get("limit").getall("NOT")
                    self.assertIn(when, [n.scalar("date") for n in exclusions])
                    self.assertIn(flag, [n.scalar("has_country_flag") for n in exclusions])

    def test_regional_offices(self):
        c = China()
        for ideology in load("common/ideologies/00_ideologies.txt").get("ideologies").children:
            c.government = ideology.key
            c.run("cn_before_autonomy")
            c.government = "socialist"
            c.run("cn_restore_government")
            self.assertEqual(c.government, ideology.key)
            self.assertNotIn("cn_local_government", c.v)
        for key in ("cn_implement", "cn_handover_HOK", "cn_handover_MCA"):
            steps = [n.key for n in effects.get(key).iter()]
            self.assertLess(steps.index("cn_before_autonomy"), steps.index("cn_restore_government"))

    def test_deng_survival(self):
        c = China(1980)
        self.assertTrue(c.meets("cn_deng_alive"))
        c.flags.add("Deng_Purged")
        self.assertFalse(c.meets("cn_deng_alive"))
        c.flags.clear()
        c.today = (1997, 2, 19)
        self.assertFalse(c.meets("cn_deng_alive"))
        for event, option in [(184, 1), (192, 0), (199, 0)]:
            e = next(n for n in old.getall("country_event") if n.scalar("id") == f"PRC_post_mao.{event}")
            self.assertFalse(c.test(e.getall("option")[option].get("trigger")))

    def test_1990s_terms(self):
        for system in range(1, 5):
            for first in [1992, 1994, 1996]:
                c = China(first)
                c.v["cn_system"] = system
                c.v["cn_structure"] = 3
                c.flags.add("cn_convention")
                c.run("cn_powers")
                self.assertFalse(c.meets("cn_live_poll"))
                c.flags.remove("cn_preparations")
                for year in range(first, 2000):
                    c.today = (year, 11, 26)
                    if year == first+5:
                        c.flags.discard("cn_term")
                    if c.meets("cn_live_poll"):
                        c.run("cn_ballot")
                        c.run("cn_clear_campaign")
                        self.assertEqual(c.calls[-1], "china90.14" if system > 2 else "china90.15")
                    c.run("cn_annual")
                self.assertEqual(c.v["cn_ballots"], 2 if first <= 1994 else 1)


class Strait(China):
    """Test the actual dual approval triggers, including scope changes."""
    def __init__(self, model=3):
        super().__init__(1997)
        self.tag = "PRC"
        self.humans = set()
        self.countries.update({"ENG", "POR", "HOK", "MCA"})
        self.owners = {i: "PRC" for i in districts}
        self.owners.update({i: "CHI" for i in external})
        self.owners.update({326: "HOK", 729: "MCA"})
        self.controls = self.owners.copy()
        self.subjects = {"HOK": "ENG", "MCA": "POR"}
        self.flags.update({"cn_signed", "cn_trade", "cn_draft", "PRC_HK_joint_declaration", "PRC_MCA_joint_declaration"})
        self.v.update(cn_structure=4 if model == 3 else 2, cn_mandate=5,
                      cn_treaty=model, cn_revision=2, cn_signed_version=2)
        self.reg = {"PRC": self.v, "CHI": self.v.copy()}

    def value(self, raw):
        if raw.startswith("CHI."):
            return self.reg["CHI"][raw[4:]]
        return super().value(raw)

    def test(self, node):
        key, value = node.key, node.value
        if key in self.countries:
            prev = self.tag, self.v
            self.tag, self.v = key, self.reg.get(key, self.v)
            try:
                return all(self.test(n) for n in node.children)
            finally:
                self.tag, self.v = prev
        if key == "tag":
            return value == self.tag
        if key == "is_ai":
            return (self.tag in self.humans) == (value == "no")
        if key == "has_focus_tree":
            return value == "PRC_80s"
        if key == "is_subject":
            return (self.tag in self.subjects) == (value == "yes")
        if key == "is_subject_of":
            return self.subjects.get(self.tag) == value
        if key in {"owns_state", "controls_state"}:
            return (self.owners if key == "owns_state" else self.controls).get(int(value)) == self.tag
        if key in {"has_war", "has_war_with"}:
            return value == "no"
        if key == "any_owned_state":
            return any(self.controls.get(i) != self.tag for i, owner in self.owners.items() if owner == self.tag)
        return super().test(node)


class Ratification(unittest.TestCase):
    def test_both_signatures(self):
        for model in range(1, 5):
            s = Strait(model)
            self.assertTrue(s.meets("cn_signed_both"))
            for key in ("cn_treaty", "cn_revision", "cn_signed_version", "cn_mandate"):
                prev = s.reg["CHI"][key]
                s.reg["CHI"][key] = 0
                self.assertFalse(s.meets("cn_signed_both"), key)
                s.reg["CHI"][key] = prev
            s.v["cn_loyalty"] = 0
            self.assertFalse(s.meets("cn_signed_both"))
            s.flags.add("cn_elected")
            # An earlier parliamentary majority cannot authorize a party cabinet.
            s.v.update(cn_system=0, cn_votes=51, cn_majority=46)
            self.assertFalse(s.meets("cn_signed_both"))
            s.v.update(cn_system=2, cn_votes=45, cn_majority=46)
            self.assertFalse(s.meets("cn_signed_both"))
            s.v["cn_votes"] = 46
            self.assertTrue(s.meets("cn_signed_both"))
            s.controls[593] = "JAP"
            self.assertFalse(s.meets("cn_signed_both"))

    def test_roles(self):
        s = Strait(4)
        s.humans = {"CHI"}
        self.assertFalse(s.meets("cn_signed_both"))
        s.flags.add("cn_national_role")
        self.assertTrue(s.meets("cn_signed_both"))
        s.humans.add("PRC")
        self.assertFalse(s.meets("cn_signed_both"))
        s = Strait(3)
        s.humans = {"CHI"}
        self.assertTrue(s.meets("cn_signed_both"))
        s.flags.add("cn_national_role")
        self.assertTrue(s.meets("cn_signed_both"))
        s.humans.add("PRC")
        self.assertFalse(s.meets("cn_signed_both"))
        s.flags.remove("cn_national_role")
        self.assertTrue(s.meets("cn_signed_both"))
        s.controls[1547] = "JAP"
        self.assertFalse(s.meets("cn_signed_both"))

    def test_island_accounts(self):
        s = Strait(3)
        s.run("cn_roll")
        self.assertEqual(s.v["cn_island_output"], 0)
        mainland = s.v["cn_remitted"]
        s.subjects["CHI"] = "PRC"
        s.flags.update({"cn_unified", "cn_federated", "cn_census"})
        s.run("cn_roll")
        self.assertEqual(s.v["cn_island_output"], 12)
        self.assertAlmostEqual(s.v["cn_island_kept"], 8.4)
        self.assertAlmostEqual(s.v["cn_remitted"], mainland + 3.6)
        s.controls[1547] = "JAP"
        s.run("cn_roll")
        self.assertNotIn("cn_external_1547", s.flags)
        self.assertAlmostEqual(s.v["cn_island_kept"], 7)
        self.assertAlmostEqual(s.v["cn_remitted"], mainland + 3)
        for i in external - {326, 729}:
            s.controls[i] = s.owners[i] = "PRC"
        s.flags.remove("cn_federated")
        s.flags.add("cn_merged")
        for structure, rate in ((1, 0.65), (2, 0.5)):
            s.v["cn_structure"] = structure
            s.run("cn_roll")
            self.assertAlmostEqual(s.v["cn_island_paid"], 12 * rate)
        s.economy = False
        s.run("cn_roll")
        self.assertEqual(s.v["cn_island_kept"], 0)
        self.assertEqual(s.v["cn_remitted"], 0)
        self.assertIn("cn_external_1547", s.flags)

    def test_ports(self):
        for tag, capital, due, returned in (("HOK", 326, (1997, 7, 1), "hong_kong"), ("MCA", 729, (1999, 12, 20), "macau")):
            s = Strait()
            check = "cn_due_" + tag
            self.assertFalse(s.meets(check))
            s.today = due
            self.assertTrue(s.meets(check))
            s.flags.add("cn_delay_"+tag)
            self.assertFalse(s.meets(check))
            s.today = (due[0]+1, *due[1:])
            self.assertTrue(s.meets(check))
            s.flags.add("cn_decline_"+tag)
            self.assertFalse(s.meets(check))
            s.flags.remove("cn_decline_"+tag)
            s.controls[capital] = "JAP"
            self.assertFalse(s.meets(check))
            s.controls[capital] = tag
            s.flags.add("PRC_"+returned+"_returned")
            self.assertFalse(s.meets(check))

    def test_alternate_governments(self):
        original = read_text(MOD / "common/scripted_effects/IC_scripted_effects.txt")
        self.assertNotIn("news_event = flavorchi.3", original)
        self.assertIn("[CHI.GetLeader]", read_text(MOD / "localisation/english/CWIC_Taiwan_flavor_l_english.yml"))
        ballot = next(e for e in events.getall("country_event") if e.scalar("id") == "china90.48")
        self.assertEqual(ballot.get("after").get("news_event").scalar("id"), "flavorchi.3")
        self.assertEqual(len(ballot.getall("option")), 4)
        for entry in ("cn_calendar_CHI", "cn_calendar_PRC"):
            self.assertNotIn("create_country_leader", {n.key for n in effects.get(entry).iter()})
        self.assertNotIn("annex_country", {n.key for n in effects.get("cn_reject").iter()})
        self.assertFalse(any(n.value == "cn_trade" for n in effects.get("cn_reset").iter()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
