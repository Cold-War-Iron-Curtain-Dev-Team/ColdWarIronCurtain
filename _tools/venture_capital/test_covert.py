"""Tests for the covert book: the pack, the generated files, and the script against its reference twin.

The script is not imitated here: BookCountry runs the game files themselves through the offline interpreter
of the stock tools (content_harness.Country), in the game's fixed-point arithmetic, and every value it leaves
is compared with covert_reference.Book. This file holds the book of the United States; BookCountry and Pair
take any service's pack, and test_covert_sov.py uses them for the Soviet book.
"""
import datetime
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "Cold War Iron Curtain"
sys.path.insert(0, str(ROOT / "_tools" / "gui_preview"))
sys.path.insert(0, str(ROOT / "_tools" / "stock_market"))
sys.path.insert(0, str(ROOT / "_tools" / "venture_capital"))

import build_covert as bc  # noqa: E402
import content_harness as ch  # noqa: E402
import covert_fixture as fixture  # noqa: E402
import covert_reference as cr  # noqa: E402
import fixedpoint as fp  # noqa: E402
from guirender import get, parse  # noqa: E402

ONE = fp.SCALE
BOOK = cr.load()
HOLDING = {holding.key: holding for holding in cr.holdings(BOOK)}
SLOT = {key: holding.slot for key, holding in HOLDING.items()}
ENGINE = MOD / "common" / "scripted_effects" / "CWIC_Covert_Book.txt"
TRIGGERS = MOD / "common" / "scripted_triggers" / "CWIC_Covert_Book_Triggers.txt"
ON_ACTIONS = MOD / "common" / "on_actions" / "CWIC_Covert_Book_on_actions.txt"
HAND_WRITTEN = (ENGINE, TRIGGERS, ON_ACTIONS)
VC_ENGINE = MOD / "common" / "scripted_effects" / "CWIC_Venture_Capital_Engine.txt"
VC_CATALOG = MOD / "common" / "scripted_effects" / "CWIC_Venture_Capital_Catalog.txt"
SPECIAL = ("add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier", "log", "add_tech_bonus", "country_event")
BOOK_KEYS = [holding.key for holding in cr.books(BOOK, False)]
TECH_KEYS = [holding.key for holding in cr.books(BOOK, True)]
STAGED = [holding for holding in cr.holdings(BOOK) if holding.stages]
# The programmes of the record: one that only an answer the record did not give opens is not among them.
ON_RECORD = [holding for holding in STAGED if not holding.off_record]
# On the record's course: the state of HEXAGON when the course ends (ended: its last launch was on 18 April 1986), and
# the meter the inquiry of 1975 finds.
HEXAGON_AT_THE_END, METER_AT_THE_INQUIRY = 2, "25"
QUESTIONS = cr.questions(BOOK)


def blocks(path, only=None):
    text = path.read_text(encoding="utf-8-sig")
    body = re.sub(r'#[^\n]*|"[^"]*"', "", text)
    assert body.count("{") == body.count("}"), path
    found = {}
    for key, _, value in parse(text):
        assert key not in found, key
        if only is None or key in only:
            found[key] = value
    return found


BOOKS = cr.load_all()
EFFECTS = {**blocks(ENGINE), **blocks(bc.DISPATCH),
           # The venture module's own steps the book calls, as they stand in its files.
           **blocks(VC_ENGINE, only=("cwic_vc_credit_payout",)), **blocks(VC_CATALOG, only=("cwic_vc_read_k",))}
for _book in BOOKS:
    EFFECTS.update(blocks(bc.names(_book).tables))
CHECKS = blocks(TRIGGERS)
TAGS = {cr.tag(_book): (cr.service(_book)[1] + 1) * ONE for _book in BOOKS}


class BookCountry(ch.Country):
    """One country for the book's scripts. Stand-ins: the dynamic modifier is a switch, the log keeps its lines,
    a research bonus is kept as (slot it was given for, technology category), a page shown to the country is
    kept by its id (pages), and the day is today (the first of January of the year, unless set)."""

    def __init__(self, money, k, year=1950, book=None):
        self.book = BOOK if book is None else book
        self.names = bc.names(self.book)
        self.effects = EFFECTS
        self.temp, self.arrays, self.saved = {}, {}, {}
        self.logs, self.flags, self.global_flags = [], set(), set()
        self.ai, self.economy, self.rules = False, True, {}
        self.closed, self.refresh, self.tips = set(), [], []
        self.tags = TAGS
        self.saved.update({"THIS.id": TAGS[cr.tag(self.book)], "currentMoney": money, "global.cwic_cb_k": k, "global.year": year * ONE})
        self.modifier, self.updates, self.bonuses = False, 0, []
        self.pages, self.today = [], datetime.date(year, 1, 1)

    def execute(self, block):
        ordinary = []
        for row in block:
            if row[0] not in SPECIAL:
                ordinary.append(row)
                continue
            super().execute(ordinary)
            ordinary = []
            key, _, arg = row
            if key == "country_event":
                self.pages.append(get(arg, "id"))
            elif key == "log":
                self.logs.append(re.sub(r"\[\?([\w.^]+)\|(\d)\]", lambda m: fp.show(self.value(m[1]), int(m[2])), arg))
            elif key == "force_update_dynamic_modifier":
                assert self.modifier, "updated a modifier the country does not have"
                self.updates += 1
            elif key == "add_tech_bonus":
                # A delivered programme's bonus, or the dated result of the settled year: each under its own name.
                slot = self.temp["cwic_cb_slot"] // ONE
                holding = cr.holdings(self.book)[slot]
                year = self.temp.get("cwic_cb_year", 0) // ONE
                if get(arg, "name") == f"{self.names.loc}_handover_{holding.key}":
                    design = self.book["design"]["handover"]
                    bonus = bc.num(holding.handover_bonus)
                else:
                    assert get(arg, "name") == f"{self.names.loc}_yield_{holding.key}_{year}", get(arg, "name")
                    design = self.book["design"]["yields"]
                    bonus = cr.literal(design["bonus"])
                assert (get(arg, "bonus"), get(arg, "uses")) == (bonus, str(design["uses"]))
                self.bonuses.append((slot, get(arg, "category")))
            else:
                assert get(arg, "modifier") == self.names.modifier
                assert self.modifier == (key == "remove_dynamic_modifier"), "the modifier was put on or taken off twice"
                self.modifier = key == "add_dynamic_modifier"
        super().execute(ordinary)

    def condition(self, key, op, arg):
        if key in CHECKS:
            return self.limit(CHECKS[key]) == (arg == "yes")
        if key == "has_dynamic_modifier":
            return self.modifier
        if key == "has_tech_bonus":
            return any(category == get(arg, "category") for _, category in self.bonuses)
        if key == "original_tag":
            return self.saved["THIS.id"] == self.tags[arg]
        if key == "date":
            # The game's own reading (seen in game, 2026-12-23): "date > D" holds from the day D itself.
            day = datetime.date(*(int(part) for part in arg.split(".")))
            assert op in (">", "<"), op
            return self.today >= day if op == ">" else self.today < day
        return super().condition(key, op, arg)

    def step(self, name, **inputs):
        self.temp.clear()
        for key, value in inputs.items():
            self.temp["cwic_cb_" + key] = value * ONE
        self.run(name)

    def can_pay(self, amount):
        self.temp.clear()
        self.temp["cwic_cb_due"] = amount
        return self.limit(CHECKS["cwic_cb_can_pay"])


def pages_of(book):
    """The pages a book has, in the order of the events file: its questions', then its costly exposures' two each."""
    return ([bc.page_id(book, question) for question in cr.questions(book)]
            + [bc.notice_id(book, exposure, severe) for exposure in cr.exposures(book) if exposure.pages for severe in (False, True)])


def k_of(year):
    """A money scale that changes every year and never lands on a round figure."""
    return fp.raw("24.61357") - (year - 1950) * fp.raw("0.31729")


def icon_frame(twin, holding, struck):
    """The frame of a row's status icon (header_looks.ICON_STATES, from 1): none, active, building, unpaid,
    silenced, ended; the later ones in that list win."""
    s = holding.slot
    state = twin.state[s] // ONE
    if state == 2:
        return 6
    if state != 1:
        return 1
    frame = 2
    if holding.stages and twin.built[s] < len(holding.stages) * ONE:
        frame = 3
    if twin.unpaid[s] == ONE:
        frame = 4
    if s in struck and twin.dark[s] > 0:
        frame = 5
    return frame


class Pair:
    """The script and the twin, taken through the same steps."""

    def __init__(self, case, money="1000", k="20", exposure="0", book=None):
        self.case = case
        self.book = BOOK if book is None else book
        self.struck = bc.struck_slots(self.book)
        self.country = BookCountry(fp.raw(money), fp.raw(k), book=self.book)
        self.country.saved["cwic_vc_covert_exposure"] = fp.raw(exposure)
        self.twin = cr.Book(self.book, fp.raw(money), exposure=fp.raw(exposure))
        self.k = fp.raw(k)
        self.updates = 0
        self.country.run("cwic_cb_seat_books")
        self.same("seat")

    def scale(self, k):
        self.k = self.country.saved["global.cwic_cb_k"] = k

    def money(self, text):
        self.country.saved["currentMoney"] = self.twin.money = fp.raw(text)

    def trade_held(self, sum_):
        """The cash the economy holds for trade bills (text, or a count): no payment may use it."""
        self.country.trade_held = self.twin.trade_held = fp.raw(sum_) if isinstance(sum_, str) else sum_

    def meter(self, value):
        """A change the venture module's events make to the meter, outside the book."""
        self.country.saved["cwic_vc_covert_exposure"] = self.twin.exposure = fp.clamp(value, 0, 100 * ONE)

    def open(self, slot, year):
        self.country.step("cwic_cb_open", slot=slot, open_year=year)
        done = self.twin.open(slot, year, self.k)
        self.same(f"open {slot} in {year}", changed=done)
        return done

    def close(self, slot, year):
        self.country.step("cwic_cb_end", slot=slot, close_year=year)
        done = self.twin.close(slot, year, self.k)
        self.same(f"end {slot} in {year}", changed=done)

    def ask(self, today, human=True):
        """The daily step for the questions, on a given day. The pages shown and the questions the twin put."""
        self.country.today, self.country.ai = today, not human
        shown = len(self.country.pages)
        self.country.step("cwic_cb_maybe_ask")
        put = [question.number for question in self.twin.questions if self.twin.ask(question.number, today, self.k, human)]
        pages = [bc.page_id(self.book, self.twin.questions[number - 1]) for number in put] if human else []
        self.case.assertEqual(self.country.pages[shown:], pages, f"ask on {today}: the pages shown")
        self.same(f"ask on {today}", changed=bool(put) and not human)
        return put

    def answer(self, number, choice):
        self.country.step("cwic_cb_answer", question=number, choice=choice)
        done = self.twin.answer(number, choice, self.k)
        self.same(f"answer {choice} to question {number}", changed=done)
        return done

    def settle(self, year, ban=False, module_decays=False):
        for flag, wanted, flags in (("cwic_vc_church_committee_ban", ban, self.country.global_flags),
                                    ("cwic_vc_has_positions", module_decays, self.country.flags)):
            (flags.add if wanted else flags.discard)(flag)
        self.country.step("cwic_cb_settle_year", year=year)
        self.twin.settle(year, self.k, ban=ban, module_decays=module_decays)
        self.same(f"settle {year}", changed=True)

    def same(self, where, changed=False):
        country, twin, case = self.country, self.twin, self.case
        saved = country.saved
        # The game reads a dynamic modifier's variables only when told to: every step that may change them says so.
        if changed and twin.held() > 0:
            case.assertGreater(country.updates, self.updates, f"{where}: the modifier is refreshed")
        self.updates = country.updates
        for name in bc.ARRAYS + (bc.QUESTION_ARRAYS if twin.questions else ()):
            case.assertEqual(country.arrays["cwic_cb_" + name], getattr(twin, name), f"{where}: {name}")
        for name, value in (("cwic_cb_retained", twin.retained), ("cwic_cb_paid", twin.paid),
                            ("cwic_cb_paid_tech", twin.paid_tech), ("cwic_cb_ui_paid_book", twin.paid - twin.paid_tech),
                            ("cwic_cb_returned", twin.returned), ("currentMoney", twin.money),
                            ("cwic_vc_carry", twin.carry), ("cwic_vc_covert_exposure", twin.exposure),
                            ("cwic_cb_held", twin.held() * ONE), ("cwic_cb_held_book", twin.held_book() * ONE),
                            ("cwic_cb_serving", twin.serving() * ONE), ("cwic_cb_building", twin.building() * ONE),
                            ("cwic_cb_last_strike", twin.last_strike), ("cwic_cb_service", cr.service(self.book)[1] * ONE)):
            case.assertEqual(saved.get(name, 0), value, f"{where}: {name}")
        case.assertEqual(country.bonuses, twin.delivered, f"{where}: the research bonuses handed on")
        for token, value in twin.effects().items():
            case.assertEqual(saved.get("cwic_cb_mod_" + token, 0), value, f"{where}: {token}")
        case.assertEqual(country.modifier, twin.held() > 0, f"{where}: the modifier is on exactly while something is held")
        case.assertTrue(0 <= twin.carry < ONE, f"{where}: the carry is a fraction of a thousandth")
        for holding in twin.holdings:
            copied = ("state", "since", "unpaid") + (("built", "served") if holding.stages else ())
            for name in copied + (("dark",) if holding.slot in self.struck else ()):
                case.assertEqual(saved[f"cwic_cb_ui_{name}_{holding.slot}"], getattr(twin, name)[holding.slot], f"{where}: ledger copy")
            case.assertEqual(saved[f"cwic_cb_ui_icon_{holding.slot}"], icon_frame(twin, holding, self.struck) * ONE, f"{where}: status icon")
            if holding.stages:
                case.assertEqual(saved[f"cwic_cb_ui_pips_{holding.slot}"], twin.built[holding.slot] + ONE, f"{where}: pips")
            if holding.gate is not None:
                given = twin.answered[holding.gate[0]]
                passed = given != 0 and given != holding.gate[1] * ONE
                case.assertEqual(saved[f"cwic_cb_ui_passed_{holding.slot}"], ONE if passed else 0, f"{where}: the line not taken")
        case.assertEqual(saved["cwic_cb_ui_meter"], (fp.clamp(twin.exposure, 0, 100 * ONE) // (5 * ONE) + 1) * ONE, f"{where}: meter frame")
        case.assertEqual(saved["cwic_cb_ui_next"], saved.get("global.year", 0) + ONE, f"{where}: next settlement")
        # Every line the script logs beside those of the book has its like in the twin, in order.
        logged = [line.split(";")[1:-1] for line in country.logs if line.split(";")[1] in ("deliver", "yield", "strike", "answer")]
        case.assertEqual(logged, [[str(field) for field in event] for event in twin.events], f"{where}: deliveries, results, exposures and answers")
        # An exposure that costs the government something shows its page, and no other exposure does.
        asked = {bc.page_id(self.book, question) for question in twin.questions}
        costly = {exposure.number: exposure for exposure in twin.exposures}
        case.assertEqual([page for page in country.pages if page not in asked],
                         [bc.notice_id(self.book, costly[number], severe) for number, severe in twin.notices], f"{where}: the pages of the exposures")


class Pack(unittest.TestCase):
    def test_the_pack_has_no_problems(self):
        self.assertEqual(cr.problems(BOOK), [])

    def test_every_statement_from_the_record_has_its_source_and_quotation(self):
        stated = list(cr.cited(BOOK))
        self.assertGreater(len(stated), 30)
        for where, node in stated:
            self.assertIn(node["source"], BOOK["sources"], where)
            self.assertTrue(node["quote"], where)

    def test_every_value_is_marked_record_or_design(self):
        for entry in BOOK["holdings"]:
            for row in [entry["open_usd_m"], entry["end"], *entry["yearly_usd_m"], *entry.get("stages_usd_m", [])]:
                self.assertIn(row["basis"], cr.BASES, entry["key"])
                if row["basis"] == "design":
                    self.assertNotIn("source", row, f"{entry['key']}: a design value must not carry a source")
        for key in ("exposure_per_year", "exposure_relief_on_end", "effects", "sold_on_ban", "exposure_decay_per_year",
                    "remit_when_no_company", "needs_authority", "closed_by_inquiry", "handover", "stages", "programmes_off_the_meter"):
            self.assertIn(key, BOOK["design"])

    def test_the_stages_of_a_programme_add_up_to_the_sums_the_sources_give(self):
        total = {holding.key: sum(holding.stages) / ONE for holding in STAGED}
        self.assertEqual(sorted(total), ["atlas", "corona", "harvest", "hexagon", "hexagon_itek", "oxcart", "u2"])
        self.assertAlmostEqual(total["atlas"], 0.95)                                   # "cost about $950,000"
        self.assertAlmostEqual(total["u2"] + HOLDING["u2"].open_usd / ONE, 35)         # the 35 million authorised
        self.assertAlmostEqual(total["oxcart"], 400 + 300)                             # spent by late 1963, and still needed
        self.assertAlmostEqual(sum(HOLDING["oxcart"].stages[:3]) / ONE, 400)
        # CORONA: the cost as revised on 1 October 1958 (129 million of ARPA's money and 11 of the Agency's), then
        # the 20 million drawn from the President's reserve on 1 April 1959. Each stage quotes its sum.
        entry = next(entry for entry in BOOK["holdings"] if entry["key"] == "corona")
        self.assertEqual([row["value"] for row in entry["stages_usd_m"]], [129 + 11, 20])
        self.assertEqual({row["basis"] for row in entry["stages_usd_m"]}, {"derived"})
        first, second = (row["quote"] for row in entry["stages_usd_m"])
        self.assertTrue("$129,000,000" in first and "$11,000,000" in first and "$20 million" in second, (first, second))
        self.assertEqual(entry["open_usd_m"]["value"], 0, "the plan of April 1958 is inside the revised sum")
        # HEXAGON: the cost to the first launch, 899 million dollars, as the camera contract's first money (30 million,
        # quoted) and the rest in four equal parts; the whole programme's 3,262 million is recorded and not charged.
        entry = next(entry for entry in BOOK["holdings"] if entry["key"] == "hexagon")
        self.assertAlmostEqual(total["hexagon"] + HOLDING["hexagon"].open_usd / ONE, 899)
        self.assertEqual((entry["open_usd_m"]["value"], entry["open_usd_m"]["basis"]), (30, "sourced"))
        self.assertIn("$30 million", entry["open_usd_m"]["quote"])
        self.assertEqual([row["value"] for row in entry["stages_usd_m"]], [217.25] * 4)
        self.assertEqual({row["basis"] for row in entry["stages_usd_m"]}, {"derived"})
        self.assertTrue(all("0.899" in row["quote"] for row in entry["stages_usd_m"]))
        self.assertEqual((entry["cost"]["to_first_launch"]["usd_m"], entry["cost"]["total"]["usd_m"]), (899, 3262))
        self.assertEqual((entry["service"]["record"], entry["end"]["record"], entry["end"]["basis"]), ("1971-06-15", "1986-04-18", "sourced"))
        self.assertTrue("15 June 1971" in entry["service"]["quote"] and "18 April 1986" in entry["end"]["quote"])
        # Where no source gives a sum, every stage says so.
        for key in ("harvest", "hexagon_itek"):
            entry = next(entry for entry in BOOK["holdings"] if entry["key"] == key)
            self.assertEqual({row["basis"] for row in entry["stages_usd_m"]}, {"design"}, key)
        # The line the record did not take is priced as the record's own: no paper prices Itek's camera.
        self.assertEqual(HOLDING["hexagon_itek"].stages, HOLDING["hexagon"].stages)
        self.assertEqual(HOLDING["hexagon_itek"].open_usd, HOLDING["hexagon"].open_usd)
        self.assertEqual((entry["open_usd_m"]["basis"], entry["end"]["basis"]), ("design", "design"))
        self.assertNotIn("PROVISIONAL", json.dumps(BOOK), "nothing in the pack waits for research")

    def test_a_programme_serves_within_a_year_of_the_record(self):
        twin, _ = cr.historical_course(BOOK)
        served = {holding.key: (twin.served[holding.slot] // ONE, holding.service_day.year) for holding in ON_RECORD}
        self.assertEqual(served, {"atlas": (1951, 1950), "u2": (1957, 1956), "corona": (1961, 1960), "harvest": (1962, 1962),
                                  "oxcart": (1966, 1965), "hexagon": (1971, 1971)})
        delivered = [event[2] for event in twin.events if event[0] == "deliver"]
        self.assertEqual(delivered, [SLOT[key] for key in ("atlas", "u2", "corona", "harvest", "oxcart", "hexagon")])
        self.assertEqual(twin.state[SLOT["hexagon_itek"]], 0, "the record's course never holds the line the record did not take")

    def test_the_course_off_the_record_holds_the_other_line(self):
        twin, _ = cr.historical_course(BOOK, answers={"itek_1965": "keep"})
        itek, record = SLOT["hexagon_itek"], SLOT["hexagon"]
        self.assertEqual(twin.state[record], 0)
        self.assertGreater(twin.served[itek], 0)
        self.assertLess(twin.served[itek], cr.historical_course(BOOK)[0].served[record], "without the second competition it serves sooner")
        self.assertIn((itek, "air_recon"), twin.delivered)
        self.assertIn(("answer", 1, 2, 0), twin.events, "the answer the record did not give carries no payment")
        self.assertTrue(HOLDING["hexagon_itek"].off_record and not HOLDING["hexagon"].off_record)
        self.assertLess(HOLDING["hexagon_itek"].handover_bonus, HOLDING["hexagon"].handover_bonus)
        # The ledgers count a line of the record once, whichever answer was given.
        self.assertEqual((cr.lines_of_record(BOOK, False), cr.lines_of_record(BOOK, True)), (len(BOOK_KEYS), len(TECH_KEYS) - 1))

    def test_the_programmes_are_off_the_meter(self):
        for key in TECH_KEYS:
            self.assertEqual((HOLDING[key].weight, HOLDING[key].relief), (0, 0), key)
            self.assertFalse(HOLDING[key].sold_on_ban or HOLDING[key].needs_authority or HOLDING[key].closed_by_inquiry, key)
        for key in BOOK_KEYS:
            self.assertTrue(HOLDING[key].closed_by_inquiry, key)

    def test_the_insurance_profit_agrees_with_the_retained_earnings_the_report_gives(self):
        # About 9 million dollars kept from 1962 to the report: the yearly figure is that sum spread over the years.
        insurance = next(h for h in cr.holdings(BOOK) if h.key == "insurance")
        kept = sum(insurance.flow(year) for year in range(1963, 1976)) / ONE
        self.assertAlmostEqual(kept, 9, delta=0.5)

    def test_a_problem_is_found(self):
        import copy
        broken = copy.deepcopy(BOOK)
        broken["holdings"][0]["open_usd_m"]["source"] = "nowhere"
        broken["holdings"][1]["text"]["open_desc"] = "Costs $5."
        broken["design"]["effects"]["cat"]["operation_risk"] = -0.1
        by_key = {entry["key"]: entry for entry in broken["holdings"]}
        by_key["u2"]["stages_usd_m"].append(dict(by_key["u2"]["stages_usd_m"][0]))
        by_key["harvest"]["stages_usd_m"][0]["value"] = 0
        by_key["inqtel"]["stages_usd_m"] = [{"value": 1, "basis": "design"}]
        broken["design"]["handover"]["category"]["corona"] = "nuclear"
        del broken["design"]["closed_by_inquiry"]["venture"]
        by_key["hexagon_itek"]["service"] = {"record": "1970-01-01"}
        found = "\n".join(cr.problems(broken))
        for part in ("'nowhere' is not in the list of sources", "a character the text files cannot carry", "operation_risk is not a modifier",
                     "holdings.u2: 3 stages put it in service in 1958, not within a year of the record", "holdings.harvest: a stage must cost something",
                     "holdings.inqtel: only a programme is paid for in stages", "nuclear is not a category this book may use",
                     "design.closed_by_inquiry: no yes or no for venture"):
            self.assertIn(part, found)
        self.assertIn("hexagon_itek", found)

    def test_a_problem_in_a_question_is_found(self):
        import copy

        def found(change):
            broken = copy.deepcopy(BOOK)
            change(broken, broken["questions"][0], {entry["key"]: entry for entry in broken["holdings"]})
            return "\n".join(cr.problems(broken))

        def two_records(book, question, by_key):
            question["answers"][1]["record"] = True

        def no_record(book, question, by_key):
            del question["answers"][0]["record"]

        def unknown_need(book, question, by_key):
            question["needs"] = ["nothing"]

        def unknown_gate(book, question, by_key):
            by_key["hexagon"]["opens_on"]["answer"] = "sell"

        def early_line(book, question, by_key):
            by_key["hexagon_itek"]["open"]["date"] = "1965-02-01"

        def no_source(book, question, by_key):
            question["source"] = "nowhere"

        def long_text(book, question, by_key):
            question["text"].append("word " * 60)

        def payment_without_basis(book, question, by_key):
            del question["answers"][0]["pays_usd_m"]["basis"]

        for change in (two_records, no_record, unknown_need, unknown_gate, early_line, no_source, long_text, payment_without_basis):
            self.assertTrue(found(change), change.__name__)
        self.assertEqual(found(lambda book, question, by_key: None), "")


class Files(unittest.TestCase):
    def test_the_generated_files_match_the_pack(self):
        self.assertEqual(bc.drift(BOOK), [])

    def test_line_ends_and_characters(self):
        for path in [*HAND_WRITTEN, *(path for path, _, _ in bc.all_outputs())]:
            data = path.read_bytes()
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""), f"{path.name}: every line ends CRLF")
            text = data.decode("utf-8-sig")
            self.assertEqual(data.startswith(b"\xef\xbb\xbf"), path.suffix == ".yml", f"{path.name}: only the text file has a mark")
            allowed = "§" if path.suffix == ".yml" else ""
            self.assertTrue(all(ch.isascii() or ch in allowed for ch in text), f"{path.name}: ASCII, and colour marks in the text file only")
            self.assertNotIn("$", text, path.name)
            self.assertNotIn("\t ", text.replace("\t\t", "\t"), path.name)

    def test_every_generated_file_matches_its_pack(self):
        self.assertEqual(bc.stale(bc.all_outputs()), [])
        self.assertEqual([cr.service(book)[1] for book in BOOKS], list(range(len(BOOKS))), "the packs stand in the order of the services")

    def test_every_call_of_the_steps_is_sent_to_the_tables_of_the_country_s_service(self):
        dispatch = blocks(bc.DISPATCH)
        self.assertEqual(sorted(dispatch), sorted(["cwic_cb_seat_books", *("cwic_cb_" + call for call in bc.CALLS)]))
        engine = ENGINE.read_text(encoding="utf-8")
        for call in bc.CALLS:
            # Each is called by the hand-written steps (cwic_cb_ensure and cwic_cb_sum_effects through cwic_cb_sync).
            self.assertIn(f"cwic_cb_{call} = yes", engine, call)
            rows = dispatch["cwic_cb_" + call]
            self.assertEqual([key for key, _, _ in rows], ["if"] + ["else_if"] * (len(BOOKS) - 1))
            for book, (_, _, row) in zip(BOOKS, rows):
                self.assertEqual(get(row, "limit"), [("check_variable", "=", [("cwic_cb_service", "=", str(cr.service(book)[1]))])])
                self.assertEqual(row[-1], (bc.names(book).effect + call, "=", "yes"))
                self.assertIn(bc.names(book).effect + call, EFFECTS)
        seated = [get(row, "limit")[0] for _, _, row in dispatch["cwic_cb_seat_books"]]
        self.assertEqual(seated, [("original_tag", "=", cr.tag(book)) for book in BOOKS])

    def test_every_not_holds_one_condition(self):
        # The game reads NOT = { a b } as "neither a nor b"; write "not both" as an OR of two NOTs.
        def crowded(rows, where):
            for key, _, value in rows:
                if isinstance(value, list):
                    if key.upper() == "NOT" and len(value) != 1:
                        yield f"{where}: NOT = {{ {' '.join(row[0] for row in value)} }}"
                    yield from crowded(value, where)
        scripts = [(path.name, path.read_text(encoding="utf-8-sig")) for path in HAND_WRITTEN]
        scripts += [(path.name, content) for path, content, _ in bc.all_outputs() if path.suffix == ".txt"]
        self.assertGreater(sum(text.count("NOT = {") for _, text in scripts), 20)
        self.assertEqual([line for name, text in scripts for line in crowded(parse(text), name)], [])

    def test_no_literal_has_more_than_five_decimals(self):
        for path in (ENGINE, TRIGGERS, bc.TABLES, bc.DECISIONS):
            for number in re.findall(r"-?\d+\.\d+", re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8"))):
                self.assertTrue(fp.decimals_ok(number), f"{path.name}: {number}")

    def test_loop_variables_are_lower_case(self):
        for path in (ENGINE, bc.TABLES):
            for name in re.findall(r"value = (\w+)\s", path.read_text(encoding="utf-8")):
                self.assertEqual(name, name.lower(), path.name)

    def test_every_text_key_the_files_use_is_written(self):
        keys = set(re.findall(r"^ ([\w.]+):0 ", bc.YML.read_text(encoding="utf-8-sig"), flags=re.MULTILINE))
        used = set(re.findall(r"localization_key = (\w+)", bc.SLOC.read_text(encoding="utf-8")))
        used |= set(re.findall(r'text = "(\w+)"', bc.GUI.read_text(encoding="utf-8")))
        used |= set(re.findall(r"tooltip = (\w+)", bc.DECISIONS.read_text(encoding="utf-8")))
        used |= set(re.findall(r"add_tech_bonus = \{ name = (\w+)", bc.TABLES.read_text(encoding="utf-8")))
        # The pages of this book's questions: title, text, and each answer with its tooltip. The file holds every
        # book's pages; another book's are written in its own text file.
        pages = bc.EVENTS.read_text(encoding="utf-8")
        mine = tuple(bc.page_id(BOOK, question) + "." for question in QUESTIONS)
        used |= {key for key in re.findall(r"(?:title|desc|name|custom_effect_tooltip) = ([\w.]+)", pages) if key.startswith(mine)}
        self.assertEqual(len(re.findall(r"^country_event = \{", pages, flags=re.MULTILINE)), sum(len(pages_of(book)) for book in BOOKS))
        for category in (bc.CATEGORY, bc.TECH_CATEGORY):
            for name, _, _ in get(parse(bc.DECISIONS.read_text(encoding="utf-8")), category):
                used |= {name, name + "_desc"}
            used |= {category, category + "_desc"}
        used.add(bc.MODIFIER)
        self.assertEqual(used - keys, set())
        self.assertEqual({key for key in keys - used if not re.fullmatch(r"CWIC_cb_row_\d+_\w+", key)}, set())
        for name in re.findall(r"\[(GetCWIC(?:CBRow\d+|AsiaGrant))\]", bc.YML.read_text(encoding="utf-8-sig")):
            self.assertIn(f"name = {name}\n", bc.SLOC.read_text(encoding="utf-8"))

    def test_the_decisions_stand_as_the_pack_says(self):
        parsed = parse(bc.DECISIONS.read_text(encoding="utf-8"))
        self.assertEqual([name for name, _, _ in parsed], [bc.CATEGORY, bc.TECH_CATEGORY])
        for holding in cr.holdings(BOOK):
            decisions = get(parsed, bc.TECH_CATEGORY if holding.tech else bc.CATEGORY)
            self.assertEqual(len(decisions), 2 * len(cr.books(BOOK, holding.tech)) + int(not holding.tech))
            if holding.legacy:
                self.assertNotIn(f"CWIC_cb_open_{holding.key}", [key for key, _, _ in decisions])
                self.assertIn(f"CWIC_cb_end_{holding.key}", [key for key, _, _ in decisions])
                continue
            opened, ended = get(decisions, f"CWIC_cb_open_{holding.key}"), get(decisions, f"CWIC_cb_end_{holding.key}")
            visible = get(opened, "visible")
            before = holding.open_day.fromordinal(holding.open_day.toordinal() - 1)
            start = holding.open_day if holding.key in BOOK["design"]["network"]["review"] else before
            self.assertIn(("date", ">", f"{start.year}.{start.month}.{start.day}"), visible)
            # A company needs the President's leave of 1950 and is not offered once it was refused.
            refused = ("NOT", "=", [("has_global_flag", "=", "cwic_vc_wisner_refused")]) in visible
            self.assertEqual(refused, holding.kind == "proprietary", holding.key)
            self.assertEqual("cwic_vc_covert_channel_authorized" in str(get(opened, "available")), holding.kind == "proprietary")
            # The inquiry of 1975 closes the book to new companies and conduits; a contract can still be signed.
            banned = ("NOT", "=", [("has_global_flag", "=", "cwic_vc_church_committee_ban")]) in visible
            self.assertEqual(banned, not holding.tech, holding.key)
            for block, effect in ((opened, "cwic_cb_open"), (ended, "cwic_cb_end")):
                hidden = get(get(block, "complete_effect"), "hidden_effect")
                self.assertEqual(get(hidden, "set_temp_variable"), [("cwic_cb_slot", "=", str(holding.slot))])
                self.assertEqual(hidden[-1], (effect, "=", "yes"))

    def test_the_modifier_carries_every_effect_and_only_documented_ones(self):
        modifier = get(parse(bc.MODIFIERS.read_text(encoding="utf-8")), bc.MODIFIER)
        carried = {key: value for key, _, value in modifier if key not in ("icon", "enable")}
        self.assertEqual(carried, {token: "cwic_cb_mod_" + token for token in cr.MODIFIERS})
        for effects in BOOK["design"]["effects"].values():
            self.assertLessEqual(set(effects), set(cr.MODIFIERS))

    def test_the_ledger_fits_its_window(self):
        windows = [value for key, _, value in get(parse(bc.GUI.read_text(encoding="utf-8")), "guiTypes") if key == "containerWindowType"]
        self.assertEqual(len(windows), 2)
        categories = parse(bc.CATEGORIES.read_text(encoding="utf-8"))
        guis = get(parse(bc.SGUI.read_text(encoding="utf-8")), "scripted_gui")
        for tech, window in zip((False, True), windows):
            category, sgui, name, _, lines = bc.LEDGERS[tech]
            self.assertEqual(get(window, "name"), name)
            self.assertEqual(get(get(categories, category), "scripted_gui"), sgui)
            self.assertEqual(get(get(guis, sgui), "window_name"), name)
            height = int(get(get(window, "size"), "height"))
            every = [value for key, _, value in window if key == "instantTextBoxType"]
            boxes = [box for box in every if not re.search(r"_(mf|wb1|wb2)$", get(box, "name"))]
            # the same texts again in each of the stock screen's looks, each shown by its own trigger
            shown = {name for name, _, _ in get(get(guis, sgui), "triggers")}
            for look in ("mf", "wb1", "wb2"):
                styled = [box for box in every if get(box, "name").endswith("_" + look)]
                self.assertEqual(sorted(get(box, "text") for box in styled), sorted(get(box, "text") for box in boxes))
                self.assertTrue(all(get(box, "name") + "_visible" in shown for box in styled + boxes))
            check_table(self, window, get(guis, sgui), boxes, height, "CWIC_cb", cr.books(BOOK, tech), lines, meter=not tech)


def check_table(case, window, sgui, boxes, height, loc, holdings, lines, meter, short="cb", extra=0):
    """A ledger header as a table: the title, its summary lines, then a row a holding with a name cell and a
    status cell side by side, a status icon at the row's left and pips for a holding paid in stages. Every
    picture takes its frame from a property of the scripted GUI, and nothing overlaps. extra: other lines below
    the rows (the sponsor's reports); short: the ledger's short name in element and variable names."""
    case.assertEqual(len(boxes), 1 + lines + 2 * len(holdings) + extra)
    texts = {get(box, "text"): box for box in boxes}
    for h in holdings:
        name, status = texts[f"{loc}_name_{h.slot}"], texts[f"{loc}_row_{h.slot}"]
        case.assertEqual(get(get(name, "position"), "y"), get(get(status, "position"), "y"), "a row's cells share a line")
        right = int(get(get(name, "position"), "x")) + int(get(name, "maxWidth"))
        case.assertLessEqual(right, int(get(get(status, "position"), "x")), "the name cell ends before the status cell")
    tops = sorted({int(get(get(box, "position"), "y")) for box in boxes})
    case.assertTrue(all(b - a >= 18 for a, b in zip(tops[1:], tops[2:])), "lines of 16-point text stand 18 apart")
    case.assertLessEqual(tops[-1] + 18, height)
    icons = {get(icon, "name"): icon for key, _, icon in window
             if key == "iconType" and not get(icon, "name").startswith("hdr_")}   # not the looks' strips
    frames = {key: get(value, "frame") for key, _, value in get(sgui, "properties")}
    case.assertEqual(set(frames), set(icons), "every picture has its frame property and no property is idle")
    case.assertEqual(len(icons), 2 * len(holdings) - sum(1 for h in holdings if not h.stages) + (1 if meter else 0))
    for h in holdings:
        case.assertEqual(frames[f"{short}_icon_{h.slot}"], f"cwic_{short}_ui_icon_{h.slot}")
        if h.stages:
            case.assertEqual(get(icons[f"{short}_pips_{h.slot}"], "spriteType"), f"GFX_cwic_hdr_pips_{len(h.stages)}")
            status = texts[f"{loc}_row_{h.slot}"]
            right = int(get(get(status, "position"), "x")) + int(get(status, "maxWidth"))
            case.assertLessEqual(right, int(get(get(icons[f"{short}_pips_{h.slot}"], "position"), "x")), "the pips stand after the status")
    case.assertEqual(meter, f"{short}_meter" in icons)
    gfx = (bc.MOD / "interface" / "CWIC_Stock_Market_Header_Looks.gfx").read_text(encoding="utf-8")
    for icon in icons.values():
        case.assertIn(f'name = "{get(icon, "spriteType")}"', gfx)


class Steps(unittest.TestCase):
    def test_a_new_book_is_empty_and_gives_nothing(self):
        pair = Pair(self)
        self.assertIn("cwic_cb_has_book", pair.country.flags)
        self.assertEqual(pair.country.arrays["cwic_cb_state"], [0] * len(BOOK["holdings"]))
        self.assertFalse(pair.country.modifier)
        pair.country.run("cwic_cb_seat_books")
        pair.same("seated twice")

    def test_opening_pays_the_sum_and_enters_the_holding(self):
        pair = Pair(self, money="50", k="20")
        self.assertEqual(SLOT["sat"], 1)
        self.assertTrue(pair.open(1, 1960))        # Southern Air Transport: 0.30751 million dollars at 20 a million
        self.assertEqual(pair.twin.money, fp.raw("50") - fp.raw("0.007"))      # 6.1502 thousandths, paid as 7
        self.assertEqual(pair.twin.carry, fp.raw("0.8498"))
        self.assertEqual(pair.twin.since[1], 1960 * ONE)
        self.assertTrue(pair.country.modifier)
        self.assertEqual(pair.country.saved["cwic_cb_mod_operation_cost"], fp.raw("-0.05"))
        self.assertEqual(len(pair.country.logs), 1)
        self.assertTrue(pair.country.logs[0].startswith("CWIC_COVERT;open;1960;1;1;"), pair.country.logs[0])
        self.assertFalse(pair.open(1, 1961), "a holding is opened once")
        self.assertEqual(len(pair.country.logs), 1)

    def test_the_carry_pays_the_next_sum(self):
        pair = Pair(self, money="50", k="20")
        pair.open(SLOT["sat"], 1960)                # leaves 0.8498 of a thousandth paid in advance
        pair.scale(fp.raw("8"))
        pair.open(SLOT["cat"], 1960)                # 0.1 million at 8: 0.8 thousandths, inside the carry
        self.assertEqual(pair.twin.money, fp.raw("50") - fp.raw("0.007"))
        self.assertEqual(pair.twin.carry, fp.raw("0.0498"))

    def test_an_empty_treasury_opens_nothing(self):
        for money in ("0", "-3", "0.003"):
            pair = Pair(self, money=money, k="20")
            slot = SLOT["insurance"]                            # 4 million dollars: 80 thousandths
            self.assertFalse(pair.open(slot, 1962), money)
            self.assertEqual(pair.twin.state[slot], 0)
            self.assertEqual(pair.country.logs, [])
            self.assertFalse(pair.country.can_pay(HOLDING["insurance"].open_usd))

    def test_cash_held_for_trade_bills_opens_nothing(self):
        slot, sum_ = SLOT["insurance"], HOLDING["insurance"].open_usd      # 4 million dollars: 80 thousandths
        for held, opens in (("9.92", True), ("9.92001", False), ("10", False), ("14", False)):
            pair = Pair(self, money="10", k="20")
            pair.trade_held(held)
            self.assertTrue(pair.country.can_pay(sum_), "nothing kept yet: the decision's test is a day behind")
            self.assertEqual(pair.open(slot, 1962), opens, held)
            self.assertEqual(pair.twin.money, fp.raw("9.92" if opens else "10"), "the held cash is not spent")
            self.assertEqual(pair.twin.state[slot], ONE if opens else 0)
            self.assertFalse(pair.country.can_pay(sum_), "the step kept the figure: the decision knows at once")

    def test_with_cash_held_the_decision_is_still_never_looser_than_the_step(self):
        looser = tighter = 0
        holding = HOLDING["insurance"]
        for k in ("20", "3.98451"):
            cost = fp.multiply(holding.open_usd, fp.raw(k))
            for held in ("0.5", "7.25003"):
                for thousandths in range(-2, 4):
                    for carry in ("0", "0.99999"):
                        pair = Pair(self, k=k)
                        pair.trade_held(held)
                        money = fp.raw(held) + fp.divide(cost, 1000 * ONE) + thousandths * fp.raw("0.001")
                        pair.country.saved["currentMoney"] = pair.twin.money = money
                        pair.country.saved["cwic_vc_carry"] = pair.twin.carry = fp.raw(carry)
                        pair.country.run("cwic_fin_keep_held")                  # the day's refresh
                        offered = pair.country.can_pay(holding.open_usd)
                        self.assertEqual(offered, pair.twin.can_pay(holding.open_usd, pair.k))
                        done = pair.open(holding.slot, 1960)
                        looser += offered and not done
                        tighter += done and not offered
                        self.assertGreaterEqual(pair.twin.money, fp.raw(held) if done else money)
        self.assertEqual(looser, 0)
        self.assertGreater(tighter, 0, "the sweep meets the edge of one thousandth")

    def test_the_decision_is_never_offered_when_the_step_would_refuse(self):
        looser = tighter = 0
        for holding in cr.holdings(BOOK):
            if holding.legacy:
                continue  # no new offer for an old account
            for k in ("20", "3.98451", "24.61357", "0.5"):
                cost = fp.multiply(holding.open_usd, fp.raw(k))
                for thousandths in range(-2, 4):
                    for carry in ("0", "0.4", "0.99999"):
                        money = fp.divide(cost, 1000 * ONE) + thousandths * fp.raw("0.001")
                        pair = Pair(self, k=k)
                        if holding.requires:
                            self.assertFalse(pair.open(holding.slot, 1960))
                            self.assertTrue(pair.open(SLOT[holding.requires], 1950))
                        if holding.gate is not None:
                            # A line an answer opens is offered only once that answer was given.
                            self.assertFalse(pair.open(holding.slot, 1960))
                            self.assertTrue(pair.answer(holding.gate[0] + 1, holding.gate[1]))
                        pair.country.saved["currentMoney"] = pair.twin.money = money
                        pair.country.saved["cwic_vc_carry"] = pair.twin.carry = fp.raw(carry)
                        offered = pair.country.can_pay(holding.open_usd)
                        self.assertEqual(offered, pair.twin.can_pay(holding.open_usd, pair.k))
                        done = pair.open(holding.slot, 1960)
                        looser += offered and not done
                        tighter += done and not offered
        self.assertEqual(looser, 0)
        self.assertGreater(tighter, 0, "the test is tighter by one thousandth at most, and the sweep meets that edge")

    def test_no_scale_no_offer(self):
        pair = Pair(self, k="0")
        self.assertFalse(pair.country.can_pay(fp.raw("0.1")))

    def test_profits_follow_the_two_rulings(self):
        pair = Pair(self, money="10", k="20")
        pair.open(SLOT["cat"], 1950)
        before = pair.twin.money
        pair.settle(1957)                           # before the ruling of 1958: to the treasury
        self.assertEqual(pair.twin.retained, 0)
        self.assertEqual(pair.twin.returned, fp.raw("0.5"))
        self.assertEqual(pair.twin.money, before + fp.raw("0.01"))
        pair.settle(1958)                           # kept in the book
        pair.settle(1974)
        self.assertEqual(pair.twin.retained, fp.raw("1.5"))
        self.assertEqual(pair.twin.money, before + fp.raw("0.01"))
        pair.settle(1975)                           # the opinion of 1975: to the treasury again
        self.assertEqual(pair.twin.retained, fp.raw("1.5"))
        self.assertEqual(pair.twin.returned, fp.raw("1.5"))

    def test_a_part_year_is_not_settled(self):
        pair = Pair(self, money="10", k="20")
        pair.open(SLOT["liberty"], 1951)
        pair.settle(1951)
        self.assertEqual(pair.twin.paid, 0, "Radio Liberty's first full year is 1952")
        pair.settle(1952)
        self.assertEqual(pair.twin.paid, fp.raw("7.82"))
        pair.settle(1969)
        self.assertEqual(pair.twin.paid, fp.raw("7.82") + fp.raw("12.953"), "the budget of 1969")

    def test_an_unpaid_subsidy_stops_the_effect_until_it_is_paid(self):
        pair = Pair(self, money="10", k="20")
        radio, congress = SLOT["free_europe"], SLOT["congress"]
        pair.open(radio, 1949)
        pair.open(congress, 1950)
        pair.money("0.005")                         # the radio asks 288.4 thousandths, the Congress 10
        pair.settle(1951)
        self.assertEqual(pair.twin.unpaid[radio], ONE)
        self.assertEqual(pair.twin.unpaid[congress], ONE)
        self.assertEqual(pair.twin.state[radio], ONE, "it keeps its place")
        self.assertEqual(pair.country.saved["cwic_cb_mod_propaganda_mission_factor"], 0)
        self.assertTrue(pair.country.modifier)
        pair.money("0.05")
        pair.settle(1952)
        self.assertEqual((pair.twin.unpaid[radio], pair.twin.unpaid[congress]), (ONE, 0), "the smaller is paid, the larger still not")
        pair.money("5")
        pair.settle(1953)
        self.assertEqual(pair.twin.unpaid[radio], 0)
        self.assertEqual(pair.country.saved["cwic_cb_mod_propaganda_mission_factor"], fp.raw("0.1"))

    def test_ending_lowers_the_meter_and_the_last_company_remits_the_book(self):
        pair = Pair(self, money="10", k="20", exposure="30")
        cat, sat, congress = SLOT["cat"], SLOT["sat"], SLOT["congress"]
        pair.open(cat, 1950)
        pair.open(sat, 1960)
        pair.open(congress, 1950)
        for year in range(1960, 1972):
            pair.settle(year)
        kept = pair.twin.retained
        self.assertEqual(kept, fp.raw("12"))
        pair.close(sat, 1973)                       # sold between the rulings: the proceeds stay in the book
        self.assertEqual(pair.twin.retained, kept + fp.raw("6.47"))
        returned, money = pair.twin.returned, pair.twin.money
        pair.close(cat, 1974)                       # the last company: 25 million kept, then all of it remitted
        self.assertEqual(pair.twin.retained, 0)
        self.assertEqual(pair.twin.returned, returned + kept + fp.raw("6.47") + fp.raw("25"))
        self.assertGreater(pair.twin.money, money)
        self.assertEqual(pair.twin.held(), 1, "the conduit stays")
        self.assertTrue(pair.country.modifier)
        pair.close(congress, 1974)
        self.assertFalse(pair.country.modifier)
        self.assertEqual(pair.country.logs[-1].split(";")[:4], ["CWIC_COVERT", "end", "1974", str(congress)])

    def test_the_ban_sells_the_companies_it_names_and_leaves_the_rest(self):
        pair = Pair(self, money="10", k="20", exposure="20")
        opened = ("cat", "sat", "insurance", "free_europe")
        for key in opened:
            pair.open(SLOT[key], 1962)
        pair.settle(1974)
        meter = pair.twin.exposure
        pair.settle(1975, ban=True)
        by_key = {key: pair.twin.state[SLOT[key]] // ONE for key in BOOK_KEYS}
        self.assertEqual(by_key, {"cat": 2, "sat": 2, "insurance": 1, "intermountain": 0, "free_europe": 1, "liberty": 0, "congress": 0,
                                  "free_asia": 0, "afme": 0, "usnsa": 0, "encounter": 0})
        weights = sum(HOLDING[key].weight for key in opened)
        self.assertEqual(pair.twin.exposure, meter + weights - fp.raw("4"), "a forced sale brings no relief")
        self.assertGreater(pair.twin.retained, 0, "the insurance complex is still a company of the book")

    def test_the_meter_is_left_to_the_venture_module_where_it_runs(self):
        pair = Pair(self, money="10", k="20", exposure="50")
        # Two live conduits add two a year to the meter.
        pair.open(SLOT["congress"], 1950)
        pair.open(SLOT["free_europe"], 1950)
        pair.settle(1951, module_decays=True)
        self.assertEqual(pair.twin.exposure, fp.raw("52"))
        pair.settle(1952)
        self.assertEqual(pair.twin.exposure, fp.raw("50"))
        pair = Pair(self, exposure="99")
        pair.open(SLOT["congress"], 1950)
        pair.open(SLOT["free_europe"], 1950)
        pair.country.saved["cwic_vc_covert_exposure"] = pair.twin.exposure = fp.raw("99.5")
        pair.settle(1951, module_decays=True)
        self.assertEqual(pair.twin.exposure, 100 * ONE)
        pair = Pair(self, exposure="1")
        pair.settle(1951)
        self.assertEqual(pair.twin.exposure, 0)

    def test_the_course_of_the_record_step_by_step(self):
        pair = Pair(self, money="1000")
        seen, inquiry = [], None
        for step in cr.course_steps(BOOK):
            year = step[1] + 1 if step[0] == "settle" else step[-1]
            pair.scale(k_of(year))
            if step[0] == "settle":
                pair.settle(step[1], ban=step[2])
                if year == BOOK["rules"]["return_from_year"]:
                    inquiry = pair.twin.exposure
            elif step[0] == "open":
                self.assertTrue(pair.open(step[1], step[2]))
            elif step[0] == "close":
                pair.close(step[1], step[2])
            elif step[0] == "answer":
                self.assertTrue(pair.answer(step[1], step[2]))
            elif step[0] == "leave":
                pair.meter(pair.twin.exposure + fp.raw(cr.LEAVE_ADDS))
            else:
                self.assertGreater(pair.twin.exposure, fp.raw(cr.PRESS_ABOVE), "the record's own course meets the press of 1967 exposed")
                pair.meter(pair.twin.exposure - fp.raw(cr.PRESS_TAKES))
            seen.append(step[0])
        self.assertEqual(set(seen), {"settle", "open", "close", "leave", "press", "answer"})
        by_key = {key: pair.twin.state[slot] // ONE for key, slot in SLOT.items()}
        self.assertEqual(by_key, {"cat": 2, "sat": 2, "insurance": 1, "free_europe": 2, "liberty": 2, "congress": 2, "foundations": 0,
                                  "free_asia": 2, "afme": 2, "usnsa": 2, "encounter": 2,
                                  "atlas": 2, "u2": 2, "corona": 2, "harvest": 2, "oxcart": 2, "inqtel": 1,
                                  "intermountain": 2, "hexagon": HEXAGON_AT_THE_END, "hexagon_itek": 0})
        results = [(holding.slot, category) for holding in cr.holdings(BOOK) for category in holding.yields.values()]
        self.assertEqual(len(pair.country.logs),
                         sum(1 for kind in seen if kind in ("settle", "open", "close")) + len(ON_RECORD) + len(QUESTIONS) + len(results),
                         "one line a step of the book, one a delivery, one an answer and one a dated result")
        self.assertEqual(sorted(pair.country.bonuses), sorted([(holding.slot, holding.handover) for holding in ON_RECORD] + results))
        self.assertEqual(pair.twin.answered, [question.record * ONE for question in QUESTIONS])
        self.assertEqual(pair.country.pages, [], "a course of steps shows no page")
        # A book that hands each radio over in 1971, as the record does, has paid the sums the report of 1972 gives.
        radios = sum(-holding.flow(year) for holding in (HOLDING["free_europe"], HOLDING["liberty"]) for year in range(1949, 1971)) / ONE
        self.assertAlmostEqual(radios, 306.849270 + 158.833599, delta=0.05)
        self.assertLess(inquiry, fp.raw("29"), "below the mark of the module's event of 1975: the record's course meets the inquiry's milder side")
        self.assertEqual(inquiry, fp.raw(METER_AT_THE_INQUIRY), "on the record's course the inquiry of 1975 finds the book wound down, "
                                                   "and the programmes have added nothing to the meter")

    def test_the_reference_course_is_the_same_course(self):
        twin, lines = cr.historical_course(BOOK)
        pair = Pair(self, money="1000", k="20")
        for step in cr.course_steps(BOOK):
            if step[0] == "settle":
                pair.settle(step[1], ban=step[2])
            elif step[0] == "open":
                pair.open(step[1], step[2])
            elif step[0] == "close":
                pair.close(step[1], step[2])
            elif step[0] == "answer":
                self.assertTrue(pair.answer(step[1], step[2]))
            elif step[0] == "leave":
                pair.meter(pair.twin.exposure + fp.raw(cr.LEAVE_ADDS))
            else:
                pair.meter(pair.twin.exposure - fp.raw(cr.PRESS_TAKES))
        self.assertEqual((pair.twin.state, pair.twin.retained, pair.twin.paid, pair.twin.returned, pair.twin.exposure, pair.twin.money),
                         (twin.state, twin.retained, twin.paid, twin.returned, twin.exposure, twin.money))
        self.assertEqual((pair.twin.built, pair.twin.served, pair.twin.paid_tech), (twin.built, twin.served, twin.paid_tech))
        self.assertEqual([line[0] for line in lines], list(range(1949, 2002)))
        self.assertEqual(twin.state[SLOT["inqtel"]], ONE, "the course reaches the venture body of 1999")


class Programmes(unittest.TestCase):
    """The technical programmes: paid for in stages, in service with the last, and what they hand on."""

    def test_a_programme_is_paid_in_stages_and_serves_with_the_last(self):
        pair = Pair(self, money="10", k="20")
        u2 = SLOT["u2"]
        self.assertTrue(pair.open(u2, 1954))
        self.assertEqual(pair.twin.paid_tech, fp.raw("1.256"), "the first cheque")
        pair.settle(1954)
        self.assertEqual((pair.twin.built[u2], pair.twin.paid_tech), (0, fp.raw("1.256")), "the year of the contract is no stage")
        pair.settle(1955)
        self.assertEqual((pair.twin.built[u2], pair.twin.served[u2]), (ONE, 0))
        self.assertEqual(pair.country.saved["cwic_cb_mod_airforce_intel_factor"], 0, "nothing before it serves")
        self.assertEqual((pair.twin.building(), pair.twin.serving()), (1, 0))
        self.assertTrue(pair.country.modifier, "the book's modifier is on, and empty")
        pair.settle(1956)
        self.assertEqual((pair.twin.built[u2], pair.twin.served[u2]), (2 * ONE, 1957 * ONE))
        self.assertEqual(pair.country.saved["cwic_cb_mod_airforce_intel_factor"], fp.raw("0.1"))
        self.assertEqual(pair.country.saved["cwic_cb_mod_army_intel_factor"], fp.raw("0.05"))
        self.assertEqual((pair.twin.building(), pair.twin.serving()), (0, 1))
        self.assertEqual(pair.country.bonuses, [(u2, "air_recon")])
        self.assertEqual(pair.twin.paid_tech, fp.raw("35"), "the 35 million dollars the President authorised")
        self.assertIn(f"CWIC_COVERT;deliver;1957;{u2};0", pair.country.logs)
        for year in range(1957, 1973):
            pair.settle(year)
        self.assertEqual(pair.twin.paid_tech, fp.raw("35"), "nothing more is paid once it serves")
        self.assertEqual(pair.country.bonuses, [(u2, "air_recon")], "the bonus is handed on once")
        self.assertEqual(pair.twin.exposure, 0)

    def test_a_year_the_treasury_cannot_pay_is_a_year_lost(self):
        pair = Pair(self, money="10", k="20")
        harvest = SLOT["harvest"]                       # three stages of 5 million dollars: 100 thousandths each
        pair.open(harvest, 1958)
        pair.settle(1959)
        pair.money("0.05")
        pair.settle(1960)
        self.assertEqual((pair.twin.built[harvest], pair.twin.unpaid[harvest]), (ONE, ONE))
        self.assertEqual(pair.twin.money, fp.raw("0.05"), "an unpaid stage takes nothing")
        pair.money("10")
        pair.settle(1961)
        self.assertEqual((pair.twin.built[harvest], pair.twin.unpaid[harvest], pair.twin.served[harvest]), (2 * ONE, 0, 0))
        self.assertEqual(pair.country.bonuses, [])
        pair.settle(1962)
        self.assertEqual(pair.twin.served[harvest], 1963 * ONE, "a year later than the record's 1962")
        self.assertEqual(pair.country.saved["cwic_cb_mod_decryption_factor"], fp.raw("0.1"))

    def test_a_year_free_cash_cannot_pay_is_a_year_lost(self):
        pair = Pair(self, money="10", k="20")
        harvest = SLOT["harvest"]                       # three stages of 5 million dollars: 100 thousandths each
        pair.open(harvest, 1958)
        pair.settle(1959)
        money = pair.twin.money
        self.assertGreater(money, fp.raw("9"), "the treasury could pay the stage many times over")
        pair.trade_held(money - fp.raw("0.05"))         # all but a twentieth of a unit is set aside for trade bills
        pair.settle(1960)
        self.assertEqual((pair.twin.built[harvest], pair.twin.unpaid[harvest]), (ONE, ONE))
        self.assertEqual(pair.twin.money, money, "an unpaid stage takes nothing, and the held cash stays")
        pair.trade_held("0")
        pair.settle(1961)
        self.assertEqual((pair.twin.built[harvest], pair.twin.unpaid[harvest], pair.twin.served[harvest]), (2 * ONE, 0, 0))
        pair.settle(1962)
        self.assertEqual(pair.twin.served[harvest], 1963 * ONE, "a year later than the record's 1962")

    def test_a_programme_signed_late_takes_as_long(self):
        pair = Pair(self, money="100", k="20")
        oxcart = SLOT["oxcart"]
        pair.open(oxcart, 1970)
        for year in range(1970, 1976):
            pair.settle(year, ban=year >= 1975)
        self.assertEqual(pair.twin.served[oxcart], 1976 * ONE, "five stages from 1971")
        self.assertEqual(pair.twin.state[oxcart], ONE, "the ban of 1975 sells companies, not contracts")
        self.assertEqual(pair.twin.paid_tech, fp.raw("700"))

    def test_a_programme_ended_in_development_hands_nothing_on(self):
        pair = Pair(self, money="10", k="20")
        corona = SLOT["corona"]
        pair.open(corona, 1958)
        pair.settle(1959)
        pair.close(corona, 1960)
        self.assertEqual((pair.twin.state[corona], pair.twin.built[corona], pair.twin.served[corona]), (2 * ONE, ONE, 0))
        pair.settle(1960)
        pair.settle(1961)
        self.assertEqual(pair.country.bonuses, [])
        self.assertEqual(pair.twin.paid_tech, fp.raw("140"), "the stage paid is spent")
        self.assertFalse(pair.country.modifier)

    def test_the_venture_body_serves_at_once_and_is_paid_by_the_year(self):
        pair = Pair(self, money="10", k="20")
        inqtel = SLOT["inqtel"]
        pair.open(inqtel, 1999)
        self.assertEqual(pair.twin.paid_tech, fp.raw("28.7"))
        self.assertEqual((pair.twin.serving(), pair.twin.building()), (1, 0))
        self.assertEqual(pair.country.saved["cwic_cb_mod_civilian_intel_factor"], fp.raw("0.05"))
        pair.settle(1999)
        self.assertEqual(pair.twin.paid_tech, fp.raw("28.7"), "the year of the charter is paid by the charter")
        pair.settle(2000)
        pair.settle(2001)
        self.assertEqual(pair.twin.paid_tech, fp.raw("28.7") + fp.raw("37.27") + fp.raw("33"))
        pair.money("0")
        pair.settle(2002)
        self.assertEqual(pair.twin.unpaid[inqtel], ONE)
        self.assertEqual(pair.country.saved["cwic_cb_mod_civilian_intel_factor"], 0)
        self.assertEqual(pair.country.bonuses, [])

    def test_the_two_ledgers_keep_their_own_counts_and_sums(self):
        pair = Pair(self, money="100", k="20")
        for key, year in (("free_europe", 1949), ("congress", 1950), ("atlas", 1949), ("u2", 1954)):
            pair.open(SLOT[key], year)
        pair.settle(1955)
        saved = pair.country.saved
        self.assertEqual((saved["cwic_cb_held"], saved["cwic_cb_held_book"], saved["cwic_cb_serving"], saved["cwic_cb_building"]),
                         (4 * ONE, 2 * ONE, ONE, ONE))
        self.assertEqual(saved["cwic_cb_paid_tech"], fp.raw("0.95") + fp.raw("1.256") + fp.raw("16.872"))
        self.assertEqual(saved["cwic_cb_ui_paid_book"], fp.raw("0.05") + fp.raw("14.42") + fp.raw("0.46"))
        self.assertEqual(saved["cwic_cb_paid"], saved["cwic_cb_paid_tech"] + saved["cwic_cb_ui_paid_book"])

    def test_a_book_kept_before_the_programmes_grows_to_fit(self):
        country = BookCountry(fp.raw("10"), fp.raw("20"))
        old = len(BOOK_KEYS)
        radio = SLOT["free_europe"]
        country.arrays.update({"cwic_cb_state": [0] * old, "cwic_cb_since": [0] * old, "cwic_cb_unpaid": [0] * old})
        country.arrays["cwic_cb_state"][radio], country.arrays["cwic_cb_since"][radio] = ONE, 1949 * ONE
        country.flags.add("cwic_cb_has_book")
        country.modifier = True
        country.run("cwic_cb_sync")
        for name in bc.ARRAYS:
            self.assertEqual(len(country.arrays["cwic_cb_" + name]), len(BOOK["holdings"]), name)
        self.assertEqual(country.arrays["cwic_cb_state"][radio], ONE)
        self.assertEqual(country.saved["cwic_cb_mod_propaganda_mission_factor"], fp.raw("0.1"), "what was held still gives its effect")
        self.assertEqual((country.saved["cwic_cb_held_book"], country.saved["cwic_cb_serving"]), (ONE, 0))

    def test_every_stage_table_matches_the_pack(self):
        country = BookCountry(fp.raw("10"), fp.raw("20"))
        country.run("cwic_cb_seat_books")
        for holding in cr.holdings(BOOK):
            for index in range(len(holding.stages) + 1):
                country.temp.clear()
                country.temp["cwic_cb_slot"] = holding.slot * ONE
                country.arrays["cwic_cb_built"][holding.slot] = index * ONE
                country.run("cwic_cb_read_holding")
                country.run("cwic_cb_read_stage")
                self.assertEqual(country.temp["cwic_cb_stages"], len(holding.stages) * ONE)
                self.assertEqual(country.temp["cwic_cb_tech"], int(holding.tech) * ONE)
                self.assertEqual(country.temp["cwic_cb_stage_usd"], holding.stages[index] if index < len(holding.stages) else 0)


class Cameras(unittest.TestCase):
    """CORONA's dated results: Itek's camera generations, each handed on in the settlement of the year it first flew."""

    YEARS = (1961, 1962, 1963, 1967)

    def served(self, late=False):
        """CORONA signed in 1958 and settled to the end of 1960; late: the stage of 1960 could not be paid."""
        pair = Pair(self, money="1000", k="20")
        corona = SLOT["corona"]
        pair.open(corona, 1958)
        pair.settle(1958)
        pair.settle(1959)
        if late:
            pair.money("0.0001")
        pair.settle(1960)
        pair.money("1000")
        return pair, corona

    def test_the_pack_dates_each_camera_by_its_first_flight(self):
        entry = next(entry for entry in BOOK["holdings"] if entry["key"] == "corona")
        self.assertEqual([row["year"] for row in entry["yields"]], list(self.YEARS))
        for row, flown in zip(entry["yields"], ("30 August 1961", "27 February 1962", "24 August 1963", "15 September 1967")):
            self.assertIn(flown, row["quote"], row["text"])
            self.assertIn(row["source"], BOOK["sources"])
            self.assertTrue(row["text"].startswith("CORONA: the "), row["text"])
        self.assertEqual(HOLDING["corona"].yields, dict.fromkeys(self.YEARS, "electronics"))
        self.assertEqual([holding.key for holding in cr.holdings(BOOK) if holding.yields], ["corona"])
        gift = BOOK["design"]["yields"]
        self.assertEqual((gift["bonus"], gift["uses"]), (0.3, 1))
        self.assertLess(gift["bonus"], BOOK["design"]["handover"]["bonus"], "smaller than a delivered programme's")
        self.assertIn("electronics", gift["category_reason"])

    def test_the_tables_hand_on_what_the_pack_dates(self):
        names = bc.names(BOOK)
        found = re.findall(r"name = (\w+) bonus = ([\d.]+) uses = (\d+) category = (\w+)", names.tables.read_text(encoding="utf-8"))
        self.assertEqual({row for row in found if "_yield_" in row[0]},
                         {(f"{names.loc}_yield_corona_{year}", "0.3", "1", "electronics") for year in self.YEARS})
        # Each result has its own name in the text file, so the research screen shows which camera it was.
        text = bc.names(BOOK).yml.read_text(encoding="utf-8-sig")
        for year, camera in zip(self.YEARS, ("C''' camera", "MURAL stereo camera", "J-1 camera", "J-3 camera")):
            self.assertIn(f' {names.loc}_yield_corona_{year}:0 "CORONA: the {camera}"', text)

    def test_each_camera_is_handed_on_in_its_year_and_only_once(self):
        pair, corona = self.served()
        self.assertEqual(pair.twin.served[corona], 1961 * ONE)
        self.assertEqual(pair.country.bonuses, [(corona, "rocketry")], "the programme's own hand-over")
        for year in range(1961, 1972):
            pair.settle(year)
            wanted = sum(1 for flown in self.YEARS if flown <= year)
            self.assertEqual(pair.country.bonuses[1:], [(corona, "electronics")] * wanted, year)
        self.assertEqual([event for event in pair.twin.events if event[0] == "yield"], [("yield", year, corona) for year in self.YEARS])
        for year in self.YEARS:
            self.assertIn(f"CWIC_COVERT;yield;{year};{corona};{cr.service(BOOK)[1]}", pair.country.logs)

    def test_a_camera_that_flew_before_the_programme_served_is_lost(self):
        pair, corona = self.served(late=True)
        self.assertEqual((pair.twin.built[corona], pair.twin.served[corona]), (ONE, 0), "the second stage was not paid")
        pair.settle(1961)
        self.assertEqual(pair.twin.served[corona], 1962 * ONE, "a year after the record")
        self.assertNotIn(("yield", 1961, corona), pair.twin.events, "the year of the first camera went on the last stage")
        pair.settle(1962)
        pair.settle(1963)
        self.assertEqual([event for event in pair.twin.events if event[0] == "yield"], [("yield", 1962, corona), ("yield", 1963, corona)])

    def test_a_programme_that_is_ended_hands_on_no_later_camera(self):
        pair, corona = self.served()
        for year in range(1961, 1964):
            pair.settle(year)
        pair.close(corona, 1964)
        for year in range(1964, 1969):
            pair.settle(year)
        self.assertEqual([event[1] for event in pair.twin.events if event[0] == "yield"], [1961, 1962, 1963], "the J-3 of 1967 never flies")

    def test_the_course_of_the_record_hands_on_all_four(self):
        twin, _ = cr.historical_course(BOOK)
        self.assertEqual([event[1:] for event in twin.events if event[0] == "yield"], [(year, SLOT["corona"]) for year in self.YEARS])


class Questions(unittest.TestCase):
    """The dated questions of the record: put once, answered once, and what each answer opens."""

    DAY = QUESTIONS[0].day                              # 24 February 1965: Itek leaves the FULCRUM camera
    PAGE = bc.page_id(BOOK, QUESTIONS[0])

    def serving(self, money="1000", effects=None):
        """A book with CORONA in service, as the question asks."""
        pair = Pair(self, money=money, k="20")
        if effects:
            pair.country.effects = effects
        corona = SLOT["corona"]
        pair.open(corona, 1958)
        for year in (1958, 1959, 1960):
            pair.settle(year)
        self.assertTrue(pair.twin.in_service(corona))
        return pair

    def test_the_question_is_the_one_the_pack_gives(self):
        question = QUESTIONS[0]
        self.assertEqual((len(QUESTIONS), question.number, question.day.isoformat()), (2, 1, "1965-02-24"))
        self.assertEqual(question.needs, [SLOT["corona"]])
        self.assertEqual((question.record, question.pays, question.tech), (1, [fp.raw("0.25"), 0], True))
        self.assertEqual(cr.gates(BOOK), {"hexagon": (0, 1), "hexagon_itek": (0, 2)})
        self.assertEqual(self.PAGE, "cwic_cb.1")
        # Each service has its own hundred ids.
        import collections
        other = collections.namedtuple("Q", "number")(7)
        self.assertEqual(bc.page_id(BOOKS[1], other), f"cwic_cb.{cr.service(BOOKS[1])[1] * 100 + 7}")

    def test_it_is_put_once_on_its_day_to_a_book_that_holds_in_service_what_it_names(self):
        day, corona = self.DAY, SLOT["corona"]
        pair = Pair(self)
        self.assertEqual(pair.ask(day), [], "an empty book is asked nothing")
        pair.open(corona, 1958)
        pair.settle(1958)
        pair.settle(1959)
        self.assertEqual(pair.ask(day), [], "under contract is not in service")
        pair.settle(1960)
        self.assertEqual(pair.ask(day - datetime.timedelta(days=1)), [], "the day before")
        self.assertEqual(pair.ask(day), [1])
        self.assertEqual(pair.country.pages, [self.PAGE])
        self.assertEqual((pair.twin.asked, pair.twin.answered), ([ONE, 0], [0, 0]), "put, and a person has still to answer")
        self.assertEqual(pair.country.logs[-1].split(";")[1], "settle", "putting it logs nothing")
        for later in (1, 30, 400):
            self.assertEqual(pair.ask(day + datetime.timedelta(days=later)), [], "it is put once")
        self.assertEqual(pair.country.pages, [self.PAGE])

    def test_it_comes_late_to_a_book_that_signs_late_and_never_to_one_that_has_ended_the_programme(self):
        corona = SLOT["corona"]
        pair = Pair(self)
        pair.open(corona, 1966)
        for year in (1966, 1967):
            pair.settle(year)
            self.assertEqual(pair.ask(datetime.date(year + 1, 3, 1)), [])
        pair.settle(1968)
        self.assertEqual(pair.ask(datetime.date(1969, 3, 1)), [1])
        ended = self.serving()
        ended.close(corona, 1964)
        self.assertEqual(ended.ask(self.DAY), [])
        self.assertEqual(ended.country.pages, [])

    def test_the_ai_takes_the_answer_of_the_record_on_the_day(self):
        pair = self.serving()
        before, money = pair.twin.paid_tech, pair.twin.money
        self.assertEqual(pair.ask(self.DAY, human=False), [1])
        self.assertEqual(pair.country.pages, [], "no page for a country the AI plays")
        self.assertEqual((pair.twin.asked, pair.twin.answered), ([ONE, 0], [ONE, 0]))
        self.assertEqual(pair.twin.paid_tech, before + fp.raw("0.25"), "the 250,000 dollars of the hand-over")
        self.assertEqual(pair.twin.money, money - fp.raw("0.005"), "0.25 million dollars at 20 a million: 5 thousandths")
        self.assertEqual(pair.country.logs[-1], "CWIC_COVERT;answer;1;1;1;0")
        self.assertEqual(pair.ask(self.DAY + datetime.timedelta(days=1), human=False), [])
        # And the AI's own decision then finds the record's line, and not the other.
        self.assertFalse(pair.open(SLOT["hexagon_itek"], 1966))
        self.assertTrue(pair.open(SLOT["hexagon"], 1966))

    def test_each_answer_opens_its_own_line_and_closes_the_other(self):
        decisions = get(parse(bc.DECISIONS.read_text(encoding="utf-8")), bc.TECH_CATEGORY)
        for choice, own, other in ((1, "hexagon", "hexagon_itek"), (2, "hexagon_itek", "hexagon")):
            pair = self.serving()
            for key in (own, other):
                self.assertFalse(pair.open(SLOT[key], 1965), "before the answer neither line can be contracted for")
            pair.ask(self.DAY)
            self.assertEqual(pair.country.saved[f"cwic_cb_ui_passed_{SLOT[other]}"], 0, "nothing is passed by before the answer")
            self.assertTrue(pair.answer(1, choice))
            self.assertFalse(pair.open(SLOT[other], 1967))
            self.assertTrue(pair.open(SLOT[own], 1967))
            saved = pair.country.saved
            self.assertEqual((saved[f"cwic_cb_ui_passed_{SLOT[own]}"], saved[f"cwic_cb_ui_passed_{SLOT[other]}"]), (0, ONE))
            # The decision is offered by the same answer.
            visible = get(get(decisions, f"CWIC_cb_open_{own}"), "visible")
            self.assertIn(("check_variable", "=", [("cwic_cb_answered^0", "=", str(choice))]), visible)
        for key in TECH_KEYS:
            if HOLDING[key].gate is None:
                self.assertNotIn("cwic_cb_answered", str(get(get(decisions, f"CWIC_cb_open_{key}"), "visible")), key)

    def test_the_first_answer_stands_and_its_payment_is_made_once(self):
        pair = self.serving()
        pair.ask(self.DAY)
        before = pair.twin.paid_tech
        self.assertTrue(pair.answer(1, 1))
        money = pair.twin.money
        self.assertEqual(pair.twin.paid_tech, before + fp.raw("0.25"))
        for choice in (1, 2):
            self.assertFalse(pair.answer(1, choice))
        self.assertEqual((pair.twin.paid_tech, pair.twin.money, pair.twin.answered), (before + fp.raw("0.25"), money, [ONE, 0]))
        self.assertEqual(sum(1 for line in pair.country.logs if line.startswith("CWIC_COVERT;answer;")), 1)
        self.assertEqual(pair.twin.events[-1], ("answer", 1, 1, 1))

    def test_the_other_answer_pays_nothing(self):
        pair = self.serving()
        pair.ask(self.DAY)
        before, money = pair.twin.paid_tech, pair.twin.money
        self.assertTrue(pair.answer(1, 2))
        self.assertEqual((pair.twin.paid_tech, pair.twin.money), (before, money))
        self.assertEqual(pair.country.logs[-1], "CWIC_COVERT;answer;1;2;0;0")
        self.assertFalse(pair.answer(1, 1), "and the record's answer can no longer be given")

    def test_an_answer_the_book_does_not_have_changes_nothing(self):
        pair = self.serving()
        lines = len(pair.country.logs)
        for number, choice in ((1, 0), (1, 3), (1, -1), (3, 1), (0, 1), (-1, 2)):
            self.assertFalse(pair.answer(number, choice), (number, choice))
        self.assertEqual((pair.twin.asked, pair.twin.answered, len(pair.country.logs)), ([0, 0], [0, 0], lines))

    def test_left_unanswered_it_takes_the_answer_of_the_record_at_the_settlement(self):
        pair = self.serving()
        pair.settle(1964)
        self.assertEqual(pair.twin.answered, [0, 0], "a question not yet put is not answered for the book")
        pair.ask(self.DAY)
        lines = len(pair.country.logs)
        pair.settle(1965)
        self.assertEqual((pair.twin.answered, pair.twin.events[-1]), ([ONE, 0], ("answer", 1, 1, 1)))
        self.assertEqual([line.split(";")[1] for line in pair.country.logs[lines:]], ["answer", "settle"], "the answer first, then the year")
        pair.settle(1966)
        self.assertEqual(sum(1 for event in pair.twin.events if event[0] == "answer"), 1, "it lapses once")
        self.assertFalse(pair.answer(1, 2), "the page left open answers nothing afterwards")
        self.assertTrue(pair.open(SLOT["hexagon"], 1966))

    def test_a_payment_the_treasury_cannot_make_leaves_the_answer_standing(self):
        for held in (None, "999"):
            pair = self.serving()
            pair.ask(self.DAY)
            if held:
                pair.trade_held(pair.twin.money - fp.raw("0.004"))      # all but 4 thousandths is held for trade bills
            else:
                pair.money("0.004")                                      # the hand-over asks 5 thousandths
            before, money = pair.twin.paid_tech, pair.twin.money
            self.assertTrue(pair.answer(1, 1))
            self.assertEqual(pair.twin.events[-1], ("answer", 1, 1, 0))
            self.assertEqual((pair.twin.paid_tech, pair.twin.money, pair.twin.answered), (before, money, [ONE, 0]))
            self.assertEqual(pair.country.logs[-1], "CWIC_COVERT;answer;1;1;0;0")
            pair.trade_held("0")
            pair.money("100")
            self.assertTrue(pair.open(SLOT["hexagon"], 1966), "the line is open all the same")

    def test_the_line_the_record_did_not_take_serves_as_the_record_s_and_hands_on_less(self):
        served = {}
        for choice, key in ((1, "hexagon"), (2, "hexagon_itek")):
            pair = self.serving()
            pair.answer(1, choice)
            slot = SLOT[key]
            self.assertTrue(pair.open(slot, 1966))
            for index in range(len(HOLDING[key].stages) + 1):
                pair.settle(1966 + index)
            self.assertTrue(pair.twin.in_service(slot))
            # BookCountry checks the size of each bonus as it is given: 0.5 for the record's line, 0.3 for Itek's.
            self.assertEqual(pair.country.bonuses[-1], (slot, HOLDING[key].handover))
            served[key] = {token: pair.country.saved["cwic_cb_mod_" + token] for token in cr.MODIFIERS}
        self.assertEqual(served["hexagon"], served["hexagon_itek"], "in service the two lines give the same")
        self.assertEqual((bc.num(HOLDING["hexagon"].handover_bonus), bc.num(HOLDING["hexagon_itek"].handover_bonus)), ("0.5", "0.3"))

    def test_a_book_kept_before_the_questions_grows_to_fit_and_is_then_asked(self):
        country = BookCountry(fp.raw("100"), fp.raw("20"), 1965)
        old, corona = 13, SLOT["corona"]                                 # the holdings before Intermountain and HEXAGON
        self.assertLess(corona, old)
        for name in bc.ARRAYS:
            country.arrays["cwic_cb_" + name] = [0] * old
        country.arrays["cwic_cb_state"][corona], country.arrays["cwic_cb_since"][corona] = ONE, 1958 * ONE
        country.arrays["cwic_cb_built"][corona], country.arrays["cwic_cb_served"][corona] = 2 * ONE, 1961 * ONE
        country.saved["cwic_cb_service"] = 0
        country.flags.add("cwic_cb_has_book")
        country.modifier = True
        country.today = self.DAY
        country.step("cwic_cb_maybe_ask")
        for name in bc.ARRAYS:
            self.assertEqual(len(country.arrays["cwic_cb_" + name]), len(BOOK["holdings"]), name)
        self.assertEqual((country.arrays["cwic_cb_asked"], country.arrays["cwic_cb_answered"]), ([ONE, 0], [0, 0]))
        self.assertEqual(country.pages, [self.PAGE])

    def test_the_daily_pulse_asks_every_country_that_keeps_a_book(self):
        pulse = EFFECTS["cwic_cb_pulse"]
        every = [row for key, _, row in pulse if key == "every_country"]
        self.assertEqual(every[-1], [("limit", "=", [("has_country_flag", "=", "cwic_cb_has_book")]), ("cwic_cb_maybe_ask", "=", "yes")])
        country = BookCountry(fp.raw("100"), 0, 1965)
        country.saved.update({"global.cwic_stock_k": fp.raw("21.5"), "global.cwic_stock_day": 716000 * ONE})
        country.run("cwic_cb_pulse")                                    # seats the book
        corona = SLOT["corona"]
        country.arrays["cwic_cb_state"][corona], country.arrays["cwic_cb_built"][corona] = ONE, 2 * ONE
        for today, pages in ((datetime.date(1965, 2, 23), []), (self.DAY, [self.PAGE]), (datetime.date(1965, 2, 25), [self.PAGE])):
            country.today = today
            country.saved["global.cwic_stock_day"] += ONE
            country.temp.clear()
            country.run("cwic_cb_pulse")
            self.assertEqual(country.pages, pages, today)

    def test_the_page_gives_the_answer_of_the_record_first_and_each_answer_its_own_step(self):
        pages = [row for key, _, row in parse(bc.EVENTS.read_text(encoding="utf-8")) if key == "country_event"]
        self.assertEqual([get(page, "id") for page in pages], [page for book in BOOKS for page in pages_of(book)])
        self.assertEqual(get(pages[0], "id"), self.PAGE)
        page = pages[0]
        self.assertEqual(get(page, "is_triggered_only"), "yes")
        options = [row for key, _, row in page if key == "option"]
        question = QUESTIONS[0]
        order = [question.record] + [number for number in (1, 2) if number != question.record]
        self.assertEqual(len(options), 2)
        for option, choice in zip(options, order):
            hidden = get(option, "hidden_effect")
            self.assertEqual(hidden, [("set_temp_variable", "=", [("cwic_cb_question", "=", "1")]),
                                      ("set_temp_variable", "=", [("cwic_cb_choice", "=", str(choice))]), ("cwic_cb_answer", "=", "yes")])
            self.assertEqual(get(get(option, "ai_chance"), "factor"), "1" if choice == question.record else "0")
        # What each line of the page says it does is what the step does.
        text = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$', bc.YML.read_text(encoding="utf-8-sig"), flags=re.MULTILINE))
        record, other = text[self.PAGE + ".a_tt"], text[self.PAGE + ".b_tt"]
        self.assertIn("250,000 dollars", record)
        self.assertIn("HEXAGON (Perkin-Elmer)", record)
        self.assertNotIn("not taken from the record", record)
        self.assertNotIn("pays", other)
        self.assertIn("HEXAGON (Itek)", other)
        self.assertIn(BOOK["design"]["counterfactual_note"], other)
        words = len(text[self.PAGE + ".d"].replace("\\n", " ").split())
        self.assertLessEqual(words, cr.QUESTION_MAX)

    def faulty(self, path, old, new):
        """The effects with one fault planted in a file's text."""
        text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        self.assertEqual(text.count(old), 1, old)
        return {**EFFECTS, **{key: value for key, _, value in parse(text.replace(old, new))}}

    def test_a_planted_fault_is_found(self):
        corona = f"check_variable = {{ cwic_cb_state^{SLOT['corona']} = 1 }} check_variable = {{ cwic_cb_built^{SLOT['corona']} > 1 }}"

        def asked_without_the_programme(effects):
            pair = Pair(self)
            pair.country.effects = effects
            pair.ask(self.DAY)

        def asked_twice(effects):
            pair = self.serving(effects=effects)
            pair.ask(self.DAY)
            pair.ask(self.DAY + datetime.timedelta(days=1))

        def answered_twice(effects):
            pair = self.serving(effects=effects)
            pair.answer(1, 1)
            pair.answer(1, 2)

        def other_line(effects):
            pair = self.serving(effects=effects)
            pair.answer(1, 1)
            pair.open(SLOT["hexagon_itek"], 1966)

        def lapsed(effects):
            pair = self.serving(effects=effects)
            pair.ask(self.DAY)
            pair.settle(1965)

        def answered(effects):
            pair = self.serving(effects=effects)
            pair.answer(1, 1)

        def asked_of_the_ai(effects):
            pair = self.serving(effects=effects)
            pair.ask(self.DAY, human=False)

        day = f"{self.DAY.year}.{self.DAY.month}.{self.DAY.day}"
        faults = (
            ("the question is put without the programme", bc.TABLES, " " + corona + " }", " }", asked_without_the_programme),
            ("the question is put again", bc.TABLES, "\t\tset_variable = { cwic_cb_asked^0 = 1 }\n\t\tif = {\n\t\t\tlimit = { is_ai = yes }",
             "\t\tif = {\n\t\t\tlimit = { is_ai = yes }", asked_twice),
            ("the question is put a day late", bc.TABLES, f"date > {day}", f"date > {self.DAY.year}.{self.DAY.month}.{self.DAY.day + 1}",
             lambda effects: self.serving(effects=effects).ask(self.DAY)),
            ("a second answer is taken", ENGINE, "limit = { check_variable = { cwic_cb_answered^cwic_cb_q = 0 } }",
             "limit = { check_variable = { cwic_cb_answered^cwic_cb_q > -1 } }", answered_twice),
            ("the answer opens the other line too", ENGINE, "set_temp_variable = { cwic_cb_gate_ok = 0 }",
             "set_temp_variable = { cwic_cb_gate_ok = 1 }", other_line),
            ("the lapse gives the other answer", bc.TABLES,
             "check_variable = { cwic_cb_answered^0 = 0 } }\n\t\tset_temp_variable = { cwic_cb_question = 1 }\n\t\tset_temp_variable = { cwic_cb_choice = 1 }",
             "check_variable = { cwic_cb_answered^0 = 0 } }\n\t\tset_temp_variable = { cwic_cb_question = 1 }\n\t\tset_temp_variable = { cwic_cb_choice = 2 }",
             lapsed),
            ("nothing lapses", ENGINE, "\tcwic_cb_lapse = yes\n", "", lapsed),
            ("the hand-over is not paid", bc.TABLES, " set_temp_variable = { cwic_cb_answer_usd = 0.25 }", "", answered),
            ("the payment is counted in the wrong ledger", bc.TABLES,
             "limit = { check_variable = { cwic_cb_question = 1 } }\n\t\tset_temp_variable = { cwic_cb_tech = 1 }",
             "limit = { check_variable = { cwic_cb_question = 1 } }\n\t\tset_temp_variable = { cwic_cb_tech = 0 }", answered),
            ("the answer is not logged", ENGINE, 'log = "CWIC_COVERT;answer;', 'log = "CWIC_COVERT;asked;', answered),
            ("the AI is shown the page", bc.TABLES, "limit = { is_ai = yes }\n\t\t\tset_temp_variable = { cwic_cb_question = 1 }",
             "limit = { is_ai = no }\n\t\t\tset_temp_variable = { cwic_cb_question = 1 }", asked_of_the_ai),
        )
        for name, path, old, new, scene in faults:
            scene(EFFECTS)                                               # the scene itself passes on the files as they are
            effects = self.faulty(path, old, new)                        # outside the block below: a fault that is not planted fails here
            with self.assertRaises(AssertionError, msg=name):
                scene(effects)


class Pulse(unittest.TestCase):
    def country(self, year=1950):
        country = BookCountry(fp.raw("100"), 0, year)
        country.saved.update({"global.cwic_stock_k": fp.raw("21.5"), "global.cwic_stock_week": 250 * ONE, "global.cwic_stock_day": 711000 * ONE})
        return country

    def test_the_first_day_seats_the_book_and_settles_nothing(self):
        country = self.country()
        country.run("cwic_cb_pulse")
        self.assertIn("cwic_cb_has_book", country.flags)
        self.assertEqual(country.saved["global.cwic_cb_k"], fp.raw("21.5"))
        self.assertEqual(country.saved["global.cwic_cb_year"], 1950 * ONE)
        self.assertEqual(country.saved["global.cwic_cb_last_day"], 711000 * ONE)
        self.assertEqual(country.logs, [])

    def test_a_new_year_settles_the_year_that_ended_once(self):
        country = self.country()
        country.run("cwic_cb_pulse")
        country.temp.update({"cwic_cb_slot": SLOT["congress"] * ONE, "cwic_cb_open_year": 1950 * ONE})
        country.run("cwic_cb_open")
        for day in range(3):
            country.saved["global.cwic_stock_day"] += ONE
            country.temp.clear()
            country.run("cwic_cb_pulse")
        self.assertEqual(len(country.logs), 1, "the days of one year settle nothing")
        country.saved["global.year"] = 1951 * ONE
        for day in range(3):
            country.saved["global.cwic_stock_day"] += ONE
            country.temp.clear()
            country.run("cwic_cb_pulse")
        self.assertEqual([line.split(";")[1:3] for line in country.logs], [["open", "1950"], ["settle", "1950"]])
        self.assertEqual(country.saved["cwic_vc_covert_exposure"], 0, "1 for the Congress, less the year's 4, not below 0")

    def test_the_hook_runs_the_pulse_once_a_day(self):
        hook = get(get(get(parse(ON_ACTIONS.read_text(encoding="utf-8")), "on_actions"), "on_daily"), "effect")
        limit = get(get(hook, "if"), "limit")
        # The game's date variable moves every hour (seen in game, 2026-12-16): the day is the market's day number.
        self.assertNotIn("global.date", ON_ACTIONS.read_text(encoding="utf-8").split("on_actions", 1)[1])
        self.assertIn(("check_variable", "=", [("global.cwic_stock_day", ">", "0")]), limit)
        self.assertIn(("NOT", "=", [("check_variable", "=", [("global.cwic_cb_last_day", "=", "global.cwic_stock_day")])]), limit)
        self.assertIn(("cwic_cb_pulse", "=", "yes"), get(hook, "if"))
        self.assertEqual(EFFECTS["cwic_cb_pulse"][0], ("set_variable", "=", [("global.cwic_cb_last_day", "=", "global.cwic_stock_day")]))


class GameFixture(unittest.TestCase):
    """The test mod for the game, run here first: its script through the interpreter, its log through its own check."""

    def run_fixture(self, spoil=None, day_after=True, ai=False):
        import contextlib
        import io
        import tempfile
        files = fixture.render(BOOK)
        country = BookCountry(fp.raw("37.5"), fp.raw("23.4"), 1949)
        country.ai = ai
        country.today = datetime.date(1949, 5, 24)              # the day after the 1949 campaign begins
        country.saved.update({"global.cwic_stock_k": fp.raw("23.4"), "global.cwic_stock_day": 711000 * ONE})
        # The test mod's own files over the mod's: its steps, and its copy of the tables.
        country.effects = dict(EFFECTS)
        for name in ("common/scripted_effects/zz_cwic_covert_fixture_effects.txt", fixture.TABLES_COPY + bc.TABLES.name):
            country.effects.update({key: value for key, _, value in parse(files[name])})
        if spoil:
            country.effects[spoil] = []
        country.run("cwic_cb_seat_books")
        country.run("cwic_cbfx_run")
        # The day after, as the hooks would call them: the book's own pulse, then the fixture's last line.
        country.saved["global.cwic_stock_day"] += ONE
        country.temp.clear()
        if day_after:
            country.run("cwic_cb_pulse")
        country.temp.clear()
        country.run("cwic_cbfx_after")
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "game.log"
            log.write_text("".join(f"[12:00:00][effect.cpp:1]: {line}\n" for line in country.logs), encoding="utf-8")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                passed = fixture.check(log)
        return country, passed, printed.getvalue()

    def test_the_fixture_passes_its_own_check_here(self):
        country, passed, printed = self.run_fixture()
        self.assertTrue(passed, printed)
        self.assertNotIn("FAIL", printed)
        self.assertIn(fixture.MARKER, country.logs)
        self.assertTrue(country.logs[-1].startswith(fixture.AFTER + ";1949;1949;6"), country.logs[-1])
        self.assertEqual(country.saved["cwic_vc_covert_exposure"], 0, "the meter is put back")
        # It leaves the country as it found it, with the President's leave and an empty book.
        self.assertEqual(country.saved["currentMoney"], fp.raw("37.5"))
        self.assertEqual(country.saved["global.cwic_cb_k"], fp.raw("23.4"))
        self.assertEqual(country.arrays["cwic_cb_state"], [0] * len(BOOK["holdings"]))
        self.assertNotIn("cwic_vc_church_committee_ban", country.global_flags)
        self.assertIn("cwic_vc_covert_channel_authorized", country.flags)
        self.assertFalse(country.modifier)

    def test_the_fixture_passes_for_a_country_the_ai_plays(self):
        country, passed, printed = self.run_fixture(ai=True)
        self.assertTrue(passed, printed)
        self.assertIn("the AI's country is asked by the book's own step", printed)
        self.assertIn(fixture.MARKER.replace("complete", "who;1"), country.logs)
        self.assertEqual(country.pages, [])

    def test_the_fixture_shows_a_person_no_page(self):
        country, passed, printed = self.run_fixture()
        self.assertIn("left unanswered, it takes the record's answer", printed)
        self.assertEqual(country.pages, [], "the page is met by hand, after the fixture")
        self.assertEqual(country.arrays["cwic_cb_asked"], [0] * len(QUESTIONS), "and the clean book has still to be asked")

    def test_the_check_fails_when_the_game_differs(self):
        for spoil in ("cwic_cb_credit", "cwic_cb_read_flow"):
            _, passed, printed = self.run_fixture(spoil=spoil)
            self.assertFalse(passed, spoil)
            self.assertIn("FAIL", printed)
        # A step of the questions that does nothing fails part Q, alone or with the course.
        for spoil in ("cwic_cb_lapse", "cwic_cb_read_answer"):
            _, passed, printed = self.run_fixture(spoil=spoil)
            self.assertFalse(passed, spoil)
            self.assertIn("FAIL  Q", printed, spoil)

    def test_the_check_fails_when_the_day_after_brings_no_settlement(self):
        _, passed, printed = self.run_fixture(day_after=False)
        self.assertFalse(passed)
        self.assertEqual([line[:7] for line in printed.splitlines() if line.startswith("FAIL")], ["FAIL  T", "FAIL  T"], printed)

    def test_the_test_mod_lifts_the_dates_and_nothing_else(self):
        files = fixture.render(BOOK)
        lifted = files["common/decisions/" + bc.DECISIONS.name]
        real = bc.build_decisions(BOOK)
        self.assertNotIn("date <", lifted)
        without_expiry = re.sub(r"\t+date < [\d.]+\n", "", real)
        self.assertEqual(re.sub(r"date > [\d.]+", "date > X", lifted), re.sub(r"date > [\d.]+", "date > X", without_expiry))
        self.assertEqual(set(re.findall(r"date > ([\d.]+)", lifted)), {"1949.1.1"})
        self.assertEqual(bc.DECISIONS.read_text(encoding="utf-8"), real, "the mod's own file keeps its dates")
        # The tables: only the day of each question differs.
        lifted, real = files[fixture.TABLES_COPY + bc.TABLES.name], bc.build_tables(BOOK)
        self.assertEqual(re.sub(r"date > [\d.]+", "date > X", lifted), re.sub(r"date > [\d.]+", "date > X", real))
        self.assertEqual(set(re.findall(r"date > ([\d.]+)", lifted)), {"1949.1.1"})
        self.assertEqual(re.findall(r"date > ([\d.]+)", real), [f"{q.day.year}.{q.day.month}.{q.day.day}" for q in QUESTIONS],
                         "the mod's own tables put each question on its day")
        self.assertEqual(bc.TABLES.read_text(encoding="utf-8"), real)


if __name__ == "__main__":
    unittest.main()
