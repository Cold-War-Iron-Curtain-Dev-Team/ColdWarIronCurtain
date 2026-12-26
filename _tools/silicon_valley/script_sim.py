"""Run the American technology base's own script files offline.

This is a small interpreter for the part of the Hearts of Iron IV script language that the board uses. It reads
the USA_Silicon_Valley_Board_* files of the mod (scripted effects and triggers, events, decisions, on_actions) and
runs them for the USA day by day, so board_model.py and test_board.py test the script itself and not a copy.

It is strict: an effect or trigger it does not know raises SimError. Add the word here, on purpose, when the
script starts to use it. What it assumes about the game is listed in README.md ("What the model assumes").

    from script_sim import Board
    board = Board(start="1980.1.1")
    board.advance("2005.1.1")
    board.vars["USA_sv_valley"], board.log
"""
import random
import re
from collections import Counter
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent.parent / "Cold War Iron Curtain"
PREFIX = "USA_Silicon_Valley_Board_"
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)  # the game has no leap years
SCOPE = re.compile(r"^(?:[A-Z]{3}|\d+)$")
SELF_SCOPES = {"USA", "ROOT", "THIS", "FROM", "PREV"}
# Effects with no meaning for the board's own numbers. They are counted in Board.stats.
IGNORED_EFFECTS = {
    "custom_effect_tooltip", "effect_tooltip", "add_tech_bonus", "log", "add_opinion_modifier",
    "add_extra_state_shared_building_slots", "add_building_construction", "add_timed_idea",
    "play_song", "add_research_slot", "add_manpower",
}
COUNTED_EFFECTS = {"add_political_power", "add_stability", "add_war_support", "army_experience"}
OPTION_WORDS = {"name", "ai_chance", "trigger", "original_recipient_only"}


class SimError(Exception):
    pass


def parse(text):
    """Script text to a list of (key, operator, value); a value is a string or such a list."""
    text = re.sub(r"#[^\n]*", "", text)
    tokens = re.findall(r'"[^"]*"|[{}=<>]|[^\s{}=<>"]+', text)
    pos = 0

    def block():
        nonlocal pos
        items = []
        while pos < len(tokens) and tokens[pos] != "}":
            key = tokens[pos].strip('"')
            pos += 1
            if pos < len(tokens) and tokens[pos] in ("=", "<", ">"):
                op = tokens[pos]
                pos += 1
                if tokens[pos] == "{":
                    pos += 1
                    value = block()
                    if pos >= len(tokens):
                        raise SimError("a block is not closed")
                    pos += 1
                else:
                    value = tokens[pos].strip('"')
                    pos += 1
                items.append((key, op, value))
            else:
                items.append((key, None, None))
        return items

    items = block()
    if pos != len(tokens):
        raise SimError("a block is closed twice")
    return items


def parse_file(path):
    return parse(Path(path).read_text(encoding="utf-8-sig"))


def first(items, key, default=None):
    for name, _, value in items:
        if name == key:
            return value
    return default


def every(items, key):
    return [value for name, _, value in items if name == key]


def as_date(text):
    year, month, day = (int(part) for part in str(text).split(".")[:3])
    return year, month, day


def ordinal(date):
    year, month, day = date
    return year * 365 + sum(MONTH_DAYS[:month - 1]) + day


def next_day(date):
    year, month, day = date
    if day < MONTH_DAYS[month - 1]:
        return year, month, day + 1
    return (year, month + 1, 1) if month < 12 else (year + 1, 1, 1)


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


class Board:
    def __init__(self, start="1949.5.23", ai=True, answers=None, money=1000.0, seed=1, rules=None,
                 government="Social_Democratic", leader="Harry S. Truman", startup=True):
        self.date = as_date(start)
        self.ai = ai
        self.answers = dict(answers or {})   # event id -> option letter; without one the AI's answer is taken
        self.rules = dict(rules or {})       # game rule -> option
        self.government, self.leader = government, leader
        self.rng = random.Random(seed)
        self.vars, self.gvars = {"currentMoney": float(money)}, {}
        self.flags, self.gflags = {}, {}
        self.modifiers, self.ideas, self.focuses = set(), set(), set()
        self.arrays = {}
        self.political_power = 500.0
        self.gui_triggers, self.gui_effects = {}, {}
        self.stats = Counter()
        self.log = []            # (date, event id, option letter or None)
        self.foreign = []        # (date, scope, effects) given to another country or a state; not run
        self.queue, self.seq = [], 0
        self.missions = {}       # decision -> day it times out
        self.timers = []         # (day, seq, decision) for remove_effect
        self.monthly_hook = None  # called after the monthly pulse and before the events it sent
        self.externals = {"cwic_change_money": self._change_money}
        self.effects, self.triggers, self.events, self.decisions, self.on_actions = {}, {}, {}, {}, {}
        self.load()
        if startup:
            self.on("on_startup")
            self.drain()

    # ---- loading ----
    def load(self):
        for path in sorted((MOD / "common/scripted_effects").glob(PREFIX + "*.txt")):
            for name, _, body in parse_file(path):
                self.effects[name] = body
        for path in sorted((MOD / "common/scripted_triggers").glob(PREFIX + "*.txt")):
            for name, _, body in parse_file(path):
                self.triggers[name] = body
        for path in sorted((MOD / "events").glob(PREFIX + "*.txt")):
            for kind, _, body in parse_file(path):
                if kind in ("country_event", "news_event"):
                    self.events[first(body, "id")] = body
        for path in sorted((MOD / "common/decisions").glob(PREFIX + "*.txt")):
            for _category, _, body in parse_file(path):
                for name, _, decision in body:
                    self.decisions[name] = decision
        for path in sorted((MOD / "common/scripted_guis").glob(PREFIX.rstrip("_") + "*.txt")):
            for _name, _, gui in first(parse_file(path), "scripted_gui", []):
                self.gui_triggers.update({name: body for name, _, body in first(gui, "triggers", [])})
                self.gui_effects.update({name: body for name, _, body in first(gui, "effects", [])})
        for path in sorted((MOD / "common/on_actions").glob(PREFIX + "*.txt")):
            for name, _, body in first(parse_file(path), "on_actions", []):
                self.on_actions.setdefault(name, []).extend(every(body, "effect"))

    # ---- time ----
    @property
    def today(self):
        return ordinal(self.date)

    def on(self, name):
        for body in self.on_actions.get(name, []):
            self.run(body, {})

    def advance(self, until):
        target = as_date(until)
        while self.date < target:
            self.date = next_day(self.date)
            self.on("on_daily_USA")
            if self.date[2] == 1:
                self.on("on_monthly_USA")
                if self.monthly_hook:
                    self.monthly_hook(self)
            self.tick_missions()
            self.drain()
        return self

    def drain(self):
        while True:
            due = [entry for entry in self.queue if entry[0] <= self.today]
            if not due:
                return
            entry = min(due)
            self.queue.remove(entry)
            self.fire(entry[2])

    def tick_missions(self):
        for name, day in list(self.missions.items()):
            decision = self.decisions[name]
            cancel = first(decision, "cancel_trigger")
            if cancel is not None and self.test(cancel, {}):
                del self.missions[name]
                self.run(first(decision, "cancel_effect", []), {})
            elif self.test(first(decision, "available", [("always", "=", "no")]), {}):
                del self.missions[name]
                self.run(first(decision, "complete_effect", []), {})
            elif self.today >= day:
                del self.missions[name]
                self.run(first(decision, "timeout_effect", []), {})
        for entry in sorted(self.timers):
            if entry[0] <= self.today:
                self.timers.remove(entry)
                self.run(first(self.decisions[entry[2]], "remove_effect", []), {})

    # ---- values ----
    def get(self, name, temps):
        value = number(name)
        if value is not None:
            return value
        scope, _, rest = name.partition(".")
        if rest and scope in SELF_SCOPES:
            name = rest
        if name == "global.year":
            return float(self.date[0])
        if name.startswith("global."):
            return self.gvars.get(name[7:], 0.0)
        if name in temps:
            return temps[name]
        return self.vars.get(name, 0.0)

    def val(self, operand, temps):
        if not isinstance(operand, list):
            return self.get(operand, temps)
        result = 0.0
        for key, _, raw in operand:
            x = self.val(raw, temps)
            if key == "value":
                result = x
            elif key == "add":
                result += x
            elif key == "subtract":
                result -= x
            elif key == "multiply":
                result *= x
            elif key == "divide":
                result /= x
            elif key == "min":
                result = min(result, x)
            elif key == "max":
                result = max(result, x)
            else:
                raise SimError(f"unknown word in a value: {key}")
        return result

    def put(self, name, value, temps, temp):
        value = round(value, 3)  # the game keeps three decimals
        if temp:
            temps[name] = value
        elif name.startswith("global."):
            self.gvars[name[7:]] = value
        else:
            self.vars[name] = value

    def _varop(self, value, temps, temp, fn):
        entries = {key: raw for key, _, raw in value}
        if "var" in entries and "value" in entries:
            name, operand = entries["var"], entries["value"]
        else:
            name, _, operand = value[0]
        self.put(name, fn(self.get(name, temps), self.val(operand, temps)), temps, temp)

    def _clamp(self, value, temps, temp):
        entries = {key: raw for key, _, raw in value}
        x = self.get(entries["var"], temps)
        if "min" in entries:
            x = max(x, self.val(entries["min"], temps))
        if "max" in entries:
            x = min(x, self.val(entries["max"], temps))
        self.put(entries["var"], x, temps, temp)

    def _change_money(self, temps):
        self.vars["currentMoney"] = round(self.vars.get("currentMoney", 0.0) + temps.get("money_change_temp", 0.0), 3)
        self.stats["money"] += temps.get("money_change_temp", 0.0)

    # ---- flags ----
    def has_flag(self, store, name):
        if isinstance(name, list):
            name = first(name, "flag")
        return name in store and (store[name] is None or self.today < store[name])

    def set_flag(self, store, value):
        if isinstance(value, list):
            days = first(value, "days")
            store[first(value, "flag")] = self.today + int(float(days)) if days else None
        else:
            store[value] = None

    # ---- effects ----
    def run(self, items, temps, skip=()):
        took = False
        for key, _, value in items:
            if key == "limit" or key in skip:
                continue
            if key == "if":
                took = self.test(first(value, "limit", []), temps)
                if took:
                    self.run(value, temps)
            elif key == "else_if":
                if not took and self.test(first(value, "limit", []), temps):
                    took = True
                    self.run(value, temps)
            elif key == "else":
                if not took:
                    took = True
                    self.run(value, temps)
            else:
                self.effect(key, value, temps)

    def effect(self, key, value, temps):
        ops = {"set": lambda a, b: b, "add_to": lambda a, b: a + b, "subtract_from": lambda a, b: a - b,
               "multiply": lambda a, b: a * b, "divide": lambda a, b: a / b}
        for word, fn in ops.items():
            if key == word + "_variable":
                return self._varop(value, temps, False, fn)
            if key == word + "_temp_variable":
                return self._varop(value, temps, True, fn)
        if key == "round_variable":
            return self.put(value, float(int(self.get(value, temps) + 0.5)), temps, False)
        if key == "add_to_array":
            name, _, item = value[0]
            return self.arrays.setdefault(name, []).append(self.val(item, temps))
        if key == "remove_from_array":
            items, item = self.arrays.get(first(value, "array"), []), self.val(first(value, "value"), temps)
            if item in items:
                items.remove(item)
            return None
        if key == "add_political_power":
            self.political_power += float(value)
        if key == "clamp_variable":
            return self._clamp(value, temps, False)
        if key == "clamp_temp_variable":
            return self._clamp(value, temps, True)
        if key == "set_country_flag":
            return self.set_flag(self.flags, value)
        if key == "clr_country_flag":
            return self.flags.pop(value, None)
        if key == "set_global_flag":
            return self.set_flag(self.gflags, value)
        if key == "clr_global_flag":
            return self.gflags.pop(value, None)
        if key in ("country_event", "news_event"):
            event, days = value, 0
            if isinstance(value, list):
                event = first(value, "id")
                days = int(float(first(value, "days", 0))) + (1 if first(value, "hours") else 0)
            self.seq += 1
            self.queue.append((self.today + days, self.seq, event))
            return None
        if key == "hidden_effect" or key in SELF_SCOPES:
            return self.run(value, temps)
        if key in self.effects:
            return self.run(self.effects[key], temps)
        if key.startswith("Super_Event_"):     # a super event's fire effect, defined outside the board's files
            self.stats[key] += 1
            return None
        if key in self.externals:
            return self.externals[key](temps)
        if key == "add_dynamic_modifier":
            return self.modifiers.add(first(value, "modifier"))
        if key == "remove_dynamic_modifier":
            return self.modifiers.discard(first(value, "modifier"))
        if key == "force_update_dynamic_modifier":
            return None
        if key == "add_ideas":
            return self.ideas.update([value] if not isinstance(value, list) else [name for name, _, _ in value])
        if key == "remove_ideas":
            return self.ideas.difference_update([value] if not isinstance(value, list) else [name for name, _, _ in value])
        if key == "activate_mission":
            decision = self.decisions[value]
            self.missions[value] = self.today + int(float(first(decision, "days_mission_timeout", 0)))
            return None
        if key == "remove_mission":
            self.missions.pop(value, None)
            return None
        if key == "random_list":
            return self._random_list(value, temps)
        if key in COUNTED_EFFECTS:
            self.stats[key] += float(value)
            return None
        if key in IGNORED_EFFECTS:
            self.stats[key] += 1
            return None
        if SCOPE.match(key):
            self.foreign.append((self.date, key, value))
            return None
        raise SimError(f"unknown effect: {key}")

    def _random_list(self, value, temps):
        choices = []
        for weight, _, body in value:
            w = float(weight)
            for modifier in every(body, "modifier"):
                if self.test([item for item in modifier if item[0] not in ("factor", "add")], temps):
                    w = w * float(first(modifier, "factor", 1)) + float(first(modifier, "add", 0))
            choices.append((max(w, 0.0), [item for item in body if item[0] != "modifier"]))
        total = sum(w for w, _ in choices)
        pick = self.rng.uniform(0, total)
        for w, body in choices:
            pick -= w
            if pick <= 0:
                return self.run(body, temps)
        return None

    # ---- triggers ----
    def test(self, items, temps):
        return all(self.trigger(key, op, value, temps) for key, op, value in items)

    def trigger(self, key, op, value, temps):
        if key == "date":
            return self.date > as_date(value) if op == ">" else self.date < as_date(value)
        if key == "has_country_flag":
            return self.has_flag(self.flags, value)
        if key == "has_global_flag":
            return self.has_flag(self.gflags, value)
        if key == "check_variable":
            entries = {name: raw for name, _, raw in value}
            if "var" in entries and "value" in entries:
                a, b = self.get(entries["var"], temps), self.val(entries["value"], temps)
                compare = entries.get("compare", "equals")
                return {"equals": a == b, "not_equals": a != b, "less_than": a < b, "greater_than": a > b,
                        "less_than_or_equals": a <= b, "greater_than_or_equals": a >= b}[compare]
            name, sign, operand = value[0]
            a, b = self.get(name, temps), self.val(operand, temps)
            return a > b if sign == ">" else a < b if sign == "<" else abs(a - b) < 0.0005
        if key == "NOT":
            return not any(self.trigger(k, o, v, temps) for k, o, v in value)
        if key == "OR":
            return any(self.trigger(k, o, v, temps) for k, o, v in value)
        if key in ("AND", "hidden_trigger") or key in SELF_SCOPES:
            return self.test(value, temps)
        if key == "custom_trigger_tooltip":
            return self.test([item for item in value if item[0] != "tooltip"], temps)
        if key == "if":
            if self.test(first(value, "limit", []), temps):
                return self.test([item for item in value if item[0] not in ("limit", "else")], temps)
            return self.test(first(value, "else", []), temps)
        if key == "always":
            return value == "yes"
        if key == "is_ai":
            return self.ai == (value == "yes")
        if key == "tag":
            return value == "USA"
        if key == "has_game_rule":
            return self.rules.get(first(value, "rule")) == first(value, "option")
        if key == "has_dynamic_modifier":
            return first(value, "modifier") in self.modifiers
        if key == "is_in_array":
            return self.val(first(value, "value"), temps) in self.arrays.get(first(value, "array"), [])
        if key == "has_political_power":
            return self.political_power > float(value) if op == ">" else self.political_power < float(value)
        if key == "has_active_mission":
            return value in self.missions
        if key == "has_idea":
            return value in self.ideas
        if key == "has_completed_focus":
            return value in self.focuses
        if key == "has_government":
            return value == self.government
        if key == "has_country_leader":
            return first(value, "name") == self.leader
        if key == "country_exists":
            return True
        if key in self.triggers:
            return self.test(self.triggers[key], temps) == (value == "yes")
        if SCOPE.match(key):
            return True  # another country or a state: taken as true (a state is owned, a country exists)
        raise SimError(f"unknown trigger: {key}")

    # ---- events and decisions ----
    def weight(self, option):
        chance = first(option, "ai_chance")
        if chance is None:
            return 1.0
        w = float(first(chance, "base", first(chance, "factor", 1)))
        for modifier in every(chance, "modifier"):
            if self.test([item for item in modifier if item[0] not in ("factor", "add")], {}):
                w = w * float(first(modifier, "factor", 1)) + float(first(modifier, "add", 0))
        return w

    def fire(self, event):
        body = self.events.get(event)
        if body is None:
            raise SimError(f"event {event} is not in the board's files")
        if not self.test(first(body, "trigger", []), {}):
            self.log.append((self.date, event, "not sent"))
            return
        self.run(first(body, "immediate", []), {})
        options = [option for option in every(body, "option") if self.test(first(option, "trigger", []), {})]
        if not options:
            self.log.append((self.date, event, None))
            return
        letters = [first(option, "name", "").rsplit(".", 1)[-1] for option in options]
        if event in self.answers:
            if self.answers[event] not in letters:
                raise SimError(f"{event} has no open answer {self.answers[event]}")
            option = options[letters.index(self.answers[event])]
        else:
            option = max(options, key=self.weight)  # the first of the heaviest, as an AI country answers
        self.log.append((self.date, event, first(option, "name", "").rsplit(".", 1)[-1]))
        self.run(option, {}, skip=OPTION_WORDS)

    def can_click(self, name):
        """Whether a button of the screen is shown as enabled."""
        return self.test(self.gui_triggers.get(name + "_click_enabled", []), {})

    def click(self, name):
        """Press a button of the screen. False if it is disabled."""
        if not self.can_click(name):
            return False
        self.run(self.gui_effects[name + "_click"], {})
        self.drain()
        return True

    def can_take(self, name):
        decision = self.decisions[name]
        return (self.test(first(decision, "visible", []), {}) and self.test(first(decision, "available", []), {})
                and self.test(first(decision, "custom_cost_trigger", []), {}))

    def take(self, name):
        """Take a decision as the player would. False if it is not offered."""
        if not self.can_take(name):
            return False
        decision = self.decisions[name]
        self.political_power -= float(first(decision, "cost", 0))
        self.stats["add_political_power"] -= float(first(decision, "cost", 0))
        self.run(first(decision, "complete_effect", []), {})
        days = first(decision, "days_remove")
        if days:
            self.seq += 1
            self.timers.append((self.today + int(float(days)), self.seq, name))
        self.drain()
        return True
