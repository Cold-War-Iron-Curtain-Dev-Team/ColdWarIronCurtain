"""Run the shipped embargo scripts over a few countries and check what the trade code reads."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stock_market"))
from content_harness import COMMON, get, parse

MOD = COMMON.parent
TAGS = ("JAP", "USA", "RYU", "CHI", "PRC", "SOV", "KOR", "KPA", "INO", "CZE", "HUN", "POL", "BUL", "ROM", "FRA", "WPA", "YUG")


def read(path):
    return parse(re.sub(r"#[^\n]*", "", (MOD / path).read_text(encoding="utf-8-sig")))


def find(block, key):
    """Every block or value of `key`, at any depth."""
    for name, _, arg in block:
        if name == key:
            yield arg
        if isinstance(arg, list):
            yield from find(arg, key)


class World:
    """Just enough of the game for embargoes: a stack of scopes, one array per name and country, native embargoes."""

    def __init__(self):
        self.effects = {}
        for name in ("IC_Trade_Scripted_Effects", "JAP_scripted_effects", "CWIC_Embargo_Effects"):
            self.effects.update((k, v) for k, _, v in read(f"common/scripted_effects/{name}.txt"))
        self.route = next(v for k, _, v in read("common/scripted_triggers/IC_Economic_System_Triggers.txt")
                          if k == "cwic_trade_route_allowed")
        self.arrays, self.temp, self.targets = {}, {}, {}
        self.flags, self.native = set(), set()

    def scope(self, name, stack):
        if name == "THIS":
            return stack[-1]
        if name == "PREV":
            return stack[-2]
        return self.targets[name[13:]] if name.startswith("event_target:") else name if name in TAGS else None

    def value(self, name, stack):
        return self.scope(name[:-3], stack) if name.endswith(".id") else self.temp[name]

    def array(self, name, stack):
        owner, _, name = name.rpartition(".")
        return self.arrays.setdefault((self.scope(owner or "THIS", stack), name), [])

    def check(self, block, stack):
        return all(self.condition(key, arg, stack) for key, _, arg in block)

    def condition(self, key, arg, stack):
        if key == "NOT":
            return not any(self.condition(k, a, stack) for k, _, a in arg)
        if key == "OR":
            return any(self.condition(k, a, stack) for k, _, a in arg)
        if key in ("tag", "original_tag"):
            return stack[-1] == self.scope(arg, stack)
        if key == "is_in_array":
            return self.value(get(arg, "value"), stack) in self.array(get(arg, "array"), stack)
        if key == "is_embargoing":
            return (stack[-1], self.scope(arg, stack)) in self.native
        if key == "has_global_flag":
            return arg in self.flags
        if self.scope(key, stack):
            return self.check(arg, stack + [self.scope(key, stack)])
        return {"exists": True, "is_ai": True}[key] == (arg == "yes")

    def run(self, block, stack):
        taken = False
        for key, _, arg in block:
            if key == "limit":
                continue
            if key in ("if", "else_if", "else"):
                taken = taken and key != "if"
                if not taken and self.check(get(arg, "limit", []), stack):
                    taken = True
                    self.run(arg, stack)
            elif key in ("every_country", "every_other_country"):
                for tag in TAGS:
                    if (key == "every_country" or tag != stack[-1]) and self.check(get(arg, "limit", []), stack + [tag]):
                        self.run(arg, stack + [tag])
            elif key == "hidden_effect":
                self.run(arg, stack)
            elif key in ("add_to_array", "remove_from_array"):
                name, _, item = arg[0]
                array, item = self.array(name, stack), self.value(item, stack)
                if key == "add_to_array":
                    array.append(item)
                elif item in array:
                    array.remove(item)
            elif key == "set_temp_variable":
                self.temp[arg[0][0]] = self.value(arg[0][2], stack)
            elif key == "save_event_target_as":
                self.targets[arg] = stack[-1]
            elif key == "set_global_flag":
                self.flags.add(arg)
            elif key == "clr_global_flag":
                self.flags.discard(arg)
            elif key in ("send_embargo", "break_embargo"):
                assert "cwic_native_embargo_ok" in self.flags  # The game refuses it otherwise
                pair = stack[-1], self.scope(arg, stack)
                (self.native.add if key == "send_embargo" else self.native.discard)(pair)
            elif key in ("add_relation_modifier", "remove_relation_modifier"):
                pass
            elif key in self.effects:
                self.run(self.effects[key], stack)
            else:
                self.run(arg, stack + [self.scope(key, stack)])

    def call(self, name, tag):
        self.run(self.effects[name], [tag, tag])

    def sync(self):
        self.call("cwic_sync_trade_embargoes", "USA")

    def closed(self, a, b):
        """No trade either way, and the game's own embargoes and relation blocks agree with the list."""
        shut = not self.check(self.route_embargo(), [a, b])
        listed = b in self.arrays.get((a, "cwic_embargoes"), []) or a in self.arrays.get((b, "cwic_embargoes"), [])
        block = b in self.arrays.get((a, "cwic_emb_block"), []) and a in self.arrays.get((b, "cwic_emb_block"), [])
        native = (a, b) in self.native or (b, a) in self.native
        assert shut == listed == block == native, (a, b, shut, listed, block, native)
        return shut

    def route_embargo(self):
        return [row for row in self.route if row[0] == "NOT" and get(row[2], "is_in_array")]


class Embargoes(unittest.TestCase):
    def setUp(self):
        self.w = World()
        self.assertEqual(len(self.w.route_embargo()), 2)

    def partners(self, tag="JAP"):
        """Who `tag` can trade with."""
        return {other for other in TAGS if other != tag and not self.w.closed(tag, other)}

    def test_occupied_japan_stays_embargoed_after_the_monthly_sync(self):
        self.w.call("JAP_initialize_occupation_embargoes", "JAP")
        for _ in range(3):
            self.w.sync()
            self.assertEqual(self.partners(), {"USA", "RYU"})
        self.assertNotIn("cwic_emb_quiet", self.w.flags)

    def test_treaties_reopen_trade_one_by_one(self):
        w = self.w
        w.call("JAP_initialize_occupation_embargoes", "JAP")
        w.sync()
        shut = {"INO", "KOR", "KPA", "SOV", "CZE", "HUN", "POL", "BUL", "ROM"}
        for treaty, reopened in (
                ("JAP_Treaty_of_San_Francisco", set()), ("JAP_Japan_Soviet_Joint_Declaration", {"SOV"}),
                ("JAP_Establishment_of_Diplomatic_Relations_with_Eastern_Europe", {"CZE", "HUN", "POL", "BUL", "ROM"}),
                ("JAP_Peace_Treaty_of_Japan_Indoensia", {"INO"}), ("JAP_Treaty_of_Japan_Korea_Basic_Relations", {"KOR"})):
            w.call(treaty, "JAP")
            w.call("JAP_lift_settled_embargoes", "JAP")
            shut -= reopened
            with self.subTest(treaty=treaty):
                self.assertEqual(self.partners(), set(TAGS) - {"JAP"} - shut)
                w.sync()
                self.assertEqual(self.partners(), set(TAGS) - {"JAP"} - shut)

    def test_china_choice_embargoes_only_the_other_side(self):
        options = [arg for arg in find(read("events/JAP_Event.txt"), "option")
                   if {"CHI", "PRC"} <= {row[0] for block in [arg, *find(arg, "hidden_effect")] for row in block}]
        self.assertEqual(len(options), 3)
        for option, expected in zip(options, ({"CHI"}, {"PRC"}, set())):
            w = self.w = World()
            for block in [option, *find(option, "hidden_effect")]:
                w.run([row for row in block if row[0] != "hidden_effect" and "cwic_emb" in repr(row)], ["JAP", "JAP"])
            w.sync()
            self.assertEqual(self.partners() & {"CHI", "PRC"}, expected)

    def test_content_embargoes_survive_the_sync(self):
        for path, owner, target in (("events/Indonesia.txt", "INO", "WPA"), ("common/national_focus/SOV_WW3_1950s.txt", "SOV", "JAP")):
            calls = [arg for arg in find(read(path), target) if "cwic_embargo" in repr(arg)]
            self.assertEqual(len(calls), 1, path)
            for _ in range(2):  # A repeated call must not list the target twice
                self.w.run([(target, "=", calls[0])], [owner, owner])
            self.assertEqual(self.w.arrays[owner, "cwic_embargoes"], [target])
            self.w.sync()
            self.assertTrue(self.w.closed(owner, target))

    def test_startup_uses_the_current_trade_modifiers(self):
        event = next(arg for arg in find(read("events/IC_Influence_events.txt"), "country_event")
                     if isinstance(arg, list) and get(arg, "id") == "resource.1250")
        known = {k for path in (COMMON / "dynamic_modifiers").glob("*.txt")
                 for k in re.findall(r"^(cwic_\w+)\s*=", path.read_text(encoding="utf-8-sig"), re.M)}
        added = {get(arg, "modifier") for arg in find(event, "add_dynamic_modifier")}
        self.assertEqual(added, {"cwic_trade_delivery", "cwic_trade_closed"})
        self.assertLessEqual(added, known)


if __name__ == "__main__":
    unittest.main()
