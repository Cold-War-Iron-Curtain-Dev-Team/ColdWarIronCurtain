"""The mainframe look: its readout arithmetic in the game's own numbers, its lamps, and its bindings."""

import re
import sys
import unittest
from pathlib import Path

import build_mainframe as mf
import fixedpoint as fp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gui_preview"))
from guirender import Eval, State, get, getall, parse

MOD = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
OPS = {"set": None, "multiply": fp.multiply, "divide": fp.divide, "subtract_from": fp.subtract, "add_to": fp.add}


def script(path):
    return parse((MOD / path).read_text(encoding="utf-8-sig"))


def run_readout(quote, slot):
    """Interpret the generated cwic_stock_mf_readout line by line with fixedpoint.py's operations."""
    source = mf.render_effects()
    body = source.split("cwic_stock_mf_readout = {", 1)[1].split("\n}\n", 1)[0]
    values = {"global.cwic_stock_quote^cwic_stock_screen_slot": fp.raw(quote), "cwic_stock_screen_slot": fp.raw(slot)}
    skip = False

    def read(token):
        return values[token] if token in values else fp.raw(token)

    for line in body.splitlines():
        line = line.strip()
        if skip:
            skip = line != "}"
            continue
        m = re.match(r"limit = \{ check_variable = \{ (\S+) ([<>]) (\S+) \} \}", line)
        if m:
            left, op, right = read(m[1]), m[2], read(m[3])
            skip = not (left < right if op == "<" else left > right)
            continue
        m = re.match(r"(set|multiply|divide|subtract_from|add_to)_(?:temp_)?variable = \{ (\S+) = (\S+) \}", line)
        if m:
            kind, name, operand = m[1], m[2], read(m[3])
            values[name] = operand if kind == "set" else OPS[kind](values[name], operand)
            continue
        m = re.match(r"modulo_variable = \{ (\S+) = (\S+) \}", line)
        if m:
            values[m[1]] = fp.modulo_variable(values[m[1]], fp.raw(m[2]))
            continue
        m = re.match(r"round_temp_variable = (\S+)", line)
        if m:
            values[m[1]] = fp.round_whole(values[m[1]])
            continue
        if line in ("", "if = {", "}"):
            continue
        raise AssertionError("not understood: " + line)
    frames = lambda prefix, n: [values[f"{prefix}{k}"] // fp.SCALE - 1 for k in range(n)]  # noqa: E731
    return frames("cwic_stock_mf_d", 10), frames("cwic_stock_mf_a", 4), values["cwic_stock_mf_sign"] // fp.SCALE


class MainframeTest(unittest.TestCase):
    def test_the_readout_shows_the_close_digit_by_digit(self):
        for quote, want in (("0", 0), ("747.971", 747971), ("2275.575", 2275575), ("0.001", 1),
                            ("91.295", 91295), ("899999.999", 899999999), ("999999.999", 899999999), ("1500000", 899999999)):
            digits, _, sign = run_readout(quote, "0")
            self.assertEqual(sum(d * 10 ** k for k, d in enumerate(digits)), want, quote)
            self.assertTrue(all(0 <= d <= 9 for d in digits), quote)
            self.assertEqual(sign, 1)
        digits, _, sign = run_readout("-5.25", "0")
        self.assertEqual((sign, digits[:4]), (2, [0, 5, 2, 5]))

    def test_the_address_lamps_show_the_slot(self):
        for slot in (0, 7, 12, 30):
            _, address, _ = run_readout("1", str(slot))
            self.assertEqual(sum(d * 10 ** k for k, d in enumerate(address)), slot)

    def test_a_digit_lights_one_bi_and_one_quinary_lamp(self):
        bi = len(mf.CONSOLE["bi"])
        patterns = set()
        for digit in range(10):
            lit = mf.digit_lamps(digit)
            self.assertEqual(len([k for k in lit if k < bi]), 1)
            self.assertEqual(len([k for k in lit if k >= bi]), 1)
            patterns.add(frozenset(lit))
        self.assertEqual(len(patterns), 10)
        self.assertEqual(mf.DIGIT_STRIP.w, 10 * mf.DIGIT_FRAME[0])

    def test_every_element_binds_to_the_screen(self):
        gfx = script("interface/CWIC_Stock_Market_Mainframe.gfx")
        fonts = {get(f, "name") for f in getall(get(gfx, "bitmapfonts"), "bitmapfont")}
        self.assertEqual(fonts, {"cwic_mf_16", "cwic_mf_16_panel", "cwic_mf_16_ink"})
        sprites = {get(body, "name") for _, _, body in get(gfx, "spriteTypes")}
        layout = (MOD / "interface/CWIC_Stock_Market_Mainframe.gui").read_text(encoding="utf-8")
        for name in re.findall(r'(?:spriteType|quadTextureSprite) = "([^"]+)"', layout):
            self.assertIn(name, sprites)
        for name in re.findall(r'(?:font|buttonFont) = "([^"]+)"', layout):
            self.assertIn(name, fonts)
        known = {name for path in ("common/scripted_effects/CWIC_Stock_Market_Screen.txt",
                                   "common/scripted_effects/CWIC_Stock_Market_Mainframe.txt")
                 for name, _, _ in script(path)}
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Mainframe.txt"), "scripted_gui")
        buttons = set(re.findall(r'buttonType = \{\s*name = "([^"]+)"', layout))
        clicks = set()
        shift_clicks = set()
        for name, _, gui in guis:
            for click, _, body in get(gui, "effects", []):
                if click.endswith("_shift_click"):
                    shift_clicks.add(click[:-len("_shift_click")])
                else:
                    self.assertTrue(click.endswith("_click"), click)
                    clicks.add(click[:-len("_click")])
                for effect, _, value in body:
                    self.assertIn(effect, known, click)
                    self.assertEqual(value, "yes")
        self.assertEqual(buttons, clicks)
        self.assertEqual(shift_clicks, {"mf_feed_up", "mf_feed_down"})
        # no way into a view this look has not, the State's and the Venture view: of the ledger's texts it has the fund's only
        self.assertIsNone(re.search(r"click_(state|venture)|CWIC_st_(?!fund_)", layout + str(guis)))
        root = get(guis, "cwic_stock_mf")
        self.assertEqual(get(get(root, "visible"), "cwic_stock_look_mf"), "yes")
        root_triggers = {name for name, _, _ in get(root, "triggers", [])}
        self.assertIn("mf_earlier_click_enabled", root_triggers)
        self.assertIn("mf_later_click_enabled", root_triggers)

    def test_the_punch_light_is_lit_in_a_week_the_fund_dealt(self):
        guis = get(script("common/scripted_guis/CWIC_Stock_Market_Mainframe.txt"), "scripted_gui")
        lit = get(get(get(guis, "cwic_stock_mf"), "triggers"), "mf_op_punch_visible")
        for week, variables, want in ((220, {"cwic_st_fund_dealt_week": 220}, True), (221, {"cwic_st_fund_dealt_week": 220}, False),
                                      (0, {}, False)):          # a country without a fund in the market's first week
            state = State(vars=variables, gvars={"cwic_stock_week": week})
            self.assertEqual(Eval(None, state).all(lit, state), want, (week, variables))
        self.assertNotIn("pending", str(guis))

    def test_every_text_key_exists(self):
        keys = set()
        for name in ("CWIC_Stock_Market_l_english.yml", "CWIC_State_Market_l_english.yml"):
            text = (MOD / "localisation/english" / name).read_text(encoding="utf-8-sig")
            keys |= set(re.findall(r'^ ([\w.]+):\d* "', text, re.MULTILINE))
        layout = (MOD / "interface/CWIC_Stock_Market_Mainframe.gui").read_text(encoding="utf-8")
        for key in set(re.findall(r'(?:text|buttonText|pdx_tooltip) = "([^"]+)"', layout)):
            self.assertIn(key, keys | {"CLOSE"})

    def test_no_not_holds_several_conditions(self):
        """The game reads NOT = { a b } as "neither", the offline interpreter as "not both" (proved in game
        2026-12-16): every generated NOT of the screens and the ledger headers holds one condition."""
        def walk(items, where):
            for key, _, value in items:
                if isinstance(value, list):
                    if key in ("NOT", "not"):
                        self.assertEqual(len(value), 1, where)
                    walk(value, where)
        for path in ("common/scripted_guis/CWIC_Stock_Market_Mainframe.txt",
                     "common/scripted_guis/CWIC_Stock_Market_Workbench.txt", "common/scripted_guis/CWIC_Stock_Market_Screen.txt",
                     "common/scripted_guis/CWIC_Covert_Book.txt", "common/scripted_guis/CWIC_Covert_Book_Sov.txt",
                     "common/scripted_guis/CWIC_Covert_Book_Ddr.txt", "common/scripted_guis/CWIC_Covert_Book_Saf.txt",
                     "common/scripted_guis/CWIC_Sponsor.txt", "common/scripted_triggers/CWIC_Stock_Market_Screen.txt"):
            walk(script(path), path)


if __name__ == "__main__":
    unittest.main()
