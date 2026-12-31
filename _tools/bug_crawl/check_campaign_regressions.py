"""Source checks for campaign schedules, faction transfers and scripted war outcomes.

Run from the repository root with python _tools/bug_crawl/check_campaign_regressions.py.
"""
from datetime import date, timedelta
import re
import unittest

from xref_check import MOD, parse, read_text


SKIP_FOLDERS = {
    "Need Fix", "FOR HOTFIX", "Trees for 0.35", "Old", "Coded",
    "NEP To Fix", "Need Finished", "USA 1980s", "New folder", "WIP",
}
ACTIVE_SCRIPT_DIRS = (
    "events",
    "common/decisions",
    "common/on_actions",
    "common/scripted_effects",
    "common/scripted_triggers",
    "common/national_focus",
    "common/characters",
    "history/countries",
)


def active_scripts():
    for folder in ACTIVE_SCRIPT_DIRS:
        for path in sorted((MOD / folder).rglob("*.txt")):
            if any(part in SKIP_FOLDERS for part in path.parts):
                continue
            rel = path.relative_to(MOD).as_posix()
            yield rel, script(rel)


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


class SettlementChecks(unittest.TestCase):
    def test_vietnam_decision_spending_on_reload(self):
        # Plan entries serialize 'decision' as a numeric ID that the loader rejects.
        for tag, plan, file, amount in (
            ("VIN", "VIN_Historical_1949_60", "indochina_communist", "60"),
            ("VIE", "VIE_Historical_1949_55", "VIE", "50"),
        ):
            with self.subTest(tag=tag):
                historical = script(f"common/ai_strategy_plans/{tag}_historical_strategy_plan.txt").get(plan)
                self.assertNotIn("pp_spend_amount", [s.scalar("type") for s in historical.getall("ai_strategy")])
                rule = script(f"common/ai_strategy/{file}.txt").get(f"{tag}_historical_decision_spending")
                self.assertEqual(rule.get("allowed").scalar("original_tag"), tag)
                self.assertEqual(rule.scalar("abort_when_not_enabled"), "yes")
                enable = rule.get("enable")
                self.assertEqual(enable.scalar("is_historical_focus_on"), "yes")
                cutoff = enable.get("NOT").get("date")
                self.assertEqual(cutoff.op, ">")
                self.assertEqual(day(cutoff.value), day(historical.get("abort").scalar("date")))
                if tag == "VIN":
                    self.assertEqual(enable.scalar("has_focus_tree"), "VIN_1950s")
                else:
                    options = enable.get("OR").getall("has_game_rule")
                    self.assertCountEqual([(n.scalar("rule"), n.scalar("option")) for n in options],
                                          [("VIE_ai_pm_selection", v) for v in ("DEFAULT", "VIE_AI_PMSEL_HISTORICAL")])
                spending, = rule.getall("ai_strategy")
                self.assertEqual(spending.scalar("type"), "pp_spend_amount")
                self.assertEqual(spending.scalar("id"), "decision")
                self.assertEqual(spending.scalar("value"), amount)

    def test_burma_struggle_army_has_unit_target(self):
        plan = script("common/ai_strategy_plans/BRM_strategy_plan.txt").get("BRM_struggle_army")
        army = setting(plan, "type", "build_army")
        self.assertEqual(army.scalar("id"), "infantry")
        self.assertEqual(army.scalar("value"), "100")

    def test_british_aircraft_upgrade_levels(self):
        # Over-limit variants can load at campaign start but fail on save reload.
        upgrades = script("common/units/equipment/upgrades/air_upgrades.txt").get("upgrades")
        history = script("history/countries/ENG - Britain.txt")
        variants = {v.scalar("name"): v for v in history.getall("create_equipment_variant")}
        for name in ("Spitfire Mk.21/22/24", "de Havilland Hornet", "Bristol Brigand"):
            levels = variants[name].get("upgrades")
            self.assertIsNotNone(levels, name)
            for key in ("plane_gun_upgrade", "plane_range_upgrade",
                        "plane_engine_upgrade", "plane_reliability_upgrade"):
                with self.subTest(variant=name, upgrade=key):
                    level = int(levels.scalar(key))
                    self.assertGreaterEqual(level, 0)
                    self.assertLessEqual(level, int(upgrades.get(key).scalar("max_level")))

    def test_prc_handover_is_limited_to_korean_states(self):
        events = script("events/prc.txt")
        for event_id, recipient, required, optional in (
            ("prc.2", "KOR", {745, 746, 747, 748}, set()),
            ("prc.3", "KPA", {750, 751, 752, 753, 754}, {525}),
        ):
            with self.subTest(event=event_id):
                event = setting(events, "id", event_id)
                trigger = event.get("trigger")
                self.assertEqual(trigger.scalar("tag"), "PRC")
                self.assertEqual(trigger.scalar("country_exists"), recipient)
                self.assertEqual({int(n.value) for n in trigger.getall("owns_state")}, required)
                for state in required:
                    self.assertEqual(trigger.get(str(state)).scalar("is_fully_controlled_by"), "PRC")
                give, keep = event.getall("option")
                transfers = [n for n in give.iter() if n.key == "transfer_state"]
                self.assertCountEqual([int(n.value) for n in transfers], required | optional)
                for transfer in transfers:
                    # Ownership can change while the event window is open.
                    self.assertEqual(transfer.parent.parent.key, recipient)
                    state = transfer.parent.get("limit").get(transfer.value)
                    self.assertEqual(state.scalar("is_owned_by"), "PRC")
                    self.assertEqual(state.scalar("is_fully_controlled_by"), "PRC")
                    (path,) = (MOD / "history/states").glob(f"{transfer.value}-*.txt")
                    history = script(path).get("state").get("history")
                    self.assertIn(recipient, [n.value for n in history.getall("add_core_of")])
                self.assertFalse(any(n.key == "transfer_state" for n in keep.iter()))
                self.assertEqual(keep.get("add_opinion_modifier").scalar("target"), recipient)

    def test_foreign_receipt_uses_the_borrowers_clamped_principal(self):
        income = script("common/scripted_effects/IncomeGenerator.txt").get("income_effect")
        payments = setting(income, "array", "debtPaymentArray")
        (credit,) = [n for n in payments.iter() if n.key == "var:debtOwnerArray^i"]
        capture = setting(payments, "cwic_principal_receipt", "debtPaymentArray^i")
        self.assertIs(capture.parent, credit.parent)
        self.assertLess(capture.line, credit.line)
        self.assertEqual(credit.get("add_to_variable").scalar("currentMoney"), "cwic_principal_receipt")
        self.assertFalse(any(n.value == "debtPaymentArray^i" for n in credit.iter()))
        bilateral = setting(payments, "cwic_credit_bilateral_loan_lender", "yes")
        self.assertEqual(bilateral.get("limit").get("check_variable").scalar("debtOwnerDomesticStatusArray^i"), "12")
        self.assertLess(bilateral.line, capture.line)
        self.assertLess(credit.line, credit.parent.parent.get("loan_payoff_change_to_liquidity").line)
        variables = {"debtPaymentArray^i": 100, "debtTotalsArray^i": 30, "currentMoney": 0}
        payment = credit.parent.parent
        for node in payment.children:
            if node.key == "if" and node.get("limit").get("check_variable"):
                check = node.get("limit").get("check_variable").children[0]
                if check.key == "debtPaymentArray^i" and check.op == ">" and variables[check.key] > variables[check.value]:
                    assignment = node.get("set_variable").children[0]
                    variables[assignment.key] = variables[assignment.value]
            elif node.key == "subtract_from_variable" and node.scalar("currentMoney"):
                debit = node.scalar("currentMoney")
                variables["currentMoney"] -= variables[debit]
                break
        borrower_debit = -variables["currentMoney"]
        receipt = capture.children[0]
        variables[receipt.key] = variables[receipt.value]
        lender_credit = variables[credit.get("add_to_variable").scalar("currentMoney")]
        self.assertEqual(borrower_debit, 30)
        self.assertEqual(lender_credit, 30)

    def test_1980_calendar_appointments_have_portraits(self):
        appointments = set()
        for path in (MOD / "common/scripted_effects").glob("CWIC_1980_calendar*.txt"):
            for event in script(path).iter():
                if event.key != "create_country_leader":
                    continue
                guard = event.parent.get("limit")
                if not guard or not any(n.key == "date" and n.value.startswith("1980.") for n in guard.iter()):
                    continue
                name = event.scalar("name")
                appointments.add(name)
                with self.subTest(leader=name):
                    self.assertTrue(event.scalar("picture"))
        self.assertTrue({"Ali Nasir Muhammad al-Hasni", "Georgios Rallis", "Arnaldo Forlani"} <= appointments)

    def test_sdi_final_report_is_terminal(self):
        monthly = script("common/on_actions/SDI_on_actions.txt").get("on_actions").get("on_monthly_USA").get("effect")
        report = setting(monthly, "set_country_flag", "SDI_final_focus_check")
        setbacks = next(n for n in monthly.iter() if n.key == "random_list")
        for node in (report, setbacks):
            guards = [n.get("limit") for n in [node, *node.ancestors()] if n.key == "if"]
            self.assertTrue(any(g.get("NOT") and g.get("NOT").scalar("has_country_flag") == "SDI_final_focus_check"
                                for g in guards))
        success = setting(monthly, "set_country_flag", "SDI_FINISHED")
        failure = setting(monthly, "set_country_flag", "SDI_project_failed")
        self.assertIs(success.parent, report)
        self.assertIs(failure.parent, report)
        self.assertEqual(success.scalar("clr_country_flag"), "SDI_project_failed")
        self.assertEqual(failure.scalar("clr_country_flag"), "SDI_FINISHED")
        self.assertEqual((success.scalar("country_event"), failure.scalar("country_event")), ("USA80.13", "USA80.14"))

    def test_trade_adjustment_preserves_daily_refresh_order(self):
        trade = script("common/scripted_effects/IC_Trade_Scripted_Effects.txt").get("cwic_update_trade_civ_neutrality")
        change = next(n for n in trade.iter() if n.key == "add_offsite_building")
        ratio = next(n for n in trade.iter() if n.key == "cwic_tn_fac")
        self.assertLess(change.line, ratio.line)
        self.assertEqual(ratio.get("divide").scalar("value"), "num_of_civilian_factories")
        self.assertEqual(ratio.get("divide").scalar("max"), "1")
        importer = setting(trade, "cwic_tn_cg_add", "0").parent
        net = importer.get("limit").get("check_variable").get("cwic_tn_net")
        self.assertEqual((net.op, net.value), (">", "0"))
        imported = trade.get("set_temp_variable").get("cwic_tn_used")
        self.assertEqual(imported.children[-1].key, "round")
        self.assertEqual(sum(n.key == "round" for n in imported.iter()), 1)
        self.assertTrue(any(n.key == "cwic_tn_civ_use" and n.value == "0" for n in importer.iter()))
        self.assertLess(ratio.line, setting(trade, "cwic_update_true_factory_display", "yes").line)


class CampaignChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pulse = script("common/scripted_effects/IC_scripted_effects.txt").get("ic_pulse")
        cls.usa = script("events/USA.txt")
        cls.iraq = script("common/scripted_effects/CWIC_1980_calendar_G_L.txt").get("cwic80_calendar_IRQ")
        cls.scripts = list(active_scripts())

    def test_1980_country_history_survives_startup(self):
        bridge = script("common/scripted_effects/CWIC_bookmark_bridge_effects.txt")
        cleanup = bridge.get("cwic_1980_start_cleanup").get("if")
        self.assertEqual(cleanup.get("limit").scalar("cwic_started_from_1980_bookmark"), "yes")
        countries = cleanup.get("every_country")
        repair = countries.get("cwic_repair_1980_focus_tree")
        fallback = countries.get("if")
        self.assertEqual(repair.value, "yes")
        self.assertLess(repair.line, fallback.line)
        self.assertEqual(fallback.get("limit").get("NOT").scalar("cwic_has_1980_era_focus_tree"), "yes")
        self.assertEqual(fallback.scalar("load_focus_tree"), "generic_focus_60")
        self.assertEqual(countries.get("else").scalar("cwic_1980_seed_focus_history"), "yes")

        # A country may load several trees in history. Only the last one at
        # the bookmark should be protected from the generic fallback.
        triggers = script("common/scripted_triggers/CWIC_bookmark_bridge_triggers.txt")
        allowed = triggers.get("cwic_has_1980_era_focus_tree").get("OR")
        tags = {n.value for n in allowed.getall("tag")}
        trees = {n.value for n in allowed.getall("has_focus_tree")}
        for rel, root in self.scripts:
            if not rel.startswith("history/countries/") or rel.split("/")[-1][:3] in tags:
                continue
            loads = [(day(block.key), n.line, n.value or n.scalar("tree"))
                     for block in root.children if re.fullmatch(r"\d+\.\d+\.\d+", block.key or "")
                     and date(1960, 1, 1) <= day(block.key) <= date(1980, 1, 1)
                     for n in block.getall("load_focus_tree")]
            if loads:
                self.assertIn(max(loads)[2], trees, rel)

    def test_1980_past_elections_are_recorded_without_rewards(self):
        trees = {tree.scalar("id"): {focus.scalar("id") for focus in tree.getall("focus")}
                 for rel, root in self.scripts if rel.startswith("common/national_focus/")
                 for tree in root.getall("focus_tree")}
        transitions = script("common/scripted_effects/CWIC_focus_tree_transitions.txt")
        seed = transitions.get("cwic_1980_seed_focus_history")
        recorded = {}
        for branch in seed.children:
            limit = branch.get("limit")
            tag, tree = limit.scalar("tag"), limit.scalar("has_focus_tree")
            self.assertEqual({n.key for n in branch.children}, {"limit", "unlock_national_focus"})
            recorded[tag] = {n.value for n in branch.getall("unlock_national_focus")}
            self.assertFalse(recorded[tag] - trees[tree], (tag, recorded[tag] - trees[tree]))
        self.assertIn("ENG_60s_Conservative_Victory_70", recorded["ENG"])
        self.assertIn("KOR_60s_The_Second_Korean_Republic", recorded["KOR"])
        self.assertIn("SAF_60s_Nasionale_Victory_1970", recorded["SAF"])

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

    def test_all_active_event_dispatches_match_definition(self):
        kinds = {"country_event", "news_event"}
        definitions = {}
        for rel, root in self.scripts:
            if not rel.startswith("events/"):
                continue
            for event in root.children:
                if event.key and event.key.endswith("_event") and event.scalar("id"):
                    kinds.add(event.key)
                    definitions.setdefault(event.scalar("id"), set()).add(event.key)
        mismatches = []
        for rel, root in self.scripts:
            if rel.startswith("common/characters/"):
                continue
            for node in root.iter():
                if node.key in kinds and node.parent is not root:
                    eid = node.value or node.scalar("id")
                    if eid and eid in definitions and node.key not in definitions[eid]:
                        mismatches.append((rel, node.line, node.key, eid, sorted(definitions[eid])))
        self.assertEqual(mismatches, [])

    def test_set_politics_and_leader_ideologies_are_valid(self):
        ideologies = script("common/ideologies/00_ideologies.txt").get("ideologies")
        valid_groups = {g.key for g in ideologies.children}
        valid_subtypes = {
            t.key
            for g in ideologies.children
            if g.get("types")
            for t in g.get("types").children
        }
        dynamic_scopes = {"FROM", "ROOT", "PREV", "THIS"}
        bad_ruling = []
        bad_subtypes = []
        for rel, root in self.scripts:
            for node in root.iter():
                if node.key == "set_politics":
                    rp = node.scalar("ruling_party")
                    if rp and rp not in valid_groups and not rp.startswith("var:") and rp not in dynamic_scopes:
                        bad_ruling.append((rel, node.line, rp))
                elif node.key in ("create_country_leader", "country_leader", "Country_leader"):
                    sub = node.scalar("ideology")
                    if sub and sub not in valid_subtypes:
                        bad_subtypes.append((rel, node.line, sub))
        self.assertEqual(bad_ruling, [])
        self.assertEqual(bad_subtypes, [])

    def test_all_active_script_dates_are_valid_calendar_dates(self):
        bad_dates = []
        for rel, root in self.scripts:
            for node in root.iter():
                values = []
                if node.key == "date" and node.value:
                    values.append(node.value)
                if rel.startswith("history/") and node.children is not None and node.key:
                    values.append(node.key)
                for value in values:
                    if re.fullmatch(r"\d+\.\d+\.\d+", value):
                        try:
                            day(value)
                        except ValueError as exc:
                            bad_dates.append((rel, node.line, value, str(exc)))
        self.assertEqual(bad_dates, [])

    def test_history_character_ops_have_recruited_characters(self):
        defined_chars = {
            ch.key
            for rel, root in self.scripts
            if rel.startswith("common/characters/")
            for blk in root.getall("characters")
            for ch in blk.children
        }
        ideologies = script("common/ideologies/00_ideologies.txt").get("ideologies")
        subtypes = {t.key for group in ideologies.children if group.get("types")
                    for t in group.get("types").children}
        unrecruited = []
        for rel, root in self.scripts:
            if not rel.startswith("history/countries/"):
                continue
            def effective_date(node):
                dates = [day(a.key) for a in node.ancestors()
                         if a.key and re.fullmatch(r"\d+\.\d+\.\d+", a.key)]
                return max(dates, default=date.min)

            available = {}
            for node in root.iter():
                if node.key == "recruit_character" and node.value:
                    cid = node.value
                elif node.key in defined_chars and node.scalar("set_nationality"):
                    cid = node.key
                else:
                    continue
                available[cid] = min(available.get(cid, date.max), effective_date(node))
            for node in root.iter():
                if node.key in ("set_portraits", "add_country_leader_role"):
                    cid = node.scalar("character")
                elif node.key == "promote_character":
                    cid = node.parent.key if node.value in subtypes else node.value
                else:
                    continue
                if cid and (cid not in defined_chars or available.get(cid, date.max) > effective_date(node)):
                    unrecruited.append((rel, node.line, node.key, cid))
        self.assertEqual(unrecruited, [])

        les = script("history/countries/LES - Lesotho.txt")
        les_recruits = [n.value for n in les.getall("recruit_character")]
        self.assertIn("LES_Letsie_III", les_recruits)
        self.assertIn("LES_Moshoeshoe_II", les_recruits)
        self.assertLess(les_recruits.index("LES_Letsie_III"), les_recruits.index("LES_Moshoeshoe_II"))

    def test_saga_policy_stepper_uses_defined_ideas(self):
        econ = script("common/ideas/_economic.txt").get("ideas")
        defined_saga = {
            idea.key
            for cat in econ.children
            for idea in cat.children
            if idea.key.startswith("policy_saga_temp_")
        }
        ladder = [f"policy_saga_temp_{s}" for s in ("0", "1", "2", "3", "4", "4a")]
        self.assertEqual(defined_saga, set(ladder))

        effects = script("common/scripted_effects/policy_focus_effects.txt")
        inc = effects.get("increase_saga_rights")
        red = effects.get("reduce_saga_rights")
        for fn in (inc, red):
            refs = [
                n.value
                for n in fn.iter()
                if n.key in ("has_idea", "add_ideas", "remove_ideas") and n.value
            ]
            self.assertTrue(set(refs) <= defined_saga, refs)
        inc_checks = [b.get("limit").scalar("has_idea") for b in inc.children if b.key in ("if", "else_if")]
        red_checks = [b.get("limit").scalar("has_idea") for b in red.children if b.key in ("if", "else_if")]
        self.assertEqual(inc_checks, ["policy_saga_temp_4", "policy_saga_temp_3", "policy_saga_temp_2", "policy_saga_temp_1", "policy_saga_temp_0"])
        self.assertEqual(red_checks, ["policy_saga_temp_4a", "policy_saga_temp_4", "policy_saga_temp_3", "policy_saga_temp_2", "policy_saga_temp_1"])
        for fn, step in ((inc, 1), (red, -1)):
            for branch in fn.children:
                if branch.key not in ("if", "else_if"):
                    continue
                source = branch.get("limit").scalar("has_idea")
                self.assertEqual(branch.scalar("remove_ideas"), source)
                self.assertEqual(branch.scalar("add_ideas"), ladder[ladder.index(source) + step])

    def test_no_capitalized_leader_role_keys_or_credit_effect_or_uncategorized_alert_sound(self):
        forbidden_keys = {"Promote_leader", "Country_leader", "Character", "Increase_credit_rating_progress"}
        found = [
            (rel, node.line, node.key)
            for rel, root in self.scripts
            for node in root.iter()
            if node.key in forbidden_keys
        ]
        self.assertEqual(found, [])

        sounds = read_text(MOD / "sound/cwic_soundeffects.asset")
        sounds = re.sub(r'"(?:[^"\\]|\\.)*"|#[^\n]*',
                        lambda match: "" if match.group().startswith("#") else match.group(), sounds)
        self.assertRegex(sounds, r'category\s*=\s*\{\s*name\s*=\s*"Effects"\s*soundeffects\s*=\s*\{[^}]*\balert_non_payed_license_sound\b')

    def test_chernobyl_calendar_windows_and_non1980_plant_holder_and_historical_ai(self):
        on_actions = script("common/on_actions/CWIC_chernobyl_calendar.txt").get("on_actions")
        effects_root = script("common/scripted_effects/CWIC_chernobyl_calendar.txt")

        def bounds_of(limit_node):
            lo, hi = None, None
            for ch in limit_node.children:
                if ch.key == "NOT":
                    for sub in ch.children:
                        if sub.key == "date" and sub.op == "<":
                            lo = day(sub.value)
                elif ch.key == "date" and ch.op == "<":
                    hi = day(ch.value)
            return lo, hi

        # Every outer on_daily_* date window must enclose every inner scripted-effect window it calls.
        called = {}
        for hook in on_actions.children:
            eff = hook.get("effect")
            if not eff:
                continue
            for blk in eff.getall("if"):
                lim = blk.get("limit")
                outer = bounds_of(lim)
                self.assertIsNotNone(outer[0], hook.key)
                self.assertIsNotNone(outer[1], hook.key)
                for ch in blk.children:
                    if ch.key != "limit" and ch.value == "yes":
                        called[ch.key] = outer
        self.assertTrue(called)
        for se_name, (outer_lo, outer_hi) in called.items():
            se = effects_root.get(se_name)
            self.assertIsNotNone(se, se_name)
            for blk in se.getall("if"):
                inner_lo, inner_hi = bounds_of(blk.get("limit"))
                self.assertGreaterEqual(inner_lo, outer_lo, f"{se_name} starts before outer hook")
                self.assertLessEqual(inner_hi, outer_hi, f"{se_name} ends after outer hook")

        # In non-1980 starts UKR is not released until 25 Dec 1991 (Soviet_End.1), so both SOV and UKR
        # aftermath calendars must dispatch cwic_chernobyl.14 (Feb 1991) and .16 (Oct 1991) to whoever
        # owns state 193 behind shared global replay flags, and .16 must propagate closure/repair flags
        # globally so UKR inherits them in .17 (1993) and .19 (1996).
        for se_name in ("cwic_chernobyl_aftermath_SOV", "cwic_chernobyl_aftermath_UKR"):
            se = effects_root.get(se_name)
            dispatched = {}
            for blk in se.getall("if"):
                eid = blk.scalar("country_event")
                if eid in ("cwic_chernobyl.14", "cwic_chernobyl.16"):
                    dispatched[eid] = blk
            self.assertEqual(set(dispatched), {"cwic_chernobyl.14", "cwic_chernobyl.16"}, se_name)
            for eid, blk in dispatched.items():
                suffix = eid.split(".")[1]
                flag = f"cwic80_seen_aftermath_{suffix}"
                lim = blk.get("limit")
                self.assertEqual(lim.scalar("owns_state"), "193", (se_name, eid))
                not_global = [
                    n.scalar("has_global_flag")
                    for n in lim.getall("NOT")
                    if n.scalar("has_global_flag")
                ]
                self.assertIn(flag, not_global, (se_name, eid))
                self.assertIn(flag, [n.value for n in blk.getall("set_global_flag")], (se_name, eid))

        aftermath_events = {
            ev.scalar("id"): ev
            for ev in script("events/CWIC_chernobyl_aftermath.txt").getall("country_event")
        }
        ev16_opts = aftermath_events["cwic_chernobyl.16"].getall("option")
        self.assertIn("cwic80_closure_vote", [n.value for n in ev16_opts[0].getall("set_global_flag")])
        self.assertIn("cwic80_unit2_repair", [n.value for n in ev16_opts[1].getall("set_global_flag")])
        ev17_text = read_text(MOD / "events/CWIC_chernobyl_aftermath.txt")
        self.assertIn("has_global_flag = cwic80_unit2_repair", ev17_text)
        self.assertIn("has_global_flag = cwic80_closure_vote", ev17_text)

        # Every multi-option event in cwic80_chernobyl.txt and CWIC_chernobyl_aftermath.txt must block
        # ahistorical options under non-1980 Historical AI Focuses as well as 1980 cwic80_historical_ai.
        base_events = {
            ev.scalar("id"): ev
            for ev in script("events/cwic80_chernobyl.txt").getall("country_event")
        }
        for eid, ev in sorted({**base_events, **aftermath_events}.items()):
            opts = ev.getall("option")
            if len(opts) <= 1:
                continue
            for opt in opts[1:]:
                chance = opt.get("ai_chance")
                self.assertIsNotNone(chance, (eid, opt.scalar("name")))
                has_non1980_guard = False
                for mod in chance.getall("modifier"):
                    if mod.scalar("factor") == "0" and mod.scalar("is_historical_focus_on") == "yes":
                        nots = [n.scalar("cwic_started_from_1980_bookmark") for n in mod.getall("NOT")]
                        if "yes" in nots:
                            has_non1980_guard = True
                self.assertTrue(has_non1980_guard, f"{eid} {opt.scalar('name')} missing non-1980 historical AI guard")


if __name__ == "__main__":
    unittest.main()
