"""Offline acceptance tests. Run with python -B -m unittest discover -s _tools/silicon_valley/extensions."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build
import congress
import industry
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
    def test_combined_overlay_is_current_and_applicable(self):
        for rel, source in build.targets().items():
            self.assertEqual((build.stage("both") / rel).read_text(encoding="utf-8"), source, rel)
        for mode in build.MODES:
            changes = build.targets(mode)["integration.patch"]
            subprocess.run(["git", "apply", "--check", "-"], input=changes.encode("utf-8"),
                           cwd=MOD.parent, check=True, capture_output=True)
            self.assertNotIn("USA_Silicon_Valley_Events.txt", changes)
            self.assertNotIn("CWIC_Tech_Alt_History", changes)
            self.assertNotIn("common/national_focus", changes)

    def test_install_patch_in_disposable_copy(self):
        for mode in build.MODES:
            files, edits = build.compose(mode)
            with tempfile.TemporaryDirectory(prefix="cwic-sv-") as root:
                base = Path(root) / MOD.name
                for name in edits:
                    path = base / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    # Match the LF content in Git even on a CRLF checkout.
                    path.write_bytes((MOD / name).read_bytes().replace(b"\r\n", b"\n"))
                patch = build.patch(edits).encode("utf-8")
                subprocess.run(["git", "apply", "-"], cwd=root, input=patch, check=True)
                for name, source in edits.items():
                    self.assertEqual((base / name).read_text(encoding="utf-8-sig"), source, name)
                for name, source in files.items():
                    path = base / name
                    self.assertFalse(path.exists())
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(source.encode("utf-8"))
                    if name.endswith(".txt"):
                        sim.parse_file(path)
                    else:
                        self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_files_references_and_text(self):
        files, changes = build.compose()
        keys, selectors, refs, functions = set(), set(), set(), set()
        for name, source in files.items():
            if name.endswith(".yml"):
                self.assertTrue(source.startswith("\ufeffl_english:\n"))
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
        for p in (MOD / "localisation/english").glob(PREFIX + "*yml"):
            upstream = set(re.findall(r"(?m)^\s*([\w.]+):", p.read_text(encoding="utf-8-sig")))
            self.assertFalse(upstream & keys)
            refs -= upstream
        self.assertFalse(refs - keys)
        self.assertFalse(functions - selectors)
        for name, source in changes.items():
            if name != congress.TOKENS:
                sim.parse(source)
        for p in PEOPLE + FORKS:
            self.assertTrue(p["source"].startswith("https://"))
            self.assertTrue(p["note"])

    def test_bindings_resolve_in_each_package(self):
        for mode in build.MODES:
            ui, b = build.bindings(mode), Campaign(mode=mode)
            self.assertEqual(len(ui.get("people", [])), 0 if mode == "washington" else 20)
            self.assertEqual(len(ui.get("docket", [])), 0 if mode == "people" else 19)
            for row in ui.get("firms", []):
                self.assertIn(row["click"], b.effects)
                self.assertIn(row["click_enabled"], b.triggers)
            for name in re.findall(r"\[(\w+)\]", str(ui)):
                self.assertIn(name, b.selectors)
                self.assertTrue(b.select(name))

    def test_independent_installs(self):
        for mode in ("people", "washington"):
            b = Campaign(mode=mode, start="1980.1.1").advance("1980.3.2")
            self.assertEqual("USA_sv_people_ready" in b.flags, mode == "people")
            self.assertEqual("USA_sv_washington_ready" in b.flags, mode == "washington")
            self.assertEqual(bool(b.votes), mode == "washington")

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
                for cutoff in industry.TIERS:
                    day = ".".join(map(str, sim.next_day(sim.as_date(cutoff))))
                    b.advance(day)
                    seat = Campaign(day)
                    for meter in METERS + ("ms_dom",):
                        name = "USA_sv_" + meter
                        self.assertAlmostEqual(b.vars[name], seat.vars[name], delta=0.01, msg=(day, name))
                    if day == "1980.1.1":
                        for name in ("USA_sv_fork_unix", "USA_sv_fork_alto", "USA_sv_ext_path_open",
                                     "USA_sv_firms_openness", "USA_sv_firms_talent", "USA_sv_firms_valley"):
                            self.assertEqual(b.vars[name], seat.vars[name], name)
            b.advance("2005.1.1")
            self.assertEqual(b.vars["USA_sv_landed"], count)
            self.assertEqual(b.vars["USA_sv_lost"], 0)
            self.assertTrue(all(b.vars["USA_sv_fork_" + f["key"]] == 1 for f in FORKS))
            self.assertFalse(any(event.startswith("USA_SVF.") for _, event, _ in b.log))
            self.assertTrue(all(ans == "a" for _, event, ans in b.log if event.startswith("USA_SV.")))
            self.assertEqual(b.vars["USA_sv_ext_path_open"], 10)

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
                self.assertEqual(b.vars[path], before + 2)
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
