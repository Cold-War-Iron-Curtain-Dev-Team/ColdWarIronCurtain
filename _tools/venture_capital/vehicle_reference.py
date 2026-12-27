"""Sponsored venture vehicles: checks on data/vehicles.json and the reference twin of CWIC_Venture_Capital_Vehicles.txt.

The user's ruling of 2026-12-16: a government does not deal in shares. In venture capital it sponsors funds,
and private managers pick the companies. A vehicle is one fund a government sponsors. It is enacted by a
decision from its record date and is one of four kinds:
  licensed    private managers; the state lends (the United States' small business investment companies). The
              state's money is what the sponsor's ledger lends that year; the loan's terms, repayment and losses
              stay in that ledger, so the vehicle's proceeds all go to the private side;
  partner     the state puts in a minority share beside private money; where the terms give the managers an
              option on that share (the Yozma pattern), they buy it out at cost and a little interest at the
              settlement of the option's last year;
  guarantee   private money only; the state covers a share of what is lost on each stake;
  state body  the state owns it and a board the government appoints picks (the National Enterprise Board
              pattern). Its picks weigh home more and the visible signal less.
Each January a vehicle in force is paid its year's sum by the treasury (a partner or state body), or by the
sponsor's ledger (licensed), and raises its private match; the managers' fee comes out of what it holds. Each
quarter the managers pick companies from the open deal board inside the mandate the player sets (stage, up to
two sectors, home only or abroad, at most once a year). A stake enters the venture module's positions tagged
with its vehicle; the module runs the company and its exit unchanged. When a stake closes, the state's share
of what comes back (after the managers' carry) returns to the treasury, or a guarantee pays its share of the
loss. A partnership formed in a year of data/vintages.json is the exception: that exit is multiplied by the
year's design factor, and the fee and the carry are not taken again. The Cambridge multiple is already net of both.

All sums are thousandths of a treasury unit, as the venture module keeps its positions; a vehicle's yearly sum
is written in million dollars of the day and turned into thousandths with the module's scale (cwic_vc_k). The
treasury moves in whole thousandths and the fraction waits in the module's carry (cwic_vc_carry).

Fund is the twin: the same steps as the script, in the game's fixed-point arithmetic (fixedpoint.py), one
operation at a time in the script's order.
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "stock_market"))

import fixedpoint as fp  # noqa: E402

DATA = HERE / "data" / "vehicles.json"
VINTAGES = HERE / "data" / "vintages.json"
ONE = fp.SCALE
KINDS = ("licensed", "partner", "guarantee", "state_body")     # the script knows them as 1 to 4
LICENSED, PARTNER, GUARANTEE, STATE_BODY = 1, 2, 3, 4
BASES = ("sourced", "derived", "design")
# A vehicle's state: 0 not enacted, 1 in force, 2 winding down (no money in, no new picks; its stakes run off),
# 3 bought out (a partner the managers bought: private now, it picks with what it holds and pays the state nothing).
NONE, ACTIVE, WINDING, BOUGHT = 0, 1, 2, 3
STAGES = ("any", "early", "expansion")        # mandate stage: deal stages 1-2 early, 3-4 expansion
SECTORS = 6
NAME_MAX = 30       # characters: a vehicle's name in a row of the Funds table
SHORT_MAX = 14      # its short name, in the Companies table's "held by" column
TITLE_MAX = 40
DESC_MAX = 75


def load(path=DATA):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def vintage_rows(path=VINTAGES):
    return json.loads(Path(path).read_text(encoding="utf-8"))["rows"]


def vintage_factors(path=VINTAGES):
    """Year a partnership was formed -> the design factor on a finished exit, in the game's fixed point.

    A year that is not in the table, and every vehicle that is not a partnership, scales by nothing: the
    caller keeps the fee and the carry. The pooled multiple is not here.
    """
    return {int(row["year"]): raw(row["factor"]["value"]) for row in vintage_rows(path)}


def day(text):
    return dt.date.fromisoformat(text)


def literal(value):
    """A number as the script writes it: at most five decimals, no exponent."""
    text = f"{float(value):.5f}".rstrip("0").rstrip(".")
    return text if text not in ("", "-0") else "0"


def raw(value):
    return fp.raw(literal(value))


def value(node, default=0):
    return raw(node["value"]) if node else raw(default)


class Vehicle:
    """One vehicle of the pack, as the generated tables give it to the script."""

    def __init__(self, entry, design):
        self.key, self.slot, self.tag, self.kind, self.name = entry["key"], entry["slot"], entry["tag"], entry["kind"], entry["name"]
        self.short = entry.get("short", self.name)
        self.code = KINDS.index(self.kind) + 1
        self.day = day(entry["enacted"]["date"])
        self.record = day(entry["record"]) if entry.get("record") else None
        self.share = value(entry.get("state_share"), 1 if self.code == STATE_BODY else 0)
        self.match = value(entry.get("match"))
        self.guarantee = value(entry.get("guarantee_share"))
        self.option = int(entry.get("buyout", {}).get("value", 0))      # years the managers' option runs; 0: none
        self.flows = sorted((row["from_year"], raw(row["value"])) for row in entry.get("yearly_usd_m", []))
        # One commitment in place of yearly sums: called in equal yearly parts over the first years after the
        # vehicle is set up, whenever that is (design.commitment.years).
        self.commitment = raw(entry["commitment"]["value"]) if entry.get("commitment") else 0
        self.calls = int(design["commitment"]["years"])
        self.part = raw(entry["commitment"]["value"] / self.calls) if entry.get("commitment") else 0
        self.sponsor = entry.get("sponsor_measure")
        fees = design["fee"]
        self.fee = raw(fees.get(self.kind, fees["value"]))
        self.carry = 0 if self.code == STATE_BODY else raw(design["carry"]["value"])
        weights = design["score"]["state_body" if self.code == STATE_BODY else "private"]
        self.home, self.signal, self.bar = raw(weights["home"]), raw(weights["signal"]), raw(weights["bar"])
        self.text = entry.get("text", {})
        self.entry = entry

    def flow(self, year):
        """Million dollars a year: the state's sum (partner, state body) or the private money a guarantee draws."""
        amount = 0
        for first, sum_m in self.flows:
            if year >= first:
                amount = sum_m
        return amount


def vehicles(pack):
    return sorted((Vehicle(entry, pack["design"]) for entry in pack["vehicles"]), key=lambda v: v.slot)


class Deal:
    """One open offer on the venture module's deal board, as the script reads it."""

    def __init__(self, uid, stage, sector, hub, signal, usd, tag=0, until=10 ** 6, open_hub=True, mine=False):
        self.uid, self.stage, self.sector, self.hub = uid, stage, sector, hub
        self.signal, self.usd, self.tag, self.until = raw(signal), raw(usd), tag, until
        self.open_hub, self.mine = open_hub, mine


class Fund:
    """One country's vehicles: the twin of the script's arrays (cwic_fv_*) and of the module's carry."""

    CELLS = ("state", "since", "cash", "work", "count", "paid", "back", "raised", "fees", "share", "unpaid", "level",
             "stage", "sec_a", "sec_b", "abroad", "set_year")

    def __init__(self, pack, money, tag=None):
        self.pack, self.design = pack, pack["design"]
        self.vehicles = vehicles(pack)
        self.tag = tag
        n = len(self.vehicles)
        for cell in self.CELLS:
            setattr(self, cell, [0] * n)
        self.money, self.carry = money, 0
        self.trade_held = 0       # cash the economy holds for trade bills: no payment may use it
        self.picked = []          # (vehicle slot, deal uid, ticket) in the order the script enters them
        self.vintages = vintage_factors()

    def vintage_scale(self, slot):
        """The design factor for a partnership formed in a measured vintage year, else 0."""
        if self.vehicles[slot].code != PARTNER:
            return 0
        return self.vintages.get(self.since[slot] // ONE, 0)

    # --- the treasury ----------------------------------------------------------------------------------------
    def free(self):
        """The treasury less the cash the economy holds for trade bills, as cwic_fin_free_cash reads it."""
        return self.money - self.trade_held

    def pay(self, amount):
        """Thousandths from the treasury, never from the cash held for trade bills. True if paid."""
        need = fp.subtract(amount, self.carry)
        whole = 0
        if need > 0:
            part = fp.mod(need, ONE)
            whole = need - part + (ONE if part > 0 else 0)
        cash = fp.divide(whole, 1000 * ONE)
        if whole > 0 and not (self.free() > 0 and cash <= self.free()):
            return False
        self.money -= cash
        self.carry = whole - need
        return True

    def credit(self, amount):
        """Thousandths to the treasury (cwic_vc_credit_payout): whole thousandths, the fraction in the carry."""
        need = fp.add(amount, self.carry)
        part = fp.mod(need, ONE)
        whole = need - part
        if whole > 0:
            self.money += fp.divide(whole, 1000 * ONE)
        self.carry = part

    # --- steps -----------------------------------------------------------------------------------------------
    def enact(self, slot, year):
        v = self.vehicles[slot]
        if self.state[slot] != NONE or (self.tag and v.tag != self.tag):
            return False
        self.state[slot], self.since[slot], self.unpaid[slot], self.level[slot] = ONE, year * ONE, 0, ONE
        self.share[slot] = v.share
        self.set_year[slot] = 0
        return True

    def wind_down(self, slot):
        if self.state[slot] != ONE:
            return False
        self.state[slot] = WINDING * ONE
        # The unspent money goes back to those who put it in: the state's share of it to the treasury.
        left = fp.multiply(self.cash[slot], self.share[slot])
        self.cash[slot] = 0
        if left > 0:
            self.credit(left)
            self.back[slot] += left
        return True

    def top_up(self, slot):
        top = self.design["top_up"]
        if self.state[slot] != ONE or self.level[slot] >= raw(top["max"]):
            return False
        self.level[slot] = fp.clamp(fp.add(self.level[slot], raw(top["step"])), 0, raw(top["max"]))
        return True

    def set_mandate(self, slot, year, stage, sec_a, sec_b, abroad):
        """The managers' mandate, at most once a year and only while the vehicle picks."""
        if self.state[slot] not in (ONE, BOUGHT * ONE) or self.set_year[slot] == year * ONE:
            return False
        self.stage[slot], self.sec_a[slot], self.sec_b[slot], self.abroad[slot] = stage * ONE, sec_a * ONE, sec_b * ONE, abroad * ONE
        self.set_year[slot] = year * ONE
        return True

    def sum_for(self, s, year):
        """Million dollars the settlement of year may bring vehicle s at most: its yearly sum for that year, or
        one part of its commitment in each of the first years after it was set up."""
        v = self.vehicles[s]
        if v.commitment:
            age = year * ONE - self.since[s]
            return v.part if 0 < age < (v.calls + 1) * ONE else 0
        return v.flow(year)

    def call(self, s, full, match, k):
        """What vehicle s calls of a year's sum (thousandths): only what it lacks. The money it holds uninvested
        has a ceiling: the year's sum with its private match, or design.call.floor_usd_m where that is more (a
        small vehicle can still save for a dear company). Cash left from earlier years counts against it."""
        cash = self.cash[s]
        if full <= 0 or cash <= 0:
            return full
        whole = fp.add(fp.multiply(full, match), full)
        room = fp.multiply(raw(self.design["call"]["floor_usd_m"]), k)
        if room < whole:
            room = whole
        room = fp.subtract(room, cash)
        if room >= whole:
            return full
        if room <= 0:
            return 0
        return fp.multiply(full, fp.divide(room, whole))

    def settle(self, year, k, lent=0):
        """The settlement of a year that has ended. lent: thousandths the sponsor's ledger lent this year (licensed)."""
        for v in self.vehicles:
            s = v.slot
            state = self.state[s] // ONE
            if state == NONE:
                continue
            # The managers' option on the state's share, taken up in its last year before that year's money goes in.
            if v.option > 0 and year * ONE - self.since[s] >= v.option * ONE and self.buy_out(s, year):
                state = BOUGHT
            if state == ACTIVE and year * ONE > self.since[s]:
                called = self.call(s, fp.multiply(fp.multiply(self.sum_for(s, year), self.level[s]), k), v.match, k)
                if v.code == LICENSED:
                    due = lent if v.sponsor else called
                    if due > 0:
                        self.paid[s] += due
                        self.cash[s] += due
                        extra = fp.multiply(due, v.match)
                        self.raised[s] += extra
                        self.cash[s] += extra
                elif v.code == GUARANTEE:
                    self.raised[s] += called
                    self.cash[s] += called
                else:
                    due = called
                    if due > 0:
                        if self.pay(due):
                            self.unpaid[s] = 0
                            self.paid[s] += due
                            self.cash[s] += due
                            extra = fp.multiply(due, v.match)
                            self.raised[s] += extra
                            self.cash[s] += extra
                        else:
                            self.unpaid[s] = ONE
            # The managers' fee on what the vehicle holds, out of its cash. A measured vintage is already net of it.
            fee_rate = 0 if self.vintage_scale(s) else v.fee
            fee = fp.multiply(fp.add(self.cash[s], self.work[s]), fee_rate)
            fee = min(fee, self.cash[s])
            self.cash[s] -= fee
            self.fees[s] += fee

    def eligible(self, s, deal, week, held):
        v = self.vehicles[s]
        if deal.tag > 1 or not deal.open_hub or week > deal.until or deal.uid in held:
            return False
        stage = self.stage[s] // ONE
        if stage == 1 and deal.stage > 1:
            return False
        if stage == 2 and deal.stage < 2:
            return False
        a, b = self.sec_a[s] // ONE, self.sec_b[s] // ONE
        if (a or b) and deal.sector + 1 not in (a, b):
            return False
        if self.abroad[s] == 0 and not deal.mine:
            return False
        return True

    def pick(self, board, k, week, held):
        """One quarter's picks. board: the open deals in board order; held: the uids the country holds or has
        held (it never enters one twice). Returns the (slot, uid, ticket) entered, as the script enters them."""
        picks = self.design["picks_per_quarter"]["value"]
        entered = []
        for v in self.vehicles:
            s = v.slot
            if self.state[s] not in (ONE, BOUGHT * ONE):
                continue
            for _ in range(picks):
                best, choice, ticket = v.bar, None, 0
                for deal in board:
                    if not self.eligible(s, deal, week, held):
                        continue
                    price = fp.multiply(deal.usd, k)
                    if price > self.cash[s] or price <= 0:
                        continue
                    score = fp.add(fp.multiply(ONE if deal.mine else 0, v.home), fp.multiply(deal.signal, v.signal))
                    if score > best:
                        best, choice, ticket = score, deal, price
                if choice is None:
                    break
                self.cash[s] -= ticket
                self.work[s] += ticket
                self.count[s] += ONE
                held.add(choice.uid)
                entered.append((s, choice.uid, ticket))
        self.picked += entered
        return entered

    def close(self, slot, payout, cost):
        """A stake of vehicle slot closed for payout thousandths (0 when written off) against its cost.

        For a partnership of a measured vintage the payout is scaled first, and the carry is not taken: the
        factor is aimed at a multiple that is already net. The caller's payout figure is not rewritten.
        """
        v = self.vehicles[slot]
        scale = self.vintage_scale(slot)
        paid = fp.multiply(payout, scale) if scale else payout
        self.work[slot] = max(0, self.work[slot] - cost)
        self.count[slot] = max(0, self.count[slot] - ONE)
        if v.code in (PARTNER, STATE_BODY):
            gain = max(0, paid - cost)
            carry = fp.multiply(gain, 0 if scale else v.carry)
            net = paid - carry
            part = fp.multiply(net, self.share[slot])
            if part > 0:
                self.credit(part)
                self.back[slot] += part
        elif v.code == GUARANTEE and payout < cost:
            claim = fp.multiply(cost - payout, v.guarantee)
            if claim > 0 and self.pay(claim):
                self.paid[slot] += claim
            elif claim > 0:
                self.unpaid[slot] = ONE

    def buyout_price(self, slot, year):
        terms = self.design["buyout"]
        years = (year * ONE - self.since[slot])
        factor = fp.add(ONE, fp.multiply(raw(terms["interest"]), years))
        return fp.multiply(max(0, self.paid[slot] - self.back[slot]), factor)

    def buy_out(self, slot, year):
        """The managers buy the state's share of a partner vehicle at cost and interest."""
        if self.vehicles[slot].code != PARTNER or self.state[slot] != ONE:
            return False
        price = self.buyout_price(slot, year)
        if price > 0:
            self.credit(price)
            self.back[slot] += price
        self.share[slot] = 0
        self.state[slot] = BOUGHT * ONE
        return True


def vintage_problems(path=VINTAGES):
    """What is wrong with the vintage table. The pooled multiple must be present and must not be the factor."""
    out = []
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    sources = data.get("sources", {})
    rows = data.get("rows", [])
    years = [row.get("year") for row in rows]
    if years != list(range(1981, 2001)):
        out.append(f"vintage years {years} are not 1981 through 2000")
    for row in rows:
        year = row.get("year")
        for key in ("median_tvpi", "pooled_tvpi"):
            node = row.get(key, {})
            if node.get("basis") != "sourced" or node.get("source") not in sources or not node.get("quote"):
                out.append(f"{year}.{key}: a sourced median or pooled multiple needs its source and quotation")
        factor = row.get("factor", {})
        if factor.get("basis") != "design" or not factor.get("value", 0) > 0:
            out.append(f"{year}.factor: the scale is a design value above zero")
        if factor.get("value") == row.get("pooled_tvpi", {}).get("value"):
            out.append(f"{year}: the factor is the pooled multiple")
        if len(literal(factor.get("value", 0)).partition(".")[2]) > 5:
            out.append(f"{year}.factor: more than five decimals")
    return out


def problems(pack):
    """What is wrong with a pack: every statement needs its basis, a sourced one its source and quotation."""
    out = []
    sources = pack.get("sources", {})

    def check(where, node):
        if not isinstance(node, dict) or "value" not in node:
            return
        basis = node.get("basis")
        if basis not in BASES:
            out.append(f"{where}: basis {basis!r}")
        if basis == "sourced":
            if node.get("source") not in sources:
                out.append(f"{where}: source {node.get('source')!r} is not listed")
            if not node.get("quote"):
                out.append(f"{where}: no quotation")
    slots = sorted(entry["slot"] for entry in pack["vehicles"])
    if slots != list(range(len(slots))):
        out.append(f"slots {slots} are not 0 to {len(slots) - 1}")
    for entry in pack["vehicles"]:
        where = entry["key"]
        if entry["kind"] not in KINDS:
            out.append(f"{where}: kind {entry['kind']!r}")
        if len(entry["name"]) > NAME_MAX:
            out.append(f"{where}: name longer than {NAME_MAX}")
        if len(entry.get("short", entry["name"])) > SHORT_MAX:
            out.append(f"{where}: short name longer than {SHORT_MAX}")
        enacted = entry["enacted"]
        if enacted.get("source") not in sources or not enacted.get("quote"):
            out.append(f"{where}: the date it was enacted has no source and quotation")
        for key in ("state_share", "match", "guarantee_share", "buyout", "commitment"):
            check(f"{where}.{key}", entry.get(key))
        if entry.get("commitment") is not None:
            if entry["kind"] not in ("partner", "state_body"):
                out.append(f"{where}: a commitment is the state's own money: only a partner or a state body has one")
            if entry.get("yearly_usd_m") or entry.get("sponsor_measure"):
                out.append(f"{where}: one commitment, or yearly sums, or a sponsor measure")
            if not entry["commitment"].get("value", 0) > 0:
                out.append(f"{where}: the commitment is not above zero")
        option = entry.get("buyout")
        if option is not None:
            if entry["kind"] != "partner":
                out.append(f"{where}: only a partner vehicle has a buy-out option")
            if not isinstance(option.get("value"), int) or option["value"] < 1:
                out.append(f"{where}: the buy-out option runs a whole number of years")
        for row in entry.get("yearly_usd_m", []):
            check(f"{where}.yearly_usd_m.{row['from_year']}", row)
        if entry["kind"] == "licensed" and not entry.get("sponsor_measure") and not entry.get("yearly_usd_m"):
            out.append(f"{where}: a licensed vehicle needs a sponsor measure or yearly sums")
        if entry["kind"] in ("partner", "guarantee") and not entry.get("yearly_usd_m") and not entry.get("commitment"):
            out.append(f"{where}: no yearly sums and no commitment")
        text = entry.get("text", {})
        if len(text.get("title", "")) > TITLE_MAX:
            out.append(f"{where}: title longer than {TITLE_MAX}")
        if len(text.get("desc", "").split()) > DESC_MAX:
            out.append(f"{where}: text longer than {DESC_MAX} words")
    for key in ("fee", "carry"):
        check(f"design.{key}", pack["design"][key])
    return out
