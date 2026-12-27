"""The State and the Market: checks on data/state.json and the reference twin of CWIC_State_Market.txt.

Few governments dealt in shares. What they did about companies and markets is kept here as entries:
  stake      a holding: money is put in year by year as the record has it, and it is sold in tranches;
  guarantee  the Treasury answers for a firm's loans and takes a fee; it pays the lenders if the firm's own share
             falls to a mark at a settlement;
  support    a falling market or a run on banks is caught, at the record's cost; left alone, prices fall further;
  rule       a tax, a margin or a control of the market; some have modes;
  fund       a state fund with a mandate. Its managers deal once a quarter (cwic_st_fund_week).
Everything a player does is a step: one decision, taken once or whenever its state allows it. An AI country takes
the record's steps on the record's days. A campaign that begins later finds them taken (silent: no money moves).
Sums are million dollars of the day, turned from pounds at the year's rate; the treasury moves in thousandths of a
unit through the venture module's carry. A sale is the record's sum times what the exchange stands at against the
record's own week.

Ledger is the twin: the same steps as the script, in the game's fixed-point arithmetic (fixedpoint.py).
test_state.py runs the script itself through the offline interpreter and compares every value with it.
"""
import datetime as dt
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import engine_reference as er
import fixedpoint as fp
from history_path import game_day, week_of
from market_data import MarketData

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "state.json"
ONE = fp.SCALE
KINDS = ("stake", "guarantee", "support", "rule", "fund")                      # the script knows them as 1 to 5
ACTIONS = ("take", "refuse", "sell", "end", "mode", "steady", "draw")          # and these as 1 to 7
RULES = ("duty", "control", "margin", "tax", "commissions")
BASES = ("sourced", "derived", "design")
NONE, HELD, ENDED, REFUSED, CALLED = range(5)                                  # cwic_st_state
LAPSED_NOTE, ENDED_NOTE, CALLED_NOTE = 100, 120, 140                           # journal codes: these plus the slot
NOTES = 3            # journal lines the ledger keeps
FIRST_YEAR, LAST_YEAR = 1949, 1995
TITLE_MAX = 40       # characters: a decision's name is one line of the list
DESC_MAX = 75        # words: a decision's text stays a short paragraph
NAME_MAX = 34        # characters: an entry's name in a row of the ledger and of the Workbench
LINE_MAX = 62        # characters: a line of the journal, after its year
MODIFIERS = {
    "industrial_capacity_factory": "Factory output",
    "stability_factor": "Stability",
    "production_speed_industrial_complex_factor": "Civilian factory construction speed",
}
# The steps of the country's focus tree a stake decision may take with it (common/scripted_effects/ENG_scripted_effects.txt).
TREE = ("ENG_nationalise_economy", "ENG_privatise_economy")
FUND_ASSETS = ("london-basket", "nyse-basket", "tokyo-basket")                   # the order the managers deal in


def load(path=DATA):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def day(text):
    return dt.date.fromisoformat(text)


def literal(value):
    """A number as the script writes it: at most five decimals, no exponent."""
    text = f"{float(value):.5f}".rstrip("0").rstrip(".")
    return text if text not in ("", "-0") else "0"


def raw(value):
    return fp.raw(literal(value))


@lru_cache(maxsize=1)
def market():
    return MarketData()


def _stretch(asset, week):
    return er.level_in_segment(market().path(asset).segment(week), week)


@lru_cache(maxsize=None)
def record_level(asset, date):
    """What the record has a listing at in the week of a date: what the script finds in global.cwic_stock_level
    (Engine.read_level, for the listings the ledger looks at only)."""
    week = week_of(date)
    value = _stretch(asset, week)
    base = market().assets[asset].get("relative", {}).get("base")
    return value if base is None else er.level_from(_stretch(base, week), value)


@lru_cache(maxsize=None)
def host_slots(tag):
    """The recorded listings on the exchanges of a country: where a shock to its market arrives."""
    venues = market().catalog["venues"]
    return [market().assets[row["asset"]]["slot"] for row in market().catalog["listings"] if venues[row["venue"]]["host"] == tag]


def dollars(pack, currency, value, year):
    """A sum of the record in million dollars, as a count."""
    if currency == "gbp":
        value = value * pack["rates"]["usd_per_gbp"][str(year)]
    return raw(value)


class Tranche:
    """One sale. slope and less turn the ratio of prices into the share of the record's sum that is paid."""

    def __init__(self, pack, entry, index, node):
        self.id, self.key, self.index = node["id"], node["key"], index
        self.last = index == len(entry["tranches"]) - 1
        self.record = day(node["record"])
        self.asset = market().assets[node["asset"]]["slot"]
        self.level = record_level(node["asset"], self.record)
        self.slope, self.less = ONE, 0
        self.fixed = node.get("fixed", False)
        self.strike = node.get("strike")
        if self.fixed:
            self.slope, self.less = 0, -ONE
        elif self.strike:
            share, price = self.strike["share_usd"], self.strike["value"]
            self.slope, self.less = raw(share / (share - price)), raw(price / (share - price))
        self.sums = {row["after"]: dollars(pack, entry["currency"], row["value"], self.record.year + row["after"])
                     for row in node["sums"]}
        self.node = node


class Entry:
    def __init__(self, pack, node):
        self.key, self.slot, self.tag, self.kind, self.name = (node[key] for key in ("key", "slot", "tag", "kind", "name"))
        self.code = KINDS.index(self.kind) + 1
        self.held = node.get("held", False)
        self.ends = node.get("ends", 0)
        self.rule = node.get("rule")
        currency = node.get("currency")
        self.pays = {row["year"]: dollars(pack, currency, row["value"], row["year"]) for row in node.get("pays", [])}
        self.earns = {row["year"]: dollars(pack, currency, row["value"], row["year"]) for row in node.get("earns", [])}
        self.beyond = raw(node["beyond"]["value"]) if "beyond" in node else 0
        self.owed = [(row["from_year"], raw(row["value"])) for row in node.get("owed", [])]
        self.share = market().assets[node["share"]]["slot"] if "share" in node else None
        self.tranches = [Tranche(pack, node, index, row) for index, row in enumerate(node.get("tranches", []))]
        self.modes = node.get("modes", [])
        self.after_sale = node.get("after_sale")          # the tranche whose sale opens this entry
        design = pack["design"]["effects"].get(self.key, {})
        self.when = {"held": HELD, "ended": ENDED}[design.get("while", "held")]
        self.effects = {token: raw(value) for token, value in design.get("modifiers", {}).items()}
        self.node = node

    def flow(self, year):
        """(paid, received) in million dollars for a settled year in which the entry is held."""
        gain = self.earns.get(year, 0)
        if self.earns and self.beyond and year > max(self.earns):
            gain = self.beyond
        return self.pays.get(year, 0), gain


class Step:
    def __init__(self, pack, index, node, entries):
        self.id, self.key, self.action = index, node["key"], node["action"]
        self.code = ACTIONS.index(self.action) + 1
        self.entry = entries.get(node["entry"])
        self.slot = self.entry.slot if self.entry else 0
        self.tag = self.entry.tag if self.entry else {"steady_london": "ENG", "steady_newyork": "USA"}[self.key]
        self.start = day(node["from"])
        self.record = day(node["record"]) if node.get("record") else None
        self.closes = day(node["closes"]) if node.get("closes") else None
        self.arg = 0
        if self.action == "sell":
            self.tranche = next(t for t in self.entry.tranches if t.key == node["arg"])
            self.arg = self.tranche.id
        elif self.action == "mode":
            self.arg = [mode["key"] for mode in self.entry.modes].index(node["arg"])
        self.cost = pack["design"]["political_power"][self.key]
        self.tree = pack["design"]["tree"].get(self.key)
        self.title, self.desc, self.line = node["text"]["title"], node["text"]["desc"], node["line"]
        self.node = node


class Pack:
    """state.json compiled: entries and steps as objects, and the tables of the market rules."""

    def __init__(self, data):
        self.data = data
        self.design = data["design"]
        self.entries = sorted((Entry(data, node) for node in data["entries"]), key=lambda entry: entry.slot)
        self.by_key = {entry.key: entry for entry in self.entries}
        self.tranches = sorted((t for entry in self.entries for t in entry.tranches), key=lambda t: t.id)
        self.seller = {t.id: entry for entry in self.entries for t in entry.tranches}
        self.steps = [Step(data, index, node, self.by_key) for index, node in enumerate(data["steps"])]
        self.step = {step.key: step for step in self.steps}
        self.board = [(game_day(day(row["from"])), raw(row["value"])) for row in data["tables"]["margin"]]
        self.law = [(game_day(day(row["from"])), raw(row["value"])) for row in data["tables"]["duty"]]
        self.duty_flow = duty_flows(data)
        self.duty_factor = duty_factors(data)

    def of(self, tag):
        return [entry for entry in self.entries if entry.tag == tag]

    def steps_of(self, tag):
        return [step for step in self.steps if step.tag == tag]

    def record_steps(self, tag):
        """The steps the record takes, in the order of their days."""
        return sorted((step for step in self.steps_of(tag) if step.record), key=lambda step: (step.record, step.id))

    def closing(self, tag):
        """(entry, last day it can be taken) of the entries of a ledger that lapse."""
        return [(step.entry, step.closes) for step in self.steps_of(tag) if step.action == "take" and step.closes]


def in_table(rows, now):
    value = rows[0][1]
    for start, amount in rows:
        if now >= start:
            value = amount
    return value


# --- the stamp duty: what a change does to prices and to the yield -------------------------------------------
def duty_rate_of_year(data, year):
    """The law's rate as the mean over the days of a year, and the rate on its last day."""
    rows = [(day(row["from"]), row["value"]) for row in data["tables"]["duty"]]
    first, days = dt.date(year, 1, 1), (dt.date(year + 1, 1, 1) - dt.date(year, 1, 1)).days
    rates = [[value for start, value in rows if start <= first + dt.timedelta(n)][-1] for n in range(days)]
    return sum(rates) / days, rates[-1]


def duty_yields(data):
    """What the duty earned in each year, in million pounds: between the four years with a figure, the yield of one
    point of duty moves by a constant share a year; before the first and after the last it stands still."""
    points = {}
    for row in data["tables"]["duty_yield_gbp_m"]:
        points[row["year"]] = row["value"] / duty_rate_of_year(data, row["year"])[0]
    known = sorted(points)
    found = {}
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        if year <= known[0]:
            point = points[known[0]]
        elif year >= known[-1]:
            point = points[known[-1]]
        else:
            low = max(y for y in known if y <= year)
            high = min(y for y in known if y > year)
            point = points[low] * (points[high] / points[low]) ** ((year - low) / (high - low))
        found[year] = point * duty_rate_of_year(data, year)[0]
    return found


def duty_flows(data):
    """{year: (a point more in its first year, a point more later on, no duty)}: what each changes in the yield, in
    million dollars, as counts. Turnover answers to the whole cost of dealing by the study's two elasticities."""
    sizes = data["design"]["duty"]
    other, more = sizes["other_costs"]["value"], sizes["points"]
    found = {}
    for year, earned in duty_yields(data).items():
        law = duty_rate_of_year(data, year)[1]
        earned = round(earned, 2)
        changes = []
        for part in ("turnover_first_year", "turnover_later"):
            turnover = ((law + more + other) / (law + other)) ** sizes[part]["value"]
            changes.append(round(earned * ((law + more) / law * turnover - 1), 2))
        found[year] = tuple(dollars(data, "gbp", value, year) for value in (*changes, -earned))
    return found


def duty_factors(data):
    """{(law's rate as a count, mode): the factor on London's prices}, by the study's price elasticity."""
    sizes = data["design"]["duty"]
    other, power = sizes["other_costs"]["value"], sizes["price_elasticity"]["value"]
    found = {}
    for rate in sorted({row["value"] for row in data["tables"]["duty"]}):
        for mode, duty in ((1, rate + sizes["points"]), (2, 0)):
            found[raw(rate), mode] = raw(round(((duty + other) / (rate + other)) ** power, 5))
    return found


# --- checks ----------------------------------------------------------------------------------------------------
def cited(node, path="pack"):
    """Every dictionary in the pack that states something from a source: (where, dictionary)."""
    if isinstance(node, dict):
        if "source" in node or node.get("basis") == "sourced":
            yield path, node
        for key, value in node.items():
            yield from cited(value, f"{path}.{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from cited(value, f"{path}[{index}]")


def strings(node, path="pack"):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from strings(value, f"{path}.{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from strings(value, f"{path}[{index}]")


def bad_text(text):
    # A dollar sign opens a nested key in the game's text and breaks the line it stands in.
    return any(mark in text for mark in ("$", '"', "\n", "["))


def five_decimals(number):
    return abs(float(number) - float(literal(number))) <= 1e-9


def problems(data):
    """Everything wrong with the pack, as sentences. An empty list means it may be built."""
    found = []
    for where, text in strings(data):
        if not text.isascii():
            found.append(f"{where}: not ASCII")
    for where, node in cited(data):
        if node.get("source") not in data["sources"]:
            found.append(f"{where}: source {node.get('source')!r} is not in the list of sources")
        if not node.get("quote"):
            found.append(f"{where}: no quotation from the source")
    for key, source in data["sources"].items():
        if not source.get("title") or not source.get("url", "").startswith(("https://", "http://")):
            found.append(f"sources.{key}: needs a title and a link")
    used = {node["source"] for _, node in cited(data) if "source" in node}
    found += [f"sources.{key}: nothing rests on it" for key in sorted(set(data["sources"]) - used)]
    entries, steps, design = data["entries"], data["steps"], data["design"]
    if sorted(entry["slot"] for entry in entries) != list(range(len(entries))):
        found.append("entries: slots must run from 0 without a gap")
    keys = {entry["key"]: entry for entry in entries}
    if len(keys) != len(entries):
        found.append("entries: a key is used twice")
    ids = [t["id"] for entry in entries for t in entry.get("tranches", [])]
    if sorted(ids) != list(range(len(ids))):
        found.append("tranches: ids must run from 0 without a gap")
    for entry in entries:
        where, kind = f"entries.{entry['key']}", entry["kind"]
        if kind not in KINDS or entry["tag"] not in data["ledgers"]:
            found.append(f"{where}: kind {kind!r} or tag {entry['tag']!r}")
            continue
        if len(entry["name"]) > NAME_MAX or bad_text(entry["name"]):
            found.append(f"{where}: the name is longer than {NAME_MAX} characters or carries a character the text files cannot")
        if (entry.get("rule") in RULES) != (kind == "rule"):
            found.append(f"{where}: a rule names which rule it is, and nothing else does")
        for part in ("pays", "earns"):
            rows = entry.get(part, [])
            years = [row["year"] for row in rows]
            if years != sorted(set(years)):
                found.append(f"{where}.{part}: years out of order")
            for row in rows:
                if row.get("basis") not in BASES or not row["value"] > 0 or not five_decimals(row["value"]):
                    found.append(f"{where}.{part}.{row['year']}: needs a basis and a sum above zero with at most five decimals")
                if entry.get("ends") and row["year"] > entry["ends"]:
                    found.append(f"{where}.{part}.{row['year']}: after the entry has ended")
        if kind == "stake" and entry.get("earns") or kind == "guarantee" and entry.get("pays"):
            found.append(f"{where}: a stake pays and a guarantee earns")
        if kind in ("guarantee", "support") and not entry.get("ends"):
            found.append(f"{where}: needs the year it ends in")
        # What a payment is for is the pack's own sentence: the first year's sum, that year, the sum of all, the last year.
        costs = bool(entry.get("pays")) and kind in ("stake", "support")
        words = entry.get("paying", "")
        if costs != bool(words) or words and ("{all}" not in words or bad_text(words) or set(re.findall(r"\{(\w*)\}", words)) - {"first", "year", "all", "last"}):
            found.append(f"{where}.paying: a sentence with {{all}} for what costs money, and for nothing else")
        renamed = entry.get("renamed", [])
        if [row["from"] for row in renamed] != sorted(row["from"] for row in renamed) or any(len(row["name"]) > NAME_MAX or bad_text(row["name"]) for row in renamed):
            found.append(f"{where}.renamed: out of order, or a name that is too long or carries a character the text files cannot")
        if bool(entry.get("owed")) != ("share" in entry):
            found.append(f"{where}: a guarantee that can be called needs both the share it is called on and what is owed")
        dates = [day(t["record"]) for t in entry.get("tranches", [])]
        if dates != sorted(dates):
            found.append(f"{where}.tranches: out of order")
        for tranche in entry.get("tranches", []):
            at = f"{where}.tranches.{tranche['key']}"
            if [row["after"] for row in tranche["sums"]] != list(range(len(tranche["sums"]))):
                found.append(f"{at}: the sums run from the day of the sale, one a year")
            if "dated" not in tranche or any(row.get("basis") not in BASES for row in tranche["sums"]):
                found.append(f"{at}: needs a source for its day and a basis for each sum")
            if not sum(row["value"] for row in tranche["sums"]) > 0 and not tranche.get("fixed"):
                found.append(f"{at}: a sale brings something")
        if entry.get("holding") and len(entry["holding"]) != len(entry["tranches"]):
            found.append(f"{where}.holding: one line for each sale still to come")
        for row in entry.get("holding", []):
            if len(row["words"]) > NAME_MAX or bad_text(row["words"]):
                found.append(f"{where}.holding: {row['words']!r} is too long or carries a character the text files cannot")
        if entry.get("after_sale") and entry["after_sale"] not in {t["key"] for e in entries for t in e.get("tranches", [])}:
            found.append(f"{where}.after_sale: no such sale")
        modes = [mode["key"] for mode in entry.get("modes", [])]
        if len(set(modes)) != len(modes):
            found.append(f"{where}.modes: a mode is named twice")
        for mode in entry.get("modes", []):
            if len(mode["name"]) > NAME_MAX or bad_text(mode["name"]):
                found.append(f"{where}.modes.{mode['key']}: the name is too long or carries a character the text files cannot")
            if kind == "fund" and (set(mode["weights"]) - set(FUND_ASSETS) or sum(mode["weights"].values()) > 1):
                found.append(f"{where}.modes.{mode['key']}: weights are shares of the fund in {', '.join(FUND_ASSETS)}")
    named = [step["key"] for step in steps]
    if len(set(named)) != len(named) or set(named) != set(design["political_power"]):
        found.append("steps: a key is used twice, or design.political_power does not list exactly these steps")
    for step in steps:
        where, action = f"steps.{step['key']}", step["action"]
        entry = keys.get(step["entry"])
        if action not in ACTIONS or (entry is None) != (action == "steady"):
            found.append(f"{where}: action {action!r} on {step['entry']!r}")
            continue
        fits = {"take": ("stake", "guarantee", "support", "rule", "fund"), "refuse": ("stake", "guarantee"), "sell": ("stake", "guarantee"),
                "end": ("rule",), "mode": ("rule", "fund"), "draw": ("fund",)}
        if entry and entry["kind"] not in fits[action]:
            found.append(f"{where}: a {entry['kind']} has no {action}")
        if action == "take" and entry.get("held"):
            found.append(f"{where}: {step['entry']} is held from the start")
        if action == "sell" and step.get("arg") not in {t["key"] for t in entry.get("tranches", [])}:
            found.append(f"{where}: no such sale")
        if action == "mode" and step.get("arg") not in {mode["key"] for mode in entry.get("modes", [])}:
            found.append(f"{where}: no such mode")
        start, record, closes = (day(step[key]) if step.get(key) else None for key in ("from", "record", "closes"))
        if record and record < start or closes and closes < (record or start):
            found.append(f"{where}: its days are out of order")
        if step.get("record_words") and (not record or bad_text(step["record_words"])):
            found.append(f"{where}.record_words: only for a step of the record, and without a character the text files cannot carry")
        if record and "dated" not in step:
            found.append(f"{where}: a step of the record needs a source for its day")
        if action == "sell" and record != day(next(t for t in entry["tranches"] if t["key"] == step["arg"])["record"]):
            found.append(f"{where}: the record's day is not that of the sale")
        if not isinstance(design["political_power"].get(step["key"]), int):
            found.append(f"design.political_power.{step['key']}: a whole number")
        title, desc = step["text"]["title"], step["text"]["desc"]
        if len(title) > TITLE_MAX or len(desc.split()) > DESC_MAX or len(step["line"]) > LINE_MAX:
            found.append(f"{where}: title over {TITLE_MAX} or line over {LINE_MAX} characters, or text over {DESC_MAX} words")
        if any(bad_text(text) for text in (title, desc, step["line"])):
            found.append(f"{where}: a character the text files cannot carry")
    for entry in entries:
        takes = [step for step in steps if step["entry"] == entry["key"] and step["action"] == "take"]
        if len(takes) != (0 if entry.get("held") else 1):
            found.append(f"entries.{entry['key']}: one step takes it, or none if it is held from the start")
        sales = [step["arg"] for step in steps if step["entry"] == entry["key"] and step["action"] == "sell"]
        if sales != [t["key"] for t in entry.get("tranches", [])]:
            found.append(f"entries.{entry['key']}: each sale needs its step, in order")
        if takes and takes[0].get("closes") and entry["key"] not in design["let_go"]:
            found.append(f"design.let_go: nothing for {entry['key']}, which can lapse")
        if entry.get("ends") and entry["key"] not in design["ends"]:
            found.append(f"design.ends: no line for {entry['key']}")
    for key, row in design["effects"].items():
        if key not in keys or row["while"] not in ("held", "ended") or set(row["modifiers"]) - set(MODIFIERS):
            found.append(f"design.effects.{key}: no such entry, or a modifier this ledger may not use")
    for key, row in design["let_go"].items():
        refused = any(step["entry"] == key and step["action"] == "refuse" for step in steps)
        if key not in keys or refused == ("line" in row):
            found.append(f"design.let_go.{key}: a line for what lapses without a step to refuse it, and only for that")
    for lines in ([row["line"] for row in design["let_go"].values() if "line" in row], design["ends"].values(), [design["call"]["line"]]):
        found += [f"design: {line!r} is longer than {LINE_MAX} characters or cannot be printed" for line in lines if len(line) > LINE_MAX or bad_text(line)]
    for key, effect in design["tree"].items():
        if key != "note" and (key not in named or effect not in TREE):
            found.append(f"design.tree.{key}: no such step, or not a step of the tree")
    for table in ("margin", "duty"):
        rows = data["tables"][table]
        dates = [day(row["from"]) for row in rows]
        if dates != sorted(dates) or dates[0] > dt.date(FIRST_YEAR, 5, 23):
            found.append(f"tables.{table}: out of order, or it begins after the campaign")
    if sorted(data["rates"]["usd_per_gbp"]) != [str(year) for year in range(FIRST_YEAR, LAST_YEAR + 1)]:
        found.append("rates: one rate for every year")
    # The market's own charge on a purchase in London is the stamp duty: the two tables must agree.
    ours = {row["from"]: row["value"] for row in data["tables"]["duty"]}
    theirs = {row["from"]: row["buy_percent"] for row in market().catalog["venues"]["london"]["fees"] if row["from"] >= min(ours)}
    if ours != theirs:
        found.append(f"tables.duty: not the rates the market charges in London: {sorted(set(ours.items()) ^ set(theirs.items()))}")
    return found


# --- the twin --------------------------------------------------------------------------------------------------
class Ledger:
    """One country's ledger. Every number is a count of hundred-thousandths, as in the game.

    quotes and levels are the market's: {slot: count}; passing and queued are its queue, where a shock waits for
    Monday (cwic_stock_next_add, cwic_stock_next_mult). now is the game's day number. ideas holds the market's two
    warnings; events is what a step does outside the ledger, in order: shocks, stability, the focus tree, the
    corporations' timer. lines is what the script writes to the log (CWIC_STATE)."""

    def __init__(self, pack, tag, money, now, year, carry=0, quotes=None, levels=None):
        self.pack, self.tag = pack, tag
        self.entries = pack.of(tag)
        count, sales = len(pack.entries), len(pack.tranches)
        self.state, self.since, self.until, self.unpaid, self.sold, self.mode, self.mode_year = ([0] * count for _ in range(7))
        self.tr_year, self.tr_ratio = [0] * sales, [0] * sales
        self.notes, self.note_years = [0] * NOTES, [0] * NOTES
        self.paid = self.received = self.c_paid = self.c_received = 0
        self.y_year = self.y_paid = self.y_received = 0
        self.money, self.carry, self.trade_held, self.owed = money, carry, 0, 0
        self.quotes, self.levels = quotes if quotes is not None else {}, levels if levels is not None else {}
        self.passing, self.queued = {}, {}      # {slot: the sum of the passing moves}, {slot: the lasting ones as a factor}
        self.now, self.k = now, raw(20)
        self.ideas, self.events, self.lines, self.timer = set(), [], [], 0
        self.duty_factor = 0
        self.swing = self.fee_buy = self.fee_sell = None         # None: the record's own
        self.margin = self.board = self.duty = self.law = 0      # what the header shows
        self.fund = Fund(self) if any(entry.kind == "fund" for entry in self.entries) else None
        self.open(year)

    # --- money -----------------------------------------------------------------------------------------------
    def free(self):
        """The treasury less the cash the economy holds for trade bills, as cwic_fin_free_cash reads it."""
        return self.money - self.trade_held

    def pay(self, amount):
        """Million dollars that are either paid now or not at all."""
        need = fp.subtract(fp.multiply(amount, self.k), self.carry)
        whole = 0
        if need > 0:
            part = fp.mod(need, ONE)
            whole = need - part + (ONE if part > 0 else 0)
        cash = fp.divide(whole, 1000 * ONE)
        if whole > 0 and not (self.free() > 0 and cash <= self.free()):
            return False
        self.money -= cash
        self.carry = whole - need
        self.paid += amount
        self.c_paid += amount
        return True

    def charge(self, amount):
        """Million dollars the state owes: what free cash covers at once, the rest as cwic_fin_owed."""
        self.owed += fp.divide(fp.multiply(amount, self.k), 1000 * ONE)
        take = min(self.owed, self.free())
        if self.owed > 0 and take > 0:
            self.money -= take
            self.owed -= take
        self.paid += amount
        self.c_paid += amount

    def credit(self, amount):
        """Million dollars to the treasury, in whole thousandths; the fraction waits in the carry."""
        self.credit_thousandths(fp.multiply(amount, self.k))
        self.received += amount
        self.c_received += amount

    def credit_thousandths(self, amount):
        need = fp.add(amount, self.carry)
        part = fp.mod(need, ONE)
        if need - part > 0:
            self.money += fp.divide(need - part, 1000 * ONE)
        self.carry = part

    # --- the journal and the log --------------------------------------------------------------------------------
    def note(self, code, year):
        self.notes = [code * ONE, *self.notes[:-1]]
        self.note_years = [year * ONE, *self.note_years[:-1]]

    def line(self, kind, year, code):
        self.lines.append([kind, year * ONE, code * ONE, self.in_force() * ONE, self.paid, self.received, self.owed, self.carry, self.money])

    # --- the market's queue ---------------------------------------------------------------------------------------
    def shock(self, event):
        """A passing and a lasting move of prices, of a host's quoted listings or of one (cwic_stock_content_queue_shock)."""
        self.events.append(event)
        passing, lasting = event[-2:]
        for slot in host_slots(self.tag) if event[0] == "host" else [event[1] - 1]:
            if self.quotes.get(slot, 0) > 0:
                self.passing[slot] = fp.add(self.passing.get(slot, 0), passing)
                self.queued[slot] = fp.clamp(fp.multiply(self.queued.get(slot, ONE), fp.add(lasting, ONE)), raw("0.0025"), raw("400"))

    # --- opening the book ---------------------------------------------------------------------------------------
    def open(self, year):
        """What the state has held from the start, and the steps of the record before the first day."""
        for entry in self.entries:
            if entry.held:
                self.state[entry.slot] = HELD * ONE
        if self.tag == "ENG":
            self.duty_factor = ONE
        self.record_steps(year, silent=True)
        for entry in self.entries:
            if self.state[entry.slot] == HELD * ONE and 0 < entry.ends < year:
                self.state[entry.slot], self.until[entry.slot] = ENDED * ONE, entry.ends * ONE
        self.market_rules()

    # --- days ---------------------------------------------------------------------------------------------------
    def day(self, year, ai):
        if ai:
            self.record_steps(year)
        self.lapses(year)
        self.market_rules()

    def record_steps(self, year, silent=False):
        for step in self.pack.record_steps(self.tag):
            if self.now >= game_day(step.record) and self.may(step):
                self.do(step, step.record.year if silent else year, silent)

    def may(self, step):
        """What the step asks of the ledger; its days are the decision's own business."""
        state = self.state[step.slot]
        if step.action in ("take", "refuse"):
            after = step.entry.after_sale
            if after and self.tr_year[next(t.id for t in self.pack.tranches if t.key == after)] == 0:
                return False
            return state == NONE * ONE
        if step.action == "sell":
            return state in (HELD * ONE, ENDED * ONE) and self.sold[step.slot] == step.tranche.index * ONE
        if step.action == "end":
            return state == HELD * ONE
        if step.action == "mode":
            return state == HELD * ONE and self.mode[step.slot] != step.arg * ONE
        if step.action == "steady":
            return bool(self.ideas)
        return state == HELD * ONE and not self.fund.drawing

    def lapses(self, year):
        for entry, last in self.pack.closing(self.tag):
            if self.state[entry.slot] == NONE * ONE and self.now > game_day(last):
                after = entry.after_sale
                if after and self.tr_year[next(t.id for t in self.pack.tranches if t.key == after)] == 0:
                    continue
                self.let_go(entry, year)
                self.note(LAPSED_NOTE + entry.slot, year)
                self.line("lapse", year, LAPSED_NOTE + entry.slot)

    # --- steps ------------------------------------------------------------------------------------------------
    def do(self, step, year, silent=False):
        """A decision of the player, or a step of the record. Returns whether it was carried out."""
        if not self.may(step):
            return False
        slot = step.slot
        if step.action == "take":
            self.state[slot], self.since[slot] = HELD * ONE, year * ONE
            if step.entry.kind == "fund":
                self.fund.begin(silent)
        elif step.action == "refuse":
            self.let_go(step.entry, year)
        elif step.action == "sell":
            self.sell(step.entry, step.tranche, year, silent)
        elif step.action == "end":
            self.state[slot], self.until[slot] = ENDED * ONE, year * ONE
        elif step.action == "mode":
            self.mode[slot], self.mode_year[slot] = step.arg * ONE, year * ONE
        elif step.action == "steady":
            self.steady()
        else:
            self.fund.drawing = True
        self.note(step.id + 1, year)
        if not silent:
            if step.tree:
                self.events.append(("tree", step.tree))
            self.market_rules()
            self.line("step", year, step.id)
        return True

    def let_go(self, entry, year):
        self.state[entry.slot], self.until[entry.slot] = REFUSED * ONE, year * ONE
        row = self.pack.design["let_go"][entry.key]
        if "stability" in row:
            self.events.append(("stability", raw(row["stability"])))
        if "host_passing" in row:
            self.shock(("host", raw(row["host_passing"]), 0))
        if "share_lasting" in row:
            self.shock(("asset", entry.share + 1, 0, raw(row["share_lasting"])))
        if "months" in row:
            self.events.append(("corporation", row["corporation"], row["months"] * ONE))
            self.timer = min(self.timer + row["months"] * ONE, 120 * ONE)

    def ratio(self, tranche, silent=False):
        """The share of the record's sum a sale brings today."""
        value = ONE
        quote = self.quotes.get(tranche.asset, 0)
        if not silent and quote > 0 and tranche.level > 0:
            value = fp.divide(quote, tranche.level)
            if self.duty_factor > 0:                            # prices moved by the state's own duty do not count
                value = fp.divide(fp.multiply(value, self.queued.get(tranche.asset, ONE)), self.duty_factor)
            bounds = self.pack.design["ratio"]
            value = fp.clamp(value, raw(bounds["lowest"]), raw(bounds["highest"]))
        return max(0, fp.subtract(fp.multiply(value, tranche.slope), tranche.less))

    def sell(self, entry, tranche, year, silent):
        self.tr_ratio[tranche.id] = self.ratio(tranche, silent)
        self.tr_year[tranche.id] = year * ONE
        self.sold[entry.slot] += ONE
        if tranche.last and entry.kind == "stake":
            self.state[entry.slot], self.until[entry.slot] = ENDED * ONE, year * ONE
        if not silent:
            self.instalment(tranche, 0)

    def instalment(self, tranche, after):
        amount = fp.multiply(tranche.sums.get(after, 0), self.tr_ratio[tranche.id])
        if amount > 0:
            self.credit(amount)
        elif amount < 0:
            self.charge(-amount)

    def steady(self):
        size = self.pack.design["steady"]
        if "cwic_stock_financial_panic" in self.ideas:
            self.ideas = {"cwic_stock_market_tremor"}
        else:
            self.ideas = set()
        self.shock(("host", raw(size["passing"]), 0))

    # --- the rules of the market ------------------------------------------------------------------------------
    def market_rules(self):
        swing, buy, sell = ONE, None, None
        if self.tag == "USA":
            size, slot = self.pack.design["margin"], self.pack.by_key["margin"].slot
            self.board = self.margin = in_table(self.pack.board, self.now)
            if self.mode[slot] != 0:
                points = size["points"] * ONE
                self.margin = fp.clamp(self.board + (points if self.mode[slot] == ONE else -points), size["lowest"] * ONE, size["highest"] * ONE)
            swing = fp.add(ONE, fp.multiply(self.board - self.margin, raw(size["swing_per_point"])))
            fixed = self.pack.by_key["commissions"]
            ended = game_day(self.pack.step["end_commissions"].record)
            if self.state[fixed.slot] == ENDED * ONE and self.now < ended:
                buy = sell = raw(fixed.node["rates"]["free"])
            elif self.state[fixed.slot] == HELD * ONE and self.now >= ended:
                buy = sell = raw(fixed.node["rates"]["fixed"])
        elif self.tag == "ENG":
            slot = self.pack.by_key["stamp_duty"].slot
            self.law = self.duty = in_table(self.pack.law, self.now)
            factor = ONE
            mode = self.mode[slot] // ONE
            if mode:
                self.duty = self.law + self.pack.design["duty"]["points"] * ONE if mode == 1 else 0
                buy, sell = fp.divide(self.duty, 100 * ONE), 0
                factor = self.pack.duty_factor[self.law, mode]
            if factor != self.duty_factor:
                self.shock(("host", 0, fp.subtract(fp.divide(factor, self.duty_factor), ONE)))
                self.duty_factor = factor
            if (self.state[self.pack.by_key["exchange_control"].slot] == HELD * ONE
                    and self.now >= game_day(self.pack.step["end_exchange_control"].record)):
                swing = raw(self.pack.design["control_kept_swing"])
        self.swing = None if swing == ONE else swing
        self.fee_buy, self.fee_sell = buy, sell

    # --- the yearly settlement ----------------------------------------------------------------------------------
    def settle(self, year):
        """Run in January of year + 1 for the year that has ended."""
        for entry in self.entries:
            slot = entry.slot
            if self.state[slot] != HELD * ONE:
                continue
            paid, received = entry.flow(year)
            if entry.rule == "duty" and self.mode[slot] != 0:
                first, later, none = self.pack.duty_flow[min(max(year, FIRST_YEAR), LAST_YEAR)]
                change = none if self.mode[slot] == 2 * ONE else first if self.mode_year[slot] == year * ONE else later
                paid, received = max(-change, 0), max(change, 0)
            if entry.kind == "stake":
                self.unpaid[slot] = 0
                if paid > 0 and not self.pay(paid):
                    self.unpaid[slot] = ONE
            elif entry.kind == "guarantee" and self.called(entry, year):
                self.state[slot], self.until[slot] = CALLED * ONE, year * ONE
                self.charge(self.owes(entry, year))
                self.note(CALLED_NOTE + slot, year)
            elif entry.kind != "fund":
                if paid > 0:
                    self.charge(paid)
                if received > 0:
                    self.credit(received)
            if self.state[slot] == HELD * ONE and 0 < entry.ends <= year:
                self.state[slot], self.until[slot] = ENDED * ONE, year * ONE
                self.note(ENDED_NOTE + slot, year)
        for tranche in self.pack.tranches:
            sold = self.tr_year[tranche.id]
            if 0 < sold < year * ONE:
                self.instalment(tranche, year - sold // ONE)
        if self.fund and self.fund.set_up:
            self.fund.settle()
        self.y_year, self.y_paid, self.y_received = year * ONE, self.c_paid, self.c_received
        self.c_paid = self.c_received = 0
        self.line("settle", year, -1)

    def owes(self, entry, year):
        value = 0
        for first, amount in entry.owed:
            if year >= first:
                value = amount
        return value

    def called(self, entry, year):
        if not entry.owed or self.owes(entry, year) <= 0:
            return False
        mark = fp.multiply(self.levels.get(entry.share, 0), raw(self.pack.design["call"]["mark"]))
        return 0 < self.quotes.get(entry.share, 0) < mark

    # --- what the country gets -------------------------------------------------------------------------------------
    def giving(self):
        return [entry for entry in self.entries
                if entry.effects and self.state[entry.slot] == entry.when * ONE and self.unpaid[entry.slot] == 0]

    def effects(self):
        total = dict.fromkeys(MODIFIERS, 0)
        for entry in self.giving():
            for token, value in entry.effects.items():
                total[token] += value
        return total

    def in_force(self):
        return sum(1 for state in self.state if state == HELD * ONE)


class Fund:
    """The state fund: cash in thousandths of a treasury unit, and the shares its managers hold
    (engine_reference.Portfolio, the book CWIC_Stock_Market_Orders.txt keeps)."""

    def __init__(self, ledger):
        self.ledger = ledger
        self.sizes = ledger.pack.design["fund"]
        self.entry = next(entry for entry in ledger.entries if entry.kind == "fund")
        slots = [market().assets[key]["slot"] for key in FUND_ASSETS]
        self.slots = slots
        self.weights = [[raw(mode["weights"].get(key, 0)) for key in FUND_ASSETS] for mode in self.entry.modes]
        self.book = er.Portfolio(0, max(row["slot"] for row in market().assets.values()) + 1)
        self.set_up = self.filling = self.drawing = False
        self.dealt_week = None
        self.income = 0                 # the month's gross revenue, in treasury units (display_income)
        self.gdp = 0                    # in treasury units
        self.rates = {}                 # {(slot, is a purchase): the venue's charge}
        self.room = {}                  # {slot: lots the asset's own cap leaves to this fund, those it holds included}; none: no cap known
        self.interest = 0               # what the fund has earned in interest so far
        self.shut, self.in_default = set(), False

    def begin(self, silent):
        self.set_up = True
        self.filling = silent           # a campaign that begins after the founding finds the fund at its cap

    def limit(self):
        """The most the fund may hold, cash and shares at cost, in thousandths: a tenth of the national product."""
        return fp.multiply(self.gdp, 100 * ONE) if self.gdp > 0 else 0

    def order(self, slot, lots, k):
        code, _ = self.book.order(slot, lots, self.ledger.quotes.get(slot, 0), self.rates.get((slot, lots > 0), 0), k, self.limit(),
                                  self.room.get(slot), self.book.lots[slot], slot not in self.shut, self.in_default)
        return code in (er.BOUGHT, er.SOLD)

    def unit(self, slot, k):
        return fp.multiply(fp.divide(self.ledger.quotes.get(slot, 0), 100 * ONE), k)

    def most(self, unit):
        """The most lots one order may carry at this price."""
        return min(er.LARGEST_ORDER, fp.divide(er.LARGEST_GROSS, unit) // ONE)

    def week(self, week, k):
        """The close of a week. k is the week's scale: the market's own, not the ledger's."""
        if not self.set_up:
            return
        if self.filling and self.limit() > 0:
            self.book.cash, self.filling = self.limit(), False
        if k <= 0:
            return
        told = self.drawing or week % self.sizes["quarter_weeks"] == 0
        if self.drawing:
            self.draw(week, k)
        if week % self.sizes["quarter_weeks"] == 0:
            self.deal(week, k)
        if told:
            self.ledger.lines.append(["fund", week * ONE, self.book.cash, self.book.cost_total, self.value(k), self.ledger.money])

    def value(self, k):
        return sum(fp.multiply(self.unit(slot, k), lots * ONE) for slot, lots in enumerate(self.book.lots) if lots)

    def deal(self, week, k):
        """Sales first, then purchases, each only where a basket is out of its band."""
        total = fp.add(self.value(k), self.book.cash)
        band = fp.multiply(total, raw(self.sizes["band"]))
        weights = self.weights[self.ledger.mode[self.entry.slot] // ONE]
        for buying in (False, True):
            for slot, weight in zip(self.slots, weights):
                unit = self.unit(slot, k)
                if unit <= 0:
                    continue
                gap = fp.subtract(fp.multiply(total, weight), fp.multiply(unit, self.book.lots[slot] * ONE))
                if not buying:
                    gap = -gap
                if gap <= band:
                    continue
                if buying:
                    share = raw(self.sizes["order_share"])
                    gap = min(gap, fp.multiply(self.book.cash, share), fp.multiply(fp.subtract(self.limit(), self.book.cost_total), share))
                    if gap <= 0:
                        continue
                lots = min(fp.divide(gap, unit) // ONE, self.most(unit))
                if not buying:
                    lots = min(lots, self.book.lots[slot])
                elif self.room.get(slot) is not None:
                    lots = min(lots, self.room[slot] - self.book.lots[slot])
                if lots >= 1 and self.order(slot, lots if buying else -lots, k):
                    self.dealt_week = week

    def draw(self, week, k):
        """A quarter of the cash, and a quarter of every holding sold, go to the treasury."""
        share = raw(self.sizes["draw"])
        before = self.book.cash
        for slot in self.slots:
            unit = self.unit(slot, k)
            if unit <= 0:
                continue
            lots = min(fp.multiply(self.book.lots[slot] * ONE, share) // ONE, self.most(unit))
            if lots >= 1 and self.order(slot, -lots, k):
                self.dealt_week = week
        amount = fp.add(fp.multiply(before, share), fp.subtract(self.book.cash, before))
        if amount > 0:
            self.book.cash = fp.subtract(self.book.cash, amount)
            self.ledger.credit_thousandths(amount)
            million = fp.divide(amount, self.ledger.k)
            self.ledger.received += million
            self.ledger.c_received += million
        self.drawing = False

    def settle(self):
        """January: the year's interest on the cash, and a part of the year's revenue."""
        gain = fp.multiply(self.book.cash, raw(self.sizes["interest"]["value"]))
        self.book.cash = fp.add(self.book.cash, gain)
        self.interest += gain
        due = fp.multiply(self.income, raw(self.sizes["pay_in"]["value"] * 12 * 1000))
        due = min(due, fp.multiply(fp.multiply(self.ledger.free(), raw(self.sizes["pay_in_of_cash"])), 1000 * ONE),
                  fp.subtract(fp.subtract(self.limit(), self.book.cash), self.book.cost_total))
        due -= fp.mod(due, ONE)
        if due > 0:
            self.ledger.money -= fp.divide(due, 1000 * ONE)
            self.book.cash = fp.add(self.book.cash, due)
            million = fp.divide(due, self.ledger.k)
            self.ledger.paid += million
            self.ledger.c_paid += million


# --- the record's course ----------------------------------------------------------------------------------------
def at_record(pack, date):
    """{slot: the record's level that day} for every listing a sale or a guarantee looks at."""
    names = {t.node["asset"] for t in pack.tranches} | {entry.node["share"] for entry in pack.entries if entry.share is not None}
    found = {}
    for name in names:
        listing = next(row for row in market().catalog["listings"] if row["asset"] == name)
        if listing["from"] <= date.isoformat():
            found[market().assets[name]["slot"]] = record_level(name, date)
    return found


def historical_course(pack, tag, k=20, money=1000):
    """The twin on the record's course, with prices that never leave it: (ledger, one line a year)."""
    first = dt.date(1949, 5, 23)
    ledger = Ledger(pack, tag, raw(money), game_day(first), first.year)
    ledger.k = raw(k)
    lines = []
    days = sorted({step.record for step in pack.record_steps(tag)} | {last + dt.timedelta(1) for _, last in pack.closing(tag)}
                  | {dt.date(year, 1, 1) for year in range(1950, LAST_YEAR + 1)})
    for date in days:
        ledger.now = game_day(date)
        prices = at_record(pack, date)
        ledger.quotes.update(prices)
        ledger.levels.update(prices)
        if date.month == 1 and date.day == 1:
            before = len(ledger.events)
            ledger.settle(date.year - 1)
            lines.append((date.year - 1, ledger.in_force(), ledger.y_paid, ledger.y_received, ledger.paid, ledger.received, before))
        ledger.day(date.year, ai=True)
    return ledger, lines


def main():
    data = load()
    found = problems(data)
    for line in found:
        print("PROBLEM", line)
    if found:
        return 1
    pack = Pack(data)
    for tag in data["ledgers"]:
        ledger, lines = historical_course(pack, tag)
        print(f"{tag}: year  in force  paid  received (million dollars)  paid and received to date")
        for year, in_force, y_paid, y_received, paid, received, _ in lines:
            if y_paid or y_received:
                print(f"     {year}  {in_force:>8}  {fp.show(y_paid, 2):>10}  {fp.show(y_received, 2):>10}  {fp.show(paid, 2):>10}  {fp.show(received, 2):>10}")
        print("     outside the ledger:", *(event for event in ledger.events))
        print("     states:", {entry.key: ledger.state[entry.slot] // ONE for entry in ledger.entries})
    return 0


if __name__ == "__main__":
    sys.exit(main())
