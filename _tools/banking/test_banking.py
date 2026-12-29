"""Offline verification suite for CWIC Banking System.

Executes the actual shipped HOI4 script files (CWIC_Banking_Engine.txt, CWIC_Banking_Tables.txt,
CWIC_Banking_API.txt, CWIC_Banking_Triggers.txt) in exact HOI4 fixed-point arithmetic and asserts
bit-for-bit parity against banking_reference.py, alongside generator, formatting, NOT-block,
localisation, and Finance GUI checks.
"""
import datetime as dt
import operator
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOD = ROOT / "Cold War Iron Curtain"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "_tools" / "stock_market"))
sys.path.insert(0, str(ROOT / "_tools" / "gui_preview"))

import banking_reference as br  # noqa: E402
import build_banking as bb  # noqa: E402
import fixedpoint as fp  # noqa: E402
from guirender import Eval, State, get, getall, parse  # noqa: E402

ONE = fp.SCALE
COMPARE = {"=": operator.eq, "<": operator.lt, ">": operator.gt}

ENGINE_PATH = MOD / "common" / "scripted_effects" / "CWIC_Banking_Engine.txt"
API_PATH = MOD / "common" / "scripted_effects" / "CWIC_Banking_API.txt"
TRIGGERS_PATH = MOD / "common" / "scripted_triggers" / "CWIC_Banking_Triggers.txt"
SCREEN_SGUI = MOD / "common" / "scripted_guis" / "CWIC_Banking_Screen.txt"
SCREEN_GUI = MOD / "interface" / "CWIC_Banking_Screen.gui"

LENDING = ENGINE_PATH.with_name("CWIC_Banking_Lending.txt")
PROJECTS = ENGINE_PATH.with_name("CWIC_Banking_Projects.txt")
PROJECT_TRIGGERS = TRIGGERS_PATH.with_name(PROJECTS.name)
BANKING_TXT_FILES = [
    LENDING.with_name("CWIC_Commercial_Buttons.txt"), LENDING.with_name("CWIC_Commercial_Records.txt"),
    LENDING.with_name("CWIC_Commercial_Credit.txt"),
    LENDING.with_name("CWIC_Commercial_Reform.txt"),
    LENDING.with_name("CWIC_Commercial_Industry.txt"),
    LENDING.with_name("CWIC_Commercial_Banks.txt"), TRIGGERS_PATH.with_name("CWIC_Commercial_Banks.txt"),
    LENDING, bb.OFFERS, bb.CATEGORY, bb.DECISIONS,
    PROJECTS,
    PROJECT_TRIGGERS,
    bb.ON_ACTIONS.with_name(PROJECTS.name),
    bb.MODIFIERS.with_name(PROJECTS.name),
    MOD / "events" / PROJECTS.name,
    ENGINE_PATH,
    API_PATH,
    TRIGGERS_PATH,
    SCREEN_SGUI,
    SCREEN_GUI,
    bb.TABLES,
    bb.MODIFIERS,
    bb.ON_ACTIONS,
    bb.SLOC,
]


def load_blocks(path):
    text = path.read_text(encoding="utf-8-sig")
    body = re.sub(r'#[^\n]*|"[^"]*"', "", text)
    assert body.count("{") == body.count("}"), f"Unbalanced braces in {path}"
    blocks = {}
    for key, _, value in parse(text):
        assert key not in blocks, f"Duplicate block {key} in {path}"
        blocks[key] = value
    return blocks


EFFECTS = {
    **load_blocks(ENGINE_PATH),
    **load_blocks(LENDING),
    **load_blocks(LENDING.with_name("CWIC_Commercial_Buttons.txt")),
    **load_blocks(LENDING.with_name("CWIC_Commercial_Records.txt")),
    **load_blocks(LENDING.with_name("CWIC_Commercial_Credit.txt")),
    **load_blocks(LENDING.with_name("CWIC_Commercial_Reform.txt")),
    **load_blocks(LENDING.with_name("CWIC_Commercial_Industry.txt")),
    **load_blocks(LENDING.with_name("CWIC_Commercial_Banks.txt")),
    **load_blocks(PROJECTS),
    **load_blocks(API_PATH),
    **load_blocks(bb.TABLES),
}
EFFECTS["cwic_credit_bilateral_loan_lender"] = load_blocks(ENGINE_PATH.with_name("IC_Financial_Scripted_Effects_for_Content.txt"))["cwic_credit_bilateral_loan_lender"]
FX = load_blocks(ENGINE_PATH.with_name("IC_FX_Effects.txt"))
for key in ("cwic_fx_classify_lender", "cwic_fx_loan_flow"):
    EFFECTS[key] = FX[key]
LOANS = load_blocks(ENGINE_PATH.with_name("IC_Loans_and_Interest_Rate_Effects.txt"))
EFFECTS["cwic_refresh_projected_balance"] = load_blocks(ENGINE_PATH.with_name("IncomeGenerator.txt"))["cwic_refresh_projected_balance"]
for key in ("cwic_choose_loan_source", "cwic_load_loan_offer", "cwic_price_standard_loan",
            "cwic_book_standard_loan", "loan_set_assigning_borrowable", "cwic_refresh_debt_summary",
            "cwic_quote_loan_draft", "cwic_confirm_loan_draft", "cwic_release_loan_capacity", "loan_payoff_change_to_liquidity", "cwic_restore_loan_liquidity_on_payoff", "cwic_apply_domestic_capacity", "cwic_refresh_domestic_rate", "domestic_bond_calc"):
    EFFECTS[key] = LOANS[key]
TRIGGERS = {**load_blocks(TRIGGERS_PATH.with_name("CWIC_Commercial_Banks.txt")), **load_blocks(bb.OFFERS), **load_blocks(TRIGGERS_PATH), **load_blocks(PROJECT_TRIGGERS)}
PACK = br.load()


class BankCountry:
    """Offline HOI4 script interpreter for the banking module in exact fixed-point arithmetic."""

    def __init__(self, tag="USA", gdp=500, office_parks=10, x_axis=15, y_axis=10,
                 inflation_mom=0.002, money=100, num_days=100, year=1949,
                 has_x=True, economy=True, at_war=False, in_default=False, civil_war=False):
        self.tag = tag
        self.saved = {
            "grossdomesticproduct": br.raw(gdp),
            "office_park_total": br.raw(office_parks),
            "CWIC_inflation_mom": br.raw(inflation_mom),
            "currentMoney": br.raw(money),
            "global.num_days": br.raw(num_days),
            "global.year": br.raw(year),
        }
        if has_x:
            self.saved["economic_x_axis"] = br.raw(x_axis)
            self.saved["economic_y_axis"] = br.raw(y_axis)
        self.temp = {}
        self.flags = {"CWIC_DEFAULTED"} if in_default else set()
        self.ai = False
        self.global_flags = set()
        self.modifiers = set()
        self.ideas = set()
        self.economy = economy
        self.at_war = at_war
        self.civil_war = civil_war
        self.logs = []

    def value(self, token):
        if isinstance(token, list):
            result = 0
            for key, _, value in token:
                result = {"value": lambda _, v: v, "add": fp.add, "subtract": fp.subtract,
                          "multiply": fp.multiply, "divide": fp.divide, "min": min, "max": max}[key](result, self.value(value))
            return result
        if re.fullmatch(r"-?\d+(\.\d+)?", token):
            return fp.raw(token, plain=True)
        if "^" in token:
            array, index = token.split("^")
            rows = self.saved.get(array, [])
            if index == "num":
                return len(rows)*ONE
            return rows[self.value(index)//ONE]
        if token in self.temp:
            return self.temp[token]
        return self.saved.get(token, 0)

    def _store(self, var, val, is_temp):
        if "^" in var:
            array, index = var.split("^")
            self.saved[array][self.value(index)//ONE] = val
        elif is_temp:
            self.temp[var] = val
        else:
            self.saved[var] = val

    def condition(self, key, _op, arg):
        if key.startswith("var:"):
            other = self.scopes[self.value(key[4:])]
            other.temp = self.temp
            other.previous = self
            return other.limit(arg)
        if key in ("is_owned_by", "is_controlled_by"):
            return getattr(self, "owner" if key=="is_owned_by" else "controller") is self.previous
        if key == "free_building_slots":
            return self.space > 0
        if key == "tag":
            return self.tag == arg
        if key == "date":
            assert _op == ">"
            return getattr(self, "today", dt.date(self.saved["global.year"] // ONE, 1, 1)) >= dt.date(*(int(n) for n in arg.split(".")))
        if key == "OR":
            return any(self.condition(*row) for row in arg)
        if key == "AND":
            return self.limit(arg)
        if key == "NOT":
            # HOI4 1.20.1 evaluates NOT = { a b } as NOR.
            return not any(self.condition(*row) for row in arg)
        if key == "check_variable":
            left, relation, right = arg[0]
            return COMPARE[relation](self.value(left), self.value(right))
        if key == "has_variable":
            return arg in self.saved
        if key == "has_country_flag":
            return arg in self.flags
        if key == "has_global_flag":
            return arg in self.global_flags
        if key == "has_dynamic_modifier":
            return get(arg, "modifier") in self.modifiers
        if key == "has_idea":
            return arg in self.ideas
        if key == "is_historical_focus_on":
            return arg == "yes"
        if key == "is_ai":
            return self.ai == (arg == "yes")
        if key == "has_war":
            return self.at_war == (arg == "yes")
        if key == "has_civil_war":
            return self.civil_war == (arg == "yes")
        if key == "cwic_economy_enabled":
            return self.economy == (arg == "yes")
        if key == "cwic_economy_disabled":
            return (not self.economy) == (arg == "yes")
        if key in TRIGGERS:
            return self.limit(TRIGGERS[key]) == (arg == "yes")
        raise AssertionError(f"Unsupported trigger: {key} = {arg}")

    def limit(self, block):
        return all(self.condition(*row) for row in block)

    def _elective_spend(self):
        """Exact twin of IC_Economic_Scripted_Effects.txt:cwic_try_elective_spend."""
        self.temp["cwic_elective_paid"] = 0
        cost = self.temp.get("cwic_elective_cost", 0)
        if not self.economy:
            self.temp["cwic_elective_paid"] = ONE
        elif cost > 0 and self.saved.get("currentMoney", 0) > cost:
            self.saved["currentMoney"] = fp.subtract(self.saved["currentMoney"], cost)
            self.temp["cwic_elective_paid"] = ONE
        self.temp["cwic_elective_cost"] = 0

    def execute(self, block):
        taken = False
        for key, _op, arg in block:
            if key == "if":
                taken = False
                if self.limit(get(arg, "limit", [])):
                    taken = True
                    self.execute([r for r in arg if r[0] != "limit"])
            elif key == "else_if":
                if not taken and self.limit(get(arg, "limit", [])):
                    taken = True
                    self.execute([r for r in arg if r[0] != "limit"])
            elif key == "else":
                if not taken:
                    taken = True
                    self.execute(arg)
            elif key.startswith("var:") or key in ("owner","controller"):
                other = self.scopes[self.value(key[4:])] if key.startswith("var:") else getattr(self,key)
                other.temp = self.temp
                other.previous = self
                other.execute(arg)
            elif key == "add_building_construction":
                self.space -= 1
                self.built.append(get(arg,"type"))
            elif key == "clear_array":
                self.saved[arg]=[]
            elif key == "cwic_update_display_millions":
                # National finance text only. The actual summary is evaluated above.
                continue
            elif key == "add_to_array":
                name, _, val = arg[0]
                self.saved.setdefault(name, []).append(self.value(val))
            elif key == "remove_from_array":
                self.saved[get(arg, "array")].pop(self.value(get(arg, "index"))//ONE)
            elif key in ("for_each_loop", "for_loop_effect"):
                if key == "for_each_loop":
                    count = len(self.saved.get(get(arg, "array"), []))
                    index = get(arg, "index")
                else:
                    count = self.value(get(arg, "end"))//ONE
                    index = get(arg, "value")
                row = get(arg, "value") if key == "for_each_loop" else None
                old_row = self.temp.get(row)
                old = self.temp.get(index)
                body = [r for r in arg if r[0] not in ("array","index","value","end")]
                for i in range(count):
                    self.temp[index] = i*ONE
                    if row is not None:
                        self.temp[row] = self.saved[get(arg,"array")][i]
                    self.execute(body)
                if row is not None:
                    if old_row is None:
                        self.temp.pop(row,None)
                    else:
                        self.temp[row]=old_row
                if old is not None:
                    self.temp[index] = old
                else:
                    self.temp.pop(index, None)
            elif key in ("set_variable", "set_temp_variable"):
                name, _, val = arg[0]
                self._store(name, self.value(val), key == "set_temp_variable")
            elif key in ("add_to_variable", "add_to_temp_variable"):
                name, _, val = arg[0]
                self._store(name, fp.add(self.value(name), self.value(val)), key == "add_to_temp_variable")
            elif key in ("subtract_from_variable", "subtract_from_temp_variable"):
                name, _, val = arg[0]
                self._store(name, fp.subtract(self.value(name), self.value(val)), key == "subtract_from_temp_variable")
            elif key in ("multiply_variable", "multiply_temp_variable"):
                name, _, val = arg[0]
                self._store(name, fp.multiply(self.value(name), self.value(val)), key == "multiply_temp_variable")
            elif key in ("divide_variable", "divide_temp_variable"):
                name, _, val = arg[0]
                self._store(name, fp.divide(self.value(name), self.value(val)), key == "divide_temp_variable")
            elif key in ("clamp_variable", "clamp_temp_variable"):
                name = get(arg, "var")
                val = self.value(name)
                low = get(arg, "min")
                high = get(arg, "max")
                if low is not None:
                    val = fp.at_least(val, self.value(low))
                if high is not None:
                    val = fp.at_most(val, self.value(high))
                self._store(name, val, key == "clamp_temp_variable")
            elif key in ("round_variable", "round_temp_variable"):
                self._store(arg, fp.round_whole(self.value(arg)), key == "round_temp_variable")
            elif key == "set_country_flag":
                self.flags.add(arg)
            elif key == "clr_country_flag":
                self.flags.discard(arg)
            elif key == "add_dynamic_modifier":
                self.modifiers.add(get(arg, "modifier"))
            elif key == "log":
                self.logs.append(arg)
            elif key == "cwic_change_money":
                # Positive path only. These are loan receipts, never deficit spending.
                amount = self.value("money_change_temp")
                assert self.economy and amount > 0
                self.saved["currentMoney"] = fp.add(self.value("currentMoney"), amount)
            elif key == "cwic_try_elective_spend":
                self._elective_spend()
            elif key in EFFECTS:
                self.execute(EFFECTS[key])
            else:
                raise AssertionError(f"Unsupported effect: {key} = {arg}")

    def run(self, effect_name):
        self.execute(EFFECTS[effect_name])


def check_parity(testcase, country, state, msg=""):
    expected = state.as_vars()
    for var, exp_val in expected.items():
        actual = country.saved.get(var, 0)
        testcase.assertEqual(actual, exp_val, f"{msg} mismatch on {var}: script={actual} twin={exp_val}")


class BankingBuildAndFormatTests(unittest.TestCase):
    def test_generated_files_match_data_pack(self):
        for path, content, bom in bb.render_all(PACK):
            with self.subTest(file=path.name):
                self.assertTrue(path.is_file(), f"Missing generated file {path}")
                self.assertEqual(path.read_bytes(), bb.encode_file(content, bom))

    def test_no_multi_condition_not_blocks_and_valid_literals(self):
        def walk_not(block, path):
            for key, _, val in block:
                if isinstance(val, list):
                    if key == "NOT":
                        self.assertEqual(len(val), 1, f"Multi-condition NOT in {path}: {val}")
                    walk_not(val, path)

        num_re = re.compile(r"(?<![A-Za-z0-9_])-?\d+\.\d+")
        for path in BANKING_TXT_FILES:
            with self.subTest(file=path.name):
                raw_bytes = path.read_bytes()
                self.assertNotIn(b"\r\r\n", raw_bytes)
                self.assertEqual(raw_bytes.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"), raw_bytes,
                                 f"Non-CRLF line endings in {path.name}")
                text = path.read_text(encoding="utf-8-sig")
                parsed = parse(text)
                walk_not(parsed, path.name)
                stripped = re.sub(r'#[^\n]*|"[^"]*"', "", text)
                for match in num_re.findall(stripped):
                    self.assertTrue(fp.decimals_ok(match), f"Literal exceeds 5 decimals in {path.name}: {match}")

    def test_english_yml_bom_unique_keys_and_scripted_loc_resolution(self):
        raw_bytes = bb.YML.read_bytes()
        self.assertTrue(raw_bytes.startswith(b"\xef\xbb\xbf"), "English localisation must have UTF-8 BOM")
        text = bb.YML.read_text(encoding="utf-8-sig")
        keys = Counter(re.findall(r"^\s*(\w+):\d*\s+", text, re.MULTILINE))
        dups = {k: v for k, v in keys.items() if v != 1}
        self.assertEqual(dups, {}, f"Duplicate localisation keys: {dups}")

        blocks = getall(parse(bb.SLOC.read_text(encoding="utf-8-sig")), "defined_text")
        selectors = {get(b, "name"): getall(b, "text") for b in blocks}
        loan_loc = {"GetCWICBankLoan" + role + field for role in ("A", "B", "Active")
                    for field in ("Title", "Brief", "Terms", "Return")}
        loan_loc.update("GetCWICBankLoan" + role + field for role in ("A", "B") for field in ("Cost", "Decision"))
        self.assertEqual(set(selectors), loan_loc | {
                                          "GetCWICBankLoanStatus", "GetCWICBankRegime", "GetCWICBankStressTier", "GetCWICBankStance",
                                          "GetCWICBankAuthority", "GetCWICBankPolicyTime", "GetCWICBankSupportTime",
                                          "GetCWICBankSector", "GetCWICBankIncomingSector", "GetCWICBankSize",
                                          "GetCWICBankOutcome", "GetCWICBankProject", "GetCWICBankIncoming", "GetCWICBankIssue"})

        for name, rows in selectors.items():
            for row in rows:
                loc_key = get(row, "localization_key")
                self.assertEqual(keys[loc_key], 1, f"{name} -> missing loc key {loc_key}")

        ev = Eval(None, State())
        for tag in ("JAP", "USA", "ENG", "FRA", "WGR", "SWI", "ETH"):
            row = next(r for r in selectors["GetCWICBankAuthority"] if ev.all(get(r, "trigger", []), State(tag=tag)))
            expected = "generic" if tag == "ETH" else tag
            self.assertEqual(get(row, "localization_key"), "CWIC_bank_authority_" + expected)
        for day, suffix in (((1957, 7, 31), "_early"), ((1957, 8, 1), "")):
            row = next(r for r in selectors["GetCWICBankAuthority"] if ev.all(get(r, "trigger", []), State(tag="WGR", date=day)))
            self.assertEqual(get(row, "localization_key"), "CWIC_bank_authority_WGR" + suffix)
        for code, expected in ((1, "CWIC_bank_regime_monobank"), (2, "CWIC_bank_regime_state_guided"),
                               (3, "CWIC_bank_regime_commercial_market"), (4, "CWIC_bank_regime_traditional_rentier"),
                               (0, "CWIC_bank_regime_unknown")):
            st = State(vars={"cwic_bank_regime": code})
            row = next(r for r in selectors["GetCWICBankRegime"] if ev.all(get(r, "trigger", []), st))
            self.assertEqual(get(row, "localization_key"), expected)

        for tier, expected in ((0, "CWIC_bank_stress_healthy"), (1, "CWIC_bank_stress_strained"),
                               (2, "CWIC_bank_stress_crunch"), (3, "CWIC_bank_stress_crisis")):
            st = State(vars={"cwic_bank_stress_tier": tier})
            row = next(r for r in selectors["GetCWICBankStressTier"] if ev.all(get(r, "trigger", []), st))
            self.assertEqual(get(row, "localization_key"), expected)

    def test_currency_labels_preserve_each_amount(self):
        # HOI4 removes the text between a pair of dollar signs as a key reference.
        for path in (bb.YML, bb.YML.with_name("CWIC_Commercial_l_english.yml")):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                literal = re.sub(r"\$\w+\$", "", line)
                self.assertLessEqual(literal.count("$"), 1, line)

    def test_finance_title_leaves_room_for_banking(self):
        gui = (MOD / "interface/Finance_Tab.gui").read_text(encoding="utf-8-sig")

        def widget(name):
            body = gui.split(f'name = "{name}"', 1)[1].split("\n\t\t}", 1)[0]
            return parse(body)

        title = widget("trade_title")
        button = widget("cwic_bank_screen_open")
        right = int(get(get(title, "position"), "x")) + int(get(title, "maxWidth"))
        self.assertLessEqual(right, int(get(get(button, "position"), "x")))

    def test_gui_and_finance_tab_bindings(self):
        sgui = get(parse(SCREEN_SGUI.read_text(encoding="utf-8-sig")), "scripted_gui")
        bank_gui = get(sgui, "cwic_banking_screen")
        self.assertIsNotNone(bank_gui)
        self.assertEqual(get(get(bank_gui, "ai_enabled"), "always"), "no")

        gui_ast = parse(SCREEN_GUI.read_text(encoding="utf-8-sig"))
        win = get(get(gui_ast, "guiTypes"), "containerWindowType")
        self.assertEqual(get(win, "name"), "cwic_banking_screen")
        gui_buttons = {get(b, "name") for b in getall(win, "buttonType")}

        names = [get(child, "name") for _, _, child in win if isinstance(child, list) and get(child, "name")]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual({key for key, _, _ in get(bank_gui, "effects")}, {name + "_click" for name in gui_buttons})
        for key, _, _ in get(bank_gui, "triggers"):
            self.assertIn(re.sub(r"(_visible|_click_enabled)$", "", key), names)
        state_view = get(sgui, "cwic_pf_site_window")
        self.assertEqual(get(state_view, "context_type"), "selected_state_context")
        self.assertEqual(get(state_view, "parent_window_token"), "selected_state_view")
        state_gui = getall(get(gui_ast, "guiTypes"), "containerWindowType")[1]
        self.assertEqual(get(state_gui, "name"), get(state_view, "window_name"))
        click = get(get(state_gui, "buttonType"), "name") + "_click"
        self.assertEqual(get(get(get(get(state_view, "effects"), click), "ROOT"), "cwic_pf_select_state"), "yes")
        keys = set(re.findall(r"^\s*(\w+):\d*\s+", bb.YML.read_text(encoding="utf-8-sig"), re.M))
        for key in re.findall(r'"(CWIC_bank_\w+)"', SCREEN_GUI.read_text(encoding="utf-8-sig")):
            self.assertIn(key, keys)

        for click_name, _, body in get(bank_gui, "effects"):
            self.assertTrue(click_name.endswith("_click"))
            self.assertIn(click_name[:-6], gui_buttons)
            self.assertEqual(len(body), 1)
            eff, _, val = body[0]
            self.assertEqual(val, "yes")
            self.assertIn(eff, EFFECTS)

        finance_gui = (MOD / "interface" / "Finance_Tab.gui").read_text(encoding="utf-8-sig")
        self.assertIn('name = "cwic_bank_screen_open"', finance_gui)
        finance_sgui = (MOD / "common" / "scripted_guis" / "Finance_Tab.txt").read_text(encoding="utf-8-sig")
        self.assertIn("cwic_bank_screen_open_visible", finance_sgui)
        self.assertEqual(finance_sgui.count("cwic_bank_screen_open_click"), 1)
        self.assertEqual(finance_sgui.count("cwic_stock_screen_open_click"), 1)
        self.assertIn("clr_country_flag = cwic_bank_screen_open", finance_sgui)
        # Banking and the Stock Market share one spot beside Finance.
        stock = (MOD / "common" / "scripted_effects" / "CWIC_Stock_Market_Screen.txt").read_text(encoding="utf-8-sig")
        stock_open = stock.split("cwic_stock_open_screen = {", 1)[1].split("\n}", 1)[0]
        self.assertIn("clr_country_flag = cwic_bank_screen_open", stock_open)


    def test_banking_closes_once_and_project_tick_is_separate(self):
        startup = bb.ON_ACTIONS.read_text(encoding="utf-8-sig")
        pulse = ENGINE_PATH.with_name("IC_scripted_effects.txt").read_text(encoding="utf-8-sig")
        close = get(parse(pulse), "ic_financial_monthly_pulse")
        order = [key for key, _, _ in get(close, "if")]
        self.assertNotIn("on_monthly", startup)
        self.assertEqual(order.count("cwic_bank_monthly_pulse"), 1)
        self.assertEqual(order.count("cwic_bl_close_month"), 1)
        self.assertLess(order.index("cwic_bank_monthly_pulse"), order.index("cwic_bl_close_month"))
        self.assertLess(order.index("cwic_bl_close_month"), order.index("cwic_bank_manage_policy"))
        self.assertLess(order.index("cwic_imf_tranche_payout"), order.index("cwic_bank_monthly_pulse"))
        self.assertLess(order.index("cwic_bank_monthly_pulse"), order.index("cwic_pf_ai_sponsor"))
        hooks = get(parse(bb.ON_ACTIONS.with_name(PROJECTS.name).read_text(encoding="utf-8-sig")), "on_actions")
        self.assertEqual(get(get(get(get(hooks, "on_daily"), "effect"), "if"), "cwic_pf_advance"), "yes")
        self.assertIsNotNone(get(hooks, "on_annexed"))


class BankingEngineParityTests(unittest.TestCase):
    def test_all_four_regimes_init_and_24_month_evolution(self):
        cases = [
            ("SOV", 1, 3, 4, True, 800, 12, 0.001, False, False),
            ("JAP", 2, 10, 8, True, 250, 15, 0.003, False, False),
            ("FRA", 2, 15, 4, True, 300, 14, 0.004, False, False),   # Dirigisme -> State-Guided
            ("USA", 3, 16, 15, True, 2000, 40, 0.002, False, False),
            ("SAU", 4, 24, 5, True, 60, 2, 0.005, False, False),
            ("NO_X", 4, 0, 0, False, 20, 0, 0.002, False, False),
        ]
        for tag, exp_regime, x, y, has_x, gdp, off, infl, war, dflt in cases:
            with self.subTest(tag=tag):
                c = BankCountry(tag=tag, gdp=gdp, office_parks=off, x_axis=x, y_axis=y,
                                inflation_mom=infl, has_x=has_x, at_war=war, in_default=dflt)
                st = br.BankState(money=br.raw(100))
                c.run("cwic_bank_seed_globals")
                c.run("cwic_bank_init_country")
                br.init_country(PACK, st, br.raw(gdp), br.raw(off), br.raw(x), br.raw(y), br.raw(infl), has_x=has_x)

                self.assertEqual(c.saved["cwic_bank_regime"], exp_regime * ONE)
                self.assertIn("cwic_bank_system_modifier", c.modifiers)
                check_parity(self, c, st, f"{tag} init")

                for m in range(24):
                    c.saved["global.year"] = (1949 + (m // 12)) * ONE
                    c.run("cwic_bank_monthly_pulse")
                    br.monthly_pulse(PACK, st, br.raw(gdp), br.raw(off), br.raw(x), br.raw(y),
                                     br.raw(infl), has_x=has_x, at_war=war, in_default=dflt)
                    check_parity(self, c, st, f"{tag} month {m + 1}")

    def test_domestic_policy_transmission_capacity_and_ai(self):
        for x, transmission in ((3, "0.25"), (9, "0.75"), (16, "1"), (20, "0.4")):
            c = BankCountry(x_axis=x)
            c.saved.update(Interest_Rate=6 * ONE, cwic_bank_base_pool=100 * ONE,
                           available_liquidity=100 * ONE)
            c.run("cwic_bank_init_country")
            self.assertEqual(c.value("cwic_domestic_apr"), 6 * ONE)
            self.assertEqual(c.value("outcrowding_limit"), 100 * ONE)
            c.run("cwic_bank_click_rate_up")
            self.assertEqual(c.value("cwic_domestic_apr"), 6 * ONE + br.raw(transmission) // 2)
            self.assertEqual(c.value("Interest_Rate"), 6 * ONE)
            c.saved["global.num_days"] += 90 * ONE
            c.run("cwic_bank_click_reserve_up")
            pool = c.value("outcrowding_limit")
            self.assertLess(pool, 100 * ONE)
            self.assertEqual(pool, c.value("available_liquidity"))
            c.saved["global.num_days"] += 90 * ONE
            c.run("cwic_bank_click_reserve_down")
            self.assertEqual(c.value("available_liquidity"), pool)
            self.assertEqual(c.value("outcrowding_limit"), 100 * ONE)
            c.ai = True
            c.saved["global.num_days"] += 90 * ONE
            c.saved["CWIC_inflation_mom"] = br.raw("0.01")
            rate = c.value("cwic_bank_policy_rate")
            c.run("cwic_bank_manage_policy")
            self.assertEqual(c.value("cwic_bank_policy_rate"), rate + ONE // 2)
            c.temp["cwic_bank_api_npl_delta"] = 30 * ONE
            c.run("cwic_bank_api_apply_shock")
            self.assertEqual(c.value("outcrowding_limit"), 55 * ONE)
            c.run("cwic_bank_manage_policy")
            self.assertLess(c.value("currentMoney"), 100 * ONE)
            c.global_flags.add("cwic_debug_skip_econ")
            before = dict(c.saved)
            for effect in ("cwic_bank_monthly_pulse", "cwic_bank_manage_policy", "cwic_bank_click_support"):
                c.run(effect)
            self.assertEqual(before, c.saved)

    def test_crisis_dynamics_policy_steps_and_recapitalization(self):
        c = BankCountry(tag="USA", gdp=1000, office_parks=20, x_axis=16, y_axis=14,
                        inflation_mom=0.015, money=50, num_days=200, at_war=True, in_default=True)
        st = br.BankState(money=br.raw(50))
        c.run("cwic_bank_seed_globals")
        c.run("cwic_bank_init_country")
        br.init_country(PACK, st, br.raw(1000), br.raw(20), br.raw(16), br.raw(14), br.raw(0.015))
        check_parity(self, c, st, "crisis init")

        # Policy rate step +0.5% succeeds and sets 90-day cooldown.
        c.run("cwic_bank_click_rate_up")
        self.assertTrue(br.step_policy_rate(PACK, st, br.raw(0.5), br.raw(200)))
        check_parity(self, c, st, "rate up")

        # Immediate second step blocked by cooldown.
        c.run("cwic_bank_click_reserve_up")
        self.assertFalse(br.step_reserve_ratio(PACK, st, br.raw(2.0), br.raw(200)))
        check_parity(self, c, st, "cooldown blocked")

        # Advance past cooldown and step reserve ratio.
        c.saved["global.num_days"] = br.raw(290)
        c.run("cwic_bank_click_reserve_up")
        self.assertTrue(br.step_reserve_ratio(PACK, st, br.raw(2.0), br.raw(290)))
        check_parity(self, c, st, "reserve up after cooldown")

        # Shock via Content API pushes into Systemic Crisis.
        c.temp["cwic_bank_api_npl_delta"] = br.raw(24.0)
        c.temp["cwic_bank_api_liq_delta"] = br.raw(-14.0)
        c.temp["cwic_bank_api_cap_delta"] = br.raw(-50.0)
        c.run("cwic_bank_api_apply_shock")
        self.assertEqual(c.temp["cwic_bank_api_ok"], ONE)
        br.apply_shock(PACK, st, br.raw(24.0), br.raw(-14.0), br.raw(-50.0))
        check_parity(self, c, st, "post-shock")
        self.assertEqual(c.saved["cwic_bank_stress_tier"], 3 * ONE)

        cap = c.value("cwic_bank_support_cost")
        for cash, cost in [(50 * ONE, 20 * ONE), (cap, cap)]:
            st.money = c.saved["currentMoney"] = cash
            c.temp["cwic_bank_api_amount_b"] = cost
            c.run("cwic_bank_api_recapitalize")
            self.assertEqual(c.temp["cwic_bank_api_ok"], 0)
            self.assertFalse(br.recapitalize(PACK, st, cost))
            check_parity(self, c, st, "over cap or exact funds refused")

        st.money = c.saved["currentMoney"] = 50 * ONE
        for accepted in (True, False):
            c.run("cwic_bank_click_support")
            self.assertEqual(c.temp["cwic_bk_recap_ok"], accepted * ONE)
            self.assertEqual(br.recapitalize(PACK, st, cap, br.raw(290)), accepted)
            check_parity(self, c, st, "funded support and replay")
        self.assertEqual(c.value("cwic_bank_support_day"), 380 * ONE)

        # Content API read returns exact live state without mutating anything.
        before = dict(c.saved)
        c.run("cwic_bank_api_read_status")
        self.assertEqual(c.temp["cwic_bank_api_ok"], ONE)
        self.assertEqual(c.temp["cwic_bank_api_car_pct"], c.saved["cwic_bank_car_pct"])
        self.assertEqual(c.temp["cwic_bank_api_stress_tier"], c.saved["cwic_bank_stress_tier"])
        self.assertEqual(c.saved, before)

    def test_taiga_jrd_host_appraisal_and_syndicate_quotes(self):
        host_cases = [
            (24, 5, True, False, False),
            (25, 5, True, False, False),
            (4, 4, True, False, False),
            (15, 10, True, False, False),
            (10, 10, True, False, False),
            (15, 10, True, True, False),
            (0, 0, False, False, True),
        ]
        for x, y, has_x, cw, dflt in host_cases:
            c = BankCountry(x_axis=x, y_axis=y, has_x=has_x, civil_war=cw, in_default=dflt)
            c.run("cwic_bank_assess_host")
            exp_score = br.assess_host(br.raw(x), br.raw(y), has_x=has_x, has_civil_war=cw, in_default=dflt)
            self.assertEqual(c.temp["cwic_bk_host_score"], exp_score)

            for partners in (0, 1, 2, 4, 6):
                c.temp["cwic_bank_api_budget_m"] = br.raw(350)
                c.temp["cwic_bank_api_base_term"] = br.raw(540)
                c.temp["cwic_bank_api_partners"] = br.raw(partners)
                c.temp["cwic_bank_api_host_score"] = exp_score
                c.run("cwic_bank_api_quote_syndicate")
                q = br.quote_syndicate(PACK, br.raw(350), br.raw(540), br.raw(partners), exp_score)
                self.assertEqual(c.temp["cwic_bank_api_public_b"], q["cwic_bk_syn_public_b"])
                self.assertEqual(c.temp["cwic_bank_api_public_pct"], q["cwic_bk_syn_public_pct"])
                self.assertEqual(c.temp["cwic_bank_api_days"], q["cwic_bk_syn_days"])
                self.assertEqual(c.temp["cwic_bank_api_chance"], q["cwic_bk_syn_chance"])
                self.assertEqual(c.temp["cwic_bank_api_spread_pct"], q["cwic_bk_syn_spread_pct"])

    def test_sequential_countries_have_zero_temp_leakage_and_disabled_mode_is_inert(self):
        # Dirty leftover temp variables from a previous country must not pollute the next country.
        c1 = BankCountry(tag="USA", gdp=2000, office_parks=30, x_axis=16, y_axis=14)
        c2 = BankCountry(tag="SOV", gdp=900, office_parks=10, x_axis=3, y_axis=3)
        st2 = br.BankState(money=br.raw(100))

        c1.run("cwic_bank_seed_globals")
        c1.run("cwic_bank_init_country")
        c1.run("cwic_bank_monthly_pulse")

        # Carry every temp variable from c1 into c2 before c2 initializes and pulses.
        c2.temp = dict(c1.temp)
        c2.saved.update({k: v for k, v in c1.saved.items() if k.startswith("global.")})
        c2.run("cwic_bank_init_country")
        c2.run("cwic_bank_monthly_pulse")

        br.init_country(PACK, st2, br.raw(900), br.raw(10), br.raw(3), br.raw(3), br.raw(0.002))
        br.monthly_pulse(PACK, st2, br.raw(900), br.raw(10), br.raw(3), br.raw(3), br.raw(0.002))
        check_parity(self, c2, st2, "dirty temp isolation")

        # Disabled economy mode must not pulse or debit treasury.
        off = BankCountry(tag="ENG", economy=False, money=100)
        off.run("cwic_bank_monthly_pulse")
        self.assertNotIn("cwic_bank_initialized", off.flags)
        self.assertEqual(off.saved["currentMoney"], br.raw(100))


if __name__ == "__main__":
    unittest.main()
