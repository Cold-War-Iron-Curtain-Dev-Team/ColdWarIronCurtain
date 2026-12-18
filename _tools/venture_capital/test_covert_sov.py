"""Tests for the Soviet book (data/covert_book_sov.json), on the frame test_covert.py holds.

The script is run, not imitated: the game files go through the offline interpreter and every value they leave
is compared with covert_reference.Book. What is new with this book is tested here: a second service beside the
first, dated results handed on, and the exposures of the record.
"""
import contextlib
import copy
import io
import re
import sys
import tempfile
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
BOOK = cr.load("sov")
N = bc.names(BOOK)
HOLDING = {holding.key: holding for holding in cr.holdings(BOOK)}
SLOT = {key: holding.slot for key, holding in HOLDING.items()}
EXPOSURE = {exposure.key: exposure for exposure in cr.exposures(BOOK)}


def pair(case, **options):
    return tc.Pair(case, book=BOOK, **options)


def events(twin, kind):
    return [event for event in twin.events if event[0] == kind]


class Pack(unittest.TestCase):
    def test_the_pack_has_no_problems(self):
        self.assertEqual(cr.problems(BOOK), [])
        self.assertEqual((cr.service(BOOK), cr.tag(BOOK)), (("sov", 1), "SOV"))
        self.assertEqual(cr.service(tc.BOOK), ("usa", 0), "the first book keeps the first place: a book kept before has no service set")

    def test_every_statement_from_the_record_has_its_source_and_quotation(self):
        cited = list(cr.cited(BOOK))
        self.assertGreater(len(cited), 80)
        for where, node in cited:
            self.assertIn(node["source"], BOOK["sources"], where)
            self.assertTrue(node["quote"].strip(), where)
        used = {node["source"] for _, node in cited}
        self.assertEqual(set(BOOK["sources"]) - used, set(), "no source is listed that nothing cites")

    def test_every_value_is_marked_record_or_design(self):
        for entry in BOOK["holdings"]:
            rows = [entry["open_usd_m"], entry["end"], *entry["yearly_usd_m"], *entry.get("stages_usd_m", [])]
            for row in rows:
                self.assertIn(row["basis"], cr.BASES, entry["key"])
                # What no source gives says so in a note; what a source gives names it.
                self.assertTrue(row.get("note") if row["basis"] == "design" else row.get("source"), entry["key"])

    def test_the_fund_pays_the_sum_the_study_gives_for_its_life(self):
        fund = HOLDING["fund"]
        paid = sum(-fund.flow(year) for year in range(1951, 1991)) / ONE
        self.assertAlmostEqual(paid, 500, delta=0.001)
        self.assertEqual(fund.record_end.year, 1991, "the book closes it after the settlement of its last year")

    def test_the_machines_cost_the_sum_the_hearing_gives(self):
        machines = HOLDING["machines"]
        self.assertEqual(machines.open_usd + sum(machines.stages), fp.raw("17"))
        self.assertEqual(machines.open_day.year + len(machines.stages) + 1, machines.service_day.year)

    def test_the_banks_follow_the_two_rules_the_papers_give(self):
        self.assertEqual((BOOK["rules"]["retain_from_year"], BOOK["rules"]["return_from_year"]), (1960, 1981))
        self.assertEqual({h.key for h in cr.holdings(BOOK) if h.kind == "proprietary"}, {"eurobank", "narodny", "wozchod", "donau"})

    def test_no_holding_asks_leave_and_no_inquiry_closes_the_book(self):
        for holding in cr.holdings(BOOK):
            self.assertFalse(holding.needs_authority or holding.closed_by_inquiry or holding.sold_on_ban, holding.key)
        self.assertNotIn("ban", BOOK["rules"])
        decisions = N.decisions.read_text(encoding="utf-8")
        for name in ("cwic_vc_church_committee_ban", "cwic_vc_wisner_refused", "cwic_vc_covert_channel_authorized"):
            self.assertNotIn(name, decisions)
        self.assertEqual({step[0] for step in cr.course_steps(BOOK)}, {"settle", "open", "close"})

    def test_a_problem_is_found(self):
        def planted(change):
            book = copy.deepcopy(BOOK)
            change(book)
            return " | ".join(cr.problems(book))

        def entry(book, key):
            return next(row for row in book["holdings"] if row["key"] == key)
        cases = [
            (lambda b: b["exposures"][0]["hits"].append("nobody"), "must strike holdings"),
            (lambda b: b["exposures"][0].update(needs=["nobody"]), "what it needs"),
            (lambda b: b["exposures"][0]["dark_years"].update(mild=4), "years of silence"),
            (lambda b: b["exposures"][1].update(year=1971), "one exposure a year"),
            (lambda b: b["exposures"][1].update(above=100), "the mark"),
            (lambda b: b["exposures"][2].pop("source"), "no source"),
            (lambda b: b["exposures"][2].update(text="1987: 17 million $"), "a character the text files cannot carry"),
            (lambda b: entry(b, "directorate")["yields"][0].update(category="jet_engines"), "is not a category"),
            (lambda b: entry(b, "directorate")["yields"][0].update(year=1963), "before the first full year in service"),
            (lambda b: entry(b, "directorate")["yields"][1].update(year=1975), "two yields in one year"),
            (lambda b: entry(b, "staros")["yields"][0].pop("text"), "needs its source and a line of text"),
            (lambda b: b["design"].pop("yields"), "does not say with what bonus"),
            (lambda b: b["design"]["yields"].update(bonus=1.5), "the bonus is a share of 1"),
            (lambda b: b["service"].update(key="kgb"), "service.key"),
            (lambda b: entry(b, "peace")["text"].update(effect="A front for the peace campaign – abroad."), "not ASCII"),
            (lambda b: entry(b, "machines")["stages_usd_m"].pop(), "not within a year of the record"),
            (lambda b: entry(b, "fund")["yearly_usd_m"][0].update(from_year=1950), "before the first full year"),
            (lambda b: b["words"].update(treasury='the "State Bank"'), "a character the text files cannot carry"),
        ]
        for change, wanted in cases:
            self.assertIn(wanted, planted(change), wanted)


class Files(unittest.TestCase):
    def test_the_generated_files_match_the_pack(self):
        self.assertEqual(bc.drift(BOOK), [])

    def test_nothing_is_named_as_in_the_first_book(self):
        first = bc.names(tc.BOOK)

        def defined(path):
            return {name for name, _, _ in parse(path.read_text(encoding="utf-8"))}

        def decisions(names):
            return {name for _, _, block in parse(names.decisions.read_text(encoding="utf-8")) for name, _, _ in block}

        def keys(names):
            return set(re.findall(r"^ ([\w.]+):0 ", names.yml.read_text(encoding="utf-8-sig"), flags=re.MULTILINE))
        for part in ("tables", "decisions", "categories", "modifiers"):
            self.assertEqual(defined(getattr(N, part)) & defined(getattr(first, part)), set(), part)
        self.assertEqual(decisions(N) & decisions(first), set())
        self.assertEqual(keys(N) & keys(first), set())
        for part in ("sloc", "sgui"):
            mine, theirs = (set(re.findall(r"\bname = \"?(\w+)", getattr(names, part).read_text(encoding="utf-8"))) for names in (N, first))
            self.assertEqual(mine & theirs, set(), part)

        # Inside a window the boxes may be named alike; the windows may not.
        def windows(names):
            types = get(parse(names.gui.read_text(encoding="utf-8")), "guiTypes")
            return {get(value, "name") for key, _, value in types if key == "containerWindowType"}
        self.assertEqual(windows(N) & windows(first), set())
        self.assertEqual(len({path.name.lower() for path, _, _ in bc.all_outputs()}), len(bc.all_outputs()))

    def test_each_ledger_shows_only_for_its_own_service(self):
        for book in tc.BOOKS:
            names, place = bc.names(book), cr.service(book)[1]
            categories = parse(names.categories.read_text(encoding="utf-8"))
            self.assertEqual([name for name, _, _ in categories], [names.category, names.tech_category])
            for _, _, category in categories:
                self.assertIn(("check_variable", "=", [("cwic_cb_service", "=", str(place))]), get(category, "visible"))
                self.assertIn(("has_country_flag", "=", "cwic_cb_has_book"), get(category, "visible"))

    def test_every_text_key_the_files_use_is_written(self):
        text = N.yml.read_text(encoding="utf-8-sig")
        keys = set(re.findall(r"^ ([\w.]+):0 ", text, flags=re.MULTILINE))
        used = set(re.findall(r"localization_key = (\w+)", N.sloc.read_text(encoding="utf-8")))
        used |= set(re.findall(r'text = "(\w+)"', N.gui.read_text(encoding="utf-8")))
        used |= set(re.findall(r"tooltip = (\w+)", N.decisions.read_text(encoding="utf-8")))
        used |= set(re.findall(r"add_tech_bonus = \{ name = (\w+)", N.tables.read_text(encoding="utf-8")))
        for category in (N.category, N.tech_category):
            for name, _, _ in get(parse(N.decisions.read_text(encoding="utf-8")), category):
                used |= {name, name + "_desc"}
            used |= {category, category + "_desc"}
        used.add(N.modifier)
        self.assertEqual(used - keys, set())
        self.assertEqual({key for key in keys - used if not re.fullmatch(rf"{N.loc}_row_\d+_\w+", key)}, set())
        self.assertNotIn("President", text, "no holding of this book asks leave, so the line that leave was given is not written")
        self.assertIn("brings this out in 1987", text, "the player is told what the machines bring on")
        for name in re.findall(r"\[(GetCWICCB\w+)\]", text):
            self.assertIn(f"name = {name}\n", N.sloc.read_text(encoding="utf-8"))
        self.assertNotIn("$", text)
        self.assertTrue(text.replace("\u00a7", "").isascii(), "ASCII but for the game's colour sign")

    def test_the_decisions_stand_as_the_pack_says(self):
        parsed = parse(N.decisions.read_text(encoding="utf-8"))
        self.assertEqual([name for name, _, _ in parsed], [N.category, N.tech_category])
        for holding in cr.holdings(BOOK):
            decisions = get(parsed, N.tech_category if holding.tech else N.category)
            self.assertEqual(len(decisions), 2 * len(cr.books(BOOK, holding.tech)))
            opened, ended = get(decisions, f"{N.loc}_open_{holding.key}"), get(decisions, f"{N.loc}_end_{holding.key}")
            for block in (opened, ended):
                self.assertEqual(get(block, "allowed"), [("original_tag", "=", "SOV")])
            before = holding.open_day.fromordinal(holding.open_day.toordinal() - 1)
            self.assertIn(("date", ">", f"{before.year}.{before.month}.{before.day}"), get(opened, "visible"))
            self.assertIn("cwic_cb_can_pay", str(get(opened, "available")))
            for block, effect in ((opened, "cwic_cb_open"), (ended, "cwic_cb_end")):
                hidden = get(get(block, "complete_effect"), "hidden_effect")
                self.assertEqual(get(hidden, "set_temp_variable"), [("cwic_cb_slot", "=", str(holding.slot))])
                self.assertEqual(hidden[-1], (effect, "=", "yes"))
            # The AI ends a holding when the record does, and never where the record has no end.
            will = get(ended, "ai_will_do")
            self.assertEqual(get(will, "factor"), "1" if holding.record_end else "0", holding.key)

    def test_the_modifier_carries_every_effect(self):
        modifier = get(parse(N.modifiers.read_text(encoding="utf-8")), N.modifier)
        carried = {key: value for key, _, value in modifier if key not in ("icon", "enable")}
        self.assertEqual(carried, {token: "cwic_cb_mod_" + token for token in cr.MODIFIERS})
        for effects in BOOK["design"]["effects"].values():
            self.assertLessEqual(set(effects), set(cr.MODIFIERS))

    def test_the_ledgers_fit_their_windows(self):
        windows = [value for key, _, value in get(parse(N.gui.read_text(encoding="utf-8")), "guiTypes") if key == "containerWindowType"]
        self.assertEqual(len(windows), 2)
        guis = get(parse(N.sgui.read_text(encoding="utf-8")), "scripted_gui")
        categories = parse(N.categories.read_text(encoding="utf-8"))
        for tech, window in zip((False, True), windows):
            category, sgui, name, _, lines = bc.ledger(BOOK, tech)
            self.assertEqual(lines, 2 if tech else 5, "the book proper has a line for the last exposure")
            self.assertEqual(get(window, "name"), name)
            self.assertEqual(get(get(categories, category), "scripted_gui"), sgui)
            self.assertEqual(get(get(guis, sgui), "window_name"), name)
            height = int(get(get(window, "size"), "height"))
            every = [value for key, _, value in window if key == "instantTextBoxType"]
            boxes = [box for box in every if not re.search(r"_(mf|wb1|wb2)$", get(box, "name"))]
            self.assertEqual(len(boxes), 1 + lines + len(cr.books(BOOK, tech)))
            self.assertEqual(len(every), 4 * len(boxes), "the plain look and the stock screen's three")
            rows = {get(box, "text") for box in boxes if get(box, "text").startswith(f"{N.loc}_row_")}
            self.assertEqual(rows, {f"{N.loc}_row_{holding.slot}" for holding in cr.books(BOOK, tech)})
            tops = sorted(int(get(get(box, "position"), "y")) for box in boxes)
            self.assertTrue(all(b - a >= 18 for a, b in zip(tops[1:], tops[2:])), "lines of 16-point text stand 18 apart")
            self.assertLessEqual(tops[-1] + 18, height)

    def test_the_tables_strike_and_hand_on_what_the_pack_says(self):
        tables = tc.blocks(N.tables)
        struck = get(tables[N.effect + "strike"], "if"), *[row for key, _, row in tables[N.effect + "strike"] if key == "else_if"]
        self.assertEqual(len(struck), len(EXPOSURE))
        for block, exposure in zip(struck, cr.exposures(BOOK)):
            limit = get(block, "limit")
            self.assertIn(("check_variable", "=", [("cwic_cb_year", "=", str(exposure.year))]), limit)
            needed = [row for row in limit if "cwic_cb_state" in str(row)]
            self.assertEqual(len(needed), len(exposure.needs), exposure.key)
        yields = re.findall(r"name = (\w+) bonus = ([\d.]+) uses = (\d+) category = (\w+)", N.tables.read_text(encoding="utf-8"))
        gift = BOOK["design"]["yields"]
        wanted = {(f"{N.loc}_yield_{h.key}_{year}", cr.literal(gift["bonus"]), str(gift["uses"]), category)
                  for h in cr.holdings(BOOK) for year, category in h.yields.items()}
        self.assertEqual({row for row in yields if "_yield_" in row[0]}, wanted)
        self.assertEqual(len(wanted), 6)


class Steps(unittest.TestCase):
    def test_each_country_is_seated_with_the_book_of_its_own_service(self):
        soviet, american = pair(self), tc.Pair(self)
        self.assertEqual(soviet.country.saved["cwic_cb_service"], ONE)
        self.assertEqual(american.country.saved.get("cwic_cb_service", 0), 0)
        self.assertEqual(len(soviet.country.arrays["cwic_cb_state"]), len(BOOK["holdings"]))
        self.assertEqual(len(american.country.arrays["cwic_cb_state"]), len(tc.BOOK["holdings"]))
        # The same slot is another holding in each book, and each country's step reads its own tables.
        for both, book in ((soviet, BOOK), (american, tc.BOOK)):
            both.country.flags.add("cwic_vc_covert_channel_authorized")
            self.assertTrue(both.open(0, 1962))
            both.settle(1962)
            both.settle(1963)
            self.assertEqual(both.twin.holdings[0].key, book["holdings"][0]["key"])
        self.assertNotEqual(soviet.twin.effects(), american.twin.effects())
        self.assertTrue(all(line.endswith(";1") for line in soviet.country.logs))
        self.assertTrue(all(line.endswith(";0") for line in american.country.logs))

    def test_the_course_of_the_record_step_by_step(self):
        both = pair(self, money="1000")
        seen = []
        for step in cr.course_steps(BOOK):
            year = step[1] + 1 if step[0] == "settle" else step[-1]
            both.scale(tc.k_of(year))
            if step[0] == "settle":
                both.settle(step[1], ban=step[2])
            elif step[0] == "open":
                self.assertTrue(both.open(step[1], step[2]))
            else:
                both.close(step[1], step[2])
            seen.append(step[0])
        twin = both.twin
        by_key = {key: twin.state[slot] // ONE for key, slot in SLOT.items()}
        self.assertEqual(by_key, {"eurobank": 1, "narodny": 1, "wozchod": 2, "donau": 1, "fund": 2, "peace": 1,
                                  "directorate": 1, "diversion": 1, "staros": 1, "machines": 1})
        # Every dated result of the record is handed on, the machines are delivered, and all three exposures are met:
        # the first below its mark, the two of the 1980s above theirs.
        self.assertEqual([event[1:] for event in events(twin, "deliver")], [(1984, SLOT["machines"])])
        self.assertEqual(sorted(event[1:] for event in events(twin, "yield")),
                         sorted((year, holding.slot) for holding in twin.holdings for year in holding.yields))
        self.assertEqual([event[1:] for event in events(twin, "strike")], [(1971, 1, 0, 1), (1983, 2, 1, 2), (1987, 3, 1, 1)])
        self.assertEqual(len(both.country.logs), len(seen) + len(twin.events), "one line a step of the book, and one for each of the rest")
        self.assertEqual(len(both.country.bonuses), 7)
        # The fund has cost what the study gives for the Soviet party's part, and the banks' profits were kept
        # from 1960 and sent home from 1981.
        fund = HOLDING["fund"]
        self.assertAlmostEqual(sum(-fund.flow(year) for year in range(1951, 1991)) / ONE, 500, delta=0.001)
        self.assertGreater(twin.retained, fp.raw("80"))
        self.assertGreater(twin.returned, fp.raw("100"))

    def test_two_books_settled_in_one_pass_leave_each_other_alone(self):
        # In the game one effect settles every book in turn, and what one country's settlement left in the
        # temporary variables is still there for the next. Both orders, over the whole of both records.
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

        for first_book, second_book in ((tc.BOOK, BOOK), (BOOK, tc.BOOK)):
            pairs = [tc.Pair(self, money="2000", book=book) for book in (first_book, second_book)]
            plans = [by_year(book) for book in (first_book, second_book)]
            carried = 0
            for year in range(1948, 1993):
                leftovers = {}
                for both, (before, banned) in zip(pairs, plans):
                    for step in before.get(year, []):
                        if step[0] == "open":
                            both.country.flags.add("cwic_vc_covert_channel_authorized")
                            self.assertTrue(both.open(step[1], step[2]))
                        elif step[0] == "close":
                            both.close(step[1], step[2])
                        elif step[0] == "leave":
                            both.meter(both.twin.exposure + fp.raw(cr.LEAVE_ADDS))
                        else:
                            both.meter(both.twin.exposure - fp.raw(cr.PRESS_TAKES))
                    if year in banned:
                        carried += len(leftovers)
                        leftovers = settle(both, year, banned[year], leftovers)
            self.assertGreater(carried, 400, "the second book met the first one's leavings year after year")
            for both, book in zip(pairs, (first_book, second_book)):
                self.assertEqual(len(events(both.twin, "strike")), len(cr.exposures(book)))
                self.assertEqual(len(events(both.twin, "deliver")), sum(1 for h in cr.holdings(book) if h.stages))

    def test_the_reference_course_is_the_same_course(self):
        both = pair(self, money="1000", k="20")
        for step in cr.course_steps(BOOK):
            if step[0] == "settle":
                both.settle(step[1], ban=step[2])
            elif step[0] == "open":
                both.open(step[1], step[2])
            else:
                both.close(step[1], step[2])
        twin, lines = cr.historical_course(BOOK)
        for name in ("state", "since", "unpaid", "built", "served", "dark", "retained", "paid", "paid_tech", "returned", "exposure", "money",
                     "carry", "events"):
            self.assertEqual(getattr(twin, name), getattr(both.twin, name), name)
        self.assertEqual(lines[-1][-1], both.twin.exposure)

    def test_a_body_paid_by_the_year_is_at_work_at_once(self):
        both = pair(self)
        self.assertTrue(both.open(SLOT["directorate"], 1963))
        self.assertEqual((both.twin.serving(), both.twin.building()), (1, 0))
        self.assertEqual(both.twin.effects()["research_speed_factor"], fp.raw("0.02"))
        both.settle(1963)
        self.assertEqual(both.twin.paid_tech, 0, "the year it is set up asks nothing")
        both.settle(1964)
        self.assertEqual(both.twin.paid_tech, fp.raw("20"))
        self.assertEqual(both.twin.paid - both.twin.paid_tech, 0, "it stands in the second ledger")

    def test_a_result_is_handed_on_in_its_year_and_only_once(self):
        both = pair(self)
        both.open(SLOT["directorate"], 1973)
        for year in range(1973, 1977):
            both.settle(year)
        self.assertEqual(both.twin.events, [("yield", 1975, SLOT["directorate"])])
        self.assertEqual(both.country.bonuses, [(SLOT["directorate"], "computing_tech")])
        self.assertIn(f"CWIC_COVERT;yield;1975;{SLOT['directorate']};1", both.country.logs)

    def test_a_body_set_up_after_a_result_s_year_never_hands_it_on(self):
        late = pair(self)
        late.open(SLOT["directorate"], 1976)
        late.settle(1976)
        late.settle(1977)
        self.assertEqual(late.twin.events, [])
        # A body set up in the very year, and paid for that year, was at work in it.
        same = pair(self)
        same.open(SLOT["directorate"], 1975)
        same.settle(1975)
        self.assertEqual(same.twin.paid_tech, fp.raw("20"))
        self.assertEqual(same.twin.events, [("yield", 1975, SLOT["directorate"])])

    def test_an_unpaid_year_hands_nothing_on(self):
        both = pair(self)
        both.open(SLOT["directorate"], 1973)
        both.settle(1973)
        both.settle(1974)
        both.money("0.0001")
        both.settle(1975)
        self.assertEqual(both.twin.unpaid[SLOT["directorate"]], ONE)
        self.assertEqual(both.twin.events, [])
        both.money("100")
        both.settle(1976)
        self.assertEqual(both.twin.events, [], "the result of a year that was not paid for is lost")
        both.settle(1977)
        both.settle(1978)
        self.assertEqual(both.twin.events, [("yield", 1978, SLOT["directorate"])])

    def test_an_exposure_silences_what_it_names_for_the_milder_span_at_the_mark(self):
        exposure, slot = EXPOSURE["paris_1983"], SLOT["directorate"]
        for extra, severe in ((0, False), (ONE, True)):
            both = pair(self)
            both.open(slot, 1981)
            both.settle(1981)
            both.settle(1982)
            # The settlement adds the year's weight and takes the year's decay before the exposure reads the meter.
            both.meter(exposure.above + extra - HOLDING["directorate"].weight + cr.decay(BOOK))
            both.settle(1983)
            twin = both.twin
            years = exposure.severe if severe else exposure.mild
            self.assertEqual(twin.events, [("strike", 1983, exposure.number, int(severe), 1)])
            self.assertEqual(twin.dark[slot], years * ONE)
            self.assertEqual(twin.exposure, exposure.above + extra - exposure.takes)
            self.assertEqual(twin.last_strike, exposure.number * ONE)
            self.assertEqual(twin.effects()["research_speed_factor"], 0, "silenced, it gives nothing")
            self.assertIn(f"CWIC_COVERT;strike;1983;{exposure.number};{int(severe)};1;1", both.country.logs)
            for passed in range(1, years + 1):
                both.settle(1983 + passed)
                self.assertEqual(twin.dark[slot], (years - passed) * ONE)
                self.assertEqual(twin.effects()["research_speed_factor"] > 0, passed == years, "it gives again when the last year of silence has passed")
            self.assertEqual(twin.paid_tech, fp.raw(str(20 * (3 + years))), "silence does not stop the yearly sum")

    def test_an_exposure_passes_a_book_that_holds_nothing_it_names(self):
        both = pair(self, exposure="60")
        both.open(SLOT["fund"], 1982)
        both.open(SLOT["eurobank"], 1982)
        both.settle(1982)
        both.settle(1983)
        self.assertEqual(both.twin.events, [])
        self.assertEqual(both.twin.last_strike, 0)
        self.assertEqual(both.twin.exposure, fp.raw("60") - 2 * (cr.decay(BOOK) - fp.raw("2")), "the meter loses only the year's decay")

    def test_the_affair_of_the_machines_strikes_only_a_book_that_bought_them(self):
        without = pair(self)
        without.open(SLOT["diversion"], 1985)
        for year in (1985, 1986, 1987):
            without.settle(year)
        self.assertEqual(without.twin.events, [])
        bought = pair(self)
        bought.open(SLOT["machines"], 1981)
        for year in range(1981, 1985):
            bought.settle(year)
        bought.open(SLOT["diversion"], 1985)
        for year in (1985, 1986, 1987):
            bought.settle(year)
        self.assertEqual(events(bought.twin, "strike"), [("strike", 1987, EXPOSURE["toshiba_1987"].number, 0, 1)])
        self.assertEqual(bought.twin.dark[SLOT["diversion"]], EXPOSURE["toshiba_1987"].mild * ONE)
        self.assertEqual(bought.twin.dark[SLOT["machines"]], 0, "the machines stand in the shipyard and are not silenced")
        ended = pair(self)
        ended.open(SLOT["machines"], 1981)
        for year in range(1981, 1985):
            ended.settle(year)
        ended.open(SLOT["diversion"], 1985)
        ended.settle(1985)
        ended.close(SLOT["machines"], 1986)
        ended.settle(1986)
        ended.settle(1987)
        self.assertEqual(events(ended.twin, "strike"), [], "machines given up before the affair bring none")

    def test_a_result_that_falls_in_a_year_of_silence_is_lost(self):
        # The pack's own dates leave no result inside a silence, so this one is planted: the expulsions of 1971
        # silence the directorate for five years when the meter is high, over its result of 1975.
        book = copy.deepcopy(BOOK)
        book["exposures"][0]["dark_years"]["severe"] = 5
        planted = {name: block for name, _, block in parse(bc.build_tables(book))}
        both = tc.Pair(self, book=book, exposure="50")
        both.country.effects = {**tc.EFFECTS, **planted}
        slot = SLOT["directorate"]
        both.open(slot, 1969)
        for year in range(1969, 1979):
            both.settle(year)
        self.assertEqual(events(both.twin, "strike"), [("strike", 1971, 1, 1, 1)])
        self.assertEqual(events(both.twin, "yield"), [("yield", 1978, slot)], "1975 falls in the silence, 1978 after it")

    def test_a_silenced_holding_that_is_ended_gives_nothing_and_stays_ended(self):
        both = pair(self, exposure="60")
        slot = SLOT["directorate"]
        both.open(slot, 1981)
        for year in (1981, 1982, 1983):
            both.settle(year)
        self.assertGreater(both.twin.dark[slot], 0)
        both.close(slot, 1984)
        self.assertEqual(both.twin.effects()["research_speed_factor"], 0)
        self.assertFalse(both.open(slot, 1984), "a holding that was ended is not opened again")

    def test_the_bank_that_lost_its_capital_is_paid_once_more(self):
        both = pair(self)
        both.open(SLOT["donau"], 1974)
        self.assertEqual(both.twin.paid, fp.raw("5"))
        both.settle(1974)
        both.settle(1975)
        self.assertEqual(both.twin.paid, fp.raw("10"), "the year after: the capital again")
        both.settle(1976)
        self.assertEqual((both.twin.paid, both.twin.unpaid[SLOT["donau"]]), (fp.raw("10"), 0), "a year that asks nothing leaves nothing unpaid")
        both.money("0")
        both.settle(1977)
        self.assertEqual(both.twin.unpaid[SLOT["donau"]], 0)

    def test_profits_follow_the_two_rules(self):
        both = pair(self)
        both.open(SLOT["narodny"], 1957)
        both.settle(1957)
        both.settle(1958)
        self.assertEqual((both.twin.returned, both.twin.retained), (fp.raw("0.1"), 0), "before 1960 a profit goes home")
        both.settle(1959)
        both.settle(1960)
        self.assertEqual((both.twin.returned, both.twin.retained), (fp.raw("0.2"), fp.raw("0.1")), "from 1960 it stays in the bank")
        for year in range(1961, 1981):
            both.settle(year)
        kept = both.twin.retained
        both.settle(1981)
        self.assertEqual(both.twin.retained, kept, "from 1981 it is sent to Moscow")
        self.assertEqual(both.twin.returned, fp.raw("0.2") + fp.raw("3.2"))


class GameFixture(unittest.TestCase):
    """The Soviet test mod, run here first, alone and beside the American one in one log."""

    def run_fixture(self, book, spoil=None):
        cast = fixture.Cast(book)
        files = fixture.render(book)
        country = tc.BookCountry(fp.raw("37.5"), fp.raw("23.4"), 1949, book=book)
        country.saved.update({"global.cwic_stock_k": fp.raw("23.4"), "global.cwic_stock_day": 711000 * ONE})
        mine = parse(files[f"common/scripted_effects/{cast.stem}_effects.txt"])
        country.effects = {**tc.EFFECTS, **{key: value for key, _, value in mine}}
        if spoil:
            country.effects[spoil] = []
        country.run("cwic_cb_seat_books")
        country.run(cast.fx + "_run")
        country.saved["global.cwic_stock_day"] += ONE
        country.temp.clear()
        country.run("cwic_cb_pulse")
        country.temp.clear()
        country.run(cast.fx + "_after")
        return country

    def check(self, lines, book):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "game.log"
            log.write_text("".join(f"[12:00:00][effect.cpp:1]: {line}\n" for line in lines), encoding="utf-8")
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                passed = fixture.check(log, book)
        return passed, printed.getvalue()

    def test_the_fixture_passes_its_own_check_here(self):
        country = self.run_fixture(BOOK)
        passed, printed = self.check(country.logs, BOOK)
        self.assertTrue(passed, printed)
        self.assertNotIn("FAIL", printed)
        for part in ("A:", "B:", "C:", "P:", "X:", "T:"):
            self.assertIn("PASS  " + part, printed)
        self.assertEqual(printed.count("PASS"), 17, printed)
        cast = fixture.Cast(BOOK)
        self.assertEqual((cast.label, cast.fx, cast.stem), ("CWIC_CBFS", "cwic_cbfs", "zz_cwic_covert_sov_fixture"))
        self.assertIn(cast.marker, country.logs)
        # It leaves the country as it found it: an empty book, the treasury and the scale as they were.
        self.assertEqual(country.saved["currentMoney"], fp.raw("37.5"))
        self.assertEqual(country.saved["global.cwic_cb_k"], fp.raw("23.4"))
        self.assertEqual(country.arrays["cwic_cb_state"], [0] * len(BOOK["holdings"]))
        self.assertEqual(country.saved["cwic_vc_covert_exposure"], 0)
        self.assertNotIn("cwic_vc_covert_channel_authorized", country.flags, "no leave is given where none is asked")
        self.assertFalse(country.modifier)

    def test_the_check_fails_when_the_game_differs(self):
        for spoil, part in (("cwic_cb_yield", "A"), ("cwic_cb_strike", "A"), ("cwic_cb_sov_strike", "X"), ("cwic_cb_read_flow", "B")):
            passed, printed = self.check(self.run_fixture(BOOK, spoil=spoil).logs, BOOK)
            self.assertFalse(passed, spoil)
            self.assertIn("FAIL  " + part, printed, spoil)

    def test_both_fixtures_in_one_log_are_told_apart(self):
        soviet, american = self.run_fixture(BOOK), self.run_fixture(tc.BOOK)
        # The game runs each country's daily hook in turn: here the two logs are laid line about.
        mixed = [line for couple in zip(soviet.logs, american.logs) for line in couple]
        mixed += soviet.logs[len(american.logs):] + american.logs[len(soviet.logs):]
        for book in (BOOK, tc.BOOK):
            passed, printed = self.check(mixed, book)
            self.assertTrue(passed, printed)
        passed, printed = self.check(american.logs, BOOK)
        self.assertFalse(passed, "the Soviet check finds nothing of its own in the American log")

    def test_the_test_mod_lifts_the_dates_and_nothing_else(self):
        files = fixture.render(BOOK)
        lifted = files["common/decisions/" + N.decisions.name]
        real = bc.build_decisions(BOOK)
        self.assertEqual(re.sub(r"date > [\d.]+", "date > X", lifted), re.sub(r"date > [\d.]+", "date > X", real))
        self.assertEqual(set(re.findall(r"date > ([\d.]+)", lifted)), {"1949.1.1"})
        self.assertEqual(N.decisions.read_text(encoding="utf-8"), real, "the mod's own file keeps its dates")
        self.assertEqual(set(files) & set(fixture.render(tc.BOOK)), {"descriptor.mod"}, "the two test mods share no file but the descriptor")
        self.assertIn("tag = SOV", files[f"common/on_actions/{fixture.Cast(BOOK).stem}_on_actions.txt"])


if __name__ == "__main__":
    unittest.main()
