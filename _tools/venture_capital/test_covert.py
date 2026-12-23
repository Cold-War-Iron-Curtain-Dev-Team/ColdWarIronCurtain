"""Tests for the covert book: the pack, the generated files, and the script against its reference twin.

The script is not imitated here: BookCountry runs the game files themselves through the offline interpreter
of the stock tools (content_harness.Country), in the game's fixed-point arithmetic, and every value it leaves
is compared with covert_reference.Book. This file holds the book of the United States; BookCountry and Pair
take any service's pack, and test_covert_sov.py uses them for the Soviet book.
"""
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
SPECIAL = ("add_dynamic_modifier", "remove_dynamic_modifier", "force_update_dynamic_modifier", "log", "add_tech_bonus")
BOOK_KEYS = [holding.key for holding in cr.books(BOOK, False)]
TECH_KEYS = [holding.key for holding in cr.books(BOOK, True)]
STAGED = [holding for holding in cr.holdings(BOOK) if holding.stages]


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
    and a research bonus is kept as (slot it was given for, technology category)."""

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

    def execute(self, block):
        ordinary = []
        for row in block:
            if row[0] not in SPECIAL:
                ordinary.append(row)
                continue
            super().execute(ordinary)
            ordinary = []
            key, _, arg = row
            if key == "log":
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
                else:
                    assert get(arg, "name") == f"{self.names.loc}_yield_{holding.key}_{year}", get(arg, "name")
                    design = self.book["design"]["yields"]
                assert (get(arg, "bonus"), get(arg, "uses")) == (cr.literal(design["bonus"]), str(design["uses"]))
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
        for name in bc.ARRAYS:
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
        case.assertEqual(saved["cwic_cb_ui_meter"], (fp.clamp(twin.exposure, 0, 100 * ONE) // (5 * ONE) + 1) * ONE, f"{where}: meter frame")
        case.assertEqual(saved["cwic_cb_ui_next"], saved.get("global.year", 0) + ONE, f"{where}: next settlement")
        # Every line the script logs beside those of the book has its like in the twin, in order.
        logged = [line.split(";")[1:-1] for line in country.logs if line.split(";")[1] in ("deliver", "yield", "strike")]
        case.assertEqual(logged, [[str(field) for field in event] for event in twin.events], f"{where}: deliveries, results and exposures")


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
        self.assertEqual(sorted(total), ["atlas", "corona", "harvest", "oxcart", "u2"])
        self.assertAlmostEqual(total["atlas"], 0.95)                                   # "cost about $950,000"
        self.assertAlmostEqual(total["u2"] + HOLDING["u2"].open_usd / ONE, 35)         # the 35 million authorised
        self.assertAlmostEqual(total["oxcart"], 400 + 300)                             # spent by late 1963, and still needed
        self.assertAlmostEqual(sum(HOLDING["oxcart"].stages[:3]) / ONE, 400)
        # Where no source gives a sum, every stage says so.
        for key in ("corona", "harvest"):
            entry = next(entry for entry in BOOK["holdings"] if entry["key"] == key)
            self.assertEqual({row["basis"] for row in entry["stages_usd_m"]}, {"design"}, key)

    def test_a_programme_serves_within_a_year_of_the_record(self):
        twin, _ = cr.historical_course(BOOK)
        served = {holding.key: (twin.served[holding.slot] // ONE, holding.service_day.year) for holding in STAGED}
        self.assertEqual(served, {"atlas": (1951, 1950), "u2": (1957, 1956), "corona": (1961, 1960), "harvest": (1962, 1962),
                                  "oxcart": (1966, 1965)})
        self.assertEqual([slot for slot, _ in twin.delivered], [SLOT[key] for key in ("atlas", "u2", "corona", "harvest", "oxcart")])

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
        found = "\n".join(cr.problems(broken))
        for part in ("'nowhere' is not in the list of sources", "a character the text files cannot carry", "operation_risk is not a modifier",
                     "holdings.u2: 3 stages put it in service in 1958, not within a year of the record", "holdings.harvest: a stage must cost something",
                     "holdings.inqtel: only a programme is paid for in stages", "nuclear is not a category this book may use",
                     "design.closed_by_inquiry: no yes or no for venture"):
            self.assertIn(part, found)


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
        for category in (bc.CATEGORY, bc.TECH_CATEGORY):
            for name, _, _ in get(parse(bc.DECISIONS.read_text(encoding="utf-8")), category):
                used |= {name, name + "_desc"}
            used |= {category, category + "_desc"}
        used.add(bc.MODIFIER)
        self.assertEqual(used - keys, set())
        self.assertEqual({key for key in keys - used if not re.fullmatch(r"CWIC_cb_row_\d+_\w+", key)}, set())
        for name in re.findall(r"\[(GetCWICCBRow\d+)\]", bc.YML.read_text(encoding="utf-8-sig")):
            self.assertIn(f"name = {name}\n", bc.SLOC.read_text(encoding="utf-8"))

    def test_the_decisions_stand_as_the_pack_says(self):
        parsed = parse(bc.DECISIONS.read_text(encoding="utf-8"))
        self.assertEqual([name for name, _, _ in parsed], [bc.CATEGORY, bc.TECH_CATEGORY])
        for holding in cr.holdings(BOOK):
            decisions = get(parsed, bc.TECH_CATEGORY if holding.tech else bc.CATEGORY)
            self.assertEqual(len(decisions), 2 * len(cr.books(BOOK, holding.tech)))
            opened, ended = get(decisions, f"CWIC_cb_open_{holding.key}"), get(decisions, f"CWIC_cb_end_{holding.key}")
            visible = get(opened, "visible")
            before = holding.open_day.fromordinal(holding.open_day.toordinal() - 1)
            self.assertIn(("date", ">", f"{before.year}.{before.month}.{before.day}"), visible)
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
            for k in ("20", "3.98451", "24.61357", "0.5"):
                cost = fp.multiply(holding.open_usd, fp.raw(k))
                for thousandths in range(-2, 4):
                    for carry in ("0", "0.4", "0.99999"):
                        money = fp.divide(cost, 1000 * ONE) + thousandths * fp.raw("0.001")
                        pair = Pair(self, k=k)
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
        self.assertEqual(by_key, {"cat": 2, "sat": 2, "insurance": 1, "free_europe": 1, "liberty": 0, "congress": 0, "foundations": 0})
        weights = sum(HOLDING[key].weight for key in opened)
        self.assertEqual(pair.twin.exposure, meter + weights - fp.raw("4"), "a forced sale brings no relief")
        self.assertGreater(pair.twin.retained, 0, "the insurance complex is still a company of the book")

    def test_the_meter_is_left_to_the_venture_module_where_it_runs(self):
        pair = Pair(self, money="10", k="20", exposure="50")
        foundations = SLOT["foundations"]              # 2 a year on the meter
        pair.open(foundations, 1950)
        pair.settle(1951, module_decays=True)
        self.assertEqual(pair.twin.exposure, fp.raw("52"))
        pair.settle(1952)
        self.assertEqual(pair.twin.exposure, fp.raw("50"))
        pair = Pair(self, exposure="99")
        pair.open(foundations, 1950)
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
            elif step[0] == "leave":
                pair.meter(pair.twin.exposure + fp.raw(cr.LEAVE_ADDS))
            else:
                self.assertGreater(pair.twin.exposure, fp.raw(cr.PRESS_ABOVE), "the record's own course meets the press of 1967 exposed")
                pair.meter(pair.twin.exposure - fp.raw(cr.PRESS_TAKES))
            seen.append(step[0])
        self.assertEqual(set(seen), {"settle", "open", "close", "leave", "press"})
        by_key = {key: pair.twin.state[slot] // ONE for key, slot in SLOT.items()}
        self.assertEqual(by_key, {"cat": 2, "sat": 2, "insurance": 1, "free_europe": 2, "liberty": 2, "congress": 2, "foundations": 2,
                                  "atlas": 2, "u2": 2, "corona": 2, "harvest": 2, "oxcart": 2, "inqtel": 1})
        self.assertEqual(len(pair.country.logs), sum(1 for kind in seen if kind in ("settle", "open", "close")) + len(STAGED),
                         "one line a step of the book, and one a delivery")
        self.assertEqual(sorted(pair.country.bonuses), sorted((holding.slot, holding.handover) for holding in STAGED))
        # A book that hands each radio over in 1971, as the record does, has paid the sums the report of 1972 gives.
        radios = sum(-holding.flow(year) for holding in (HOLDING["free_europe"], HOLDING["liberty"]) for year in range(1949, 1971)) / ONE
        self.assertAlmostEqual(radios, 306.849270 + 158.833599, delta=0.05)
        self.assertEqual(inquiry, fp.raw("18.5"), "on the record's course the inquiry of 1975 finds the book wound down, "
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
        self.assertEqual(pair.twin.paid_tech, fp.raw("30"), "the stage paid is spent")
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
        self.assertEqual(saved["cwic_cb_ui_paid_book"], fp.raw("0.05") + fp.raw("14.42") + fp.raw("0.5"))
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
        country.temp.update({"cwic_cb_slot": SLOT["foundations"] * ONE, "cwic_cb_open_year": 1950 * ONE})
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
        self.assertEqual(country.saved["cwic_vc_covert_exposure"], 0, "2 for the foundations, less the year's 4, not below 0")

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

    def run_fixture(self, spoil=None, day_after=True):
        import contextlib
        import io
        import tempfile
        files = fixture.render(BOOK)
        country = BookCountry(fp.raw("37.5"), fp.raw("23.4"), 1949)
        country.saved.update({"global.cwic_stock_k": fp.raw("23.4"), "global.cwic_stock_day": 711000 * ONE})
        country.effects = {**EFFECTS, **{key: value for key, _, value in parse(files["common/scripted_effects/zz_cwic_covert_fixture_effects.txt"])}}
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

    def test_the_check_fails_when_the_game_differs(self):
        for spoil in ("cwic_cb_credit", "cwic_cb_read_flow"):
            _, passed, printed = self.run_fixture(spoil=spoil)
            self.assertFalse(passed, spoil)
            self.assertIn("FAIL", printed)

    def test_the_check_fails_when_the_day_after_brings_no_settlement(self):
        _, passed, printed = self.run_fixture(day_after=False)
        self.assertFalse(passed)
        self.assertEqual([line[:7] for line in printed.splitlines() if line.startswith("FAIL")], ["FAIL  T", "FAIL  T"], printed)

    def test_the_test_mod_lifts_the_dates_and_nothing_else(self):
        files = fixture.render(BOOK)
        lifted = files["common/decisions/" + bc.DECISIONS.name]
        real = bc.build_decisions(BOOK)
        self.assertEqual(re.sub(r"date > [\d.]+", "date > X", lifted), re.sub(r"date > [\d.]+", "date > X", real))
        self.assertEqual(set(re.findall(r"date > ([\d.]+)", lifted)), {"1949.1.1"})
        self.assertEqual(bc.DECISIONS.read_text(encoding="utf-8"), real, "the mod's own file keeps its dates")


if __name__ == "__main__":
    unittest.main()
