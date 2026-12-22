from desk import *

def trading():
    jobs=[x[0] for x in JOBS]
    items=[x[0] for x in KIT]
    offer=choices("job","cm_job",jobs)
    selector("privacy",[(check("cm_job = 12"),"Covert"),(check("cm_discretion = 2"),"Discreet")],"Public")
    selector("visibility",[(check("cm_brief = 12"),"Covert"),(check("cm_cover = 2"),"Discreet")],"Public")
    phase=choices("phase","cm_phase",["Open Tender","Active Service"],"No Active Contract")
    previous=join(add("cm_row",-1),cond(check("cm_row < 0"),put("cm_row",0)),call("read_offer"))
    sheet(6,"INTERNATIONAL CONTRACTS   |   Open Tenders: [?global.cm_board^num|0]",[
        selector("offer",[(check("cm_brief > 0"),"[?cm_employer.GetName]   |   "+choices("brief","cm_brief",jobs)+"   |   $[?cm_fee|0]M   |   [?cm_period|0]d   |   [CM_visibility]")],"No tender selected. Refresh the board or post a tender under Global Market."),
        choices("jobtext","cm_brief",[j[6] for j in JOBS]),
        "Recommended: "+choices("fit","cm_fit",SQUADS)+"   |   "+choices("lot","cm_preferred",items),
        "Squad [CM_squad_name]   |   [CM_team]   |   [CM_person]   |   "+choices("load","cm_load",items),
        "Officer: [CM_status]     Serviceable Lots: [?cm_gear^cm_load|0]     Squad Strength: [?cm_strength^cm_s|0]%",
        "Support Level: "+choices("protection","cm_protection",["Standard","Extra Transport","Medical Cover","Full Contingency"],start=0)+"   |   Op. Cost: $[?cm_cost|0]M",
        "§YEstimates:§!   Success [?cm_odds|0]%    Casualty [?cm_injury|0]%    Damage [?cm_loss|0]%    Leak [?cm_leak|0]%",
        "Readiness:   XP [?cm_xp^cm_s|0]   Fatigue [?cm_fatigue^cm_s|0]   Risk [?cm_risk|0]%   Recon Bonus [?cm_intel|0]",
        selector("package_note",[("OR = { check_variable = { cm_brief = 10 } check_variable = { cm_brief = 11 } }","Formation Grade: "+choices("fieldgrade","cm_field_grade",GRADES)+"   |   Contract requires a surviving formation.")],"Prototype trials validate on the mission type listed under Research.")],
        [("Previous Tender",previous),("Next Tender",join(add("cm_row",1),call("read_offer"))),("Refresh Board",call("read_offer")),
         ("Next Squad",cycle("cm_s","cm_srole^num",0)),("Next Officer",cycle("cm_p","cm_status^num",0)),
         ("Loadout",cycle("cm_load",12)),("Support Level",cycle("cm_protection",4,0)),
         ("Sign Contract",call("start_contract"),join(FREE,call("can_sign")),"Commit the selected squad, officer, and loadout. Combat formations require Level III; discreet tenders need 20 Standing; covert work requires 30 Standing and a 40% network."),
         ("Attach Aide",put("cm_support","cm_p"),FREE,"Assign this specialist as supporting aide, then pick another officer to lead. Both deploy from headquarters."),
         ("Clear Aide","clear_variable = cm_support","has_variable = cm_support"),
         ("Find Eligible",call("find_offer"),check("global.cm_board^num > 0"),"Locate an open tender matching this squad, officer, and equipment loadout.")])
    label("support",243,602,selector("aide",[("has_variable = cm_support","Aide File #[?cm_support|0]   |   Lead File #[?cm_p|0]")],"No supporting specialist attached."),join(tab(6),OWN),370)
    choices("active_job","cm_active_job",jobs)
    choices("active_squad","cm_active_team",CALLSIGNS,start=0)
    sheet(7,"ACTIVE DEPLOYMENTS",[
        "Client Status: "+phase+"   |   "+selector("client_job",[(check("cm_phase > 0"),offer)],"Select a contract under Global Market."),
        "Days Remaining: [?cm_days|0]     Escrow: $[?cm_escrow|0]M     Disbursed: $[?cm_paid|0]M",
        "Contract Battalions: [?cm_present|0] active of [?cm_expected|0] dispatched",
        "Combat tours may be renewed in their final 30 days by funding a full second term.",
        "Company Deployments: [?cm_clients^num|0] / [?cm_slots|0] Slots Active",
        selector("active", [("has_variable = cm_recall_target","[?cm_recall_target.GetName]   |   [CM_active_job]   |   Squad [CM_active_squad]   |   [?cm_active_days|0]d"),(check("cm_clients^num > 0"),"Cycle clients to inspect an active detachment.")],"No company squads currently deployed."),
        "Recalling a squad terminates service immediately and forfeits the remaining balance.",
        "Unearned escrow returns to the client; company assets release upon settlement."],
        [("Next Client",call("next_client"),check("cm_clients^num > 0")),
         ("Recall Squad","var:cm_recall_target = { cwic_merc_end_contract = yes } clear_variable = cm_recall_target",
          join("has_variable = cm_recall_target","var:cm_recall_target = { check_variable = { cm_phase = 2 } check_variable = { cm_provider = PREV.id } }")),
         ("Renew Tour",call("renew"),join(call("is_field"),check("cm_phase = 2"),check("cm_days < 31"),call("can_afford_contract"))),
         ("Cancel / End",call("end_contract"),check("cm_phase > 0"),"Withdraw an open tender or terminate active service. Unearned escrow returns to the treasury.")],False)
    case_free=join(IDLE,check("cm_case = 0"))
    independent=choices("firm","cm_firm",FIRMS,"Veterans of [?global.cm_founder^cm_firm.GetName]")
    bidder=choices("bidder","cm_bidder_name",NAMES)
    sheet(8,"GLOBAL MARKET   |   DEFENSE PROCUREMENT",[
        "Contract: §Y"+offer+"§!   |   $[?cm_quote|0]M   |   [?cm_term|0]d   |   [CM_privacy]",
        choices("scope","cm_job",[j[6] for j in JOBS]),
        "Combat Grade: "+choices("package","cm_grade",GRADES)+"   |   [CM_phase]   |   [?cm_site.GetName]",
        "Independent Firm: "+independent+"   |   "+selector("available",[(call("company_available"),"§GAvailable§!")],"Unavailable"),
        "Sponsor Company: "+selector("bid",[("has_variable = cm_bidder","[?cm_bidder.GetName]   |   "+bidder+"   |   Standing [?cm_bidder_rep|0]")],"Browse sponsors to select a state-backed company."),
        "Post an open tender, invite a specific sponsor, or hire an independent firm directly.",
        "Open tenders hold full escrow for 30 days and may be withdrawn under Deployments.",
        "For domestic service, invite your own company and sign the tender under Contracts.",
        "With the national economy disabled, each $1M spends 1 Political Power instead."],
        [("Mission Type",join(cycle("cm_job",13),call("quote")),case_free),
         ("Combat Grade",join(cycle("cm_grade",5),call("quote")),join(IDLE,call("is_field"))),
         ("Target State",call("next_site"),IDLE),("Next Firm",cycle("cm_firm","global.cm_open^num")),
         ("Next Sponsor",call("next_supplier")),
         ("Post Tender",call("offer_contract"),join(IDLE,call("job_valid"),call("can_afford_contract")),"Post to the international board; the first eligible company to sign takes the contract."),
         ("Invite Sponsor",join(call("offer_contract"),cond(check("cm_phase = 1"),put("cm_invite","cm_bidder"))),
          join(IDLE,call("job_valid"),call("can_afford_contract"),"has_variable = cm_bidder var:cm_bidder = { cwic_merc_has_company = yes NOT = { has_war_with = PREV } }")),
         ("Hire Firm",join(call("offer_contract"),call("hire_firm")),join(IDLE,call("job_valid"),call("can_afford_contract"),call("company_available")),"Place full fee in escrow and mobilize the selected independent firm immediately."),
         ("Discretion",join(cycle("cm_discretion",3),call("quote")),join(IDLE,"NOT = { check_variable = { cm_job = 12 } }"),
          "Discreet tenders add $3M in broker fees and +6% exposure risk."),
         ("Release Brief",join(put("cm_case",0),put("cm_job",1),call("quote")),join(IDLE,check("cm_case > 0")),"Release the regional operational brief to configure a standard tender.")],False)
    sheet(9,"COMPANY ACCOUNTS   |   USD MILLIONS",[
        "Operating Cash: §Y$[?cm_funds|1]M§!       Next Payroll: $[?cm_payroll|1]M",
        "Prior Month:     Revenue $[?cm_last_in|1]M       Expenses $[?cm_last_out|1]M",
        "Current Month:   Revenue $[?cm_income|1]M       Expenses $[?cm_expenses|1]M",
        "Payroll Arrears: [?cm_arrears|0] mo       Loyalty: [?cm_loyalty|0]       Morale: [?cm_morale|0]",
        "Subsidies inject $10M from state funds; dividends remit $5M at a cost of 6 Loyalty.",
        "Pay settlements cost $3M. Sustained unrest below 20 Loyalty risks a veteran breakaway.",
        "Counterintelligence reviews spend 15 Political Power to reduce diplomatic Exposure.",
        "Insolvent companies remain salvageable through direct treasury subsidies."],
        [("Subsidize $10M",join(tmp("cm_transfer",-10),call("national"),tmp("cm_delta",10),call("change_funds")),
          "OR = { AND = { cwic_economy_enabled = yes NOT = { check_variable = { currentMoney < 0.01 } } } AND = { cwic_economy_disabled = yes has_political_power > 9 } }"),
         ("Dividend $5M",join(spend(5),tmp("cm_transfer",5),call("national"),tmp("cm_delta",-6),call("change_loyalty")),funds(10)),
         ("Pay Settlement",join(spend(3),tmp("cm_delta",10),call("change_loyalty"),add("cm_morale",5)),funds(3)),
         ("Security Review",join("add_political_power = -15",add("cm_exposure",-10)),"has_political_power > 14 "+check("cm_exposure > 9"))])
    choices("logjob","cm_log_job^cm_log",jobs)
    choices("outcome","cm_log_result^cm_log",["Recalled","Completed","Partial Success","Failed"],start=0)
    choices("injury","cm_log_wia^cm_log",["Fit","On Duty","Wounded","Missing","KIA","Retired","Screening","Captured"],start=0)
    choices("damage","cm_log_kit^cm_log",["Serviceable","Damaged","Written Off"],start=0)
    choices("disclosed","cm_log_leak^cm_log",["Sponsor Undisclosed","Sponsor Exposed"],start=0)
    sheet(10,"AFTER-ACTION ARCHIVE",[
        selector("history",[(check("cm_log_job^num > 0"),"§Y[CM_logjob]§!   |   [?cm_log_country^cm_log.GetName]   |   [CM_outcome]")],"No completed contracts archived yet."),
        "Dossier #[?cm_report|0] of [?cm_log_job^num|0]",
        "Disbursed: $[?cm_log_paid^cm_log|0]M     Op. Cost: $[?cm_log_cost^cm_log|0]M",
        "Battalions Lost: [?cm_log_loss^cm_log|0]   |   "+choices("log_squad","cm_log_s^cm_log",["Squad "+s for s in CALLSIGNS],"Independent Contractor",start=0),
        selector("log_detail",[(check("cm_log_s^cm_log > -1"),"Officer: [CM_injury]   |   Equipment: [CM_damage]   |   [CM_disclosed]")],"Independent firms maintain their own internal personnel and equipment ledgers."),
        "Casualty and equipment damage figures are staff estimates; battalion losses are exact.",
        "Retired, missing, and fallen specialists remain permanently logged in personnel files.",
        "Use Memorial Index to jump directly to retired or fallen personnel dossiers."],
        [("Previous File",cycle("cm_log","cm_log_job^num",0,-1),check("cm_log_job^num > 0")),
         ("Next File",cycle("cm_log","cm_log_job^num",0),check("cm_log_job^num > 0")),
         ("Memorial Index",join("for_loop_effect = { end = cm_status^num value = cm_search break = cm_found",
            cycle("cm_p","cm_status^num",0),cond("OR = { check_variable = { cm_status^cm_p = 4 } check_variable = { cm_status^cm_p = 5 } }",tmp("cm_found",1),put("cm_tab",2)),"}"),OWN)],False)
    write("interface/CWIC_Mercenaries.gui",block("guiTypes",block("containerWindowType",
        'name = "cm_window" position = { x = 0 y = 0 } size = { width = 1056 height = 654 }',
        'orientation = center origo = center moveable = yes clipping = no click_to_front = yes',
        'background = { name = "Background" spriteType = "GFX_cm_desk" }',*objects)))
    write("common/scripted_guis/CWIC_Mercenaries.txt",block("scripted_gui",block("cm_desk",
         'context_type = player_context window_name = "cm_window" dirty = cm_revision',
         'ai_enabled = { always = no } visible = { is_ai = no cwic_merc_enabled = yes check_variable = { cm_open_ui = 1 } }',
         block("triggers",*triggers),block("effects",*actions))))
    # build.py writes the scripted texts, after the modules that add to them.
