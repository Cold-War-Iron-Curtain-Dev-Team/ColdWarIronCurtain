"""Regression tests for the Solidarity and succession scripts. No running game required."""
from collections import Counter
from datetime import date, timedelta
import re
import unittest

from check_scripts import MOD, parse, read_text


def script(path):
    root, errors = parse(read_text(MOD / path))
    if errors:
        raise ValueError((path, errors))
    return root


conditions = script("common/scripted_triggers/CWIC_Soviet_Collapse_triggers.txt")
pulse = script("common/scripted_effects/CWIC_Soviet_Collapse_effects.txt")
appointments = script("common/scripted_effects/CWIC_Soviet_Succession.txt")
poland = script("common/scripted_effects/CWIC_1980_calendar_M_R.txt").get("cwic80_calendar_POL")
moscow = script("common/scripted_effects/CWIC_1980_calendar_SOV.txt").get("cwic80_calendar_SOV")
events = {}
for filename in ("CWIC_Soviet_Collapse", "CWIC_Reform_1989", "SovietUnion_Historical_Events", "SOV_Sherbitskiy", "SOV_Andropov_Events"):
    for event in script(f"events/{filename}.txt").children:
        if event.key in ("country_event", "news_event"):
            eid = event.scalar("id")
            if eid in events:
                raise ValueError(f"Duplicate {eid}")
            events[eid] = event


def active(guard, *, flags=(), strength=40, allied=True, communist=True,
           leader="Mikhail Gorbachev", tree="", day="1989-02-06", tag="SOV"):
    """Evaluate only the conditions used here. Fail on unrecognized script."""
    def test(n):
        k = n.key
        if k in ("AND", "limit", "trigger", "POL", "SOV", "DDR", "BUL"):
            return all(test(child) for child in n.children)
        if k == "OR":
            return any(test(child) for child in n.children)
        if k == "NOT":
            return not any(test(child) for child in n.children)
        if k == "date" and n.op == "<":
            return date.fromisoformat(day) < date(*map(int, n.value.split(".")))
        if k == "tag":
            return tag == n.value
        if k == "country_exists":
            return n.value in ("POL", "SOV", "DDR", "WGR", "AUS", "BUL")
        if k == "has_war_with":
            return False
        if k == "owns_state":
            return tag == "DDR" and n.value == "744"
        if k == "has_country_leader":
            return n.scalar("name") == leader
        if k == "has_focus_tree":
            return n.value == tree
        if k == "is_in_faction_with":
            return allied and n.value == "SOV"
        if k == "is_subject_of":
            return False
        if k == "has_government":
            return communist == (n.value == "communism")
        if k in ("has_country_flag", "has_global_flag"):
            return n.value in flags
        if k == "check_variable":
            v = n.get("global.cwic_solidarity")
            if v and v.op == ">":
                return strength > float(v.value)
        if conditions.get(k):
            return all(test(c) for c in conditions.get(k).children) == (n.value == "yes")
        raise ValueError(f"Unknown condition {k} at {n.line}")
    return all(test(n) for n in guard.children)


def option(eid, key):
    return next(o for o in events[eid].getall("option") if o.scalar("name").endswith("."+key))


def guard_for(root, key, value):
    hits = [node.parent.get("limit") for node in root.iter() if node.key == key and node.value == value]
    if len(hits) != 1 or hits[0] is None:
        raise ValueError((key, value, len(hits)))
    return hits[0]


class Transition(unittest.TestCase):
    def test_strength(self):
        agreement = next(n.parent for n in pulse.iter()
                         if n.key == "set_global_flag" and n.value == "CWIC_solidarity_born")
        nobel = next(n.parent for n in pulse.iter() if n.key == "add_to_variable"
                     and n.scalar("global.cwic_solidarity") == "5")
        def change(node):
            return int(node.get("add_to_variable").scalar("global.cwic_solidarity"))
        before = change(agreement) + change(option("cwic_collapse.3","a")) + change(nobel)
        self.assertEqual(before, 35)
        self.assertEqual(before + change(option("cwic_collapse.7","a")), 40)
        weak = before + change(option("cwic_collapse.7","b"))
        self.assertEqual(weak, 20)
        self.assertEqual(weak + change(pulse.get("increase_solidarity_modifier").get("if")), 30)

    def test_round_table(self):
        ready = {"CWIC_solidarity_born", "CWIC_martial_law_done"}
        guard = conditions.get("CWIC_poland_can_negotiate")
        for strength in (0, 20, 29, 30, 35, 40, 100):
            self.assertEqual(active(guard, flags=ready, strength=strength), strength >= 30)
        for stop in ("Solidarity_Crushed", "CWIC_collapse_halted", "cwic_pol_veto",
                     "cwic_pol_contacts_refused", "cwic_pol_reply_pending", "cwic_pol_strikes_debated",
                     "CWIC_round_table_opened", "CWIC_poland_free", "cwic_collapse_rt_cooldown"):
            self.assertFalse(active(guard, flags=ready | {stop}), stop)
        self.assertFalse(active(guard, flags=ready, communist=False))
        romanov = "Grigory Romanov"
        self.assertFalse(active(guard, flags=ready, leader=romanov))
        self.assertTrue(active(guard, flags=ready, leader=romanov, allied=False))
        consent = ready | {"cwic_pol_strikes_debated","cwic_pol_contacts_open","cwic_pol_local_guarantee"}
        self.assertTrue(active(guard, flags=consent, leader=romanov))
        opening = conditions.get("CWIC_eastern_opening")
        self.assertFalse(active(opening, flags=consent))
        self.assertTrue(active(opening, flags=consent | {"CWIC_poland_free"}))
        self.assertFalse(active(opening, flags=consent | {"CWIC_poland_free"}, leader=romanov))
        for caller in ("cwic_collapse_monthly_pulse", "cwic_collapse_waiter_tick"):
            self.assertTrue(any(n.key == "CWIC_poland_can_negotiate" for n in pulse.get(caller).iter()))

    def test_transfers(self):
        for n, current, flags, when in (
            (16, "Edward Gierek", {"CWIC_solidarity_born"}, "1980-09-06"),
            (17, "Stanisław Kania", {"CWIC_solidarity_born"}, "1981-10-18"),
            (18, "Tadeusz Mazowiecki", {"CWIC_poland_free"}, "1990-12-22"),
        ):
            eid = f"cwic_collapse.{n}"
            for guard in (events[eid].get("trigger"), guard_for(poland,"country_event",eid)):
                ctx = dict(tag="POL", day=when)
                self.assertTrue(active(guard, leader=current, flags=flags, **ctx))
                self.assertFalse(active(guard, leader=current, flags=(), **ctx))
                self.assertFalse(active(guard, leader="Wojciech Jaruzelski", flags=flags, **ctx))
        hooks = script("common/on_actions/CWIC_Soviet_Collapse_on_actions.txt").get("on_actions")
        long_start = hooks.get("on_monthly_POL")
        self.assertTrue(any(n.key == "cwic_started_from_1949_bookmark" for n in long_start.iter()))
        self.assertEqual({n.scalar("id"): n.scalar("days") for n in long_start.iter() if n.key == "country_event"},
                         {"cwic_collapse.16":"5", "cwic_collapse.17":"17", "cwic_collapse.18":"21"})

    def test_succession(self):
        for n, leader, day, seen in ((4, "Leonid Brezhnev", "1982-11-12", "cwic80_seen_succession_4"),
                                     (6, "Yuri Andropov", "1984-02-13", "cwic80_seen_succession_6"),
                                     (7, "Konstantin Chernenko", "1985-03-11", "cwic80_seen_succession_7")):
            eid = f"soviet_leader_change.{n}"
            scheduled = guard_for(moscow, "country_event", eid)
            for guard in (scheduled, events[eid].get("trigger")):
                self.assertTrue(active(guard, day=day, leader=leader))
                self.assertFalse(active(guard, day=day, leader="Grigory Romanov"))
                if n == 4:
                    self.assertFalse(active(guard, day=day, leader=leader, flags={"cwic_brezhnev_survived"}))
                    self.assertFalse(active(guard, day=day, leader=leader, tree="SOV_Brezhev_live_more"))
            self.assertFalse(active(scheduled, day=day, leader=leader, flags={seen}))
        for k, surname in (("a2","Gorbachev"),("b2","Romanov")):
            effect = "cwic_seat_"+surname.lower()
            self.assertEqual(option("soviet_leader_change.7",k).scalar(effect), "yes")
            self.assertEqual(option("soviet_leader_change.6",surname.lower()).scalar(effect), "yes")
            self.assertTrue(appointments.get(effect).get("create_country_leader").scalar("name").endswith(surname))
        for file, focus, flag, eid in (
            ("SOV_Brezhnev_live","SOV_brezhnev_resignation","cwic_brezhnev_handover","brezhnev_last_year.2"),
            ("SOV_Andropov","SOV_Address_Andropov_Failing_Health","cwic_andropov_agenda","SOV_AND.24")
        ):
            tree = script(f"common/national_focus/{file}.txt").get("focus_tree")
            reward = next(n for n in tree.getall("focus") if n.scalar("id") == focus).get("completion_reward")
            for route in (reward, pulse.get("cwic_collapse_monthly_pulse")):
                guard = guard_for(route,"country_event",eid)
                self.assertTrue(any(n.value == flag and n.parent.key == "NOT" for n in guard.iter()))
                self.assertEqual(guard.parent.scalar("set_country_flag"),flag)

    def test_waiter(self):
        monthly = pulse.get("cwic_collapse_monthly_pulse")
        tick = pulse.get("cwic_collapse_waiter_tick")
        waiting = conditions.get("CWIC_collapse_anything_waiting")
        for stage, when, eid, flags in (
            ("tashkent", date(1982, 3, 25), "soviet_leader_change.3", {"CWIC_collapse_halted"}),
            ("plenum", date(1982, 11, 12), "brezhnev_last_year.1", {"cwic_brezhnev_survived"}),
            ("strikes", date(1988, 8, 31), "cwic_collapse.8", {"CWIC_solidarity_born", "CWIC_martial_law_done"}),
        ):
            flag = "cwic_collapse_wait_" + stage
            arm = guard_for(monthly, "set_global_flag", flag)
            context = dict(leader="Leonid Brezhnev", flags=flags)
            self.assertTrue(active(arm, day=when.replace(day=1).isoformat(), **context))
            self.assertFalse(active(arm, day=(when.replace(day=1) - timedelta(days=1)).isoformat(), **context))
            self.assertTrue(active(waiting, flags={flag}))
            dispatch = guard_for(tick, "clr_global_flag", flag)
            self.assertFalse(active(dispatch, day=(when - timedelta(days=1)).isoformat(), flags={flag}))
            self.assertFalse(active(dispatch, day=when.isoformat()))
            self.assertTrue(active(dispatch, day=when.isoformat(), flags={flag}))
            self.assertEqual([n.value for n in dispatch.parent.iter() if n.key == "country_event"], [eid])
        self.assertFalse(active(guard_for(monthly, "set_global_flag", "cwic_collapse_wait_plenum"),
                                day="1982-11-01", leader="Leonid Brezhnev", flags={"SOV_brezhnev_death_pending"}))

    def test_deputy(self):
        for choice, deputy, rival in (("a", "gorbachev", "romanov"), ("b", "romanov", "gorbachev")):
            endorsement = option("SOV_AND.24", choice).scalar("set_country_flag")
            candidate = option("soviet_leader_change.6", deputy)
            self.assertTrue(active(candidate.get("trigger"), flags={endorsement}))
            self.assertFalse(active(candidate.get("trigger")))
            self.assertFalse(active(option("soviet_leader_change.6", rival).get("trigger"), flags={endorsement}))
            self.assertEqual(candidate.scalar("add_stability"), "-0.04")
            for name, amount in ((deputy, "25"), (rival, "-25")):
                reward = appointments.get("cwic_seat_" + name)
                self.assertTrue(active(guard_for(reward, "add_political_power", amount), flags={endorsement}))
        self.assertEqual(appointments.get("cwic_seat_romanov").scalar("clr_country_flag"), "CWIC_soviet_reformer")

    def test_writing(self):
        keys = Counter()
        for name in ("CWIC_Poland_Succession","CWIC_Soviet_Collapse"):
            file = MOD / "localisation/english" / (name+"_l_english.yml")
            self.assertTrue(file.read_bytes().startswith(b"\xef\xbb\xbf"))
            for line in read_text(file).splitlines()[1:]:
                if line.strip() and not line.strip().startswith("#"):
                    hit = re.fullmatch(r'\s+([^:\s]+):\d* "(.+)"\s*', line)
                    self.assertIsNotNone(hit,line)
                    keys[hit[1]] += 1
        for eid in ("SOV_AND.24","SOV_AND.26","brezhnev_last_year.1","brezhnev_last_year.2",
                    *(f"cwic_collapse.{n}" for n in (1,3,5,6,7,8,9,10,11,13,16,17,18,19))):
            event = events[eid]
            for item in event.iter():
                if item.key in ("title","desc","text","name","custom_effect_tooltip") and item.value:
                    if item.key == "name" and item.parent.key != "option":
                        continue
                    self.assertEqual(keys[item.value],1,item.value)
        for decision in script("common/decisions/CWIC_Solidarity.txt").get("cwic_pol_solidarity").children:
            self.assertEqual(keys[decision.key],1)
            self.assertEqual(keys[decision.key+"_desc"],1)


if __name__ == "__main__":
    unittest.main()
