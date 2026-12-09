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

    def test_finance_and_decisions_submit_identical_one_lot_orders(self):
        controls = get(script("common/scripted_guis/CWIC_Stock_Market_Screen.txt"), "scripted_gui")
        trade = get(controls, "cwic_stock_screen_trading")
        decisions = get(script("common/decisions/CWIC_Stock_Market_Decisions.txt"), "CWIC_stock_market")
        for side, lots in (("buy", "1"), ("sell", "-1")):
            button = get(get(trade, "effects"), "stock_" + side + "_click")
            for asset in load_catalog()["assets"].values():
                with self.subTest(side=side, asset=asset["name"]):
                    decision = get(decisions, "CWIC_stock_" + side + "_" + asset["ui_key"].lower())
                    order = get(get(decision, "complete_effect"), "hidden_effect")
                    for action, slot in ((button, "cwic_stock_screen_slot"), (order, str(asset["slot"]))):
                        variables = {name: value for block in getall(action, "set_temp_variable")
                                     for name, _, value in block}
                        self.assertEqual(variables, {"cwic_stock_asset": slot, "cwic_stock_order": lots})
                        self.assertEqual(getall(action, "cwic_stock_submit_order"), ["yes"])
        self.assertEqual(get(get(get(trade, "effects"), "stock_cancel_click"), "cwic_stock_cancel_orders"), "yes")


if __name__ == "__main__":
    unittest.main()
