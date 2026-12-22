from desk import *


def roster():
    first, last, origin = [], [], []
    for i,(country,given,family) in seq(POOLS):
        pool=check(f"cm_origin_id^cm_p = {i}")
        origin.append((pool,"["+country+".GetName]"))
        first.extend((pool+" "+check(f"cm_first^cm_p = {j}"),name) for j,name in seq(given))
        last.extend((pool+" "+check(f"cm_last^cm_p = {j}"),name) for j,name in seq(family))
    selector("first",first)
    selector("last",last)
    # Korean and Chinese names are written family name first.
    name=selector("person",[("OR = { "+" ".join(check(f"cm_origin_id^cm_p = {i}") for i,(c,*_) in seq(POOLS) if c in FAMILY_FIRST)+" }",
                             "[CM_last] [CM_first]")],"[CM_first] [CM_last]")
    status=["Ready","Deployed","Wounded","Missing","Killed in action","Retired","Screening","Captured","Departed"]
    source=["Veterans","Volunteers","Defectors","Rescued specialist","Army transfer","Intelligence referral","Displaced veterans"]
    grades=[choices("grade"+str(i),"cm_grade"+str(i)+"^cm_p",list("EDCBAS")) for i in range(1,7)]
    for i in range(1,len(POOLS)*8+1):
        icon("cm_face"+str(i),851,153,"face"+str(i),join(tab(2),OWN,check(f"cm_face^cm_p = {i}")),0.87)
    people=cycle("cm_p","cm_status^num",0)
    dept=cycle("cm_dept",7)
    screen=join(BASED,funds("cm_tuition"),check("cm_staff < cm_staff_cap"),
        "OR = { NOT = { check_variable = { cm_source = 4 } } has_country_flag = cm_rescue }",
        "OR = { NOT = { check_variable = { cm_source = 5 } } has_manpower > 0 }",
        "OR = { NOT = { check_variable = { cm_source = 6 } } cwic_esp_has_service = yes }",
        "OR = { NOT = { check_variable = { cm_source = 7 } } has_country_flag = cm_displaced_staff }")
    sheet(2,"SERVICE RECORD    /    [?cm_staff|0] of [?cm_staff_cap|0] staff",[
        "§Y"+name+"§!     /     "+selector("place",origin)+"     /     Age [?cm_age^cm_p|0]",
        choices("status","cm_status^cm_p",status,start=0)+"    /    "+choices("source","cm_background^cm_p",source)+"    /    "+choices("trait","cm_trait^cm_p",TRAITS),
        "Duty     "+choices("task","cm_task^cm_p",DEPTS)+"     "+choices("locked","cm_lock^cm_p",["Automatic","Locked"],start=0)+"     Missions [?cm_duty^cm_p|0]",
        "Trust [?cm_trust^cm_p|0]      Morale [?cm_spirit^cm_p|0]      Rank [?cm_rank^cm_p|0]      Recovery [?cm_rest^cm_p|0] mo",
        "Combat     "+grades[0]+"         Engineering     "+grades[1]+"         Intelligence     "+grades[2],
        "Medical     "+grades[3]+"         Logistics           "+grades[4]+"         Leadership      "+grades[5],
        "Recruitment    "+choices("recruit","cm_source",source)+"    /    "+choices("dept","cm_dept",DEPTS)+"    /    $[?cm_tuition|0]M",
        "Assignment policy    "+choices("policy","cm_policy",["Balanced","Combat first","Engineering first","Administration first"]),
        "Department strength   "+"   ".join(f"{d[:3]} [?cm_skill^{i}|0]" for i,d in seq(DEPTS))],
        [("Previous file",cycle("cm_p","cm_status^num",0,-1)),("Next file",people),
         ("Assignment lock",cycle("cm_lock^cm_p",2,0),FREE),("Reassign",put("cm_task^cm_p","cm_dept"),FREE),
         ("Recruit source",cycle("cm_source",8)),("Department",dept),("Recruit",call("recruit"),screen,"Pay the listed fee. Rescues and referrals require a relevant opportunity."),
         ("Promote",join(call("promote"),spend(2)),join(FREE,funds(2),check("cm_duty^cm_p > cm_rank^cm_p"),check("cm_rank^cm_p < 3")),"Spend $2M to improve the current assignment grade after a deployment."),
         ("Policy",cycle("cm_policy",5)),("Auto assign",call("auto"),BASED),
         ("Arrange return",join(put("cm_status^cm_p",2),put("cm_rest^cm_p",2),spend(4)),join(BASED,funds(4),"OR = { check_variable = { cm_status^cm_p = 7 } check_variable = { cm_status^cm_p = 3 } }"),"Spend $4M to recover a missing or captured specialist."),
         ("Retire",join(put("cm_status^cm_p",5),add("cm_staff",-1)),join(FREE,check("cm_staff > 2")),"Permanently remove the specialist from duty. Their file is retained.")])
    team=cycle("cm_s","cm_srole^num",0)
    roles_ok = join("OR = { NOT = { check_variable = { cm_role = 4 } } check_variable = { cm_building^8 > 0 } }",
                    "OR = { NOT = { check_variable = { cm_role = 8 } } check_variable = { cm_building^9 > 0 } }")
    sheet(3,"FIELD FORMATIONS    /    [?cm_srole^num|0] of [?cm_squad_cap|0] squads",[
        "Squad "+choices("squad_name","cm_s",CALLSIGNS,start=0)+"    /    §Y"+choices("team","cm_srole^cm_s",SQUADS)+"§!",
        "Strength [?cm_strength^cm_s|0]%      Fatigue [?cm_fatigue^cm_s|0]      Experience [?cm_xp^cm_s|0]",
        "Citations [?cm_decorations^cm_s|0]      Last theater [?cm_region^cm_s.GetName]      "+choices("away","cm_out^cm_s",["At base","Deployed"],start=0),
        "Assigned commander file [?cm_lead^cm_s|0]     /     Selected file [?cm_p|0]     "+name,
        "New specialization     "+choices("role","cm_role",SQUADS),
        "Commanders deploy with their group. Signing confirms the selected officer.",
        "Strength must exceed 59 and fatigue must be below 70 to deploy.",
        "Training costs $2M. Rest and replacements arrive each month.",
        "Armored units need a motor pool. Aviation requires an air operations center."],
        [("Next squad",team),("Next officer",people),("Appoint",put("cm_lead^cm_s","cm_p"),join(READY,FREE)),
         ("Specialization",cycle("cm_role",11)),
         ("Raise squad - $5M",join(call("form_squad"),spend(5)),join(BASED,FREE,funds(5),check("cm_srole^num < cm_squad_cap"),
             "OR = { NOT = { check_variable = { cm_role = 4 } } check_variable = { cm_building^8 > 0 } }",
             "OR = { NOT = { check_variable = { cm_role = 8 } } check_variable = { cm_building^9 > 0 } }"),"Create a new squad with the selected officer."),
         ("Retrain - $3M",join(put("cm_srole^cm_s","cm_role"),add("cm_fatigue^cm_s",25),spend(3)),join(BASED,READY,funds(3),roles_ok)),
         ("Train - $2M",join(spend(2),tmp("cm_delta","{ value = 3 add = cm_building^3 add = cm_skill^1 }"),call("add_experience"),add("cm_fatigue^cm_s",20)),
          join(BASED,READY,funds(2),check("cm_fatigue^cm_s < 70")))])
    items=[k for k,_ in KIT]
    callsign=choices("callsign","cm_nickname^cm_vehicle",["Kestrel","Harrier","Hawk","Lark","Condor","Shrike","Eagle","Osprey","Raven","Petrel","Heron","Ibis"])
    hull=choices("hull","cm_machine^cm_vehicle",items)
    state=choices("condition","cm_condition^cm_vehicle",["In depot","Issued","Damaged","Lost"],start=0)
    sheet(4,"ORDNANCE AND MOTOR POOL",[
        "Selected lot     §Y"+choices("kit","cm_kit",items)+"§!       Purchase $[?cm_price|0]M       Repair $[?cm_repair|0]M",
        "Available [?cm_gear^cm_kit|0]     Damaged [?cm_damage^cm_kit|0]     Deployments [?cm_history_kit^cm_kit|0]",
        "Rifle sets [?cm_gear^1|0]     Support kits [?cm_gear^2|0]     Trucks [?cm_gear^3|0]     Utility vehicles [?cm_gear^4|0]",
        "Armored cars [?cm_gear^5|0]     Carriers [?cm_gear^6|0]     Tanks [?cm_gear^7|0]     Field radios [?cm_gear^11|0]",
        "Helicopters [?cm_gear^8|0]     Transports [?cm_gear^9|0]     Observation aircraft [?cm_gear^10|0]",
        "An issued lot returns after its deployment unless damaged or lost.",
        "Armor requires a motor pool. Aircraft require an air operations center.",
        "Sponsor transfer consumes 100 units of first-generation infantry equipment.",
        selector("machine",[(check("cm_machine^num > 0"),"§Y"+callsign+"-[?cm_vehicle|0]§!    "+hull+"    "+state+"    Tours [?cm_tours^cm_vehicle|0]    Repairs [?cm_repairs^cm_vehicle|0]")],"Recovered and purchased vehicles receive individual fleet files.")],
        [("Next lot",cycle("cm_kit",12)),
         ("Buy lot",join(spend("cm_price"),tmp("cm_delta",1),tmp("cm_type","cm_kit"),call("add_equipment")),join(BASED,funds("cm_price"),
          "OR = { check_variable = { cm_kit < 5 } check_variable = { cm_kit > 7 } check_variable = { cm_building^8 > 0 } }",
          "OR = { check_variable = { cm_kit < 8 } check_variable = { cm_kit > 10 } check_variable = { cm_building^9 > 0 } }"),"Purchase one lot for the company."),
         ("Repair lot",call("repair_lot"),join(BASED,funds("cm_repair"),check("cm_damage^cm_kit > 0"))),
         ("Transfer rifles",join("add_equipment_to_stockpile = { type = infantry_equipment_1 amount = -100 }",add("cm_gear^1",1)),
          join(BASED,"has_equipment = { infantry_equipment_1 > 99 }")),
         ("Fleet file",cycle("cm_vehicle","cm_machine^num",0),check("cm_machine^num > 0")),
         ("Select vehicle",join(put("cm_load","cm_machine^cm_vehicle"),put("cm_kit","cm_machine^cm_vehicle")),check("cm_machine^num > 0"),"Select this equipment class. Serviceable vehicles take precedence on deployment.")])
    programs=[a[0] for a in PROGRAMS]
    result=join(BASED,check("cm_result = 1"))
    sheet(5,"RESEARCH AND FIELD TRIALS",[
        "Proposal    §Y"+choices("program","cm_program",programs)+"§!    /    $[?cm_research_fee|0]M",
        choices("benefit","cm_program",[a[4] for a in PROGRAMS]),
        "Program status    "+choices("design","cm_tech^cm_program",["Retained","Licensed","Commercialized"],"Available for study"),
        "Current work    "+choices("project","cm_project",programs,"No project")+"    /    [?cm_work|0] points left",
        "Field test required    "+choices("trial","cm_trial",[j[0] for j in JOBS],"None")+"    /    Passed [?cm_result|0]",
        "Workshop [?cm_building^4|0]      Engineers [?cm_skill^2|0]      Development lab [?cm_building^12|0]",
        "Prototypes require level V, a lab, qualified engineers and national technology.",
        "Win the specified assignment to validate the prototype. Failure requires rework.",
        "Retain the upgrade, license one 25% research bonus or sell for $50M."],
        [("Next project",cycle("cm_program",12)),
         ("Fund development",join(spend("cm_research_fee"),put("cm_project","cm_program"),put("cm_work",36),put("cm_test_job","cm_proposed_test"),
            cond(check("cm_project > 5"),put("cm_work",120))),
          join(BASED,funds("cm_research_fee"),check("cm_project = 0"),check("cm_tech^cm_program = 0"),check("cm_skill^2 > 0"),call("has_design"),
               "OR = { check_variable = { cm_program < 6 } AND = { check_variable = { cm_level = 5 } check_variable = { cm_building^12 > 0 } check_variable = { cm_skill^2 > 9 } } }"),"Reserve the workshop and pay the development fee."),
         ("Retain",join(put("cm_tech^cm_project",1),put("cm_project",0),put("cm_result",0)),result),
         ("License",call("license"),result),
         ("Commercialize",join(put("cm_tech^cm_project",3),put("cm_project",0),put("cm_result",0),tmp("cm_delta",50),call("change_funds")),result)])
