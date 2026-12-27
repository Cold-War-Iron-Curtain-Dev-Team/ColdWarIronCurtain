"""The sponsor's ledger: checks on data/sponsor.json and the reference twin of CWIC_Sponsor.txt.

A government does not pick companies. It makes measures, and private managers do the rest. A measure is one of
  lending   it lends to licensed private investment companies year by year, is repaid with interest and writes
            off what is lost; its mandate (a mode) sets how much is lent and how much is lost;
  orders    it places first orders with young firms, paid for in stages; the last payment hands one research
            bonus on to the country;
  grants    it pays research grants year by year;
  rule      it changes a tax or pension rule; no money moves.
A measure is enacted by a decision from its sourced date and settled once a year. Reports are dated lines from
the record. A report is filed in the settlement of its year if the measures it rests on are then in force and
paid; a report about a company may hand one research bonus on. Sums are million dollars of the day; the
treasury is paid and credited in thousandths of a treasury unit through the venture module's carry.

Ledger is the twin: the same steps as the script, in the game's fixed-point arithmetic (fixedpoint.py).
test_sponsor.py runs the script itself through the offline interpreter and compares every value with it.
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "stock_market"))

import fixedpoint as fp  # noqa: E402

DATA = HERE / "data" / "sponsor.json"
ONE = fp.SCALE
KINDS = ("lending", "orders", "grants", "rule")     # the script knows them as 1 to 4
BASES = ("sourced", "derived", "design")
TITLE_MAX = 40      # characters: a decision's name is one line of the list
DESC_MAX = 75       # words: a decision's text stays a short paragraph
NAME_MAX = 34       # characters: a measure's name in a row of the ledger
LINE_MAX = 68       # characters: a report is one line of the ledger
LATEST = 3          # report lines the ledger shows
# The modifiers a measure may give, each a modifier of the game or of a building of the mod, with the words the
# decision's tooltip uses for it.
MODIFIERS = {
    "research_speed_factor": "Research speed",
    "production_speed_office_park_factor": "Office park construction speed",
}
# The technology categories a research bonus may go to, each a category of the mod
# (common/technology_tags/00_technology.txt), with the words the tooltips use for it.
CATEGORIES = {
    "hardware_tech": "computer hardware",
    "software_tech": "software",
    "computing_tech": "computing",
    "electronics": "electronics",
    "chemistry": "chemistry",
    "interwebs_tech": "networks",
}
# What a report may be about: a company (it may hand a bonus on) or the programme itself.
SEEN_FILED, SEEN_MISSED, SEEN_PAST = 1, 2, 3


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


class Mode:
    def __init__(self, index, entry, cost=0):
        self.index, self.key, self.name = index, entry["key"], entry["name"]
        self.cost = cost        # political power the decision that takes this mandate costs
        self.draw_factor, self.loss_share = raw(entry["draw_factor"]["value"]), raw(entry["loss_share"]["value"])
        self.from_day = day(entry["from"])
        self.record = day(entry["record"]) if entry.get("record") else None
        self.text = entry.get("text")
        self.entry = entry


class Measure:
    def __init__(self, entry, design):
        key = entry["key"]
        self.key, self.slot, self.kind, self.name = key, entry["slot"], entry["kind"], entry["name"]
        self.code = KINDS.index(self.kind) + 1
        self.day = day(entry["enacted"]["date"])
        self.flows = sorted((row["from_year"], raw(row["value"])) for row in entry.get("yearly_usd_m", []))
        self.stages = [raw(row["value"]) for row in entry.get("stages_usd_m", [])]
        self.contractor = entry.get("contractor")
        self.delivered_day = day(entry["delivered"]["record"]) if entry.get("delivered") else None
        powers = design.get("mandate_power", {}).get(key, {})
        self.modes = [Mode(index, mode, powers.get(mode["key"], 0)) for index, mode in enumerate(entry.get("modes", []))]
        terms = entry.get("terms", {})
        self.repay_share = raw(terms["repay_share"]["value"]) if terms else 0
        self.interest = raw(terms["interest"]["value"]) if terms else 0
        self.floor = raw(terms["floor_usd_m"]["value"]) if terms else 0
        end = entry.get("end")
        self.end_day = max(day(end["from"]), self.day) if end else None
        self.end_record = day(end["record"]) if end and end.get("record") else None
        self.end_text = end["text"] if end else None
        self.effects = {token: raw(value) for token, value in design["effects"][key].items()}
        self.cost = design["political_power"][key]
        self.handover = design["handover"]["orders"]["category"].get(key)
        self.text = entry["text"]
        self.entry = entry

    def flow(self, year):
        """Million dollars the treasury lends or grants in a settled year."""
        value = 0
        for first, amount in self.flows:
            if year >= first:
                value = amount
        return value


class Report:
    def __init__(self, entry, slots):
        self.key, self.slot, self.year, self.name = entry["key"], entry["slot"], entry["year"], entry["name"]
        self.needs = [slots[key] for key in entry["needs"]]
        self.while_modes = sorted((slots[key], mode) for key, mode in entry.get("while", {}).items())
        self.category = entry.get("category")
        self.line = entry["line"]
        self.entry = entry


def measures(pack):
    return sorted((Measure(entry, pack["design"]) for entry in pack["measures"]), key=lambda m: m.slot)


def reports(pack):
    listed = measures(pack)
    slots = {m.key: m.slot for m in listed}
    found = []
    for entry in pack["reports"]:
        report = Report(entry, slots)
        modes = {m.slot: {mode.key: mode.index for mode in m.modes} for m in listed}
        report.while_modes = [(slot, modes[slot][key]) for slot, key in report.while_modes]
        found.append(report)
    return sorted(found, key=lambda r: r.slot)


def tag(pack):
    return pack["sponsor"]["tag"]


def cited(node, path="pack"):
    """Every dictionary in the pack that states something from a source: (where, dictionary)."""
    if isinstance(node, dict):
        if "source" in node or node.get("basis") in ("sourced", "derived"):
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


def problems(pack):
    """Everything wrong with the pack, as sentences. An empty list means it may be built."""
    found = []
    for where, text in strings(pack):
        if not text.isascii():
            found.append(f"{where}: not ASCII")
    for where, node in cited(pack):
        if node.get("source") not in pack["sources"]:
            found.append(f"{where}: source {node.get('source')!r} is not in the list of sources")
        if not node.get("quote"):
            found.append(f"{where}: no quotation from the source")
    for key, source in pack["sources"].items():
        if not source.get("title") or not source.get("url", "").startswith("https://"):
            found.append(f"sources.{key}: needs a title and a link")
    entries, design = pack["measures"], pack["design"]
    if sorted(entry["slot"] for entry in entries) != list(range(len(entries))):
        found.append("measures: slots must run from 0 without a gap")
    keys = {entry["key"] for entry in entries}
    if len(keys) != len(entries):
        found.append("measures: a key is used twice")
    for entry in entries:
        key, kind = entry["key"], entry["kind"]
        where = f"measures.{key}"
        if kind not in KINDS:
            found.append(f"{where}: kind {kind!r}")
            continue
        if len(entry["name"]) > NAME_MAX or bad_text(entry["name"]):
            found.append(f"{where}: the name is longer than {NAME_MAX} characters or carries a character the text files cannot")
        year = day(entry["enacted"]["date"]).year
        rows, stages = entry.get("yearly_usd_m", []), entry.get("stages_usd_m", [])
        if bool(rows) != (kind in ("lending", "grants")):
            found.append(f"{where}: yearly sums are for lending and grants, and those need them")
        if bool(stages) != (kind == "orders"):
            found.append(f"{where}: stages are for orders, and those need them")
        years = [row["from_year"] for row in rows]
        if years != sorted(set(years)):
            found.append(f"{where}: yearly rows out of order")
        for row in rows + stages:
            if row.get("basis") not in BASES:
                found.append(f"{where}: a sum has no basis")
            if row.get("basis") == "design" and "source" in row:
                found.append(f"{where}: a design value must not carry a source")
            if not five_decimals(row["value"]):
                found.append(f"{where}: {row['value']} has more than five decimals")
        for row in rows:
            if row["from_year"] <= year:
                found.append(f"{where}: a yearly row starts before the first full year")
            if row["value"] < 0:
                found.append(f"{where}: a yearly sum cannot be below zero")
        for row in stages:
            if not row["value"] > 0:
                found.append(f"{where}: a stage must cost something")
        if kind == "orders":
            # On the record's dates the last stage is paid in the January after the last stage year.
            served = year + len(stages) + 1
            if "delivered" not in entry:
                found.append(f"{where}: orders need the record's date of delivery")
            elif not 0 <= served - day(entry["delivered"]["record"]).year <= 1:
                found.append(f"{where}: {len(stages)} stages deliver in {served}, not within a year of the record")
            if design["handover"]["orders"]["category"].get(key) not in CATEGORIES:
                found.append(f"design.handover.orders: no category this ledger may use for {key}")
        elif key in design["handover"]["orders"]["category"]:
            found.append(f"design.handover.orders: {key} is not an order and hands nothing on")
        modes = entry.get("modes", [])
        if bool(modes) != (kind == "lending") or bool(entry.get("terms")) != (kind == "lending"):
            found.append(f"{where}: modes and terms are for lending, and lending needs them")
        if kind == "lending":
            if len({mode["key"] for mode in modes}) != len(modes):
                found.append(f"{where}: a mode is named twice")
            for index, mode in enumerate(modes):
                at = f"{where}.modes.{mode['key']}"
                for part in ("draw_factor", "loss_share"):
                    if mode[part].get("basis") not in BASES or not five_decimals(mode[part]["value"]):
                        found.append(f"{at}.{part}: needs a basis and at most five decimals")
                if mode["draw_factor"]["value"] < 0 or not 0 <= mode["loss_share"]["value"] < 1:
                    found.append(f"{at}: lends nothing below zero and loses a share of what is out")
                if len(mode["name"]) > NAME_MAX or bad_text(mode["name"]):
                    found.append(f"{at}: the name is too long or carries a character the text files cannot")
                if index == 0:
                    if "text" in mode or mode.get("record") or day(mode["from"]) != day(entry["enacted"]["date"]):
                        found.append(f"{at}: the first mode is the one the measure is enacted in, and has no decision")
                elif set(mode.get("text", {})) != {"title", "desc"}:
                    found.append(f"{at}.text: needs a title and a desc")
            terms = entry.get("terms", {})
            for part in ("repay_share", "interest", "floor_usd_m"):
                if terms.get(part, {}).get("basis") not in BASES or not five_decimals(terms[part]["value"]):
                    found.append(f"{where}.terms.{part}: needs a basis and at most five decimals")
            if terms and not (0 < terms["repay_share"]["value"] < 1 and 0 <= terms["interest"]["value"] < 1 and terms["floor_usd_m"]["value"] >= 0):
                found.append(f"{where}.terms: shares are parts of 1")
            for mode in modes:
                if terms and mode["loss_share"]["value"] + terms["repay_share"]["value"] > 1:
                    found.append(f"{where}.modes.{mode['key']}: more is repaid and lost in a year than is out")
        end = entry.get("end")
        if end:
            if kind not in ("lending", "grants"):
                found.append(f"{where}: only lending and grants are wound up")
            if end.get("basis") not in BASES or set(end.get("text", {})) != {"title", "desc"}:
                found.append(f"{where}.end: needs a basis, a title and a desc")
        for table in ("effects", "political_power"):
            if key not in design[table]:
                found.append(f"design.{table}: no entry for {key}")
        for token in design["effects"].get(key, {}):
            if token not in MODIFIERS:
                found.append(f"design.effects.{key}: {token} is not a modifier this ledger may use")
        if set(entry["text"]) != {"title", "desc"}:
            found.append(f"{where}.text: needs a title and a desc")
        texts = [(f"{where}.text", entry["text"])]
        texts += [(f"{where}.modes.{mode['key']}.text", mode["text"]) for mode in modes if "text" in mode]
        texts += [(f"{where}.end.text", end["text"])] if end and "text" in end else []
        for at, text in texts:
            for name, words in text.items():
                if bad_text(words):
                    found.append(f"{at}.{name}: a character the text files cannot carry")
                if name == "title" and len(words) > TITLE_MAX:
                    found.append(f"{at}.{name}: longer than {TITLE_MAX} characters")
                if name == "desc" and len(words.split()) > DESC_MAX:
                    found.append(f"{at}.{name}: longer than {DESC_MAX} words")
    listed = pack["reports"]
    if sorted(entry["slot"] for entry in listed) != list(range(len(listed))):
        found.append("reports: slots must run from 0 without a gap")
    if len({entry["key"] for entry in listed}) != len(listed):
        found.append("reports: a key is used twice")
    by_key = {entry["key"]: entry for entry in entries}
    for key, powers in design.get("mandate_power", {}).items():
        later = {mode["key"] for mode in by_key.get(key, {}).get("modes", [])[1:]}
        for mode, power in powers.items():
            if mode not in later or not isinstance(power, int) or power < 0:
                found.append(f"design.mandate_power.{key}.{mode}: a whole number, for a mandate that is taken by a decision")
    for entry in listed:
        where = f"reports.{entry['key']}"
        if "source" not in entry:
            found.append(f"{where}: a report is from the record and needs its source")
        for key in entry["needs"]:
            if key not in keys:
                found.append(f"{where}: needs {key}, which is no measure")
            elif entry["year"] <= day(by_key[key]["enacted"]["date"]).year - 1:
                found.append(f"{where}: dated before {key} was enacted")
        for key, mode in entry.get("while", {}).items():
            if key not in entry["needs"] or mode not in {m["key"] for m in by_key.get(key, {}).get("modes", [])}:
                found.append(f"{where}: while {key} is {mode}: no such mode, or the measure is not among its needs")
        if entry.get("category") is not None and entry["category"] not in CATEGORIES:
            found.append(f"{where}: {entry['category']} is not a category this ledger may use")
        if len(entry["line"]) > LINE_MAX or bad_text(entry["line"]) or bad_text(entry["name"]):
            found.append(f"{where}: the line is longer than {LINE_MAX} characters or carries a character the text files cannot")
    for part in ("orders", "reports"):
        hand = design["handover"][part]
        if not 0 < hand["bonus"] <= 1 or hand["uses"] < 1:
            found.append(f"design.handover.{part}: the bonus is a share of 1 and is used at least once")
    return found


class Ledger:
    """One country's sponsor's ledger. Every number is a count of hundred-thousandths, as in the game."""

    def __init__(self, pack, money, carry=0):
        self.measures, self.reports = measures(pack), reports(pack)
        count = len(self.measures)
        self.state, self.since, self.unpaid = [0] * count, [0] * count, [0] * count
        self.built, self.served = [0] * count, [0] * count
        self.mode, self.out = [0] * count, [0] * count
        self.seen = [0] * len(self.reports)
        self.paid = self.lent = self.returned = self.lost = 0
        self.y_lent = self.y_back = self.y_lost = self.y_paid = self.y_year = 0
        self.missed = 0
        self.last = [0] * LATEST          # the newest reports filed, newest first, as slot + 1
        self.bonuses = []                 # ("order" | "report", slot, technology category) of every hand-over
        self.money, self.carry = money, carry
        self.trade_held = 0               # cash the economy holds for trade bills: no payment may use it

    # --- money -----------------------------------------------------------------------------------------------
    def free(self):
        """The treasury less the cash the economy holds for trade bills, as cwic_fin_free_cash reads it."""
        return self.money - self.trade_held

    def due(self, amount, k):
        """(need in thousandths after the carry, whole thousandths the treasury pays) for a sum in million dollars."""
        need = fp.subtract(fp.multiply(amount, k), self.carry)
        whole = 0
        if need > 0:
            part = fp.mod(need, ONE)
            whole = need - part + (ONE if part > 0 else 0)
        return need, whole

    def pay(self, amount, k):
        need, whole = self.due(amount, k)
        cash = fp.divide(whole, 1000 * ONE)
        if whole > 0 and not (self.free() > 0 and cash <= self.free()):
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

    # --- steps -----------------------------------------------------------------------------------------------
    def enact(self, slot, year):
        if self.state[slot] != 0:
            return False
        self.state[slot], self.since[slot], self.unpaid[slot] = ONE, year * ONE, 0
        self.built[slot], self.served[slot], self.mode[slot] = 0, 0, 0
        return True

    def set_mode(self, slot, mode):
        if self.state[slot] != ONE or self.mode[slot] == mode * ONE or not 0 <= mode < len(self.measures[slot].modes):
            return False
        self.mode[slot] = mode * ONE
        return True

    def end(self, slot):
        if self.state[slot] != ONE:
            return False
        self.state[slot], self.unpaid[slot] = 2 * ONE, 0
        return True

    def settle(self, year, k):
        """The yearly pass, run in January of year + 1 for the year that has ended."""
        self.y_lent = self.y_back = self.y_lost = self.y_paid = 0
        self.y_year = year * ONE
        for measure in self.measures:
            slot = measure.slot
            if self.state[slot] == 0:
                continue
            full_year = self.state[slot] == ONE and year * ONE > self.since[slot]
            if measure.kind == "lending":
                self.loans(measure, year, k, full_year)
            elif not full_year:
                continue
            elif measure.kind == "orders":
                self.orders(measure, year, k)
            elif measure.kind == "grants":
                flow = measure.flow(year)
                if flow > 0:
                    done = self.pay(flow, k)
                    self.unpaid[slot] = 0 if done else ONE
                    if done:
                        self.y_paid += flow
        self.file(year)

    def loans(self, measure, year, k, full_year):
        """What is out is repaid with interest and written off by shares; then the year's money is lent."""
        slot = measure.slot
        mode = measure.modes[self.mode[slot] // ONE]
        start = self.out[slot]
        if start > 0:
            loss = fp.multiply(start, mode.loss_share)
            back = fp.multiply(start, measure.repay_share)
            interest = fp.multiply(start, measure.interest)
            if self.state[slot] == 2 * ONE and start < measure.floor:
                loss, back = 0, start       # the last of a book that is running off is paid back whole
            self.credit(back + interest, k)
            self.lost += loss
            self.out[slot] = start - back - loss
            self.y_back += back + interest
            self.y_lost += loss
        if full_year:
            draw = fp.multiply(measure.flow(year), mode.draw_factor)
            if draw > 0:
                done = self.pay(draw, k)
                self.unpaid[slot] = 0 if done else ONE
                if done:
                    self.out[slot] += draw
                    self.lent += draw
                    self.y_lent += draw

    def orders(self, measure, year, k):
        slot = measure.slot
        if self.built[slot] >= len(measure.stages) * ONE:
            return
        stage = measure.stages[self.built[slot] // ONE]
        if not self.pay(stage, k):
            self.unpaid[slot] = ONE
            return
        self.unpaid[slot] = 0
        self.built[slot] += ONE
        self.y_paid += stage
        if self.built[slot] == len(measure.stages) * ONE:
            self.served[slot] = (year + 1) * ONE
            self.bonuses.append(("order", slot, measure.handover))

    def working(self, slot):
        """In force and paid: what a report, and an effect, rests on."""
        return self.state[slot] == ONE and self.unpaid[slot] == 0

    def met(self, report):
        return (all(self.working(slot) for slot in report.needs)
                and all(self.mode[slot] == mode * ONE for slot, mode in report.while_modes))

    def file(self, year):
        for report in self.reports:
            slot = report.slot
            if self.seen[slot] != 0:
                continue
            if report.year < year:
                self.seen[slot] = SEEN_PAST * ONE
            elif report.year == year:
                if self.met(report):
                    self.seen[slot] = SEEN_FILED * ONE
                    self.last = [(slot + 1) * ONE, *self.last[:-1]]
                    if report.category:
                        self.bonuses.append(("report", slot, report.category))
                else:
                    self.seen[slot] = SEEN_MISSED * ONE
                    self.missed += ONE

    # --- what the country gets -------------------------------------------------------------------------------
    def in_force(self):
        return sum(1 for state in self.state if state == ONE)

    def out_total(self):
        return sum(self.out)

    def delivered(self, slot):
        return self.state[slot] == ONE and self.built[slot] >= len(self.measures[slot].stages) * ONE

    def effects(self):
        total = dict.fromkeys(MODIFIERS, 0)
        for measure in self.measures:
            if self.working(measure.slot) and self.delivered(measure.slot):
                for token, value in measure.effects.items():
                    total[token] += value
        return total


def course_steps(pack):
    """The record as steps, in order: ("settle", year settled), ("enact", slot, year), ("mode", slot, mode, year)
    and ("end", slot, year). Every measure is enacted in its year, takes each mode in the year the record does,
    and is wound up only where the record winds it up. The course runs three years past its last dated step."""
    listed, filed = measures(pack), reports(pack)
    first = min(m.day.year for m in listed)
    dated = [m.day.year for m in listed] + [r.year for r in filed] + [m.end_record.year for m in listed if m.end_record]
    dated += [mode.record.year for m in listed for mode in m.modes if mode.record]
    dated += [year for m in listed for year, _ in m.flows]
    for year in range(first, max(dated) + 4):
        if year > first:
            yield ("settle", year - 1)
        for measure in listed:
            if measure.day.year == year:
                yield ("enact", measure.slot, year)
            for mode in measure.modes:
                if mode.record and mode.record.year == year:
                    yield ("mode", measure.slot, mode.index, year)
            if measure.end_record and measure.end_record.year == year:
                yield ("end", measure.slot, year)


def historical_course(pack, k=None, money=None):
    """The twin after the record's course, and one line a year."""
    k = raw(20) if k is None else k
    twin = Ledger(pack, raw(1000) if money is None else money)
    lines = {}
    for step in course_steps(pack):
        if step[0] == "settle":
            twin.settle(step[1], k)
        elif step[0] == "enact":
            twin.enact(step[1], step[2])
        elif step[0] == "mode":
            twin.set_mode(step[1], step[2])
        else:
            twin.end(step[1])
        year = step[1] + 1 if step[0] == "settle" else step[-1]
        lines[year] = (year, twin.in_force(), twin.out_total(), twin.lent, twin.returned, twin.lost, twin.paid - twin.lent,
                       sum(1 for seen in twin.seen if seen == SEEN_FILED * ONE), len(twin.bonuses))
    return twin, list(lines.values())


def main():
    pack = load()
    found = problems(pack)
    for line in found:
        print("PROBLEM", line)
    if found:
        return 1
    _, lines = historical_course(pack)
    print("year  in force  out on loan  lent to date  repaid with interest  written off  orders and grants  reports  bonuses")
    for year, in_force, out, lent, returned, lost, granted, filed, bonuses in lines:
        print(f"{year}  {in_force:>8}  {fp.show(out, 2):>11}  {fp.show(lent, 2):>12}  {fp.show(returned, 2):>20}  "
              f"{fp.show(lost, 2):>11}  {fp.show(granted, 2):>17}  {filed:>7}  {bonuses:>7}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
