"""Tests of the American technology base, run on the mod's own script by script_sim.py.

    python -B -m unittest discover -s _tools/silicon_valley -p "test_*.py"

Nothing here starts the game. A pass means the script does what the design says under the assumptions listed in
README.md; it does not replace a playtest.
"""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import board_model as model  # noqa: E402
import board_debug  # noqa: E402
import build_board  # noqa: E402
import build_pictures  # noqa: E402
import build_screen  # noqa: E402
import pictures  # noqa: E402
import re  # noqa: E402
import read_log  # noqa: E402

from script_sim import MOD, PREFIX, Board, as_date, every, first, next_day, parse_file  # noqa: E402

FORKS = build_board.extensions.load("forks")
SUIT_FLAGS = ("USA_sv_ibm_suit", "USA_sv_att_suit", "USA_sv_att_breakup", "USA_sv_ms_suit")


def day_after(date, days=1):
    date = as_date(date)
    for _ in range(days):
        date = next_day(date)
    return ".".join(str(part) for part in date)


def state_runs(key, at=(1980, 1, 1)):
    """Whether a program is under way on the record's course on a given day."""
    program = next(p for p in build_board.board_programs.load()["programs"] if p["key"] == key)
    return bool(program["need"]) and as_date(program["start"]) < at < as_date(program["need"])


def walk(items):
    for key, op, value in items:
        yield key, op, value
        if isinstance(value, list):
            yield from walk(value)


def loc_keys():
    keys = set()
    for path in (MOD / "localisation/english").glob(PREFIX.rstrip("_") + "*_l_english.yml"):
        for line in path.read_text(encoding="utf-8-sig").splitlines()[1:]:
            name = line.strip().split(":", 1)[0]
            if name and not name.startswith("#"):
                keys.add(name)
    return keys


def bill_names():
    """The short names of the bills before Congress, which stand in the country's own text files."""
    folder = MOD / "localisation/english"
    return {name for file in ("USA_misc_l_english.yml", "CWIC_US_Congress_l_english.yml") if (folder / file).exists()
            for name in re.findall(r"(?m)^\s*(USA_CONGRESS_SHORT_\w+):", (folder / file).read_text(encoding="utf-8-sig"))}


class Generated(unittest.TestCase):
    def test_generated_files_match_the_data(self):
        self.assertEqual(build_board.stale(), [])

    def test_screen_files_match_the_generator(self):
        self.assertEqual(build_screen.stale(), [])


class Screen(unittest.TestCase):
    def test_the_board_is_listed_on_the_politics_tab(self):
        self.assertIn(float(build_screen.POLITICS_ID), Board().arrays["country_politics_list"])
        self.assertEqual(Board().advance("1950.1.2").arrays["country_politics_list"].count(float(build_screen.POLITICS_ID)), 1)

    def test_a_lever_button_moves_the_lever_for_attention(self):
        board = Board(ai=False)
        before = board.vars["USA_sv_attention"]
        self.assertTrue(board.click("sv_lever_univ_up"))
        self.assertEqual(board.vars["USA_sv_lv_univ"], 2.0)
        self.assertEqual(board.vars["USA_sv_attention"], before - build_screen.LEVER_COST)
        self.assertEqual(board.political_power, 500.0)
        self.assertFalse(board.click("sv_lever_univ_down"))   # once a year
        self.assertFalse(board.can_take("USA_sv_univ_down"))  # the decision agrees with the button

    def test_a_lever_needs_the_attention(self):
        board = Board(ai=False)
        board.vars["USA_sv_attention"] = 0.0
        self.assertFalse(board.click("sv_lever_trust_up"))
        self.assertFalse(board.can_take("USA_sv_trust_up"))

    def test_tabs_and_close(self):
        board = Board(ai=False)
        board.vars["USA_sv_show"] = 1.0
        self.assertTrue(board.click("sv_tab_docket"))
        self.assertEqual(board.vars["USA_sv_tab"], float([key for key, _ in build_screen.TABS].index("docket")))
        self.assertTrue(board.test(board.gui_visible["sv_page_docket"], {}))
        self.assertFalse(board.test(board.gui_visible["sv_page_board"], {}))
        self.assertEqual([name for name, body in board.gui_visible.items() if name.startswith("sv_page_") and board.test(body, {})], ["sv_page_docket"])
        self.assertTrue(board.click("sv_close"))
        self.assertEqual(board.vars["USA_sv_show"], 0.0)

    def test_every_button_and_trigger_of_the_screen_runs(self):
        board = Board(ai=False)
        for name, body in board.gui_triggers.items():
            board.test(body, {})
        for name, body in board.gui_effects.items():
            Board(ai=False).run(body, {})

    def test_every_element_named_by_the_scripted_gui_is_in_the_layout(self):
        layout = build_screen.OUT_GUI.read_text(encoding="utf-8")
        names = set(re.findall(r'name = "(\w+)"', layout))
        for _name, _, gui in first(parse_file(build_screen.OUT_SGUI), "scripted_gui"):
            for name, _, _ in first(gui, "properties", []):
                self.assertIn(name, names)
            for name, _, _ in first(gui, "triggers", []) + first(gui, "effects", []):
                self.assertIn(re.sub(r"_(visible|click_enabled|click)$", "", name), names)

    def test_no_trigger_hides_a_box_and_each_page_is_a_window_of_its_own(self):
        # Run in the game, a _visible trigger on a box inside the window did nothing: every page was drawn at once.
        layout = parse_file(build_screen.OUT_GUI)
        windows = {first(body, "name"): body for kind, _, body in first(layout, "guiTypes") if kind == "containerWindowType"}

        def boxes(body):
            for kind, _, inner in body:
                if kind == "containerWindowType":
                    yield first(inner, "name")
                    yield from boxes(inner)
        inside = {name for body in windows.values() for name in boxes(body)}
        guis = first(parse_file(build_screen.OUT_SGUI), "scripted_gui")
        for _name, _, gui in guis:
            self.assertIn(first(gui, "window_name"), windows)
            for name, _, _ in first(gui, "triggers", []):
                self.assertNotIn(re.sub(r"_visible$", "", name), inside | set(windows))
            held = set(re.findall(r'name = "(\w+)"', build_screen.OUT_GUI.read_text(encoding="utf-8").split(f'name = "{first(gui, "window_name")}"')[1].split("\n\tcontainerWindowType")[0]))
            for name, _, _ in first(gui, "triggers", []) + first(gui, "effects", []):
                self.assertIn(re.sub(r"_(visible|click_enabled|click)$", "", name), held)      # it must be in that gui's own window
        pages = [first(gui, "window_name") for _name, _, gui in guis if first(gui, "parent_scripted_gui", None)]
        self.assertTrue({f"sv_page_{key}" for key, _ in build_screen.TABS} <= set(pages))

    def test_the_people_and_the_docket_turn_over(self):
        for name in ("sv_view_people", "sv_view_docket"):
            board = Board(ai=False)
            variable = "USA_" + name
            shown = lambda side: board.test(board.gui_triggers[f"{name}_{side}_visible"], {})      # noqa: E731
            self.assertEqual((shown(0), shown(1)), (False, True))
            board.click(f"{name}_1")
            self.assertEqual(board.vars[variable], 1.0)
            self.assertEqual((shown(0), shown(1)), (True, False))
            board.click(f"{name}_0")
            self.assertEqual(board.vars[variable], 0.0)

    def test_an_ally_with_a_stake_lobbies_from_the_firms_page(self):
        board = Board(ai=False)
        board.vars.update(US_HOUSE_SIZE=435.0)
        for bloc, standing in (("ibm", 80.0), ("bell", 80.0)):
            board.vars[f"USA_sv_stand_{bloc}"] = standing
            board.vars[f"USA_sv_share_{bloc}"] = 20.0
        board.run([("USA_sv_bloc_states", "=", "yes")], {})
        visible = lambda bloc: board.test(board.gui_triggers[f"sv_firm_{bloc}_favour_visible"], {})     # noqa: E731
        self.assertFalse(visible("ibm"))                 # nothing on the floor
        board.start_vote("Establish_Nasa")
        self.assertEqual((visible("ibm"), visible("bell")), (True, False))      # Bell has no stake in it
        board.vars["supseat"] = 170.0
        self.assertTrue(board.click("sv_firm_ibm_favour"))
        self.assertEqual((board.vars["supseat"], board.vars["USA_sv_stand_ibm"]), (192.0, 65.0))
        self.assertFalse(board.click("sv_firm_ibm_favour"))      # once for each bill

    def test_screen_text_and_selectors_exist(self):
        keys = loc_keys() | {"CLOSE"} | bill_names()
        layout = build_screen.OUT_GUI.read_text(encoding="utf-8")
        selectors = {first(block, "name") for _, _, block in parse_file(build_screen.OUT_SLOC)}
        selectors |= {first(block, "name") for path in (MOD / "common/scripted_localisation").glob(PREFIX + "*.txt") for _, _, block in parse_file(path)}
        selectors |= {"GetDateText"}        # the game's own: the date in the sheet's title block
        texts = re.findall(r'(?:text|buttonText|pdx_tooltip) = "([^"]*)"', layout)
        for text in texts + [value for key, value in ((k, v) for k, v in self.loc_values().items())]:
            for selector in re.findall(r"\[(?!\?)([A-Za-z_0-9.]+)\]", text):
                self.assertIn(selector, selectors, msg=text)
        for text in texts:
            if text and "[" not in text and " " not in text and "§" not in text:
                self.assertIn(text, keys)
        for _, _, block in parse_file(build_screen.OUT_SLOC):
            for entry in every(block, "text"):
                self.assertIn(first(entry, "localization_key"), keys)

    @staticmethod
    def loc_values():
        values = {}
        for line in build_screen.OUT_LOC.read_text(encoding="utf-8-sig").splitlines()[1:]:
            key, _, rest = line.strip().partition(":")
            values[key] = rest
        return values


class RecordsCourse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.from_1949 = model.course()
        cls.from_1980 = model.course(start=model.START_1980)

    def test_1949_lands_every_card_on_time(self):
        result = model.cards(self.from_1949)
        self.assertEqual({cid: state for cid, state in result.items() if state != "landed"}, {})
        self.assertEqual(self.from_1949.vars["USA_sv_landed"], len(model.CARDS))
        self.assertEqual(self.from_1949.vars["USA_sv_lost"], 0)

    def test_a_late_start_counts_the_cards_it_already_has(self):
        """A late start counts the cards before its bookmark as landed, so the window's count ends at all of them."""
        self.assertEqual(self.from_1980.vars["USA_sv_landed"], len(model.CARDS))
        self.assertEqual(self.from_1980.vars["USA_sv_lost"], 0)

    def test_1980_lands_every_card_still_to_come(self):
        result = model.cards(self.from_1980)
        live = {cid: state for cid, state in result.items() if state != "had"}
        self.assertEqual(len(live), 15)
        self.assertEqual({cid: state for cid, state in live.items() if state != "landed"}, {})

    def test_every_showdown_is_sent_once_from_1949(self):
        pages = [event for _, event, _ in self.from_1949.log if event.startswith("USA_SV.")]
        self.assertEqual(sorted(pages, key=lambda e: int(e.split(".")[1])), [f"USA_SV.{n}" for n in range(1, 14)])

    def test_1980_sends_only_the_pages_still_to_come(self):
        pages = {event for _, event, _ in self.from_1980.log if event.startswith("USA_SV.")}
        self.assertEqual(pages, {f"USA_SV.{n}" for n in (5, 7, 8, 9, 10, 11, 12, 13)})

    def test_both_bookmarks_end_alike(self):
        a, b = model.snapshot(self.from_1949), model.snapshot(self.from_1980)
        for name in a:
            self.assertAlmostEqual(a[name], b[name], delta=1.0, msg=name)

    def test_the_reward_stays_inside_its_limits(self):
        for board in (self.from_1949, self.from_1980):
            self.assertLessEqual(board.vars["USA_sv_mod_research"], 0.03)
            self.assertLessEqual(board.vars["USA_sv_mod_office_park"], 0.1)
            self.assertIn("USA_sv_technology_base", board.modifiers)


class LateStart(unittest.TestCase):
    def test_init_blocks_hold_what_the_record_reaches(self):
        tiers = model.init_tiers()
        reached = model.record_at([date for date, _ in tiers])
        for date, values in tiers:
            state, _ = reached[date]
            for name, value in values.items():
                self.assertAlmostEqual(value, state[name], delta=2.0, msg=f"date > {date}: {name}")

    def test_1980_bookmark_is_seated_as_the_record_stands(self):
        state, flags = model.record_at(["1979.12.31"])["1979.12.31"]
        board = Board(start=model.START_1980)
        seated = model.snapshot(board)
        for name in model.METERS:
            self.assertAlmostEqual(seated[name], state[name], delta=1.0, msg=name)
        for name in model.OFFSETS + ("bell_status",):
            self.assertEqual(seated[name], state[name], msg=name)
        # A program under way at the bookmark is marked as seeded; the record's own course has it running.
        # The laws passed before it are marked as passed; the interpreter's own run holds no votes.
        # The companies are founded, or their suits marked as old, by the first pulse or by the seating.
        mine = {flag for flag in board.flags if not any(part in flag for part in ("_bt_", "_prog_seeded_", "_crisis_seeded_", "_ext_law_", "_co_"))}
        self.assertEqual(mine, {flag for flag in flags if "_bt_" not in flag and "_co_" not in flag})
        self.assertEqual({flag for flag in board.flags if "_prog_seeded_" in flag},
                         {f"USA_sv_prog_seeded_{key}" for key in model.PROGRAMS if state_runs(key)})

    def test_seeded_pages_leave_the_records_offsets(self):
        """A campaign started the day after each seeded page stands, two months on, where the record does."""
        seed = first(parse_file(MOD / "common/scripted_effects" / (PREFIX + "showdowns.txt")), "USA_sv_seed_showdowns")
        dates = sorted({first(first(block, "limit"), "date") for block in every(seed, "if")}, key=as_date)
        self.assertEqual(len(dates), 12)
        record = Board(start=model.START_1949)
        for date in dates:
            until = day_after(date, 62)
            record.advance(until)
            late = Board(start=day_after(date)).advance(until)
            for name in model.OFFSETS + ("bell_status",):
                self.assertEqual(late.vars[f"USA_sv_{name}"], record.vars[f"USA_sv_{name}"], msg=f"start after {date}: {name}")
            for flag in SUIT_FLAGS + tuple(f"USA_sv_sd_{n}" for n in range(1, 14)):
                self.assertEqual(late.has_flag(late.flags, flag), record.has_flag(record.flags, flag), msg=f"start after {date}: {flag}")


class Rules(unittest.TestCase):
    def test_an_ai_country_keeps_the_records_levers(self):
        board = Board()
        board.vars["USA_sv_lv_proc"] = 0.0
        board.advance("1949.7.2")
        self.assertEqual(board.vars["USA_sv_lv_proc"], 1.0)

    def test_a_lever_moves_one_step_once_a_year(self):
        board = Board(ai=False)
        self.assertTrue(board.take("USA_sv_proc_up"))
        self.assertEqual(board.vars["USA_sv_lv_proc"], 2.0)
        self.assertFalse(board.can_take("USA_sv_proc_up"))
        self.assertFalse(board.can_take("USA_sv_proc_down"))
        board.advance(day_after("1949.5.23", 366))
        self.assertTrue(board.take("USA_sv_proc_down"))
        self.assertEqual(board.vars["USA_sv_lv_proc"], 1.0)

    def test_an_ai_country_is_not_offered_the_levers(self):
        self.assertFalse(Board().can_take("USA_sv_proc_up"))

    def test_a_top_lever_takes_attention_each_january_or_falls_back(self):
        board = Board(ai=False)
        board.vars.update({"USA_sv_lv_proc": 2.0, "USA_sv_lv_univ": 2.0})
        board.advance("1950.1.2")                               # the first January: three more, two taken
        self.assertEqual((board.vars["USA_sv_lv_proc"], board.vars["USA_sv_lv_univ"]), (2.0, 2.0))
        self.assertEqual(board.vars["USA_sv_attention"], 3.0 + 3.0 - 2.0)
        board.vars["USA_sv_attention"] = -2.0                   # nothing to give next January but one
        board.advance("1951.1.2")
        self.assertEqual((board.vars["USA_sv_lv_proc"], board.vars["USA_sv_lv_univ"]), (2.0, 1.0))
        self.assertEqual(board.vars["USA_sv_attention"], 0.0)

    def test_attention_is_never_more_than_six(self):
        board = Board(ai=False).advance("1956.1.2")
        self.assertEqual(board.vars["USA_sv_attention"], 6.0)

    def test_the_board_takes_no_money(self):
        board = model.course({"proc": 2, "univ": 2}, until="1970.1.1")
        self.assertEqual(board.stats.get("money", 0), 0)
        for path in (MOD / "common").rglob(PREFIX + "*.txt"):
            self.assertNotIn("currentMoney", path.read_text(encoding="utf-8"), msg=path.name)

    def test_the_game_rule_turns_the_board_off(self):
        board = Board(rules={"USA_SV_BOARD_MODE": "USA_SV_BOARD_OFF"}).advance("1960.1.1")
        self.assertEqual(board.log, [])
        self.assertNotIn("USA_sv_initialized", board.flags)

    def test_meters_and_sites_stay_inside_0_to_100(self):
        seen = {}

        def hook(board):
            for name in model.METERS:
                value = board.vars.get(f"USA_sv_{name}", 0.0)
                low, high = seen.get(name, (value, value))
                seen[name] = (min(low, value), max(high, value))

        for levers in (dict(proc=0, univ=0, immig=0, trust=0, export=2, japan=0), dict(proc=2, univ=2, immig=2, trust=2, export=0, japan=2)):
            model.course(levers, hook=hook)
        for name, (low, high) in seen.items():
            self.assertGreaterEqual(low, 0.0, msg=name)
            self.assertLessEqual(high, 100.0, msg=name)


class Blocs(unittest.TestCase):
    KEYS = model.BLOCS

    @classmethod
    def setUpClass(cls):
        cls.low, cls.high, cls.states, cls.sums = {}, {}, set(), []

        def watch(board):
            cls.sums.append(sum(board.vars[f"USA_sv_share_{key}"] for key in cls.KEYS))
            for key in cls.KEYS:
                cls.states.add((key, board.vars[f"USA_sv_state_{key}"]))
        cls.record = model.course(hook=watch)

    def test_shares_always_sum_to_100(self):
        self.assertLess(max(abs(total - 100) for total in self.sums), 0.05)

    def test_the_record_makes_no_bloc_hostile_allied_or_master(self):
        self.assertEqual({(key, state) for key, state in self.states if state in (0.0, 4.0, 5.0)}, set())

    def test_the_record_answers_every_request_as_the_record_did(self):
        for ask in build_board.load_blocs()["asks"]:
            self.assertEqual(self.record.vars.get(f"USA_sv_ask_ans_{ask['id']}"), 1.0 if ask["record"] == "grant" else 2.0, msg=ask["title"])

    def test_the_field_changes_hands_as_it_did(self):
        def leader(date):
            board = model.course(until=date)
            return max(self.KEYS, key=lambda key: board.vars[f"USA_sv_share_{key}"])
        self.assertEqual(leader("1950.1.2"), "bell")
        self.assertEqual(leader("1970.1.2"), "ibm")
        self.assertEqual(leader("1996.1.2"), "valley")

    def test_a_late_bookmark_is_seated_near_the_records_course(self):
        early, late = model.course(until="1980.2.2"), model.course(start=model.START_1980, until="1980.2.2")
        for key in self.KEYS:
            self.assertLess(abs(early.vars[f"USA_sv_share_{key}"] - late.vars[f"USA_sv_share_{key}"]), 3, msg=key)
            self.assertLess(abs(early.vars[f"USA_sv_stand_{key}"] - late.vars[f"USA_sv_stand_{key}"]), 10, msg=key)
        self.assertEqual(late.vars["USA_sv_ask_ans_8"], 1.0)     # the Steiger Amendment, granted before the bookmark
        self.assertNotIn("USA_sv_ask_ans_9", late.vars)           # the Pentagon's plea is still to come

    def waiting(self, until="1952.11.2"):
        """A player's board with Big Blue's first request left on the desk."""
        return Board(ai=False, answers={"USA_SVA.2": "USA_sv_ask_later"}).advance(until)

    def test_a_request_waits_on_the_firms_page_and_is_answered_once(self):
        board = self.waiting()
        self.assertEqual(board.vars["USA_sv_ask_ibm"], 2.0)
        before = board.vars["USA_sv_stand_ibm"]
        self.assertTrue(board.test(board.gui_triggers["sv_firm_ibm_grant_visible"], {}))
        self.assertTrue(board.click("sv_firm_ibm_grant"))
        self.assertEqual((board.vars["USA_sv_ask_ibm"], board.vars["USA_sv_ask_ans_2"]), (0.0, 1.0))
        self.assertEqual(board.vars["USA_sv_stand_ibm"], before + 15)
        board.click("sv_firm_ibm_refuse")                        # nothing is open now
        board.run(board.effects["USA_sv_ask_2_refuse"], {})
        self.assertEqual((board.vars["USA_sv_ask_ans_2"], board.vars["USA_sv_stand_ibm"]), (1.0, before + 15))
        self.assertFalse(board.test(board.gui_triggers["sv_firm_ibm_grant_visible"], {}))

    def test_a_request_left_alone_lapses(self):
        board = self.waiting("1954.1.2")
        self.assertEqual((board.vars["USA_sv_ask_ibm"], board.vars["USA_sv_ask_ans_2"]), (0.0, 3.0))
        self.assertLess(board.vars["USA_sv_stand_ibm"], 0)

    def test_the_refusal_rule_is_shown_only_where_it_can_bite(self):
        table = build_board.load_blocs()
        reach = build_board.refusal_reach(table)
        self.assertIn("japan", reach)
        layout = build_screen.OUT_GUI.read_text(encoding="utf-8")
        for bloc in table["blocs"]:
            self.assertEqual(f'"sv_firm_{bloc["key"]}_refusals"' in layout, bloc["key"] in reach, msg=bloc["key"])

    def test_a_campaign_seated_before_the_blocs_and_programs_is_seated_by_the_pulse(self):
        board = Board(ai=False)
        for flag in ("USA_sv_blocs_seated", "USA_sv_programs_seated"):
            del board.flags[flag]
        for name in [name for name in board.vars if name.startswith(("USA_sv_share_", "USA_sv_stand_", "USA_sv_prog_", "USA_sv_attention"))]:
            del board.vars[name]
        board.arrays["country_politics_list"].append(52.0)
        board.advance("1949.7.2")
        self.assertEqual(board.vars["USA_sv_stand_bell"], -10.0)
        self.assertAlmostEqual(sum(board.vars[f"USA_sv_share_{key}"] for key in self.KEYS), 100, places=1)
        self.assertEqual(board.vars["USA_sv_attention"], 3.0)
        self.assertNotIn(52.0, board.arrays["country_politics_list"])

    def test_three_refusals_close_together_make_a_bloc_hostile(self):
        answers = {f"USA_SVA.{number}": "b" for number in (12, 13, 14)}
        board = Board(start=model.START_1980, ai=False, answers=answers).advance("1991.2.2")
        self.assertEqual([board.vars[f"USA_sv_ask_ans_{number}"] for number in (12, 13, 14)], [2.0, 2.0, 2.0])
        self.assertEqual(board.vars["USA_sv_state_japan"], 0.0)
        self.assertEqual(board.vars["USA_sv_refuse_japan"], 0.0)

    def test_a_hostile_site_needs_more_for_its_breakthroughs(self):
        board = Board(ai=False)
        board.vars["USA_sv_stand_bell"] = -70.0
        board.run(board.effects["USA_sv_bloc_states"], {})
        self.assertEqual(board.vars["USA_sv_bar_add_bell"], float(build_board.load_blocs()["hostile_bar"]))
        self.assertTrue(board.test(board.gui_triggers["sv_site_bell_hostile_visible"], {}))
        board.vars["USA_sv_stand_bell"] = -20.0
        board.run(board.effects["USA_sv_bloc_states"], {})
        self.assertEqual(board.vars["USA_sv_bar_add_bell"], 0.0)

    def test_a_bloc_that_holds_the_government_stands_the_antitrust_division_down(self):
        board = Board(ai=False)
        board.vars.update({"USA_sv_stand_ibm": 60.0, "USA_sv_share_ibm": 55.0, "USA_sv_lv_trust": 1.0})
        board.run(board.effects["USA_sv_bloc_states"], {})
        self.assertEqual((board.vars["USA_sv_captured"], board.vars["USA_sv_state_ibm"], board.vars["USA_sv_lv_trust"]), (1.0, 5.0, 0.0))
        self.assertFalse(board.can_click("sv_lever_trust_up"))
        board.vars["USA_sv_stand_ibm"] = 40.0
        board.run(board.effects["USA_sv_bloc_states"], {})
        self.assertEqual(board.vars["USA_sv_captured"], 0.0)
        self.assertTrue(board.can_click("sv_lever_trust_up"))


class Programs(unittest.TestCase):
    TABLE = build_board.board_programs.load()
    BY_KEY = {program["key"]: program for program in TABLE["programs"]}
    RECORD = [program for program in TABLE["programs"] if program["need"]]

    def offsets(self, board):
        return {name: board.vars[f"USA_sv_{name}"] for name in model.OFFSETS}

    def test_a_player_who_keeps_up_stands_where_the_record_does(self):
        record = model.course()
        player = model.course(player=True)
        self.assertEqual(self.offsets(player), self.offsets(record))
        self.assertEqual(model.cards(player), model.cards(record))
        self.assertNotIn("USA_SVP.200", {event for _, event, _ in player.log})
        self.assertEqual({event for _, event, _ in player.log if event.startswith("USA_SVP.")},
                         {f"USA_SVP.{program['id']}" for program in self.RECORD})
        self.assertNotIn("USA_SVP.1", {event for _, event, _ in record.log})   # an AI country is sent no reports

    def test_a_player_who_starts_nothing_falls_behind_and_loses_cards(self):
        idle = model.course(player=True, programs=False)
        behind = [event for _, event, _ in idle.log if event == "USA_SVP.200"]
        self.assertEqual(len(behind), len(self.RECORD))
        total = sum(amount for program in self.RECORD for amount in program.get("offsets", {}).values())
        record = model.course()
        crises = build_board.board_crises.load()["crises"]       # the crises he lost took their share as well
        total -= sum(amount for crisis in crises if crisis["name"] in model.crises_lost(idle)
                     for amount in crisis["fail"].get("offsets", {}).values())
        # Microsoft's own offset is left out: so far behind, its hold never brings the cases of the 1990s at all.
        gap = sum(self.offsets(record)[name] - self.offsets(idle)[name] for name in model.OFFSETS if name != "off_ms")
        self.assertEqual(gap, total)
        self.assertGreater(list(model.cards(idle).values()).count("lost"), 0)

    def test_a_program_takes_its_price_and_its_months(self):
        program = self.BY_KEY["ipto"]
        board = Board(ai=False).advance("1962.10.1")
        self.assertFalse(board.can_click("sv_prog_ipto_start"))          # open from the day after
        board.advance("1962.10.2")
        before, talent = board.vars["USA_sv_attention"], board.vars["USA_sv_off_talent"]
        self.assertTrue(board.click("sv_prog_ipto_start"))
        self.assertEqual(board.vars["USA_sv_attention"], before - program["cost"])
        self.assertFalse(board.can_click("sv_prog_ipto_start"))
        board.advance(day_after(program["need"], -0) if False else program["need"])
        self.assertTrue(board.has_flag(board.flags, "USA_sv_prog_done_ipto"))   # started a month early, done before the need
        self.assertEqual(board.vars["USA_sv_off_talent"], talent)                # given and taken away again
        self.assertIn("USA_SVP.1", {event for _, event, _ in board.log})

    def test_a_program_needs_the_attention_and_its_agency(self):
        board = Board(ai=False).advance("1962.10.2")
        board.vars["USA_sv_attention"] = 0.0
        self.assertFalse(board.click("sv_prog_ipto_start"))
        board.vars["USA_sv_attention"] = 3.0
        board.flags["USA_sv_ext_law_arpa_failed"] = None                 # the law that founds ARPA failed
        self.assertFalse(board.click("sv_prog_ipto_start"))

    def test_a_late_program_is_behind_until_it_is_finished(self):
        program = self.BY_KEY["ipto"]
        board = Board(ai=False)
        board.monthly_hook = lambda state: model.keep_up(state, [key for key in model.PROGRAMS if key != "ipto"])
        board.advance(day_after(program["need"]))
        self.assertEqual(board.vars["USA_sv_off_talent"], -3.0)
        self.assertEqual(board.vars["USA_sv_prog_last"], float(program["id"]))
        board.vars["USA_sv_attention"] = 6.0
        self.assertTrue(board.click("sv_prog_ipto_start"))
        year, month, day = as_date(program["need"])
        board.advance(f"{year + 3}.{month}.{day + 1}")
        self.assertEqual(board.vars["USA_sv_off_talent"], 0.0)

    def test_a_program_left_too_long_is_missed(self):
        program = self.BY_KEY["ipto"]
        board = Board(ai=False).advance(day_after(program["closes"]))
        self.assertFalse(board.can_click("sv_prog_ipto_start"))
        self.assertFalse(board.test(board.gui_triggers["sv_prog_ipto_start_visible"], {}))

    def test_a_bookmark_finds_its_programs_done_or_under_way(self):
        board = Board(start=model.START_1980, ai=False)
        for key, program in self.BY_KEY.items():
            done = bool(program["need"]) and as_date(program["need"]) <= (1980, 1, 1)
            self.assertEqual(board.has_flag(board.flags, f"USA_sv_prog_done_{key}"), done, msg=key)
        self.assertTrue(board.has_flag(board.flags, "USA_sv_prog_seeded_vlsi"))
        valley = board.vars["USA_sv_off_valley"]
        board.advance(day_after(self.BY_KEY["vlsi"]["need"]))
        self.assertTrue(board.has_flag(board.flags, "USA_sv_prog_done_vlsi"))
        self.assertEqual(board.vars["USA_sv_off_valley"], valley - 1 + 1 - 3 + 3)   # nothing net: the 1980 programs were not started
        self.assertNotIn("USA_SVP.200", [event for _, event, _ in board.log if board.vars["USA_sv_prog_last"] == self.BY_KEY["vlsi"]["id"]])

    def test_a_program_refused_on_the_record_is_a_players_to_keep(self):
        record = model.course()
        self.assertFalse(record.has_flag(record.flags, "USA_sv_prog_done_hdtv"))   # an AI country leaves it
        player = model.course(player=True, alternatives=True)
        self.assertTrue(player.has_flag(player.flags, "USA_sv_prog_done_hdtv"))
        gain = sum(amount for program in self.TABLE["programs"] if not program["need"] for amount in program["offsets"].values())
        self.assertEqual(sum(self.offsets(player).values()) - sum(self.offsets(record).values()), gain)
        late = Board(ai=False).advance(day_after(self.BY_KEY["hdtv"]["closes"]))
        self.assertFalse(late.can_click("sv_prog_hdtv_start"))

    def test_apollo_is_marked_while_it_runs(self):
        board = model.course(until="1961.9.2")
        self.assertEqual(board.vars["USA_sv_apollo_active"], 1.0)
        self.assertEqual(model.course(until="1961.8.2").vars["USA_sv_apollo_active"], 0.0)
        self.assertEqual(model.course(until="1972.11.2").vars["USA_sv_apollo_active"], 1.0)
        self.assertEqual(model.course(until="1973.1.2").vars["USA_sv_apollo_active"], 0.0)

    def test_a_staffed_case_that_is_won_opens_the_field(self):
        def openness(answer, staff):
            board = Board(ai=False, answers={"USA_SV.5": answer}).advance("1970.1.2")
            self.assertTrue(board.has_flag(board.flags, "USA_sv_ibm_suit"))
            if staff:
                self.assertTrue(board.click("sv_trial_ibm_staff"))
                self.assertFalse(board.click("sv_trial_ibm_staff"))      # once a year
                board.advance("1971.1.2")
                self.assertTrue(board.click("sv_trial_ibm_staff"))
            board.advance("1982.3.1")
            self.assertTrue(board.has_flag(board.flags, "USA_sv_case_paid_ibm"))
            self.assertFalse(board.can_click("sv_trial_ibm_staff"))
            return board.vars["USA_sv_off_openness"]
        self.assertEqual(openness("b", True) - openness("b", False), 2.0)    # seen through
        self.assertEqual(openness("a", True) - openness("a", False), 0.0)    # withdrawn

    def test_the_missile_order_takes_attention_or_political_power(self):
        board = Board(ai=False).advance("1962.1.1")
        board.vars["USA_sv_attention"] = 1.0
        board.answers["USA_SV.3"] = "a"
        board.fire("USA_SV.3")
        self.assertEqual((board.vars["USA_sv_attention"], board.political_power), (0.0, 500.0))
        board.fire("USA_SV.3")
        self.assertEqual((board.vars["USA_sv_attention"], board.political_power), (0.0, 450.0))


class Crises(unittest.TestCase):
    TABLE = build_board.board_crises.load()
    BY_KEY = {crisis["key"]: crisis for crisis in TABLE["crises"]}

    @classmethod
    def setUpClass(cls):
        cls.record = model.course()
        cls.idle = model.course(player=True, programs=False)

    def status(self, board, key):
        return board.vars[f"USA_sv_crisis_{key}"]

    def test_the_records_course_weathers_every_crisis(self):
        for key in self.BY_KEY:
            self.assertEqual((self.status(self.record, key), self.record.vars[f"USA_sv_ext_crisis_{key}"]), (2.0, 1.0), msg=key)
        self.assertEqual(self.record.vars["USA_sv_crises_open"], 0.0)
        self.assertFalse([entry for entry in self.record.log if entry[1].startswith("USA_SVC.")], msg="an AI country gets no page")
        self.assertFalse(self.record.missions)

    def test_a_bookmark_finds_the_earlier_crises_over(self):
        board = Board(start=model.START_1980)
        for key, crisis in self.BY_KEY.items():
            past = as_date(crisis["opens"]) < as_date(model.START_1980)
            self.assertEqual(board.has_flag(board.flags, f"USA_sv_crisis_seeded_{key}"), past, msg=key)
            self.assertEqual(self.status(board, key), 2.0 if past else 0.0, msg=key)
        board.advance(model.END)
        self.assertEqual([self.status(board, key) for key in self.BY_KEY], [2.0] * len(self.BY_KEY))

    def test_a_campaign_begun_inside_the_clock_still_gets_the_crisis(self):
        board = Board(start="1957.10.20", ai=False).advance("1957.11.2")
        self.assertEqual(self.status(board, "sputnik"), 1.0)

    def test_a_player_gets_the_page_the_clock_and_the_report(self):
        crisis = self.BY_KEY["sputnik"]
        board = Board(ai=False)
        board.monthly_hook = model.keep_up
        board.advance("1957.11.2")
        self.assertIn("USA_SVC.1", [entry[1] for entry in board.log])
        self.assertEqual(self.status(board, "sputnik"), 1.0)
        self.assertEqual(board.missions["USA_sv_crisis_sputnik_clock"] - board.today, crisis["days"] - 1)
        board.advance("1958.3.2")       # Science in the Schools opens in January 1958
        self.assertEqual(self.status(board, "sputnik"), 2.0)
        self.assertIn("USA_SVC.101", [entry[1] for entry in board.log])
        self.assertNotIn("USA_sv_crisis_sputnik_clock", board.missions)

    def test_the_clock_runs_out_on_the_day_the_crisis_is_judged(self):
        for key, crisis in self.BY_KEY.items():
            first_day = ".".join(str(part) for part in (*crisis["end_pulse"], 1))
            opened = Board(start=day_after(crisis["opens"], 0), ai=False)
            opened.advance(day_after(".".join(str(part) for part in (*crisis["open_pulse"], 1))))
            self.assertEqual(self.status(opened, key), 1.0, msg=key)
            self.assertEqual(opened.missions[f"USA_sv_crisis_{key}_clock"] - opened.today + 1,
                             len(list(self.days(opened.date, as_date(first_day)))) + 1, msg=key)

    @staticmethod
    def days(start, end):
        day = start
        while day < end:
            day = next_day(day)
            yield day

    def test_a_weathered_crisis_gives_attention_once_and_moves_no_meter(self):
        board = Board(ai=False).advance("1957.11.2")
        before = {name: value for name, value in board.vars.items() if name.startswith(("USA_sv_off_", "USA_sv_boff_", "USA_sv_stand_"))}
        board.vars["USA_sv_attention"] = 2.0
        board.run([("USA_sv_crisis_pass_sputnik", "=", "yes")], {})
        board.run([("USA_sv_crisis_pass_sputnik", "=", "yes")], {})
        board.run([("USA_sv_crisis_fail_sputnik", "=", "yes")], {})
        self.assertEqual(board.vars["USA_sv_attention"], 3.0)
        self.assertEqual(self.status(board, "sputnik"), 2.0)
        self.assertEqual(before, {name: board.vars[name] for name in before})

    def test_an_open_crisis_holds_back_one_attention_in_january(self):
        board = Board(ai=False).advance("1957.12.31")
        self.assertGreater(board.vars["USA_sv_crises_open"], 0)
        board.vars["USA_sv_attention"] = 0.0
        board.advance("1958.1.2")
        self.assertEqual(board.vars["USA_sv_attention"], 2.0)
        full = Board(ai=False).advance("1957.12.31")
        full.vars["USA_sv_attention"] = 6.0
        full.advance("1958.1.2")
        self.assertEqual(full.vars["USA_sv_attention"], 5.0, msg="a full hand does not hide what a crisis holds back")

    def test_sputnik_is_lost_without_the_schools(self):
        board = Board(ai=False).advance("1957.11.2")
        talent = board.vars["USA_sv_off_talent"]
        board.advance("1958.11.2")
        self.assertEqual((self.status(board, "sputnik"), board.vars["USA_sv_ext_crisis_sputnik"]), (3.0, 2.0))
        self.assertEqual(board.vars["USA_sv_off_talent"], talent - 4)
        self.assertEqual(board.vars["USA_sv_path_rust"], 2.0)
        self.assertIn("USA_SVC.201", [entry[1] for entry in board.log])
        self.assertEqual(board.vars["USA_sv_crises_open"], 0.0)

    def test_a_response_counts_in_the_test_and_is_taken_once(self):
        board = Board(ai=False).advance("1957.11.2")
        attention = board.vars["USA_sv_attention"]
        self.assertTrue(board.click("sv_crisis_sputnik_adviser"))
        self.assertEqual(self.status(board, "sputnik"), 2.0, msg="grants at the middle and the adviser make two")
        self.assertEqual(board.vars["USA_sv_attention"], attention - 1 + self.TABLE["pass_attention"])
        self.assertFalse(board.click("sv_crisis_sputnik_adviser"))

    def test_the_eight_go_east_when_the_services_buy_little(self):
        def run(respond):
            board = Board(ai=False)
            board.vars["USA_sv_lv_proc"] = 0.0
            board.advance("1957.6.2")
            if respond:
                self.assertTrue(board.click("sv_crisis_eight_contract"))
            return board.advance("1957.10.2")
        lost, saved = run(False), run(True)
        self.assertEqual((self.status(lost, "eight"), self.status(saved, "eight")), (3.0, 2.0))
        self.assertEqual(lost.vars["USA_sv_off_valley"], saved.vars["USA_sv_off_valley"] - 8)
        self.assertEqual(lost.vars["USA_sv_boff_r128"], saved.vars["USA_sv_boff_r128"] + 4)

    def test_every_response_agrees_with_its_trigger_and_takes_its_price(self):
        for key, crisis in self.BY_KEY.items():
            for response in crisis["responses"]:
                button = f"sv_crisis_{key}_{response['key']}"
                board = Board(start=day_after(crisis["opens"], 0), ai=False)
                self.assertFalse(board.can_click(button), msg=button)
                board.advance(day_after(".".join(str(part) for part in (*crisis["open_pulse"], 1))))
                board.vars["USA_sv_attention"] = response["cost"] - 1
                self.assertFalse(board.can_click(button), msg=button)
                board.vars["USA_sv_attention"] = float(response["cost"])
                self.assertTrue(board.click(button), msg=button)
                self.assertEqual(board.vars[f"USA_sv_crisis_lift_{key}"], response["lift"], msg=button)
                self.assertFalse(board.can_click(button), msg=button)

    def test_a_player_who_starts_nothing_loses_crises_too(self):
        self.assertIn("Sputnik", model.crises_lost(self.idle))
        self.assertEqual(model.crises_lost(model.course(player=True)), [])


def procurement_low_until_1958(state):
    state.vars["USA_sv_lv_proc"] = 0.0 if state.date < (1958, 1, 1) else 1.0


class Paths(unittest.TestCase):
    TABLE = build_board.board_paths.load()
    NUMBER = {path["key"]: path["number"] for path in TABLE["paths"]}
    # One modelled course for each ending. The first is the record's.
    COURSES = {
        "open": {},
        "utility": {"answers": {2: "c", 6: "b"}},
        "blue": {"answers": {4: "b"}},
        "eastern": {"player": True, "hook": procurement_low_until_1958},
        "rising": {"levers": {"japan": 0}, "answers": {9: "c"}},
        "redmond": {"answers": {11: "b"}},
        "bills": {"answers": {12: "b"}},
        "arsenal": {"levers": {"export": 2, "proc": 2}, "answers": {1: "b"}},
        "rust": {"levers": {"proc": 0, "univ": 0, "immig": 0}},
    }

    @classmethod
    def setUpClass(cls):
        cls.boards = {key: model.course(**course) for key, course in cls.COURSES.items()}

    def test_every_ending_is_reached_by_a_modelled_course(self):
        self.assertEqual(set(self.COURSES), set(self.NUMBER))
        for key, board in self.boards.items():
            self.assertEqual(board.vars["USA_sv_ending"], self.NUMBER[key], msg=f"{key} ended in {model.ending(board)}")
            self.assertTrue(board.has_flag(board.flags, "USA_sv_closed"), msg=key)
            self.assertEqual({idea for idea in board.ideas if idea.startswith("USA_sv_ending_")}, {f"USA_sv_ending_{key}"})

    def test_the_record_leads_with_the_first_path_from_both_bookmarks(self):
        for start in (model.START_1949, model.START_1980):
            leads = set()
            board = model.course(start=start, hook=lambda state, leads=leads: leads.add(state.vars["USA_sv_lead"]))
            self.assertEqual(leads, {1.0}, msg=start)
            self.assertEqual([board.vars[f"USA_sv_era_{era['id']}"] for era in self.TABLE["checkpoints"]], [1.0] * 3, msg=start)
            self.assertEqual(board.vars["USA_sv_ending"], 1.0, msg=start)

    def test_a_bloc_that_holds_the_government_still_counts_as_an_ally(self):
        scores = []
        for state in (0.0, 4.0, 5.0):
            board = Board(start="1975.1.1", ai=False)
            board.vars["USA_sv_state_ibm"] = state
            board.run([("USA_sv_path_scores", "=", "yes")], {})
            scores.append(board.vars["USA_sv_score_blue"])
        self.assertEqual((scores[1] - scores[0], scores[2] - scores[0]), (3.0, 3.0))

    def test_an_era_verdict_names_the_path_it_was_given_to(self):
        events = (MOD / "events/USA_Silicon_Valley_Board_path_events.txt").read_text(encoding="utf-8")
        text = (MOD / "localisation/english/USA_Silicon_Valley_Board_paths_l_english.yml").read_text(encoding="utf-8-sig")
        named = (MOD / "common/scripted_localisation/USA_Silicon_Valley_Board_paths_scripted_localisation.txt").read_text(encoding="utf-8")
        for era in build_board.board_paths.load()["checkpoints"]:
            self.assertIn(f"custom_effect_tooltip = USA_sv_era_{era['id']}_tt", events)
            self.assertIn(f"[USA_sv_era_{era['id']}_winner]", text)
            self.assertIn(f"name = USA_sv_era_{era['id']}_winner", named)

    def test_both_bookmarks_score_the_record_alike(self):
        late = model.course(start=model.START_1980)
        for path in self.TABLE["paths"]:
            name = f"USA_sv_score_{path['key']}"
            self.assertEqual(late.vars[name], self.boards["open"].vars[name], msg=name)

    def test_a_closed_path_scores_nothing(self):
        record = self.boards["open"]
        self.assertEqual((record.vars["USA_sv_score_utility"], record.vars["USA_sv_score_bills"]), (0.0, 0.0))
        self.assertEqual(self.boards["bills"].vars["USA_sv_score_redmond"], 0.0)

    def test_only_a_player_gets_the_verdicts_the_super_event_and_the_epilogue(self):
        record, player = self.boards["open"], self.boards["eastern"]
        self.assertFalse([entry for entry in record.log if entry[1].startswith("USA_SVE.")])
        self.assertFalse([name for name in record.stats if name.startswith("Super_Event_")])
        pages = [entry[1] for entry in player.log if entry[1].startswith("USA_SVE.")]
        self.assertEqual(pages, ["USA_SVE.1", "USA_SVE.2", "USA_SVE.3", f"USA_SVE.{10 + self.NUMBER['eastern']}"])
        self.assertEqual({name: count for name, count in player.stats.items() if name.startswith("Super_Event_")},
                         {"Super_Event_USA_SV_Eastern_Play": 1})

    def test_the_board_closes_once(self):
        board = Board(start="2003.11.1", ai=False).advance("2004.3.2")
        self.assertEqual(board.stats["Super_Event_USA_SV_Open_Play"], 1)
        board.run([("USA_sv_close", "=", "yes")], {})
        self.assertEqual(board.stats["Super_Event_USA_SV_Open_Play"], 1)
        self.assertEqual(len([entry for entry in board.log if entry[1] == "USA_SVE.11"]), 1)

    def test_the_super_event_table_and_its_text_hold_every_ending(self):
        paths = build_board.board_paths
        table = (MOD.parent / "_tools/super_events/super_events.csv").read_text(encoding="utf-8-sig").splitlines()
        for row in paths.super_rows(self.TABLE):
            self.assertIn(row, table)
        text = (MOD / "localisation/english/CWIC_Super_Events_l_english.yml").read_text(encoding="utf-8-sig").splitlines()
        for line in paths.super_loc(self.TABLE):
            self.assertIn(line, text)
        generated = (MOD / "common/scripted_effects/CWIC_Super_Event_Generated_Effects.txt").read_text(encoding="utf-8-sig")
        for path in self.TABLE["paths"]:
            self.assertIn(f"{paths.super_effect(path)} = {{", generated)


class Focus(unittest.TestCase):
    FOCUS = build_board.board_focus
    TABLE = build_board.board_focus.load()
    YEAR = {"50": "1955.3.1", "60": "1966.3.1", "70": "1978.3.1", "80": "1987.9.1", "90": "1994.3.1"}

    @classmethod
    def setUpClass(cls):
        tree = parse_file(MOD / "common/national_focus" / cls.FOCUS.OUT_NAME)
        cls.focuses = {first(body, "id"): body for kind, _, body in tree if kind == "shared_focus"}

    def each(self):
        for decade in self.TABLE["decades"]:
            for focus in decade["focuses"]:
                yield decade, focus, self.FOCUS.focus_id(decade, focus)

    def test_every_usa_tree_carries_the_branch_of_its_decade_once(self):
        self.assertEqual(self.FOCUS.problems({decade["key"] for decade in self.TABLE["decades"]}), [])
        self.assertGreater(len(self.FOCUS.tree_files()), 150)

    def test_every_focus_is_written_with_its_links(self):
        self.assertEqual(set(self.focuses), {name for _, _, name in self.each()})
        for decade, focus, name in self.each():
            body = self.focuses[name]
            for word in ("prerequisite", "mutually_exclusive"):
                for link in every(body, word):
                    self.assertIn(first(link, "focus"), self.focuses, msg=name)
            self.assertEqual(first(body, "allow_branch") is not None, focus["key"] == "root", msg=name)
            if not focus["record"]:
                self.assertEqual(first(first(body, "ai_will_do"), "factor"), "0", msg=name)
                self.assertIsNotNone(first(body, "mutually_exclusive"), msg=name)
        places = [(first(body, "x"), first(body, "y"), name[:9]) for name, body in self.focuses.items()]
        self.assertEqual(len(places), len(set(places)))

    def test_icons_and_text_exist(self):
        sprites = "".join(path.read_text(encoding="utf-8", errors="replace") for path in (MOD / "interface").glob("*.gfx"))
        keys = loc_keys()
        for _, _, name in self.each():
            self.assertIn(f'"{first(self.focuses[name], "icon")}"', sprites, msg=name)
            for key in (name, name + "_desc", name + "_tt"):
                self.assertIn(key, keys)
        self.assertIn(self.TABLE["bonus"]["name"], keys)

    def test_the_boards_part_is_a_players_only(self):
        watched = ("USA_sv_attention", "USA_sv_off_", "USA_sv_stand_", "USA_sv_path_", "USA_sv_prog_")
        for decade, _focus, name in self.each():
            reward = first(self.focuses[name], "completion_reward")
            for ai in (True, False):
                board = Board(start=self.YEAR[decade["key"]], ai=ai)
                board.vars["USA_sv_attention"] = 2.0
                before = {key: value for key, value in board.vars.items() if key.startswith(watched)}
                board.run(reward, {})
                after = {key: value for key, value in board.vars.items() if key.startswith(watched)}
                self.assertEqual(before == after, ai, msg=f"{name} for {'an AI country' if ai else 'a player'}")
                self.assertEqual(board.stats["add_tech_bonus"], 1, msg=name)

    def test_a_program_focus_starts_its_program_at_no_cost_or_gives_attention(self):
        reward = first(self.focuses["USA_sv_f60_net"], "completion_reward")
        for start, started, attention in (("1966.3.1", 1.0, 2.0), ("1961.3.1", 0.0, 3.0)):
            board = Board(start="1961.1.1", ai=False).advance(start)    # seated before the program opens, so it is not under way
            board.vars["USA_sv_attention"] = 2.0
            board.run(reward, {})
            self.assertEqual((board.vars["USA_sv_prog_arpanet"], board.vars["USA_sv_attention"]), (started, attention), msg=start)

    def test_a_choice_against_the_record_moves_its_path(self):
        board = Board(start="1955.3.1", ai=False)
        board.run(first(self.focuses["USA_sv_f50_whole"], "completion_reward"), {})
        self.assertEqual(board.vars["USA_sv_path_utility"], 4.0)

    def test_standing_from_a_focus_shows_at_once(self):
        board = Board(start="1955.3.1", ai=False)
        board.vars["USA_sv_stand_bell"] = 40.0
        board.run([("USA_sv_bloc_states", "=", "yes")], {})
        before = board.vars["USA_sv_state_bell"]
        board.run(first(self.focuses["USA_sv_f50_whole"], "completion_reward"), {})
        self.assertEqual(board.vars["USA_sv_stand_bell"], 55.0)
        self.assertGreater(board.vars["USA_sv_state_bell"], before)

    def test_the_export_focus_of_1984_sets_the_lever(self):
        text = (MOD / "common/national_focus/USA_1984_Term_FP.txt").read_text(encoding="utf-8", errors="replace")
        block = text[text.index("id = USA_FP84_Strengthen_Technological_Export_Controls"):][:900]
        self.assertIn("set_variable = { USA_sv_lv_export = 2 }", block)
        self.assertIn("USA_sv_tt_export_strict_focus", loc_keys())


class Debug(unittest.TestCase):
    def setUp(self):
        self.board = Board(ai=False)
        self.board.debug = True

    def take(self, key):
        self.assertTrue(self.board.take("USA_sv_dbg_" + key), key)

    def test_only_a_player_in_debug_mode_is_offered_the_kit(self):
        names = [name for name in self.board.decisions if name.startswith("USA_sv_dbg_")]
        self.assertGreater(len(names), 10)
        for ai, debug in ((False, False), (True, True)):
            board = Board(ai=ai)
            board.debug = debug
            self.assertFalse([name for name in names if board.can_take(name)])

    def test_the_report_agrees_with_the_board_and_changes_nothing(self):
        for start in ("1949.5.23", "1980.1.1"):
            board = Board(start=start, ai=False)
            board.debug = True
            before = dict(board.vars)
            board.take("USA_sv_dbg_report")
            self.assertEqual(board.vars, before)
            stamp = "[12:00:00][" + start + ".12]: "
            found = read_log.reports([stamp + line for line in board.lines], "1949.5.23" if start < "1950" else None)
            self.assertEqual(len(found), 1)
            self.assertTrue(found[0]["whole"])
            self.assertEqual((found[0]["date"], found[0]["start"]), (start, start))
            self.assertEqual(len(found[0]["values"]), sum(len(names) for names in board_debug.report_groups().values()))
            self.assertEqual(read_log.compare(found[0]), [])
        self.assertFalse([line for line in board.lines if "[" in line], "a variable of the report was not read")

    def test_the_report_names_only_variables_the_board_sets(self):
        board = Board(ai=True).advance("2004.2.1")
        for names in board_debug.report_groups().values():
            for name in names:
                self.assertIn("USA_sv_" + name, board.vars)

    def test_standing_and_attention(self):
        for key, state in (("allies", 4), ("enemies", 0), ("neutral", 2)):
            self.take(key)
            self.assertEqual({self.board.vars["USA_sv_state_" + bloc] for bloc in model.BLOCS}, {state}, key)
        self.take("attention")
        self.assertEqual(self.board.vars["USA_sv_attention"], 6)

    def test_every_crisis_opens_and_ends_both_ways(self):
        for key, result in (("crisis_pass", 2), ("crisis_fail", 3)):
            self.setUp()
            self.assertFalse(self.board.can_take("USA_sv_dbg_" + key))
            for crisis in build_board.board_crises.load()["crises"]:
                self.take("crisis_open")
                self.assertEqual(self.board.vars["USA_sv_crises_open"], 1)
                self.assertEqual(self.board.log[-1][1], f"USA_SVC.{crisis['id']}")
                self.take(key)
                self.assertEqual(self.board.vars["USA_sv_crisis_" + crisis["key"]], result)
                self.assertEqual(self.board.vars["USA_sv_crises_open"], 0)
            self.assertFalse(self.board.can_take("USA_sv_dbg_crisis_open"))
            self.assertFalse(self.board.missions)

    def test_pages_and_endings_come_in_turn(self):
        for key, first, count, prefix in (("showdown", 1, 13, "USA_SV."), ("fork", 1, 6, "USA_SVF."), ("story", 1, 21, "USA_SVH."), ("ending", 11, 9, "USA_SVE.")):
            before = len(self.board.log)
            for _ in range(count):
                self.take(key)
            sent = [entry[1] for entry in self.board.log[before:] if entry[1].startswith(prefix) and entry[2] != "not sent"]
            self.assertEqual(sent, [prefix + str(first + step) for step in range(count)])
        self.assertEqual(len([idea for idea in self.board.ideas if idea.startswith("USA_sv_ending_")]), 1)

    def test_a_bill_is_queued_and_its_votes_are_set(self):
        self.assertFalse(self.board.can_take("USA_sv_dbg_house_pass"))
        self.board.vars.update(US_HOUSE_SIZE=435, moderate_dem=22, progressive_dem=7, dixiecrat_dem=16,
                               liberal_gop=10, moderate_gop=21, conservative_gop=20)
        self.take("bills")
        self.board.run(self.board.effects["USA_start_next_congress_bill"], {})
        self.assertEqual(len(self.board.votes), 1)
        for key, needed in (("house_fail", 67), ("house_pass", 0)):
            self.take(key)
            self.assertEqual(self.board.vars["usa_vote_house_needed"], needed)
        self.assertEqual(self.board.vars["usa_vote_senate_needed"], 0)


class Pictures(unittest.TestCase):
    """pictures.json: each page shows the picture it names, and a cut picture keeps its credit."""
    def test_the_files_are_as_the_builder_leaves_them(self):
        self.assertEqual(build_pictures.problems(), [])

    def test_every_page_shows_the_picture_of_the_table(self):
        shown = {}
        for path in (MOD / "events").glob(PREFIX + "*.txt"):
            for _, _, event in [entry for entry in parse_file(path) if entry[0] in ("country_event", "news_event")]:
                shown[first(event, "id")] = first(event, "picture")
        for event, key in pictures.TABLE["pages"].items():
            self.assertEqual(shown.pop(event), pictures.sprite(key), event)
        rest = {event: sprite for event, sprite in shown.items() if sprite not in pictures.GENERAL.values()}
        self.assertEqual(sorted(rest), [f"USA_SVC.{number}" for number in range(1, 9)])     # the newspapers of the crises
        self.assertFalse([event for event in shown if event in pictures.TABLE["pages"]])

    def test_every_sprite_is_registered_and_its_file_exists(self):
        wanted = {pictures.sprite(key) for key in pictures.TABLE["pages"].values()}
        for path in (MOD / "interface").rglob("*.gfx"):
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            for name in [name for name in wanted if name in text]:
                found = re.search(r'name\s*=\s*"?' + re.escape(name) + r'"?\s+texture[fF]ile\s*=\s*"?([^"\s]+)', text)
                if found:
                    self.assertTrue((MOD / found[1].replace("//", "/")).exists(), found[1])
                    wanted.discard(name)
        self.assertEqual(wanted, set())

    def test_an_unfree_photograph_is_refused(self):
        known = build_pictures.sources()
        unfree = next(strip for strip, row in known.items() if "NONFREE" in row[1])
        with mock.patch.dict(pictures.TABLE["cuts"], {"x": {"strip": unfree, "x": 0, "y": 0}}), self.assertRaises(SystemExit):
            build_pictures.texts()


class References(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board = Board(startup=False)
        cls.trees = []
        for folder in ("common/scripted_effects", "common/scripted_triggers", "common/decisions", "common/on_actions", "events"):
            for path in sorted((MOD / folder).glob(PREFIX + "*.txt")):
                cls.trees.append((path.name, parse_file(path)))

    def test_every_event_sent_exists(self):
        for name, tree in self.trees:
            for key, _, value in walk(tree):
                if key not in ("country_event", "news_event"):
                    continue
                if isinstance(value, list) and first(value, "title") is not None:
                    continue  # the event's own definition
                sent = first(value, "id") if isinstance(value, list) else value
                self.assertIn(sent, self.board.events, msg=name)

    def test_every_answer_can_be_run(self):
        """Each option of each page runs without a word the interpreter does not know."""
        for event, body in self.board.events.items():
            for option in every(body, "option"):
                letter = first(option, "name").rsplit(".", 1)[-1]
                if first(option, "name") == "USA_sv_ask_later":
                    continue    # a player's option, which does nothing
                board = Board(start="1990.1.1", answers={event: letter})
                board.flags.update({flag: None for flag in SUIT_FLAGS})
                # A firm's page is answered only while its decision waits for Washington.
                board.vars.update({f"USA_sv_fork_{fork['key']}": -1.0 for fork in FORKS if event == f"USA_SVF.{fork['id']}"})
                if event.startswith("USA_SVH."):
                    board.vars["USA_sv_arc_" + event.removeprefix("USA_SVH.")] = -1.0
                board.fire(event)
                self.assertEqual(board.log[-1][1:], (event, letter))

    def test_every_decision_can_be_run(self):
        for name, decision in self.board.decisions.items():
            board = Board(ai=False)
            board.test(first(decision, "visible", []), {})
            board.test(first(decision, "available", []), {})
            board.run(first(decision, "complete_effect", []), {})

    def test_text_keys_exist(self):
        keys = loc_keys()
        missing = set()
        for name, tree in self.trees:
            for key, _, value in walk(tree):
                if key in ("title", "desc", "custom_effect_tooltip", "tooltip") and isinstance(value, str):
                    if value not in keys:
                        missing.add(f"{name}: {value}")
                if key == "option" and isinstance(value, list) and first(value, "name") not in keys:
                    missing.add(f"{name}: {first(value, 'name')}")
        for name in self.board.decisions:
            if name not in keys:
                missing.add(f"decision {name}")
        self.assertEqual(sorted(missing), [])


if __name__ == "__main__":
    unittest.main()
