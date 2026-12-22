"""Source checks and state transitions against the shipped scripts."""
import copy
import re
import unittest
from catalogue import JOBS, FIRM_TABLE, FIRMS, NAMES, OWN_NAMES, own_name, FAMILIES, PERIODS
import common
import tables
import texts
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
        events=read(MOD/"events/CWIC_Mercenaries_orders.txt")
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
        self.pick(1,3,"d_page")
        self.assertEqual(h["cm_reg_page"],2)
        revision=h["cm_revision"]
        self.g.run(1,"d_toggle_register")
        self.assertEqual(h["cm_reg_open"],0)
        self.assertGreater(h["cm_revision"],revision)
        self.g.run(1,"d_toggle_register")
        self.assertEqual((h["cm_reg_open"],h["cm_reg_page"]),(1,2))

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
                "International Security Affairs": [("1953.6.30", "1993.7.5"), ("1994.4.12", None)],
                "Regional Security Affairs": [("1993.7.6", "1994.4.11")],
                "Senator Church": [("1975.1.27", "1976.4.29")]}
# What a paper kept for one period may say outright, with the days on which it is true.
PAPER_WORDS = {"Under Secretary of Defense for Policy": ("1978.8.14", None), "ASD (ISA)": ("1953.6.30", "1993.7.5"),
               "Senator Church": ("1975.1.27", "1976.4.29"), "FOREIGN OFFICE": (None, "1968.10.16")}
# The longest a paper may run in words. To be set from the game run on a 1080 screen.
PAPER_WORDS_MOST = 300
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
            self.assertLessEqual(len(paper["o"]), 6, n)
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
        """Every text texts.py holds: the papers, their labels and its scripted lines."""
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
        for i, text in enumerate(texts.JOB_NOTES, 1):
            yield f"order {i}", text
        for key, (title, text) in texts.DECISIONS.items():
            yield key, title + " " + text

    def test_papers_are_plain_typescript(self):
        for where, text in self.written():
            self.assertTrue(text.isascii(), where)
            self.assertNotIn('"', text, where)
            # A paper has no colour codes and no columns lined up with spaces (three is the form's own gap).
            self.assertNotRegex(text, r" {4,}", where)
            for turn in BANNED:
                self.assertNotRegex(text.lower(), turn, where)

    def longest(self, text, held, strings, depth=0):
        """The text with every scripted text at its longest reading and a likely value for every figure."""
        def fill(found):
            keys = held.get(found.group(1))
            if not keys or depth > 6:
                return found.group(0)
            return max((self.longest(strings[key].replace("$$", "$"), held, strings, depth + 1) for key in keys), key=len)
        text = re.sub(r"\[(CM_\w+)\]", fill, text)
        text = re.sub(r"\[\?[^\]]*\|\d\]", "88", text)
        text = re.sub(r"\[[^\]]*Get\w*Name\w*\]", "the Federal Republic of Germany", text)
        return text.replace("[GetDateText]", "12 September 1976")

    def test_papers_keep_to_length(self):
        # As the game would show them at their longest. The approved sample runs 130 to 200 words;
        # the order paper is longer by the lines of three firms.
        yml = (MOD / "localisation/english/CWIC_Mercenaries_l_english.yml").read_text(encoding="utf-8-sig")
        strings = dict(re.findall(r'^ (\S+?):0 "(.*)"$', yml, re.M))
        script = (MOD / "common/scripted_localisation/CWIC_Mercenaries.txt").read_text(encoding="utf-8")
        held = {name: re.findall(r"localization_key = (\S+)", body)
                for name, body in re.findall(r"defined_text = \{\n\tname = (\w+)\n(.*?)\n\}", script, re.S)}
        seen = 0
        for key, text in strings.items():
            found = re.match(r"cwic_merc\.(\d+)\.d", key)
            if not found or int(found.group(1)) not in texts.DOCS:
                continue
            seen += 1
            full = self.longest(text.replace("$$", "$"), held, strings)
            words = len(full.replace("\\n", " ").split())
            self.assertGreater(words, 110, key)
            self.assertLess(words, PAPER_WORDS_MOST, key)
            self.assertNotIn("[CM_", full, key)
        self.assertGreaterEqual(seen, len(texts.DOCS))

    def test_no_single_dollar_sign_reaches_the_game(self):
        # One dollar sign opens a key reference; the game prints a doubled one as a dollar sign.
        yml = (MOD / "localisation/english/CWIC_Mercenaries_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertNotRegex(yml, r"(?<!\$)\$(?!\$)")

    def test_a_firm_is_named_only_in_its_years(self):
        held = self.selectors()
        for name in ("rival", "precedent", "brochures", "like_private", "like_front"):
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
                     "us_isa", "gc_reason"):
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


if __name__=="__main__":
    unittest.main(verbosity=2)
