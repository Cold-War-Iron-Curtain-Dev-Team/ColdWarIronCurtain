"""Offline acceptance tests. Run with python -B -m unittest discover -s _tools/silicon_valley/extensions."""
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build
import congress
import industry
import script
import washington
from script import BLOCS, METERS, MOD, PREFIX, load, read
from simulation import Campaign, sim

FORKS, PEOPLE, BILLS = map(load, ("forks", "people", "bills"))
OFF = {"USA_SV_BOARD_MODE": "USA_SV_BOARD_OFF"}


def align(b, bloc, amount=80, share=20):
    b.vars["USA_sv_share_" + bloc] = share
    b.vars["USA_sv_stand_" + bloc] = amount
    b.run_effect("USA_sv_bloc_states")


def cast(b, token, house, senate):
    b.start_vote(token)
    b.vars.update(supseat=house, supseat_sen=senate)
    b.end_vote(token)


class Package(unittest.TestCase):
    def test_the_hand_kept_files_still_call_the_generated_scripts(self):
        self.assertEqual(build.hooks(), [])

    def test_a_lost_hook_is_named(self):
        """Each kind of line a merge could drop is missed by name."""
        lines = {congress.HOUSE: congress.PRESSURE, congress.QUEUE: "activate_decision = USA_sv_Chip_Protection_Act",
                 congress.TOKENS: "USA_CONGRESS_SHORT_USA_sv_Chip_Protection_Act\n", washington.EVENTS: "desc = USA_sv_ext_sd5_desc",
                 script.ENGINE: "USA_sv_extensions_monthly = yes"}
        for name, line in lines.items():
            def without(path, name=name, line=line):
                text = read(path)
                self.assertTrue(path != name or line in text, name)
                return text.replace(line, "", 1) if path == name else text
            with mock.patch.object(script, "read", without), mock.patch.object(congress, "read", without), \
                    mock.patch.object(washington, "read", without):
                problems = build.hooks()
            self.assertTrue(problems, name)
            self.assertTrue(all(problem.startswith(name) for problem in problems), problems)

    def test_files_references_and_text(self):
        keys, selectors, refs, functions = set(), set(), set(), set()
        for path, source, encoding in build.targets():
            if path.suffix == ".yml":
                self.assertEqual(encoding, "utf-8-sig")
                self.assertTrue(source.startswith("l_english:\n"))
                for line in source.splitlines()[1:]:
                    m = re.fullmatch(r' ([\w.]+):0 "(.+)"', line)
                    self.assertIsNotNone(m, line)
                    self.assertNotIn(m[1], keys)
                    keys.add(m[1])
                    functions.update(re.findall(r"\[(\w+)\]", m[2]))
                    refs.update(re.findall(r"\$([\w.]+)\$", m[2]))
                continue
            for kind, _, item in sim.parse(source):
                if kind == "defined_text":
                    name = sim.first(item, "name")
                    self.assertNotIn(name, selectors)
                    selectors.add(name)
                    for row in sim.every(item, "text"):
                        key = sim.first(row, "localization_key")
                        if key.startswith("GFX_"):
                            self.assertIn(key, read("interface/Comecon.gfx"))
                        else:
                            refs.add(key)
                if kind == "country_event":
                    refs.update((sim.first(item, "title"), sim.first(item, "desc")))
                    for option in sim.every(item, "option"):
                        refs.update((sim.first(option, "name"), sim.first(option, "custom_effect_tooltip")))
        ours = {path.name for path, _, _ in build.targets()}
        for p in (MOD / "localisation/english").glob(PREFIX + "*yml"):
            if p.name in ours:
                continue
            upstream = set(re.findall(r"(?m)^\s*([\w.]+):", p.read_text(encoding="utf-8-sig")))
            self.assertFalse(upstream & keys)
            refs -= upstream
        self.assertFalse(refs - keys)
        self.assertFalse(functions - selectors)
        for p in PEOPLE + FORKS:
            self.assertTrue(p["source"].startswith("https://"))
            self.assertTrue(p["note"])

    def test_bindings_resolve(self):
        ui, b = build.bindings(), Campaign()
        self.assertEqual((len(ui["people"]), len(ui["docket"]), len(ui["decisions"])), (20, 19, 6))
        for row in ui["firms"]:
            self.assertIn(row["click"], b.effects)
            self.assertIn(row["click_enabled"], b.triggers)
        for name in re.findall(r"\[(\w+)\]", str(ui)):
            self.assertTrue(b.select(name))

    def test_a_campaign_begun_before_these_modules_is_seated_by_the_pulse(self):
        b = Campaign(start="1980.1.1", startup=False)
        b.flags["USA_sv_initialized"] = None
        b.run_effect("USA_sv_extensions_monthly")
        self.assertIn("USA_sv_people_ready", b.flags)
        self.assertIn("USA_sv_washington_ready", b.flags)
        self.assertEqual(b.vars["USA_sv_fork_unix"], 1)

    def test_historical_bookmarks(self):
        for start, count in (("1949.5.23", 29), ("1980.1.1", 15)):
            b = Campaign(start)
            if count == 15:
                self.assertEqual([b.vars.get("USA_sv_fork_" + f["key"], 0) for f in FORKS], [1, 1, 0, 0, 0, 0])
                self.assertTrue(all("USA_sv_ext_law_" + law["id"] + "_passed" in b.flags
                                    for law in BILLS if law.get("before_1980")))
                self.assertNotIn("USA_sv_ext_law_bayh_passed", b.flags)
                self.assertFalse(b.log)
            def check_month(board):
                for meter in METERS:
                    self.assertLessEqual(abs(board.vars.get("USA_sv_ext_target_" + meter, 0)), 6)
                    self.assertTrue(0 <= board.vars["USA_sv_" + meter] <= 100)
                self.assertAlmostEqual(sum(board.vars["USA_sv_share_" + k] for k in BLOCS), 100, delta=0.01)
            b.monthly_hook = check_month
            if start == "1949.5.23":
                for cutoff in ("1960.1.1", "1975.6.1", "1979.12.31", "1984.1.1", "1995.1.1"):    # the engine's seats
                    day = ".".join(map(str, sim.next_day(sim.as_date(cutoff))))
                    b.advance(day)
                    seat = Campaign(day)
                    for meter in METERS + ("ms_dom",):
                        name = "USA_sv_" + meter
                        self.assertAlmostEqual(b.vars[name], seat.vars[name], delta=0.01, msg=(day, name))
                    if day == "1980.1.1":
                        for name in ("USA_sv_fork_unix", "USA_sv_fork_alto",
                                     "USA_sv_firms_openness", "USA_sv_firms_talent", "USA_sv_firms_valley"):
                            self.assertEqual(b.vars[name], seat.vars[name], name)
            b.advance("2005.1.1")
            self.assertEqual(b.vars["USA_sv_landed"], count)
            self.assertEqual(b.vars["USA_sv_lost"], 0)
            self.assertTrue(all(b.vars["USA_sv_fork_" + f["key"]] == 1 for f in FORKS))
            self.assertFalse(any(event.startswith("USA_SVF.") for _, event, _ in b.log))
            self.assertTrue(all(ans == "a" for _, event, ans in b.log if event.startswith("USA_SV.")))
            # What the firms did anyway moves no path.
            self.assertFalse([k for k, v in b.vars.items() if k.startswith("USA_sv_ext_path_") and v])

    def test_rule_off(self):
        b = Campaign("1980.1.1", rules=OFF, ai=False).advance("1986.1.1")
        for name in ("extensions_init", "extensions_monthly", "president_attention", "call_bell"):
            b.run_effect("USA_sv_" + name)
        cast(b, "Establish_ARPA", 250, 65)
        self.assertFalse(any(k.startswith("USA_sv_") for k in set(b.flags) | set(b.vars)))
        self.assertFalse(b.log)


class Industry(unittest.TestCase):
    def test_each_career_and_its_expiry(self):
        b = Campaign()
        for p in PEOPLE:
            name = "USA_sv_person_" + p["id"]
            b.date = sim.as_date(p["from"])
            b.vars["USA_sv_capital"] = 45
            b.run_effect("USA_sv_refresh_people")
            self.assertEqual(b.vars[name + "_status"], 1, name)
            self.assertGreater(b.vars["USA_sv_people_" + p["meter"]], 0)
            self.assertEqual(b.select(name + "_state"), "USA_sv_person_status_1")
            self.assertEqual(b.select(name + "_portrait"), "GFX_Comecon_leader_unknown")
            b.date = sim.as_date(p["until"])
            b.run_effect("USA_sv_refresh_people")
            self.assertEqual(b.vars[name + "_status"], 6 if p["id"] == "thacker" else 2, name)

    def test_timeline_jobs_and_funding(self):
        for flag, expected in (("historical", (5, 1)), ("apple_leap", (1, 1)),
                               ("soviet_surge", (5, 1)), ("macrosoft", (5, 5))):
            b = Campaign("1980.1.1")
            b.gflags["cwic_pc_timeline_" + flag] = None
            for year, status in zip((1986, 1998), expected):
                b.date = (year, 1, 1)
                b.run_effect("USA_sv_refresh_people")
                self.assertEqual(b.vars["USA_sv_person_jobs_status"], status)
            self.assertEqual(list(b.gflags), ["cwic_pc_timeline_" + flag])
        b.date = (1970, 1, 1)
        b.vars["USA_sv_capital"] = 15
        b.run_effect("USA_sv_refresh_people")
        self.assertEqual(b.vars["USA_sv_person_noyce_status"], 4)
        self.assertEqual(b.vars["USA_sv_person_moore_status"], 4)

    def test_a_past_career_stays_past(self):
        b = Campaign()
        b.date = (2003, 1, 1)
        b.vars.update(USA_sv_capital=15, USA_sv_bell_status=2)
        b.flags["USA_sv_ext_law_arpa_failed"] = None
        b.run_effect("USA_sv_refresh_people")
        for p in PEOPLE:
            if p["id"] in ("noyce", "moore", "grove", "debutts", "licklider"):
                self.assertLess(sim.as_date(p["until"]), b.date)
                self.assertEqual(b.vars["USA_sv_person_" + p["id"] + "_status"], 2, p["id"])

    def test_two_choices_at_every_fork_and_no_replay(self):
        for f in FORKS:
            key, bloc = f["key"], f["bloc"]
            ev = f"USA_SVF.{f['id']}"
            for n, answer in enumerate("ab", 1):
                b = Campaign(f["date"], ai=False, answers={ev: answer})
                align(b, bloc)
                path = "USA_sv_ext_path_" + f["choices"][n-1]["path"]
                before = b.vars.get(path, 0)
                b.run_effect("USA_sv_firm_decisions")
                b.run_effect("USA_sv_firm_decisions")
                b.drain()
                self.assertEqual(b.log, [(b.date, ev, answer)])
                self.assertEqual(b.vars["USA_sv_fork_" + key], n)
                self.assertEqual(b.vars["USA_sv_stand_" + bloc], 83 if n == 1 else 77)
                self.assertEqual(b.vars.get(path, 0), before + industry.PATH_POINTS[n-1])
                old = b.vars.copy()
                b.run_effect(f"USA_sv_resolve_{key}_{3-n}")
                b.run_effect("USA_sv_firm_decisions")
                b.run_effect("USA_sv_extensions_init")
                self.assertEqual(b.vars, old)
                self.assertFalse(b.queue)

    def test_no_intervention_when_captured_hostile_or_unaligned(self):
        for amount, share in ((-60, 15), (80, 65), (50, 10)):
            b = Campaign(FORKS[0]["date"], ai=False)
            align(b, "bell", amount, share)
            b.run_effect("USA_sv_firm_decisions")
            self.assertIn(b.vars["USA_sv_fork_unix"], (1, 2))
            self.assertFalse(b.queue)

    def test_market_weight_actually_changes_choice(self):
        # The same draw with a strong vs. weak market must cross two different thresholds.
        for openness, outcome in ((80, 1), (20, 2)):
            b = Campaign(FORKS[0]["date"], historical=False, seed=5)
            b.vars["USA_sv_openness"] = openness
            b.run_effect("USA_sv_firm_decisions")
            self.assertEqual(b.vars["USA_sv_fork_unix"], outcome)
