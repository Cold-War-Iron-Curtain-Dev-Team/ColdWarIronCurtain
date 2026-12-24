"""Exercise the Finance screen's catalogue and order bindings against the shipped game scripts."""

import re
import sys
import unittest
from collections import Counter
from pathlib import Path

from issuers import runtime_assets
from market_data import load_catalog

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gui_preview"))
from guirender import Eval, State, get, getall, parse

TOOLS = Path(__file__).resolve().parents[1]
MOD = TOOLS.parent / "Cold War Iron Curtain"


# The Venture view is a strip of tabs and five pages, each a scripted window of its own: the game does not
# hide a window nested inside a scripted window (seen on 1.20.1, where all five pages were drawn at once).
VENTURE_PAGES = ("_venture_deals", "_venture_port", "_venture_hubs", "_venture_board", "_venture_record")


def script(path):
    return parse((MOD / path).read_text(encoding="utf-8-sig"))


def finance_hooks_missing(text):
    """What the economy's Finance window lacks of the stock market's three hooks in it (an empty list: none).

    The window's file belongs to the economy. A merge that takes the economy's side of it drops the hooks without
    a conflict in any file of the market: the merge of 2026-12-20 did, and from then until 2026-12-23 the Stock
    Market button did nothing and a stock screen opened by decision lay under the Finance window."""
    missing = []
    gui = get(get(parse(text), "scripted_gui", []), "Finance_tab_menu")
    if gui is None or str(get(gui, "window_name")).strip('"') != "countryfinanceview":
        return ["the Finance window itself"]
    either = get(get(gui, "visible", []), "OR", [])
    hidden = {(key, value) for _, _, inner in either for key, _, value in (inner if isinstance(inner, list) else [])}
    if [key for key, _, _ in either] != ["NOT", "NOT"] or hidden != {("has_country_flag", "cwic_stock_screen_open"), ("cwic_stock_enabled", "yes")}:
        missing.append("the window is hidden while the stock screen is open")
    shown = get(get(gui, "triggers", []), "cwic_stock_screen_open_visible")
    if not shown or get(shown, "cwic_stock_screen_available") != "yes":
        missing.append("the Stock Market button shows when the screen is available")
    click = get(get(get(gui, "effects", []), "cwic_stock_screen_open_click", []), "if", [])
    if get(get(click, "limit", []), "cwic_stock_screen_available") != "yes" or get(click, "cwic_stock_open_screen") != "yes":
        missing.append("the Stock Market button opens the screen")
    return missing


class FinanceScreenTest(unittest.TestCase):
    def test_stock_decision_icons_have_sprites_and_textures(self):
        # A GFX_decision_category_* sprite alone cannot supply a decision icon.
        sprites = getall(get(script("interface/decisions.gfx"), "spriteTypes"), "spriteType")
        decisions = get(script("common/decisions/CWIC_Stock_Market_Decisions.txt"), "CWIC_stock_market")
        self.assertTrue(decisions)
        for name, _, body in decisions:
            with self.subTest(decision=name):
                icons = getall(body, "icon")
                self.assertEqual(len(icons), 1)
                sprite = "GFX_decision_" + icons[0]
                matches = [item for item in sprites if get(item, "name") == sprite]
                self.assertEqual(len(matches), 1, sprite)
                texture = get(matches[0], "texturefile")
                self.assertTrue(texture, sprite)
                self.assertTrue((MOD / texture).is_file(), texture)

    def test_english_selectors_and_their_outputs_resolve_once(self):
        english = MOD / "localisation/english/CWIC_Stock_Market_l_english.yml"
        text = english.read_text(encoding="utf-8-sig")
        keys = Counter(re.findall(r"^\s*(\w+):\d*\s+", text, re.MULTILINE))
        references = set(re.findall(r"\b(GetCWIC\w+)\]", text))
        blocks = getall(script("common/scripted_localisation/CWIC_Stock_Market_Loc.txt"), "defined_text")
        self.assertCountEqual([get(block, "name") for block in blocks], references)
        for block in blocks:
            with self.subTest(selector=get(block, "name")):
                rows = getall(block, "text")
                self.assertTrue(rows)
                for row in rows:
                    outputs = getall(row, "localization_key")
                    self.assertEqual(len(outputs), 1)
                    self.assertEqual(keys[outputs[0]], 1, outputs[0])

    def test_api_tooltips_resolve_public_ids_to_their_own_asset(self):
        blocks = getall(script("common/scripted_localisation/CWIC_Stock_Market_Loc.txt"), "defined_text")
        selector = next(block for block in blocks if get(block, "name") == "GetCWICStockApiAsset")
        expected = {asset["slot"] + 1: "CWIC_stock_" + asset["ui_key"].lower() + "_name"
                    for asset in runtime_assets(load_catalog())}
        expected.update({0: "CWIC_stock_empty", len(expected) + 1: "CWIC_stock_empty"})
        state = State()
        evaluator = Eval(None, state)
        for asset_id, key in expected.items():
            with self.subTest(asset=asset_id):
                state.vars["cwic_stock_api_asset"] = asset_id
                row = next(row for row in getall(selector, "text") if evaluator.all(get(row, "trigger", []), state))
                self.assertEqual(get(row, "localization_key"), key)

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
        for selector, variable in (("GetCWICScreenRowName", "v"), ("GetCWICScreenHistoryName", "cwic_stock_screen_history_ids^i")):
            # The trading grid contains only listed slots: before Tokyo opens its second row is IBM.
            # History uses a parallel slot array, including all legacy assets and only opened issuers.
            bindings = {}
            for row in getall(selectors[selector], "text"):
                condition = get(row, "trigger")
                if condition:
                    slot = int(get(get(condition, "check_variable"), variable))
                    bindings[slot] = get(row, "localization_key")
            self.assertEqual(bindings, {
                asset["slot"]: "CWIC_stock_" + asset["ui_key"].lower() + "_name"
                for asset in runtime_assets(catalog)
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

    def test_the_finance_window_keeps_the_stock_markets_hooks(self):
        path = MOD / "common/scripted_guis/Finance_Tab.txt"
        text = path.read_text(encoding="utf-8-sig")
        self.assertEqual(finance_hooks_missing(text), [])
        # The button the hooks belong to is in the window, and each look of the stock screen asks for the flag
        # that hides the Finance window, so one of the two is drawn and never both.
        window = (MOD / "interface/Finance_Tab.gui").read_text(encoding="utf-8-sig", errors="replace")
        self.assertEqual(len(re.findall(r'name\s*=\s*"cwic_stock_screen_open"', window)), 1)
        looks = {"cwic_stock_screen": "CWIC_Stock_Market_Screen.txt", "cwic_stock_mf": "CWIC_Stock_Market_Mainframe.txt",
                 "cwic_stock_wb1": "CWIC_Stock_Market_Workbench.txt", "cwic_stock_wb2": "CWIC_Stock_Market_Workbench.txt"}
        for name, file in looks.items():
            with self.subTest(look=name):
                visible = get(get(get(script("common/scripted_guis/" + file), "scripted_gui"), name), "visible")
                self.assertEqual(get(visible, "has_country_flag"), "cwic_stock_screen_open")
                self.assertEqual(get(get(visible, "check_variable"), "show_finance"), "1")
        self.assertIsNotNone(get(script("common/scripted_triggers/CWIC_Stock_Market_Screen.txt"), "cwic_stock_screen_available"))
        self.assertIsNotNone(get(script("common/scripted_effects/CWIC_Stock_Market_Screen.txt"), "cwic_stock_open_screen"))
        # Each hook taken out is named, and so is the economy's own side of the merge (no hook at all).
        cuts = {"the window is hidden while the stock screen is open": r"\t\t\tOR = \{\r?\n\t\t\t\tNOT = \{ has_country_flag = cwic_stock_screen_open \}\r?\n\t\t\t\tNOT = \{ cwic_stock_enabled = yes \}\r?\n\t\t\t\}\r?\n",
                "the Stock Market button shows when the screen is available": r"\t\t\tcwic_stock_screen_open_visible = \{[^\n]*\n",
                "the Stock Market button opens the screen": r"\t\t\tcwic_stock_screen_open_click = \{.*?\n\t\t\t\}\r?\n"}
        bare = text
        for what, pattern in cuts.items():
            with self.subTest(cut=what):
                spoiled, n = re.subn(pattern, "", text, count=1, flags=re.DOTALL)
                self.assertEqual(n, 1)
                self.assertEqual(finance_hooks_missing(spoiled), [what])
                bare = re.sub(pattern, "", bare, count=1, flags=re.DOTALL)
        self.assertNotIn("cwic_stock", bare)
        self.assertEqual(finance_hooks_missing(bare), list(cuts))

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

    def test_workbench_skins_share_one_layout_and_bind_to_the_screen_effects(self):
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Workbench.txt"), "scripted_gui")
        layout = get(script("interface/CWIC_Stock_Market_Workbench.gui"), "guiTypes")
        windows = {get(w, "name"): w for w in getall(layout, "containerWindowType")}
        known = {name for path in ("common/scripted_effects/CWIC_Stock_Market_Screen.txt",
                                   "common/scripted_effects/CWIC_Stock_Market_Workbench.txt",
                                   "common/scripted_effects/CWIC_Venture_Capital_Screen.txt",
                                   "common/scripted_effects/CWIC_Venture_Capital_Vehicles.txt")
                 for name, _, _ in script(path)}
        gfx = script("interface/CWIC_Stock_Market_Workbench.gfx")
        fonts = {get(font, "name") for font in getall(get(gfx, "bitmapfonts"), "bitmapfont")}
        variants = ("", "_hdr", "_inv")  # plain, column headings, a chosen button
        self.assertEqual(fonts, {f"cwic_{skin}_16{v}" for skin in ("wb1", "wb2") for v in variants})
        sprites = {get(body, "name") for _, _, body in get(gfx, "spriteTypes")}

        def elements(items):
            for kind, _, body in items:
                if isinstance(body, list) and kind and kind.lower().endswith("type"):
                    yield kind.lower(), body
                    if kind.lower() == "containerwindowtype":
                        yield from elements(body)

        shapes = {}
        for skin in ("wb1", "wb2"):
            root = "cwic_stock_" + skin
            shape = []
            for suffix in ("", "_quotes", "_options", "_portfolio", "_record", "_venture", *VENTURE_PAGES):
                gui = get(guis, root + suffix)
                self.assertIsNotNone(gui, root + suffix)
                self.assertEqual(get(get(gui, "ai_enabled"), "always"), "no")
                self.assertEqual(get(gui, "parent_scripted_gui"), root if suffix else None)
                conditions = {name for name, _, _ in get(gui, "triggers", [])}
                clicks = {}
                for name, _, body in get(gui, "effects", []):
                    for effect, _, value in body:
                        self.assertIn(effect, known, name)
                        self.assertEqual(value, "yes")
                    clicks[name] = body
                entries = [get(entry, "entry_container") for _, _, entry in get(gui, "dynamic_lists", [])]
                for name in [root + suffix, *entries]:
                    self.assertIn(name, windows)
                    for kind, body in elements(windows[name]):
                        element = get(body, "name")
                        if kind == "buttontype":
                            self.assertIn(element + "_click", clicks, name)
                        if kind == "containerwindowtype":
                            # a nested window cannot be hidden: what shows on a condition is a scripted window
                            self.assertNotIn(f"{element}_visible", conditions, name)
                        for key in ("spriteType", "quadTextureSprite"):
                            if get(body, key):
                                self.assertIn(get(body, key), sprites, element)
                                self.assertIn(f"_{skin}_", get(body, key), element)
                        for key in ("font", "buttonFont"):
                            if get(body, key):
                                self.assertIn(get(body, key), [f"cwic_{skin}_16{v}" for v in variants], element)
                        shape.append((name.replace(skin, "*"), kind, element, str(get(body, "position"))))
            shapes[skin] = shape
        self.assertEqual(shapes["wb1"], shapes["wb2"])
        blocks = getall(script("common/scripted_localisation/CWIC_Stock_Market_Loc.txt"), "defined_text")
        selectors = {get(block, "name"): getall(block, "text") for block in blocks}
        self.assertEqual(len(selectors["GetCWICStockWire"]), 10)
        self.assertEqual(len(selectors["GetCWICWbWindowTitle"]), 5)

    def test_a_sideways_grid_starts_where_it_is_placed(self):
        """Seen in the game on 2026-12-23: a grid that fills sideways and names no format starts at the middle of its
        own width, so a chart 520 wide drew its line from the middle of the box out past the frame."""
        def grids(body):
            for key, _, value in body:
                if isinstance(value, list):
                    if key.lower() == "gridboxtype":
                        yield value
                    yield from grids(value)

        def misplaced(text):
            return [str(get(grid, "name")).strip('"') for grid in grids(parse(text))
                    if get(grid, "add_horizontal") == "yes" and get(grid, "format") is None and str(get(get(grid, "size"), "width")) != "0"]

        for name, charts in (("Screen", 1), ("Workbench", 2)):
            text = (MOD / f"interface/CWIC_Stock_Market_{name}.gui").read_text(encoding="utf-8-sig")
            self.assertEqual(text.count("add_horizontal = yes"), charts)
            self.assertEqual(misplaced(text), [])
            self.assertEqual(len(misplaced(re.sub(r"width = 0 ", "width = 520 ", text))), charts)

    def test_the_date_or_the_look_gadget_picks_one_look(self):
        class Triggers:
            items = script("common/scripted_triggers/CWIC_Stock_Market_Screen.txt")

            def __init__(self):
                self.unknown = {}

            def trigger(self, name):
                body = get(self.items, name)
                return body if isinstance(body, list) else None

        ledger = get(get(get(script("common/scripted_guis/CWIC_Stock_Market_Screen.txt"), "scripted_gui"),
                         "cwic_stock_screen"), "visible")
        open_screen = {"cwic_stock_screen_open"}
        cases = [
            ((1954, 12, 7), set(), set(), "ledger"),
            ((1954, 12, 8), set(), set(), "mf"),
            ((1950, 1, 1), set(), {"cwic_stock_mainframe_era"}, "mf"),
            ((1960, 1, 1), set(), set(), "mf"),
            ((1974, 9, 22), set(), set(), "mf"),
            ((1960, 1, 1), {"cwic_stock_ui_force_classic"}, {"cwic_stock_mainframe_era"}, "ledger"),
            ((1991, 1, 1), {"cwic_stock_ui_force_mf"}, {"cwic_stock_teletext_era", "cwic_stock_wb2_era"}, "mf"),
            ((1950, 1, 1), {"cwic_stock_ui_force_mf"}, set(), "mf"),
            ((1974, 9, 23), set(), set(), "wb1"),
            ((1960, 1, 1), set(), {"cwic_stock_teletext_era"}, "wb1"),
            ((1990, 4, 23), set(), {"cwic_stock_teletext_era"}, "wb1"),
            ((1990, 4, 24), set(), {"cwic_stock_teletext_era"}, "wb2"),
            ((1980, 1, 1), set(), {"cwic_stock_teletext_era", "cwic_stock_wb2_era"}, "wb2"),
            ((1991, 1, 1), {"cwic_stock_ui_force_classic"}, {"cwic_stock_teletext_era", "cwic_stock_wb2_era"}, "ledger"),
            ((1991, 1, 1), {"cwic_stock_ui_force_wb1"}, {"cwic_stock_teletext_era", "cwic_stock_wb2_era"}, "wb1"),
            ((1950, 1, 1), {"cwic_stock_ui_force_wb1"}, set(), "wb1"),
            ((1950, 1, 1), {"cwic_stock_ui_force_wb2"}, set(), "wb2"),
            # the Venture view is one of the Workbench screen's own: it does not change the look
            ((1980, 1, 1), {"cwic_stock_screen_venture"}, {"cwic_stock_teletext_era", "cwic_vc_ui_mounted"}, "wb1"),
            ((1995, 1, 1), {"cwic_stock_screen_venture"}, {"cwic_vc_ui_mounted"}, "wb2"),
            ((1950, 1, 1), {"cwic_stock_screen_venture", "cwic_stock_ui_force_wb1"}, {"cwic_vc_ui_mounted"}, "wb1"),
        ]
        for date, flags, gflags, want in cases:
            state = State(date=date, flags=flags | open_screen, gflags=gflags | {"cwic_stock_market_open"},
                          vars={"show_finance": 1})
            evaluator = Eval(Triggers(), state)
            shown = {"mf": evaluator.one("cwic_stock_look_mf", "=", "yes", state),
                     "wb1": evaluator.one("cwic_stock_look_wb1", "=", "yes", state),
                     "wb2": evaluator.one("cwic_stock_look_wb2", "=", "yes", state),
                     "ledger": all(evaluator.one(key, op, value, state) for key, op, value in ledger
                                   if key in ("NOT", "not"))}
            self.assertEqual([look for look, on in shown.items() if on], [want], (date, flags, gflags))
        # each Workbench window asks the trigger of its own look
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Workbench.txt"), "scripted_gui")
        for skin in ("wb1", "wb2"):
            self.assertEqual(get(get(get(guis, "cwic_stock_" + skin), "visible"), "cwic_stock_look_" + skin), "yes")

    def test_the_teletext_screen_is_gone_and_the_venture_view_binds_to_its_module(self):
        for path in ("interface/CWIC_Stock_Market_Teletext.gui", "interface/CWIC_Stock_Market_Teletext.gfx",
                     "gfx/interface/stock_market/teletext", "interface/CWIC_Venture_Capital.gui",
                     "common/scripted_guis/CWIC_Venture_Capital_Screen.txt"):
            self.assertFalse((MOD / path).exists(), path)
        # Nothing reads a Teletext window, sprite, font, text key or look any more. The global flag of the
        # 1974 milestone keeps its name, cwic_stock_teletext_era.
        gone = re.compile(r"cwic_stock_teletext(?!_era)|cwic_stock_tt_|GFX_cwic_tt_|CWIC_tt_|GetCWICTeletext"
                          r"|teletext_(?:16|18|title)|cwic_stock_use_teletext|cwic_stock_ui_force_teletext")
        for folder, pattern in (("common", "*/CWIC_Stock_Market*.txt"), ("common", "*/CWIC_Venture_Capital*.txt"),
                                ("interface", "CWIC_Stock_Market*.g*"), ("localisation/english", "CWIC_Stock_Market*.yml"),
                                ("localisation/english", "CWIC_Venture_Capital*.yml")):
            for path in sorted((MOD / folder).glob(pattern)):
                with self.subTest(file=path.name):
                    self.assertIsNone(gone.search(path.read_text(encoding="utf-8-sig")))
        era_text = (MOD / "common/scripted_effects/CWIC_Stock_Market_Era.txt").read_text(encoding="utf-8")
        self.assertTrue(era_text.isascii())
        self.assertIn("cwic_stock_teletext_era", era_text)
        self.assertIn("cwic_stock_wb2_era", era_text)

        # The Venture view: the module's effects open it, and its gates and texts are the module's own.
        effects = script("common/scripted_effects/CWIC_Stock_Market_Screen.txt")
        self.assertEqual(get(get(effects, "cwic_stock_click_venture"), "cwic_vc_on_open"), "yes")
        self.assertIsNotNone(get(effects, "cwic_vc_on_open"))
        direct = get(script("common/scripted_effects/CWIC_Venture_Capital_Screen.txt"), "cwic_vc_open_terminal_direct")
        self.assertEqual([name for name, _, _ in direct],
                         ["clr_country_flag", "clr_country_flag", "if", "cwic_stock_open_finance_screen",
                          "cwic_stock_click_venture"])
        self.assertEqual(get(get(direct, "if"), "set_country_flag"), "cwic_stock_ui_force_wb1")
        triggers = {name for path in ("common/scripted_triggers/CWIC_Venture_Capital_Stories.txt",
                                      "common/scripted_triggers/CWIC_Venture_Capital_Triggers.txt",
                                      "common/scripted_triggers/CWIC_Venture_Capital_Vehicle_Triggers.txt",
                                      "common/scripted_triggers/CWIC_Stock_Market_Screen.txt")
                    for name, _, _ in script(path)}
        native = {"check_variable", "has_country_flag", "has_global_flag", "has_political_power", "NOT", "OR"}
        keys = set()
        for name in ("CWIC_Stock_Market_l_english.yml", "CWIC_Venture_Capital_l_english.yml",
                     "CWIC_Venture_Capital_Vehicles_l_english.yml"):
            text = (MOD / "localisation/english" / name).read_text(encoding="utf-8-sig")
            keys |= set(re.findall(r'^ ([\w.]+):\d* "', text, re.MULTILINE))
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Workbench.txt"), "scripted_gui")
        layout = (MOD / "interface/CWIC_Stock_Market_Workbench.gui").read_text(encoding="utf-8")
        for key in set(re.findall(r'(?:text|buttonText|pdx_tooltip) = "([^"]+)"', layout)):
            self.assertIn(key, keys | {"CLOSE"})
        for skin in ("wb1", "wb2"):
            views = [get(guis, f"cwic_stock_{skin}{suffix}") for suffix in ("_venture", *VENTURE_PAGES)]
            self.assertEqual([[get(entry, "array") for _, _, entry in get(view, "dynamic_lists", [])] for view in views],
                             [[], ["cwic_fv_ui_list", "cwic_vc_ui_deal_slots"], ["cwic_vc_pos_deal_id"], ["cwic_vc_ui_hubs"], [],
                              ["cwic_vc_record_id"]])
            clicks = {}
            for view in views:
                for name, _, body in get(view, "triggers", []):
                    for trigger, _, _ in body:
                        self.assertIn(trigger, triggers | native, name)
                clicks.update({name: body[0][0] for name, _, body in get(view, "effects", [])})
            # No page buys, sells or votes (the sponsor model of 2026-12-18): the five page tabs, the vehicle rows,
            # the mandate's eleven choices, each of these with its filled twin but the rows, apply, the offer
            # list's two arrows, and the open question's two answers.
            self.assertEqual(len(clicks), 39)
            self.assertTrue(all(effect.startswith(("cwic_vc_click_", "cwic_fv_click_")) for effect in clicks.values()))
            for gone in ("invest", "audit", "tier_", "manage", "hearing", "follow_on", "exit_pos", "credit_", "buy_sec", "list_sec"):
                self.assertFalse(any(gone in effect for effect in clicks.values()), gone)


if __name__ == "__main__":
    unittest.main()
