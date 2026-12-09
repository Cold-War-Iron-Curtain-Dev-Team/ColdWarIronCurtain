"""fixedpoint.py must give what the game logged, case by case.

    py -3.9 -m unittest discover -s _tools/stock_market

The captured tables in data/ come from engine_probe.py run in the game.
"""

import csv
import unittest
from pathlib import Path

import engine_probe
import fixedpoint as fp

DATA = Path(__file__).resolve().parent / "data"
CAPTURED = {row["case"]: row["value"]
            for row in csv.DictReader((DATA / "engine_probe_1.20.1.csv").open(encoding="utf-8"))}
SAVES = list(csv.DictReader((DATA / "engine_probe_1.20.1_saves.csv").open(encoding="utf-8")))


def third():
    return fp.divide(fp.raw("1"), fp.raw("3"))


class Arithmetic(unittest.TestCase):
    def test_every_logged_case(self):
        cases = engine_probe.ARITHMETIC + engine_probe.PRECISION
        self.assertGreater(len(cases), 130)
        for ident, start, operations in cases:
            for prefix, stored in (("i:", False), ("s:", True)):
                with self.subTest(case=prefix + ident):
                    self.assertEqual(fp.show(fp.run(start, operations, stored)), CAPTURED[prefix + ident])

    def test_stored_variables_behave_like_temporary_ones(self):
        self.assertEqual(CAPTURED["country_mul"], fp.show(fp.run("0.333", [("multiply", "0.333")])))
        self.assertEqual(CAPTURED["country_div"], fp.show(fp.run("2", [("divide", "3")])))
        self.assertEqual(CAPTURED["global_div_mul"], fp.show(fp.run("1", [("divide", "3"), ("multiply", "3")])))
        self.assertEqual(CAPTURED["global_mod"], fp.show(fp.modulo_variable(fp.raw("1289356"), fp.raw("65521"))))
        self.assertEqual(CAPTURED["mod_documented_form"], fp.show(fp.modulo_variable(fp.raw("7"), fp.raw("3"))))
        self.assertEqual(CAPTURED["stored_third_times_3"], fp.show(fp.multiply(third(), fp.raw("3"))))

    def test_comparisons_see_the_hidden_decimals(self):
        self.assertEqual(CAPTURED["compare_third"], fp.show(fp.raw("1") if third() == fp.raw("0.333") else 0))
        self.assertEqual(CAPTURED["compare5_equal"], fp.show(fp.raw("1") if third() == fp.raw("0.33333") else 0))
        self.assertEqual(CAPTURED["compare5_greater"], fp.show(fp.raw("1") if third() > fp.raw("0.333") else 0))

    def test_generator_step(self):
        x = fp.raw("1234567")
        low = fp.mod(x, fp.raw("1416"))
        high = fp.divide(fp.subtract(x, low), fp.raw("1416"))
        result = fp.subtract(fp.multiply(low, fp.raw("1412")), fp.multiply(high, fp.raw("601")))
        self.assertEqual(fp.show(result), CAPTURED["schrage_step"])
        self.assertEqual(result, fp.raw(str(1412 * 1234567 % 1999993)))

    def test_decay_reaches_zero(self):
        for sign, start in (("neg", "-2.5"), ("pos", "2.5")):
            for passes in (50, 100, 200, 400):
                value = fp.raw(start)
                for _ in range(passes):
                    value = fp.multiply(value, fp.raw("0.96"))
                for form in ("steps", "inline"):
                    with self.subTest(sign=sign, passes=passes, form=form):
                        self.assertEqual(fp.show(value), CAPTURED[f"decay_{sign}_{passes}_{form}"])
        self.assertEqual(value, 0)

    def test_display(self):
        for case, text, places in (("show_2.5", "2.5", 0), ("show_3.5", "3.5", 0), ("show_neg_2.5", "-2.5", 0),
                                   ("show_2.49", "2.49", 0), ("show_1dp_0.25", "0.25", 1),
                                   ("show_1dp_0.35", "0.35", 1), ("temp_printed_directly", "12.345", 3)):
            with self.subTest(case=case):
                self.assertEqual(fp.show(fp.raw(text), places), CAPTURED[case])
        self.assertEqual(fp.show(third(), 5), CAPTURED["show5_third"])
        self.assertEqual(fp.show(third(), 4), CAPTURED["show4_third"])
        self.assertEqual(fp.show(third(), 6), CAPTURED["show6_third"])
        self.assertEqual(fp.show(fp.divide(fp.raw("-2"), fp.raw("3")), 5), CAPTURED["show5_neg"])

    def test_literals_with_too_many_decimals_are_flagged(self):
        self.assertTrue(fp.decimals_ok("0.12345"))
        self.assertFalse(fp.decimals_ok("0.123456"))
        self.assertEqual(fp.raw("1.234567", plain=True), fp.raw("3.34567"))


class Loops(unittest.TestCase):
    def test_one_loop_is_capped(self):
        for case in ("for_5000", "for_100000", "while_5000", "while_200000"):
            self.assertEqual(CAPTURED[case], str(fp.LOOP_PASSES))

    def test_nested_loops_run_in_full(self):
        self.assertEqual(CAPTURED["for_nested_300x1000"], "300000")
        self.assertEqual(CAPTURED["loop_value_last"], "6")

    def test_five_million_chained_operations(self):
        # The timing block: r = (r * 1412 + inner) mod 1416, 5,000,000 times.
        # The model is checked on the first passes, then whole numbers carry on.
        value, check = fp.raw("1"), 1
        for inner in range(1000):
            value = fp.mod(fp.add(fp.multiply(value, fp.raw("1412")), fp.raw(str(inner))), fp.raw("1416"))
            check = (check * 1412 + inner) % 1416
        self.assertEqual(value, check * fp.SCALE)
        for _ in range(engine_probe.TIMING_PASSES // 1000 - 1):
            for inner in range(1000):
                check = (check * 1412 + inner) % 1416
        self.assertEqual(fp.show(check * fp.SCALE), CAPTURED["time_end"])

    def test_tables_longer_than_one_loop(self):
        self.assertEqual(CAPTURED["array_2048_size"], "2048")
        self.assertEqual(CAPTURED["array_2048_last"], str(2047 * 3))
        self.assertEqual(CAPTURED["array_2048_indexed"], str(1234 * 3))
        self.assertEqual(CAPTURED["array_resize_4096"], fp.show(fp.multiply(fp.raw("7.12345"), fp.raw("100000")) + fp.raw("4096")))


class Random(unittest.TestCase):
    def test_draws_stay_in_range(self):
        for case, value in CAPTURED.items():
            if case.startswith("random_whole_"):
                self.assertEqual(int(float(value)) % 10, 0, "a draw over 0..1000000 has 100,000 outcomes")
            elif case.startswith("random_0_999_"):
                self.assertTrue(0 <= float(value) <= 999 and float(value) == int(float(value)))
            elif case.startswith("random_0_1412_"):
                self.assertTrue(0 <= float(value) <= 1412 and float(value) == int(float(value)))
            elif case.startswith("random_scaled_"):
                self.assertTrue(0 <= float(value) < 100000 and float(value) == int(float(value)))


class Saves(unittest.TestCase):
    def test_both_kinds_of_save_were_measured(self):
        self.assertEqual({row["save"] for row in SAVES}, {"text", "binary"})

    def test_a_save_keeps_what_the_engine_stores(self):
        """Five decimals survive a save and a load; so do whole parts below 2,147,483,648."""
        for row in SAVES:
            if "huge" in row["case"]:
                continue
            with self.subTest(save=row["save"], case=row["case"]):
                self.assertEqual(row["before"], row["after"])

    def test_values_were_what_the_model_says(self):
        expected = {"third": third(), "neg_two_thirds": fp.divide(fp.raw("-2"), fp.raw("3")),
                    "unit": fp.raw("0.00001"), "milli": fp.raw("731.452"), "big": fp.raw("4000000.5"),
                    "seed": fp.raw("1999992"), "country": fp.divide(fp.raw("1"), fp.raw("7"))}
        for row in SAVES:
            name = row["case"].replace("list_", "")
            fraction = name.endswith("_fraction")
            name = name[: -len("_fraction")] if fraction else name
            if name not in expected:
                continue
            value = expected[name]
            if fraction:
                value = fp.multiply(fp.mod(value, fp.raw("1")), fp.raw("100000"))
            with self.subTest(save=row["save"], case=row["case"]):
                self.assertEqual(row["after"], fp.show(value))


if __name__ == "__main__":
    unittest.main()
