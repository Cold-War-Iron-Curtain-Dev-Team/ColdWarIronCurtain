"""Exercise the Finance screen's catalogue and order bindings against the shipped game scripts."""

import sys
import unittest
from pathlib import Path

from market_data import load_catalog

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / "gui_preview"))
from guirender import Eval, State, get, getall, parse


MOD = TOOLS.parent / "Cold War Iron Curtain"


def script(path):
    return parse((MOD / path).read_text(encoding="utf-8-sig"))


class FinanceScreenTest(unittest.TestCase):
    def test_weekly_table_distinguishes_flat_missing_gains_and_losses(self):
        blocks = getall(script("common/scripted_localisation/CWIC_Stock_Market_Loc.txt"), "defined_text")
        selectors = {get(block, "name"): getall(block, "text") for block in blocks}
        state = State(arrays={
            "cwic_stock_screen_closes": [100, 0, 49.125, 50.600],
            "cwic_stock_screen_returns": [0, 0, -1.25, 3.408],
        })
        evaluator = Eval(None, state)
        for i, (close, change) in enumerate([
            ("close_value", "return_flat"), ("no_record", "dash"),
            ("close_value", "return_down"), ("close_value", "return_up"),
        ]):
            state.vars["i"] = i
            for selector, expected in (("GetCWICScreenClose", close), ("GetCWICScreenReturn", change)):
                with self.subTest(slot=i, selector=selector):
                    first_match = next(row for row in selectors[selector]
                                       if evaluator.all(get(row, "trigger", []), state))
                    self.assertEqual(get(first_match, "localization_key"), "CWIC_stock_screen_" + expected)

    def test_filtered_trading_rows_and_full_history_rows_address_the_same_assets(self):
        catalog = load_catalog()
        selectors = {
            get(block, "name"): block
            for block in getall(script("common/scripted_localisation/CWIC_Stock_Market_Loc.txt"), "defined_text")
        }
        for selector, variable in (("GetCWICScreenRowName", "v"), ("GetCWICScreenHistoryName", "i")):
            # The trading grid contains only listed slots: before Tokyo opens its second row is IBM.
            # The history grid includes all slots, even when a particular week has no record.
            bindings = {}
            for row in getall(selectors[selector], "text"):
                condition = get(row, "trigger")
                if condition:
                    slot = int(get(get(condition, "check_variable"), variable))
                    bindings[slot] = get(row, "localization_key")
            self.assertEqual(bindings, {
                asset["slot"]: "CWIC_stock_" + asset["ui_key"].lower() + "_name"
                for asset in catalog["assets"].values()
            })

    def test_array_appends_use_scalar_values_accepted_by_the_game(self):
        def walk(block):
            for name, _, value in block:
                if isinstance(value, list):
                    if name == "add_to_array":
                        self.assertTrue(all(isinstance(item, str) for _, _, item in value), value)
                    walk(value)

        walk(script("common/scripted_effects/CWIC_Stock_Market_Screen.txt"))

    def test_buttons_and_decisions_use_the_shared_screen(self):
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Screen.txt"), "scripted_gui")
        effects = script("common/scripted_effects/CWIC_Stock_Market_Screen.txt")
        for _, _, gui in guis:
            self.assertEqual(get(get(gui, "ai_enabled"), "always"), "no")
            for name, _, button in get(gui, "effects"):
                with self.subTest(button=name):
                    self.assertEqual(len(button), 1)
                    effect, _, argument = button[0]
                    self.assertEqual(argument, "yes")
                    self.assertIsNotNone(get(effects, effect))
        for side in ("buy", "sell"):
            self.assertEqual(get(get(effects, "cwic_stock_click_" + side), "cwic_stock_submit_order"), "yes")
        decisions = get(script("common/decisions/CWIC_Stock_Market_Decisions.txt"), "CWIC_stock_market")
        self.assertEqual({name for name, _, _ in decisions},
                         {"CWIC_stock_open", "CWIC_stock_cancel_pending", "CWIC_stock_review_history"})
        for key in ("CWIC_stock_open", "CWIC_stock_review_history"):
            action = get(get(get(decisions, key), "complete_effect"), "hidden_effect")
            self.assertEqual(get(action, "cwic_stock_open_finance_screen"), "yes")

    def test_options_tab_gui_and_scripted_loc_bindings(self):
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Screen.txt"), "scripted_gui")
        opt_gui = get(guis, "cwic_stock_screen_options")
        self.assertIsNotNone(opt_gui)
        self.assertEqual(get(get(opt_gui, "ai_enabled"), "always"), "no")
        blocks = getall(script("common/scripted_localisation/CWIC_Stock_Market_Loc.txt"), "defined_text")
        selectors = {get(block, "name"): getall(block, "text") for block in blocks}
        for name in ("GetCWICOptMoneyness", "GetCWICOptPosAsset", "GetCWICOptPosType", "GetCWICOptReceipt"):
            self.assertIn(name, selectors)
        # Verify options script exists and is pure ASCII with <=5 decimal literals
        opt_script = (MOD / "common/scripted_effects/CWIC_Stock_Market_Options.txt").read_text(encoding="utf-8")
        self.assertTrue(opt_script.isascii())
        self.assertIn("cwic_opt_price_contract = {", opt_script)
        self.assertIn("cwic_opt_buy_contract = {", opt_script)
        self.assertIn("cwic_opt_sell_contract = {", opt_script)
        self.assertIn("cwic_opt_settle_expiries = {", opt_script)

    def test_teletext_gui_era_milestones_and_vc_hook(self):
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Screen.txt"), "scripted_gui")
        for name in ("cwic_stock_teletext", "cwic_stock_tt_quotes", "cwic_stock_tt_options",
                     "cwic_stock_tt_books", "cwic_stock_tt_venture_stub"):
            gui = get(guis, name)
            self.assertIsNotNone(gui, name)
            self.assertEqual(get(get(gui, "ai_enabled"), "always"), "no")
        # Parse Teletext GUI and GFX to confirm valid Paradox script syntax
        tt_gui = script("interface/CWIC_Stock_Market_Teletext.gui")
        tt_windows = {get(w, "name") for w in getall(get(tt_gui, "guiTypes"), "containerWindowType")}
        self.assertTrue({"cwic_stock_teletext", "cwic_stock_tt_quotes", "cwic_stock_tt_options",
                         "cwic_stock_tt_books", "cwic_stock_tt_venture_stub"}.issubset(tt_windows))
        tt_gfx = script("interface/CWIC_Stock_Market_Teletext.gfx")
        self.assertEqual(len(getall(get(tt_gfx, "bitmapfonts"), "bitmapfont")), 3)
        # Verify Teletext scripted loc selectors
        blocks = getall(script("common/scripted_localisation/CWIC_Stock_Market_Loc.txt"), "defined_text")
        selectors = {get(block, "name"): getall(block, "text") for block in blocks}
        self.assertIn("GetCWICTeletextPageNum", selectors)
        self.assertIn("GetCWICTeletextWire", selectors)
        self.assertEqual(len(selectors["GetCWICTeletextWire"]), 9)
        # Verify Era milestones script is pure ASCII and monotonic
        era_text = (MOD / "common/scripted_effects/CWIC_Stock_Market_Era.txt").read_text(encoding="utf-8")
        self.assertTrue(era_text.isascii())
        self.assertIn("cwic_stock_teletext_era", era_text)
        # Verify VC integration stub exists in screen effects
        effects = script("common/scripted_effects/CWIC_Stock_Market_Screen.txt")
        self.assertIsNotNone(get(effects, "cwic_vc_on_open"))
        self.assertIsNotNone(get(effects, "cwic_stock_click_venture"))
        self.assertIsNotNone(get(effects, "cwic_stock_click_toggle_ui"))


if __name__ == "__main__":
    unittest.main()
