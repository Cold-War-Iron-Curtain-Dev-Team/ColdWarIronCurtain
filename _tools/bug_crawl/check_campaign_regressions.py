"""Source checks for campaign schedules, faction transfers and scripted war outcomes.

Run from the repository root with python _tools/bug_crawl/check_campaign_regressions.py.
"""
from datetime import date, timedelta
import unittest

from xref_check import MOD, parse, read_text


def script(path):
    root, errors = parse(read_text(MOD / path))
    if errors:
        raise ValueError(f"{path}: {errors}")
    return root


def day(value):
    return date(*map(int, value.split(".")))


def window(*guards):
    """Intersect direct strict date bounds on a pulse and any event triggers."""
    dates = [d for guard in guards for d in guard.getall("date")]
    lower = max(day(d.value) for d in dates if d.op == ">")
    upper = min(day(d.value) for d in dates if d.op == "<")
    return lower + timedelta(days=1), upper


def setting(root, key, value):
    (match,) = [n for n in root.iter() if n.key == key and n.value == value]
    return match.parent


class CampaignChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pulse = script("common/scripted_effects/IC_scripted_effects.txt").get("ic_pulse")
        cls.usa = script("events/USA.txt")
        cls.iraq = script("common/scripted_effects/CWIC_1980_calendar_G_L.txt").get("cwic80_calendar_IRQ")

    def test_valid_dates_and_nonempty_windows(self):
        for name, root in (("ic_pulse", self.pulse), ("USA", self.usa)):
            for guard in root.iter():
                bounds = guard.getall("date")
                if not bounds:
                    continue
                with self.subTest(source=name, line=guard.line):
                    for bound in bounds:
                        day(bound.value)
                    if guard.key in ("limit", "trigger", "AND") and {d.op for d in bounds} == {"<", ">"}:
                        first, stop = window(guard)
                        self.assertLess(first, stop)

    def test_both_nominations_reachable_on_every_monthly_pulse_offset(self):
        events = {e.scalar("id"): e for e in self.usa.getall("country_event")}
        for year in range(1952, 2017, 4):
            with self.subTest(year=year):
                dem = {1952: "usa.1000", 1956: "usa.1956"}.get(year, f"usa.{year}1")
                gop = "usa.1001" if year == 1952 else f"usa.{year}2"
                dispatch = setting(self.pulse, "country_event", dem)
                self.assertIn(gop, [n.value for n in dispatch.getall("country_event")])
                first, stop = window(dispatch.get("limit"), events[dem].get("trigger"), events[gop].get("trigger"))
                self.assertEqual(first.year, year)
                self.assertGreaterEqual((stop - first).days, 31)

    def test_event_dispatch_matches_definition(self):
        kinds = {"news_event", "country_event"}
        targets = {}
        for src in (self.pulse.parent, self.usa, self.iraq.parent,
                    script("common/decisions/Angola_Decisions.txt"), script("common/on_actions/wars_on_actions.txt"),
                    script("events/Biafra.txt"), script("events/SovietUnion_Focus_Events.txt")):
            for call in src.iter():
                if call.key in kinds and call.parent is not src:
                    event = call.value or call.scalar("id")
                    targets.setdefault(event, set()).add(call.key)
        definitions = {}
        for path in (MOD / "events").glob("*.txt"):
            for event in script(path).children:
                if event.key in kinds and event.scalar("id") in targets:
                    definitions.setdefault(event.scalar("id"), set()).add(event.key)
        for event, callers in targets.items():
            with self.subTest(event=event):
                self.assertEqual(callers, definitions.get(event))

    def test_japanese_treaty_outcomes(self):
        events = script("events/JAP_Event.txt")
        routes = [n for n in self.pulse.iter() if n.key in {"country_event", "news_event"}
                  and n.scalar("id") in {"jap_yoshida.12", "jap_yoshida.13", "jap_yoshida.15"}]
        self.assertEqual([n.parent.key for n in routes], ["if", "else_if", "else_if"])
        for route, focus in zip(routes, ("JAP_Early_Peace", "JAP_Overall_Peace", "JAP_Peace_Deal_Break_Down")):
            event = next(e for e in events.getall(route.key) if e.scalar("id") == route.scalar("id"))
            self.assertIn(focus, [x.value for x in event.iter() if x.key == "complete_national_focus"])
            self.assertEqual(route.parent.scalar("clr_country_flag"), "JAP_Peace_Deal_Mission_done")
            bounds = [check.children[0] for check in route.parent.get("limit").getall("check_variable")]
            self.assertTrue(bounds and all(bound.op == ">" for bound in bounds))
            self.assertLess(sum(float(bound.value) for bound in bounds), 1)

    def test_benin_declaration_preserves_the_war(self):
        category = script("common/decisions/Angola_Decisions.txt").get("biafra_war_categorty")
        flag = category.get("Secure_Our_Independence_BFR").get("activation").get("NGA").scalar("has_country_flag")
        declaration = category.get("Establish_the_Republic_of_Benin").get("complete_effect")
        self.assertEqual(declaration.scalar("news_event"), "BFR.106")
        self.assertNotIn(flag, [n.value for n in declaration.iter() if n.key == "clr_country_flag"])
        self.assertNotIn("biafra_war", [n.value for n in self.pulse.iter() if n.key == "has_country_flag"])

    def test_nigerian_news_and_mozambique_outbreak(self):
        report = setting(self.pulse, "news_event", "nga60.76")
        first, stop = window(report.get("limit"))
        self.assertGreaterEqual((stop - first).days, 31)
        flag = report.scalar("set_country_flag")
        self.assertTrue(flag)
        self.assertEqual(report.get("limit").get("NOT").scalar("has_country_flag"), flag)
        outbreak = setting(script("events/Mozambique.txt"), "id", "MZB.1")
        self.assertIn("MZB.2", [n.value for n in outbreak.iter() if n.key == "news_event"])
        self.assertNotIn("MZB.2", [n.value for n in self.pulse.iter()])

    def test_lagos_and_delta_have_distinct_effects(self):
        benin = setting(self.pulse, "country_event", "BFR.105")
        self.assertEqual(benin.get("limit").get("1403").scalar("is_fully_controlled_by"), "BFR")
        self.assertEqual(benin.get("limit").get("NOT").scalar("country_exists"), "BNN")
        joint = setting(self.pulse, "country_event", "BFR.103")
        self.assertEqual(joint.parent.get("limit").scalar("controls_province"), "2050")
        self.assertEqual(joint.get("limit").get("BNN").scalar("is_subject_of"), "BFR")
        self.assertEqual(joint.get("limit").get("1011").scalar("is_fully_controlled_by"), "BFR")
        self.assertEqual(joint.parent.get("else").scalar("cwic_biafra_secure_independence"), "yes")
        scripts = self.pulse.parent
        self.assertEqual(scripts.get("cwic_biafra_secure_independence").scalar("cwic_biafra_end_war"), "yes")
        self.assertEqual(scripts.get("cwic_biafra_end_war").get("NGA").scalar("clr_country_flag"), "biafran_war")

    def test_invasion_guards_respect_diplomacy(self):
        historical = setting(self.iraq, "set_country_flag", "cwic80_seen_iran_iraq").get("limit")
        legacy = setting(self.pulse, "news_event", "Iranian_Iraq_War.4").get("limit")
        self.assertEqual(historical.scalar("is_ai"), "yes")
        self.assertEqual(historical.get("PER").scalar("is_ai"), "yes")
        self.assertEqual(legacy.scalar("has_country_flag"), "IRAN_IRAQ_WAR_PREP")
        for guard in (historical, legacy):
            self.assertEqual(guard.scalar("country_exists"), "PER")
            excluded = {n.key for negation in guard.getall("NOT") for n in negation.iter() if n.value == "PER"}
            self.assertTrue({"has_war_with", "has_war_together_with", "is_in_faction_with",
                             "has_truce_with", "has_non_aggression_pact_with"} <= excluded)

    def test_anderson_tickets_match_ruling_party(self):
        groups = script("common/ideologies/00_ideologies.txt").get("ideologies")
        for ticket, party in (("ind", "centrist"), ("gop", "conservative")):
            option = setting(self.usa, "set_global_flag", f"anderson_{ticket}_80")
            self.assertEqual(option.get("set_politics").scalar("ruling_party"), party)
            leader = option.get("create_country_leader")
            self.assertIsNotNone(groups.get(party).get("types").get(leader.scalar("ideology")))

    def test_kashgar_reset_is_once_only(self):
        guard = setting(self.pulse, "has_global_flag", "Kashgar_Pass_VPs_Reset")
        self.assertEqual(guard.key, "NOT")
        reset = guard.parent.parent
        self.assertEqual(reset.scalar("set_global_flag"), "Kashgar_Pass_VPs_Reset")
        self.assertEqual({n.scalar("province") for n in reset.getall("set_victory_points")},
                         {"13994", "14003", "14001"})

    def test_warsaw_conversion_targets_marked_member(self):
        events = script("events/SovietUnion_Focus_Events.txt")
        conversion = setting(events, "id", "sov.2000").get("immediate")
        marker = conversion.get("every_faction_member").scalar("set_country_flag")
        loop = conversion.get("every_country")
        self.assertEqual(loop.get("limit").scalar("has_country_flag"), marker)
        self.assertEqual(loop.get("ROOT").scalar("add_to_faction"), "PREV")
        self.assertEqual(loop.scalar("clr_country_flag"), marker)

    def test_historical_ceasefire_requires_the_original_war(self):
        invasion = setting(self.iraq, "set_country_flag", "cwic80_seen_iran_iraq")
        peace = setting(self.iraq, "set_country_flag", "cwic80_seen_iran_iraq_ceasefire")
        self.assertEqual(invasion.get("declare_war_on").scalar("target"), "PER")
        self.assertEqual(peace.scalar("white_peace"), "PER")
        active = invasion.scalar("set_global_flag")
        self.assertEqual(peace.get("limit").scalar("has_global_flag"), active)
        self.assertEqual(peace.get("limit").scalar("has_war_with"), "PER")
        self.assertEqual(peace.scalar("clr_global_flag"), active)
        early = next(n for n in self.iraq.getall("if") if n.scalar("clr_global_flag") == active)
        self.assertEqual(early.get("limit").get("NOT").scalar("has_war_with"), "PER")

    def test_legacy_capitulations_require_the_active_mission(self):
        wars = script("common/on_actions/wars_on_actions.txt").get("on_actions").get("on_capitulation")
        for event, scope in (("Iranian_Iraq_War.7", "ROOT"), ("Iranian_Iraq_War.8", "FROM")):
            resolution = setting(wars, "news_event", event)
            iraq = resolution.get("limit").get(scope)
            self.assertEqual(iraq.scalar("has_active_mission"), "The_Iranian_Iraqi_War")
            self.assertEqual(resolution.scalar("set_global_flag"), "Iran_Iraq_war_ended")

    def test_legacy_mission_requires_explicit_activation(self):
        category = script("common/decisions/Angola_Decisions.txt").get("Iran_Iraq_War_decision_category")
        mission = category.get("The_Iranian_Iraqi_War")
        self.assertIsNotNone(mission.get("activation"))
        self.assertEqual(mission.get("activation").scalar("always"), "no")
        events = script("events/Iranian_Revolution.txt")
        declaration = setting(events, "id", "Iranian_Iraq_War.4")
        start = setting(declaration, "activate_mission", mission.key)
        self.assertEqual(start.get("limit").scalar("tag"), "IRQ")
        self.assertEqual(start.get("declare_war_on").scalar("target"), "PER")

    def test_legacy_mission_expires_on_peace(self):
        category = script("common/decisions/Angola_Decisions.txt").get("Iran_Iraq_War_decision_category")
        mission = category.get("The_Iranian_Iraqi_War")
        self.assertIsNotNone(mission.get("cancel_trigger"))
        self.assertEqual(mission.get("cancel_trigger").get("NOT").scalar("has_war_with"), "PER")
        for outcome in ("timeout_effect", "cancel_effect"):
            self.assertEqual(mission.get(outcome).scalar("set_global_flag"), "Iran_Iraq_war_ended")


if __name__ == "__main__":
    unittest.main()
