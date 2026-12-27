"""Offline country fixture for the stock content scripts, using the game's fixed-point arithmetic.

The host countries, cash transfer, UI, era news and notifications are stand-ins. So is the economy's sum of
the cash held for trade bills (cwic_trade_held): it gives the country's trade_held figure, nothing unless a
test sets one. The steps that read it (CWIC_Finance_Cash.txt) run as they stand. So is the market's weekly
look at the economy (cwic_stock_links_week): this fixture has one country and no economy, and an idle economy
changes no price (test_links.EngineLinks; part J of the game fixture compares the pass itself). No host holds
capital controls here, so no sale pays their extra charge.
Unknown operations and missing array cells fail the test.
"""
import operator
import re
import sys
from datetime import date
from pathlib import Path

import engine_reference as er
import fixedpoint as fp
from history_path import game_day, week_of
from issuers import issuers

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gui_preview"))
from guirender import get, parse

HERE = Path(__file__).resolve().parent
COMMON = HERE.parents[1] / "Cold War Iron Curtain" / "common"
ONE = fp.SCALE
API = "cwic_stock_api_"
OPS = {"add": fp.add, "subtract": fp.subtract, "multiply": fp.multiply, "divide": fp.divide,
       "min": min, "max": max, "mod": fp.mod, "value": lambda _, v: v}
COMPARE = {"=": operator.eq, "<": operator.lt, ">": operator.gt}


def scripts(folder, names):
    blocks = {}
    for name in names.split():
        path = COMMON / folder / ("CWIC_Stock_Market_" + name + ".txt")
        text = path.read_text(encoding="utf-8-sig")
        body = re.sub(r'#[^\n]*|"[^"]*"', "", text)
        assert body.count("{") == body.count("}"), path
        for key, _, value in parse(text):
            assert key not in blocks, key
            blocks[key] = value
    return blocks


EFFECTS = scripts("scripted_effects", "API Catalog Issuers IPO Orders Quotes Endings Migration Random Tables History Screen")
EFFECTS["cwic_vc_read_k"] = parse((COMMON / "scripted_effects/CWIC_Venture_Capital_Catalog.txt").read_text(encoding="utf-8").split("cwic_vc_read_k = {", 1)[1].split("\n}", 1)[0])
TRIGGERS = scripts("scripted_triggers", "API Triggers")
# The free-cash steps every payment calls, for any country built on this fixture, whatever its own scripts.
FINANCE = {key: value for key, _, value in parse(
    (COMMON / "scripted_effects/CWIC_Finance_Cash.txt").read_text(encoding="utf-8"))}
FINANCE_CHECKS = {key: value for key, _, value in parse(
    (COMMON / "scripted_triggers/CWIC_Finance_Cash_Triggers.txt").read_text(encoding="utf-8"))}
CONSTANTS = {"constant:" + category + "." + name: fp.raw(value)
             for category, entries in scripts("script_constants", "API").items()
             for name, _, value in entries if name != "schema"}


class Country:
    trade_held = 0  # The cash the economy holds for trade bills, in fixed point: what cwic_trade_held gives.

    def __init__(self, market, day=date(1949, 5, 23)):
        self.effects = EFFECTS.copy()
        self.temp, self.arrays, self.saved = {}, {}, {}
        self.logs = []
        self.flags, self.global_flags = set(), {"cwic_stock_ready"}
        self.ai, self.economy, self.rules = False, True, {}
        self.closed, self.refresh, self.tips = set(), [], []
        self.events = []
        self.tags = {tag: (i + 1) * ONE for i, tag in enumerate(sorted(
            set(market.hosts()) | {"USA", "CAN"} | {x["home"] for x in issuers()}))}
        self.saved.update(self.tags)
        self.saved["THIS.id"] = self.tags["USA"]
        self.saved.update({"global.date": 900 * ONE, "currentMoney": 100 * ONE, "grossdomesticproduct": 500 * ONE})
        self.market(engine=er.ENGINE, k=20, weekday=day.weekday(), day=game_day(day), week=220)
        self.run("cwic_stock_sync_catalog")
        for key, asset in market.assets.items():
            listing = next(x for x in market.catalog["listings"] if x["asset"] == key)
            if listing["from"] <= day.isoformat() < listing.get("until", "9999"):
                slot = asset["slot"]
                opening = (er.round_price(market.path(key).level(week_of(day))) if "reference" in asset
                           else fp.raw(asset["initial_points"]))
                self.array("quote")[slot] = self.array("prior_close")[slot] = opening
        self.run("cwic_stock_list_tradable_slots")
        self.temp.clear()

    def market(self, **values):
        for key, value in values.items():
            self.saved["global.cwic_stock_" + key] = fp.raw(value)

    def array(self, key):
        return self.arrays["global.cwic_stock_" + key]

    def inputs(self, **values):
        for key, value in values.items():
            self.temp[API + key] = self.value(str(value))

    def call(self, name, **values):
        self.inputs(**values)
        self.run(API + name)
        return self.out("result") // ONE

    def out(self, name):
        return self.temp[API + name]

    def check(self, name, **values):
        self.inputs(**values)
        return self.limit(TRIGGERS[API + name])

    def cell(self, name):
        key, index = name.split("^")
        raw = self.value(index)
        if raw % ONE or not 0 <= raw // ONE < len(self.arrays.get(key, [])):
            raise AssertionError(f"Invalid index {name} ({raw / ONE})")
        return self.arrays[key], raw // ONE

    def value(self, name):
        if isinstance(name, list):
            result = 0
            for key, _, val in name:
                result = fp.round_whole(result) if key == "round" else OPS[key](result, self.value(val))
            return result
        if name.startswith("constant:"):
            return CONSTANTS[name]
        if name.endswith("^num"):
            return len(self.arrays.get(name[:-4], [])) * ONE
        if "^" in name:
            array, index = self.cell(name)
            return array[index]
        if re.fullmatch(r"-?\d+(\.\d+)?", name):
            return fp.raw(name)
        return self.temp.get(name, self.saved.get(name, 0))

    def host_country(self):
        """The country a host scope goes to. Gold and the currencies have none: a script that goes there all the same fails."""
        host = self.value("cwic_stock_host_country")
        if host not in self.tags.values():
            raise AssertionError(f"No country to scope to: {host}")
        return host

    def condition(self, key, op, arg):
        if key == "OR":
            return any(self.condition(*row) for row in arg)
        if key == "AND":
            return self.limit(arg)
        if key == "NOT":
            # The game reads NOT = { a b } as "neither a nor b", not as "not both" (seen in game 2026-12-16).
            # An else_if or else row stays with the if before it.
            groups = []
            for row in arg:
                if row[0] in ("else_if", "else") and groups:
                    groups[-1].append(row)
                else:
                    groups.append([row])
            return not any(self.limit(group) for group in groups)
        if key == "set_temp_variable":
            self.execute([(key, op, arg)])
            return True
        if key == "check_variable":
            left, relation, right = arg[0]
            return COMPARE[relation](self.value(left), self.value(right))
        if key == "has_variable":
            return arg in self.saved
        if key == "tag":
            return self.saved["THIS.id"] == self.tags[arg]
        if key == "has_game_rule":
            return self.rules.get(get(arg, "rule")) == get(arg, "option")
        if key in ("has_country_flag", "has_global_flag"):
            return arg in (self.flags if key == "has_country_flag" else self.global_flags)
        if key == "any_of":
            for i, v in enumerate(self.arrays.get(get(arg, "array"), [])):
                self.temp[get(arg, "index", "index")] = i * ONE
                self.temp[get(arg, "value", "value")] = v
                if self.limit([row for row in arg if row[0] not in ("array", "index", "value")]):
                    return True
            return False
        if key == "var:cwic_stock_host_country":
            return self.host_country() not in self.closed
        if key == "has_capitulated":
            return (self.saved["THIS.id"] in self.closed) == (arg == "yes")
        if key in TRIGGERS:
            return self.limit(TRIGGERS[key]) == (arg == "yes")
        if key in FINANCE_CHECKS:
            return self.limit(FINANCE_CHECKS[key]) == (arg == "yes")
        return {"is_ai": self.ai, "always": True, "cwic_economy_enabled": self.economy,
                "cwic_stock_links_controlled_sale": False, "cwic_suez_closed": False}[key] == (arg == "yes")

    def limit(self, block):
        taken = False
        for key, op, arg in block:
            if key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if not taken and self.limit(get(arg, "limit", [])):
                    taken = True
                    if not self.limit([r for r in arg if r[0] != "limit"]):
                        return False
            elif not self.condition(key, op, arg):
                return False
        return True

    def run(self, name):
        self.execute(self.effects[name] if name in self.effects else FINANCE[name])

    def execute(self, block):
        taken = False
        for key, op, arg in block:
            if key == "limit":
                continue
            if key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if not taken and self.limit(get(arg, "limit", [])):
                    taken = True
                    self.execute(arg)
            elif key in ("hidden_effect", "USA", "JAP", "ENG"):
                old = self.saved["THIS.id"]
                if key != "hidden_effect":
                    self.saved["THIS.id"] = self.tags[key]
                self.execute(arg)
                self.saved["THIS.id"] = old
            elif key == "var:cwic_stock_host_country":
                old = self.saved["THIS.id"]
                self.saved["THIS.id"] = self.host_country()
                self.execute(arg)
                self.saved["THIS.id"] = old
            elif key == "for_loop_effect":
                first = self.value(get(arg, "start", "0")) // ONE
                stop = get(arg, "break")
                body = [row for row in arg if row[0] not in ("start", "end", "value", "break")]
                for i in range(first, self.value(get(arg, "end")) // ONE):
                    self.temp[get(arg, "value")] = i * ONE
                    self.execute(body)
                    if stop and self.value(stop):
                        break
            elif key == "every_country":
                if self.limit(get(arg, "limit")):
                    self.execute(arg)
            elif key == "meta_effect":
                # The history readers interpolate the asset and chunk into array names.
                def resolve(name, fields=arg):
                    return re.sub(r"\[(\w+)\]", lambda m: str(self.value(get(fields, m[1])[2:-3]) // ONE), name)
                for command, _, args in get(arg, "text"):
                    self.execute([(command, "=", [(resolve(k), "=", resolve(v)) for k, _, v in args])])
            elif key in ("set_country_flag", "clr_country_flag"):
                (self.flags.add if key.startswith("set") else self.flags.discard)(arg)
            elif key == "clear_array":
                self.arrays[arg] = []
            elif key == "clear_variable":
                self.saved.pop(arg, None)
            elif key == "add_to_array":
                name, _, val = arg[0]
                self.arrays.setdefault(name, []).append(self.value(val))
            elif key == "remove_from_array":
                index = self.value(get(arg, "index"))
                array = self.arrays[get(arg, "array")]
                assert index % ONE == 0 and 0 <= index // ONE < len(array), arg
                del array[index // ONE]
            elif key.endswith("_variable"):
                name, _, val = arg[0]
                if key.startswith("clamp"):
                    name = get(arg, "var")
                    result = self.value(name)
                    if get(arg, "min") is not None:
                        result = max(result, self.value(get(arg, "min")))
                    if get(arg, "max") is not None:
                        result = min(result, self.value(get(arg, "max")))
                else:
                    result = self.value(val)
                    if not key.startswith("set"):
                        result = OPS[key.split("_")[0]](self.value(name), result)
                if "^" in name:
                    array, index = self.cell(name)
                    array[index] = result
                else:
                    (self.temp if "_temp_" in key else self.saved)[name] = result
            elif key == "cwic_change_money":
                self.saved["currentMoney"] += self.temp["money_change_temp"]
            elif key == "cwic_trade_held" and key not in self.effects:
                # A test may load the economy's own routine into its effects; then that runs instead.
                self.temp["cwic_trq_held"] = self.trade_held
            elif key == "while_loop_effect":
                body = [row for row in arg if row[0] != "limit"]
                for _ in range(1000):                   # the game's own cap on a loop
                    if not self.limit(get(arg, "limit")):
                        break
                    self.execute(body)
                else:
                    raise AssertionError("A while loop that does not end")
            elif key == "cwic_stock_screen_refresh":
                self.refresh.append(key)
            elif key == "log":
                self.logs.append(re.sub(r"\[\?(\w+\.\w+)\|(\d)\]", lambda m: fp.show(self.value(m[1]), int(m[2])), arg))
            elif key in ("set_global_flag", "clr_global_flag"):
                (self.global_flags.add if key.startswith("set") else self.global_flags.discard)(arg)
            elif key == "custom_effect_tooltip":
                self.tips.append(arg)
            elif key == "country_event":
                assert get(arg, "id") in ("cwic_stock_market.4", "cwic_stock_market.5")
                self.events.append(int(get(arg, "id").rsplit(".", 1)[1]))
            elif key in ("cwic_stock_check_era_milestones", "cwic_stock_links_week") or (
                    key == "cwic_st_view_refresh" and key not in self.effects):
                continue
            elif key in self.effects:
                self.run(key)
            elif key in FINANCE:
                self.execute(FINANCE[key])
            else:
                raise AssertionError(f"Unknown effect {key}")
