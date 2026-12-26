"""Tests of the American technology base, run on the mod's own script by script_sim.py.

    python -B -m unittest discover -s _tools/silicon_valley -p "test_*.py"

Nothing here starts the game. A pass means the script does what the design says under the assumptions listed in
README.md; it does not replace a playtest.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import board_model as model  # noqa: E402
import build_board  # noqa: E402
import build_screen  # noqa: E402
import re  # noqa: E402

from script_sim import MOD, PREFIX, Board, as_date, every, first, next_day, parse_file  # noqa: E402

SUIT_FLAGS = ("USA_sv_ibm_suit", "USA_sv_att_suit", "USA_sv_att_breakup", "USA_sv_ms_suit")


def day_after(date, days=1):
    date = as_date(date)
    for _ in range(days):
        date = next_day(date)
    return ".".join(str(part) for part in date)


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


class Generated(unittest.TestCase):
    def test_generated_files_match_the_data(self):
        self.assertEqual(build_board.stale(), [])

    def test_screen_files_match_the_generator(self):
        self.assertEqual(build_screen.stale(), [])


class Screen(unittest.TestCase):
    def test_the_board_is_listed_on_the_politics_tab(self):
        self.assertIn(float(build_screen.POLITICS_ID), Board().arrays["country_politics_list"])
        self.assertEqual(Board().advance("1950.1.2").arrays["country_politics_list"].count(float(build_screen.POLITICS_ID)), 1)

    def test_a_lever_button_moves_the_lever_for_political_power(self):
        board = Board(ai=False)
        self.assertTrue(board.click("sv_lever_univ_up"))
        self.assertEqual(board.vars["USA_sv_lv_univ"], 2.0)
        self.assertEqual(board.political_power, 500.0 - build_screen.LEVER_COST)
        self.assertFalse(board.click("sv_lever_univ_down"))   # once a year
        self.assertFalse(board.can_take("USA_sv_univ_down"))  # the decision agrees with the button

    def test_a_lever_button_needs_the_political_power(self):
        board = Board(ai=False)
        board.political_power = 10.0
        self.assertFalse(board.click("sv_lever_trust_up"))

    def test_tabs_and_close(self):
        board = Board(ai=False)
        board.vars["USA_sv_show"] = 1.0
        self.assertTrue(board.click("sv_tab_docket"))
        self.assertEqual(board.vars["USA_sv_tab"], 1.0)
        self.assertTrue(board.test(board.gui_triggers["sv_page_docket_visible"], {}))
        self.assertFalse(board.test(board.gui_triggers["sv_page_board_visible"], {}))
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
        gui = first(first(parse_file(build_screen.OUT_SGUI), "scripted_gui"), "USA_sv_board_gui")
        for name, _, _ in first(gui, "properties"):
            self.assertIn(name, names)
        for name, _, _ in first(gui, "triggers") + first(gui, "effects"):
            self.assertIn(re.sub(r"_(visible|click_enabled|click)$", "", name), names)

    def test_screen_text_and_selectors_exist(self):
        keys = loc_keys() | {"CLOSE"}
        layout = build_screen.OUT_GUI.read_text(encoding="utf-8")
        selectors = {first(block, "name") for _, _, block in parse_file(build_screen.OUT_SLOC)}
        selectors |= {first(block, "name") for path in (MOD / "common/scripted_localisation").glob(PREFIX + "*.txt") for _, _, block in parse_file(path)}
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
        mine = {flag for flag in board.flags if "_bt_" not in flag}
        self.assertEqual(mine, {flag for flag in flags if "_bt_" not in flag})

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

    def test_a_top_lever_is_paid_for_each_january_or_falls_back(self):
        rich = Board(ai=False)
        rich.vars["USA_sv_lv_proc"] = 2.0
        rich.advance("1951.2.1")
        self.assertEqual(rich.vars["USA_sv_lv_proc"], 2.0)
        self.assertAlmostEqual(rich.stats["money"], -0.6)   # January 1950 and 1951; the first year is free
        poor = Board(ai=False, money=0.1)
        poor.vars["USA_sv_lv_proc"] = 2.0
        poor.advance("1950.2.1")
        self.assertEqual(poor.vars["USA_sv_lv_proc"], 1.0)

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
                board = Board(start="1990.1.1", answers={event: letter})
                board.flags.update({flag: None for flag in SUIT_FLAGS})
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
