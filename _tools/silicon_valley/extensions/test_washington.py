"""Vote thresholds, queue order, lobbying and the presidential hooks."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_extensions import BILLS, Campaign, align, cast, load, sim
from script import BLOCS


class Votes(unittest.TestCase):
    def test_pass_house_defeat_senate_defeat(self):
        for short_house, short_senate, result in ((0, 0, 1), (1, 0, 2), (0, 1, 2)):
            b = Campaign()
            for bill in BILLS:
                # The 1965 immigration bill sets its own thresholds in both chambers.
                required = (218, 50) if bill["id"] == "immigration" else (217, 49)
                house, senate = required[0] - short_house, required[1] - short_senate
                with self.subTest(bill=bill["id"], house=house, senate=senate):
                    key = "USA_sv_ext_law_" + bill["id"]
                    metric = "USA_sv_laws_" + bill["meter"]
                    before = b.vars.get(metric, 0)
                    cast(b, bill["token"], house, senate)
                    self.assertEqual(b.vars["usa_last_bill_result"], result)
                    self.assertEqual(b.select(key + "_state"), "USA_sv_ext_vote_" + str(result + 2))
                    self.assertEqual(b.vars[metric], before + (1 if result == 1 else -1))
                    self.assertNotIn("law_passing", b.flags)
                    self.assertNotIn("usa_current_legislation", b.vars)
                    self.assertEqual(b.vars["supseat"], 0)
                    b.flags["law_passing"] = None
                    old = b.vars.copy()
                    b.run_effect("USA_sv_record_bill_result")
                    self.assertEqual(old, b.vars)
                    del b.flags["law_passing"]
            self.assertEqual(len(set(b.arrays["usa_introduced_congress_bills"])), 19)
            self.assertEqual(b.stats["us_congress.100" if result == 1 else "parliament.1"], 19)

    def test_queue_and_cooldown(self):
        b = Campaign("1984.10.1")
        first, second = [r["token"] for r in BILLS if "law" in r]
        start = "USA_start_next_congress_bill"
        b.run_effect(start)
        self.assertFalse(b.votes)
        b.advance("1984.11.1")
        self.assertEqual(b.select("USA_sv_ext_law_ncra_state"), "USA_sv_ext_vote_1")
        b.run_effect(start)
        self.assertEqual(b.votes, {first: b.today + 50})
        self.assertEqual(b.vars["usa_vote_deadline"], b.today + 50)
        b.vars.update(supseat=300, supseat_sen=76)
        b.advance("1984.12.1")
        self.assertEqual(b.select("USA_sv_ext_law_scpa_state"), "USA_sv_ext_vote_1")
        b.run_effect(start)
        self.assertEqual(set(b.votes), {first})
        b.advance("1984.12.21")
        self.assertEqual(b.vars["usa_last_bill_result"], 1)
        b.run_effect(start)
        self.assertEqual(set(b.votes), {second})
        b.vars.update(supseat=216, supseat_sen=70)
        b.advance("1985.2.9")
        self.assertEqual(b.vars["usa_last_bill_result"], 2)
        b.run_effect(start)
        self.assertFalse(b.votes)
        self.assertEqual(b.arrays["usa_introduced_congress_bills"], [sim.congress_tokens()["token:" + k] for k in (first, second)])

    def test_19_stakes_and_pressure(self):
        b = Campaign(ai=False)
        for law in BILLS:
            b.vars["usa_current_legislation"] = sim.congress_tokens()["token:" + law["token"]]
            for bloc in BLOCS:
                for standing in (-75, 0, 75):
                    align(b, bloc, standing)
                    b.vars["bipartisan_value"] = 0.55
                    b.run_effect("USA_sv_bill_pressure")
                    change = 0.02 * standing / 75 if bloc in law["blocs"] else 0
                    self.assertAlmostEqual(b.vars["bipartisan_value"], 0.55 + change, msg=(law, bloc))
                align(b, bloc, 0)

    def test_favour_cost_and_guard(self):
        b = Campaign(ai=False)
        for bloc in ("bell", "ibm", "valley"):
            align(b, bloc, 85)
        b.start_vote("Establish_Nasa")
        self.assertEqual(b.vars["supseat"], 257)  # 435 * (0.55 + 0.04)
        b.run_effect("USA_sv_call_ibm")
        self.assertEqual(b.vars["USA_sv_stand_ibm"], 85)
        b.vars["supseat"] = 170
        initial = b.political_power
        for bloc in ("bell", "ibm", "ibm"):
            b.run_effect("USA_sv_call_" + bloc)
        self.assertEqual(b.vars["supseat"], 192)
        self.assertEqual(b.vars["usa_vote_house_needed"], 25)
        self.assertEqual(b.vars["USA_sv_stand_ibm"], 70)
        self.assertEqual(b.vars["USA_sv_stand_bell"], 85)
        self.assertEqual(b.political_power, initial)
        b.end_vote("Establish_Nasa")
        b.run_effect("USA_sv_call_valley")
        self.assertEqual(b.vars["supseat"], 0)
        b.start_vote("The_Anti_Merger_Act")
        b.vars["supseat"] = 190
        b.run_effect("USA_sv_call_ibm")
        self.assertEqual(b.vars["supseat"], 212)
        self.assertEqual(b.vars["USA_sv_stand_ibm"], 55)

    def test_existing_law_evidence_and_telecom(self):
        b = Campaign(start="1996.1.1", startup=False)
        b.ideas.add("Bayh_Dole_Act_idea")
        b.arrays["usa_introduced_congress_bills"] = [sim.congress_tokens()["token:Computer_Security_Act_Vote"]]
        b.on("on_startup")
        self.assertEqual(b.select("USA_sv_ext_law_bayh_state"), "USA_sv_ext_vote_3")
        self.assertEqual(b.select("USA_sv_ext_law_security_state"), "USA_sv_ext_vote_5")
        b.flags["USA90_telecom_act_passed"] = None
        for _ in range(2):
            b.run_effect("USA_sv_extensions_monthly")
        self.assertEqual(b.vars["USA_sv_laws_openness"], 1)
        self.assertEqual(b.select("USA_sv_ext_law_telecom_state"), "USA_sv_ext_vote_3")

    def test_telecom_vote_and_event_count_once(self):
        for order in (("vote", "event"), ("event", "vote")):
            b = Campaign(start="1996.1.1", ai=False)
            # The historical event counts toward The Open Valley, the bill toward The Baby Bills: whichever is first.
            points = lambda: [b.vars.get("USA_sv_ext_path_" + p, 0) for p in ("open", "bills")]
            before, path = b.vars.get("USA_sv_laws_openness", 0), points()
            path[0 if order[0] == "event" else 1] += 1
            for way in order:
                if way == "vote":
                    b.start_vote("Telecom_Deregulation_Act_Vote")
                    b.vars["supseat"] = 435
                    b.vars["usa_vote_house_needed"] = 0
                    b.end_vote("Telecom_Deregulation_Act_Vote")
                    self.assertEqual(b.vars["usa_last_bill_result"], 1)
                else:
                    b.flags["USA90_telecom_act_passed"] = None
                b.run_effect("USA_sv_washington_monthly")
                self.assertEqual(b.vars["USA_sv_laws_openness"], before + 1, order)
                self.assertEqual(points(), path, order)


class Washington(unittest.TestCase):
    def test_all_21_variants(self):
        b = Campaign()
        for row in load("presidents")["pages"]:
            key = "USA_sv_ext_" + row["key"]
            b.leader = "Independent"
            for gov, party in (("Social_Democratic", "democrat"), ("conservative", "republican"),
                               ("nationalist", "outsider"), ("centrist", "outsider")):
                b.government = gov
                self.assertEqual(b.select(key + "_context"), key + "_" + party)
            if "leader" in row:
                b.leader = load("presidents")["leaders"][row["leader"]][0]
                self.assertEqual(b.select(key + "_context"), key + "_named")
        for alias in ("George H.W. Bush", "George H. W. Bush"):
            b.leader = alias
            self.assertTrue(b.test(b.triggers["USA_sv_president_bush41"], {}))
            self.assertFalse(b.test(b.triggers["USA_sv_president_bush43"], {}))

    def test_attention_and_read_only_meters(self):
        for leader, apollo, war, delta in (("John F. Kennedy", True, False, 1), ("Lyndon B. Johnson", False, False, 0),
                                           ("Lyndon B. Johnson", True, True, 0), ("Bill Clinton", False, False, 1),
                                           ("Jimmy Carter", False, True, -1)):
            b = Campaign(leader=leader)
            b.war = war
            if apollo:
                b.vars["USA_sv_apollo_active"] = 1
            b.vars["USA_sv_attention"] = 3
            b.run_effect("USA_sv_president_attention")
            self.assertEqual(b.vars["USA_sv_attention"], 3)     # nothing in the campaign's first year
            b.vars["USA_sv_ext_attention_year"] -= 1
            for _ in range(2):
                b.run_effect("USA_sv_president_attention")
            self.assertEqual(b.vars["USA_sv_ext_attention_delta"], delta)
            self.assertEqual(b.vars["USA_sv_attention"], 3 + delta)
        full = Campaign(leader="Bill Clinton")
        full.vars["USA_sv_attention"] = 6
        full.vars["USA_sv_ext_attention_year"] = 1
        full.run_effect("USA_sv_president_attention")
        self.assertEqual(full.vars["USA_sv_attention"], 6)     # never more than six in hand
        b.date = (1985, 1, 1)
        inputs = dict(americanImm=0.2, space_level_value=10, sdiProgress=1)
        b.vars.update(inputs)
        b.run_effect("USA_sv_ext_policy")
        self.assertEqual(b.vars["USA_sv_policy_talent"], 2)
        self.assertEqual(b.vars["USA_sv_policy_demand"], 2)
        self.assertTrue(inputs.items() <= b.vars.items())

    def test_historical_rule_and_industry_weights(self):
        for start, rule, historical, government, letter in (
            ("1949.5.23", "DEFAULT", True, "Social_Democratic", "a"),
            ("1949.5.23", "DEFAULT", False, "Social_Democratic", "b"),
            ("1949.5.23", "DEFAULT", False, "conservative", "a"),
            ("1980.1.1", "HISTORICAL", False, "Social_Democratic", "a"),
            ("1980.1.1", "DEFAULT", False, "Social_Democratic", "b")):
            b = Campaign(start, historical=historical, government=government, rules={"CWIC_1980_CAMPAIGN": rule})
            b.fire("USA_SV.5")
            self.assertEqual(b.log[-1][-1], letter)
        before = b.weight(sim.every(b.events["USA_SV.5"], "option")[0])
        align(b, "ibm")
        self.assertEqual(b.weight(sim.every(b.events["USA_SV.5"], "option")[0]), before + 45)

    def test_mandate_only_once(self):
        b = Campaign("1990.1.1")
        b.vars["USA_90S_PUBLIC_MANDATE"] = 50
        b.vars["USA_sv_ans_10"] = 1
        b.run_effect("USA_sv_extensions_monthly")
        self.assertEqual(b.vars["USA_90S_PUBLIC_MANDATE"], 50)
        b.flags["USA90_initialized"] = None
        b.vars["USA_sv_ext_crisis_browsers"] = 2
        for _ in range(2):
            b.run_effect("USA_sv_extensions_monthly")
        self.assertEqual(b.vars["USA_90S_PUBLIC_MANDATE"], 49)
        self.assertEqual(b.vars["USA_sv_person_andreessen_status"], 0)
        b.vars["USA_sv_ans_11"] = 1
        b.run_effect("USA_sv_extensions_monthly")
        self.assertEqual(b.vars["USA_90S_PUBLIC_MANDATE"], 50)
        cast(b, "Computer_Security_Act_Vote", 240, 60)
        self.assertEqual(b.vars["USA_90S_PUBLIC_MANDATE"], 54)
