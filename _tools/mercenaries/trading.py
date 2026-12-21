from desk import *

def trading():
    jobs=[x[0] for x in JOBS]
    items=[x[0] for x in KIT]
    offer=choices("job","cm_job",jobs)
    selector("privacy",[(check("cm_job = 12"),"Covert"),(check("cm_discretion = 2"),"Discreet")],"Public")
    selector("visibility",[(check("cm_brief = 12"),"Covert"),(check("cm_cover = 2"),"Discreet")],"Public")
    phase=choices("phase","cm_phase",["Tender open","In service"],"No contract")
    previous=join(add("cm_row",-1),cond(check("cm_row < 0"),put("cm_row",0)),call("read_offer"))
    sheet(6,"INTERNATIONAL CONTRACTS     /     Open tenders  [?global.cm_board^num|0]",[
        selector("offer",[(check("cm_brief > 0"),"[?cm_employer.GetName]     /     "+choices("brief","cm_brief",jobs)+"     /     $[?cm_fee|0]M     /     [?cm_period|0] days    /    [CM_visibility]")],"No selection. Refresh the board or post a tender through World market."),
        choices("jobtext","cm_brief",[j[6] for j in JOBS]),
        "Preferred    "+choices("fit","cm_fit",SQUADS)+"     /     "+choices("lot","cm_preferred",items),
        "[CM_squad_name]    /    [CM_team]    /    [CM_first] [CM_last]    /    "+choices("load","cm_load",items),
        "Personnel    [CM_status]       Available lots [?cm_gear^cm_load|0]       Strength [?cm_strength^cm_s|0]%",
        "Preparation    "+choices("protection","cm_protection",["Standard","Extra transport","Medical cover","Full contingency"],start=0)+"     /     Cost $[?cm_cost|0]M",
        "§YEstimated§!    Success [?cm_odds|0]%     Injury [?cm_injury|0]%     Damage [?cm_loss|0]%     Leak [?cm_leak|0]%",
        "Readiness    XP [?cm_xp^cm_s|0]    Fatigue [?cm_fatigue^cm_s|0]    Threat [?cm_risk|0]    Prior survey [?cm_intel|0]",
        selector("package_note",[("OR = { check_variable = { cm_brief = 10 } check_variable = { cm_brief = 11 } }","Field grade    "+choices("fieldgrade","cm_field_grade",GRADES)+"     /     Service requires a surviving formation.")],"A field trial uses the assignment type shown under Research.")],
        [("Previous offer",previous),("Next offer",join(add("cm_row",1),call("read_offer"))),("Refresh board",call("read_offer")),
         ("Next squad",cycle("cm_s","cm_srole^num",0)),("Next officer",cycle("cm_p","cm_status^num",0)),
         ("Loadout",cycle("cm_load",12)),("Support level",cycle("cm_protection",4,0)),
         ("Sign contract",call("start_contract"),join(FREE,call("can_sign")),"Reserve the selected squad, officer and equipment. A field job needs a level III company. Discreet work needs 20 standing. Covert work needs 30 and a 40% network."),
         ("Attach specialist",put("cm_support","cm_p"),FREE,"Pick this file as support, then select a different officer to lead. Both leave headquarters."),
         ("Clear support","clear_variable = cm_support","has_variable = cm_support"),
         ("Find eligible job",call("find_offer"),check("global.cm_board^num > 0"),"Look for a tender available to this squad and officer with the current equipment.")])
    label("support",243,602,selector("aide",[("has_variable = cm_support","Attached file [?cm_support|0]   /   Lead file [?cm_p|0]")],"No supporting specialist."),join(tab(6),OWN),370)
    choices("active_job","cm_active_job",jobs)
    choices("active_squad","cm_active_team",CALLSIGNS,start=0)
    sheet(7,"ACTIVE SERVICE",[
        "Employer file     "+phase+"     /     "+selector("client_job",[(check("cm_phase > 0"),offer)],"Choose a job in World market."),
        "Time left [?cm_days|0] days     Held $[?cm_escrow|0]M     Paid $[?cm_paid|0]M",
        "Field battalions    [?cm_present|0] remaining of [?cm_expected|0] at dispatch",
        "Renew a field tour in its final 30 days. Renewal pays a full additional term.",
        "Sponsor file     /     Active deployments [?cm_clients^num|0]     /     Capacity [?cm_slots|0]",
        selector("active", [("has_variable = cm_recall_target","[?cm_recall_target.GetName]   /   [CM_active_job]   /   Squad [CM_active_squad]   /   [?cm_active_days|0] days"),(check("cm_clients^num > 0"),"Select a deployment to review the client.")],"No squads deployed."),
        "Withdrawal ends service immediately and forfeits the unpaid balance.",
        "The client keeps any refund. Company assets are released on settlement."],
        [("Next client",call("next_client"),check("cm_clients^num > 0")),
         ("Recall squad","var:cm_recall_target = { cwic_merc_end_contract = yes } clear_variable = cm_recall_target",
          join("has_variable = cm_recall_target","var:cm_recall_target = { check_variable = { cm_phase = 2 } check_variable = { cm_provider = PREV.id } }")),
         ("Renew service",call("renew"),join(call("is_field"),check("cm_phase = 2"),check("cm_days < 31"),call("can_afford_contract"))),
         ("Cancel or withdraw",call("end_contract"),check("cm_phase > 0"),"Cancel the offer or terminate service. Only unearned funds are returned.")],False)
    case_free=join(IDLE,check("cm_case = 0"))
    independent=choices("firm","cm_firm",FIRMS,"Veterans of [?global.cm_founder^cm_firm.GetName]")
    bidder=choices("bidder","cm_bidder_name",NAMES)
    sheet(8,"WORLD MARKET     /     EMPLOYER SERVICES",[
        "Order    §Y"+offer+"§!     /     $[?cm_quote|0]M     /     [?cm_term|0] days     /     [CM_privacy]",
        choices("scope","cm_job",[j[6] for j in JOBS]),
        "Field package     "+choices("package","cm_grade",GRADES)+"     /     [CM_phase]     /     [?cm_site.GetName]",
        "Independent     "+independent+"     /     "+selector("available",[(call("company_available"),"§GAvailable§!")],"Unavailable"),
        "Government sponsor     "+selector("bid",[("has_variable = cm_bidder","[?cm_bidder.GetName]     /     "+bidder+"     /     Standing [?cm_bidder_rep|0]")],"Browse sponsors to select a company."),
        "Post an open tender, send an invitation or hire the selected independent firm.",
        "A 30-day posting reserves the entire fee. Cancel it under Deployments.",
        "For domestic work invite your own company, then sign under Contracts.",
        "With the economy disabled, each $1M of spending costs 1 political power."],
        [("Assignment",join(cycle("cm_job",13),call("quote")),case_free),
         ("Field grade",join(cycle("cm_grade",5),call("quote")),join(IDLE,call("is_field"))),
         ("Next state",call("next_site"),IDLE),("Next independent",cycle("cm_firm","global.cm_open^num")),
         ("Browse sponsors",call("next_supplier")),
         ("Post tender",call("offer_contract"),join(IDLE,call("job_valid"),call("can_afford_contract")),"The first eligible company to sign takes the contract."),
         ("Invite sponsor",join(call("offer_contract"),cond(check("cm_phase = 1"),put("cm_invite","cm_bidder"))),
          join(IDLE,call("job_valid"),call("can_afford_contract"),"has_variable = cm_bidder var:cm_bidder = { cwic_merc_has_company = yes NOT = { has_war_with = PREV } }")),
         ("Hire independent",join(call("offer_contract"),call("hire_firm")),join(IDLE,call("job_valid"),call("can_afford_contract"),call("company_available")),"Reserve the fee and mobilize the selected independent company immediately."),
         ("Disclosure",join(cycle("cm_discretion",3),call("quote")),join(IDLE,"NOT = { check_variable = { cm_job = 12 } }"),
          "Discreet work pays $3M more and carries six additional points of exposure risk."),
         ("Release brief",join(put("cm_case",0),put("cm_job",1),call("quote")),join(IDLE,check("cm_case > 0")),"Release the regional assignment and choose a generic tender.")],False)
    sheet(9,"COMPANY ACCOUNTS     /     MILLIONS",[
        "Available funds     §Y$[?cm_funds|1]M§!        Next payroll     $[?cm_payroll|1]M",
        "Last month      Receipts $[?cm_last_in|1]M       Expenditure $[?cm_last_out|1]M",
        "This month      Receipts $[?cm_income|1]M       Expenditure $[?cm_expenses|1]M",
        "Arrears     [?cm_arrears|0] months        Loyalty [?cm_loyalty|0]     Morale [?cm_morale|0]",
        "Subsidies move $10M from the treasury. A dividend returns $5M and costs 6 loyalty.",
        "Pay settlements cost $3M. Two months of serious unrest may cause a split.",
        "A security review reduces political exposure at a cost of 15 political power.",
        "Insolvent companies may still be rescued through sponsor support."],
        [("Subsidize",join(tmp("cm_transfer",-10),call("national"),tmp("cm_delta",10),call("change_funds")),
          "OR = { AND = { cwic_economy_enabled = yes NOT = { check_variable = { currentMoney < 0.01 } } } AND = { cwic_economy_disabled = yes has_political_power > 9 } }"),
         ("Dividend",join(spend(5),tmp("cm_transfer",5),call("national"),tmp("cm_delta",-6),call("change_loyalty")),funds(10)),
         ("Pay settlement",join(spend(3),tmp("cm_delta",10),call("change_loyalty"),add("cm_morale",5)),funds(3)),
         ("Security review",join("add_political_power = -15",add("cm_exposure",-10)),"has_political_power > 14 "+check("cm_exposure > 9"))])
    choices("logjob","cm_log_job^cm_log",jobs)
    choices("outcome","cm_log_result^cm_log",["Recalled","Completed","Partial success","Failed"],start=0)
    choices("injury","cm_log_wia^cm_log",["Fit","On duty","Wounded","Missing","Killed","Retired","Screening","Captured"],start=0)
    choices("damage","cm_log_kit^cm_log",["Serviceable","Damaged","Lost"],start=0)
    choices("disclosed","cm_log_leak^cm_log",["Sponsor undisclosed","Sponsor exposed"],start=0)
    sheet(10,"AFTER-ACTION REPORTS",[
        selector("history",[(check("cm_log_job^num > 0"),"§Y[CM_logjob]§!     /     [?cm_log_country^cm_log.GetName]     /     [CM_outcome]")],"No completed contracts on file."),
        "Report [?cm_report|0] of [?cm_log_job^num|0]",
        "Payments $[?cm_log_paid^cm_log|0]M     Deployment cost $[?cm_log_cost^cm_log|0]M",
        "Field battalions lost [?cm_log_loss^cm_log|0]     /     "+choices("log_squad","cm_log_s^cm_log",["Squad "+s for s in CALLSIGNS],"Independent contractor",start=0),
        selector("log_detail",[(check("cm_log_s^cm_log > -1"),"Specialist [CM_injury]     /     Equipment [CM_damage]     /     [CM_disclosed]")],"Independent firms keep their own personnel and equipment records."),
        "Personnel and kit outcomes are company estimates. Battalion counts are measured.",
        "The personnel archive keeps retired, missing and deceased specialists on file.",
        "Use the memorial index to move directly to their service records."],
        [("Previous report",cycle("cm_log","cm_log_job^num",0,-1),check("cm_log_job^num > 0")),
         ("Next report",cycle("cm_log","cm_log_job^num",0),check("cm_log_job^num > 0")),
         ("Memorial index",join("for_loop_effect = { end = cm_status^num value = cm_search break = cm_found",
            cycle("cm_p","cm_status^num",0),cond("OR = { check_variable = { cm_status^cm_p = 4 } check_variable = { cm_status^cm_p = 5 } }",tmp("cm_found",1),put("cm_tab",2)),"}"),OWN)],False)
    write("interface/CWIC_Mercenaries.gui",block("guiTypes",block("containerWindowType",
        'name = "cm_window" position = { x = 0 y = 0 } size = { width = 1056 height = 654 }',
        'orientation = center origo = center moveable = yes clipping = no click_to_front = yes',
        'background = { name = "Background" spriteType = "GFX_cm_desk" }',*objects)))
    write("common/scripted_guis/CWIC_Mercenaries.txt",block("scripted_gui",block("cm_desk",
         'context_type = player_context window_name = "cm_window" dirty = cm_revision',
         'ai_enabled = { always = no } visible = { is_ai = no cwic_merc_enabled = yes check_variable = { cm_open_ui = 1 } }',
         block("triggers",*triggers),block("effects",*actions))))
    write("common/scripted_localisation/CWIC_Mercenaries.txt",join(*SELECTORS))
