"""Source checks and state transitions against the shipped scripts."""
import copy
import re
import unittest
from catalogue import JOBS
from simulate import Game, DEFS, MOD, read

class Transactions(unittest.TestCase):
    def setUp(self):
        self.g=Game()
        self.run_fx=self.g.run
        self.home=self.g.db[1]
        self.client=self.g.db[2]
        self.run_fx(1,"establish_company")

    def offer(self,job=1,grade=1,employer=2):
        self.run_fx(employer,"setup")
        self.g.db[employer].update(cm_job=job,cm_grade=grade)
        self.run_fx(employer,"offer_contract")
        self.run_fx(1,"read_offer")

    def launch(self,job=1,grade=1,employer=2):
        self.offer(job,grade,employer)
        self.run_fx(1,"start_contract")
        self.assertEqual(self.g.db[employer]["cm_phase"],2)

    def test_bookmarks_and_registry(self):
        self.run_fx(1,"registry")
        data=self.g.db[0]
        self.assertEqual(data["cm_open"],[0,1,1,1,0,0,0,0,0])
        data["cm_busy"][1]=1
        self.g.date=(1970,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][6],1)
        self.g.date=(1980,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"],[0,1,1,1,0,0,0,1,0])
        self.assertEqual(data["cm_busy"][1],1)
        self.g.date=(1990,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][8],1)
        self.g.date=(1999,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][8],0)

    def test_history_only_market(self):
        g=Game()
        g.rule="HISTORICAL"
        g.date=(1980,1,1)
        g.run(1,"registry")
        self.assertEqual(g.db[0]["cm_open"],[0,0,0,0,0,0,0,1,0])

    def test_content_order_first_use(self):
        self.client.update(cm_order=5,cm_package=2)
        self.run_fx(2,"offer_contract")
        self.assertEqual((self.client["cm_job"],self.client["cm_grade"]),(5,2))
        self.client["cm_order"]=6
        self.run_fx(2,"offer_contract")
        self.assertEqual(self.client["cm_job"],5)
        self.assertEqual(self.client["cm_serial"],1)

    def test_found_once(self):
        initial=copy.deepcopy(self.g.db)
        self.run_fx(1,"establish_company")
        self.assertEqual(self.g.db,initial)
        self.assertEqual(self.home["cm_staff"],6)
        self.assertEqual(len(self.home["cm_out"]),2)
        self.assertEqual(self.home["cm_left"],[0,0])

    def test_all_financial_outcomes(self):
        for job,(_,days,price,*_) in enumerate(JOBS,1):
            if job in (10,11,12):
                continue
            for kind in (0,1,2,3):
                with self.subTest(job=job,result=kind):
                    self.setUp()
                    self.launch(job)
                    self.assertEqual(self.client["cm_days"],days)
                    self.assertEqual(self.client["cm_quote"],price)
                    self.client["cm_win"]=50
                    self.g.draw=[0,20,60,90][kind]
                    self.run_fx(2,"resolve" if kind else "end_contract")
                    self.assertEqual(self.client["cm_outcome"],kind)
                    self.assertEqual(self.client["cm_phase"],0)
                    self.assertEqual(self.client["cm_escrow"],0)
                    self.assertAlmostEqual((2-self.client["currentMoney"])*1000,self.client["cm_paid"])
                    self.assertEqual(self.home["cm_funds"],20+self.client["cm_paid"]-self.client["cm_overhead"])
                    after=copy.deepcopy(self.g.db)
                    self.run_fx(2,"end_contract")
                    self.assertEqual(self.g.db,after)

    def test_live_deployment_days(self):
        self.launch()
        self.run_fx(1,"next_client")
        self.assertEqual(self.home["cm_active_days"],60)
        self.run_fx(2,"tick")
        self.assertEqual(self.home["cm_active_days"],59)
        self.run_fx(2,"end_contract")
        self.assertNotIn("cm_recall_target",self.home)

    def test_expiry_and_relisted_offer(self):
        self.offer()
        for _ in range(30):
            self.run_fx(2,"tick")
        self.assertEqual(self.client["currentMoney"],2)
        self.run_fx(2,"offer_contract")
        self.run_fx(1,"start_contract")
        self.assertEqual(self.client["cm_phase"],1)
        self.assertEqual(self.home["cm_clients"] if "cm_clients" in self.home else [],[])

    def test_invitation_and_conflicting_bids(self):
        self.run_fx(3,"establish_company")
        self.offer()
        self.client["cm_invite"]=3
        self.run_fx(1,"start_contract")
        self.assertEqual(self.client["cm_phase"],1)
        self.run_fx(3,"read_offer")
        self.run_fx(3,"start_contract")
        self.run_fx(1,"start_contract")
        self.assertEqual(self.client["cm_provider"],3)
        self.assertEqual(self.home["cm_funds"],20)

    def test_domestic_funds_and_reputation(self):
        self.launch(employer=1)
        self.run_fx(1,"resolve")
        self.assertEqual(self.home["cm_rep"],10)
        self.assertEqual(self.home["cm_wins"],0)
        self.assertAlmostEqual(self.home["currentMoney"],1.967)
        self.assertEqual(len(self.home["cm_log_job"]),1)

    def test_two_slots_and_opposing_clients(self):
        self.home["cm_building"][1]=2
        self.launch()
        self.offer(employer=3)
        self.run_fx(1,"start_contract")
        self.assertEqual(self.home["cm_clients"],[2])
        self.home.update(cm_s=1,cm_p=1)
        self.g.wars.add(frozenset((2,3)))
        self.run_fx(1,"start_contract")
        self.assertEqual(self.home["cm_clients"],[2])
        self.g.wars.clear()
        self.run_fx(1,"start_contract")
        self.assertEqual(self.home["cm_clients"],[2,3])
        self.run_fx(1,"recall_all")
        self.assertEqual(self.home["cm_clients"],[])
        self.assertEqual(self.home["cm_gear"][1],3)
        self.assertEqual(self.home["cm_status"][:2],[0,0])
        self.assertEqual(self.home["cm_out"],[0,0])

    def test_save_and_selection_change(self):
        self.launch()
        saved=copy.deepcopy(self.g)
        self.g.run(1,"setup")
        self.home.update(cm_s=1,cm_p=4,cm_load=7)
        for game in (self.g,saved):
            game.draw=95
            for _ in range(60):
                game.run(2,"tick")
        for key in ("cm_gear","cm_damage","cm_status","cm_out","cm_funds","cm_log_job","cm_duty"):
            self.assertEqual(self.home[key],saved.db[1][key])
        self.assertEqual(self.home["cm_duty"][0],1)
        self.assertEqual(self.home["cm_duty"][4],0)

    def test_combat_contracts(self):
        for job in (10,11):
            for grade in range(1,5):
                with self.subTest(job=job,grade=grade):
                    self.setUp()
                    self.g.wars.add(frozenset((2,3)))
                    self.home["cm_level"]=3
                    self.launch(job,grade)
                    self.assertEqual(self.g.trace.count("create_unit"),1)
                    key=f"num_battalions_with_type@cm_detachment_{grade}"
                    self.client[key]=grade+2
                    while self.client["cm_days"]>30:
                        self.run_fx(2,"tick")
                    self.run_fx(2,"renew")
                    self.assertEqual(self.client["cm_days"],30+self.client["cm_term"])
                    self.client[key]=0
                    self.run_fx(2,"tick")
                    self.assertEqual(self.client["cm_phase"],0)
                    self.assertEqual(self.client["cm_missing"],grade+2)
                    self.assertAlmostEqual(self.client["cm_paid"],(2-self.client["currentMoney"])*1000)

    def test_early_peace(self):
        self.g.wars.add(frozenset((2,3)))
        self.home["cm_level"]=3
        self.launch(10)
        self.g.wars.clear()
        self.run_fx(2,"tick")
        self.assertEqual(self.client["cm_outcome"],0)
        self.assertEqual(self.home["cm_out"][0],0)

    def test_non_cash_rules(self):
        self.g.economy=False
        self.launch()
        self.assertEqual(self.client["political_power"],192)
        self.run_fx(2,"end_contract")
        self.assertEqual(self.client["political_power"],198)
        self.assertEqual(self.client["currentMoney"],2)
        self.g.rule="DISABLED"
        self.run_fx(2,"offer_contract")
        self.assertEqual(self.client["cm_phase"],0)

    def test_restrictions(self):
        self.g.rule="HISTORICAL"
        self.run_fx(3,"establish_company")
        self.assertNotIn("cm_company",self.g.db[3])
        self.offer(12)
        self.assertEqual(self.client["cm_phase"],0)
        self.client["currentMoney"]=0
        self.offer()
        self.assertEqual(self.client["cm_phase"],0)

    def test_occupation_and_construction(self):
        self.run_fx(1,"construct")
        self.assertEqual(self.home["cm_queue"][0],1)
        self.g.db[101]["controller"]=2
        self.run_fx(1,"monthly_company")
        self.assertEqual(self.home["cm_left"][0],2)
        self.g.db[101]["controller"]=1
        for _ in range(2):
            self.run_fx(1,"monthly_company")
        self.assertEqual(self.home["cm_building"][1],2)
        self.assertEqual(self.home["cm_queue"][0],0)

    def test_personnel_and_lock(self):
        self.home["cm_task"][0]=6
        self.home["cm_lock"][0]=1
        self.run_fx(1,"auto")
        self.assertEqual(self.home["cm_task"][0],6)
        self.home.update(cm_source=3,cm_dept=2)
        self.run_fx(1,"recruit")
        self.assertEqual(self.home["cm_status"][-1],6)
        self.run_fx(1,"recover")
        self.run_fx(1,"recover")
        self.assertEqual(self.home["cm_status"][-1],0)
        self.launch()
        self.run_fx(2,"resolve")
        self.assertEqual(self.home["cm_status"][-1],2)
        self.run_fx(1,"recover")
        self.assertGreater(self.home["cm_rest"][-1],0)

    def test_trial_then_single_license(self):
        self.home.update(cm_project=6,cm_test_job=3,cm_work=1)
        self.run_fx(1,"progress")
        self.assertEqual(self.home["cm_trial"],3)
        self.launch(3)
        self.run_fx(2,"resolve")
        self.assertEqual(self.home["cm_result"],1)
        self.run_fx(1,"license")
        self.run_fx(1,"license")
        self.assertEqual(self.g.trace.count("add_tech_bonus"),1)

    def test_attached_specialist_reserved_and_returned(self):
        self.home["cm_support"]=0
        self.offer()
        self.run_fx(1,"start_contract")
        self.assertEqual(self.client["cm_phase"],1)
        self.home["cm_support"]=1
        self.run_fx(1,"start_contract")
        self.assertEqual(self.home["cm_status"][:2],[1,1])
        self.assertNotIn("cm_support",self.home)
        self.home["cm_p"]=2
        self.run_fx(2,"resolve")
        self.assertEqual(self.home["cm_duty"][:3],[1,1,0])
        self.assertEqual(self.home["cm_status"][:2],[2,0])
        self.assertNotIn("cm_aide",self.client)

    def test_vehicle_identity_damage_and_repair(self):
        self.home.update(cm_type=8,cm_delta=2,cm_load=8,cm_vehicle=1,cm_kit=8)
        self.run_fx(1,"add_equipment")
        self.launch()
        self.assertEqual(self.home["cm_condition"],[0,1])
        self.home.update(cm_vehicle=0,cm_load=3)
        self.g.draw=0
        self.run_fx(2,"resolve")
        self.assertEqual(self.home["cm_condition"],[0,2])
        self.assertEqual(self.home["cm_tours"],[0,1])
        self.assertEqual(self.home["cm_last_client"],[1,2])
        self.run_fx(1,"repair_lot")
        self.assertEqual(self.home["cm_repairs"],[0,1])
        self.assertEqual(self.home["cm_gear"][8],2)
        self.assertEqual(self.home["cm_damage"][8],0)
        self.assertEqual(self.home["cm_condition"],[0,0])

    def test_split_spares_deployed_officer(self):
        self.g.db[0].update(cm_open=[0]*9,cm_busy=[0]*9,cm_strength=[0]*9,cm_founder=[0]*9,cm_balance=[0]*9)
        self.launch()
        self.run_fx(1,"split")
        self.assertEqual(self.home["cm_status"][0],1)
        self.assertEqual(self.home["cm_status"].count(8),3)
        self.assertEqual(self.home["cm_staff"],3)
        self.assertEqual(self.home["cm_gear"][1],1)
        self.assertEqual(self.g.db[0]["cm_founder"][9],1)
        self.assertEqual(self.g.db[0]["cm_strength"][9],19)

    def test_no_treasury_debit_below_threshold(self):
        for mode in (True,False):
            self.setUp()
            self.g.economy=mode
            self.client.update(currentMoney=0.007,political_power=7)
            self.offer()
            self.assertEqual(self.client["cm_phase"],0)
            self.assertEqual(self.client["currentMoney"],0.007)
            self.assertEqual(self.client["political_power"],7)

    def test_deployed_engineer_stops_project(self):
        self.home.update(cm_project=1,cm_work=40,cm_p=1)
        self.launch()
        self.run_fx(1,"progress")
        self.assertEqual(self.home["cm_work"],40)
        self.run_fx(2,"end_contract")
        self.run_fx(1,"progress")
        self.assertLess(self.home["cm_work"],40)

    def test_credit_guard_and_promotion(self):
        self.home.update(cm_rep=80,cm_wins=20,cm_funds=0)
        self.home["cm_building"][1]=5
        self.run_fx(1,"progress")
        self.assertEqual(self.home["cm_level"],1)
        self.home["cm_funds"]=20
        self.run_fx(1,"progress")
        self.assertEqual(self.home["cm_level"],2)
        self.assertEqual(self.home["cm_squad_cap"],4)

    def test_independent_paid_once(self):
        self.g.db[0].update(cm_open=[0,1],cm_busy=[0,0],cm_balance=[0,0],cm_strength=[0,20])
        self.offer()
        self.run_fx(2,"hire_firm")
        self.assertEqual(self.g.db[0]["cm_busy"][1],1)
        self.run_fx(2,"resolve")
        self.assertEqual(self.g.db[0]["cm_balance"][1],8)
        self.assertEqual(self.g.db[0]["cm_busy"][1],0)

class Sources(unittest.TestCase):
    def test_all_files_and_api(self):
        scripts=list((MOD/"common").glob("*/*Mercenaries*.txt"))+[MOD/"common/decisions/categories/CWIC_Mercenaries.txt",MOD/"events/CWIC_Mercenaries.txt"]
        for p in scripts:
            self.assertTrue(read(p),p)
            for key in re.findall(r"\b(cwic_merc_\w+)\s*=\s*(?:yes|no)",p.read_text(encoding="utf-8-sig")):
                self.assertIn(key,DEFS,p)
        for api in "establish_company unlock_company add_specialist add_experience change_loyalty change_reputation change_funds add_equipment offer_contract start_contract end_contract has_company company_available has_active_contract can_afford_contract".split():
            self.assertIn("cwic_merc_"+api,DEFS)

    def test_rendering_contract(self):
        gfx=MOD/"interface/CWIC_Mercenaries.gfx"
        gui=MOD/"interface/CWIC_Mercenaries.gui"
        self.assertTrue(read(gfx))
        self.assertTrue(read(gui))
        sprites=gfx.read_text(encoding="utf8")
        layout=gui.read_text(encoding="utf8")
        for t in re.findall(r'texturefile = "([^"]+)"',sprites):
            self.assertTrue((MOD/t).is_file(),t)
        for name in re.findall(r'spriteType = "(GFX_cm_\w+)"',layout):
            self.assertIn(f'name = "{name}"',sprites)
        ctrl=(MOD/"common/scripted_guis/CWIC_Mercenaries.txt").read_text(encoding="utf8")
        for key in re.findall(r'name = "(cm_btn_\w+|cm_exit)"',layout):
            self.assertEqual(ctrl.count(key+"_click = {"),1,key)
        loc=(MOD/"localisation/english/CWIC_Mercenaries_l_english.yml").read_bytes()
        self.assertTrue(loc.startswith(b"\xef\xbb\xbf"))
        keys=re.findall(r"^ ([\w.]+):0 ",loc.decode("utf-8-sig"),re.M)
        self.assertEqual(len(keys),len(set(keys)))
        sloc=(MOD/"common/scripted_localisation/CWIC_Mercenaries.txt").read_text(encoding="utf8")
        for name in re.findall(r"\[(CM_\w+)\]",loc.decode("utf8")):
            self.assertIn("name = "+name+"\n",sloc)
        for key in re.findall(r'localization_key = (\w+)',sloc)+re.findall(r'(?:text|buttonText|pdx_tooltip) = "(\w+)"',layout):
            self.assertIn(key,keys)

    def test_legacy_units_isolated(self):
        field=(MOD/"common/scripted_effects/CWIC_Mercenaries_field.txt").read_text(encoding="utf8")
        self.assertNotIn("Private Military Contractors",field)
        self.assertNotIn("disband = yes",field)
        for i in range(1,5):
            self.assertEqual(field.count("id = "+str(881900+i)),3)
            self.assertIn("num_battalions_with_type@cm_detachment_"+str(i),field)
        self.assertEqual(field.count('is_locked = yes'),4)

if __name__=="__main__":
    unittest.main(verbosity=2)
