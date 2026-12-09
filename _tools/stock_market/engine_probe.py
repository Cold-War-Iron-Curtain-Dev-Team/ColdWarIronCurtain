"""Measure how the HOI4 engine really does script arithmetic.

The price engine has to give the same numbers in Python and in the game, so
nothing about rounding, range or loops is assumed: this file writes a fixture
mod whose on_startup logs the result of each case, and reads those lines back.

    py -3.9 _tools/stock_market/engine_probe.py emit <fixture folder>
    py -3.9 _tools/stock_market/engine_probe.py parse <game.log> <output.csv>

Every arithmetic case is run twice: as one inline expression ("i:" ids), where
the engine carries an accumulator, and as separate variable effects ("s:" ids),
where each step is stored. test_fixedpoint.py replays the same cases against
fixedpoint.py and compares them with the captured results in data/.
"""

import argparse
import csv
import re
from pathlib import Path


# (id, start value, operations). Operands are text so the literal the game
# parses is exactly the one written here.
ARITHMETIC = [
    # How a literal with more than three decimals is read.
    ("lit_0.0004", "0.0004", []),
    ("lit_0.0005", "0.0005", []),
    ("lit_0.0015", "0.0015", []),
    ("lit_0.0025", "0.0025", []),
    ("lit_neg_0.0005", "-0.0005", []),
    ("lit_neg_0.0015", "-0.0015", []),
    ("lit_1.2344", "1.2344", []),
    ("lit_1.2345", "1.2345", []),
    ("lit_1.2346", "1.2346", []),
    ("lit_1.9999", "1.9999", []),
    ("lit_max", "2147483.647", []),
    ("lit_max_plus", "2147483.648", []),
    ("lit_3m", "3000000", []),
    ("lit_min", "-2147483.648", []),
    ("lit_min_minus", "-2147483.649", []),
    # Multiplication: what happens to the fourth decimal.
    ("mul_0.0005", "0.001", [("multiply", "0.5")]),
    ("mul_0.0009", "0.001", [("multiply", "0.9")]),
    ("mul_0.0015", "1.5", [("multiply", "0.001")]),
    ("mul_0.0025", "2.5", [("multiply", "0.001")]),
    ("mul_neg_0.0005", "-0.001", [("multiply", "0.5")]),
    ("mul_neg_0.0009", "-0.001", [("multiply", "0.9")]),
    ("mul_neg_0.0015", "-1.5", [("multiply", "0.001")]),
    ("mul_neg_0.0025", "-2.5", [("multiply", "0.001")]),
    ("mul_0.110889", "0.333", [("multiply", "0.333")]),
    ("mul_neg_0.110889", "-0.333", [("multiply", "0.333")]),
    ("mul_0.443556", "0.666", [("multiply", "0.666")]),
    ("mul_price", "738.285", [("multiply", "93.313")]),
    ("mul_price_neg", "-738.285", [("multiply", "93.313")]),
    # Multiplication: range.
    ("mul_1m", "2000", [("multiply", "500")]),
    ("mul_2m", "2000", [("multiply", "1000")]),
    ("mul_2.1m", "2000", [("multiply", "1073.741")]),
    ("mul_2.2m", "2000", [("multiply", "1100")]),
    ("mul_wide", "1500.5", [("multiply", "1200.25")]),
    ("mul_square", "46340", [("multiply", "46340")]),
    ("mul_big_small", "2000000", [("multiply", "0.999")]),
    ("mul_neg_2.2m", "-2000", [("multiply", "1100")]),
    # Does an intermediate above the range survive inside one expression?
    ("mul_div_4m", "2000", [("multiply", "2000"), ("divide", "2000")]),
    ("mul_div_1.98m", "1800", [("multiply", "1100"), ("divide", "100")]),
    ("mul_div_2500m", "50000", [("multiply", "50000"), ("divide", "50000")]),
    ("mul_div_frac", "0.001", [("multiply", "0.5"), ("multiply", "2")]),
    # Division.
    ("div_third", "1", [("divide", "3")]),
    ("div_two_thirds", "2", [("divide", "3")]),
    ("div_neg_two_thirds", "-2", [("divide", "3")]),
    ("div_0.0005", "0.001", [("divide", "2")]),
    ("div_neg_0.0005", "-0.001", [("divide", "2")]),
    ("div_0.0015", "0.003", [("divide", "2")]),
    ("div_0.0025", "0.005", [("divide", "2")]),
    ("div_neg_0.0015", "-0.003", [("divide", "2")]),
    ("div_by_0.007", "1", [("divide", "0.007")]),
    ("div_by_1m", "1", [("divide", "1000000")]),
    ("div_2m_by_3", "2000000", [("divide", "3")]),
    ("div_2m_by_half", "2000000", [("divide", "0.5")]),
    ("div_by_0.001", "2000", [("divide", "0.001")]),
    ("div_by_0.001_over", "3000", [("divide", "0.001")]),
    ("div_mul_third", "1", [("divide", "3"), ("multiply", "3")]),
    ("div_mul_quarter", "10", [("divide", "4"), ("multiply", "4")]),
    ("div_mul_milli", "0.001", [("divide", "2"), ("multiply", "2")]),
    ("div_hidden", "1", [("divide", "3"), ("multiply", "1000")]),
    ("div_hidden_7", "1", [("divide", "7"), ("multiply", "1000000")]),
    # Addition and subtraction at the edges.
    ("add_4m", "2000000", [("add", "2000000")]),
    ("add_past_max", "2147483.647", [("add", "0.001")]),
    ("add_past_max_1", "2147483.647", [("add", "1")]),
    ("sub_4m", "-2000000", [("subtract", "2000000")]),
    ("sub_past_min", "-2147483.648", [("subtract", "0.001")]),
    # Modulo.
    ("mod_7_3", "7", [("mod", "3")]),
    ("mod_7.5_2", "7.5", [("mod", "2")]),
    ("mod_7.5_1", "7.5", [("mod", "1")]),
    ("mod_neg7_3", "-7", [("mod", "3")]),
    ("mod_neg7.5_2", "-7.5", [("mod", "2")]),
    ("mod_neg7.5_1", "-7.5", [("mod", "1")]),
    ("mod_7_neg3", "7", [("mod", "-3")]),
    ("mod_frac", "0.007", [("mod", "0.002")]),
    ("mod_old_rng", "1289356", [("mod", "65521")]),
    ("mod_schrage", "1999992", [("mod", "1416")]),
    ("mod_table", "1234567", [("mod", "1024")]),
    # Rounding to a whole number.
    ("round_0.499", "0.499", [("round",)]),
    ("round_0.5", "0.5", [("round",)]),
    ("round_0.501", "0.501", [("round",)]),
    ("round_1.5", "1.5", [("round",)]),
    ("round_2.5", "2.5", [("round",)]),
    ("round_neg_0.5", "-0.5", [("round",)]),
    ("round_neg_1.5", "-1.5", [("round",)]),
    ("round_neg_2.5", "-2.5", [("round",)]),
    ("round_neg_0.499", "-0.499", [("round",)]),
    ("round_edge", "2147483.5", [("round",)]),
    # Bounds.
    ("max_5_3", "5", [("max", "3")]),
    ("max_2_3", "2", [("max", "3")]),
    ("min_5_3", "5", [("min", "3")]),
    ("min_2_3", "2", [("min", "3")]),
    ("clamp_over", "5", [("clamp", "0", "3")]),
    ("clamp_under", "-2", [("clamp", "0", "3")]),
    ("clamp_inside", "1.5", [("clamp", "0", "3")]),
    # The engine's own chains, from the worked example in the design.
    ("chain_level", "13.666", [("multiply", "2"), ("divide", "4"), ("add", "731.452")]),
    ("chain_bridge", "85", [("divide", "2"), ("multiply", "-1"), ("add", "85")]),
    ("chain_noise", "240", [("multiply", "-0.613"), ("multiply", "0.707")]),
    ("chain_factor", "96.2", [("multiply", "97.6"), ("divide", "100"),
                              ("multiply", "99.385"), ("divide", "100")]),
    ("chain_close", "738.285", [("multiply", "93.313"), ("divide", "100")]),
    ("chain_decay", "-2.5", [("multiply", "0.96")]),
]

# Second round. The first run showed five hidden decimals in a 64-bit value,
# so these scale the result up before it is shown with three places.
PRECISION = [
    # How many decimals a literal keeps, and how the next one is treated.
    ("lit5_unit", "0.00001", [("multiply", "100000")]),
    ("lit5_0.000015", "0.000015", [("multiply", "100000")]),
    ("lit5_0.000019", "0.000019", [("multiply", "100000")]),
    ("lit5_neg_0.000019", "-0.000019", [("multiply", "100000")]),
    ("lit5_1.234567", "1.234567", [("multiply", "1000")]),
    ("lit5_1.234565", "1.234565", [("multiply", "100000")]),
    ("lit5_operand", "100000", [("multiply", "0.000019")]),
    # The sixth decimal of a product.
    ("mul5_0.000015", "0.00003", [("multiply", "0.5"), ("multiply", "100000")]),
    ("mul5_neg_0.000015", "-0.00003", [("multiply", "0.5"), ("multiply", "100000")]),
    ("mul5_0.000005", "0.00001", [("multiply", "0.5"), ("multiply", "100000")]),
    ("mul5_neg_0.000005", "-0.00001", [("multiply", "0.5"), ("multiply", "100000")]),
    ("mul5_0.000009", "0.00001", [("multiply", "0.9"), ("multiply", "100000")]),
    ("mul5_neg_0.000009", "-0.00001", [("multiply", "0.9"), ("multiply", "100000")]),
    ("mul5_nines", "0.99999", [("multiply", "0.99999"), ("multiply", "100000")]),
    ("mul5_third", "0.33333", [("multiply", "3"), ("multiply", "100000")]),
    ("mul5_price", "738.28571", [("multiply", "0.93313"), ("multiply", "1000")]),
    # The sixth decimal of a quotient.
    ("div5_two_thirds", "2", [("divide", "3"), ("multiply", "100000")]),
    ("div5_neg_two_thirds", "-2", [("divide", "3"), ("multiply", "100000")]),
    ("div5_by_neg", "2", [("divide", "-3"), ("multiply", "100000")]),
    ("div5_0.000005", "0.00001", [("divide", "2"), ("multiply", "100000")]),
    ("div5_neg_0.000005", "-0.00001", [("divide", "2"), ("multiply", "100000")]),
    ("div5_0.000009", "0.00009", [("divide", "10"), ("multiply", "100000")]),
    ("div5_seventh", "1", [("divide", "7"), ("multiply", "100000")]),
    # Where a product or a quotient leaves the 64-bit range.
    ("mul5_9.0e8", "30000", [("multiply", "30000")]),
    ("mul5_9.2e8", "30368", [("multiply", "30368")]),
    ("mul5_9.24e8", "30400", [("multiply", "30400")]),
    ("mul5_1.8e9", "42948", [("multiply", "42948")]),
    ("mul5_1.85e9", "43000", [("multiply", "43000")]),
    ("mul5_neg_9.24e8", "-30400", [("multiply", "30400")]),
    ("div5_9.0e8", "900000000", [("divide", "7")]),
    ("div5_9.3e8", "930000000", [("divide", "7")]),
    ("div5_small_divisor", "5000", [("divide", "0.00001")]),
    ("add5_9e13", "90000000000000", [("add", "2000000000000")]),
    ("add5_past_end", "92233720368547", [("add", "1")]),
    # Remainder, rounding and bounds on the hidden decimals.
    ("mod5_frac", "0.00007", [("mod", "0.00002"), ("multiply", "100000")]),
    ("mod5_neg_frac", "-0.00007", [("mod", "0.00002"), ("multiply", "100000")]),
    ("mod5_big", "1999992.5", [("mod", "1416")]),
    ("round5_0.49999", "0.49999", [("round",)]),
    ("round5_neg_0.49999", "-0.49999", [("round",)]),
    ("round5_milli", "1.23456", [("multiply", "1000"), ("round",), ("divide", "1000"), ("multiply", "100000")]),
    ("round5_milli_neg", "-1.23456", [("multiply", "1000"), ("round",), ("divide", "1000"), ("multiply", "100000")]),
    ("round5_milli_half", "1.2345", [("multiply", "1000"), ("round",), ("divide", "1000"), ("multiply", "100000")]),
]

# Cases left for the end of the run: they may log errors.
RISKY = [
    ("div_by_zero", "5", [("divide", "0")]),
    ("mod_by_zero", "5", [("mod", "0")]),
]

STEP_EFFECTS = {
    "add": "add_to_temp_variable", "subtract": "subtract_from_temp_variable",
    "multiply": "multiply_temp_variable", "divide": "divide_temp_variable",
    "mod": "modulo_temp_variable",
}


def inline_script(start, operations):
    parts = [f"value = {start}"]
    for name, *args in operations:
        if name == "round":
            parts.append("round = yes")
        elif name == "clamp":
            parts.append(f"clamp = {{ min = {args[0]} max = {args[1]} }}")
        else:
            parts.append(f"{name} = {args[0]}")
    return [f"set_temp_variable = {{ r = {{ {' '.join(parts)} }} }}"]


def steps_script(start, operations):
    lines = [f"set_temp_variable = {{ r = {start} }}"]
    for name, *args in operations:
        if name == "round":
            lines.append("round_temp_variable = r")
        elif name == "clamp":
            lines.append(f"clamp_temp_variable = {{ var = r min = {args[0]} max = {args[1]} }}")
        elif name == "max":  # the larger of the two is a lower bound
            lines.append(f"clamp_temp_variable = {{ var = r min = {args[0]} }}")
        elif name == "min":
            lines.append(f"clamp_temp_variable = {{ var = r max = {args[0]} }}")
        else:
            lines.append(f"{STEP_EFFECTS[name]} = {{ r = {args[0]} }}")
    return lines


def decay(start, passes, inline):
    step = ("set_temp_variable = { r = { value = r multiply = 0.96 } }" if inline
            else "multiply_temp_variable = { r = 0.96 }")
    return [f"set_temp_variable = {{ r = {start} }}",
            f"for_loop_effect = {{ end = {passes} {step} }}"]


def draw(low, high, whole):
    kind = " integer = yes" if whole else ""
    return [f"set_variable_to_random = {{ var = global.cwic_probe_x min = {low} max = {high}{kind} }}",
            "set_temp_variable = { r = global.cwic_probe_x }"]


# (id, script lines that leave the answer in temp r, display format)
SCRIPTED = [
    # Stored country and global variables against temporary ones.
    ("country_mul", ["random_country = {",
                     "\tset_variable = { cwic_probe_c = 0.333 }",
                     "\tmultiply_variable = { cwic_probe_c = 0.333 }",
                     "\tset_temp_variable = { r = cwic_probe_c }",
                     "}"], "3"),
    ("country_div", ["random_country = {",
                     "\tset_variable = { cwic_probe_c = 2 }",
                     "\tdivide_variable = { cwic_probe_c = 3 }",
                     "\tset_temp_variable = { r = cwic_probe_c }",
                     "}"], "3"),
    ("global_div_mul", ["set_variable = { global.cwic_probe_x = 1 }",
                        "divide_variable = { global.cwic_probe_x = 3 }",
                        "multiply_variable = { global.cwic_probe_x = 3 }",
                        "set_temp_variable = { r = global.cwic_probe_x }"], "3"),
    ("global_mod", ["set_variable = { global.cwic_probe_x = 1289356 }",
                    "modulo_variable = { global.cwic_probe_x = 65521 }",
                    "set_temp_variable = { r = global.cwic_probe_x }"], "3"),
    ("mod_documented_form", ["set_temp_variable = { r = 7 }",
                             "modulo_temp_variable = { var = r value = 3 }"], "3"),
    # An inline result stored, then used by a separate effect.
    ("stored_third_times_3", ["set_temp_variable = { r = { value = 1 divide = 3 } }",
                              "multiply_temp_variable = { r = 3 }"], "3"),
    ("compare_third", ["set_temp_variable = { t = { value = 1 divide = 3 } }",
                       "set_temp_variable = { r = 0 }",
                       "if = { limit = { check_variable = { t = 0.333 } } set_temp_variable = { r = 1 } }"], "3"),
    # One step of the generator the engine will use (Schrage's method).
    ("schrage_step", ["set_temp_variable = { x = 1234567 }",
                      "set_temp_variable = { lo = { value = x mod = 1416 } }",
                      "set_temp_variable = { hi = { value = x subtract = lo divide = 1416 } }",
                      "set_temp_variable = { r = { value = lo multiply = 1412 } }",
                      "set_temp_variable = { t = { value = hi multiply = 601 } }",
                      "subtract_from_temp_variable = { r = t }"], "3"),
    # How many passes a loop is allowed.
    ("for_5000", ["set_temp_variable = { r = 0 }",
                  "for_loop_effect = { end = 5000 add_to_temp_variable = { r = 1 } }"], "0"),
    ("for_100000", ["set_temp_variable = { r = 0 }",
                    "for_loop_effect = { end = 100000 add_to_temp_variable = { r = 1 } }"], "0"),
    ("for_nested_300x1000", ["set_temp_variable = { r = 0 }",
                             "for_loop_effect = { end = 300 value = outer",
                             "\tfor_loop_effect = { end = 1000 value = inner add_to_temp_variable = { r = 1 } }",
                             "}"], "0"),
    ("while_5000", ["set_temp_variable = { r = 0 }",
                    "while_loop_effect = { limit = { check_variable = { r < 5000 } } add_to_temp_variable = { r = 1 } }"],
     "0"),
    ("while_200000", ["set_temp_variable = { r = 0 }",
                      "while_loop_effect = { limit = { check_variable = { r < 200000 } } add_to_temp_variable = { r = 1 } }"],
     "0"),
    ("loop_value_last", ["set_temp_variable = { r = -1 }",
                         "for_loop_effect = { end = 7 value = pass set_temp_variable = { r = pass } }"], "0"),
    # Does a decaying value reach exactly zero?
    *[(f"decay_{sign}_{passes}_{'inline' if inline else 'steps'}",
       decay("-2.5" if sign == "neg" else "2.5", passes, inline), "3")
      for sign in ("neg", "pos") for passes in (50, 100, 200, 400) for inline in (False, True)],
    # Random draws.
    *[(f"random_whole_{n}", draw(0, 1000000, True), "3") for n in range(1, 7)],
    *[(f"random_unit_{n}", ["set_variable_to_random = global.cwic_probe_x",
                            "set_temp_variable = { r = global.cwic_probe_x }"], "3") for n in range(1, 4)],
    *[(f"random_seed_range_{n}", draw(1, 1999993, True), "3") for n in range(1, 4)],
    *[(f"random_fraction_{n}", draw(0, 10, False), "3") for n in range(1, 4)],
    # How a number is shown with no decimals.
    ("show_2.5", ["set_temp_variable = { r = 2.5 }"], "0"),
    ("show_3.5", ["set_temp_variable = { r = 3.5 }"], "0"),
    ("show_neg_2.5", ["set_temp_variable = { r = -2.5 }"], "0"),
    ("show_2.49", ["set_temp_variable = { r = 2.49 }"], "0"),
    ("show_1dp_0.25", ["set_temp_variable = { r = 0.25 }"], "1"),
    ("show_1dp_0.35", ["set_temp_variable = { r = 0.35 }"], "1"),
]

SCRIPTED += [
    # Comparisons see the hidden decimals.
    ("compare5_equal", ["set_temp_variable = { t = { value = 1 divide = 3 } }",
                        "set_temp_variable = { r = 0 }",
                        "if = { limit = { check_variable = { t = 0.33333 } } set_temp_variable = { r = 1 } }"], "3"),
    ("compare5_greater", ["set_temp_variable = { t = { value = 1 divide = 3 } }",
                          "set_temp_variable = { r = 0 }",
                          "if = { limit = { check_variable = { t > 0.333 } } set_temp_variable = { r = 1 } }"], "3"),
    # Display with more than three places.
    ("show5_third", ["set_temp_variable = { r = { value = 1 divide = 3 } }"], "5"),
    ("show4_third", ["set_temp_variable = { r = { value = 1 divide = 3 } }"], "4"),
    ("show6_third", ["set_temp_variable = { r = { value = 1 divide = 3 } }"], "6"),
    ("show5_neg", ["set_temp_variable = { r = { value = -2 divide = 3 } }"], "5"),
    # A table longer than one loop may fill, built by nested loops, and read back.
    ("array_2048_size", ["clear_array = global.cwic_probe_table",
                         "for_loop_effect = { end = 4 value = outer",
                         "\tfor_loop_effect = { end = 512 value = inner",
                         "\t\tset_temp_variable = { t = { value = outer multiply = 512 add = inner multiply = 3 } }",
                         "\t\tadd_to_array = { global.cwic_probe_table = t }",
                         "\t}",
                         "}",
                         "set_temp_variable = { r = global.cwic_probe_table^num }"], "0"),
    ("array_2048_last", ["set_temp_variable = { r = global.cwic_probe_table^2047 }"], "0"),
    ("array_2048_indexed", ["set_temp_variable = { k = 1234 }",
                            "set_temp_variable = { r = global.cwic_probe_table^k }"], "0"),
    ("array_resize_4096", ["resize_array = { global.cwic_probe_table = 4096 }",
                           "set_variable = { global.cwic_probe_table^4095 = 7.12345 }",
                           "set_temp_variable = { r = { value = global.cwic_probe_table^4095 multiply = 100000 } }",
                           "add_to_temp_variable = { r = global.cwic_probe_table^num }"], "3"),
    # Random draws whose range is small enough for every value to occur.
    *[(f"random_0_999_{n}", draw(0, 999, True), "3") for n in range(1, 7)],
    *[(f"random_0_1412_{n}", draw(0, 1412, True), "3") for n in range(1, 4)],
    *[(f"random_scaled_{n}", ["set_variable_to_random = global.cwic_probe_x",
                              "set_temp_variable = { r = { value = global.cwic_probe_x multiply = 100000 } }"], "3")
      for n in range(1, 7)],
]

# Values set once and logged every day, so that a save made later shows what
# a save keeps: (name, script that leaves the value in temp r).
KEPT = [
    ("third", "set_temp_variable = { r = { value = 1 divide = 3 } }"),
    ("neg_two_thirds", "set_temp_variable = { r = { value = -2 divide = 3 } }"),
    ("unit", "set_temp_variable = { r = 0.00001 }"),
    ("milli", "set_temp_variable = { r = 731.452 }"),
    ("big", "set_temp_variable = { r = 4000000.5 }"),
    ("huge", "set_temp_variable = { r = 3000000000.25 }"),
    ("seed", "set_temp_variable = { r = 1999992 }"),
]

TIMING_PASSES = 5000000


def render():
    lines = [
        "# Generated by _tools/stock_market/engine_probe.py. A measuring fixture, not mod content.",
        "on_actions = {",
        "\ton_startup = {",
        "\t\teffect = {",
        "\t\t\tif = {",
        "\t\t\t\tlimit = { NOT = { has_global_flag = cwic_probe_ran } }",
        "\t\t\t\tset_global_flag = cwic_probe_ran",
        '\t\t\t\tlog = "CWIC_PROBE|begin|0"',
    ]

    def case(ident, script, places="3"):
        lines.append("\t\t\t\tset_temp_variable = { r = -777 }")
        lines.extend("\t\t\t\t" + line for line in script)
        lines.append("\t\t\t\tset_variable = { global.cwic_probe_r = r }")
        lines.append(f'\t\t\t\tlog = "CWIC_PROBE|{ident}|[?global.cwic_probe_r|{places}]"')

    for ident, start, operations in ARITHMETIC + PRECISION:
        case("i:" + ident, inline_script(start, operations))
        case("s:" + ident, steps_script(start, operations))
    for ident, script, places in SCRIPTED:
        case(ident, script, places)
    # A temporary variable printed directly, without the copy to a global.
    lines.append("\t\t\t\tset_temp_variable = { r = 12.345 }")
    lines.append('\t\t\t\tlog = "CWIC_PROBE|temp_printed_directly|[?r|3]"')
    # Values kept in the save: globals, one array and one country variable.
    for name, script in KEPT:
        lines.append("\t\t\t\t" + script)
        lines.append(f"\t\t\t\tset_variable = {{ global.cwic_probe_keep_{name} = r }}")
        lines.append(f"\t\t\t\tadd_to_array = {{ global.cwic_probe_keep_list = r }}")
    lines.append("\t\t\t\tGER = { set_variable = { cwic_probe_keep_country = { value = 1 divide = 7 } } }")
    lines.append('\t\t\t\tlog = "CWIC_PROBE|time_start|0"')
    lines.append("\t\t\t\tset_temp_variable = { r = 1 }")
    lines.append(f"\t\t\t\tfor_loop_effect = {{ end = {TIMING_PASSES // 1000000} value = outer")
    lines.append("\t\t\t\t\tfor_loop_effect = { end = 1000 value = middle")
    lines.append("\t\t\t\t\t\tfor_loop_effect = { end = 1000 value = inner")
    lines.append("\t\t\t\t\t\t\tset_temp_variable = { r = { value = r multiply = 1412 add = inner mod = 1416 } }")
    lines.append("\t\t\t\t\t\t}")
    lines.append("\t\t\t\t\t}")
    lines.append("\t\t\t\t}")
    lines.append('\t\t\t\tlog = "CWIC_PROBE|time_end|[?r|3]"')
    lines.append('\t\t\t\tlog = "CWIC_PROBE|safe_cases_complete|0"')
    for ident, start, operations in RISKY:
        case("i:" + ident, inline_script(start, operations))
        case("s:" + ident, steps_script(start, operations))
    lines.extend(['\t\t\t\tlog = "CWIC_PROBE|complete|0"', "\t\t\t}", "\t\t}", "\t}"])

    # Every day, in one country's scope: the kept values as they stand now.
    lines.extend(["\ton_daily_GER = {", "\t\teffect = {"])

    def kept(ident, source):
        day = "[?global.num_days|0]"
        lines.append(f"\t\t\tset_temp_variable = {{ r = {source} }}")
        lines.append(f'\t\t\tlog = "CWIC_PROBE|keep_{ident}_day_{day}|[?r|3]"')
        lines.append(f"\t\t\tset_temp_variable = {{ r = {{ value = {source} mod = 1 multiply = 100000 }} }}")
        lines.append(f'\t\t\tlog = "CWIC_PROBE|keep_{ident}_fraction_day_{day}|[?r|3]"')

    for position, (name, _) in enumerate(KEPT):
        kept(name, f"global.cwic_probe_keep_{name}")
        kept(f"list_{name}", f"global.cwic_probe_keep_list^{position}")
    kept("country", "cwic_probe_keep_country")
    lines.append('\t\t\tlog = "CWIC_PROBE|keep_count_day_[?global.num_days|0]|[?global.cwic_probe_keep_list^num|0]"')
    lines.extend(["\t\t}", "\t}", "}", ""])
    return "\n".join(lines)


def parse(text):
    """Return [(id, value text, clock text)] in log order, first run only."""
    rows, seen = [], set()
    for line in text.splitlines():
        match = re.search(r"CWIC_PROBE\|([^|]+)\|(.*)$", line)
        if match and match[1] not in seen:
            seen.add(match[1])
            clock = re.match(r"\[(\d\d:\d\d:\d\d)\]", line)
            rows.append((match[1], match[2].strip(), clock[1] if clock else ""))
    return rows


def kept_by_day(rows):
    """{day: {name: value}} for the values logged every day."""
    days = {}
    for ident, value, _ in rows:
        match = re.fullmatch(r"keep_(.+)_day_(\d+)", ident)
        if match:
            days.setdefault(int(match[2]), {})[match[1]] = value
    return days


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    emit = commands.add_parser("emit", help="write the fixture mod's on_actions file")
    emit.add_argument("fixture", type=Path)
    read = commands.add_parser("parse", help="turn a game.log into a results table")
    read.add_argument("log", type=Path)
    read.add_argument("output", type=Path)
    saves = commands.add_parser("saves", help="add one save's before and after values to a table")
    saves.add_argument("kind", choices=["text", "binary"])
    saves.add_argument("before", type=Path, help="game.log of the run that made the save")
    saves.add_argument("after", type=Path, help="game.log of the run that loaded it")
    saves.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "emit":
        target = args.fixture / "common" / "on_actions" / "zzzz_CWIC_Stock_Probe.txt"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(render().encode("utf-8"))
        print(f"Wrote {target}")
    elif args.command == "parse":
        rows = parse(args.log.read_text(encoding="utf-8", errors="replace"))
        # The daily values repeat: the table keeps their first day only.
        days = kept_by_day(rows)
        first = f"_day_{min(days)}" if days else ""
        rows = [row for row in rows if not re.search(r"_day_\d+$", row[0]) or row[0].endswith(first)]
        with args.output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["case", "value", "clock"])
            writer.writerows(rows)
        print(f"Read {len(rows)} results into {args.output}")
    else:
        before = kept_by_day(parse(args.before.read_text(encoding="utf-8", errors="replace")))
        after = kept_by_day(parse(args.after.read_text(encoding="utf-8", errors="replace")))
        loaded = min(after)
        saved = max(day for day in before if day < loaded)
        existing = []
        if args.output.exists():
            with args.output.open(encoding="utf-8", newline="") as stream:
                existing = [row for row in csv.reader(stream)][1:]
        existing = [row for row in existing if row[0] != args.kind]
        for name in before[saved]:
            existing.append([args.kind, name, saved, before[saved][name], loaded, after[loaded].get(name, "")])
        with args.output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["save", "case", "day_before", "before", "day_after", "after"])
            writer.writerows(existing)
        print(f"{args.kind} save: day {saved} before, day {loaded} after, {len(before[saved])} values into {args.output}")


if __name__ == "__main__":
    main()
