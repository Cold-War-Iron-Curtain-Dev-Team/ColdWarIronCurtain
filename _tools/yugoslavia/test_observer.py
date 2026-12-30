"""Make sure the long observer cannot change the campaign, even on a failed check."""

import tempfile
import unittest
from pathlib import Path

from historical import END, LIVE, checks
from results import FRONT, PAIR, summarize
from scenario import profile
from test_calendar import Timeline
from validate import parse


class Observer(unittest.TestCase):
    def test_overlay_is_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "history"
            profile(dest, historical=True)
            actions = dest / "mod/yutest/common/on_actions"
            self.assertEqual([p.name for p in actions.glob("*.txt")], ["yu_observe.txt"])
            script = (actions / "yu_observe.txt").read_text(encoding="utf-8")
            root, err = parse(script)
            self.assertFalse(err)
            for node in root.iter():
                if not any(n.key == "limit" for n in node.ancestors()):
                    self.assertIn(
                        node.key,
                        {
                            "on_actions",
                            "on_daily_USA",
                            "on_monthly_USA",
                            "effect",
                            "if",
                            "limit",
                            "else",
                            "log",
                        },
                    )
            self.assertIn("historical=1", (dest / "gameplaysettings.txt").read_text())
            self.assertIn("YU_HIST|FINISH|2008-12-31", script)
            self.assertEqual(max(checks()), END)

    def test_missing_and_duplicate_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp)
            (dest / "logs").mkdir()
            (dest / "expected.csv").write_text(
                "date,key,condition\n1980-01-02,start,first\n1980-01-03,missed,second\n1980-01-04,observed,third\n2008-12-31,end_observer,last\n"
            )
            (dest / "logs/error.log").write_text("[1980.01.03.22] " + FRONT)
            (dest / "logs/game.log").write_text(
                "[1980.01.02.22]: YU_HIST|1980-01-02|start|PASS\n" * 2
                + "[1980.01.04.22]: YU_HIST|1980-01-04|observed|FAIL\n"
            )
            rows, _, _, info = summarize(dest)
            self.assertFalse(info["finished"])
            self.assertEqual(info["fronts"], 1)
            self.assertEqual([r["result"] for r in rows], ["DUPLICATE", "MISSING", "FAIL", "PENDING"])

    def test_reload_keeps_only_one_timeline(self):
        with tempfile.TemporaryDirectory() as temp:
            first, second = (Path(temp) / name for name in ("start", "reload"))
            for dest in (first, second):
                (dest / "logs").mkdir(parents=True)
                (dest / "expected.csv").write_text(
                    "date,key,condition\n1980-01-02,start,first\n1997-01-01,vote,second\n"
                    "2008-12-31,end_observer,last\n"
                )
            (first / "logs/game.log").write_text(
                "[1980.01.02.22]: YU_HIST|1980-01-02|start|PASS\n"
                "[1997.01.01.01]: YU_HIST|MONTH|January\n"
                "[1997.01.01.22]: YU_HIST|1997-01-01|vote|FAIL\n"
            )
            (first / "logs/error.log").write_text("[1997.11.11.07]: :3461 (SubUnitDef)\n")
            (first / "crashes/hoi4_test").mkdir(parents=True)
            (second / "logs/game.log").write_text(
                "Start-date: 1997.1.1.2\n[1997.01.01.22]: YU_HIST|1997-01-01|vote|PASS\n"
            )
            (second / "logs/error.log").write_text("[1997.01.01.02]: " + PAIR)
            info = summarize(first)[3]
            self.assertEqual(info["last"], "1997-11-11")
            self.assertTrue(info["crashed"])
            self.assertEqual(info["subunit_assertions"], 1)
            rows, events, _, info = summarize(first, [second])
            self.assertEqual([r["result"] for r in rows], ["PASS", "PASS", "PENDING"])
            self.assertIn("YU_HIST|MONTH", events[1])
            self.assertEqual(info["front_pairs"], 1)
            self.assertFalse(info["crashed"])
            self.assertEqual(info["subunit_assertions"], 0)
            with self.assertRaises(ValueError):
                summarize(first, [second, second])
            (second / "expected.csv").write_text("incompatible")
            with self.assertRaises(ValueError):
                summarize(first, [second])

    def test_calendar_matches_regional_expectations(self):
        # Feed the same observational predicates to the offline model so an
        # incorrect date or misspelled trigger is visible before a long run.
        class Campaign(Timeline):
            def __init__(self):
                super().__init__()
                self.trees = {}

            def external(self, a, tag):
                if a.key == "load_focus_tree":
                    self.trees[tag] = a.scalar("tree")
                else:
                    super().external(a, tag)

            def test(self, n, tag):
                if n.key == "has_focus_tree":
                    return self.trees.get(tag) == n.value
                return super().test(n, tag)

        campaign = Campaign()
        for day, items in sorted(checks().items()):
            campaign.through(day.strftime("%Y.%m.%d"))
            for key, condition in items:
                if key.startswith("world_") or condition == LIVE:
                    continue
                with self.subTest(day=day, key=key):
                    root, errors = parse("limit = { " + condition.removeprefix(LIVE) + " }")
                    self.assertFalse(errors)
                    self.assertTrue(campaign.test(root.get("limit"), "USA"), condition)


if __name__ == "__main__":
    unittest.main()
