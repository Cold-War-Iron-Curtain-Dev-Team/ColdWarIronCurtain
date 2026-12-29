"""Source checks and state transitions against the shipped scripts."""
import copy
import re
import textwrap
import unittest
from catalogue import (JOBS, FIRM_TABLE, FIRMS, NAMES, OWN_NAMES, own_name, FAMILIES, PERIODS, POOLS, CAMPAIGNS,
                       COMMANDERS, UNITS, commander_id)
import common
import print_tab
import scenes
import tab
import tables
import texts
from simulate import Game, DEFS, MOD, parse, read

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

    def listed(self,g=None):
        # The numbers of the firms on the hire list.
        return [i for i,flag in enumerate((g or self.g).db[0]["cm_open"]) if flag]

    def test_bookmarks_and_registry(self):
        # Every firm is a real one and is listed only in its sourced years (catalogue.FIRM_TABLE).
        self.run_fx(1,"registry")
        data=self.g.db[0]
        self.assertEqual(len(data["cm_open"]),len(FIRM_TABLE)+1)
        # 1949: the air lines. No one sells soldiers yet.
        self.assertEqual(self.listed(),[1,2,3,9,10,11,12])
        data["cm_busy"][1]=1
        self.g.date=(1970,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(self.listed(),[2,6,10,11,12,13,14])
        self.g.date=(1980,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(self.listed(),[2,7,10,11,12,15,16,17,18,23])
        # Leaving the list does not end the work a firm is doing.
        self.assertEqual(data["cm_busy"][1],1)
        self.g.date=(1990,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][8],1)
        self.g.date=(1999,1,1)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][8],0)
        # The last day of a firm and the day after: Air America closed on 30 June 1976.
        self.g.date=(1976,6,30)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][13],1)
        self.g.date=(1976,7,1)
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][13],0)
        # A content author's unlock holds a firm open outside its years.
        self.home["cm_unlock"]=13
        self.run_fx(1,"unlock_company")
        self.run_fx(1,"registry")
        self.assertEqual(data["cm_open"][13],1)

    def test_history_only_market(self):
        # The rule no longer closes any firm for hire: none of them is invented.
        g=Game()
        g.rule="HISTORICAL"
        g.date=(1980,1,1)
        g.run(1,"registry")
        self.assertEqual(self.listed(g),[2,7,10,11,12,15,16,17,18,23])

    def test_a_firm_takes_only_its_own_kind_of_work(self):
        self.run_fx(1,"registry")
        def serves(firm,job):
            self.g.tmp.clear()
            self.g.stack=[2]
            self.client.update(cm_firm=firm,cm_job=job)
            return self.g.truth(DEFS["cwic_merc_firm_serves"])
        for number,row in enumerate(FIRM_TABLE,1):
            if row["only"]:
                continue
            for job in range(1,13):
                self.assertEqual(serves(number,job),job in row["takes"],(row["name"],job))
        # A company that broke away from a sponsor has no row and takes what it is offered.
        self.assertTrue(serves(len(FIRM_TABLE)+1,10))
        # Before 1960 no firm on the list sells ground combat.
        for number,row in enumerate(FIRM_TABLE,1):
            if not row["opens"] or int(row["opens"].split(".")[0])<1960:
                self.assertFalse({10,11}&set(row["takes"]),row["name"])

    def test_own_company_takes_the_real_name_of_its_country_and_date(self):
        def found(tag,date,form):
            g=Game()
            g.date=date
            g.db[1]["tag"]=tag
            g.run(1,"setup")
            g.db[1]["cm_charter"]=form
            g.run(1,"establish_company")
            g.run(1,"registry")
            return g
        # The United States in 1949: Transocean, or Civil Air Transport for an intelligence front.
        g=found("USA",(1949,5,23),2)
        self.assertEqual(NAMES[int(g.db[1]["cm_name"])-1],"Transocean Air Lines")
        # The firm of that name is the company now and leaves the hire list.
        self.assertEqual(self.listed(g),[1,2,9,10,11,12])
        g=found("USA",(1949,5,23),5)
        self.assertEqual(NAMES[int(g.db[1]["cm_name"])-1],"Civil Air Transport")
        g=found("USA",(1965,1,1),5)
        self.assertEqual(NAMES[int(g.db[1]["cm_name"])-1],"Air America")
        g=found("USA",(1990,1,1),1)
        self.assertEqual(NAMES[int(g.db[1]["cm_name"])-1],"MPRI")
        g=found("ENG",(1968,1,1),2)
        self.assertEqual(NAMES[int(g.db[1]["cm_name"])-1],"WatchGuard International")
        self.assertEqual(g.db[0]["cm_open"][6],0)
        # A country with no namesake keeps one of the plain titles.
        g=found("BRA",(1968,1,1),2)
        self.assertLess(g.db[1].get("cm_name",0),7)
        # Every name on the list is one of the firms, in its own years.
        for tag,first,last,forms,firm in OWN_NAMES:
            row=FIRM_TABLE[firm-1]
            self.assertIn(NAMES[own_name(firm)-1],FIRMS)
            self.assertEqual(tag,row["home"])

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
        # Firm 1 flies relief; it does not teach.
        self.offer(job=9)
        self.run_fx(2,"hire_firm")
        self.assertEqual(self.g.db[0]["cm_busy"][1],1)
        self.run_fx(2,"resolve")
        self.assertEqual(self.g.db[0]["cm_balance"][1],6)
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
        self.assertTrue(read(gfx))
        sprites=gfx.read_text(encoding="utf8")
        pictures=(MOD/"gfx/interface/cwic_mercenaries").is_dir()
        for t in re.findall(r'texturefile = "([^"]+)"',sprites):
            if pictures or not t.startswith("gfx/interface/cwic_mercenaries/"):
                self.assertTrue((MOD/t).is_file() or not pictures,t)
        # The ten-tab desk is gone: its window, its click actions and its two pictures.
        for old in ("interface/CWIC_Mercenaries.gui","common/scripted_guis/CWIC_Mercenaries.txt",
                    "gfx/interface/cwic_mercenaries/desk.dds","gfx/interface/cwic_mercenaries/button.dds"):
            self.assertFalse((MOD/old).exists(),old)
        for name in ("desk","button"):
            self.assertNotIn(f'name = "GFX_cm_{name}"',sprites)
        loc=(MOD/"localisation/english/CWIC_Mercenaries_l_english.yml").read_bytes()
        self.assertTrue(loc.startswith(b"\xef\xbb\xbf"))
        keys=re.findall(r"^ ([\w.]+):0 ",loc.decode("utf-8-sig"),re.M)
        self.assertEqual(len(keys),len(set(keys)))
        sloc=(MOD/"common/scripted_localisation/CWIC_Mercenaries.txt").read_text(encoding="utf8")
        names=re.findall(r"^\tname = (CM_\w+)$",sloc,re.M)
        self.assertEqual(len(names),len(set(names)))
        for name in re.findall(r"\[(?:\w+\.)?(CM_\w+)\]",loc.decode("utf8")):
            self.assertIn(name,names)
        for key in re.findall(r'localization_key = (\w+)',sloc):
            self.assertIn(key,keys)
        # No script of the feature still reads what only the desk kept.
        for p in list((MOD/"common").glob("*/*Mercenaries*.txt"))+list((MOD/"events").glob("CWIC_Mercenaries*.txt")):
            text=p.read_text(encoding="utf-8-sig")
            for gone in ("cm_open_ui","cm_tab","cwic_merc_open ","cwic_merc_refresh"):
                self.assertNotIn(gone,text,(p.name,gone))

    def test_legacy_units_isolated(self):
        field=(MOD/"common/scripted_effects/CWIC_Mercenaries_field.txt").read_text(encoding="utf8")
        self.assertNotIn("Private Military Contractors",field)
        self.assertNotIn("disband = yes",field)
        for i in range(1,5):
            # One to stand down, and two to raise (seasoned or not) under each name it can come by.
            self.assertEqual(field.count("id = "+str(881900+i)),3+2*len(UNITS))
            self.assertIn("num_battalions_with_type@cm_detachment_"+str(i),field)
        self.assertEqual(field.count('is_locked = yes'),4)

class NativeFaults(unittest.TestCase):
    """Faults the game itself reported or showed in the fixture runs of 2026-12-21 (fixture.py).

    The interpreter in simulate.py accepts any name a script uses, so each of these is a check of the
    shipped text against what the engine was seen to accept.
    """
    def scripts(self):
        return [p for p in (MOD/"common").glob("*/*Mercenaries*.txt") if p.parent.name!="units"]

    def test_manpower_trigger_name(self):
        # error.log: Unknown trigger-type: manpower. The engine's trigger is has_manpower.
        for p in self.scripts():
            self.assertIsNone(re.search(r"(?<![\w@.:])manpower\s*[<>=]",p.read_text(encoding="utf-8-sig")),p)

    def test_startup_calls_have_a_scope(self):
        # error.log: cwic_merc_registry: Invalid Scope ... provided: None. on_startup has no scope.
        text=(MOD/"common/on_actions/CWIC_Mercenaries.txt").read_text(encoding="utf-8-sig")
        start=text.index("on_startup")
        body=text[start:text.index("on_daily",start)]
        depth,opened=0,[]
        for line in body.splitlines():
            line=line.split("#")[0]
            inside=any(name in ("random_country","every_country") for name,_ in opened)
            for call in re.findall(r"\bcwic_merc_\w+\s*=\s*yes",line):
                scoped=inside or re.search(r"\b(random_country|every_country|any_country)\s*=\s*\{[^}]*"+re.escape(call),line)
                self.assertTrue(scoped,call)
            for token in re.findall(r"(\w+)\s*=\s*\{|([{}])",line):
                if token[0]:
                    depth+=1
                    opened.append((token[0],depth))
                elif token[1]=="{":
                    depth+=1
                else:
                    if opened and opened[-1][1]==depth:
                        opened.pop()
                    depth-=1

    def test_a_flag_set_for_days_has_a_value(self):
        # Seen in the game on 2026-12-22 (fixture_company.py): after set_country_flag = { flag = x days = 30 }
        # has_country_flag = x is false, that day and the next; with value = 1 it is true. Thirty days
        # without an office, one change of form a year and the board's thirty days all hung on such flags.
        files=self.scripts()+[MOD/"events/CWIC_Mercenaries.txt",MOD/"events/CWIC_Mercenaries_orders.txt",
                              MOD/"common/decisions/CWIC_Mercenaries.txt"]
        seen=0
        for p in files:
            for found in re.findall(r"set_(?:country|global|state)_flag\s*=\s*\{[^}]*\}",p.read_text(encoding="utf-8-sig")):
                if "days" in found:
                    seen+=1
                    self.assertRegex(found,r"\bvalue\s*=\s*[1-9]",(p.name,found))
        self.assertGreater(seen,8)
        # The interpreter keeps the engine's rule, so a test of the behaviour fails as the game would.
        game=Game()
        game.stack=[1]
        game.execute(parse("set_country_flag = { flag = t_days days = 30 }\n"
                           "set_country_flag = { flag = t_days_value days = 30 value = 1 }\n"
                           "set_country_flag = t_plain\n"))
        self.assertNotIn("t_days",game.db[1])
        self.assertIn("t_days_value",game.db[1])
        self.assertIn("t_plain",game.db[1])

    def test_counted_unit_types_are_synchronized(self):
        # error.log: Token cm_detachment_N is a dynamic token, this can cause OOS.
        field=(MOD/"common/scripted_effects/CWIC_Mercenaries_field.txt").read_text(encoding="utf8")
        listed=(MOD/"common/synchronized_dynamic_tokens/CWIC_Mercenaries.txt").read_text(encoding="utf8").split()
        counted=set(re.findall(r"num_battalions_with_type@(\w+)",field))
        self.assertTrue(counted)
        for token in counted:
            self.assertIn(token,listed)

    def test_text_has_no_bare_dollar_or_curly_quote(self):
        # A single dollar sign opens a key reference in game text; the mod's own files write $$.
        text=(MOD/"localisation/english/CWIC_Mercenaries_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertNotIn("$",text.replace("$$",""))
        for mark in "\u2018\u2019\u201c\u201d\u2013\u2014":
            self.assertNotIn(mark,text)

    def test_one_condition_in_each_not(self):
        # The game reads NOT = { a b } as "neither"; the interpreter here reads it as "not both".
        for p in self.scripts():
            text=re.sub(r"#[^\n]*","",p.read_text(encoding="utf-8-sig"))
            for m in re.finditer(r"\bNOT\s*=\s*\{",text):
                depth,i,items=1,m.end(),0
                while depth and i<len(text):
                    if text[i]=="{":
                        depth+=1
                    elif text[i]=="}":
                        depth-=1
                    elif depth==1 and text[i] in "=<>" and text[i-1] not in "=<>":
                        items+=1
                    i+=1
                self.assertEqual(items,1,f"{p.name}: {' '.join(text[m.start():i].split())[:90]}")

class Decisions(unittest.TestCase):
    """The decision layer (scripted_effects/CWIC_Mercenaries_orders.txt): what each decision and each
    event option does to the ledgers. Country 1 keeps a company, 2 and 3 are employers."""
    def setUp(self):
        self.g=Game()
        self.home,self.client,self.third=self.g.db[1],self.g.db[2],self.g.db[3]
        self.g.run(1,"establish_company")
        self.g.run(1,"registry")

    def pick(self,i,n,key,frm=None):
        self.g.db[i]["cm_pick"]=n
        self.g.run(i,key,frm)

    def tender(self,i=2,job=1):
        self.pick(i,job,"d_order")
        self.g.run(i,"d_tender")

    def test_order_spends_nothing_and_asks_who(self):
        self.pick(2,1,"d_order")
        self.assertEqual(self.g.events,[(2,"cwic_merc.20")])
        self.assertEqual((self.client["cm_job"],self.client["cm_phase"],self.client["currentMoney"]),(1,0,2))
        self.assertNotIn(2,self.g.db[0].get("cm_board",[]))

    def test_field_order_asks_for_a_grade_first(self):
        self.g.wars.add(frozenset((2,3)))
        self.pick(2,10,"d_order")
        self.assertEqual(self.g.events,[(2,"cwic_merc.21")])
        self.assertEqual([self.client[f"cm_fg{g}"] for g in (1,2,3,4)],[42,48,54,60])
        self.pick(2,3,"d_grade")
        self.assertEqual((self.client["cm_grade"],self.client["cm_quote"]),(3,54))
        self.assertEqual(self.g.events[-1],(2,"cwic_merc.20"))
        self.assertEqual(self.client["currentMoney"],2)

    def test_discreet_policy_is_a_flag(self):
        self.client["cm_quiet"]=1
        self.pick(2,1,"d_order")
        self.assertEqual((self.client["cm_discretion"],self.client["cm_quote"]),(2,11))
        self.g.run(2,"d_drop")
        del self.client["cm_quiet"]
        self.pick(2,1,"d_order")
        self.assertEqual((self.client["cm_discretion"],self.client["cm_quote"]),(1,8))

    def test_shortlist_is_what_the_contract_gets(self):
        # Evacuation in 1949: Aigle Azur (9) is known for it, Civil Air Transport (1) is the strongest,
        # Transocean (3) is known for it too. Flying Tiger and Southern Air Transport fall behind.
        self.pick(2,5,"d_order")
        self.assertEqual([self.client[f"cm_short{k}"] for k in (1,2,3)],[9,1,3])
        self.assertEqual([self.client[f"cm_win{k}"] for k in (1,2,3)],[70,68,68])
        self.pick(2,2,"d_engage")
        self.assertEqual((self.client["cm_phase"],self.client["cm_vendor"],self.client["cm_win"]),(2,1,68))
        self.assertEqual(self.g.db[0]["cm_busy"][1],1)
        self.assertAlmostEqual(self.client["currentMoney"],2-0.008)
        # A firm at work is not offered to the next employer.
        self.pick(3,5,"d_order")
        self.assertEqual([self.third[f"cm_short{k}"] for k in (1,2,3)],[9,3,11])
        # No firm of 1949 guards work sites: the order can only go to open tender.
        self.g.run(3,"d_drop")
        self.pick(3,2,"d_order")
        self.assertEqual([self.third[f"cm_short{k}"] for k in (1,2,3)],[0,0,0])

    def test_engaging_a_firm_gone_since_leaves_no_tender(self):
        self.pick(2,5,"d_order")
        self.g.db[0]["cm_busy"][9]=1
        self.pick(2,1,"d_engage")
        self.assertEqual((self.client["cm_phase"],self.client["currentMoney"]),(0,2))
        self.assertEqual(self.g.db[0].get("cm_board",[]),[])

    def test_tender_and_withdrawal(self):
        self.tender()
        self.assertEqual((self.client["cm_phase"],self.client["cm_escrow"],self.client["cm_bar_days"]),(1,8,100))
        self.assertAlmostEqual(self.client["currentMoney"],1.992)
        self.assertEqual(self.g.db[0]["cm_board"],[2])
        self.g.run(2,"d_cancel")
        self.assertEqual((self.client["cm_phase"],self.client["cm_escrow"],self.client["cm_bar_days"]),(0,0,0))
        self.assertAlmostEqual(self.client["currentMoney"],2)
        self.assertEqual(self.g.db[0]["cm_board"],[])

    def test_answer_proposes_three_ways_and_changes_nothing(self):
        self.tender()
        before=copy.deepcopy((self.home["cm_funds"],self.home["cm_out"],self.home["cm_status"],self.home["cm_gear"],self.client))
        self.g.run(1,"d_answer",2)
        self.assertEqual(self.g.events[-1],(1,"cwic_merc.23"))
        self.assertEqual(before,(self.home["cm_funds"],self.home["cm_out"],self.home["cm_status"],self.home["cm_gear"],self.client))
        h=self.home
        self.assertEqual((h["cm_employer"],h["cm_brief"],h["cm_fee"]),(2,1,8))
        self.assertEqual((h["cm_pk1_ok"],h["cm_pk2_ok"],h["cm_pk3_ok"]),(1,1,1))
        self.assertNotEqual(h["cm_pk1_s"],h["cm_pk3_s"])
        self.assertGreaterEqual(h["cm_pk1_odds"],h["cm_pk3_odds"])
        # Full preparation costs more and is safer; it never lowers the estimate.
        self.assertGreater(h["cm_pk2_cost"],h["cm_pk1_cost"])
        self.assertLess(h["cm_pk2_injury"],h["cm_pk1_injury"])
        self.assertLess(h["cm_pk2_leak"],h["cm_pk1_leak"])
        self.assertGreaterEqual(h["cm_pk2_odds"],h["cm_pk1_odds"])
        self.assertEqual(h["cm_protection"],0)
        # The officer proposed is the one with the best command and combat grades together.
        best=max(range(6),key=lambda i:h["cm_grade6"][i]+h["cm_grade1"][i])
        self.assertEqual(h["cm_grade6"][h["cm_p"]]+h["cm_grade1"][h["cm_p"]],h["cm_grade6"][best]+h["cm_grade1"][best])

    def test_send_signs_the_package_chosen(self):
        for choice in (1,2,3):
            with self.subTest(package=choice):
                self.setUp()
                self.tender()
                self.g.run(1,"d_answer",2)
                h=self.home
                squad=h["cm_pk3_s"] if choice==3 else h["cm_pk1_s"]
                cost=h[f"cm_pk{choice}_cost"]
                odds=h[f"cm_pk{choice}_odds"]
                self.pick(1,choice,"d_send")
                self.assertEqual((h["cm_sent"],h["cm_clients"]),(1,[2]))
                self.assertEqual((self.client["cm_phase"],self.client["cm_provider"],self.client["cm_bound"]),(2,1,squad))
                self.assertEqual(self.client["cm_win"],odds)
                self.assertEqual(h["cm_out"][squad],1)
                # The outlay leaves the company, a quarter of the fee comes in.
                self.assertEqual(h["cm_funds"],20-cost+2)
                self.assertEqual(h["cm_protection"],0)
                self.assertNotIn((1,"cwic_merc.25"),self.g.events)

    def test_send_after_the_tender_went_elsewhere(self):
        self.tender()
        self.g.run(1,"d_answer",2)
        self.g.run(2,"d_cancel")
        before=copy.deepcopy((self.home["cm_funds"],self.home["cm_out"],self.home["cm_status"]))
        self.pick(1,1,"d_send")
        self.assertEqual(self.home["cm_sent"],0)
        self.assertEqual(self.g.events[-1],(1,"cwic_merc.25"))
        self.assertEqual(before,(self.home["cm_funds"],self.home["cm_out"],self.home["cm_status"]))
        self.assertEqual(self.home.get("cm_clients",[]),[])

    def test_answer_without_a_tender_opens_nothing(self):
        self.g.run(1,"d_answer",2)
        self.assertEqual(self.g.events,[])
        self.assertNotIn("cm_employer",self.home)

    def test_invitation_reserves_the_tender(self):
        self.g.run(3,"establish_company")
        self.tender()
        self.g.run(2,"d_invite",3)
        self.assertEqual(self.client["cm_invite"],3)
        self.assertEqual(self.g.events[-1],(3,"cwic_merc.24"))
        # A second invitation does not replace the first.
        self.g.run(2,"d_invite",1)
        self.assertEqual(self.client["cm_invite"],3)
        self.g.run(1,"d_answer",2)
        self.assertEqual((self.home["cm_pk1_ok"],self.home["cm_pk2_ok"],self.home["cm_pk3_ok"]),(0,0,0))
        self.pick(1,1,"d_send")
        self.assertEqual(self.client["cm_phase"],1)
        self.g.run(3,"d_answer",2)
        self.assertEqual(self.third["cm_pk1_ok"],1)
        self.pick(3,1,"d_send")
        self.assertEqual((self.client["cm_phase"],self.client["cm_provider"]),(2,3))

    def test_own_company_at_home(self):
        self.pick(1,1,"d_order")
        self.g.run(1,"d_own")
        h=self.home
        self.assertEqual((h["cm_phase"],h["cm_invite"],h["cm_escrow"]),(1,1,8))
        self.assertEqual(self.g.events[-1],(1,"cwic_merc.23"))
        self.assertEqual(h["cm_pk1_ok"],1)
        self.pick(1,1,"d_send")
        self.assertEqual((h["cm_phase"],h["cm_provider"],h["cm_clients"]),(2,1,[1]))
        # Letting the proposal lie leaves a tender that can be taken off the board for the money.
        self.setUp()
        self.pick(1,1,"d_order")
        self.g.run(1,"d_own")
        self.g.run(1,"d_decline")
        self.assertEqual(self.home["cm_phase"],1)
        self.g.run(1,"d_cancel")
        self.assertAlmostEqual(self.home["currentMoney"],1.975)

    def test_recall_brings_the_squad_home(self):
        self.tender()
        self.g.run(1,"d_answer",2)
        self.pick(1,1,"d_send")
        squad=self.client["cm_bound"]
        # Only the company that serves the client can recall from it.
        self.g.run(3,"d_recall",2)
        self.assertEqual(self.client["cm_phase"],2)
        self.g.run(1,"d_recall",2)
        self.assertEqual((self.client["cm_phase"],self.client["cm_escrow"]),(0,0))
        self.assertEqual((self.home["cm_clients"],self.home["cm_out"][squad]),([],0))
        self.assertAlmostEqual(self.client["currentMoney"],2-0.002)
        self.assertEqual(self.home["cm_log_country"],[2])

    def test_charter_then_founding(self):
        self.g.run(2,"d_charter")
        self.assertEqual(self.g.events,[(2,"cwic_merc.22")])
        self.assertEqual((self.client["currentMoney"],self.client["political_power"]),(2,200))
        self.pick(2,4,"d_found")
        c=self.client
        self.assertIn("cm_company",c)
        self.assertEqual((c["cm_charter"],c["cm_funds"],c["cm_staff"],c["political_power"]),(4,20,6,175))
        self.assertAlmostEqual(c["currentMoney"],1.975)
        self.assertEqual(self.g.db[0]["cm_sponsors"],[1,2])
        after=copy.deepcopy(self.g.db)
        after[2]["cm_pick"]=2
        self.pick(2,2,"d_found")
        self.assertEqual(self.g.db,after)
        # A form of company that does not exist founds nothing.
        self.pick(3,6,"d_found")
        self.assertNotIn("cm_company",self.third)

    def offered(self,i,n):
        # Which options of event n country i would see now, as a list of option numbers.
        events=read(MOD/"events/CWIC_Mercenaries_orders.txt")+read(MOD/"events/CWIC_Mercenaries.txt")
        body=next(v for k,_,v in events if k=="country_event" and ("id","=",f"cwic_merc.{n}") in v)
        self.g.tmp.clear()
        self.g.stack=[i]
        shown=[]
        for number,(k,_,v) in enumerate([e for e in body if e[0]=="option"],1):
            trigger=[e for e in v if e[0]=="trigger"]
            if not trigger or self.g.truth(trigger[0][2]):
                shown.append(number)
        return shown

    def test_no_event_offers_more_than_five_options(self):
        # The event frame holds five options; a sixth hangs below the paper (seen in the game, 2026-12-21).
        # An employer without a company sees the tender, three firms and the withdrawal.
        self.pick(2,5,"d_order")
        self.assertEqual(self.offered(2,20),[1,2,3,4,6])
        # With a company of its own free for the work, the third firm gives its place to the company.
        self.pick(1,5,"d_order")
        self.assertEqual(self.offered(1,20),[1,2,3,5,6])
        # A company too disloyal to be given the work: the third firm is back.
        self.home["cm_loyalty"]=10
        self.assertEqual(self.offered(1,20),[1,2,3,4,6])
        # Founding: five forms, and the way out only when none of them can be signed.
        self.g.run(2,"d_charter")
        self.assertEqual(self.offered(2,22),[1,2,3,4,5])
        self.client["political_power"]=10
        self.assertEqual(self.offered(2,22),[6])
        # No state of the ledgers shows more than five of any event's options.
        for n in (21,23,24,25):
            for i in (1,2,3):
                self.assertLessEqual(len(self.offered(i,n)),5)
                self.assertGreaterEqual(len(self.offered(i,n)),1)

    def test_charter_needs_the_capital(self):
        self.g.db[102]["controller"]=3
        self.g.run(2,"d_charter")
        self.assertEqual(self.g.events,[])

    def test_revival_of_a_laid_up_company(self):
        self.g.db[0]["cm_sponsors"].remove(1)
        del self.home["cm_company"]
        self.home["cm_dormant"]=1
        self.g.run(1,"d_revive")
        self.assertIn("cm_company",self.home)
        self.assertNotIn("cm_dormant",self.home)
        self.assertEqual(self.g.db[0]["cm_sponsors"],[1])
        self.g.run(1,"d_revive")
        self.assertEqual(self.g.db[0]["cm_sponsors"],[1])

    def test_accounts(self):
        h=self.home
        money=h["currentMoney"]
        self.g.run(1,"d_subsidy")
        self.assertEqual(h["cm_funds"],30)
        self.assertAlmostEqual(h["currentMoney"],money-0.010)
        loyalty=h["cm_loyalty"]
        self.g.run(1,"d_dividend")
        self.assertEqual((h["cm_funds"],h["cm_loyalty"]),(25,loyalty-6))
        self.assertAlmostEqual(h["currentMoney"],money-0.005)
        h["cm_funds"]=9
        self.g.run(1,"d_dividend")
        self.assertEqual((h["cm_funds"],h["cm_loyalty"]),(9,loyalty-6))
        morale=h["cm_morale"]
        self.g.run(1,"d_settlement")
        self.assertEqual((h["cm_funds"],h["cm_loyalty"],h["cm_morale"]),(6,loyalty+4,morale+5))
        h["cm_funds"]=2
        self.g.run(1,"d_settlement")
        self.assertEqual(h["cm_funds"],2)
        h["cm_exposure"]=25
        self.g.run(1,"d_security")
        self.assertEqual((h["cm_exposure"],h["political_power"]),(15,160))
        h["cm_exposure"]=9
        self.g.run(1,"d_security")
        self.assertEqual((h["cm_exposure"],h["political_power"]),(9,160))
        # No treasury, no subsidy.
        h["currentMoney"]=0.004
        self.g.run(1,"d_subsidy")
        self.assertEqual((h["cm_funds"],h["currentMoney"]),(2,0.004))

    def test_header_figures(self):
        self.tender()
        self.assertEqual(self.client["cm_bar_days"],100)
        for _ in range(15):
            self.g.run(2,"tick")
        self.g.run(2,"d_bars")
        self.assertEqual(self.client["cm_bar_days"],50)
        self.g.run(1,"d_answer",2)
        self.pick(1,1,"d_send")
        self.g.run(2,"d_bars")
        self.assertEqual((self.client["cm_days"],self.client["cm_bar_days"]),(60,100))
        for _ in range(45):
            self.g.run(2,"tick")
        self.g.run(2,"d_bars")
        self.assertEqual(self.client["cm_bar_days"],25)
        # Firms open for business and not at work.
        self.assertEqual(self.client["cm_firms_free"],7)
        self.g.db[0]["cm_busy"][3]=1
        self.g.run(1,"d_bars")
        self.assertEqual(self.home["cm_firms_free"],6)
        self.assertEqual((self.home["cm_bar_rep"],self.home["cm_bar_loyalty"]),(self.home["cm_rep"],self.home["cm_loyalty"]))
        self.assertEqual(self.home["cm_ready_staff"],5)
        self.home["cm_exposure"]=140
        self.g.run(1,"d_bars")
        self.assertEqual(self.home["cm_bar_exposure"],100)

    def test_register_lists(self):
        h=self.home
        self.g.run(1,"d_open_register")
        self.assertEqual((h["cm_reg_open"],h["cm_reg_page"],h["cm_reg_staff"],h["cm_reg_reports"]),(1,1,[0,1,2,3,4,5],[]))
        # The dead, the retired and the departed leave the staff list; the wounded and the missing stay.
        h["cm_status"][:]=[0,4,2,5,3,8]
        h.update(cm_log_job=[3,1,7])
        self.g.run(1,"d_bars")
        self.assertEqual((h["cm_reg_staff"],h["cm_reg_reports"]),([0,2,4],[2,1,0]))
        self.pick(1,2,"d_page")
        self.assertEqual(h["cm_reg_page"],2)
        self.pick(1,7,"d_page")
        self.assertEqual(h["cm_reg_page"],2)
        revision=h["cm_revision"]
        self.g.run(1,"d_toggle_register")
        self.assertEqual(h["cm_reg_open"],0)
        self.assertGreater(h["cm_revision"],revision)
        self.g.run(1,"d_toggle_register")
        self.assertEqual((h["cm_reg_open"],h["cm_reg_page"]),(1,2))

    # --- The company's own business (Stage 1b): works, staff, squads, stores, programmes -----------

    PERSON=["cm_first","cm_last","cm_origin_id","cm_age","cm_trust","cm_face","cm_background","cm_trait","cm_task",
            "cm_status","cm_lock","cm_spirit","cm_duty","cm_rank","cm_rest"]+[f"cm_grade{i}" for i in range(1,7)]

    def test_works_one_level_one_crew(self):
        h=self.home
        self.pick(1,2,"d_build")
        self.assertEqual((h["cm_queue"],h["cm_left"][0],h["cm_funds"]),([2,0],2,14))
        # The same building twice, and a second work with one crew: refused.
        self.pick(1,2,"d_build")
        self.pick(1,3,"d_build")
        self.assertEqual((h["cm_queue"],h["cm_funds"]),([2,0],14))
        # A command building of the third level has a second crew.
        h["cm_building"][1]=3
        self.pick(1,3,"d_build")
        self.assertEqual((h["cm_queue"],h["cm_funds"]),([2,3],8))
        h["cm_queue"][:]=[0,0]
        # The air station needs helicopters, the laboratory a company of the fifth class.
        h["no_tech"]=("early_helicopter",)
        self.pick(1,9,"d_build")
        self.pick(1,12,"d_build")
        self.assertEqual((h["cm_queue"],h["cm_funds"]),([0,0],8))
        del h["no_tech"]
        self.pick(1,9,"d_build")
        self.assertEqual((h["cm_queue"],h["cm_funds"]),([9,0],5))
        h["cm_queue"][:]=[0,0]
        h["cm_level"]=5
        h["cm_funds"]=2
        self.pick(1,12,"d_build")
        self.assertEqual(h["cm_queue"],[0,0])
        h["cm_funds"]=3
        self.pick(1,12,"d_build")
        self.assertEqual((h["cm_queue"],h["cm_funds"]),([12,0],0))
        # A fifth level is the last; a lost headquarters builds nothing.
        h["cm_queue"][:]=[0,0]
        h.update(cm_funds=50)
        h["cm_building"][4]=5
        self.pick(1,4,"d_build")
        self.g.db[101]["controller"]=2
        self.pick(1,5,"d_build")
        self.assertEqual((h["cm_queue"],h["cm_funds"]),([0,0],50))
        # What the decisions quote: three million a level.
        self.g.db[101]["controller"]=1
        self.g.run(1,"d_bars")
        self.assertEqual((h["cm_bcost"][2],h["cm_bnext"][2],h["cm_bcost"][9],len(h["cm_bcost"])),(6,2,3,13))

    def survey(self):
        self.home["owned_states"]=[101,104,105,106,107,108]
        self.g.db[104]=dict(owner=1,controller=1,coastal=1)
        self.g.db[105]=dict(owner=1,controller=1)
        self.g.db[106]=dict(owner=1,controller=1,infrastructure=1)
        self.g.db[107]=dict(owner=1,controller=1,infrastructure=1,industrial_complex=0,air_base=0)
        self.g.db[108]=dict(owner=1,controller=2,coastal=1)

    def test_site_survey_and_move(self):
        h=self.home
        self.survey()
        self.g.run(1,"d_ask_move")
        self.assertEqual(self.g.events,[(1,"cwic_merc.32")])
        # The best placed first; the present site and a state in other hands are left out.
        self.assertEqual(h["cm_sv"],[104,105,106,107])
        self.assertEqual((h["cm_sv_c"],h["cm_sv_i"],h["cm_sv_a"],h["cm_sv_r"]),([1,0,0,0],[1,1,1,0],[1,1,1,0],[0,0,1,1]))
        self.assertEqual((h["cm_sv1"],h["cm_sv4"]),(104,107))
        self.assertNotIn("cm_present_site",self.g.db[101])
        self.assertEqual(self.offered(1,32),[1,2,3,4,5])
        self.pick(1,5,"d_move")
        self.assertEqual((h["cm_base"],h["cm_funds"]),(101,20))
        self.pick(1,1,"d_move")
        self.assertEqual((h["cm_base"],h["cm_funds"],h["cm_site"]),(104,15,101))
        self.assertIn("cm_moving",h)
        # Until the office is open the new site gives nothing.
        self.assertEqual((h["cm_coast"],h["cm_industry"]),(0,0))
        # On the move: no second move, no works, and the paper offers only to stay.
        self.pick(1,2,"d_move")
        self.pick(1,2,"d_build")
        self.assertEqual((h["cm_base"],h["cm_funds"],h["cm_queue"]),(104,15,[0,0]))
        self.assertEqual(self.offered(1,32),[5])
        del h["cm_moving"]
        self.g.run(1,"recalculate")
        self.assertEqual((h["cm_coast"],h["cm_industry"]),(1,1))
        # One state and no other: the survey is empty and the paper says so.
        h["owned_states"]=[104]
        self.g.run(1,"d_survey")
        self.assertEqual((h["cm_sv"],self.offered(1,32)),([],[5]))

    def test_change_of_form(self):
        h=self.home
        self.g.run(1,"d_ask_reform")
        self.assertEqual(self.g.events,[(1,"cwic_merc.33")])
        self.assertEqual(self.offered(1,33),[2,3,4,5,6])
        self.pick(1,1,"d_reform")
        self.assertEqual((h["cm_charter"],h["cm_funds"]),(1,20))
        self.pick(1,5,"d_reform")
        self.assertEqual((h["cm_charter"],h["cm_funds"],h["cm_loyalty"]),(5,12,70))
        # Once in a year.
        self.pick(1,2,"d_reform")
        self.assertEqual((h["cm_charter"],h["cm_funds"]),(5,12))
        self.assertEqual(self.offered(1,33),[6])
        del h["cm_reform"]
        h["cm_funds"]=7
        self.pick(1,2,"d_reform")
        self.assertEqual(h["cm_charter"],5)
        # The Kahle Brigade keeps the form it was given.
        h.update(cm_funds=20,cm_kahle=1)
        self.pick(1,2,"d_reform")
        self.assertEqual(h["cm_charter"],5)

    def test_new_director(self):
        h=self.home
        # Whoever directs and whatever the draw: three candidates, all different, none the man in post.
        for director in range(1,7):
            for draw in range(5):
                h["cm_director"]=director
                self.g.rolls={"cm_dc_r":draw}
                self.g.run(1,"d_ask_director")
                names=[h["cm_dc1"],h["cm_dc2"],h["cm_dc3"]]
                self.assertEqual(len(set(names)),3,(director,draw,names))
                self.assertTrue(all(1<=n<=6 and n!=director for n in names),(director,draw,names))
        self.assertEqual(self.g.events[-1],(1,"cwic_merc.34"))
        self.assertEqual(self.offered(1,34),[1,2,3,4])
        h["cm_director"]=1
        self.g.rolls={}
        self.g.run(1,"d_ask_director")
        combat=h["cm_skill"][1]
        self.pick(1,2,"d_appoint")
        self.assertEqual((h["cm_director"],h["cm_funds"],h["cm_loyalty"]),(3,17,84))
        # He favours the department he comes from; the old director's loses what he gave it.
        self.assertEqual((h["cm_skill"][1],h["cm_skill"][3]),(combat-2,8))
        self.pick(1,4,"d_appoint")
        h["cm_funds"]=2
        self.pick(1,1,"d_appoint")
        self.assertEqual((h["cm_director"],h["cm_funds"]),(3,2))
        self.assertEqual(self.offered(1,34),[4])

    def test_standing_order_on_postings(self):
        h=self.home
        self.pick(1,3,"d_postings")
        self.assertEqual(h["cm_policy"],3)
        self.pick(1,5,"d_postings")
        self.pick(1,0,"d_postings")
        self.assertEqual(h["cm_policy"],3)

    def test_recruiting_board_and_engagement(self):
        h=self.home
        self.g.run(1,"d_board")
        self.assertEqual(self.g.events,[(1,"cwic_merc.30")])
        # One candidate for the weakest department (Engineering here) and two for others.
        self.assertEqual((h["cm_c_dept"],h["cm_c_open"],h["cm_c_left"],h["cm_c_top"]),([2,3,4],[1,1,1],3,[4,4,4]))
        self.assertEqual(self.offered(1,30),[1,2,3,4])
        # Within thirty days the board has the same three before it.
        h["cm_c_first"][0]=9
        self.g.run(1,"d_board")
        self.assertEqual((h["cm_c_first"][0],len(self.g.events)),(9,2))
        self.pick(1,1,"d_hire")
        self.assertEqual((h["cm_staff"],h["cm_funds"],h["cm_c_open"],h["cm_c_left"]),(7,18,[0,1,1],2))
        self.assertEqual((h["cm_first"][-1],h["cm_trait"][-1],h["cm_grade2"][-1],h["cm_grade1"][-1],h["cm_status"][-1]),(9,2,4,1,0))
        for name in self.PERSON:
            self.assertEqual(len(h[name]),7,name)
        # Not the same man twice; a defector is examined first; an evacuee uses up the evacuation.
        self.pick(1,1,"d_hire")
        self.assertEqual((h["cm_staff"],self.offered(1,30)),(7,[2,3,4]))
        h["cm_c_src"][1]=3
        self.pick(1,2,"d_hire")
        self.assertEqual((h["cm_staff"],h["cm_status"][-1],h["cm_rest"][-1],h["cm_background"][-1]),(8,6,2,3))
        h.update(cm_rescue=1)
        h["cm_c_src"][2]=4
        self.pick(1,3,"d_hire")
        self.assertEqual((h["cm_staff"],h["cm_c_left"]),(9,0))
        self.assertNotIn("cm_rescue",h)
        for name in self.PERSON:
            self.assertEqual(len(h[name]),9,name)
        self.assertEqual(self.offered(1,30),[4])

    def test_board_draws_three_departments_and_special_sources(self):
        h=self.home
        for weakest in range(1,7):
            for draw in range(1,6):
                h["cm_skill"][1:7]=[9]*6
                h["cm_grade%d"%weakest][:]=[1]*6
                self.g.rolls={"cm_c_r":draw}
                h.pop("cm_board_sat",None)
                self.g.run(1,"d_board")
                self.assertEqual(len(set(h["cm_c_dept"])),3,(weakest,draw,h["cm_c_dept"]))
                self.assertTrue(all(1<=d<=6 for d in h["cm_c_dept"]))
                h["cm_grade%d"%weakest][weakest-1]=4
        # The third place goes to a man brought out by an evacuation, else to one who left another company.
        self.g.rolls={}
        h.pop("cm_board_sat")
        h.update(cm_rescue=1,cm_displaced_staff=1)
        self.g.run(1,"d_board")
        self.assertEqual(h["cm_c_src"],[1,1,4])
        h.pop("cm_board_sat")
        del h["cm_rescue"]
        self.g.run(1,"d_board")
        self.assertEqual(h["cm_c_src"],[1,1,7])
        # A full establishment engages no one.
        h["cm_staff"]=h["cm_staff_cap"]
        self.pick(1,1,"d_hire")
        self.assertEqual((len(h["cm_status"]),self.offered(1,30)),(6,[4]))

    def test_promotion_board(self):
        h=self.home
        self.g.run(1,"d_ask_promotions")
        self.assertEqual((self.g.events,h["cm_pr1"]),([],-1))
        h["cm_duty"][2]=1
        h["cm_duty"][4]=2
        self.g.run(1,"d_ask_promotions")
        self.assertEqual(self.g.events,[(1,"cwic_merc.31")])
        self.assertEqual((h["cm_pr1"],h["cm_pr2"],h["cm_pr3"],h["cm_prg1"]),(2,4,-1,4))
        self.assertEqual(self.offered(1,31),[1,2,5])
        self.pick(1,1,"d_promote")
        self.assertEqual((h["cm_grade3"][2],h["cm_rank"][2],h["cm_funds"]),(5,1,18))
        # One step for one tour: the list is drawn up again without him.
        self.assertEqual((h["cm_pr1"],h["cm_pr2"]),(4,-1))
        self.pick(1,2,"d_promote")
        h["cm_funds"]=1
        self.pick(1,1,"d_promote")
        self.assertEqual((h["cm_rank"][4],h["cm_funds"]),(0,1))
        self.assertEqual(self.offered(1,31),[5])

    def test_ransom_and_discharge(self):
        h=self.home
        h["cm_status"][3]=3
        h["cm_grade6"][5]=2
        self.g.run(1,"d_bars")
        self.assertEqual((h["cm_lost_p"],h["cm_weak_p"]),(3,5))
        self.g.run(1,"d_ransom")
        self.assertEqual((h["cm_status"][3],h["cm_rest"][3],h["cm_funds"],h["cm_lost_p"]),(2,2,16,-1))
        self.g.run(1,"d_ransom")
        self.assertEqual(h["cm_funds"],16)
        self.g.run(1,"d_discharge")
        self.assertEqual((h["cm_status"][5],h["cm_staff"]),(5,5))
        # The staff never falls below two.
        h["cm_staff"]=2
        self.g.run(1,"d_discharge")
        self.assertEqual((h["cm_staff"],h["cm_status"].count(5)),(2,1))

    def test_squad_plan_change_of_trade_and_new_squad(self):
        h=self.home
        # At the establishment: a change of trade for the squad at home with the least experience.
        h["cm_xp"][1]=4
        self.pick(1,1,"d_squad_plan")
        self.assertEqual(self.g.events,[(1,"cwic_merc.35")])
        self.assertEqual((h["cm_arm"],h["cm_sq_mode"],h["cm_sq_s"]),(1,2,1))
        self.assertEqual(self.offered(1,35),[1,2,3,10,11])
        self.pick(1,3,"d_squad")
        self.assertEqual((h["cm_srole"],h["cm_fatigue"][1],h["cm_funds"],h["cm_sq_mode"],h["cm_xp"][1]),([1,3],25,17,0,4))
        # The paper is spent: a second answer does nothing.
        self.pick(1,2,"d_squad")
        self.assertEqual((h["cm_srole"],h["cm_funds"]),([1,3],17))
        self.assertEqual(self.offered(1,35),[11])
        # Below the establishment: a new squad under the free man best at command.
        h["cm_level"]=2
        self.g.run(1,"recalculate")
        self.pick(1,2,"d_squad_plan")
        self.assertEqual((h["cm_sq_mode"],h["cm_sq_p"]),(1,5))
        # No motor pool and no air station: of the second arm only the scouts.
        self.assertEqual(self.offered(1,35),[5,11])
        self.pick(1,4,"d_squad")
        self.assertEqual(len(h["cm_srole"]),2)
        self.pick(1,5,"d_squad")
        self.assertEqual((h["cm_srole"],h["cm_lead"][2],h["cm_funds"]),([1,3,5],5,12))
        for name in ("cm_strength","cm_fatigue","cm_out","cm_xp","cm_decorations","cm_lead","cm_region"):
            self.assertEqual(len(h[name]),3,name)
        h["cm_building"][8]=1
        h["cm_building"][9]=1
        self.pick(1,2,"d_squad_plan")
        self.assertEqual(self.offered(1,35),[4,5,8,11])
        h["cm_funds"]=4
        self.assertEqual(self.offered(1,35),[11])
        # No one free to lead, or every squad away: the paper says so and offers nothing.
        h["cm_status"][:]=[1]*6
        self.pick(1,3,"d_squad_plan")
        self.assertEqual((h["cm_sq_mode"],self.offered(1,35)),(0,[11]))

    def test_training_ground(self):
        h=self.home
        h["cm_xp"][0]=30
        self.g.run(1,"d_bars")
        self.assertEqual((h["cm_drill_s"],h["cm_drill_gain"]),(1,12))
        self.g.run(1,"d_drill")
        self.assertEqual((h["cm_xp"],h["cm_fatigue"],h["cm_funds"]),([30,22],[0,20],18))
        # A tired squad is not sent again; the next in line is.
        h["cm_fatigue"][1]=70
        self.g.run(1,"d_bars")
        self.assertEqual(h["cm_drill_s"],0)
        h["cm_out"][0]=1
        self.g.run(1,"d_bars")
        self.assertEqual(h["cm_drill_s"],-1)
        self.g.run(1,"d_drill")
        self.assertEqual(h["cm_funds"],18)

    def test_stores_lots_repairs_and_rifles(self):
        h=self.home
        self.pick(1,3,"d_buy")
        self.assertEqual((h["cm_gear"][3],h["cm_funds"]),(2,17))
        # Armour needs the motor pool, aircraft the air station.
        self.pick(1,5,"d_buy")
        self.pick(1,8,"d_buy")
        self.assertEqual((h["cm_gear"][5],h["cm_gear"][8],h["cm_funds"]),(0,0,17))
        h["cm_building"][8]=1
        self.pick(1,5,"d_buy")
        self.assertEqual((h["cm_gear"][5],h["cm_funds"],len(h["cm_machine"])),(1,12,1))
        h["cm_funds"]=11
        self.pick(1,7,"d_buy")
        self.pick(1,12,"d_buy")
        self.assertEqual((h["cm_gear"][7],h["cm_funds"]),(0,11))
        # The first damaged lot goes through the workshop at the price the decision quoted.
        h["cm_damage"][3]=1
        h["cm_gear"][3]=1
        self.g.run(1,"d_bars")
        self.assertEqual((h["cm_fix_kit"],h["cm_fix_cost"]),(3,1))
        self.g.run(1,"d_repair")
        self.assertEqual((h["cm_gear"][3],h["cm_damage"][3],h["cm_funds"],h["cm_fix_kit"]),(2,0,10,0))
        self.g.run(1,"d_repair")
        self.assertEqual(h["cm_funds"],10)
        # A hundred rifles from the army's stocks.
        self.g.run(1,"d_rifles")
        self.assertEqual(h["cm_gear"][1],3)
        h["infantry_equipment_1"]=100
        self.g.run(1,"d_rifles")
        self.assertEqual((h["cm_gear"][1],self.g.trace.count("add_equipment_to_stockpile")),(4,1))

    def test_programmes_one_at_a_time(self):
        h=self.home
        self.pick(1,2,"d_fund")
        self.assertEqual((h["cm_project"],h["cm_work"],h["cm_funds"]),(2,36,14))
        self.pick(1,3,"d_fund")
        self.assertEqual((h["cm_project"],h["cm_funds"]),(2,14))
        # A prototype: the fifth class, a laboratory, engineers of strength ten and thirty-five million.
        h.update(cm_project=0,cm_funds=40)
        self.pick(1,6,"d_fund")
        self.assertEqual(h["cm_project"],0)
        h["cm_level"]=5
        h["cm_building"][12]=1
        h["cm_grade2"][:]=[6]*6
        h["cm_task"][:]=[2]*6
        self.g.run(1,"recalculate")
        self.assertGreater(h["cm_skill"][2],9)
        self.pick(1,6,"d_fund")
        self.assertEqual((h["cm_project"],h["cm_work"],h["cm_funds"],h["cm_test_job"]),(6,120,5,3))
        # Not twice the same work, not without its technology.
        h.update(cm_project=0,cm_funds=40)
        h["cm_tech"][2]=1
        self.pick(1,2,"d_fund")
        h["no_tech"]=("ww_pc",)
        self.pick(1,3,"d_fund")
        self.assertEqual((h["cm_project"],h["cm_funds"]),(0,40))

    def test_design_board_three_courses(self):
        # ROADMAP M1.1: a design serves the company only while the company keeps it.
        for course,(state,funds,bonus) in {1:(1,20,0),2:(2,20,1),3:(3,70,0)}.items():
            self.setUp()
            h=self.home
            h.update(cm_project=8,cm_result=1)
            self.pick(1,course,"d_design")
            self.assertEqual((h["cm_tech"][8],h["cm_project"],h["cm_result"],h["cm_funds"]),(state,0,0,funds),course)
            self.assertEqual(self.g.trace.count("add_tech_bonus"),bonus,course)
            # Asked again, the board has nothing before it.
            self.pick(1,3,"d_design")
            self.assertEqual(h["cm_funds"],funds,course)
        # Nothing has passed its trial: nothing to decide.
        self.setUp()
        self.home.update(cm_project=8,cm_result=0)
        self.pick(1,3,"d_design")
        self.assertEqual((self.home["cm_tech"][8],self.home["cm_funds"]),(0,20))
        self.assertEqual(self.offered(1,9),[4])
        self.home["cm_result"]=1
        self.assertEqual(self.offered(1,9),[1,2,3,4])

    def test_only_a_kept_design_serves_the_company(self):
        # The estimates of a convoy escort (programmes 6 and 8), of a recovery (11) and of any work (7, 9).
        def estimate(program,state,job):
            self.setUp()
            self.home["cm_tech"][program]=state
            self.tender(2,job)
            self.g.run(1,"d_answer",2)
            return {k:self.home[k] for k in ("cm_cost","cm_odds","cm_injury")}
        for program,job,key,gain in ((6,3,"cm_odds",12),(8,3,"cm_cost",-1),(11,4,"cm_odds",12),(7,3,"cm_injury",-6),(9,3,"cm_odds",5)):
            base=estimate(program,0,job)
            kept=estimate(program,1,job)
            self.assertEqual(kept[key]-base[key],gain,(program,key))
            for state in (2,3):
                self.assertEqual(estimate(program,state,job),base,(program,state))

    def test_register_has_six_pages(self):
        h=self.home
        self.g.run(1,"d_open_register")
        h["cm_status"][:]=[0,4,2,5,3,8]
        h["cm_lead"][1]=9
        self.g.run(1,"d_bars")
        self.assertEqual((h["cm_reg_staff"],h["cm_reg_gone"],h["cm_reg_squads"],h["cm_reg_fleet"]),([0,2,4],[1,3,5],[0,1],[]))
        # A squad's leader is named from his own file; a file that is not there leaves the name blank.
        self.assertEqual((h["cm_sql_origin"],h["cm_sql_first"],h["cm_sql_last"]),([1,0],[1,0],[1,0]))
        for page in range(1,7):
            self.pick(1,page,"d_page")
            self.assertEqual(h["cm_reg_page"],page)
        self.pick(1,7,"d_page")
        self.pick(1,0,"d_page")
        self.assertEqual(h["cm_reg_page"],6)

    def decision(self,name):
        for _category,_,group in read(MOD/"common/decisions/CWIC_Mercenaries.txt"):
            for key,_,body in group:
                if key==name:
                    return dict((k,v) for k,_,v in body)
        raise KeyError(name)

    def can(self,name,field="available"):
        """Whether the line is listed ("visible") or can be taken: its conditions hold and its price can be paid."""
        rows=self.decision(name)
        for part in ("visible",) if field=="visible" else ("available","custom_cost_trigger"):
            self.g.tmp.clear()
            self.g.stack=[1]
            if not self.g.truth(rows.get(part,[])):
                return False
        return True

    def test_decisions_show_and_open_as_their_effects_allow(self):
        h=self.home
        self.g.run(1,"d_bars")
        # Listed: what a new firm can do. Not listed: what has no file to name, or cannot be ordered yet.
        listed=("CM_board","CM_reform","CM_director","CM_move","CM_build_1","CM_build_9","CM_squad_1","CM_squad_3","CM_drill",
                "CM_buy_1","CM_rifles","CM_fund_1","CM_postings_2")
        for name in listed:
            self.assertTrue(self.can(name,"visible"),name)
        for name in ("CM_promotions","CM_ransom","CM_discharge","CM_repair","CM_design_1","CM_fund_6","CM_postings_1",
                     "CM_postings_3","CM_build_12","CM_squad_2","CM_buy_5","CM_buy_7","CM_buy_8","CM_security"):
            self.assertFalse(self.can(name,"visible"),name)
        # What is listed can be taken, but for the rifles the army does not have.
        for name in listed:
            self.assertEqual(self.can(name),name!="CM_rifles",name)
        # A building in hand takes the one crew: no other is listed until it is done.
        self.pick(1,2,"d_build")
        self.assertFalse(self.can("CM_build_2","visible"))
        self.assertFalse(self.can("CM_build_3","visible"))
        h["cm_queue"][0]=h["cm_left"][0]=0
        # Short of money the lines stay, greyed, with their price.
        h["cm_funds"]=2
        self.g.run(1,"d_bars")
        for name in ("CM_reform","CM_director","CM_move","CM_build_2","CM_buy_3","CM_fund_1"):
            self.assertTrue(self.can(name,"visible"),name)
            self.assertFalse(self.can(name),name)
        self.assertTrue(self.can("CM_buy_1"))
        self.assertTrue(self.can("CM_drill"))
        # The headquarters lost: of the firm's own business only the move is left.
        h["cm_funds"]=20
        self.g.db[101]["controller"]=2
        for name in ("CM_board","CM_build_2","CM_squad_1","CM_drill","CM_buy_1","CM_rifles","CM_fund_1","CM_director","CM_reform"):
            self.assertFalse(self.can(name,"visible"),name)
        self.assertTrue(self.can("CM_move","visible"))
        self.assertTrue(self.can("CM_move"))
        self.g.db[101]["controller"]=1
        # The board has sat and has no one left: not listed until the thirty days are out.
        self.g.run(1,"d_board")
        self.assertTrue(self.can("CM_board","visible"))
        h["cm_c_left"]=0
        self.assertFalse(self.can("CM_board","visible"))
        # A programme in hand closes the others and hides itself.
        self.pick(1,1,"d_fund")
        self.assertFalse(self.can("CM_fund_1","visible"))
        self.assertFalse(self.can("CM_fund_2","visible"))
        # The files the staff names open their decisions.
        h["cm_status"][3]=3
        h["cm_duty"][0]=1
        h["cm_damage"][3]=1
        h["cm_staff"]=h["cm_staff_cap"]
        h["cm_result"]=1
        h["cm_level"]=5
        self.g.run(1,"d_bars")
        for name in ("CM_promotions","CM_ransom","CM_discharge","CM_repair","CM_design_1","CM_design_3"):
            self.assertTrue(self.can(name,"visible"),name)
            self.assertTrue(self.can(name),name)
        # A prototype asks for the class, the laboratory and the engineers, and for the bench to be free.
        h["cm_project"]=h["cm_result"]=0
        self.assertFalse(self.can("CM_fund_6","visible"))
        h["cm_building"][12]=1
        h["cm_skill"][2]=10
        self.assertTrue(self.can("CM_fund_6","visible"))
        # Every decision of the three company categories calls one effect of the orders file.
        for category,_,group in read(MOD/"common/decisions/CWIC_Mercenaries.txt"):
            for key,_,body in group:
                effect=dict((k,v) for k,_,v in body)["complete_effect"]
                hidden=[v for k,_,v in effect if k=="hidden_effect"]
                calls=[k for part in hidden for k,_,v in part if k.startswith("cwic_merc_")]
                if category=="CM_affairs" and not hidden:
                    continue    # the two switches of the discreet policy set a flag and nothing else
                self.assertEqual(len(calls),1,key)
                self.assertTrue(calls[0].startswith("cwic_merc_d_"),key)

    def test_new_papers_offer_five_options_at_most(self):
        self.survey()
        h=self.home
        h["cm_duty"][:]=[1]*6
        for effect in ("d_board","d_ask_promotions","d_ask_move","d_ask_reform","d_ask_director"):
            self.g.run(1,effect)
        for arm in (1,2,3):
            for mode_level in (1,2):
                h["cm_level"]=mode_level
                h["cm_building"][8]=h["cm_building"][9]=1
                self.g.run(1,"recalculate")
                self.pick(1,arm,"d_squad_plan")
                shown=self.offered(1,35)
                self.assertLessEqual(len(shown),5,(arm,mode_level,shown))
                self.assertEqual(shown[-1],11)
        for n in (9,30,31,32,33,34):
            shown=self.offered(1,n)
            self.assertLessEqual(len(shown),5,(n,shown))
            self.assertGreaterEqual(len(shown),1,n)
            # The way out is always there.
            self.assertEqual(shown[-1],max(texts.DOCS[n]["o"]),n)

class Treasury(unittest.TestCase):
    """What a country chooses to buy: paid in full from cash in hand, or not bought and nothing changed."""
    # The last digit the game keeps of a variable.
    LAST=0.00001

    def game(self,economy=True):
        g=Game()
        g.economy=economy
        g.run(1,"establish_company")
        return g

    def options(self,number,file="CWIC_Mercenaries"):
        for k,_,body in read(MOD/f"events/{file}.txt"):
            if k=="country_event" and ("id","=",f"cwic_merc.{number}") in body:
                return [v for k,_,v in body if k=="option"]
        self.fail(number)

    def may(self,g,i,body):
        g.tmp.clear()
        g.stack=[i]
        return g.truth(body)

    def choose(self,g,i,option):
        # The option's effects, whatever its trigger says: a paper can lie on the desk while the money goes.
        g.tmp.clear()
        g.stack=[i]
        g.execute([e for e in option if e[0] not in ("name","trigger","ai_chance")])

    def trigger(self,option):
        return next(v for k,_,v in option if k=="trigger")

    def decision(self,name):
        for _,_,group in read(MOD/"common/decisions/CWIC_Mercenaries.txt"):
            for key,_,body in group:
                if key==name:
                    return {k:v for k,_,v in body}
        self.fail(name)

    def orders(self):
        """Every order for the treasury's money: name, country, price in millions, its preparation, its gate,
        the order itself, and whether it was filled."""
        def draft(g):
            g.run(2,"setup")
            g.db[2]["cm_job"]=3
            g.run(2,"quote")
        def renewing(g):
            draft(g)
            g.db[2].update(cm_job=11,cm_grade=2)
            g.wars.add(frozenset((2,3)))
            g.run(2,"offer_contract")
            g.db[1]["cm_level"]=3
            g.db[2].update(cm_phase=2,cm_days=20,cm_vendor=1,cm_escrow=0,cm_signed_serial=1,cm_renewal_notice=1)
            g.db[0].setdefault("cm_balance",[0]*30)
        def broke(g):
            g.db[1]["cm_funds"]=2
        def kahle(g):
            g.db[2]["cm_kahle_permitted"]=1
            g.rule="HISTORICAL"
        decide=lambda name,part="available":lambda g,i:self.may(g,i,self.decision(name)[part])
        def take(name):
            return lambda g,i:self.choose(g,i,self.decision(name)["complete_effect"])
        late=self.options(2)[0]
        again=self.options(7)[0]
        return (
            ("charter",2,25,lambda g:g.run(2,"d_charter"),lambda g,i:self.may(g,i,[("cwic_merc_can_found","=","yes")]) and
             self.may(g,i,self.decision("CM_charter")["available"]) and self.may(g,i,self.decision("CM_charter")["custom_cost_trigger"]),
             lambda g,i:(g.db[i].update(cm_pick=2),g.run(i,"d_found")),lambda g:"cm_company" in g.db[2]),
            ("kahle",2,25,kahle,decide("CM_kahle"),take("CM_kahle"),lambda g:"cm_company" in g.db[2]),
            ("tender",2,8,draft,lambda g,i:self.may(g,i,[("cwic_merc_can_afford_contract","=","yes")]) and
             self.may(g,i,self.decision("CM_order_3")["custom_cost_trigger"]),
             lambda g,i:g.run(i,"d_tender"),lambda g:g.db[2]["cm_phase"]==1),
            ("renewal decision",2,36,renewing,decide("CM_renew"),take("CM_renew"),lambda g:g.db[2]["cm_days"]>20),
            ("renewal paper",2,36,renewing,lambda g,i:self.may(g,i,self.trigger(again)),
             lambda g,i:self.choose(g,i,again),lambda g:g.db[2]["cm_days"]>20),
            ("subsidy",1,10,broke,decide("CM_subsidy","custom_cost_trigger"),take("CM_subsidy"),lambda g:g.db[1]["cm_funds"]==12),
            ("advance",1,10,broke,lambda g,i:self.may(g,i,self.trigger(late)),
             lambda g,i:self.choose(g,i,late),lambda g:g.db[1]["cm_funds"]==12))

    def ledger(self,g):
        """All that is stored, less what a refused order may leave behind: the choices of the menu and the
        count of the headers' refreshes."""
        db=copy.deepcopy(g.db)
        for i in (1,2,3):
            for key in ("cm_pick","cm_charter","cm_name","cm_emblem","cm_site","cm_director","cm_revision"):
                db[i].pop(key,None)
        return db

    def test_paid_short_and_exact(self):
        for name,who,price,ready,gate,order,filled in self.orders():
            for spare,bought in ((1,True),(self.LAST,True),(0,False),(-self.LAST,False),(-0.0005,False)):
                with self.subTest(order=name,spare=spare):
                    g=self.game()
                    ready(g)
                    cash=round(price/1000+spare,5)
                    g.db[who]["currentMoney"]=cash
                    g.run(who,"setup")
                    g.run(who,"d_bars")
                    pp=g.db[who]["political_power"]
                    before=self.ledger(g)
                    self.assertEqual(gate(g,who),bought)
                    order(g,who)
                    self.assertNotIn("borrowed",g.db[who])
                    self.assertEqual(filled(g),bought)
                    if bought:
                        # Once, in billions, and downwards.
                        self.assertAlmostEqual(g.db[who]["currentMoney"],cash-price/1000,places=6)
                        self.assertEqual(g.db[who]["political_power"],pp-(25 if name in ("charter","kahle") else 0))
                    else:
                        self.assertEqual(self.ledger(g),before)

    def test_economy_off_pays_political_power(self):
        # The gates of the time before the national rule: the last of the power may go on a contract, and a
        # subsidy or a charter asks for one more than nine or forty-nine.
        for name,who,price,ready,gate,order,filled in self.orders():
            whole=50 if name in ("charter","kahle") else price
            for power,bought in ((whole,True),(whole+30,True),(whole-1,False)):
                with self.subTest(order=name,power=power):
                    g=self.game(False)
                    ready(g)
                    # Cash is frozen with the economy off: it neither opens a gate nor closes one.
                    g.db[who].update(currentMoney=0,political_power=power)
                    self.assertEqual(gate(g,who),bought)
                    order(g,who)
                    self.assertEqual(filled(g),bought)
                    self.assertEqual(g.db[who]["political_power"],power-whole if bought else power)
                    self.assertEqual(g.db[who]["currentMoney"],0)
                    self.assertNotIn("borrowed",g.db[who])

    def test_receipts_are_not_purchases(self):
        for economy,key,unit in ((True,"currentMoney",1000),(False,"political_power",1)):
            g=self.game(economy)
            g.db[1][key]=0
            g.run(1,"d_dividend")
            self.assertAlmostEqual(g.db[1][key],5/unit)
            g.run(2,"setup")
            g.db[2]["cm_job"]=3
            start=g.db[2][key]
            g.run(2,"offer_contract")
            self.assertAlmostEqual(g.db[2][key],start-8/unit)
            g.run(2,"end_contract")
            self.assertAlmostEqual(g.db[2][key],start)

    def test_the_ai_buys_by_the_same_rule(self):
        for economy in (True,False):
            # A contract: a tenth of the cash at most, and never more than the shared rule allows.
            for cash,posted in ((0.08,True),(0.07999,False),(0.008,False)):
                with self.subTest(buy="contract",cash=cash,economy=economy):
                    g=self.game(economy)
                    g.run(2,"setup")
                    g.db[2].update(cm_job=3,currentMoney=cash,political_power=8 if posted else 7)
                    g.db[2]["display_balance"]=0
                    DEFS["cwic_can_afford_upkeep"]=[("always","=","yes")]
                    try:
                        g.run(2,"ai_budget")
                    finally:
                        del DEFS["cwic_can_afford_upkeep"]
                    self.assertEqual(g.db[2]["cm_phase"]==1,posted)
                    if not posted:
                        self.assertEqual((g.db[2]["currentMoney"],g.db[2]["political_power"],g.db[2]["cm_serial"]),(cash,7,0))
        # The call the month makes for a company short of money, at the price and just above it.
        for cash,paid in ((0.01001,True),(0.01,False),(0.00999,False),(0,False)):
            with self.subTest(buy="subsidy",cash=cash):
                g=self.game()
                g.db[1].update(cm_funds=2,currentMoney=cash)
                g.run(1,"subsidize")
                self.assertEqual(g.db[1]["cm_funds"],12 if paid else 2)
                self.assertAlmostEqual(g.db[1]["currentMoney"],cash-0.01 if paid else cash)
                self.assertNotIn("borrowed",g.db[1])
        # The month's script goes through that call and through the founding all orders use.
        month=(MOD/"common/scripted_effects/CWIC_Mercenaries_ai.txt").read_text(encoding="utf-8-sig")
        self.assertIn("cwic_merc_d_can_subsidize = yes",month)
        self.assertIn("cwic_merc_subsidize = yes",month)
        self.assertNotIn("cwic_merc_national",month)

    def test_a_named_firm_and_a_scene_give_nothing_unpaid(self):
        # The firm is told only after the fee is set aside.
        g=self.game()
        g.run(1,"registry")
        g.run(2,"setup")
        g.db[2]["cm_pick"]=5
        g.run(2,"d_order")
        self.assertGreater(g.db[2]["cm_short1"],0)
        price=g.db[2]["cm_quote"]/1000
        g.db[2].update(currentMoney=price,cm_pick=1)
        g.run(2,"d_engage")
        self.assertEqual((g.db[2]["cm_phase"],g.db[2]["currentMoney"]),(0,price))
        self.assertFalse(any(g.db[0]["cm_busy"]))
        # The company at home is not asked for a proposal.
        g.db[1].update(cm_job=1,currentMoney=0.008)
        g.events.clear()
        g.run(1,"d_own")
        self.assertEqual((g.db[1]["cm_phase"],g.events),(0,[]))
        # A scene's answer engages nobody and drops its case.
        g=self.game()
        g.run(1,"registry")
        g.run(2,"setup")
        g.db[2].update(currentMoney=0.014,cm_take=200)
        g.run(2,"case_hire")
        self.assertEqual((g.db[2]["cm_quote"],g.db[2]["cm_phase"],g.db[2]["cm_case"],g.db[2]["currentMoney"]),(14,0,0,0.014))
        self.assertFalse(any(g.db[0]["cm_busy"]))

    def test_every_debit_uses_the_spending_call(self):
        """cwic_merc_national is for receipts: no script passes it a price, and no gate reads the cash alone."""
        folders=("common/scripted_effects","common/scripted_triggers","common/decisions","events")
        calls=[]
        for folder in folders:
            for path in (MOD/folder).glob("*Mercenaries*.txt"):
                lines=path.read_text(encoding="utf-8-sig").splitlines()
                for i,line in enumerate(lines):
                    if "currentMoney" in line:
                        self.assertEqual(path.name,"CWIC_Mercenaries_ai.txt",line)
                    if "cwic_merc_national = yes" in line:
                        calls.append(path.name)
                        self.assertRegex(" ".join(lines[max(0,i-1):i+1]),r"cm_transfer = (5|cm_escrow) ")
        self.assertEqual(sorted(calls),["CWIC_Mercenaries_orders.txt","CWIC_Mercenaries_results.txt"])


class Interface(unittest.TestCase):
    """The decision files and the register windows as written: every name one file uses is defined in another."""
    def text(self,path):
        return (MOD/path).read_text(encoding="utf-8-sig")

    def keys(self):
        return set(re.findall(r"^ ([\w.]+):0 ",self.text("localisation/english/CWIC_Mercenaries_l_english.yml"),re.M))

    def test_decisions_have_texts_effects_and_events(self):
        keys=self.keys()
        categories=dict((k,v) for k,_,v in read(MOD/"common/decisions/categories/CWIC_Mercenaries.txt"))
        guis=self.text("common/scripted_guis/Mercenaries_register.txt")
        decisions=read(MOD/"common/decisions/CWIC_Mercenaries.txt")
        self.assertEqual([k for k,_,_ in decisions],list(categories))
        for name,body in categories.items():
            self.assertIn(name,keys)
            self.assertIn(name+"_desc",keys)
            header=dict((k,v) for k,_,v in body)["scripted_gui"]
            self.assertRegex(guis,r"\b"+header+r" = \{\n\t\tcontext_type = decision_category")
        seen=0
        for _,_,group in decisions:
            for name,_,body in group:
                seen+=1
                fields=dict((k,v) for k,_,v in body)
                self.assertIn(name,keys)
                self.assertIn(name+"_desc",keys)
                self.assertIn("complete_effect",fields,name)
                # A person plays these; the AI keeps its own weekly and monthly routines.
                self.assertEqual(fields["ai_will_do"],[("factor","=","0")],name)
                if "custom_cost_text" in fields:
                    self.assertIn(fields["custom_cost_text"],keys)
                    self.assertIn(fields["custom_cost_text"]+"_blocked",keys)
                    self.assertIn("custom_cost_trigger",fields)
                if "target_array" in fields:
                    self.assertIn("target_trigger",fields,name)
        self.assertGreater(seen,25)
        events=self.text("events/CWIC_Mercenaries.txt")+self.text("events/CWIC_Mercenaries_orders.txt")
        defined=re.findall(r"^\tid = (cwic_merc\.\d+)",events,re.M)
        self.assertEqual(len(defined),len(set(defined)))
        effects=self.text("common/scripted_effects/CWIC_Mercenaries_orders.txt")+events
        for fired in set(re.findall(r"country_event = \{ id = (cwic_merc\.\d+)",effects)):
            self.assertIn(fired,defined)
        for name in re.findall(r"\b(cwic_merc_\w+)\s*=\s*(?:yes|no)",self.text("events/CWIC_Mercenaries_orders.txt")):
            self.assertIn(name,DEFS)
        for key in re.findall(r"(?:name|title|desc|custom_effect_tooltip) = ([\w.]+)",self.text("events/CWIC_Mercenaries_orders.txt")):
            self.assertIn(key,keys)

    def test_every_order_has_its_decision(self):
        decisions=self.text("common/decisions/CWIC_Mercenaries.txt")
        for job,(_,_,fee,*_) in enumerate(JOBS,1):
            body=decisions[decisions.index(f"\tCM_order_{job} = {{"):]
            body=body[:body.index("ai_will_do")]
            self.assertIn(f"set_variable = {{ cm_pick = {job} }}",body)
            # The price shown is the fee the quote will give (a field formation of the first grade costs six more).
            self.assertIn(f"cmt_bill = {fee+6 if job in (10,11) else fee} }}",body)

    def test_register_windows(self):
        layout=self.text("interface/CWIC_Mercenaries_register.gui")
        guis=self.text("common/scripted_guis/Mercenaries_register.txt")
        sprites=self.text("interface/CWIC_Mercenaries.gfx")
        keys=self.keys()
        self.assertTrue(read(MOD/"interface/CWIC_Mercenaries_register.gui"))
        self.assertTrue(read(MOD/"common/scripted_guis/Mercenaries_register.txt"))
        names=re.findall(r'\bname = "(\w+)"',layout)
        self.assertEqual(len([n for n in names if n!="Background"]),len(set(names)-{"Background"}))
        for window in re.findall(r'window_name = "(\w+)"',guis):
            self.assertIn(f'containerWindowType = {{\n\t\tname = "{window}"',layout)
        for entry in re.findall(r"entry_container = (\w+)",guis):
            self.assertIn(f'containerWindowType = {{\n\t\tname = "{entry}"',layout)
        for grid in re.findall(r"\t\t\t(\w+_grid) = \{",guis):
            self.assertIn(f'name = "{grid}"',layout)
        # A button without its effect does nothing, an effect without its button is never run.
        buttons=re.findall(r'buttonType = \{\n\t+name = "(\w+)"',layout)
        clicks=re.findall(r"\b(\w+)_click = \{",guis)
        self.assertEqual(sorted(b for b in buttons if not b.endswith("_on")),sorted(clicks))
        for element in re.findall(r"\t\t\t(cm_reg_\w+) = \{\n\t+(?:frame|image) =",guis)+re.findall(r"\b(cm_reg_\w+)_visible = \{",guis):
            self.assertIn(f'name = "{element}"',layout)
        for name in re.findall(r'spriteType = "(GFX_cm_\w+)"',layout):
            self.assertIn(f'name = "{name}"',sprites)
        for key in re.findall(r'(?:text|buttonText|pdx_tooltip) = "(\w+)"',layout):
            self.assertIn(key,keys)
        for name in re.findall(r"\b(cwic_merc_\w+)\s*=\s*yes",guis):
            self.assertIn(name,DEFS)
        # The register only shows: its buttons open, close and turn pages.
        allowed={"cwic_merc_d_toggle_register","cwic_merc_d_close_register","cwic_merc_d_page"}
        self.assertLessEqual(set(re.findall(r"\b(cwic_merc_\w+)\s*=\s*yes",guis[guis.index("effects"):]))-{"cwic_merc_has_company"},allowed)
        self.assertNotIn("add_to_variable",guis)

    def test_row_pictures_are_sprites(self):
        sprites=self.text("interface/CWIC_Mercenaries.gfx")
        text=self.text("localisation/english/CWIC_Mercenaries_l_english.yml")
        faces=re.findall(r'^ CM_rface_\w+:0 "(\w+)"',text,re.M)
        self.assertEqual(len(faces),73)
        for face in faces:
            self.assertIn(f'name = "{face}"',sprites)

    def test_decision_icons_are_icons(self):
        # The game draws a decision's icon at its full size. gfx/interface/decisions/mercenaries.dds is a
        # 500 x 250 picture: used as an icon it covered four rows of the list (seen in the game, 2026-12-21).
        sprites={}
        for path in (MOD/"interface").glob("*.gfx"):
            for name,file in re.findall(r'name\s*=\s*"(GFX_decision_\w+)"\s*texturefile\s*=\s*"([^"]+)"',
                                        path.read_text(encoding="utf-8-sig",errors="replace")):
                sprites[name.lower()]=file
        icons=set(re.findall(r"\bicon = (\w+)",self.text("common/decisions/CWIC_Mercenaries.txt")))
        self.assertGreater(len(icons),10)
        self.assertNotIn("mercenaries",icons)
        measured=0
        for icon in icons:
            file=sprites.get("gfx_decision_"+icon.lower())
            if file is None or not (MOD/file).is_file():
                continue    # the base game's icon, or a checkout without the pictures
            head=(MOD/file).read_bytes()[:20]
            if head[:4]!=b"DDS ":
                continue
            height,width=int.from_bytes(head[12:16],"little"),int.from_bytes(head[16:20],"little")
            self.assertLessEqual(max(width,height),64,(icon,file,width,height))
            measured+=1
        if (MOD/"gfx/interface/decisions/mercenary.dds").is_file():
            self.assertGreater(measured,0)

    def test_every_icon_is_one_the_mod_defines(self):
        # The mod has its own interface/decisions.gfx, so an icon only the base game's file names is not there.
        sprites=" ".join(p.read_text(encoding="utf-8-sig",errors="replace") for p in (MOD/"interface").glob("*.gfx"))
        for icon in set(re.findall(r"\bicon = (\w+)",self.text("common/decisions/CWIC_Mercenaries.txt"))):
            self.assertRegex(sprites,r'(?i)name\s*=\s*"GFX_decision_'+icon+'"',icon)
        categories=self.text("common/decisions/categories/CWIC_Mercenaries.txt")
        self.assertEqual(len(re.findall(r"\bicon = (\w+)",categories)),4)
        for icon in re.findall(r"\bicon = (\w+)",categories):
            self.assertRegex(sprites,r'(?i)name\s*=\s*"GFX_decision_category_'+icon+'"',icon)
            # Seen in the game on 2026-12-22: the mod's own equipment_purchasing is a picture of 110 by 100,
            # and the game drew all of it over the category's heading. An icon is about 52 by 40. A sprite
            # whose picture is the base game's is not in the mod's folders and cannot be measured here.
            named=re.search(r'(?i)name\s*=\s*"GFX_decision_category_'+icon+r'"\s*texturefile\s*=\s*"([^"]+)"',sprites)
            picture=MOD/named.group(1)
            if picture.exists():
                width=int.from_bytes(picture.read_bytes()[16:20],"little")
                self.assertLessEqual(width,64,(icon,width))

    def test_child_windows_load_after_their_parents(self):
        # A scripted window that names a parent must be read after it; files are read in name order.
        self.assertGreater("Mercenaries_register.txt".lower(),"IC_Espionage_Expansion.txt".lower())
        guis=self.text("common/scripted_guis/Mercenaries_register.txt")
        for parent in set(re.findall(r'parent_scripted_gui = "(cm_\w+)"',guis)):
            first=guis.index("\t"+parent+" = {")
            self.assertTrue(all(m.start()>first for m in re.finditer(f'parent_scripted_gui = "{parent}"',guis)))

# --- The papers (texts.py) ---------------------------------------------------------------------

# A name in a text, the firm it belongs to (number in FIRM_TABLE) and the years of that name.
FIRM_WORDS = {"Civil Air Transport": (1,), "Airwork": (2,), "Transocean": (3,), "WatchGuard": (6,), "Vinnell": (7,),
              "Executive Outcomes": (8,), "Aigle Azur": (9,), "California Eastern": (10, None, "1960.12.31"),
              "Dynalectron": (10, "1961.1.1", "1986.12.31"), "DynCorp": (10, "1987.1.1", None),
              "Flying Tiger": (11,), "Southern Air Transport": (12,), "Air America": (13,), "Intermountain": (14,),
              "COFRAS": (15,), "KMS": (16,), "Control Risks": (17,), "Safair": (18,), "Defence Systems": (19,),
              "Gurkha Security": (20,), "MPRI": (21,), "Sandline": (22,), "Saladin": (23,), "Levdan": (24,),
              "Spearhead": (25,), "SECRETS": (26,), "Security Advisory Services": (27,)}
# A firm that existed before it took work of this kind may be named from its founding.
FOUNDED = {7: "1931.1.1"}
# An office and the days on which a paper could name it.
OFFICE_WORDS = {"Secretary of State": [("1964.4.1", None)], "S of S": [("1964.4.1", None)],
                "Minister of Defence": [(None, "1964.3.31")], "PS/Minister": [(None, "1964.3.31")],
                "Under-Secretary": [("1964.4.1", None)],
                "Foreign and Commonwealth Office": [("1968.10.17", None)],
                "FOREIGN AND COMMONWEALTH OFFICE": [("1968.10.17", None)],
                "Foreign Office": [(None, "1968.10.16")], "FOREIGN OFFICE": [(None, "1968.10.16")],
                "D/DS6": [("1964.4.1", "1985.1.1")],
                "International Security Affairs": [("1953.6.30", "1993.7.5"), ("1994.4.11", None)],
                "Regional Security Affairs": [("1993.7.6", "1994.4.10")],
                "Defense Attache": [("1965.7.1", None)], "Army Attache": [(None, "1965.6.30")],
                "Senator Church": [("1975.1.27", "1976.4.29")]}
# What a paper kept for one period may say outright, with the days on which it is true.
PAPER_WORDS = {"Under Secretary of Defense for Policy": ("1978.8.14", None), "ASD (ISA)": ("1953.6.30", "1993.7.5"),
               "Senator Church": ("1975.1.27", "1976.4.29"), "FOREIGN OFFICE": (None, "1968.10.16")}
# The event page as measured in the game on 2026-12-22 (Poynter 14 on the house frame): about 80
# characters to a line, 18 pixels a line and 41 an option, 381 for the frame around a paper with
# five options, the top of the page 310 above the middle of the screen. On a screen 1080 high that
# leaves 674 pixels for lines and options together: 26 lines with five options, 32 with two.
PAGE_CHARS = 80
PAGE_LINE = 18
PAGE_OPTION = 41
PAGE_ROOM = 674
# The longest label that stayed on one line of an option in that run was 40 characters; one of 50 broke.
OPTION_CHARS = 42
# The most options each paper can show at once (the simulator proves the two that hide some).
OPTIONS_SHOWN = {20: 5, 22: 5, 33: 5, 35: 5}
SPAN = {"a": ("1949.1.1", "1959.12.31"), "b": ("1960.1.1", "1979.12.31"), "c": ("1980.1.1", "1999.12.31")}
BANNED = [r"\bnot (?:\w+ ){1,5}but\b", r"\bthe men\b", r"\bnot only\b", r"\bno mere\b", r"\bmore than (?:a|an|just) \w+[,;] (?:it|he|they)\b"]


def number(date):
    y, m, d = map(int, date.split("."))
    return y * 10000 + m * 100 + d


def inside(date, first, last):
    return (first is None or number(first) <= number(date)) and (last is None or number(date) <= number(last))


class Papers(unittest.TestCase):
    """The papers as written: every country reads one, and none names what did not yet exist."""

    def selectors(self):
        out = {}
        for text in common.SELECTORS:
            name = re.match(r"defined_text = \{\n\tname = CM_(\w+)\n", text).group(1)
            rows = re.findall(r"text = \{ trigger = \{ (.*) \} localization_key = (\S+) \}", text)
            out[name] = (rows, re.search(r"text = \{ localization_key = (\S+) \}", text).group(1))
        return out

    def readings(self, rows, default, family, date):
        """Every text the scripted text could show to this family on this day."""
        seen = []
        for test, key in rows:
            rest = test
            holds = True
            for who in re.findall(r"cwic_merc_fam_(\w+) = yes", test):
                holds = holds and who == family
            for sign, day in re.findall(r"date ([<>]) ([\d.]+)", test):
                holds = holds and (number(date) < number(day) if sign == "<" else number(date) > number(day))
            rest = re.sub(r"cwic_merc_fam_\w+ = yes|date [<>] [\d.]+", "", rest).strip()
            if holds:
                seen.append(common.LOC[key])
                if not rest:
                    return seen
        return seen + [common.LOC[default]]

    def days(self, rows):
        """The days worth looking at: each new year, and both sides of every day a text turns on."""
        days = {f"{year}.1.1" for year in range(1949, 2000)}
        marks = [day for test, _key in rows for day in re.findall(r"date [<>] ([\d.]+)", test)]
        marks += [day for spans in OFFICE_WORDS.values() for span in spans for day in span if day]
        marks += [row[field] for row in FIRM_TABLE for field in ("opens", "closes") if row[field]]
        for day in marks:
            days.update((tables.day(day, -1), day, tables.day(day, 1)))
        return sorted(d for d in days if inside(d, "1949.1.1", "1999.12.31"))

    def test_every_paper_can_be_read_by_every_country(self):
        for n, paper in texts.DOCS.items():
            for field in ("t", "d"):
                table = paper[field]
                if isinstance(table, str):
                    continue
                self.assertIn("gen", table, (n, field))
                served = texts.cover(table)
                self.assertEqual(sum(len(cells) for cells in served.values()), len(texts.CELLS), n)
            # The squad paper holds ten trades and offers those of one arm (OPTIONS_SHOWN).
            self.assertLessEqual(len(paper["o"]), 11 if n == 35 else 6, n)
            for j, label in paper["o"].items():
                if not isinstance(label, str):
                    self.assertIn("gen", label, (n, j))
                    self.assertTrue(set(label) <= set(FAMILIES) | {"gen"}, (n, j))

    def test_title_and_text_have_the_same_versions(self):
        # A title of one family over the text of another would be read as one paper.
        for n, paper in texts.DOCS.items():
            if isinstance(paper["t"], str) or isinstance(paper["d"], str):
                continue
            for family, period in texts.CELLS:
                title = texts.resolve(paper["t"], family, period)
                text = texts.resolve(paper["d"], family, period)
                self.assertEqual(title.split("_")[0], text.split("_")[0], (n, family, period))

    def written(self):
        """Every text the generator holds: the papers, their labels and, in LOC, every line of the tab."""
        for n, paper in texts.DOCS.items():
            for field in ("t", "d"):
                table = paper[field] if not isinstance(paper[field], str) else {"gen": paper[field]}
                for name, text in table.items():
                    yield f"paper {n} {field} {name}", text
            for j, label in paper["o"].items():
                for name, text in (label.items() if not isinstance(label, str) else [("gen", label)]):
                    yield f"paper {n} option {j} {name}", text
        for key, text in common.LOC.items():
            yield key, text

    def test_papers_are_plain_typescript(self):
        for where, text in self.written():
            # The headings of the tab mark their figures in yellow; nothing else here has a colour code.
            text = text.replace("\u00a7", "") if where.startswith("CM_hdr_") else text
            self.assertTrue(text.isascii(), where)
            self.assertNotIn('"', text, where)
            # A paper has no colour codes and no columns lined up with spaces (three is the form's own gap).
            self.assertNotRegex(text, r" {4,}", where)
            for turn in BANNED:
                self.assertNotRegex(text.lower(), turn, where)

    def longest(self, text, held, strings, family=None, depth=0):
        """The text with every scripted text at its longest reading and a likely value for every figure.
        With a family, only the readings a country of that family can be shown."""
        def fill(found):
            rows = held.get(found.group(1))
            if not rows or depth > 6:
                return found.group(0)
            keys = [key for test, key in rows
                    if not family or all(who == family for who in re.findall(r"cwic_merc_fam_(\w+) = yes", test))]
            return max((self.longest(strings[key].replace("$$", "$"), held, strings, family, depth + 1) for key in keys),
                       key=len)
        text = re.sub(r"\[(CM_\w+)\]", fill, text)
        text = re.sub(r"\[\?[^\]]*\|\d\]", "88", text)
        text = re.sub(r"\[[^\]]*Get\w*Name\w*\]", "the Federal Republic of Germany", text)
        text = re.sub(r"\[[^\]]*GetAdjective\]", "Equatorial Guinean", text)
        return text.replace(texts.DATE, "12 September 1976")

    def built(self):
        """The strings and the scripted texts as the game files hold them."""
        yml = (MOD / "localisation/english/CWIC_Mercenaries_l_english.yml").read_text(encoding="utf-8-sig")
        strings = dict(re.findall(r'^ (\S+?):0 "(.*)"$', yml, re.M))
        script = (MOD / "common/scripted_localisation/CWIC_Mercenaries.txt").read_text(encoding="utf-8")
        held = {name: [(test or "", key) for test, key in
                       re.findall(r"text = \{ (?:trigger = \{ (.*) \} )?localization_key = (\S+) \}", body)]
                for name, body in re.findall(r"defined_text = \{\n\tname = (\w+)\n(.*?)\n\}", script, re.S)}
        return strings, held

    def test_papers_fit_the_page(self):
        # As the game would show them at their longest: every scripted text at its longest reading.
        # A paper with its options has to stand on a screen 1080 high without being dragged.
        strings, held = self.built()
        seen = 0
        for key, text in strings.items():
            found = re.match(r"cwic_merc\.(\d+)\.d(?:_([a-z]+))?", key)
            if not found or int(found.group(1)) not in texts.DOCS:
                continue
            seen += 1
            n = int(found.group(1))
            full = self.longest(text.replace("$$", "$"), held, strings, found.group(2) or "gen")
            self.assertNotIn("[CM_", full, key)
            self.assertGreater(len(full.replace("\\n", " ").split()), 100, key)
            lines = sum(max(1, len(textwrap.wrap(line, PAGE_CHARS))) for line in full.split("\\n"))
            options = OPTIONS_SHOWN.get(n, len(texts.DOCS[n]["o"]))
            self.assertLessEqual(options, 5, key)
            self.assertLessEqual(lines * PAGE_LINE + options * PAGE_OPTION, PAGE_ROOM, (key, lines, options))
        self.assertGreaterEqual(seen, len(texts.DOCS))

    def test_a_firm_line_is_short_enough_for_the_order_paper(self):
        for row in FIRM_TABLE:
            for _last, line in ([(None, row["line"])] if isinstance(row["line"], str) else row["line"]):
                self.assertLessEqual(len(line), texts.FIRM_LINE_MOST, line)

    def test_option_labels_stay_on_one_line(self):
        strings, held = self.built()
        seen = 0
        for key, text in strings.items():
            found = re.match(r"cwic_merc\.(\d+)\.(?:[a-c]|o\d)$", key)
            if not found or int(found.group(1)) not in texts.DOCS:
                continue
            seen += 1
            full = self.longest(text.replace("$$", "$"), held, strings)
            self.assertLessEqual(len(full), OPTION_CHARS, (key, full))
        self.assertGreater(seen, 20)

    def test_the_date_line_is_the_day_the_month_and_the_year(self):
        # [GetDateText] prints the hour ("23:00, 24 May, 1949"); the day comes from cwic_merc_today.
        strings, _held = self.built()
        for key, text in strings.items():
            self.assertNotIn("[GetDateText]", text, key)
            self.assertNotIn("[DATE]", text, key)
        events = (MOD / "events/CWIC_Mercenaries.txt").read_text(encoding="utf-8") + \
            (MOD / "events/CWIC_Mercenaries_orders.txt").read_text(encoding="utf-8")
        for n, paper in texts.DOCS.items():
            body = events.split(f"id = cwic_merc.{n}\n", 1)[1].split("\ncountry_event", 1)[0]
            versions = paper["d"].values() if not isinstance(paper["d"], str) else [paper["d"]]
            if any(texts.DATE in version for version in versions):
                self.assertIn("cwic_merc_today = yes", body, n)
        effects = (MOD / "common/scripted_effects/CWIC_Mercenaries_firms.txt").read_text(encoding="utf-8")
        body = effects.split("cwic_merc_today = {", 1)[1]
        # The effect as the game would run it, for every day of a year of 365 days.
        steps = [(int(over), int(less)) for over, less in re.findall(
            r"check_variable = \{ cm_day > (\d+) \} \}\n\t\tsubtract_from_temp_variable = \{ cm_day = (\d+) \}", body)]
        self.assertEqual(len(steps), 11)
        calendar = [(month, day) for month, length in enumerate(tables.MONTHS, 1) for day in range(1, length + 1)]
        self.assertEqual(len(calendar), 365)
        for of_year, (month, day) in enumerate(calendar):
            left = (1949 * 365 + of_year) % 365
            for over, less in steps:
                if left > over:
                    left -= less
                    break
            self.assertEqual(left + 1, day, (month, day))
        # 23:00 on 24 May 1949 read global.num_days = 711528 in the game (2026-12-22).
        self.assertEqual(1949 * 365 + calendar.index((5, 24)), 711528)

    def test_invented_staff_are_not_in_the_name_pools(self):
        # A paper's invented clerk must never be the company's own director or one of its staff.
        family_names = {name.lower() for _tag, _given, family in POOLS for name in family}
        papers = " ".join(text for where, text in self.written() if where.startswith("paper "))
        # A name that changes with the period is in a scripted text, not in the paper itself.
        dated = " ".join(text for _where, text in self.written())
        for person in texts.INVENTED:
            self.assertTrue(person in papers or person in dated, person)
            self.assertNotIn(person.split()[-1].lower(), family_names, person)
        for tag, given, family in POOLS:
            if tag not in ("USA", "ENG"):
                continue
            for name in family:
                # A family name of the pool as a signature (capitals), or after a first name of the pool.
                self.assertFalse(re.search(rf"\b{name.upper()}\b", papers), name)
                for first in given:
                    self.assertFalse(f"{first} {name}" in papers, f"{first} {name}")

    def test_no_single_dollar_sign_reaches_the_game(self):
        # One dollar sign opens a key reference; the game prints a doubled one as a dollar sign.
        yml = (MOD / "localisation/english/CWIC_Mercenaries_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertNotRegex(yml, r"(?<!\$)\$(?!\$)")

    def test_a_firm_is_named_only_in_its_years(self):
        held = self.selectors()
        for name in ("rival", "precedent", "brochures", "like_private", "like_front", "cia_pattern", "uk_private"):
            rows, default = held[name]
            for family in (*FAMILIES, "gen"):
                for date in self.days(rows):
                    for text in self.readings(rows, default, family, date):
                        for word, (firm, *years) in FIRM_WORDS.items():
                            if word not in text:
                                continue
                            row = FIRM_TABLE[firm - 1]
                            first, last = years or (None, None)
                            self.assertTrue(inside(date, FOUNDED.get(firm, row["opens"]), row["closes"]) and
                                            inside(date, first, last), (name, family, date, word))

    def test_an_office_is_named_only_in_its_years(self):
        held = self.selectors()
        for name in ("uk_minister", "uk_minister_cap", "uk_to", "uk_ps", "uk_pus", "uk_fo", "uk_fo_caps", "uk_ref",
                     "us_isa", "us_isa_short", "us_isa_sign", "us_attache", "gc_reason"):
            rows, default = held[name]
            for date in self.days(rows):
                for text in self.readings(rows, default, "gen", date):
                    for word, spans in OFFICE_WORDS.items():
                        # "Foreign Office" must not be found inside the longer name.
                        if word in text and not (word == "Minister of Defence" and name == "us_isa"):
                            self.assertTrue(any(inside(date, *span) for span in spans), (name, date, word))
        # What a paper says outright must be true through every period it serves.
        for n, paper in texts.DOCS.items():
            if isinstance(paper["d"], str):
                continue
            for version, cells in texts.cover(paper["d"]).items():
                for word, (first, last) in PAPER_WORDS.items():
                    if word in paper["d"][version]:
                        for _family, period in cells:
                            self.assertTrue(inside(SPAN[period][0], first, last) and inside(SPAN[period][1], first, last),
                                            (n, version, word, period))

    def test_real_company_names_follow_the_firm_table(self):
        # The own company of a country is never one of the old invented names.
        for name in ("Harbor Guard", "Continental Field Services", "Equator Transport"):
            for where, text in self.written():
                self.assertNotIn(name, text, where)

    def test_events_with_papers_are_in_the_game_files(self):
        events = (MOD / "events/CWIC_Mercenaries.txt").read_text(encoding="utf-8") + \
            (MOD / "events/CWIC_Mercenaries_orders.txt").read_text(encoding="utf-8")
        yml = (MOD / "localisation/english/CWIC_Mercenaries_l_english.yml").read_text(encoding="utf-8-sig")
        for n, paper in texts.DOCS.items():
            self.assertIn(f"id = cwic_merc.{n}\n", events, n)
            self.assertRegex(yml, rf" cwic_merc\.{n}\.d:0 ", n)
            if paper["sources"]:
                # The bibliography reads the comment directly above the event.
                self.assertRegex(events, rf"# Sources:\n(#   .*\n)+country_event = \{{\n\tid = cwic_merc\.{n}\n", n)

    def test_own_names_stay_inside_firm_windows(self):
        # Every real own-company name must sit within its firm's active window; SAT was sold by CIA on 31 Dec 1973.
        for tag, first, last, forms, firm in OWN_NAMES:
            row = FIRM_TABLE[firm - 1]
            if row["opens"]:
                self.assertIsNotNone(first, (tag, firm))
                self.assertGreaterEqual(number(first), number(row["opens"]), (tag, firm, first, row["opens"]))
            if row["closes"]:
                self.assertIsNotNone(last, (tag, firm))
                self.assertLessEqual(number(last), number(row["closes"]), (tag, firm, last, row["closes"]))
            if firm == 12 and forms and 5 in forms:
                self.assertLessEqual(number(last or "9999.12.31"), number("1973.12.31"), (tag, firm, last))

    def test_firm_lines_have_no_future_years(self):
        # No firm line may cite a calendar year later than the start of its active date window.
        for i, row in enumerate(FIRM_TABLE, 1):
            start = row["opens"] or "1949.1.1"
            lines = [(None, row["line"])] if isinstance(row["line"], str) else row["line"]
            for last, line in lines:
                start_year = int(start.split(".")[0])
                for year in map(int, re.findall(r"\b(19\d\d)\b", line)):
                    self.assertLessEqual(year, start_year, (i, row["name"], start, year, line))
                if last:
                    start = tables.day(last, 1)

    def test_us_and_uk_have_native_papers_in_every_period(self):
        for n in (1, 2, 10, 20, 22, 23):
            for field in ("t", "d"):
                table = texts.DOCS[n][field]
                for family in ("us", "uk"):
                    for period in PERIODS:
                        resolved = texts.resolve(table, family, period)
                        self.assertTrue(resolved.startswith(family), (n, field, family, period, resolved))

    def test_french_and_soviet_families_have_every_general_paper(self):
        # The 23 papers any country can receive. The papers of the four cases have one client and one version.
        for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 21, 22, 23, 24, 25, 26, 30, 31, 32, 33, 34, 35):
            for field in ("t", "d"):
                for family in ("fr", "sov"):
                    for period in PERIODS:
                        resolved = texts.resolve(texts.DOCS[n][field], family, period)
                        self.assertTrue(resolved.startswith(family), (n, field, family, period, resolved))

    def test_a_family_paper_names_only_its_own_offices(self):
        # [CM_fr_ministry] in an American paper would print a French ministry over an American signature.
        for n, held in texts.DOCS.items():
            for field in ("t", "d", "o"):
                tables = [held[field]] if field != "o" else list(held["o"].values())
                for table in tables:
                    if isinstance(table, str):
                        table = {"gen": table}
                    for name, text in table.items():
                        own = name.split("_")[0]
                        for family in texts.FAMILIES:
                            if family != own:
                                self.assertNotIn(f"[CM_{family}_", text, (n, field, name))

    def test_soviet_family_gets_no_western_brochures_or_precedents(self):
        held = self.selectors()
        for sel in ("brochures", "precedent", "rival"):
            rows, default = held[sel]
            for date in ("1949.5.23", "1965.1.1", "1980.1.1", "1991.1.1"):
                shown = self.readings(rows, default, "sov", date)
                for text in shown:
                    for word in FIRM_WORDS:
                        self.assertNotIn(word, text, (sel, date, word, text))


class Tab(unittest.TestCase):
    """The decisions tab as the built files hold it: the lead's ruling of 2026-12-22 (tab.py)."""
    VERBS = {"Add", "Answer", "Build", "Buy", "Change", "Charter", "Clear", "Commission", "Convene", "Design", "Draw", "End",
             "Enlarge", "Extend", "Fit", "Give", "Hire", "Keep", "Lay", "Lengthen", "License", "Make", "Move", "Offer", "Open",
             "Order", "Pave", "Place", "Post", "Put", "Raise", "Read", "Recall", "Reopen", "Reorganize", "Repair", "Replace",
             "Retire", "Retrain", "Rig", "Roof", "Sell", "Send", "Settle", "Standardise", "Standardize", "Take", "Vote",
             "Withdraw"}
    BRITISH = ["armour", "lorr", "theatre", "defence", "organis", "standardis", "programme", "quartermaster", "fortnight",
               "works foreman", "pick-up", "wireless", "neighbour", "finance ministry", "the staff officer", "newspapermen"]
    AMERICAN = [r"\btrucks?\b", r"\bjeeps?\b", r"\barmor", r"\btheater\b", "standardiz", "supply officer", "Budget Bureau",
                r"\bbaseball\b"]
    # Lines of the tab that the game shows and print_tab does not list: one country's, or aimed at another country.
    OTHERS = ("CM_invite", "CM_answer", "CM_recall", "CM_kahle", "CM_charter", "CM_revive", "CM_withdraw", "CM_terminate",
              "CM_renew", "CM_quiet_off", "CM_design_1", "CM_design_2", "CM_design_3", "CM_promotions", "CM_discharge")

    def lines(self):
        """Every key of the tab."""
        for category, _, group in print_tab.read(MOD / "common/decisions/CWIC_Mercenaries.txt"):
            yield category
            for key, _, _body in group:
                yield key

    def readings(self, key, family, depth=0):
        """Every reading of a line for a country of this family, whatever the state of its firm."""
        out = [""]
        for part in re.split(r"(\[[^\[\]]+\])", print_tab.LOC[key]):
            rows = print_tab.TEXTS.get(part.strip("[]").split(".")[-1]) if part.startswith("[") else None
            seen = [part]
            if rows and depth < 6:
                held, own = [], []
                for trigger, k in rows:
                    who = [a[len("cwic_merc_fam_"):] for a, _, _v in trigger or [] if a.startswith("cwic_merc_fam_")]
                    rest = [e for e in trigger or [] if not e[0].startswith("cwic_merc_fam_")]
                    # The family's own row stands before the general row of the same condition, which it never reads.
                    if who and who != [family] or rest in own:
                        continue
                    held.append(k)
                    if who:
                        own.append(rest)
                # A list of names (the firms, the staff) stands for itself: one of them is enough.
                held = held if part.startswith("[CM_tab_") or part.startswith("[CM_build") or part.startswith("[CM_squad") else held[:2]
                seen = [x for k in held for x in self.readings(k, family, depth + 1)]
            out = [a + b for a in out for b in seen[:14]][:200]
        return out

    def test_no_line_says_the_company_or_the_compound(self):
        # A firm is called by its name and a place by its town.
        words = re.compile(r"\b(?:the|our) (?:company|compound|corporation)\b", re.I)
        for key in self.lines():
            for field in (key, key + "_desc"):
                for family in ("us", "gen"):
                    for text in self.readings(field, family):
                        self.assertNotRegex(text, words, field)
        for key, text in [*tab.TIPS.items(), *((k, v) for k, v in common.LOC.items() if k.startswith(("CM_tab_", "CM_hdr_")))]:
            self.assertNotRegex(text, words, key)

    def test_titles_are_orders(self):
        # A verb first and one act: never a label ("Works: Barracks").
        for key in self.lines():
            if key in tab.CATEGORIES:
                continue
            for family in ("us", "gen"):
                for title in self.readings(key, family):
                    self.assertIn(title.split()[0], self.VERBS, (key, title))
                    self.assertNotIn(":", title, key)
                    self.assertFalse(title.endswith("."), key)

    def test_each_side_of_the_ocean_reads_its_own_spelling(self):
        for key in self.lines():
            for field in (key, key + "_desc"):
                # The Kahle Brigade is East Germany's: no American reads that line.
                for text in self.readings(field, "us") if key != "CM_kahle" else ():
                    for word in self.BRITISH:
                        self.assertNotIn(word, text.lower(), field)
                for text in self.readings(field, "gen"):
                    for word in self.AMERICAN:
                        self.assertNotRegex(text, word, field)

    def test_descriptions_are_short(self):
        # Two or three sentences and the terms. The page of a long scene is an event.
        for key in self.lines():
            for text in self.readings(key + "_desc", "us"):
                self.assertLessEqual(len(text.split("\\n\\n")[0].split()), 62, (key, text))

    def test_a_new_firm_is_offered_only_what_it_can_do(self):
        g = print_tab.game("new")
        g.db[1]["infantry_equipment_1"] = 200
        shown = dict(print_tab.lines(g))
        self.assertEqual(set(shown), set(tab.CATEGORIES))
        for category, rows in shown.items():
            self.assertTrue(rows, category)
            for key, opened, _price in rows:
                self.assertTrue(opened, key)

    def test_every_line_prints_whole(self):
        for state in ("new", "grown", "trouble"):
            for family in ("us", "gen"):
                g = print_tab.game(state)
                g.db[1]["cm_project"] = g.db[1]["cm_project"] or 6
                r = print_tab.Reader(g, family)
                keys = [k for category, rows in print_tab.lines(g) for k in [category, *(key for key, *_ in rows)]]
                for key in [*keys, *self.OTHERS]:
                    for field in (key, key + "_desc"):
                        text = r.key(field)
                        self.assertNotRegex(text, r"\[|\]|  |\$\$| \.| ,|\.\.", (state, family, field, text))
                        self.assertGreater(len(text), 5, field)

    def test_the_price_of_a_line_is_what_its_effect_takes(self):
        # The firm's money: what the line shows is what cwic_merc_d_... spends.
        for name, effect, pick in (("CM_buy_3", "d_buy", 3), ("CM_build_2", "d_build", 2), ("CM_build_8", "d_build", 8),
                                   ("CM_fund_1", "d_fund", 1), ("CM_drill", "d_drill", 0), ("CM_settlement", "d_settlement", 0)):
            g = print_tab.game("new")
            r = print_tab.Reader(g)
            price = dict((k, p) for _c, rows in print_tab.lines(g) for k, _o, p in rows)[name]
            asked = float(r.key(price).strip("$M"))
            before = g.db[1]["cm_funds"]
            g.db[1]["cm_pick"] = pick
            g.run(1, effect)
            self.assertAlmostEqual(before - g.db[1]["cm_funds"], asked, msg=name)


class Campaigns(unittest.TestCase):
    """The campaigns of the record (catalogue.CAMPAIGNS) as the built script runs them."""

    def country(self, tag, date, *flags, war=False):
        g = Game()
        g.db[1]["tag"] = tag
        g.date = date
        for flag in flags:
            g.db[0][flag] = 1
        if war:
            g.wars.add(frozenset((1, 3)))
        return g

    def branches(self, body):
        """The branch of each country in cwic_merc_campaigns: what picks its contract."""
        found = {}
        def walk(rows):
            for key, _, value in rows:
                if isinstance(value, list):
                    limit = [v for k, _, v in value if k == "limit"]
                    tags = [v for k, _, v in limit[0] if k == "tag"] if limit else []
                    if key in ("if", "else_if") and len(tags) == 1:
                        found[tags[0]] = value
                    else:
                        walk(value)
        walk(body)
        return found

    def test_malaya_the_congo_and_saudi_arabia_are_picked_as_before_the_table(self):
        # campaigns_before.txt is the effect as it was kept by hand until 2026-12-23.
        before = self.branches(parse((MOD.parent / "_tools/mercenaries/campaigns_before.txt").read_text(encoding="utf-8")))
        after = self.branches(DEFS["cwic_merc_campaigns"])
        self.assertEqual(set(before), {"MAL", "KAG", "DOC", "SAU"})
        for tag in ("MAL", "DOC", "SAU"):
            self.assertEqual(before[tag], after[tag], tag)
        self.assertNotEqual(before["KAG"], after["KAG"])

    def test_a_plain_campaign_is_asked_by_paper_11_and_counts_to_its_last_paper(self):
        g = self.country("SAU", (1975, 2, 1))
        g.run(1, "campaigns")
        self.assertEqual((g.db[1]["cm_case"], g.db[1]["cm_job"], g.db[1]["cm_offer"]), (4, 1, 0))
        self.assertEqual(g.events, [(1, "cwic_merc.11")])
        # Each brief starts a wait of 180 days before the next.
        self.assertIn("cm_wait", g.db[1])
        g.events.clear()
        g.db[1]["cm_case"] = 0
        g.run(1, "campaigns")
        self.assertEqual((g.db[1]["cm_case"], g.events), (0, []))
        for done in (1, 2, 3):
            g.events.clear()
            g.db[1]["cm_case"] = 4
            g.run(1, "case_result")
            self.assertEqual(g.db[1]["cm_campaign_stage"], done)
            self.assertEqual(g.events, [(1, "cwic_merc.16")] + [(1, "cwic_merc.12")] * (done == 3))
        g.db[1].pop("cm_wait")
        g.db[1]["cm_case"] = 0
        g.events.clear()
        g.run(1, "campaigns")
        self.assertEqual((g.db[1]["cm_case"], g.events), (0, []))    # three contracts, and no fourth

    def test_a_gated_stage_is_asked_once_by_its_scene_and_only_in_its_days(self):
        for case in CAMPAIGNS:
            for k, held in enumerate(case["stages"]):
                if not held["scene"]:
                    continue
                flags = re.findall(r"has_global_flag = (\w+)", re.sub(r"NOT = \{[^}]*\}", "", case["live"]))
                asked = []
                for date in (tables.day(held["first"], -1), held["first"], held["last"], tables.day(held["last"], 1)):
                    g = self.country(case["tag"], tuple(map(int, date.split("."))), *flags, war=True)
                    g.run(1, "campaigns")
                    asked.append((1, f"cwic_merc.{held['scene']}") in g.events)
                    if asked[-1]:
                        self.assertEqual((g.db[1]["cm_case"], g.db[1]["cm_job"], g.db[1]["cm_unit"]),
                                         (case["case"], held["job"], held["unit"]))
                        g.db[1].pop("cm_wait")
                        g.db[1]["cm_case"] = 0
                        g.events.clear()
                        g.run(1, "campaigns")
                        self.assertNotIn((1, f"cwic_merc.{held['scene']}"), g.events)    # never twice
                self.assertEqual(asked, [False, True, True, False], held["scene"])

    def katanga(self, date, take):
        g = self.country("KAG", date, "katanga_seceded", war=True)
        g.run(1, "campaigns")
        g.db[1]["cm_take"] = take
        g.run(1, "case_hire")
        return g

    def test_a_scene_engages_the_formation_of_the_case_and_nothing_is_reported_by_paper(self):
        g = self.katanga((1961, 2, 1), 200)
        home = g.db[1]
        self.assertEqual((home["cm_phase"], home["cm_vendor"], home["cm_job"], home["cm_case"]), (2, 4, 7, 2))
        self.assertEqual(g.db[0]["cm_busy"][4], 1)
        self.assertAlmostEqual(home["currentMoney"], 2 - home["cm_quote"] / 1000)
        g.events.clear()
        while home["cm_phase"] == 2:
            g.run(1, "tick")
        self.assertEqual((home["cm_outcome"], home["cm_campaign_stage"], home["cm_case"]), (1, 1, 0))
        self.assertEqual([e for e in g.events if e[1] in ("cwic_merc.11", "cwic_merc.12", "cwic_merc.14")], [])
        # Work that was not carried out is not counted.
        g = self.katanga((1961, 2, 1), 200)
        g.draw = 99
        while g.db[1]["cm_phase"] == 2:
            g.run(1, "tick")
        self.assertEqual((g.db[1]["cm_outcome"], g.db[1].get("cm_campaign_stage", 0)), (2, 0))

    def test_a_named_formation_comes_with_its_commander_and_he_leaves_with_it(self):
        g = self.katanga((1962, 2, 1), 201)
        home = g.db[1]
        self.assertEqual((home["cm_phase"], home["cm_job"], home["cm_grade"], home["cm_unit"]), (2, 10, 3, 1))
        self.assertEqual(g.trace.count("create_unit"), 1)
        title, who = UNITS[0]
        self.assertIn(f"cm_lead_{who}", home)
        self.assertEqual(g.trace.count("add_corps_commander_role"), 1)
        field = (MOD / "common/scripted_effects/CWIC_Mercenaries_field.txt").read_text(encoding="utf-8")
        self.assertEqual(field.count(f'name = \\"{title}\\"'), 8)    # four grades, seasoned or not
        home["num_battalions_with_type@cm_detachment_3"] = 5
        g.wars.clear()    # the war ends, and with it a formation that is no garrison
        g.run(1, "tick")
        self.assertEqual((home["cm_phase"], home["cm_unit"]), (0, 0))
        self.assertNotIn(f"cm_lead_{who}", home)
        self.assertEqual(g.trace.count("remove_unit_leader_role"), 1)

    def test_any_other_formation_keeps_its_grade_name_and_brings_nobody(self):
        t = Transactions()
        t.setUp()
        t.g.wars.add(frozenset((2, 3)))
        t.home["cm_level"] = 3
        t.client["cm_unit"] = 1    # left over from a campaign: without a case it names nothing
        t.launch(10, 3)
        self.assertEqual(t.g.trace.count("create_unit"), 1)
        self.assertEqual(t.g.trace.count("add_corps_commander_role"), 0)

    def test_a_garrison_stays_when_peace_comes(self):
        for garrison in (0, 1):
            t = Transactions()
            t.setUp()
            t.g.wars.add(frozenset((2, 3)))
            t.home["cm_level"] = 3
            t.launch(10)
            t.client.update(cm_case=4, cm_garrison=garrison)
            t.client["num_battalions_with_type@cm_detachment_1"] = 3
            t.g.wars.clear()
            t.run_fx(2, "tick")
            self.assertEqual(t.client["cm_phase"], 2 if garrison else 0, garrison)
        peace = (MOD / "common/on_actions/CWIC_Mercenaries.txt").read_text(encoding="utf-8")
        self.assertIn("has_war = no cwic_merc_is_field = yes cwic_merc_garrison = no", peace)

    def test_a_commander_is_recruited_in_his_country_history_file(self):
        people = (MOD / "common/characters/CWIC_Mercenaries.txt").read_text(encoding="utf-8")
        for key, held in COMMANDERS.items():
            history = [p for p in (MOD / "history/countries").glob(held["tag"] + " - *.txt")]
            self.assertEqual(len(history), 1, key)
            self.assertIn(f"recruit_character = {commander_id(key)}", history[0].read_text(encoding="utf-8-sig"))
            self.assertIn(commander_id(key) + " = {", people)
            if held["picture"]:
                self.assertTrue((MOD / held["picture"]).exists(), held["picture"])
        # Dead clean-up code in IC_scripted_effects.txt acts on these: none of ours may answer to it.
        for p in (MOD / "common").glob("*/CWIC_Mercenaries*.txt"):
            text = p.read_text(encoding="utf-8-sig")
            self.assertNotIn("hired_", text, p.name)
            self.assertIsNone(re.search(r"\b90(0\d|1[01])\b", text), p.name)
        self.assertNotIn("recruit_character", "".join(
            p.read_text(encoding="utf-8-sig") for sub in ("events", "common/scripted_effects")
            for p in (MOD / sub).glob("CWIC_Mercenaries*.txt")))


class Katanga(unittest.TestCase):
    """The scenes of Katanga, 1961 to 1962, as the built events and effects run them."""

    def setUp(self):
        self.pages = {dict((k, v) for k, _, v in body)["id"]: body
                      for key, _, body in print_tab.read(MOD / "events/CWIC_Mercenaries_scenes.txt") if key == "country_event"}

    def country(self, date, tag="KAG", war=True):
        g = Game()
        g.db[1]["tag"] = tag
        g.date = date
        g.db[0]["katanga_seceded"] = 1
        if war:
            g.wars.add(frozenset((1, 3)))
        return g

    def answer(self, g, n, j):
        """The country takes answer j of a scene's last page. Returns whether the answer was on offer."""
        options = [v for k, _, v in self.pages[f"cwic_merc.{n + 100}"] if k == "option"]
        g.stack, g.frm = [1], None
        g.tmp.clear()
        offered = all(g.truth(v) for k, _, v in options[j] if k == "trigger")
        g.execute([row for row in options[j] if row[0] not in ("name", "trigger", "ai_chance")])
        return offered

    def test_the_first_volunteers_are_asked_for_after_teheran(self):
        g = self.country((1961, 1, 1))
        g.run(1, "campaigns")
        self.assertEqual(g.events, [])    # the 58 were recognised on 19 January 1961
        g = self.country((1961, 2, 1))
        g.run(1, "campaigns")
        self.assertEqual(g.events, [(1, "cwic_merc.41")])
        self.assertTrue(self.answer(g, 41, 0))
        self.assertEqual((g.db[1]["cm_phase"], g.db[1]["cm_job"], g.db[1]["cm_vendor"]), (2, 7, 4))
        g = self.country((1961, 2, 1))
        g.run(1, "campaigns")
        self.answer(g, 41, 1)
        self.assertEqual((g.db[1]["cm_phase"], g.db[1]["cm_case"]), (0, 0))

    def test_the_eighty_nine_come_back_as_schramme_s_battalion_or_stay_gone(self):
        self.assertEqual(UNITS, [("Bataillon Leopard", "schramme")])
        g = self.country((1962, 3, 1))
        g.run(1, "campaigns")
        self.assertEqual(g.events, [])    # the list leaves on 8 February 1962: asked in that month only
        g = self.country((1962, 2, 1))
        g.run(1, "campaigns")
        self.assertEqual(g.events, [(1, "cwic_merc.45")])
        self.assertTrue(self.answer(g, 45, 0))
        home = g.db[1]
        self.assertEqual((home["cm_phase"], home["cm_job"], home["cm_grade"], home["cm_unit"], home["cm_vendor"]), (2, 10, 3, 1, 4))
        self.assertEqual((g.trace.count("create_unit"), g.trace.count("add_corps_commander_role")), (1, 1))
        self.assertIn("cm_lead_schramme", home)
        # The treasury cannot meet the fee: the answer is not on offer.
        g = self.country((1962, 2, 1))
        g.run(1, "campaigns")
        g.db[1]["currentMoney"] = 0
        options = [v for k, _, v in self.pages["cwic_merc.145"] if k == "option"]
        self.assertFalse(all(g.truth(v) for k, _, v in options[0] if k == "trigger"))
        self.assertFalse(any(k == "trigger" for k, _, v in options[1]))
        self.answer(g, 45, 1)
        self.assertEqual((g.db[1]["cm_phase"], g.db[1]["cm_case"], g.trace.count("create_unit")), (0, 0, 0))

    def test_the_colonel_or_the_commandant_takes_command_and_never_both(self):
        for j, (comes, flag) in enumerate([("trinquier", "cm_kat_trinquier"), ("faulques", "cm_kat_faulques")]):
            g = self.country((1961, 3, 1))
            self.answer(g, 42, j)
            self.assertEqual([k for k in g.db[1] if k.startswith("cm_lead_")], ["cm_lead_" + comes])
            self.assertIn(flag, g.db[1])
            self.assertEqual(g.trace.count("add_corps_commander_role"), 1)

    def test_the_round_up_reads_the_ledger_and_sends_the_officers_home_or_to_ground(self):
        told = (MOD / "common/scripted_localisation/CWIC_Mercenaries.txt").read_text(encoding="utf-8")
        lists = told[told.index("name = CM_s43_lists"):]
        lists = lists[:lists.index("\n}")]
        self.assertIn("has_country_flag = cm_ledger_sent", lists)
        self.assertIn("has_country_flag = cm_ledger_denied", lists)
        # Every one of them: a contract of the case ends and whoever commanded goes.
        g = self.country((1961, 2, 1))
        g.run(1, "campaigns")
        self.answer(g, 41, 0)
        self.answer(g, 42, 1)
        self.assertEqual(g.db[1]["cm_phase"], 2)
        self.answer(g, 43, 0)
        self.assertEqual(g.db[1]["cm_phase"], 0)
        self.assertEqual([k for k in g.db[1] if k.startswith("cm_lead_")], [])
        self.assertIn("cm_kat_bowed", g.db[1])
        # Lose the French by eleven: they stay, and it costs more where the United Nations has the names.
        for sent in (False, True):
            g = self.country((1961, 8, 28))
            self.answer(g, 42, 1)
            if sent:
                g.db[1]["cm_ledger_sent"] = 1
            g.trace.clear()
            self.answer(g, 43, 1)
            self.assertIn("cm_lead_faulques", g.db[1])
            self.assertIn("cm_kat_hid", g.db[1])
            self.assertEqual(g.trace.count("army_experience"), int(sent))

    def test_jadotville_is_read_only_where_the_officers_went_to_ground(self):
        for hid in (False, True):
            g = self.country((1961, 9, 1))
            if hid:
                g.db[1]["cm_kat_hid"] = 1
            g.run(1, "scenes")
            self.assertEqual((1, "cwic_merc.44") in g.events, hid)
        self.assertEqual(g.delays[(1, "cwic_merc.44")], 16)    # 17 September 1961

    def test_the_last_scenes_are_read_before_the_script_ends_katanga(self):
        # Another author's script annexes Katanga at the first month's check after this day.
        script = (MOD / "common/scripted_effects/IC_scripted_effects.txt").read_text(encoding="utf-8-sig")
        script = script[script.index("ic_historical_fallbacks_monthly = {"):]
        script = script[:script.index("country_event = congo.19")]
        self.assertLess(len(script), 400)
        year, month, dom = map(int, scenes.KATANGA_ENDS.split("."))
        self.assertIn(f"date > {year}.{month:02d}.{dom:02d}\n", script)
        self.assertEqual((scenes.SCENES[46]["first"], scenes.SCENES[46]["last"]), ("1962.11.28", "1962.11.30"))
        self.assertIsNone(scenes.SCENES[47]["who"])
        for historical, war, read in ((True, True, True), (False, True, False), (True, False, False)):
            g = self.country((1962, 11, 1), war=war)
            g.historical = historical
            g.run(1, "scenes")
            self.assertEqual((1, "cwic_merc.46") in g.events, read, (historical, war))
        g = self.country((1962, 11, 1))
        g.run(1, "scenes")
        self.assertEqual(g.delays[(1, "cwic_merc.46")], 27)    # the day the President spoke to the consul
        for j in (0, 1):
            g.events.clear()
            self.answer(g, 46, j)
            self.assertEqual(g.events, [(1, "cwic_merc.47")])
            # Read on the 29th when answered at once: two clear days before the script acts.
            self.assertEqual(g.delays[(1, "cwic_merc.47")], 1)

    def test_lifting_the_charges_spares_the_works_and_the_plunger_does_not(self):
        g = self.country((1962, 11, 28))
        self.answer(g, 46, 0)
        self.assertEqual(g.resources, [])
        self.assertNotIn("cm_kolwezi_blown", g.db[0])
        g = self.country((1962, 11, 28))
        self.answer(g, 46, 1)
        self.assertIn("cm_kolwezi_blown", g.db[0])
        state = (MOD / "history/states/1430-Lualaba.txt").read_text(encoding="utf-8-sig")
        held = dict((k, float(v)) for k, v in re.findall(r"(\w+) = ([\d.]+)", state[state.index("resources"):state.index("}", state.index("resources"))]))
        self.assertEqual({r[0] for r in g.resources}, set(held))
        for kind, amount, where in g.resources:
            self.assertEqual(where, 1430)
            # Half of what the state yields, and never more than it has.
            self.assertAlmostEqual(-amount, held[kind] / 2, delta=1)
        # The terms at Kolwezi no longer speak of charges to be lifted.
        told = (MOD / "common/scripted_localisation/CWIC_Mercenaries.txt").read_text(encoding="utf-8")
        self.assertIn("has_global_flag = cm_kolwezi_blown", told[told.index("name = CM_s47_terms"):][:300])

    def test_both_roads_out_of_kolwezi_end_the_foreign_service(self):
        for j, (flag, other) in enumerate([("cm_kat_angola", "cm_kat_paid"), ("cm_kat_paid", "cm_kat_angola")]):
            g = self.country((1962, 2, 1))
            g.run(1, "campaigns")
            self.answer(g, 45, 0)
            self.answer(g, 42, 1)
            home = g.db[1]
            self.assertEqual((home["cm_phase"], sorted(k for k in home if k.startswith("cm_lead_"))),
                             (2, ["cm_lead_faulques", "cm_lead_schramme"]))
            g.date = (1962, 11, 29)
            self.answer(g, 47, j)
            self.assertEqual((home["cm_phase"], home["cm_unit"]), (0, 0))
            self.assertEqual([k for k in home if k.startswith("cm_lead_")], [])
            self.assertEqual(g.trace.count("remove_unit_leader_role"), 2)
            self.assertIn(flag, g.db[0])
            self.assertNotIn(other, g.db[0])
            # With nobody engaged the answer still stands.
            g = self.country((1962, 11, 29))
            self.answer(g, 47, j)
            self.assertIn(flag, g.db[0])

    def test_the_men_kept_in_angola_come_back_with_tshombe_once(self):
        for flag, premier, back in (("cm_kat_angola", True, 1), ("cm_kat_angola", False, 0), ("cm_kat_paid", True, 0)):
            g = self.country((1964, 8, 1), tag="DOC", war=False)
            g.db[0][flag] = 1
            if premier:
                g.db[1]["focuses"] = ("DOC_PM_Tshombe",)
            g.run(1, "scenes")
            g.run(1, "scenes")
            self.assertEqual(g.trace.count("add_manpower"), back, (flag, premier))
            self.assertEqual("cm_kat_returned" in g.db[1], bool(back))
        g = self.country((1964, 8, 1), tag="COG", war=False)
        g.db[0]["cm_kat_angola"] = 1
        g.db[1]["focuses"] = ("DOC_PM_Tshombe",)
        g.run(1, "scenes")
        self.assertEqual(g.trace.count("add_manpower"), 0)
        self.assertTrue(any("id = DOC_PM_Tshombe" in p.read_text(encoding="utf-8-sig")
                            for p in (MOD / "common/national_focus").glob("*.txt")))

    def test_every_commander_recruited_has_a_command_to_take(self):
        answers = " ".join(o[1] for held in scenes.SCENES.values() for o in held["options"])
        for key in COMMANDERS:
            self.assertTrue(key in [who for _title, who in UNITS] or f"cwic_merc_lead_{key} = yes" in answers, key)


class Scenes(unittest.TestCase):
    """The long-form events (scenes.py) as the built files hold them."""

    def events(self):
        return {dict((k, v) for k, _, v in body)["id"]: body
                for key, _, body in print_tab.read(MOD / "events/CWIC_Mercenaries_scenes.txt") if key == "country_event"}

    def longest(self, text):
        """The text with each varying paragraph ([CM_...]) at its longest reading."""
        def reading(found):
            held = [v for k, v in print_tab.LOC.items() if re.fullmatch(re.escape(found.group(1)) + r"_(\d+|other)", k)]
            self.assertTrue(held, found.group(0))
            return max(held, key=len)
        return re.sub(r"\[(CM_\w+)\]", reading, text)

    def test_every_page_fits_the_window(self):
        varying = 0
        for key, body in self.events().items():
            options = sum(k == "option" for k, _, _v in body)
            text = self.longest(print_tab.LOC[key + ".d"])
            varying += text != print_tab.LOC[key + ".d"]
            self.assertNotIn("[CM_", text, key)
            lines = sum(max(1, len(textwrap.wrap(p, PAGE_CHARS))) for p in text.split("\\n"))
            self.assertLessEqual(lines, scenes.PAGE_LINES[options], key)
            for k, _, v in body:
                if k == "option":
                    label = print_tab.LOC[dict((a, b) for a, _, b in v)["name"]]
                    # One of 49 characters filled its button from edge to edge in the game (2026-12-22).
                    self.assertLessEqual(len(label), 44, (key, label))
        self.assertGreaterEqual(varying, 2)    # the round-up and the terms at Kolwezi

    def test_every_page_is_reached_and_the_last_one_decides(self):
        events = self.events()
        self.assertEqual(len(events), sum(len(s["pages"]) for s in scenes.SCENES.values()))
        for n, held in scenes.SCENES.items():
            for k in range(len(held["pages"])):
                body = events[f"cwic_merc.{scenes.page_id(n, k)}"]
                options = [dict((a, b) for a, _, b in v) for key, _, v in body if key == "option"]
                if k + 1 < len(held["pages"]):
                    self.assertEqual(len(options), 1)
                    self.assertEqual(options[0]["country_event"], [("id", "=", f"cwic_merc.{scenes.page_id(n, k + 1)}")])
                else:
                    self.assertEqual(len(options), len(held["options"]))

    def test_a_scene_names_its_sources_and_what_is_invented(self):
        text = (MOD / "events/CWIC_Mercenaries_scenes.txt").read_text(encoding="utf-8")
        self.assertTrue(text.isascii())
        for n, held in scenes.SCENES.items():
            self.assertIn("# Sources:", text[:text.index(f"id = cwic_merc.{n}\n")])
            self.assertTrue(held["sources"][-1].startswith("(The scene is invented:"), n)
            for line in held["sources"][:-1]:
                self.assertRegex(line, r"https?://\S+ Supports: \S", n)

    def test_a_scene_is_plain_ascii_without_the_banned_turns(self):
        for n, held in scenes.SCENES.items():
            for text in [*(p for page in held["pages"] for p in page), *held["turns"], *(o[0] for o in held["options"])]:
                self.assertTrue(text.isascii(), text)
                self.assertEqual(text.count('"') % 2, 0, text)
                self.assertNotIn("  ", text)

    def test_every_scene_a_campaign_or_an_answer_names_exists_and_is_called(self):
        named = {held["scene"] for case in CAMPAIGNS for held in case["stages"] if held["scene"]}
        named |= {int(n) for held in scenes.SCENES.values() for o in held["options"]
                  for n in re.findall(r"id = cwic_merc\.(\d+)", o[1])}
        called = {n for n, held in scenes.SCENES.items() if not held["who"]}
        self.assertEqual(named, called)
        events = self.events()
        for n in named:
            self.assertIn(f"cwic_merc.{n}", events)

    def test_a_scene_is_read_once_in_its_months_by_its_country(self):
        called = (MOD / "common/scripted_effects/CWIC_Mercenaries_campaigns.txt").read_text(encoding="utf-8")
        answers = " ".join(o[1] for held in scenes.SCENES.values() for o in held["options"])
        for n, held in scenes.SCENES.items():
            if not held["who"]:
                # Called by a stage of a campaign or by the answer to another scene, and by nothing else.
                self.assertNotIn(f"cm_scene_{n} ", str(DEFS["cwic_merc_scenes"]), n)
                self.assertIn(f"id = cwic_merc.{n} ", called + " " + answers, n)
                continue
            g = Game()
            g.db[1]["tag"] = held["who"]
            needs = re.sub(r"NOT = \{[^}]*\}", "", held["test"])
            for flag in re.findall(r"has_global_flag = (\w+)", needs):
                g.db[0][flag] = 1
            for flag in re.findall(r"has_country_flag = (\w+)", needs):
                g.db[1][flag] = 1
            if "has_war = yes" in needs:
                g.wars.add(frozenset((1, 3)))
            year, month, dom = map(int, held["first"].split("."))
            check = f"{year}.{month}.1"    # the month's check comes on its first day
            read_on = []
            for date in (tables.day(check, -1), check, held["first"], held["last"], tables.day(held["last"], 1)):
                g.date = tuple(map(int, date.split(".")))
                g.db[1].pop(f"cm_scene_{n}", None)
                g.events.clear()
                g.delays.clear()
                g.run(1, "scenes")
                read_on.append((1, f"cwic_merc.{n}") in g.events)
                # Sent ahead from the first of the month, it arrives on its own day.
                self.assertEqual(g.delays.get((1, f"cwic_merc.{n}"), 0), dom - 1 if date == check and dom > 1 else 0, n)
                g.events.clear()
                g.run(1, "scenes")
                self.assertEqual(g.events, [], n)    # never twice
            self.assertEqual(read_on, [False, True, True, True, False], n)
            g.db[1]["tag"] = "XXX"
            g.date = tuple(map(int, held["first"].split(".")))
            g.db[1].pop(f"cm_scene_{n}", None)
            g.run(1, "scenes")
            self.assertEqual(g.events, [], n)


if __name__=="__main__":
    unittest.main(verbosity=2)
