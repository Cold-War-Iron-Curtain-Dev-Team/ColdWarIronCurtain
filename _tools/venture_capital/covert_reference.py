"""The covert book: checks on data/covert_book.json and the reference twin of CWIC_Covert_Book.txt.

The book lists enterprises an intelligence service owned (proprietaries) or paid for (conduits). A holding is
opened by a decision from its sourced date, settled once a year and ended by a decision. Sums in the book are
million dollars of the day; the treasury is paid and credited in thousandths of a treasury unit through the
venture module's carry, so no fraction of a thousandth is lost or made.

Book is the twin: the same steps as the script, in the game's fixed-point arithmetic (fixedpoint.py).
test_covert.py runs the script itself through the offline interpreter and compares every value with it.
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "stock_market"))

import fixedpoint as fp  # noqa: E402

DATA = HERE / "data" / "covert_book.json"
ONE = fp.SCALE
KINDS = ("proprietary", "conduit")
BASES = ("sourced", "derived", "design")
TEXTS = ("open_title", "open_desc", "end_title", "end_desc", "effect")
TITLE_MAX = 40      # characters: a decision's name is one line of the list
DESC_MAX = 75       # words: a decision's text stays a short paragraph
# The modifiers a holding may give, each checked against documentation/modifiers_documentation.md of the game,
# with the words the decision's tooltip uses for it.
MODIFIERS = {
    "operation_cost": "Operation cost",
    "intel_network_gain_factor": "Intel network gain",
    "civilian_intel_factor": "Civilian intelligence",
    "propaganda_mission_factor": "Propaganda missions",
    "boost_ideology_mission_factor": "Boost ideology missions",
    "opinion_gain_monthly_factor": "Opinion gained by improving relations",
    "drift_defence_factor": "Ideology drift defence",
}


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


class Holding:
    def __init__(self, entry, design):
        key = entry["key"]
        self.key, self.slot, self.kind, self.name = key, entry["slot"], entry["kind"], entry["name"]
        self.later = entry.get("later_name")
        self.open_day = day(entry["open"]["date"])
        self.open_usd = raw(entry["open_usd_m"]["value"])
        self.flows = sorted((row["from_year"], raw(row["value"])) for row in entry["yearly_usd_m"])
        self.end_day = max(day(entry["end"]["from"]), self.open_day)
        self.end_usd = raw(entry["end"]["proceeds_usd_m"])
        self.end_sourced = entry["end"]["basis"] == "sourced"
        self.record_end = day(entry["end"]["record"]) if entry["end"].get("record") else None
        self.weight = raw(design["exposure_per_year"][key])
        self.relief = raw(design["exposure_relief_on_end"][key])
        self.sold_on_ban = key in design["sold_on_ban"]["keys"]
        self.effects = {token: raw(value) for token, value in design["effects"][key].items()}
        self.needs_authority = design["needs_authority"][self.kind]
        self.text = entry["text"]
        self.entry = entry

    def flow(self, year):
        """Million dollars in a settled year: above zero the holding pays, below zero it is paid."""
        value = 0
        for first, amount in self.flows:
            if year >= first:
                value = amount
        return value


def holdings(book):
    return sorted((Holding(entry, book["design"]) for entry in book["holdings"]), key=lambda h: h.slot)


def cited(node, path="book"):
    """Every dictionary in the pack that states something from a source: (where, dictionary)."""
    if isinstance(node, dict):
        if "source" in node or node.get("basis") in ("sourced", "derived"):
            yield path, node
        for key, value in node.items():
            yield from cited(value, f"{path}.{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from cited(value, f"{path}[{index}]")


def strings(node, path="book"):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from strings(value, f"{path}.{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from strings(value, f"{path}[{index}]")


def problems(book):
    """Everything wrong with the pack, as sentences. An empty list means it may be built."""
    found = []
    for where, text in strings(book):
        if not text.isascii():
            found.append(f"{where}: not ASCII")
    for where, node in cited(book):
        if node.get("source") not in book["sources"]:
            found.append(f"{where}: source {node.get('source')!r} is not in the list of sources")
        if not node.get("quote"):
            found.append(f"{where}: no quotation from the source")
    for key, source in book["sources"].items():
        if not source.get("title") or not source.get("url", "").startswith("https://"):
            found.append(f"sources.{key}: needs a title and a link")
    entries = book["holdings"]
    if sorted(entry["slot"] for entry in entries) != list(range(len(entries))):
        found.append("holdings: slots must run from 0 without a gap")
    if len({entry["key"] for entry in entries}) != len(entries):
        found.append("holdings: a key is used twice")
    design = book["design"]
    for entry in entries:
        key = entry["key"]
        where = f"holdings.{key}"
        if entry["kind"] not in KINDS:
            found.append(f"{where}: kind {entry['kind']!r}")
        for part in ("open_usd_m", "end"):
            if entry[part].get("basis") not in BASES:
                found.append(f"{where}.{part}: basis must be one of {BASES}")
        years = [row["from_year"] for row in entry["yearly_usd_m"]]
        if years != sorted(set(years)):
            found.append(f"{where}: yearly rows out of order")
        for row in entry["yearly_usd_m"]:
            if row.get("basis") not in BASES:
                found.append(f"{where}: a yearly row has no basis")
            if row["from_year"] <= day(entry["open"]["date"]).year:
                found.append(f"{where}: a yearly row starts before the first full year")
        for number in [entry["open_usd_m"]["value"], entry["end"]["proceeds_usd_m"]] + [r["value"] for r in entry["yearly_usd_m"]]:
            if abs(float(number) - float(literal(number))) > 1e-9:
                found.append(f"{where}: {number} has more than five decimals")
        if entry["open_usd_m"]["value"] < 0 or entry["end"]["proceeds_usd_m"] < 0:
            found.append(f"{where}: a sum to open or from a sale cannot be below zero")
        for table in ("exposure_per_year", "exposure_relief_on_end", "effects"):
            if key not in design[table]:
                found.append(f"design.{table}: no entry for {key}")
        for token in design["effects"].get(key, {}):
            if token not in MODIFIERS:
                found.append(f"design.effects.{key}: {token} is not a modifier this book may use")
        if set(entry["text"]) != set(TEXTS):
            found.append(f"{where}.text: needs exactly {TEXTS}")
        for name, text in entry["text"].items():
            # A dollar sign opens a nested key in the game's text and breaks the line it stands in.
            if "$" in text or '"' in text or "\n" in text or "[" in text:
                found.append(f"{where}.text.{name}: a character the text files cannot carry")
            if name.endswith("title") and len(text) > TITLE_MAX:
                found.append(f"{where}.text.{name}: longer than {TITLE_MAX} characters")
            if name.endswith("desc") and len(text.split()) > DESC_MAX:
                found.append(f"{where}.text.{name}: longer than {DESC_MAX} words")
    for key in design["sold_on_ban"]["keys"]:
        if key not in {entry["key"] for entry in entries}:
            found.append(f"design.sold_on_ban: {key} is no holding")
    rules = book["rules"]
    if not rules["retain_from_year"] < rules["return_from_year"]:
        found.append("rules: profits are kept before they are returned")
    return found


def tag(book):
    return book["service"]["tag"]


def decay(book):
    return raw(book["design"]["exposure_decay_per_year"]["value"])


class Book:
    """One country's covert book. Every number is a count of hundred-thousandths, as in the game."""

    def __init__(self, book, money, carry=0, exposure=0):
        self.holdings = holdings(book)
        count = len(self.holdings)
        self.state, self.since, self.unpaid = [0] * count, [0] * count, [0] * count
        self.retained = self.paid = self.returned = 0
        self.money, self.carry, self.exposure = money, carry, exposure
        self.retain_from, self.return_from = book["rules"]["retain_from_year"], book["rules"]["return_from_year"]
        self.decay = decay(book)

    # --- money -----------------------------------------------------------------------------------------------
    def due(self, amount, k):
        """(need in thousandths after the carry, whole thousandths the treasury pays) for a sum in million dollars."""
        need = fp.subtract(fp.multiply(amount, k), self.carry)
        whole = 0
        if need > 0:
            part = fp.mod(need, ONE)
            whole = need - part + (ONE if part > 0 else 0)
        return need, whole

    def can_pay(self, amount, k):
        """The decision's own test. It is never looser than pay(): it asks for one thousandth more."""
        if k <= 0:
            return False
        need = fp.subtract(fp.multiply(amount, k), self.carry)
        cash = fp.divide(need + ONE, 1000 * ONE)
        return need <= 0 or (self.money > 0 and cash <= self.money)

    def pay(self, amount, k):
        need, whole = self.due(amount, k)
        cash = fp.divide(whole, 1000 * ONE)
        if whole > 0 and not (self.money > 0 and cash <= self.money):
            return False
        self.money -= cash
        self.carry = whole - need
        self.paid += amount
        return True

    def credit(self, amount, k):
        """Million dollars to the treasury, in whole thousandths; the fraction waits in the carry."""
        need = fp.add(fp.multiply(amount, k), self.carry)
        part = fp.mod(need, ONE)
        whole = need - part
        if whole > 0:
            self.money += fp.divide(whole, 1000 * ONE)
        self.carry = part
        self.returned += amount

    def receive(self, amount, year, k):
        """A profit or the proceeds of a sale, by the rule of the year: kept in the book or paid to the treasury."""
        if self.retain_from <= year < self.return_from:
            self.retained += amount
        else:
            self.credit(amount, k)

    # --- steps -----------------------------------------------------------------------------------------------
    def open(self, slot, year, k):
        if self.state[slot] != 0 or not self.pay(self.holdings[slot].open_usd, k):
            return False
        self.state[slot], self.since[slot], self.unpaid[slot] = ONE, year * ONE, 0
        return True

    def close(self, slot, year, k, relief=True):
        if self.state[slot] != ONE:
            return False
        holding = self.holdings[slot]
        self.state[slot], self.unpaid[slot] = 2 * ONE, 0
        if holding.end_usd > 0:
            self.receive(holding.end_usd, year, k)
        if relief:
            self.exposure = fp.clamp(self.exposure - holding.relief, 0, 100 * ONE)
        if self.retained > 0 and not self.companies():
            self.credit(self.retained, k)
            self.retained = 0
        return True

    def settle(self, year, k, ban=False, module_decays=False):
        """The yearly pass, run in January of year + 1 for the year that has ended."""
        any_held = False
        for holding in self.holdings:
            slot = holding.slot
            if self.state[slot] != ONE:
                continue
            any_held = True
            flow = holding.flow(year)
            if flow > 0:
                self.receive(flow, year, k)
            elif flow < 0:
                self.unpaid[slot] = 0 if self.pay(-flow, k) else ONE
            self.exposure += holding.weight
            if ban and holding.sold_on_ban:
                self.close(slot, year + 1, k, relief=False)
        if not module_decays:
            self.exposure -= self.decay
        self.exposure = fp.clamp(self.exposure, 0, 100 * ONE)
        return any_held

    # --- what the country gets -------------------------------------------------------------------------------
    def held(self):
        return sum(1 for state in self.state if state == ONE)

    def companies(self):
        return sum(1 for h in self.holdings if h.kind == "proprietary" and self.state[h.slot] == ONE)

    def effects(self):
        total = dict.fromkeys(MODIFIERS, 0)
        for holding in self.holdings:
            if self.state[holding.slot] == ONE and self.unpaid[holding.slot] == 0:
                for token, value in holding.effects.items():
                    total[token] += value
        return total


LEAVE_YEAR, LEAVE_ADDS = 1950, 12                      # the module's event cwic_vc.1 of 1 August 1950
PRESS_YEAR, PRESS_ABOVE, PRESS_TAKES = 1967, 39, 15    # the module's event cwic_vc.5 of 1 March 1967


def course_steps(book):
    """The record as steps, in order: ("settle", year settled, companies banned), ("leave", year),
    ("open", slot, year), ("close", slot, year) and ("press", year).

    Every holding is opened in its year and ended in the year the record ends it; one whose end is not in the
    record stays. The ban of 1975 sells the companies it names at the next settlement. "leave" is the 12 the
    module's event of 1 August 1950 puts on the meter with the President's leave to own companies; "press" is
    the 15 its event of 1 March 1967 takes from a meter above 39.
    """
    listed = holdings(book)
    first = min(h.open_day.year for h in listed)
    ban_year = book["rules"]["return_from_year"]
    for year in range(first, ban_year + 2):
        if year > first:
            yield ("settle", year - 1, year - 1 >= ban_year)
        if year == LEAVE_YEAR:
            yield ("leave", year)
        for holding in listed:
            if holding.open_day.year == year and year < ban_year:
                yield ("open", holding.slot, year)
            if holding.record_end and holding.record_end.year == year:
                yield ("close", holding.slot, year)
        if year == PRESS_YEAR:
            yield ("press", year)


def historical_course(book, k=None, money=None):
    """The twin after the record's course, and one line a year."""
    k = raw(20) if k is None else k
    twin = Book(book, raw(1000) if money is None else money)
    lines = {}
    for step in course_steps(book):
        if step[0] == "settle":
            twin.settle(step[1], k, ban=step[2])
        elif step[0] == "open":
            twin.open(step[1], step[2], k)
        elif step[0] == "close":
            twin.close(step[1], step[2], k)
        elif step[0] == "leave":
            twin.exposure += raw(LEAVE_ADDS)
        elif twin.exposure > raw(PRESS_ABOVE):
            twin.exposure -= raw(PRESS_TAKES)
        year = step[1] + 1 if step[0] == "settle" else step[-1]
        lines[year] = (year, twin.held(), twin.retained, twin.paid, twin.returned, twin.exposure)
    return twin, list(lines.values())


def main():
    book = load()
    found = problems(book)
    for line in found:
        print("PROBLEM", line)
    if found:
        return 1
    _, lines = historical_course(book)
    print("year  held  kept in the book  from the Treasury  returned to it  meter")
    for year, held, retained, paid, returned, exposure in lines:
        print(f"{year}  {held:>4}  {fp.show(retained, 2):>16}  {fp.show(paid, 2):>17}  {fp.show(returned, 2):>14}  {fp.show(exposure, 1):>5}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
