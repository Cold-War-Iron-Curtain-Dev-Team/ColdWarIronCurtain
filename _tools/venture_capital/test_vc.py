"""Automated test suite for CWIC Venture Capital (1949-2004)."""

import json
import re
import statistics
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "Cold War Iron Curtain"
TOOLS = ROOT / "_tools"
sys.path.insert(0, str(TOOLS / "gui_preview"))
sys.path.insert(0, str(TOOLS / "venture_capital"))

from guirender import get, getall, parse  # noqa: E402
import vc_reference as vcr  # noqa: E402


def parse_script(rel_path: str):
    return parse((MOD / rel_path).read_text(encoding="utf-8-sig"))


def load_yml_keys(rel_path: str) -> set:
    keys = set()
    for line in (MOD / rel_path).read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r'^\s+([A-Za-z0-9_.-]+):\d*\s+"', line)
        if m:
            keys.add(m.group(1))
    return keys


class VentureCapitalTest(unittest.TestCase):
    def test_exchange_window_adjusts_only_ipos_and_never_overrides_closure(self):
        def step(roll, score, age=8, opened=True, project=False):
            return vcr.resolve_quarter_step(roll, 4, 3, 0, 0, 5, 65, 1.0, 3, age, 100, 100, False,
                                            signal=score, venue_open=opened, project=project)

        paths = [[step(r, s) for r in range(1000)] for s in (-2, 0, 2)]
        for kind in ("ma", "wo"):
            self.assertEqual(len({sum(row[0] == kind for row in path) for path in paths}), 1)
        self.assertEqual([sum(row[0] == "ipo" for row in path) for path in paths], [161, 230, 299])
        self.assertEqual([step(500, s, 24)[4] for s in (-5, 0, 5)], [136, 160, 184])
        self.assertEqual(step(0, 2, 24, False)[0], "ma")
        self.assertEqual(step(0, 2, 24, project=True)[0], "ma")
        self.assertNotIn("ipo", [step(r, 2, opened=False)[0] for r in range(1000)])

    SCRIPT_FILES = [
        "common/scripted_effects/CWIC_Venture_Capital_Syndicates.txt",
        "common/scripted_effects/CWIC_Venture_Capital_Stories.txt",
        "common/scripted_triggers/CWIC_Venture_Capital_Stories.txt",
        "common/scripted_localisation/CWIC_Venture_Capital_Stories.txt",
        "common/scripted_localisation/CWIC_Venture_Capital_Headlines.txt",
        "common/decisions/CWIC_Venture_Capital_Stories.txt",
        "events/CWIC_Venture_Capital_Stories.txt",
        "common/scripted_effects/CWIC_Venture_Capital_Catalog.txt",
        "common/scripted_effects/CWIC_Venture_Capital_Engine.txt",
        "common/scripted_effects/CWIC_Venture_Capital_Phase3.txt",
        "common/scripted_effects/CWIC_Venture_Capital_Screen.txt",
        "common/scripted_triggers/CWIC_Venture_Capital_Triggers.txt",
        "common/scripted_guis/CWIC_Stock_Market_Workbench.txt",
        "common/scripted_localisation/CWIC_Venture_Capital_Loc.txt",
        "common/on_actions/CWIC_Venture_Capital_on_actions.txt",
        "common/ideas/CWIC_Venture_Capital_Ideas.txt",
        "common/decisions/categories/CWIC_Venture_Capital_Categories.txt",
        "common/decisions/CWIC_Venture_Capital_Decisions.txt",
        "common/decisions/CWIC_Venture_Capital_Soviet_Decisions.txt",
        "events/CWIC_Venture_Capital_Events.txt",
        "interface/CWIC_Stock_Market_Workbench.gui",
    ]
    # The panel is the Venture view of the Workbench stock screen, once in each of its two looks. Both
    # files are written by _tools/stock_market/build_workbench.py.
    SKINS = ("wb1", "wb2")
    PAGES = ("deals", "port", "hubs", "board", "record")

    def test_compiler_has_no_drift(self):
        proc = subprocess.run(
            [sys.executable, str(TOOLS / "venture_capital" / "build_vc.py"), "--check"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_all_scripts_pure_ascii_and_valid_paradox_syntax(self):
        for rel in self.SCRIPT_FILES:
            with self.subTest(file=rel):
                raw = (MOD / rel).read_text(encoding="utf-8")
                self.assertTrue(raw.isascii(), f"Non-ASCII character in {rel}")
                parsed = parse(raw)
                self.assertTrue(len(parsed) > 0, f"Empty parse for {rel}")

    def test_no_scripted_text_is_itself_a_text_key(self):
        """The game reads the text a scripted localisation returns once more as a key. A hub code "USA"
        was shown as "America", the country's name (seen in the game, 2026-12-15)."""
        keys = set()
        for path in (MOD / "localisation" / "english").glob("*.yml"):
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            keys.update(re.findall(r'^\s+([A-Za-z0-9_.-]+):\d*\s+"', text, re.MULTILINE))
        scripted = (MOD / "common/scripted_localisation/CWIC_Venture_Capital_Loc.txt").read_text(encoding="utf-8-sig")
        returned = set(re.findall(r"localization_key\s*=\s*([A-Za-z0-9_.-]+)", scripted))
        own = (MOD / "localisation/english/CWIC_Venture_Capital_l_english.yml").read_text(encoding="utf-8-sig")
        values = dict(re.findall(r'^\s+([A-Za-z0-9_.-]+):\d*\s+"(.*)"\s*$', own, re.MULTILINE))
        clashes = sorted((key, values[key]) for key in returned if values.get(key) in keys)
        self.assertEqual(clashes, [])

    def test_localisation_files_have_utf8_bom(self):
        for rel in (
            "localisation/english/CWIC_Venture_Capital_l_english.yml",
            "localisation/english/CWIC_Venture_Capital_Events_l_english.yml",
        ):
            with self.subTest(file=rel):
                head = (MOD / rel).read_bytes()[:3]
                self.assertEqual(head, b"\xef\xbb\xbf", f"Missing UTF-8 BOM in {rel}")

    def test_array_appends_use_scalar_values_only(self):
        def walk(block):
            for name, _, value in block:
                if isinstance(value, list):
                    if name == "add_to_array":
                        self.assertTrue(all(isinstance(item, str) for _, _, item in value), value)
                    walk(value)

        for rel in (
            "common/scripted_effects/CWIC_Venture_Capital_Catalog.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Engine.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Phase3.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Screen.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Syndicates.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Stories.txt",
        ):
            with self.subTest(file=rel):
                walk(parse_script(rel))

    def test_no_nested_inline_math_blocks(self):
        NON_MATH = {"for_loop_effect", "for_each_loop", "set_country_flag", "set_global_flag"}

        def walk(block, inside_value=False):
            for name, _, value in block:
                if isinstance(value, list):
                    is_math = (name not in NON_MATH) and any(k == "value" for k, _, _ in value)
                    if is_math and inside_value:
                        self.fail(f"Nested inline math block under {name}")
                    walk(value, inside_value=inside_value or is_math)

        for rel in (
            "common/scripted_effects/CWIC_Venture_Capital_Catalog.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Engine.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Phase3.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Screen.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Syndicates.txt",
            "common/scripted_effects/CWIC_Venture_Capital_Stories.txt",
        ):
            with self.subTest(file=rel):
                walk(parse_script(rel))

    def venture_panels(self, sgui_root, skin):
        """The Venture view's scripted windows of one look: the strip of tabs, then its five pages.

        Each page is a scripted window of its own, because the game does not hide a window nested inside a
        scripted window (seen on 1.20.1: all five pages were drawn at once).
        """
        root = f"cwic_stock_{skin}"
        names = [root + "_venture", *(f"{root}_venture_{page}" for page in self.PAGES)]
        panels = [get(sgui_root, name) for name in names]
        for name, panel in zip(names, panels):
            self.assertIsNotNone(panel, name)
        return names, panels

    def test_scripted_gui_bindings_and_widgets(self):
        sgui_root = get(parse_script("common/scripted_guis/CWIC_Stock_Market_Workbench.txt"), "scripted_gui")
        screen_effects = (parse_script("common/scripted_effects/CWIC_Venture_Capital_Screen.txt")
                          + parse_script("common/scripted_effects/CWIC_Venture_Capital_Vehicles.txt"))
        gui_tree = get(parse_script("interface/CWIC_Stock_Market_Workbench.gui"), "guiTypes")
        windows = {get(w, "name"): w for w in getall(gui_tree, "containerWindowType")}
        yml_keys = (load_yml_keys("localisation/english/CWIC_Stock_Market_l_english.yml")
                    | load_yml_keys("localisation/english/CWIC_Venture_Capital_l_english.yml")
                    | load_yml_keys("localisation/english/CWIC_Venture_Capital_Vehicles_l_english.yml"))

        for skin in self.SKINS:
            root = f"cwic_stock_{skin}"
            names, panels = self.venture_panels(sgui_root, skin)
            all_rows = []
            gui_texts = set()
            widgets = set()

            def collect_gui(node):
                for kind, _, el in node:
                    if isinstance(el, list):
                        wname = get(el, "name")
                        if wname:
                            widgets.add(wname)
                        for attr in ("text", "buttonText", "pdx_tooltip"):
                            val = get(el, attr)
                            if val:
                                gui_texts.add(val)
                        collect_gui(el)

            for name, panel in zip(names, panels):
                self.assertEqual(get(get(panel, "ai_enabled"), "always"), "no")
                self.assertEqual(get(panel, "parent_scripted_gui"), root)
                # every one of them shows only in the Venture view; a page also names its own flag
                shown_on = getall(get(panel, "visible"), "has_country_flag")
                self.assertEqual(shown_on[0], "cwic_stock_screen_venture", name)
                page = name.rsplit("_", 1)[1]
                if page in ("port", "hubs", "board", "record"):
                    self.assertEqual(shown_on[1:], ["cwic_vc_sub_" + page], name)
                else:
                    self.assertEqual(shown_on[1:], [], name)

                for btn, _, body in get(panel, "effects", []):
                    with self.subTest(skin=skin, button=btn):
                        self.assertEqual(len(body), 1)
                        eff_name, _, arg = body[0]
                        self.assertEqual(arg, "yes")
                        self.assertIsNotNone(get(screen_effects, eff_name), f"Missing screen effect {eff_name}")

                # A click belongs to a widget of its own window or of that window's row templates
                rows = [get(entry, "entry_container") for _, _, entry in get(panel, "dynamic_lists", [])]
                all_rows += rows
                widgets.clear()
                for window in [name, *rows]:
                    self.assertIn(window, windows)
                    collect_gui(windows[window])
                for btn, _, _ in get(panel, "effects", []):
                    widget = btn.replace("_click", "")
                    self.assertIn(widget, widgets, f"Button widget {widget} missing in {name}")
            self.assertEqual(all_rows, [root + "_vc_fv_row", root + "_vc_deal_row", root + "_vc_pos_row", root + "_vc_hub_row",
                                        root + "_vc_archive_row"])

            for tk in gui_texts:
                self.assertIn(tk, yml_keys, f"Missing UI loc key {tk}")

    def test_events_decisions_and_ideas_have_localisation(self):
        ev_keys = load_yml_keys("localisation/english/CWIC_Venture_Capital_Events_l_english.yml")
        events = parse_script("events/CWIC_Venture_Capital_Events.txt")
        for kind, _, body in events:
            if kind in ("country_event", "news_event"):
                for fld in ("title", "desc"):
                    variants = getall(body, fld)
                    self.assertTrue(variants, f"Missing {fld} for {get(body, 'id')}")
                    for value in variants:
                        k = get(value, "text") if isinstance(value, list) else value
                        self.assertIn(k, ev_keys, f"Missing event loc key {k}")
                for opt in getall(body, "option"):
                    ok = get(opt, "name")
                    self.assertIn(ok, ev_keys, f"Missing option loc key {ok}")
                    tt = get(opt, "custom_effect_tooltip")
                    if tt:
                        self.assertIn(tt, ev_keys, f"Missing tooltip loc key {tt}")

        ideas = get(get(parse_script("common/ideas/CWIC_Venture_Capital_Ideas.txt"), "ideas"), "country")
        for name, _, _ in ideas:
            self.assertIn(name, ev_keys, f"Missing idea loc key {name}")
            self.assertIn(name + "_desc", ev_keys, f"Missing idea desc loc key {name}_desc")

        decs = get(parse_script("common/decisions/CWIC_Venture_Capital_Decisions.txt"), "CWIC_venture_capital_decisions")
        for name, _, _ in decs:
            self.assertIn(name, ev_keys, f"Missing decision loc key {name}")
            self.assertIn(name + "_desc", ev_keys, f"Missing decision desc loc key {name}_desc")

        sov_decs = get(parse_script("common/decisions/CWIC_Venture_Capital_Soviet_Decisions.txt"), "CWIC_venture_capital_soviet_decisions")
        self.assertIn("CWIC_venture_capital_soviet_decisions", ev_keys)
        self.assertIn("CWIC_venture_capital_soviet_decisions_desc", ev_keys)
        for name, _, body in sov_decs:
            self.assertIn(name, ev_keys, f"Missing Soviet decision loc key {name}")
            self.assertIn(name + "_desc", ev_keys, f"Missing Soviet decision desc loc key {name}_desc")
            eff = get(body, "complete_effect")
            tt = get(eff, "custom_effect_tooltip") if eff else None
            if tt:
                self.assertIn(tt, ev_keys, f"Missing Soviet decision tooltip {tt}")

    def test_covert_proprietary_never_ipos_and_crash_punishes_bubbles(self):
        # Covert proprietary (tag=2) must never IPO publicly even at stage 4
        for roll in range(0, 1000, 5):
            out, _, _, _, _ = vcr.resolve_quarter_step(
                roll, stage=4, quality=4, tag=2, bubble=0, era=2, climate=75,
                ipo_heat=1.5, hub_level=2, age_q=8, cost=100.0, mark=180.0, in_crash=False
            )
            self.assertNotEqual(out, "ipo")

        # Dot-com bubble trap (bubble=1) during crash has much higher write-off rate than healthy deal
        crash_bubble_wo = sum(
            1 for r in range(1000)
            if vcr.resolve_quarter_step(r, 2, 1, 0, 1, 7, 25, 0.5, 3, 4, 100.0, 100.0, True)[0] == "wo"
        )
        normal_good_wo = sum(
            1 for r in range(1000)
            if vcr.resolve_quarter_step(r, 2, 3, 0, 0, 5, 65, 1.0, 3, 4, 100.0, 100.0, False)[0] == "wo"
        )
        self.assertGreater(crash_bubble_wo, normal_good_wo * 3)

    def test_phase2_hubs_deals_audit_and_dilemmas(self):
        cfg = json.loads((TOOLS / "venture_capital" / "data" / "deals.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cfg["hubs"]), 15)
        self.assertEqual(len(cfg["historical_deals"]), 135)

        events = parse_script("events/CWIC_Venture_Capital_Events.txt")
        event_ids = {get(body, "id") for kind, _, body in events if kind in ("country_event", "news_event")}
        for eid in (
            "cwic_vc.18", "cwic_vc.19", "cwic_vc.20", "cwic_vc.21", "cwic_vc.22", "cwic_vc.23", "cwic_vc.24", "cwic_vc.25",
            "cwic_vc.30", "cwic_vc.31", "cwic_vc.32", "cwic_vc.33", "cwic_vc.34", "cwic_vc.35", "cwic_vc.36", "cwic_vc.37", "cwic_vc.38",
            "cwic_vc.60", "cwic_vc.61", "cwic_vc.62", "cwic_vc.63", "cwic_vc.64", "cwic_vc.65",
        ):
            self.assertIn(eid, event_ids, f"Missing Phase 2 event {eid}")

        sgui_root = get(parse_script("common/scripted_guis/CWIC_Stock_Market_Workbench.txt"), "scripted_gui")
        for skin in self.SKINS:
            _, panels = self.venture_panels(sgui_root, skin)
            effects = {k for panel in panels for k, _, _ in get(panel, "effects", [])}
            # the sponsor model of 2026-12-18: the player no longer audits, invests or votes; the vehicles' managers do
            for gone in ("vc_audit_click", "vc_invest_click", "vc_manage_click", "vc_hearing_click"):
                self.assertNotIn(gone, effects)

    def test_phase3_soviet_bureaus_linex_credit_and_secondary_ui(self):
        events = parse_script("events/CWIC_Venture_Capital_Events.txt")
        event_ids = {get(body, "id") for kind, _, body in events if kind in ("country_event", "news_event")}
        for n in range(75, 85):
            self.assertIn(f"cwic_vc.{n}", event_ids, f"Missing Phase 3 event cwic_vc.{n}")

        ideas = {name for name, _, _ in get(get(parse_script("common/ideas/CWIC_Venture_Capital_Ideas.txt"), "ideas"), "country")}
        for idea in (
            "cwic_vc_champ_cluster", "cwic_vc_champ_engine", "cwic_vc_champ_hegemon",
            "cwic_vc_linex_network", "cwic_vc_farewell_sabotage", "cwic_vc_credit_crunch",
        ):
            self.assertIn(idea, ideas, f"Missing Phase 3 idea {idea}")

        sov_decs = {name for name, _, _ in get(parse_script("common/decisions/CWIC_Venture_Capital_Soviet_Decisions.txt"), "CWIC_venture_capital_soviet_decisions")}
        for dec in (
            "CWIC_vc_bureau_zelenograd", "CWIC_vc_bureau_akademgorodok", "CWIC_vc_bureau_robotron",
            "CWIC_vc_bureau_tesla", "CWIC_vc_bureau_cas109",
            "CWIC_vc_linex_planar", "CWIC_vc_linex_ibm360", "CWIC_vc_linex_pdp",
            "CWIC_vc_linex_micro", "CWIC_vc_linex_cad", "CWIC_vc_linex_net",
            "CWIC_vc_joint_venture_decree",
        ):
            self.assertIn(dec, sov_decs, f"Missing Phase 3 decision {dec}")

        sgui_root = get(parse_script("common/scripted_guis/CWIC_Stock_Market_Workbench.txt"), "scripted_gui")
        for skin in self.SKINS:
            _, panels = self.venture_panels(sgui_root, skin)
            effects = {k for panel in panels for k, _, _ in get(panel, "effects", [])}
            # the credit facility and the secondary auctions left the screen with the sponsor model (2026-12-18)
            for btn in ("vc_list_sec_click", "vc_credit_draw_click", "vc_credit_repay_click", "vc_sec_buy_click"):
                self.assertNotIn(btn, effects, f"Phase 3 button {btn} still in {skin}")

    def test_cheque_scale_and_opened_early_deals(self):
        cfg = json.loads((TOOLS / "venture_capital" / "data" / "deals.json").read_text(encoding="utf-8"))
        by_id = {d["id"]: d for d in cfg["historical_deals"]}
        self.assertEqual(by_id[1]["usd_m"], 0.2)
        self.assertEqual(by_id[8]["usd_m"], 0.07)
        self.assertEqual(by_id[9]["usd_m"], 1.5)
        early = cfg["eras"][0]
        self.assertEqual(early["instrument"], "equity")
        self.assertLess(early["start"], cfg["eras"][1]["start"])
        for archetype in cfg["procedural_archetypes"]:
            if archetype.get("unlock", "1949-01-01") > "1949-01-01":
                continue
            if archetype["sector"] == 4:
                continue
            ticket = vcr.generated_ticket(archetype["base_usd_m"], early)
            self.assertGreaterEqual(ticket, early["ticket_min"])
            self.assertLess(ticket, 1.0, archetype["name"])
        for era in cfg["eras"]:
            for label in era["stages"]:
                self.assertLessEqual(len(label), 8)
        self.assertEqual(cfg["eras"][5]["tail"], 3)
        self.assertEqual(cfg["eras"][0]["tail"], 1)
        self.assertEqual(cfg["eras"][6]["tail"], 1)

    def test_the_players_own_fund_raises_harvests_and_scales(self):
        self.assertEqual(vcr.raise_player_fund(1978, 0, 0, 3), (0, 0))
        self.assertEqual(vcr.raise_player_fund(1979, 0, 0, 4), (1979, 0))
        self.assertEqual(vcr.raise_player_fund(1983, 1979, 0, 4), (1979, 0))
        self.assertEqual(vcr.raise_player_fund(1988, 1979, 0, 4), (1979, 0))
        self.assertEqual(vcr.raise_player_fund(1989, 1979, 0, 4), (1989, 0))
        self.assertEqual(vcr.raise_player_fund(1989, 1979, 1, 4), (1979, 1))
        self.assertEqual(vcr.raise_player_fund(1990, 1979, 1, 4), (1990, 0))
        self.assertTrue(vcr.player_investing(1983, 1979))
        self.assertFalse(vcr.player_investing(1984, 1979))
        self.assertTrue(vcr.player_investing(1970, 0))
        factor = vcr.vehicles.vintage_factors()[1999]
        self.assertEqual(vcr.player_exit_scale(1999), factor)
        self.assertEqual(vcr.player_exit_scale(1979), 0)
        self.assertEqual(vcr.player_exit_scale(0), 0)
        self.assertEqual(vcr.scale_player_exit(0, 1999), 0)
        self.assertAlmostEqual(vcr.scale_player_exit(1000, 1999), 1000 * factor / vcr.fp.SCALE)

        cfg = json.loads((TOOLS / "venture_capital" / "data" / "deals.json").read_text(encoding="utf-8"))
        eras = [(vcr.date_to_week(e["start"]), e) for e in cfg["eras"]]

        def era_id(week):
            return next(e for start, e in reversed(eras) if start <= week)["id"]

        def raise_years(start, count):
            fund_year = extra = 0
            seen = []
            for week, _, _ in vcr.schedule(cfg, start):
                fund_year, extra = vcr.raise_player_fund(vcr.quarter_year(week), fund_year, extra, era_id(week))
                if fund_year and (not seen or seen[-1] != fund_year):
                    seen.append(fund_year)
                if len(seen) == count:
                    break
            return seen

        self.assertEqual(raise_years("1949-05-23", 3), [1979, 1989, 1999])
        self.assertEqual(raise_years("1980-01-01", 1), [1980])

    def test_monte_carlo_1949_2004_balance(self):
        cfg = json.loads((TOOLS / "venture_capital" / "data" / "deals.json").read_text(encoding="utf-8"))
        results = [vcr.simulate_campaign(s, cfg) for s in range(1, 201)]
        mean_moic = statistics.mean(r["moic"] for r in results)
        mean_wo = statistics.mean(r["wo_rate"] for r in results)
        mean_ipo = statistics.mean(r["ipo_rate"] for r in results)
        mean_crash_wo = statistics.mean(r["crash_wo"] for r in results)
        # 1.378 on seeds 1..200. The old band [1.40, 3.00] was an unlimited book: it bought every quarter and did not scale an exit.
        self.assertAlmostEqual(mean_moic, 1.378, places=3)
        self.assertTrue(0.35 <= mean_wo <= 0.62, f"Write-off rate out of range: {mean_wo:.3f}")
        self.assertTrue(0.10 <= mean_ipo <= 0.25, f"IPO rate out of range: {mean_ipo:.3f}")
        self.assertGreater(mean_crash_wo, 3.0, f"Crash write-offs too low: {mean_crash_wo:.2f}")


if __name__ == "__main__":
    unittest.main()
