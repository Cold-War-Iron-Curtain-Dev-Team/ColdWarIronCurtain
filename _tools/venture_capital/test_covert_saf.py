"""Tests for the South African book (data/covert_book_saf.json), on the frame test_covert.py holds.

The script is run, not imitated: the game files go through the offline interpreter and every value they leave
is compared with covert_reference.Book. What is new with this book is tested here: a book of one ledger, a last
day after which nothing new is taken up, offers that hang on a condition of the campaign, an exposure that costs
the government something on a page of its own, and an end whose sum alone is not on record.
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
BOOK = cr.load("saf")
N = bc.names(BOOK)
HOLDING = {holding.key: holding for holding in cr.holdings(BOOK)}
SLOT = {key: holding.slot for key, holding in HOLDING.items()}
EXPOSURE = {exposure.key: exposure for exposure in cr.exposures(BOOK)}
SCANDAL = EXPOSURE["scandal_1978"]
MILD, SEVERE = bc.notice_id(BOOK, SCANDAL, False), bc.notice_id(BOOK, SCANDAL, True)
QUESTION = cr.questions(BOOK)[0]
DAY = QUESTION.day
ENTRY = {entry["key"]: entry for entry in BOOK["holdings"]}
RATE = re.compile(r"At (\d\.\d{4}) rand per dollar")
TEXT = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$', N.yml.read_text(encoding="utf-8-sig"), flags=re.MULTILINE))


def pair(case, **options):
    return tc.Pair(case, book=BOOK, **options)


def events(twin, kind):
    return [event for event in twin.events if event[0] == kind]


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


def decision(key):
    return get(get(parse(N.decisions.read_text(encoding="utf-8")), N.category), f"{N.loc}_{key}")


class Pack(unittest.TestCase):
    def test_the_pack_has_no_problems(self):
        self.assertEqual(cr.problems(BOOK), [])
        self.assertEqual((cr.service(BOOK), cr.tag(BOOK)), (("saf", 3), "SAF"))

    def test_every_statement_from_the_record_has_its_source_and_quotation(self):
        cited = list(cr.cited(BOOK))
        self.assertGreater(len(cited), 60)
        for where, node in cited:
            self.assertIn(node["source"], BOOK["sources"], where)
            self.assertTrue(node["quote"].strip(), where)
            self.assertLess(len(node["quote"].split()), 40, where)
        self.assertEqual(set(BOOK["sources"]) - {node["source"] for _, node in cited}, {"fed-h10-zar", "fed-h10-gbp"},
                         "only the two tables of rates are cited in the notes")
        for key, source in BOOK["sources"].items():
            self.assertTrue(source["url"].startswith("https://"), key)

    def test_a_sum_in_rand_is_turned_at_the_rate_of_its_own_year(self):
        # The Federal Reserve's noon rates, averaged by year.
        rates = {1974: 0.6806, 1975: 0.7408, 1976: 0.8707, 1977: 0.8697, 1978: 0.8695, 1979: 0.8424}
        rand = {"plan": {1974: 0.289, 1975: 0.589, 1976: 0.589, 1977: 0.589, 1978: 0.289},
                "point": {year: 2.82 for year in range(1974, 1979)},
                "affairs": {1975: 0.3, 1976: 0.3},
                "citizen": {1976: 12, 1977: 14, 1978: 5.90773273}}
        for key, sums in rand.items():
            entry = ENTRY[key]
            opened = int(entry["open"]["date"][:4])
            rows = {opened: entry["open_usd_m"], **{row["from_year"]: row for row in entry["yearly_usd_m"]}}
            self.assertEqual(set(rows), set(sums), key)
            for year, row in rows.items():
                self.assertEqual(float(RATE.search(row["note"])[1]), rates[year], f"{key} {year}")
                self.assertEqual(abs(row["value"]), round(sums[year] / rates[year], 3), f"{key} {year}")
                self.assertEqual(row["basis"], "derived", "the division is mine")
        self.assertAlmostEqual(sum(rand["point"].values()), 14.1, msg="what the magazine had from the secret funds")
        self.assertAlmostEqual(sum(rand["citizen"].values()), 31.90773273, msg="the commission's total for the newspaper")
        self.assertEqual(HOLDING["loan"].end_usd, fp.raw(cr.literal(round((7.05 - 6.35) / rates[1979], 3))))
        self.assertEqual(HOLDING["citizen"].end_usd, fp.raw(cr.literal(round(9.45 / rates[1979], 3))))

    def test_no_name_of_a_person_is_shown(self):
        # Offices, not persons: whether the texts may name them is the user's to say.
        for key, text in TEXT.items():
            for name in ("Rhoodie", "Mulder", "Vorster", "Botha", "Luyt", "McGoff", "Mostert", "Erasmus", "Sparrow", "Abramson",
                         "Pegg", "Jussen", "Spring", "Biko"):
                self.assertNotIn(name, text, key)

    def test_what_the_record_does_not_say_is_said_to_be_unknown(self):
        sale = ENTRY["upitn"]["end"]
        self.assertEqual((sale["basis"], sale["proceeds_usd_m"], sale["source"]), ("design", 0, "cjr-1979"))
        said = TEXT[f"{N.loc}_end_upitn_tt"]
        self.assertIn("The record takes this step in 1979. What came back to the State is not known.", said)
        self.assertNotIn(BOOK["design"]["counterfactual_note"], said)

    def test_what_is_left_out_is_said(self):
        left = BOOK["design"]["left_out"]
        self.assertEqual(set(left) - {"note"}, {"ccb", "allegations", "politicians", "hortors", "magazines", "readers", "church",
                                                "properties", "money_of_1973"})
        shown = " ".join(TEXT.values()).lower()
        for word in ("civil cooperation", "seychelles", "senate", "west africa", "norway", "hortors"):
            self.assertNotIn(word, shown)

    def test_the_book_gives_reach_and_nothing_else(self):
        allowed = {"propaganda_mission_factor", "opinion_gain_monthly_factor", "drift_defence_factor"}
        total = {}
        for effects in BOOK["design"]["effects"].values():
            for token, value in effects.items():
                self.assertIn(token, allowed)
                total[token] = total.get(token, 0) + value
        self.assertLessEqual(max(total.values()), 0.13 + 1e-9)
        # Only the shares in Britain return more than they cost, and that is on record.
        for holding in cr.holdings(BOOK):
            earns = holding.end_usd > holding.open_usd - sum(min(holding.flow(year), 0) for year in range(1973, 1980))
            self.assertEqual(earns, holding.key == "grampian", holding.key)
            self.assertLessEqual(max(holding.flow(year) for year in range(1973, 1990)), 0, "no project earns by the year")

    def test_a_closing_text_that_describes_a_day_waits_for_it(self):
        first = {key: ENTRY[key]["end"]["from"] for key in SLOT}
        self.assertEqual({key: value for key, value in first.items() if value != ENTRY[key]["open"]["date"]},
                         {"loan": "1979-06-04", "upitn": "1978-12-07", "citizen": "1978-12-08", "grampian": "1977-10-01"})
        for key in ("club", "plan", "point", "affairs"):
            text = ENTRY[key]["text"]["end_title"] + " " + ENTRY[key]["text"]["end_desc"]
            self.assertNotRegex(text, r"19[78]\d|commission|scandal|abolished", f"{key} can be ended on its first day")

    def test_a_problem_is_found(self):
        def planted(change):
            book = copy.deepcopy(BOOK)
            change(book)
            return " | ".join(cr.problems(book))

        def entry(book, key):
            return next(row for row in book["holdings"] if row["key"] == key)

        def pages(book):
            return book["exposures"][2]["pages"]
        cases = [
            (lambda b: b["service"]["offers_until"].update(date="1976-01-01"), "it opens after the book has stopped"),
            (lambda b: b["service"]["offers_until"].pop("source"), "service.offers_until: no source"),
            (lambda b: entry(b, "loan")["open"]["until"].pop("source"), "loan.open.until: no source"),
            (lambda b: entry(b, "loan")["open"]["until"].update(date="1974-09-01"), "loan.open.until: after its first day"),
            (lambda b: entry(b, "grampian")["open"]["until"].update(date="1978-06-15"), "grampian.open.until: after its first day, and before"),
            (lambda b: b["service"]["offers_while"].update(trigger="check_variable = { apartheidValue > 0"), "service.offers_while"),
            (lambda b: b["service"]["offers_while"].pop("reason"), "service.offers_while"),
            (lambda b: pages(b).pop("mild"), "one for each of"),
            (lambda b: pages(b)["mild"].update(record=True), "one of the two, and only one"),
            (lambda b: pages(b)["severe"].pop("record"), "one of the two, and only one"),
            (lambda b: pages(b)["severe"].update(costs={}), "a page takes something"),
            (lambda b: pages(b)["severe"]["costs"].update(political_power=50), "political_power 50 is not a cost"),
            (lambda b: pages(b)["severe"]["costs"].update(war_support=-0.05), "war_support -0.05 is not a cost"),
            (lambda b: pages(b)["mild"].update(text=["word " * 151]), "longer than 150 words"),
            (lambda b: pages(b)["mild"].update(text=["a sum of $5"]), "cannot carry"),
            (lambda b: pages(b)["mild"].update(option="x" * 51), "option: missing, too long"),
            (lambda b: entry(b, "loan")["end"].update(record_gap="Unknown."), "record_gap"),
            (lambda b: entry(b, "upitn")["end"].pop("source"), "record_gap"),
            (lambda b: entry(b, "citizen")["opens_on"].update(answer="nobody"), "an answer no question of this book has"),
        ]
        for change, wanted in cases:
            self.assertIn(wanted, planted(change), wanted)


class Files(unittest.TestCase):
    def test_the_generated_files_match_the_pack(self):
        self.assertEqual(bc.drift(BOOK), [])

    def test_nothing_is_named_as_in_the_other_books(self):
        for book in tc.BOOKS[:3]:
            other = bc.names(book)
            for part in ("tables", "decisions", "categories", "modifiers"):
                mine, theirs = ({name for name, _, _ in parse(getattr(names, part).read_text(encoding="utf-8"))} for names in (N, other))
                self.assertEqual(mine & theirs, set(), part)
            theirs = set(re.findall(r"^ ([\w.]+):0 ", other.yml.read_text(encoding="utf-8-sig"), flags=re.MULTILINE))
            self.assertEqual(set(TEXT) & theirs, set())
        self.assertEqual((bc.page_id(BOOK, QUESTION), MILD, SEVERE), ("cwic_cb.301", "cwic_cb.355", "cwic_cb.356"))
        every = [page for book in tc.BOOKS for page in tc.pages_of(book)]
        self.assertEqual(len(set(every)), len(every), "no two pages share an id")

    def test_the_game_files_are_ascii(self):
        for path, _, encoding in bc.outputs(BOOK):
            self.assertTrue(path.read_text(encoding=encoding).replace("\u00a7", "").isascii(), path.name)

    def test_every_text_key_the_files_use_is_written(self):
        used = set(re.findall(r"localization_key = (\w+)", N.sloc.read_text(encoding="utf-8")))
        used |= set(re.findall(r'text = "(\w+)"', N.gui.read_text(encoding="utf-8")))
        used |= set(re.findall(r"tooltip = (\w+)", N.decisions.read_text(encoding="utf-8")))
        mine = tuple(page + "." for page in tc.pages_of(BOOK))
        used |= {key for key in re.findall(r"(?:title|desc|name|custom_effect_tooltip) = ([\w.]+)", bc.EVENTS.read_text(encoding="utf-8"))
                 if key.startswith(mine)}
        for name, _, _ in get(parse(N.decisions.read_text(encoding="utf-8")), N.category):
            used |= {name, name + "_desc"}
        used |= {N.category, N.category + "_desc", N.modifier}
        self.assertEqual(used - set(TEXT), set())
        self.assertEqual({key for key in set(TEXT) - used if not re.fullmatch(rf"{N.loc}_row_\d+_\w+", key)}, set())
        for text in TEXT.values():
            self.assertNotIn("$", text)
            self.assertNotIn("kept in the book", text)

    def test_the_book_has_one_ledger(self):
        self.assertEqual(cr.ledgers(BOOK), (False,))
        self.assertEqual([len(cr.ledgers(book)) for book in tc.BOOKS], [2, 2, 2, 1])
        for path in (N.decisions, N.categories):
            self.assertEqual([name for name, _, _ in parse(path.read_text(encoding="utf-8"))], [N.category])
        windows = [value for key, _, value in get(parse(N.gui.read_text(encoding="utf-8")), "guiTypes") if key == "containerWindowType"]
        guis = get(parse(N.sgui.read_text(encoding="utf-8")), "scripted_gui")
        self.assertEqual((len(windows), len(guis)), (1, 1))
        for path in (N.decisions, N.categories, N.sgui, N.gui, N.yml):
            self.assertNotIn("covert_tech", path.read_text(encoding="utf-8-sig"), path.name)
        category, sgui, name, _, lines = bc.ledger(BOOK, False)
        window = windows[0]
        self.assertEqual((get(window, "name"), lines), (name, 4))
        height = int(get(get(window, "size"), "height"))
        every = [value for key, _, value in window if key == "instantTextBoxType"]
        boxes = [box for box in every if not re.search(r"_(mf|wb1|wb2)$", get(box, "name"))]
        self.assertEqual(len(every), 4 * len(boxes), "the plain look and the stock screen's three")
        tc.check_table(self, window, get(guis, sgui), boxes, height, N.loc, cr.books(BOOK, False), lines, meter=True)

    def test_the_decisions_stand_as_the_pack_says(self):
        decisions = get(parse(N.decisions.read_text(encoding="utf-8")), N.category)
        self.assertEqual(len(decisions), 2 * len(BOOK["holdings"]))
        for holding in cr.holdings(BOOK):
            opened, ended = decision(f"open_{holding.key}"), decision(f"end_{holding.key}")
            visible = get(opened, "visible")
            before = holding.open_day - datetime.timedelta(days=1)
            self.assertIn(("date", ">", f"{before.year}.{before.month}.{before.day}"), visible)
            last = {"loan": "1978.2.1", "grampian": "1977.10.1"}.get(holding.key, "1978.6.15")
            self.assertEqual([value for name, sign, value in visible if (name, sign) == ("date", "<")], [last], holding.key)
            self.assertIn(("check_variable", "=", [("apartheidValue", ">", "0")]), visible)
            # What is held can be ended after the department is gone, and whatever has become of the laws.
            self.assertNotIn("apartheidValue", str(ended))
            self.assertNotIn("1978.6.15", str(ended))
            for block, effect in ((opened, "cwic_cb_open"), (ended, "cwic_cb_end")):
                self.assertEqual(get(block, "allowed"), [("original_tag", "=", "SAF")])
                hidden = get(get(block, "complete_effect"), "hidden_effect")
                self.assertEqual(get(hidden, "set_temp_variable"), [("cwic_cb_slot", "=", str(holding.slot))])
                self.assertEqual(hidden[-1], (effect, "=", "yes"))
            self.assertEqual(get(get(ended, "ai_will_do"), "factor"), "1", "the record ends every holding of this book")
        self.assertIn(("check_variable", "=", [("cwic_cb_answered^0", "=", "1")]), get(decision("open_citizen"), "visible"))
        for book in tc.BOOKS[:3]:
            others = bc.names(book).decisions.read_text(encoding="utf-8")
            self.assertNotIn("apartheid", others)
            ends = [bc.game_date(cr.offered_until(book, h)) for h in cr.holdings(book) if cr.offered_until(book, h)]
            self.assertCountEqual(re.findall(r"date < ([\d.]+)", others), ends, "only the pack's own offers expire")

    def test_the_two_pages_cost_what_the_pack_says(self):
        pages = {get(row, "id"): row for key, _, row in parse(bc.EVENTS.read_text(encoding="utf-8")) if key == "country_event"}
        for page, case in ((MILD, "mild"), (SEVERE, "severe")):
            block, told = pages[page], SCANDAL.pages[case]
            self.assertEqual(get(block, "is_triggered_only"), "yes")
            options = [row for key, _, row in block if key == "option"]
            self.assertEqual(len(options), 1, "it asks nothing: what happened has happened")
            self.assertEqual(options[0], [("name", "=", page + ".a"), *((f"add_{name}", "=", cr.literal(value)) for name, value in told["costs"].items())])
            self.assertNotIn("hidden_effect", str(block), "the cost is shown to the player")
            words = len(TEXT[page + ".d"].replace("\\n", " ").split())
            self.assertLessEqual(words, cr.QUESTION_MAX + 10)
            self.assertEqual(BOOK["design"]["counterfactual_note"] in TEXT[page + ".d"], case == "mild", "the page the record did not meet says so")
        self.assertEqual(SCANDAL.pages["severe"]["costs"], {"political_power": -150, "stability": -0.05})
        self.assertEqual(SCANDAL.pages["mild"]["costs"], {"political_power": -40})

    def test_the_fixture_has_a_cast_for_this_book(self):
        cast = fixture.Cast(BOOK)
        self.assertEqual((cast.label, cast.tag, cast.stem), ("CWIC_CBFP", "SAF", "zz_cwic_covert_saf_fixture"))
        self.assertEqual(len({row["label"] for row in fixture.CASTS.values()}), len(fixture.CASTS))
        for key, year in (*cast.cast["paid"], cast.cast["costly"]):
            self.assertGreaterEqual(year, HOLDING[key].open_day.year, key)
        self.assertGreater(HOLDING[cast.cast["costly"][0]].open_usd, 0)
        key, held, token = cast.cast["struck"]
        self.assertIn(token, HOLDING[held].effects)
        self.assertEqual([e.key for e in cr.exposures(BOOK) if SLOT[held] in e.slots], [key], "no other exposure strikes it")
        files = fixture.render(BOOK)
        look = files[f"common/decisions/{cast.stem}_decisions.txt"]
        self.assertIn(f"{N.category} = {{", look, "a book of one ledger has the fixture's own decision there")
        lifted = files["common/decisions/" + N.decisions.name]
        self.assertNotIn("date <", lifted, "the last day would close every offer in 1949's copy only if it had one")
        self.assertIn("apartheidValue", lifted, "the condition of the campaign stays")


class Steps(unittest.TestCase):
    def test_the_country_is_seated_with_its_own_book(self):
        both = pair(self)
        self.assertEqual(both.country.saved["cwic_cb_service"], 3 * ONE)
        self.assertEqual(len(both.country.arrays["cwic_cb_state"]), len(BOOK["holdings"]))
        self.assertTrue(both.open(SLOT["club"], 1973))
        both.settle(1973)
        both.settle(1974)
        self.assertTrue(all(line.endswith(";3") for line in both.country.logs))

    def offered(self, both, key, today, laws="0.025"):
        both.country.today = today
        both.country.saved["apartheidValue"] = fp.raw(laws)
        both.country.flags.add("cwic_cb_has_book")
        return both.country.limit(get(decision(f"open_{key}"), "visible"))

    def test_nothing_is_offered_before_its_day_or_after_the_department(self):
        both = pair(self)
        # The game reads "date > D" as true on the day D itself, so a gate opens on the eve, as every gate of the books.
        for today, wanted in ((datetime.date(1973, 7, 26), False), (datetime.date(1973, 7, 28), True), (datetime.date(1978, 6, 14), True),
                              (datetime.date(1978, 6, 15), False), (datetime.date(1985, 1, 1), False)):
            self.assertEqual(self.offered(both, "club", today), wanted, today)
        # What was sold to another cannot be bought any more, though the book goes on.
        for key, last in (("loan", datetime.date(1978, 2, 1)), ("grampian", datetime.date(1977, 10, 1))):
            self.assertEqual(HOLDING[key].until_day, last)
            self.assertTrue(self.offered(both, key, last - datetime.timedelta(days=1)), key)
            self.assertFalse(self.offered(both, key, last), key)
            self.assertTrue(self.offered(both, "club", last), "the other lines are offered as before")
        self.assertEqual([key for key, holding in HOLDING.items() if holding.until_day], ["loan", "grampian"])

    def test_nothing_is_offered_once_the_laws_are_given_up(self):
        both = pair(self)
        day = datetime.date(1975, 6, 1)
        for laws, wanted in (("0.025", True), ("0", False), ("-0.025", False)):
            self.assertEqual(self.offered(both, "club", day, laws), wanted, laws)
        # What is already held can still be ended.
        both.open(SLOT["club"], 1973)
        self.assertTrue(both.country.limit(get(decision("end_club"), "visible")))
        self.assertFalse(self.offered(both, "club", day), "and what is held is not offered again")

    def test_the_course_of_the_record_step_by_step(self):
        both = pair(self, money="1000")
        for step in cr.course_steps(BOOK):
            both.scale(tc.k_of(step[1] + 1 if step[0] == "settle" else step[-1]))
            if step[0] == "settle":
                both.settle(step[1], ban=step[2])
            elif step[0] == "open":
                self.assertTrue(both.open(step[1], step[2]))
            elif step[0] == "answer":
                self.assertTrue(both.answer(step[1], step[2]))
            else:
                both.close(step[1], step[2])
        twin = both.twin
        self.assertEqual({key: twin.state[slot] // ONE for key, slot in SLOT.items()}, {key: 2 for key in SLOT}, "the record ends them all")
        self.assertEqual([event[1:] for event in events(twin, "strike")], [(1974, 1, 0, 1), (1977, 2, 1, 1), (1978, 3, 1, 5)])
        self.assertEqual(both.country.pages, [SEVERE], "the scandal, once, and no page for the two smaller exposures")
        self.assertEqual(events(twin, "answer"), [("answer", 1, 1, 0)])
        self.assertEqual((twin.retained, twin.paid_tech), (0, 0))
        # What the projects cost: 0.5 + 2.9 + 17.7 + 10 + 0.8 + 1.3 + 36.7 + 6.3 million dollars at the most, and what came back.
        self.assertTrue(fp.raw("74") < twin.paid < fp.raw("78"), twin.paid / ONE)
        self.assertEqual(twin.returned, sum(holding.end_usd for holding in twin.holdings))

    def test_the_reference_course_is_the_same_course(self):
        for answers in (None, {"paper_1975": "leave"}):
            both = pair(self, money="1000", k="20")
            run_course(both, answers)
            twin, lines = cr.historical_course(BOOK, answers=answers)
            for name in ("state", "since", "unpaid", "dark", "retained", "paid", "returned", "exposure", "money", "carry", "events",
                         "answered", "notices"):
                self.assertEqual(getattr(twin, name), getattr(both.twin, name), name)
            self.assertEqual(lines[-1][-1], both.twin.exposure)
            self.assertEqual(both.country.pages, [MILD if answers else SEVERE], "without the newspaper the scandal finds a small book")

    def test_a_large_book_meets_the_scandal_above_its_mark_without_the_newspaper_too(self):
        both = pair(self)
        for key, year in (("club", 1973), ("plan", 1974), ("point", 1974), ("loan", 1974), ("affairs", 1975), ("upitn", 1975), ("grampian", 1976)):
            both.open(SLOT[key], year)
        for year in range(1974, 1979):
            both.settle(year)
        self.assertEqual(both.country.pages, [SEVERE], "it is the weight of the book that counts, not one line of it")
        self.assertEqual(events(both.twin, "strike")[-1][-1], 7, "every line it holds is struck")

    def test_the_page_is_put_by_the_meter_and_only_to_a_book_that_holds_something(self):
        for extra, page in ((0, MILD), (ONE, SEVERE)):
            both = pair(self)
            both.open(SLOT["upitn"], 1977)
            both.settle(1977)
            self.assertEqual(both.country.pages, [], "the break-up at Antwerp is not this line's and has no page")
            both.meter(SCANDAL.above + extra - HOLDING["upitn"].weight + cr.decay(BOOK))
            both.settle(1978)
            self.assertEqual(both.country.pages, [page])
            self.assertEqual(both.twin.dark[SLOT["upitn"]], (SCANDAL.severe if extra else SCANDAL.mild) * ONE)
            both.settle(1979)
            self.assertEqual(both.country.pages, [page], "it is put once")
        empty = pair(self)
        for year in range(1973, 1981):
            empty.settle(year)
        self.assertEqual((empty.country.pages, empty.twin.events), ([], []), "a book that holds nothing answers for nothing")
        closed = pair(self)
        closed.open(SLOT["club"], 1973)
        closed.settle(1973)
        closed.close(SLOT["club"], 1974)
        for year in range(1974, 1980):
            closed.settle(year)
        self.assertEqual(closed.country.pages, [])

    def test_the_question_is_put_to_a_book_that_holds_the_plan(self):
        self.assertEqual((QUESTION.number, DAY.isoformat(), QUESTION.record, QUESTION.pays), (1, "1975-12-04", 1, [0, 0]))
        self.assertEqual((QUESTION.needs, cr.gates(BOOK)), ([SLOT["plan"]], {"citizen": (0, 1)}))
        without = pair(self)
        without.open(SLOT["club"], 1973)
        self.assertEqual(without.ask(DAY), [])
        both = pair(self)
        both.open(SLOT["plan"], 1974)
        self.assertEqual(both.ask(DAY - datetime.timedelta(days=1)), [])
        self.assertEqual(both.ask(DAY), [1])
        self.assertEqual(both.country.pages, ["cwic_cb.301"])

    def test_only_the_record_s_answer_lets_the_newspaper_be_founded(self):
        citizen = SLOT["citizen"]
        for choice, founded in ((1, True), (2, False)):
            both = pair(self)
            both.open(SLOT["plan"], 1974)
            self.assertFalse(both.open(citizen, 1976))
            both.ask(DAY)
            self.assertTrue(both.answer(1, choice))
            self.assertEqual(both.open(citizen, 1976), founded)
            self.assertEqual(both.country.saved[f"cwic_cb_ui_passed_{citizen}"], 0 if founded else ONE)
        ai = pair(self)
        ai.open(SLOT["plan"], 1974)
        self.assertEqual(ai.ask(DAY, human=False), [1])
        self.assertEqual((ai.country.pages, ai.twin.answered), ([], [ONE]))
        person = pair(self)
        person.open(SLOT["plan"], 1974)
        person.ask(DAY)
        person.settle(1975)
        self.assertEqual(person.twin.answered, [ONE], "left open, it takes the answer of the record")

    def test_what_a_sale_brings_goes_to_the_treasury_in_its_year(self):
        both = pair(self, money="10", k="20")
        both.open(SLOT["grampian"], 1976)
        both.settle(1976)
        before = both.twin.money
        both.close(SLOT["grampian"], 1977)
        self.assertEqual((both.twin.returned, both.twin.retained), (HOLDING["grampian"].end_usd, 0))
        self.assertEqual(both.twin.money - before, fp.raw("0.168"), "8.417 million dollars at 20 a million: 168 thousandths")
        self.assertEqual(HOLDING["grampian"].end_usd - HOLDING["grampian"].open_usd, fp.raw("2.094"), "the State's 1.2 million pounds")

    def test_four_books_settled_in_one_pass_leave_each_other_alone(self):
        # The scandal's page must be this book's alone, whatever the books settled before it left in the variables.
        books = [tc.BOOKS[2], tc.BOOKS[1], BOOK, tc.BOOKS[0]]
        pairs = [tc.Pair(self, money="2000", book=book) for book in books]
        saf = pairs[2]
        for key, year in (("club", 1973), ("plan", 1974), ("point", 1974), ("loan", 1974), ("upitn", 1975)):
            saf.open(SLOT[key], year)
        saf.answer(1, 1)
        saf.open(SLOT["citizen"], 1976)
        for year in range(1974, 1981):
            leftovers = {}
            for both in pairs:
                country = both.country
                country.temp.clear()
                country.temp.update(leftovers)
                country.temp["cwic_cb_year"] = year * ONE
                country.run("cwic_cb_settle_year")
                both.twin.settle(year, both.k)
                both.same(f"settle {year} after another book", changed=True)
                leftovers = dict(country.temp)
        self.assertEqual([both.country.pages for both in pairs], [[], [], [SEVERE], []])

    def test_the_fixture_passes_its_own_check_here(self):
        for ai in (False, True):
            country, passed, printed = self.run_fixture(ai)
            self.assertTrue(passed, printed)
            self.assertNotIn("FAIL", printed)
            # The course of the record puts the severe page; part X the mild one and the severe one.
            self.assertEqual(country.pages, [SEVERE, MILD, SEVERE])

    def run_fixture(self, ai):
        import contextlib
        import io
        import tempfile
        cast = fixture.Cast(BOOK)
        files = fixture.render(BOOK)
        country = tc.BookCountry(fp.raw("37.5"), fp.raw("23.4"), 1949, book=BOOK)
        country.ai, country.today = ai, datetime.date(1949, 5, 24)
        country.saved.update({"global.cwic_stock_k": fp.raw("23.4"), "global.cwic_stock_day": 711000 * ONE})
        country.effects = dict(tc.EFFECTS)
        for name in (f"common/scripted_effects/{cast.stem}_effects.txt", fixture.TABLES_COPY + N.tables.name):
            country.effects.update({key: value for key, _, value in parse(files[name])})
        country.run("cwic_cb_seat_books")
        country.run(cast.fx + "_run")
        country.saved["global.cwic_stock_day"] += ONE
        country.temp.clear()
        country.run("cwic_cb_pulse")
        country.temp.clear()
        country.run(cast.fx + "_after")
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "game.log"
            log.write_text("".join(f"[12:00:00][effect.cpp:1]: {line}\n" for line in country.logs), encoding="utf-8")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                passed = fixture.check(log, BOOK)
        return country, passed, printed.getvalue()


class Faults(unittest.TestCase):
    """Faults planted in the tables: each must be seen by the comparison with the twin."""

    def faulty(self, old, new, count=1):
        text = N.tables.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), count, old)
        effects = dict(tc.EFFECTS)
        effects.update({key: value for key, _, value in parse(text.replace(old, new))})
        return effects

    def test_a_planted_fault_is_found(self):
        def scandal(effects, extra):
            both = pair(self)
            both.country.effects = effects
            both.open(SLOT["upitn"], 1977)
            both.settle(1977)
            both.meter(SCANDAL.above + extra - HOLDING["upitn"].weight + cr.decay(BOOK))
            both.settle(1978)
        scandal(dict(tc.EFFECTS), 0)
        call = "country_event = { id = %s }"
        faults = [
            (call % SEVERE, call % MILD, ONE),
            (call % MILD, call % SEVERE, 0),
            ("else = { " + call % MILD + " }", "", 0),
            ("subtract_from_variable = { cwic_vc_covert_exposure = 12 }", "subtract_from_variable = { cwic_vc_covert_exposure = 11 }", 10 * ONE),
        ]
        for old, new, extra in faults:
            with self.assertRaises(AssertionError, msg=old):
                scandal(self.faulty(old, new), extra)


if __name__ == "__main__":
    unittest.main()
