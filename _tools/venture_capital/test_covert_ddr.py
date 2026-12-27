"""Tests for the East German book (data/covert_book_ddr.json), on the frame test_covert.py holds.

The script is run, not imitated: the game files go through the offline interpreter and every value they leave
is compared with covert_reference.Book. What is new with this book is tested here: a third service beside the
other two, a book that keeps nothing back, a year table entered in dollars at each year's rate, an agreement
whose end waits for its delivery, and a question that opens a body paid by the year.
"""
import copy
import datetime
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "_tools" / "gui_preview"))
sys.path.insert(0, str(ROOT / "_tools" / "stock_market"))
sys.path.insert(0, str(ROOT / "_tools" / "venture_capital"))

import build_covert as bc  # noqa: E402
import covert_fixture as fixture  # noqa: E402
import covert_reference as cr  # noqa: E402
import fixedpoint as fp  # noqa: E402
import test_covert as tc  # noqa: E402
from guirender import get, parse  # noqa: E402

ONE = fp.SCALE
BOOK = cr.load("ddr")
N = bc.names(BOOK)
HOLDING = {holding.key: holding for holding in cr.holdings(BOOK)}
SLOT = {key: holding.slot for key, holding in HOLDING.items()}
EXPOSURE = {exposure.key: exposure for exposure in cr.exposures(BOOK)}
QUESTION = cr.questions(BOOK)[0]
DAY = QUESTION.day
ENTRY = {entry["key"]: entry for entry in BOOK["holdings"]}
# The sums of the year table of Drucksache 12/7600, p. 333, in million marks, as its entries add up for the years
# the book settles (1967 to 1989): the trading firms without the 33 of 1966.
TABLE = {"trading": 3760 - 33, "shops": 2416 + 711 + 501, "reserve": 9400, "tourism": 424}
MARKS, RATE = re.compile(r"(\d+(?:\.\d+)?) million"), re.compile(r" at (\d\.\d{4}) marks per dollar")


def pair(case, **options):
    return tc.Pair(case, book=BOOK, **options)


def events(twin, kind):
    return [event for event in twin.events if event[0] == kind]


def in_marks(row):
    """(million marks, marks per dollar) a yearly row's note gives: the last sum in million before the rate."""
    rate = RATE.search(row["note"])
    sums = MARKS.findall(row["note"][:rate.start()])
    assert rate and sums, row["note"]
    return float(sums[-1]), float(rate[1])


def conditions(block):
    """A decision's conditions with the tooltips' wrappers taken off."""
    out = []
    for key, op, value in block:
        if key == "custom_trigger_tooltip":
            out += [row for row in value if row[0] != "tooltip"]
        else:
            out.append((key, op, value))
    return out


def run_course(both, answers=None):
    """The pack's course through the script and the twin, step by step."""
    for step in cr.course_steps(BOOK, answers):
        if step[0] == "settle":
            both.settle(step[1], ban=step[2])
        elif step[0] == "open":
            both.case.assertTrue(both.open(step[1], step[2]), step)
        elif step[0] == "close":
            both.close(step[1], step[2])
        else:
            both.case.assertTrue(both.answer(step[1], step[2]), step)


class Pack(unittest.TestCase):
    def test_the_pack_has_no_problems(self):
        self.assertEqual(cr.problems(BOOK), [])
        self.assertEqual((cr.service(BOOK), cr.tag(BOOK)), (("ddr", 2), "DDR"))
        self.assertEqual([cr.service(book) for book in tc.BOOKS], [("usa", 0), ("sov", 1), ("ddr", 2), ("saf", 3)], "no service changes its place")

    def test_every_statement_from_the_record_has_its_source_and_quotation(self):
        cited = list(cr.cited(BOOK))
        self.assertGreater(len(cited), 200)
        for where, node in cited:
            self.assertIn(node["source"], BOOK["sources"], where)
            self.assertTrue(node["quote"].strip(), where)
        used = {node["source"] for _, node in cited} | set(BOOK["rules"]["dollars"]["sources"])
        self.assertEqual(set(BOOK["sources"]) - used, set(), "no source is listed that nothing cites")
        for key, source in BOOK["sources"].items():
            self.assertTrue(source["url"].startswith("https://"), key)

    def test_every_value_is_marked_record_or_design(self):
        for entry in BOOK["holdings"]:
            rows = [entry["open_usd_m"], entry["end"], *entry["yearly_usd_m"], *entry.get("stages_usd_m", [])]
            for row in rows:
                self.assertIn(row["basis"], cr.BASES, entry["key"])
                self.assertTrue(row.get("note") if row["basis"] == "design" else row.get("source"), entry["key"])
        # A sum in marks turned into dollars is never "sourced": the rate is another paper's.
        for key in TABLE:
            self.assertEqual({row["basis"] for row in ENTRY[key]["yearly_usd_m"]}, {"derived"}, key)

    def test_what_is_not_ascii_is_documentation_only(self):
        loose = [where for where, text in cr.strings(BOOK) if not text.isascii()]
        self.assertGreater(len(loose), 100, "the quotations are in the German of the papers")
        for where in loose:
            self.assertRegex(where, cr.DOCUMENTATION)
        for where in ("book.holdings[0].name", "book.holdings[0].text.open_desc", "book.questions[0].text[0]", "book.words.title",
                      "book.exposures[0].text", "book.holdings[6].yields[0].text", "book.questions[0].answers[0].name"):
            self.assertNotRegex(where, cr.DOCUMENTATION, "what the game shows is never excused")

    def test_each_line_of_the_year_table_adds_up_to_the_table_s_sum(self):
        for key, total in TABLE.items():
            rows = ENTRY[key]["yearly_usd_m"]
            self.assertEqual([row["from_year"] for row in rows], list(range(rows[0]["from_year"], 1990)), key)
            marks = 0
            for row in rows:
                sum_, rate = in_marks(row)
                self.assertEqual(row["value"], round(sum_ / rate, 3), f"{key} {row['from_year']}")
                self.assertIn("p. 333", row["place"])
                marks += sum_
            # The table's entries are rounded: a line of twenty of them may miss its printed sum by a few.
            self.assertLessEqual(abs(marks - total), 6, key)
        self.assertEqual(sum(in_marks(row)[0] for row in ENTRY["reserve"]["yearly_usd_m"]), 9400)
        self.assertEqual(ENTRY["trading"]["yearly_usd_m"][0]["from_year"], 1967, "the year of the order is a part year and is not settled")

    def test_the_rates_are_the_two_papers_figures(self):
        by_year = {row["from_year"]: in_marks(row)[1] for row in ENTRY["trading"]["yearly_usd_m"]}
        # 1967 to 1970: 100 over the Bulletin's cents a mark; from 1971 the average of the H.10 noon rates.
        for year, cents in ((1967, 25.084), (1968, 25.048), (1969, 25.491), (1970, 27.424)):
            self.assertEqual(by_year[year], round(100 / cents, 4))
            self.assertIn("frb-1971-12", ENTRY["trading"]["yearly_usd_m"][year - 1967]["note"])
        self.assertEqual((by_year[1971], by_year[1980], by_year[1985], by_year[1989]), (3.4830, 1.8175, 2.9420, 1.8808))
        self.assertIn("fed-h10-dem", ENTRY["trading"]["yearly_usd_m"][-1]["note"])

    def test_the_party_fund_pays_sixteen_million_marks_a_year(self):
        rows = ENTRY["party"]["yearly_usd_m"]
        self.assertEqual([row["from_year"] for row in rows], list(range(1972, 1990)))
        for row in rows:
            sum_, rate = in_marks(row)
            self.assertEqual((sum_, row["value"]), (16, -round(16 / rate, 3)))

    def test_the_branch_is_charged_the_fund_in_four_equal_parts(self):
        rows = ENTRY["hb4"]["yearly_usd_m"]
        self.assertEqual([row["from_year"] for row in rows], [1987, 1988, 1989])
        for row in rows:
            sum_, rate = in_marks(row)
            self.assertEqual((sum_ * 4, row["value"]), (1050, -round(262.5 / rate, 3)))
            self.assertEqual(row["basis"], "derived")

    def test_the_agreement_costs_the_first_payments_and_returns_the_sham_contract_s_sum(self):
        chip = HOLDING["chip256"]
        self.assertEqual(chip.open_usd + sum(chip.stages), fp.raw("8.5"))
        self.assertEqual((chip.stages, chip.end_usd), ([fp.raw("7.8")], fp.raw("7.8")))
        self.assertTrue(chip.end_needs_service)
        self.assertFalse(chip.end_sourced, "the sum is the record's, that it was paid is not said")
        self.assertEqual(chip.open_day.year + len(chip.stages) + 1, 1988)
        self.assertEqual([h.key for h in cr.holdings(BOOK) if h.end_needs_service], ["chip256"])

    def test_nothing_is_kept_in_this_book(self):
        self.assertEqual(BOOK["rules"]["retain_from_year"], BOOK["rules"]["return_from_year"])
        twin, lines = cr.historical_course(BOOK)
        self.assertEqual({line[4] for line in lines}, {0}, "nothing is ever kept in the book")
        self.assertEqual(twin.retained, 0)
        # About 17.2 billion marks less the 33 million of 1966, at the rates of the years, and the 7.8 million dollars.
        self.assertTrue(fp.raw("7700") < twin.returned < fp.raw("7900"), twin.returned / ONE)

    def test_no_holding_asks_leave_and_no_inquiry_closes_the_book(self):
        for holding in cr.holdings(BOOK):
            self.assertFalse(holding.needs_authority or holding.closed_by_inquiry or holding.sold_on_ban, holding.key)
        self.assertNotIn("ban", BOOK["rules"])
        decisions = N.decisions.read_text(encoding="utf-8")
        for name in ("cwic_vc_church_committee_ban", "cwic_vc_wisner_refused", "cwic_vc_covert_channel_authorized"):
            self.assertNotIn(name, decisions)
        self.assertEqual({step[0] for step in cr.course_steps(BOOK)}, {"settle", "open", "close", "answer"})

    def test_what_is_left_out_is_said(self):
        left = BOOK["design"]["left_out"]
        self.assertEqual(set(left) - {"note"}, {"ransom", "art", "arms", "waste", "credits", "reserve_at_the_end"})
        # No line of the book is paid by the release of prisoners or by what was taken from collectors.
        shown = N.yml.read_text(encoding="utf-8-sig").lower()
        for word in ("prisoner", "ransom", "antiques", "0628"):
            self.assertNotIn(word, shown)

    def test_a_problem_is_found(self):
        def planted(change):
            book = copy.deepcopy(BOOK)
            change(book)
            return " | ".join(cr.problems(book))

        def entry(book, key):
            return next(row for row in book["holdings"] if row["key"] == key)
        cases = [
            (lambda b: b["rules"].update(retain_from_year=1970), "profits are kept before they are returned"),
            (lambda b: entry(b, "trading")["end"].update(needs_service=True), "only a programme in stages can wait for service"),
            (lambda b: entry(b, "trading")["yearly_usd_m"][0].update(from_year=1966), "before the first full year"),
            (lambda b: entry(b, "trading")["text"].update(open_title="Kommerzielle Koordinierung f\u00fcr alle"), "not ASCII"),
            (lambda b: b["words"].update(treasury="der Staatshaushalt (gek\u00fcrzt)"), "not ASCII"),
            (lambda b: entry(b, "hb4")["opens_on"].update(answer="nobody"), "an answer no question of this book has"),
            (lambda b: entry(b, "hb4")["yields"][0].update(category="jet_engines"), "is not a category"),
            (lambda b: entry(b, "chip256")["stages_usd_m"].clear(), "can wait for service"),
            (lambda b: b["exposures"][1].update(year=1981), "one exposure a year"),
            (lambda b: b["exposures"][0]["hits"].append("nobody"), "must strike holdings"),
            (lambda b: b["service"].update(key="stasi"), "service.key"),
        ]
        for change, wanted in cases:
            self.assertIn(wanted, planted(change), wanted)


class Files(unittest.TestCase):
    def test_the_generated_files_match_the_pack(self):
        self.assertEqual(bc.drift(BOOK), [])

    def test_nothing_is_named_as_in_the_other_books(self):
        def defined(path):
            return {name for name, _, _ in parse(path.read_text(encoding="utf-8"))}

        def decisions(names):
            return {name for _, _, block in parse(names.decisions.read_text(encoding="utf-8")) for name, _, _ in block}

        def keys(names):
            return set(re.findall(r"^ ([\w.]+):0 ", names.yml.read_text(encoding="utf-8-sig"), flags=re.MULTILINE))

        def windows(names):
            types = get(parse(names.gui.read_text(encoding="utf-8")), "guiTypes")
            return {get(value, "name") for key, _, value in types if key == "containerWindowType"}
        for book in tc.BOOKS[:2]:
            other = bc.names(book)
            for part in ("tables", "decisions", "categories", "modifiers"):
                self.assertEqual(defined(getattr(N, part)) & defined(getattr(other, part)), set(), part)
            self.assertEqual(decisions(N) & decisions(other), set())
            self.assertEqual(keys(N) & keys(other), set())
            for part in ("sloc", "sgui"):
                mine, theirs = (set(re.findall(r"\bname = \"?(\w+)", getattr(names, part).read_text(encoding="utf-8"))) for names in (N, other))
                self.assertEqual(mine & theirs, set(), part)
            self.assertEqual(windows(N) & windows(other), set())
        self.assertEqual(len({path.name.lower() for path, _, _ in bc.all_outputs()}), len(bc.all_outputs()))
        self.assertEqual(bc.page_id(BOOK, QUESTION), "cwic_cb.201", "each service has its own hundred pages")

    def test_the_game_files_are_ascii(self):
        for path, _, encoding in bc.outputs(BOOK):
            text = path.read_text(encoding=encoding)
            self.assertTrue(text.replace("\u00a7", "").isascii(), path.name)
        events = bc.EVENTS.read_text(encoding="utf-8")
        self.assertTrue(events.isascii(), "a source's title is written without its marks in a comment")
        self.assertIn("Beschlussempfehlung", events)
        self.assertEqual(bc.plain("Beschlu\u00dfempfehlung f\u00fcr \u00c4mter"), "Beschlussempfehlung fur Amter")

    def test_every_text_key_the_files_use_is_written(self):
        text = N.yml.read_text(encoding="utf-8-sig")
        keys = set(re.findall(r"^ ([\w.]+):0 ", text, flags=re.MULTILINE))
        used = set(re.findall(r"localization_key = (\w+)", N.sloc.read_text(encoding="utf-8")))
        used |= set(re.findall(r'text = "(\w+)"', N.gui.read_text(encoding="utf-8")))
        used |= set(re.findall(r"tooltip = (\w+)", N.decisions.read_text(encoding="utf-8")))
        used |= set(re.findall(r"add_tech_bonus = \{ name = (\w+)", N.tables.read_text(encoding="utf-8")))
        page = bc.page_id(BOOK, QUESTION) + "."
        used |= {key for key in re.findall(r"(?:title|desc|name|custom_effect_tooltip) = ([\w.]+)", bc.EVENTS.read_text(encoding="utf-8"))
                 if key.startswith(page)}
        for category in (N.category, N.tech_category):
            for name, _, _ in get(parse(N.decisions.read_text(encoding="utf-8")), category):
                used |= {name, name + "_desc"}
            used |= {category, category + "_desc"}
        used.add(N.modifier)
        self.assertEqual(used - keys, set())
        self.assertEqual({key for key in keys - used if not re.fullmatch(rf"{N.loc}_row_\d+_\w+", key)}, set())
        self.assertIn(f"{N.loc}_tt_delivered", keys)
        self.assertNotIn("President", text, "no holding of this book asks leave")
        self.assertNotIn("kept in the book", text, "a book that keeps nothing shows no sum kept")
        self.assertNotIn("$", text)

    def test_a_year_table_is_said_by_its_first_largest_and_last_sum(self):
        text = N.yml.read_text(encoding="utf-8-sig")
        said = re.search(rf"^ {N.loc}_open_trading_tt:0 \"(.*)\"$", text, flags=re.MULTILINE)[1]
        self.assertIn("the sum of that year", said)
        self.assertEqual(len(re.findall(r"million dollars", said)), 3, "the first year's sum, the largest and the last")
        self.assertIn("from 1989 on", said)
        # A short table is still listed sum by sum, as in the other books.
        short = re.search(rf"^ {N.loc}_open_hb4_tt:0 \"(.*)\"$", text, flags=re.MULTILINE)[1]
        self.assertIn("from 1988", short)
        self.assertNotIn("the sum of that year", short)
        for line in re.findall(r"^ \w+_tt:0 \"(.*)\"$", text, flags=re.MULTILINE):
            self.assertLess(len(line), 700, line[:80])

    def test_the_decisions_stand_as_the_pack_says(self):
        parsed = parse(N.decisions.read_text(encoding="utf-8"))
        self.assertEqual([name for name, _, _ in parsed], [N.category, N.tech_category])
        for holding in cr.holdings(BOOK):
            decisions = get(parsed, N.tech_category if holding.tech else N.category)
            self.assertEqual(len(decisions), 2 * len(cr.books(BOOK, holding.tech)))
            opened, ended = get(decisions, f"{N.loc}_open_{holding.key}"), get(decisions, f"{N.loc}_end_{holding.key}")
            for block in (opened, ended):
                self.assertEqual(get(block, "allowed"), [("original_tag", "=", "DDR")])
            before = holding.open_day.fromordinal(holding.open_day.toordinal() - 1)
            self.assertIn(("date", ">", f"{before.year}.{before.month}.{before.day}"), get(opened, "visible"))
            self.assertIn("cwic_cb_can_pay", str(get(opened, "available")))
            for block, effect in ((opened, "cwic_cb_open"), (ended, "cwic_cb_end")):
                hidden = get(get(block, "complete_effect"), "hidden_effect")
                self.assertEqual(get(hidden, "set_temp_variable"), [("cwic_cb_slot", "=", str(holding.slot))])
                self.assertEqual(hidden[-1], (effect, "=", "yes"))
            self.assertEqual(get(get(ended, "ai_will_do"), "factor"), "1", "the record ends every holding of this book")
            # Only the agreement's end waits for its delivery.
            waits = "cwic_cb_served" in str(get(ended, "available", []))
            self.assertEqual(waits, holding.key == "chip256", holding.key)
        # The branch is offered only to a book that gave the record's answer.
        visible = get(get(get(parsed, N.tech_category), f"{N.loc}_open_hb4"), "visible")
        self.assertIn(("check_variable", "=", [("cwic_cb_answered^0", "=", "1")]), visible)

    def test_the_ledgers_fit_their_windows(self):
        windows = [value for key, _, value in get(parse(N.gui.read_text(encoding="utf-8")), "guiTypes") if key == "containerWindowType"]
        self.assertEqual(len(windows), 2)
        guis = get(parse(N.sgui.read_text(encoding="utf-8")), "scripted_gui")
        categories = parse(N.categories.read_text(encoding="utf-8"))
        for tech, window in zip((False, True), windows):
            category, sgui, name, _, lines = bc.ledger(BOOK, tech)
            self.assertEqual(lines, 2 if tech else 4, "the book proper has a line for the last exposure")
            self.assertEqual(get(window, "name"), name)
            self.assertEqual(get(get(categories, category), "scripted_gui"), sgui)
            self.assertEqual(get(get(guis, sgui), "window_name"), name)
            height = int(get(get(window, "size"), "height"))
            every = [value for key, _, value in window if key == "instantTextBoxType"]
            boxes = [box for box in every if not re.search(r"_(mf|wb1|wb2)$", get(box, "name"))]
            self.assertEqual(len(every), 4 * len(boxes), "the plain look and the stock screen's three")
            tc.check_table(self, window, get(guis, sgui), boxes, height, N.loc, cr.books(BOOK, tech), lines, meter=not tech)

    def test_the_tables_strike_and_hand_on_what_the_pack_says(self):
        tables = tc.blocks(N.tables)
        struck = get(tables[N.effect + "strike"], "if"), *[row for key, _, row in tables[N.effect + "strike"] if key == "else_if"]
        self.assertEqual(len(struck), len(EXPOSURE))
        for block, exposure in zip(struck, cr.exposures(BOOK)):
            self.assertIn(("check_variable", "=", [("cwic_cb_year", "=", str(exposure.year))]), get(block, "limit"))
        yields = re.findall(r"name = (\w+) bonus = ([\d.]+) uses = (\d+) category = (\w+)", N.tables.read_text(encoding="utf-8"))
        gift = BOOK["design"]["yields"]
        wanted = {(f"{N.loc}_yield_{h.key}_{year}", cr.literal(gift["bonus"]), str(gift["uses"]), category)
                  for h in cr.holdings(BOOK) for year, category in h.yields.items()}
        self.assertEqual({row for row in yields if "_yield_" in row[0]}, wanted)
        self.assertEqual(sorted(row[3] for row in wanted), ["computing_tech", "computing_tech", "hardware_tech", "transistor_tech"])

    def test_the_fixture_has_a_cast_for_this_book(self):
        cast = fixture.Cast(BOOK)
        self.assertEqual((cast.label, cast.tag, cast.stem), ("CWIC_CBFD", "DDR", "zz_cwic_covert_ddr_fixture"))
        for key, year in (*cast.cast["paid"], cast.cast["costly"], cast.cast["staged"]):
            self.assertGreaterEqual(year, HOLDING[key].open_day.year, key)
        for key, _ in cast.cast["paid"]:
            self.assertLess(HOLDING[key].flow(1973), 0, "paid by the year")
        self.assertGreater(HOLDING[cast.cast["costly"][0]].open_usd, 0)
        key, held, token = cast.cast["struck"]
        self.assertIn(token, HOLDING[held].effects)
        # Part X settles on for some years after the exposure: no other exposure may strike the same holding in them.
        looked = range(EXPOSURE[key].year - 2, EXPOSURE[key].year + EXPOSURE[key].severe + 3)
        others = [e.key for e in cr.exposures(BOOK) if e.key != key and SLOT[held] in e.slots and e.year in looked]
        self.assertEqual(others, [], "the look at one exposure runs into another")
        for book in tc.BOOKS:
            struck = fixture.CASTS[cr.service(book)[0]]["struck"]
            if struck:
                one = next(e for e in cr.exposures(book) if e.key == struck[0])
                slot = next(h.slot for h in cr.holdings(book) if h.key == struck[1])
                span = range(one.year - 2, one.year + one.severe + 3)
                self.assertEqual([e.key for e in cr.exposures(book) if e.key != one.key and slot in e.slots and e.year in span], [])
        files = fixture.render(BOOK)
        self.assertIn("common/decisions/" + N.decisions.name, files)
        self.assertIn("common/scripted_effects/" + N.tables.name, files, "the tables too, for the day of the question")


class Steps(unittest.TestCase):
    def test_the_country_is_seated_with_its_own_book(self):
        both = pair(self)
        self.assertEqual(both.country.saved["cwic_cb_service"], 2 * ONE)
        self.assertEqual(len(both.country.arrays["cwic_cb_state"]), len(BOOK["holdings"]))
        self.assertTrue(both.open(SLOT["trading"], 1966))
        both.settle(1966)
        both.settle(1967)
        self.assertTrue(all(line.endswith(";2") for line in both.country.logs))
        self.assertEqual(both.twin.holdings[0].key, "trading")

    def test_what_a_line_returns_goes_to_the_state_budget_in_its_year(self):
        both = pair(self, money="10", k="20")
        both.open(SLOT["trading"], 1966)
        both.settle(1966)
        self.assertEqual((both.twin.returned, both.twin.money), (0, fp.raw("10")), "the year of the order is not settled")
        both.settle(1967)
        first = fp.raw("9.783")                      # 39 million marks at 3.9866
        self.assertEqual((both.twin.returned, both.twin.retained), (first, 0))
        self.assertEqual(both.twin.money, fp.raw("10") + fp.raw("0.195"), "9.783 million dollars at 20 a million: 195 thousandths")
        self.assertEqual(both.twin.carry, fp.raw("0.66"), "and the rest of a thousandth is carried")
        both.settle(1968)
        self.assertEqual(both.twin.returned, first + fp.raw("13.777"))
        self.assertEqual(both.twin.retained, 0)

    def test_the_course_of_the_record_step_by_step(self):
        both = pair(self, money="1000")
        seen = 0
        for step in cr.course_steps(BOOK):
            year = step[1] + 1 if step[0] == "settle" else step[-1]
            both.scale(tc.k_of(year))
            if step[0] == "settle":
                both.settle(step[1], ban=step[2])
            elif step[0] == "open":
                self.assertTrue(both.open(step[1], step[2]))
            elif step[0] == "answer":
                self.assertTrue(both.answer(step[1], step[2]))
            else:
                both.close(step[1], step[2])
            self.assertEqual(both.twin.retained, 0, step)
            seen += 1
        twin = both.twin
        self.assertEqual({key: twin.state[slot] // ONE for key, slot in SLOT.items()}, {key: 2 for key in SLOT}, "the record ends them all")
        # The papers serve from 1988, with the payment for 1987; every dated result is handed on, and each exposure is
        # met above its mark: the flight of 1981, the judgment of 1986, the arrests of 1989 (which strike two bodies).
        self.assertEqual([event[1:] for event in events(twin, "deliver")], [(1988, SLOT["chip256"])])
        self.assertEqual(sorted(event[1:] for event in events(twin, "yield")),
                         sorted((year, holding.slot) for holding in twin.holdings for year in holding.yields))
        self.assertEqual([event[1:] for event in events(twin, "strike")], [(1981, 1, 1, 1), (1986, 2, 1, 1), (1989, 3, 1, 2)])
        self.assertEqual(events(twin, "answer"), [("answer", 1, 1, 0)], "the record's answer, and nothing paid on the day")
        self.assertEqual(len(both.country.logs), seen - 1 + len(twin.events), "one line a step of the book, the answer's among the rest")
        self.assertEqual(len(both.country.bonuses), 5, "four dated results and the papers")
        self.assertEqual(twin.served[SLOT["chip256"]], 1988 * ONE)

    def test_the_reference_course_is_the_same_course(self):
        for answers in (None, {"fund_1986": "keep"}):
            both = pair(self, money="1000", k="20")
            run_course(both, answers)
            twin, lines = cr.historical_course(BOOK, answers=answers)
            for name in ("state", "since", "unpaid", "built", "served", "dark", "retained", "paid", "paid_tech", "returned", "exposure",
                         "money", "carry", "events", "answered"):
                self.assertEqual(getattr(twin, name), getattr(both.twin, name), name)
            self.assertEqual(lines[-1][-1], both.twin.exposure)
            if answers:
                self.assertEqual(twin.state[SLOT["hb4"]], 0, "the branch is never formed")
                self.assertEqual(len(events(twin, "yield")), 1, "only the buying offices' computers are handed on")

    def test_three_books_settled_in_one_pass_leave_each_other_alone(self):
        # In the game one effect settles every book in turn, and what one country's settlement left in the
        # temporary variables is still there for the next: this book after each of the others, and before.
        def by_year(book):
            before, banned = {}, {}
            for step in cr.course_steps(book):
                if step[0] == "settle":
                    banned[step[1]] = step[2]
                else:
                    before.setdefault(step[-1] - 1, []).append(step)
            return before, banned

        def settle(both, year, ban, leftovers):
            country = both.country
            (country.global_flags.add if ban else country.global_flags.discard)("cwic_vc_church_committee_ban")
            country.flags.discard("cwic_vc_has_positions")
            country.temp.clear()
            country.temp.update(leftovers)
            country.temp["cwic_cb_year"] = year * ONE
            country.run("cwic_cb_settle_year")
            both.twin.settle(year, both.k, ban=ban)
            both.same(f"settle {year} after another book", changed=True)
            return dict(country.temp)

        for order in ((tc.BOOKS[0], tc.BOOKS[1], BOOK), (BOOK, tc.BOOKS[1], tc.BOOKS[0])):
            pairs = [tc.Pair(self, money="2000", book=book) for book in order]
            plans = [by_year(book) for book in order]
            carried = 0
            for year in range(1948, 1993):
                # The settlement of the year for every book in turn, then each book's steps of the year after, as
                # the record orders them: a holding the record ends in 1990 is still held when 1989 is settled.
                leftovers = {}
                for both, (before, banned) in zip(pairs, plans):
                    if year in banned:
                        carried += len(leftovers)
                        leftovers = settle(both, year, banned[year], leftovers)
                for both, (before, banned) in zip(pairs, plans):
                    for step in before.get(year, []):
                        if step[0] == "open":
                            both.country.flags.add("cwic_vc_covert_channel_authorized")
                            self.assertTrue(both.open(step[1], step[2]))
                        elif step[0] == "close":
                            both.close(step[1], step[2])
                        elif step[0] == "answer":
                            self.assertTrue(both.answer(step[1], step[2]))
                        elif step[0] == "leave":
                            both.meter(both.twin.exposure + fp.raw(cr.LEAVE_ADDS))
                        else:
                            both.meter(both.twin.exposure - fp.raw(cr.PRESS_TAKES))
            self.assertGreater(carried, 400, "each later book met the earlier ones' leavings year after year")
            for both, book in zip(pairs, order):
                self.assertEqual(len(events(both.twin, "strike")), len(cr.exposures(book)))
                self.assertEqual(len(events(both.twin, "deliver")), sum(1 for h in cr.holdings(book) if h.stages and not h.off_record))
                self.assertEqual(len(events(both.twin, "answer")), len(cr.questions(book)))

    def test_the_agreement_is_paid_for_once_and_returns_the_sham_contract_s_sum(self):
        chip = SLOT["chip256"]
        both = pair(self, money="10", k="20")
        self.assertTrue(both.open(chip, 1986))
        self.assertEqual(both.twin.paid_tech, fp.raw("0.7"))
        both.settle(1986)
        self.assertEqual((both.twin.building(), both.twin.serving()), (1, 0), "the year of the agreement asks no stage")
        both.settle(1987)
        self.assertEqual((both.twin.paid_tech, both.twin.serving()), (fp.raw("8.5"), 1))
        self.assertEqual(both.country.bonuses, [(chip, "hardware_tech")])
        before = both.twin.money
        both.close(chip, 1988)
        self.assertEqual(both.twin.returned, fp.raw("7.8"))
        self.assertEqual(both.twin.money, before + fp.raw("0.156"), "7.8 million dollars at 20 a million")
        self.assertEqual(both.country.bonuses, [(chip, "hardware_tech")], "what was handed on stays")
        self.assertEqual(both.twin.exposure, 0, "the agreement is off the meter")

    def test_the_decision_to_destroy_the_papers_waits_for_their_delivery(self):
        chip = SLOT["chip256"]
        decisions = get(parse(N.decisions.read_text(encoding="utf-8")), N.tech_category)
        available = conditions(get(get(decisions, f"{N.loc}_end_chip256"), "available"))
        self.assertEqual(len(available), 2, "the day, and the delivery")
        both = pair(self, money="10")
        both.open(chip, 1986)
        both.settle(1986)
        both.country.today = datetime.date(1988, 2, 1)
        self.assertFalse(both.country.limit(available), "under contract: the first payment has bought nothing to destroy")
        both.settle(1987)
        # The game reads "date > D" as true on the day D itself, so the gate opens on the eve (as every gate of the books).
        both.country.today = datetime.date(1988, 1, 30)
        self.assertFalse(both.country.limit(available), "delivered, but before the visit of February 1988")
        both.country.today = datetime.date(1988, 2, 1)
        self.assertTrue(both.country.limit(available))
        # A year the state budget could not pay puts the delivery, and with it the decision, a year back.
        late = pair(self, money="10")
        late.open(chip, 1986)
        late.settle(1986)
        late.money("0.0001")
        late.settle(1987)
        late.country.today = datetime.date(1988, 6, 1)
        self.assertFalse(late.country.limit(available))
        late.money("10")
        late.settle(1988)
        late.country.today = datetime.date(1989, 1, 2)
        self.assertTrue(late.country.limit(available))

    def test_the_question_is_put_to_a_book_that_holds_the_trading_firms(self):
        self.assertEqual((QUESTION.number, DAY.isoformat(), QUESTION.record, QUESTION.pays), (1, "1986-01-29", 1, [0, 0]))
        self.assertEqual(QUESTION.needs, [SLOT["trading"]])
        self.assertEqual(cr.gates(BOOK), {"hb4": (0, 1)})
        empty = pair(self)
        self.assertEqual(empty.ask(DAY), [], "a book without the firms is asked nothing")
        both = pair(self)
        both.open(SLOT["trading"], 1966)
        self.assertEqual(both.ask(DAY - datetime.timedelta(days=1)), [])
        self.assertEqual(both.ask(DAY), [1])
        self.assertEqual(both.country.pages, ["cwic_cb.201"])
        self.assertEqual(both.ask(DAY + datetime.timedelta(days=30)), [], "it is put once")

    def test_only_the_record_s_answer_lets_the_branch_be_formed(self):
        hb4 = SLOT["hb4"]
        for choice, formed in ((1, True), (2, False)):
            both = pair(self)
            both.open(SLOT["trading"], 1966)
            self.assertFalse(both.open(hb4, 1986), "before the answer there is no money for a branch")
            both.ask(DAY)
            before = (both.twin.paid, both.twin.money)
            self.assertTrue(both.answer(1, choice))
            self.assertEqual((both.twin.paid, both.twin.money), before, "neither answer pays anything on the day")
            self.assertEqual(both.open(hb4, 1986), formed)
            self.assertEqual(both.country.saved[f"cwic_cb_ui_passed_{hb4}"], 0 if formed else ONE)
            self.assertFalse(both.answer(1, 3 - choice), "the first answer stands")

    def test_the_ai_takes_the_record_s_answer_and_an_unanswered_question_takes_it_at_the_settlement(self):
        ai = pair(self)
        ai.open(SLOT["trading"], 1966)
        self.assertEqual(ai.ask(DAY, human=False), [1])
        self.assertEqual((ai.country.pages, ai.twin.answered), ([], [ONE]))
        self.assertTrue(ai.open(SLOT["hb4"], 1986))
        person = pair(self)
        person.open(SLOT["trading"], 1966)
        person.ask(DAY)
        self.assertEqual(person.twin.answered, [0])
        person.settle(1986)
        self.assertEqual(person.twin.answered, [ONE], "left open, it takes the answer of the record")
        self.assertTrue(person.open(SLOT["hb4"], 1987))

    def test_the_branch_is_charged_by_the_year_and_hands_on_its_three_results(self):
        hb4 = SLOT["hb4"]
        both = pair(self, money="100")
        both.open(SLOT["trading"], 1966)
        both.answer(1, 1)
        both.open(hb4, 1986)
        both.settle(1986)
        self.assertEqual(both.twin.paid_tech, 0, "the year it is formed asks nothing")
        for year, sum_ in ((1987, "145.987"), (1988, "149.402"), (1989, "139.568")):
            before = both.twin.paid_tech
            both.settle(year)
            self.assertEqual(both.twin.paid_tech - before, fp.raw(sum_), year)
        self.assertEqual([event[1:] for event in events(both.twin, "yield")], [(1987, hb4), (1988, hb4), (1989, hb4)])
        self.assertEqual([category for _, category in both.country.bonuses], ["transistor_tech", "hardware_tech", "computing_tech"])
        self.assertEqual(both.twin.effects()["research_speed_factor"], 0, "it gives its results and no standing effect")

    def test_a_year_the_state_budget_cannot_pay_hands_nothing_on(self):
        hb4 = SLOT["hb4"]
        both = pair(self, money="100")
        both.open(SLOT["trading"], 1966)
        both.answer(1, 1)
        both.open(hb4, 1986)
        both.settle(1986)
        both.money("0.0001")
        both.close(SLOT["trading"], 1987)           # so that nothing the firms return pays the branch's year
        both.settle(1987)
        self.assertEqual(both.twin.unpaid[hb4], ONE)
        self.assertEqual(events(both.twin, "yield"), [], "the machines of 1987 are lost")
        both.money("100")
        both.settle(1988)
        self.assertEqual([event[1:] for event in events(both.twin, "yield")], [(1988, hb4)])

    def test_an_exposure_silences_what_it_names_for_the_milder_span_at_the_mark(self):
        exposure, slot = EXPOSURE["asbeck_1981"], SLOT["fronts"]
        for extra, severe in ((0, False), (ONE, True)):
            both = pair(self)
            both.open(slot, 1980)
            both.settle(1980)
            both.meter(exposure.above + extra - HOLDING["fronts"].weight + cr.decay(BOOK))
            both.settle(1981)
            twin = both.twin
            years = exposure.severe if severe else exposure.mild
            self.assertEqual(twin.events, [("strike", 1981, exposure.number, int(severe), 1)])
            self.assertEqual(twin.dark[slot], years * ONE)
            self.assertEqual(twin.exposure, exposure.above + extra - exposure.takes)
            self.assertEqual(twin.effects()["intel_network_gain_factor"], 0, "silenced, the firms give nothing")
            for passed in range(1, years + 1):
                both.settle(1981 + passed)
                self.assertEqual(twin.effects()["intel_network_gain_factor"] > 0, passed == years)

    def test_the_arrests_strike_both_bodies_and_pass_a_book_that_keeps_neither(self):
        both = pair(self, money="500")
        both.open(SLOT["trading"], 1966)
        both.answer(1, 1)
        both.open(SLOT["buying"], 1985)
        both.open(SLOT["hb4"], 1986)
        for year in range(1985, 1990):
            both.settle(year)
        struck = events(both.twin, "strike")
        self.assertEqual([event[1:3] for event in struck], [(1986, 2), (1989, 3)])
        self.assertEqual(struck[-1][-1], 2, "the buying offices and the branch")
        self.assertGreater(both.twin.dark[SLOT["hb4"]], 0)
        # The computers of 1986 were handed on before the judgment of that year silenced the offices.
        self.assertIn(("yield", 1986, SLOT["buying"]), both.twin.events)
        quiet = pair(self)
        quiet.open(SLOT["trading"], 1966)
        quiet.open(SLOT["party"], 1971)
        for year in range(1980, 1990):
            quiet.settle(year)
        self.assertEqual(events(quiet.twin, "strike"), [], "the firms that pay the budget and the party fund are struck by nothing")
        self.assertEqual(quiet.twin.last_strike, 0)

    def test_a_smaller_book_meets_the_flight_below_its_mark(self):
        # The record's course meets the flight of 1981 at 5.5, above the mark of 4. Without the party fund and the
        # buying offices the meter stands at 2, and the firms are silent for one year, not two.
        both = pair(self, money="100")
        for key, year in (("trading", 1966), ("shops", 1966), ("reserve", 1976), ("tourism", 1977), ("fronts", 1980)):
            both.open(SLOT[key], year)
        for year in range(1977, 1982):
            both.settle(year)
        self.assertEqual(events(both.twin, "strike"), [("strike", 1981, 1, 0, 1)])
        self.assertEqual(both.twin.dark[SLOT["fronts"]], EXPOSURE["asbeck_1981"].mild * ONE)
        record, _ = cr.historical_course(BOOK)
        self.assertEqual([event[3] for event in events(record, "strike")], [1, 1, 1], "the record's course meets all three above the mark")


if __name__ == "__main__":
    unittest.main()
