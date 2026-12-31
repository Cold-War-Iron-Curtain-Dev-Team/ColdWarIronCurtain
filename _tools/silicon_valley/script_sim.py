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
from functools import lru_cache
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent.parent / "Cold War Iron Curtain"
PREFIX = "USA_Silicon_Valley_Board_"
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)  # the game has no leap years
SCOPE = re.compile(r"^(?:[A-Z]{3}|\d+)$")
SELF_SCOPES = {"USA", "ROOT", "THIS", "FROM", "PREV"}
# Effects with no meaning for the board's own numbers. They are counted in Board.stats.
IGNORED_EFFECTS = {
    "custom_effect_tooltip", "effect_tooltip", "add_tech_bonus", "add_opinion_modifier",
    "add_extra_state_shared_building_slots", "add_building_construction", "add_timed_idea",
    "play_song", "add_research_slot", "add_manpower",
}
COUNTED_EFFECTS = {"add_political_power", "add_stability", "add_war_support", "army_experience"}
# Files outside the board whose effects and triggers it calls. The board's own names win over theirs.
EXTERNAL_TRIGGERS = ("CWIC_1980_campaign.txt", "CWIC_bookmark_bridge_triggers.txt", "USA_congress_gui_triggers.txt")
EXTERNAL_EFFECTS = ("USA_congress_vote_effects.txt", "USA_congress_bill_queue.txt", "CWIC_1990s_effects.txt")
EXTERNAL_EVENTS = {"parliament.1", "us_congress.100"}      # the popups that report a vote; counted, not run
# The country's own policies, which a passed bill moves. They are counted and move nothing on the board.
IGNORED_EFFECTS |= {"increase_education_rate", "swap_ideas", "capital_scope", "increase_cpi_policy",
                    "step_towards_market", "step_towards_private", "step_towards_planned"}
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


@lru_cache(maxsize=None)
def _parsed(path, _changed):
    return parse(path.read_text(encoding="utf-8-sig"))


def parse_file(path):
    """The parsed file. It is read once while it does not change, and nothing may alter the result."""
    path = Path(path)
    return _parsed(path, path.stat().st_mtime_ns)


@lru_cache(maxsize=None)
def house_setup():
    """The effects that count a House and a Senate before a vote: a part of Initialization.txt."""
    text = (MOD / "common/scripted_effects/Initialization.txt").read_text(encoding="utf-8-sig")
    part = text[text.index("bipartisan_house_calc = {"):text.index("USA_congress_can_lobby = yes")]
    return parse(part.rsplit("\n}", 1)[0] + "\n}")


def congress_bills():
    """{bill: its decision} of common/decisions/US_HOUSE.txt."""
    return {name: body for category, _, bills in parse_file(MOD / "common/decisions/US_HOUSE.txt") if category == "CONGRESS_US"
            for name, _, body in bills if isinstance(body, list)}


@lru_cache(maxsize=None)
def congress_tokens():
    """{"token:<name>": a number of its own} for the names a bill puts into a variable."""
    text = (MOD / "common/synchronized_dynamic_tokens/CWIC_US_Congress.txt").read_text(encoding="utf-8-sig")
    names = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]
    return {"token:" + name: float(index) for index, name in enumerate(names, 1)}


def first(items, key, default=None):
    for name, _, value in items:
        if name == key:
            return value
    return default


def every(items, key):
    return [value for name, _, value in items if name == key]


@lru_cache(maxsize=None)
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


OPS = {"set": lambda a, b: b, "add_to": lambda a, b: a + b, "subtract_from": lambda a, b: a - b,
       "multiply": lambda a, b: a * b, "divide": lambda a, b: a / b}
VAROPS = {f"{word}_{kind}variable": (kind == "temp_", fn) for word, fn in OPS.items() for kind in ("", "temp_")}


@lru_cache(maxsize=None)
def plain_name(name):
    """Whether a name is only a variable of the country: no number, scope, global or token."""
    return isinstance(name, str) and "." not in name and ":" not in name and number(name) is None


@lru_cache(maxsize=None)
def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


class Board:
    def __init__(self, start="1949.5.23", ai=True, answers=None, money=1000.0, seed=1, rules=None,
                 government="Social_Democratic", leader="Harry S. Truman", startup=True, historical=True):
        self.date = self.start = as_date(start)
        self.historical, self.war = historical, False      # the historical focus setting; whether the country is at war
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
        self.gui_triggers, self.gui_effects, self.gui_visible = {}, {}, {}
        self.stats = Counter()
        self.log = []            # (date, event id, option letter or None)
        self.foreign = []        # (date, scope, effects) given to another country or a state; not run
        self.queue, self.seq = [], 0
        self.missions = {}       # decision -> day it times out
        self.timers = []         # (day, seq, decision) for remove_effect
        self.debug = False       # whether the game runs in debug mode
        self.lines = []          # what the script wrote to game.log
        self.votes = {}          # bill before Congress -> day of the vote
        self.monthly_hook = None  # called after the monthly pulse and before the events it sent
        self.externals = {"cwic_change_money": self._change_money}
        self.effects, self.triggers, self.events, self.decisions, self.on_actions = {}, {}, {}, {}, {}
        self.selectors = {}      # defined_text -> its entries
        self.load()
        if startup:
            self.on("on_startup")
            self.drain()

    # ---- loading ----
    def load(self):
        for name in EXTERNAL_TRIGGERS:
            self.triggers.update({key: body for key, _, body in parse_file(MOD / "common/scripted_triggers" / name)})
        for name in EXTERNAL_EFFECTS:
            self.effects.update({key: body for key, _, body in parse_file(MOD / "common/scripted_effects" / name)})
        self.effects.update({key: body for key, _, body in house_setup()})
        for path in sorted((MOD / "common/scripted_localisation").glob(PREFIX + "*.txt")):
            for _kind, _, body in parse_file(path):
                self.selectors[first(body, "name")] = every(body, "text")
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
                self.gui_visible[first(gui, "window_name")] = first(gui, "visible", [])       # when each window is shown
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
        for bill, day in list(self.votes.items()):
            if self.today >= day:
                self.end_vote(bill)
        for entry in sorted(self.timers):
            if entry[0] <= self.today:
                self.timers.remove(entry)
                self.run(first(self.decisions[entry[2]], "remove_effect", []), {})

    # ---- values ----
    def get(self, name, temps):
        if plain_name(name):
            return temps[name] if name in temps else self.vars.get(name, 0.0)
        value = number(name)
        if value is not None:
            return value
        scope, _, rest = name.partition(".")
        if rest and scope in SELF_SCOPES:
            name = rest
        if name == "global.year":
            return float(self.date[0])
        if name == "global.num_days":
            return float(self.today)
        if name.startswith("token:"):
            return congress_tokens()[name]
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
        if len(value) > 1 and value[0][0] in ("var", "value"):
            entries = {key: raw for key, _, raw in value}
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
        if key in VAROPS:
            return self._varop(value, temps, *VAROPS[key])
        if key == "clear_variable":
            return self.vars.pop(value, None)
        if key == "activate_decision":
            return self.start_vote(value)
        if key == "log":
            self.lines.append(re.sub(r"\[\?([\w.]+)\|(\d)\]", lambda m: f"{self.get(m[1], temps):.{m[2]}f}", value))
            return None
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
            if event in EXTERNAL_EVENTS:
                self.stats[event] += 1
                return None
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
            if len(value) > 1 and value[0][0] in ("var", "value", "compare"):
                entries = {name: raw for name, _, raw in value}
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
        if key == "is_debug":
            return self.debug == (value == "yes")
        if key == "has_war":
            return self.war == (value == "yes")
        if key == "is_historical_focus_on":
            return self.historical == (value == "yes")
        if key == "has_start_date":
            return self.start > as_date(value) if op == ">" else self.start < as_date(value)
        if key == "has_variable":
            return value[7:] in self.gvars if value.startswith("global.") else value in self.vars or value in temps
        if key == "has_decision":
            return value in self.votes
        if key == "tag":
            return value == "USA"
        if key == "has_game_rule":
            default = "DEFAULT" if first(value, "rule") == "CWIC_1980_CAMPAIGN" else None
            return self.rules.get(first(value, "rule"), default) == first(value, "option")
        if key == "cwic_economy_enabled":     # common/scripted_triggers/CWIC_game_rule_triggers.txt
            return (self.rules.get("CWIC_economy") != "DISABLED") == (value == "yes")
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

    # ---- Congress ----
    def start_vote(self, bill):
        """A bill reaches the floor. The vote comes when its days have run."""
        if self.votes:
            raise SimError("a second bill reached the floor")
        body = congress_bills()[bill]
        self.votes[bill] = self.today + int(float(first(body, "days_remove")))
        self.run(first(body, "complete_effect"), {})

    def end_vote(self, bill):
        self.run(first(congress_bills()[bill], "remove_effect"), {})
        del self.votes[bill]

    # ---- text ----
    def select(self, name):
        """The text key a [selector] shows now."""
        for entry in self.selectors[name]:
            if self.test(first(entry, "trigger", []), {}):
                return first(entry, "localization_key")
        raise SimError(f"no text of {name} applies")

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
