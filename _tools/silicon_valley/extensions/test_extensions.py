"""Offline acceptance tests. Run with python -B -m unittest discover -s _tools/silicon_valley/extensions."""
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arcs
import build
import companies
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
            self.assertEqual(b.vars["USA_sv_landed"], 29)     # a late start counts the cards it already had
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


class Companies(unittest.TestCase):
    """What the board does to the companies of the Finance tab."""
    @staticmethod
    def presence(b, company):
        return b.vars.get(f"corp_{company}_presence_electronics", 0)

    def test_the_founding_days_are_those_of_the_company_list(self):
        rows = {}
        for line in (script.HERE.parents[1] / "companies/companies.csv").read_text(encoding="utf-8").splitlines()[1:]:
            fields = line.split(",")
            rows[fields[0]] = (fields[2], fields[4])
        for company, day in companies.FOUNDED.items():
            self.assertEqual(rows[company], ("electronics", "" if company == "hp" else day), company)
        for firms in (companies.OTHERS, *companies.BLOC_FIRMS.values()):
            for company in firms:
                self.assertEqual(rows[company][0], "electronics", company)

    def test_a_company_begins_on_its_day_and_grown_in_a_late_bookmark(self):
        b = Campaign()
        for company, day in companies.FOUNDED.items():
            year, month, dom = map(int, day.split("."))
            if year > 1949:
                b.advance(f"{year - 1}.12.31")
                self.assertEqual(self.presence(b, company), 0, company)
            b.advance(f"{year + 1}.1.1")
            self.assertEqual(self.presence(b, company), 1, company)
            self.assertGreaterEqual(b.gvars[f"CWIC_CORP_{company}_cash"], 2)
        late = Campaign("1980.1.1").advance("1980.2.2")
        self.assertEqual([self.presence(late, company) for company in ("hp", "texas_instruments", "dec", "intel")], [3] * 4)
        self.assertEqual([self.presence(late, company) for company in ("microsoft", "apple")], [1, 1])

    def test_a_presence_the_game_has_set_is_left_alone_and_a_loss_is_not_made_good(self):
        b = Campaign()
        b.vars["corp_hp_presence_electronics"] = 2.0
        b.advance("1952.1.1")
        self.assertEqual(self.presence(b, "hp"), 2)
        del b.vars["corp_texas_instruments_presence_electronics"]       # nationalized
        b.advance("1953.1.1")
        self.assertEqual(self.presence(b, "texas_instruments"), 0)

    def test_each_suit_and_the_breakup_count_once(self):
        b = Campaign().advance("1953.1.1")
        for flag_name, company in (("ibm", "ibm"), ("att", "att"), ("ms", "microsoft")):
            b.flags[f"USA_sv_{flag_name}_suit"] = None
            for _ in range(3):
                b.run_effect("USA_sv_companies_monthly")
            self.assertEqual(b.gvars[f"CWIC_CORP_{company}_shock_timer"], companies.SHOCK, company)
        b.gvars["CWIC_CORP_att_cash"] = 10.0
        b.vars["USA_sv_bell_status"] = 2.0
        for _ in range(3):
            b.run_effect("USA_sv_companies_monthly")
        self.assertEqual(b.gvars["CWIC_CORP_att_cash"], 5)

    def test_a_suit_a_bookmark_begins_with_is_old_news(self):
        b = Campaign("1980.1.1").advance("1981.1.1")
        self.assertIn("USA_sv_ibm_suit", b.flags)
        self.assertNotIn("CWIC_CORP_ibm_shock_timer", b.gvars)
        b = Campaign("1990.1.1").advance("1990.3.1")
        self.assertEqual(b.vars["USA_sv_bell_status"], 2)
        self.assertNotIn("CWIC_CORP_att_cash", b.gvars)

    def test_a_share_is_worth_cash_once_a_year(self):
        b = Campaign("1980.1.1").advance("1980.12.31")
        before = b.gvars.copy()
        self.assertNotIn("CWIC_CORP_ibm_cash", before)      # nothing in a campaign's first year
        b.vars["USA_sv_co_year"] = 1979.0
        for _ in range(2):
            b.run_effect("USA_sv_companies_monthly")
        for bloc, firms in companies.BLOC_FIRMS.items():
            for company in firms:
                name = f"CWIC_CORP_{company}_cash"
                self.assertAlmostEqual(b.gvars[name] - before.get(name, 0), b.vars["USA_sv_share_" + bloc] / 100, delta=0.002, msg=company)

    def test_nothing_happens_without_the_board_or_the_economy(self):
        for rules in (OFF, {"CWIC_economy": "DISABLED"}):
            b = Campaign("1980.1.1", rules=rules).advance("1983.1.1")
            self.assertFalse([name for name in b.gvars if name.startswith("CWIC_CORP_")])
            self.assertFalse([name for name in b.vars if name.startswith("corp_")])


class Stories(unittest.TestCase):
    """The pages about the people: the record's answer is neutral, the other changes the person."""
    PAGES = load("arcs")
    NEEDS = {5: {}, 6: {}, 7: {}, 8: {}, 9: {}, 17: {"USA_sv_ms_dom": 60.0}, 20: {}, 10: {"USA_sv_prog_sematech": 1.0}, 11: {}, 12: {"flag": "USA_sv_att_suit"},
             13: {"flag": "USA_sv_att_suit"}, 15: {"USA_sv_person_jobs_status": 5.0}, 18: {"USA_sv_ans_10": 1.0}}

    def on_the_day(self, page, answer=None, ai=False):
        """The board as it is seated the day before, on the page's day, with what the page needs."""
        year, month, day = sim.as_date(page["date"])
        b = Campaign(f"{year}.{month}.{day}", ai=ai, answers={f"USA_SVH.{page['id']}": answer} if answer else None)
        needs = dict(self.NEEDS.get(page["id"], {}))
        if "flag" in needs:
            b.flags[needs.pop("flag")] = None
        b.vars.update(needs, USA_sv_attention=3.0)
        return b

    def read(self, b):
        """Let the day pass that a page is sent ahead."""
        b.queue = [(min(day, b.today), *rest) for day, *rest in b.queue]
        b.drain()

    def test_every_page_with_a_need_is_covered_here(self):
        self.assertEqual({page["id"] for page in self.PAGES if "needs" in page}, set(self.NEEDS))
        self.assertEqual([page["id"] for page in self.PAGES], list(range(1, len(self.PAGES) + 1)))

    def test_both_answers_of_every_page(self):
        for page in self.PAGES:
            other, value = page["other"], f"USA_sv_arc_{page['id']}"
            for number, letter in ((1, "a"), (2, "b")):
                b = self.on_the_day(page, letter)
                self.assertEqual(b.vars.get(value, 0), 0, page["id"])
                before = b.vars.copy()
                b.run_effect("USA_sv_stories")
                self.read(b)
                self.assertEqual([entry[1:] for entry in b.log if entry[1].startswith("USA_SVH")], [(f"USA_SVH.{page['id']}", letter)])
                self.assertEqual(b.vars[value], number)
                self.assertEqual(b.select(f"USA_sv_person_{page['person']}_line"), f"{value}_line_{letter}")
                moved = {k for k, v in b.vars.items() if v != before.get(k, 0)}
                if number == 1:
                    self.assertEqual(moved, {value}, page["id"])
                    continue
                self.assertEqual(before["USA_sv_attention"] - b.vars["USA_sv_attention"], other.get("attention", 0))
                self.assertEqual(b.vars["USA_sv_ext_path_" + other["path"]], 2)
                self.assertEqual({k for k in moved if "_ext_path_" in k}, {"USA_sv_ext_path_" + other["path"]})
                for bloc in BLOCS:
                    self.assertEqual(b.vars["USA_sv_stand_" + bloc] - before["USA_sv_stand_" + bloc], other.get("standing", {}).get(bloc, 0))
                after = b.vars.copy()
                b.run_effect("USA_sv_stories")
                b.run_effect(f"{value}_answer_1")
                b.run_effect(f"{value}_answer_2")
                self.assertEqual(b.vars, after)
                self.assertFalse(b.queue)

    def test_the_other_answer_changes_what_the_person_adds(self):
        people = {p["id"]: p for p in PEOPLE}
        for page in self.PAGES:
            other, person = page["other"], people[page["person"]]
            added = {}
            for letter in "ab":
                b = self.on_the_day(page, letter)
                b.vars["USA_sv_capital"] = 20.0 if "secure" in other else 60.0
                b.run_effect("USA_sv_stories")
                self.read(b)
                b.run_effect("USA_sv_refresh_people")
                added[letter] = {meter: b.vars["USA_sv_people_" + meter] for meter in METERS}
                if "until" in other:
                    year, month, day = sim.as_date(other["until"])
                    for when_, status in ((sim.as_date(f"{year - 1}.12.31") if (month, day) == (1, 1) else (year, month, day - 1), 1),
                                          ((year, month, day), 2)):
                        b.date = when_
                        if sim.as_date(person["until"]) <= when_ or letter == "b":
                            b.run_effect("USA_sv_refresh_people")
                            self.assertEqual(b.vars[f"USA_sv_person_{person['id']}_status"], status if letter == "b" else 2, (page["id"], letter, when_))
            change = {meter: added["b"][meter] - added["a"][meter] for meter in METERS if added["b"][meter] != added["a"][meter]}
            expected = {}
            if other.get("gift") == 2 or other.get("next"):
                expected = {person["meter"]: 1}
            elif other.get("gift") == 0:
                expected = {person["meter"]: -1, other["instead"]: 1}
            elif "secure" in other:
                expected = {"valley": 2, "capital": 1}      # Noyce and Grove, and Moore
            elif sim.as_date(person["until"]) <= sim.as_date(page["date"]):
                expected = {person["meter"]: 1}
            self.assertEqual(change, expected, page["id"])

    def test_a_later_answer_after_an_earlier_one(self):
        """What the person adds, and what the page says of it, follow from both answers."""
        rows = {page["id"]: page for page in self.PAGES}
        for early, late, adds, not_adds, said in ((5, 7, ("talent", 1), "demand", 1), (19, 20, ("valley", 2), "talent", 1),
                                                  (16, 17, ("ms", 2), "openness", 1), (3, 4, ("openness", 1), "demand", None)):
            person = rows[late]["person"]
            b = self.on_the_day(rows[late], "b")
            b.vars[f"USA_sv_arc_{early}"] = 2.0
            b.vars["USA_sv_arc_gift_" + person] = rows[early]["other"]["gift"] - 1.0
            if said is not None:
                self.assertEqual(b.select(f"USA_sv_arc_{late}_does"), f"USA_sv_arc_{late}_does_{said}")
            b.run_effect("USA_sv_refresh_people")
            others = {meter: b.vars["USA_sv_people_" + meter] for meter in METERS}
            mine = {"valley": 0, "talent": 0, "demand": 0, "openness": 0, "ms": 0}
            mine.update({5: {}, 19: {"talent": 1}, 16: {"ms": 2}, 3: {"demand": 2}}[early])      # before the later answer
            b.run_effect("USA_sv_stories")
            self.read(b)
            now = {meter: b.vars["USA_sv_people_" + meter] - others[meter] + mine.get(meter, 0) for meter in METERS}
            self.assertEqual(now[adds[0]], adds[1], late)
            self.assertEqual(now[not_adds], 0, late)

    def test_no_attention_no_other_answer(self):
        page = self.PAGES[0]
        b = self.on_the_day(page, "b")
        b.vars["USA_sv_attention"] = 0.0
        b.run_effect("USA_sv_stories")
        with self.assertRaises(sim.SimError):
            self.read(b)

    def test_a_page_whose_moment_did_not_come_is_passed_over(self):
        for page in self.PAGES:
            if "needs" not in page:
                continue
            b = self.on_the_day(page)
            b.flags.pop("USA_sv_att_suit", None)
            b.flags.pop("USA_sv_prog_done_sematech", None)
            b.flags["USA_sv_ext_law_arpa_failed"] = None
            b.vars.update(USA_sv_prog_sematech=0.0, USA_sv_bell_status=2.0, USA_sv_person_jobs_status=1.0, USA_sv_ans_10=3.0,
                          USA_sv_crisis_eight=3.0, USA_sv_ms_dom=10.0, USA_sv_lv_export=0.0)
            b.run_effect("USA_sv_stories")
            self.assertEqual(b.vars[f"USA_sv_arc_{page['id']}"], 3)
            self.assertFalse(b.queue)

    def test_an_ai_country_takes_the_records_answers_without_a_page(self):
        b = Campaign().advance("2005.1.1")
        for page in self.PAGES:
            self.assertEqual(b.vars[f"USA_sv_arc_{page['id']}"], 1, page["id"])
        self.assertFalse([entry for entry in b.log if entry[1].startswith("USA_SVH")])
        self.assertFalse([k for k, v in b.vars.items() if k.startswith("USA_sv_arc_gift_") and v])

    def test_a_player_gets_each_page_once(self):
        b = Campaign(ai=False).advance("2005.1.1")
        sent = [entry[1] for entry in b.log if entry[1].startswith("USA_SVH")]
        self.assertEqual(len(sent), len(set(sent)))
        self.assertGreaterEqual(len(sent), len(self.PAGES) - len(self.NEEDS))

    def test_a_late_bookmark_and_an_old_save_begin_after_the_past_pages(self):
        for old in (False, True):
            b = Campaign("1980.1.1", ai=False)
            if old:
                for name in [name for name in b.vars if name.startswith("USA_sv_arc_")]:
                    del b.vars[name]
                b.flags.pop("USA_sv_stories_ready")
            b.advance("1980.4.1")
            for page in self.PAGES:
                self.assertEqual(b.vars.get(f"USA_sv_arc_{page['id']}", 0), 1 if sim.as_date(page["date"]) < (1980, 1, 1) else 0, page["id"])
            self.assertFalse([entry for entry in b.log if entry[1].startswith("USA_SVH")])

    def test_jobs_comes_back(self):
        b = Campaign("1980.1.1").advance("1986.1.1")
        self.assertEqual(b.select("USA_sv_person_jobs_line"), "USA_sv_arc_15_line_a")
        b.advance("1998.1.1")
        self.assertEqual(b.select("USA_sv_person_jobs_line"), "USA_sv_arc_after_jobs_1")
        b.gflags["cwic_pc_timeline_apple_leap"] = None      # he never left
        self.assertNotEqual(b.select("USA_sv_person_jobs_line"), "USA_sv_arc_after_jobs_1")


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
