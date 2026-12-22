"""The decision layer: two decision categories, their decisions and the events they open.

Play happens here. Every decision and every event option calls one effect of
common/scripted_effects/CWIC_Mercenaries_orders.txt (hand-kept), so the tests can run it.
The windows written by register.py only show.
"""
from catalogue import *
from common import *

EVENTS = ["add_namespace = cwic_merc"]

# Icon of the order decision for each kind of work, in the order of JOBS.
JOB_ICONS = ["hol_draw_up_staff_plans", "generic_construction", "generic_trucks", "generic_merge_plant_materiel",
             "generic_air", "infiltrate_state", "generic_army_support", "generic_police_action", "generic_welfare",
             "generic_military", "generic_tank", "generic_operation"]
# What the order decision says the work is for, in the government's own words.
JOB_NOTES = [
    "Foreign instructors take a cadre of ours through a full course. The army keeps what it learns.",
    "Guards for the work crews in one of our states, so that repairs go on whatever happens round them.",
    "An escort for the supply columns. While it rides with them the army is easier to supply.",
    "A recovery party for vehicles left in the field. The contractor keeps part of what it brings in.",
    "Aircraft and men to bring out people we cannot reach ourselves.",
    "A survey of ground we mean to work in. A good report makes the next contract there safer.",
    "Staff officers on loan to the general staff for a season of planning.",
    "Men with experience of this kind of war, attached to a campaign we are already fighting.",
    "Lorries and aircraft for relief supplies. Deliveries that arrive are remembered.",
    "A formation of foreign soldiers under our command for half a year, paid in four parts.",
    "A formation to stiffen the defence until the contract runs out.",
    "Work that is not to be traced to us. If it is traced, it is traced to whoever sent the men.",
]
FIELD = (10, 11)


def tip(key, text):
    return "custom_effect_tooltip = " + loc(key, text)


def run(*lines):
    return block("hidden_effect", *lines)


def cost(millions):
    """The mod's own way of showing a money price on a decision (FRE_ECO_has_50_mil and others)."""
    key = f"CM_cost_{millions}"
    loc(key, f"£dollarsmall  §G{millions}M§!")
    loc(key + "_blocked", f"£dollarsmall  §R{millions}M§!")
    return join(block("custom_cost_trigger", tmp("cmt_bill", millions), call("d_can_pay")), "custom_cost_text = " + key)


def decision(key, title, desc, *body):
    loc(key, title)
    loc(key + "_desc", desc)
    return block(key, *body, "ai_will_do = { factor = 0 }")


def event(n, title, desc, picture, *options, extra=""):
    key = f"cwic_merc.{n}"
    opts = []
    for j, (text, *body) in enumerate(options):
        # Not .a, .b, .c: the fourth letter would be the key of the description.
        opts.append(block("option", "name = " + loc(f"{key}.o{j + 1}", text), *body))
    EVENTS.append(block("country_event", "id = " + key, "title = " + loc(key + ".t", title),
                        "desc = " + loc(key + ".d", desc), "picture = " + picture, "is_triggered_only = yes", extra, *opts))


def pick(n, effect_name):
    return run(put("cm_pick", n), call(effect_name))


def categories():
    loc("CM_affairs", "Private Military Affairs")
    loc("CM_affairs_desc", "Soldiers can be had for money. From here the government orders work from foreign military "
        "companies, engages a firm by name, or charters a company of its own. A posted order sets the whole fee aside "
        "for thirty days.")
    loc("CM_company", "The Company")
    loc("CM_company_desc", "The government's own military company: what work it takes abroad, whom it is recalled "
        "from, and what passes between its accounts and the treasury. Its people and its record are in the register.")
    write("common/decisions/categories/CWIC_Mercenaries.txt", join(
        "# Written by _tools/mercenaries/decisions.py. The headers are in interface/CWIC_Mercenaries_register.gui.",
        block("CM_affairs", "icon = infiltration", "priority = 59", "allowed = { always = yes }",
              "visible = { cwic_merc_enabled = yes is_ai = no NOT = { tag = UNS } }",
              "scripted_gui = cm_affairs_header_gui"),
        block("CM_company", "icon = generic_military", "priority = 58", "allowed = { always = yes }",
              "visible = { cwic_merc_has_company = yes is_ai = no }",
              "scripted_gui = cm_company_header_gui")))


def employer():
    out = []
    idle = "cwic_merc_eligible = yes " + check("cm_phase = 0")
    loc("CM_order_tt", "The order is drawn up. We then decide who is to have it: nothing is spent before that.")
    for i, (title, days, fee, threat, *_rest) in seq(JOBS):
        shown = fee + 6 if i in FIELD else fee
        seen = idle
        ready = ""
        if i in FIELD:
            seen += " has_war = yes"
            ready = "available = { " + call("d_field_possible") + " }"
        if i == 8:
            seen += " " + call("d_unrest")
        if i == 12:
            seen += " cwic_esp_has_service = yes"
        length = f"{days} days" if i not in FIELD else f"{days} days, renewable"
        price = f"from ${shown}M" if i in FIELD else f"${shown}M"
        out.append(decision(f"CM_order_{i}", "Order: " + title.lower(),
                            f"{JOB_NOTES[i - 1]}\\n\\nFee {price}. Term {length}. Danger {threat} in 100.",
                            "icon = " + JOB_ICONS[i - 1], "fire_only_once = no", "visible = { " + seen + " }", ready,
                            cost(shown),
                            block("complete_effect", "custom_effect_tooltip = CM_order_tt", pick(i, "d_order"))))
    out.append(decision(
        "CM_invite", "Name [From.GetNameDef]'s company for the order",
        "Our order lies on the open board. We can name the company of [From.GetNameDef] for it: no other house may "
        "then sign, and theirs is told. If they do not answer, the order lapses with its thirty days.",
        "icon = generic_political_discourse", "fire_only_once = no",
        "target_root_trigger = { is_ai = no " + check("cm_phase = 1") + " NOT = { has_variable = cm_invite } }",
        "target_array = global.cm_sponsors",
        "target_trigger = { FROM = { cwic_merc_has_company = yes NOT = { tag = ROOT } NOT = { has_war_with = ROOT } } }",
        "available = { FROM = { cwic_merc_based = yes } }",
        block("complete_effect", tip("CM_invite_tt", "Only [From.GetNameDef]'s company may now take the order."),
              run(call("d_invite")))))
    out.append(decision(
        "CM_withdraw", "Take the order off the board",
        "No one has signed. The money set aside comes back to the treasury in full.",
        "icon = generic_break_treaty", "fire_only_once = no",
        "visible = { " + check("cm_phase = 1") + " }",
        block("complete_effect", tip("CM_withdraw_tt", "The tender ends. §G$[?cm_escrow|0]M§! returns to the treasury."),
              run(call("d_cancel")))))
    out.append(decision(
        "CM_terminate", "Send the contractors home",
        "The contract ends today. What has been paid stays paid; what is still held comes back to us. A formation "
        "in the field leaves the line at once.",
        "icon = generic_break_treaty", "fire_only_once = no",
        "visible = { " + check("cm_phase = 2") + " }",
        block("complete_effect", tip("CM_terminate_tt", "The contract ends. §G$[?cm_escrow|0]M§! held for the "
                                     "contractor returns to the treasury. The work is not done."),
              run(call("d_cancel")))))
    loc("CM_renew_days_tt", "The formation is in its last thirty days.")
    out.append(decision(
        "CM_renew", "Keep the formation for another term",
        "A formation in the field can be kept on in its last thirty days. The whole fee for a second term is set "
        "aside now, and the rest of the first is released to the contractor.",
        "icon = generic_military", "fire_only_once = no",
        "visible = { " + check("cm_phase = 2") + " cwic_merc_is_field = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_renew_days_tt " + check("cm_days < 31") + " } "
        "cwic_merc_can_afford_contract = yes cwic_merc_job_valid = yes }",
        block("complete_effect", tip("CM_renew_tt", "The term is extended by [?cm_term|0] days for §R$[?cm_quote|0]M§!."),
              run(call("d_renew")))))
    out.append(decision(
        "CM_quiet_on", "Keep our contracts out of the papers",
        "Orders can be placed through intermediaries. It costs three million more each time, only a company of "
        "some standing will take such work, and the men who do it are a little likelier to talk.",
        "icon = generic_operation", "fire_only_once = no",
        "visible = { cwic_merc_eligible = yes NOT = { has_country_flag = cm_quiet } }",
        block("complete_effect", tip("CM_quiet_on_tt", "Orders placed from now on are §Ydiscreet§!: $3M dearer, "
                                     "open only to companies with a standing of 20, six points likelier to leak."),
              "set_country_flag = cm_quiet")))
    out.append(decision(
        "CM_quiet_off", "Place our contracts openly again",
        "The intermediaries are paid off. Orders go on the board under the government's own name.",
        "icon = generic_political_discourse", "fire_only_once = no",
        "visible = { has_country_flag = cm_quiet }",
        block("complete_effect", tip("CM_quiet_off_tt", "Orders placed from now on are §Ypublic§!."),
              "clr_country_flag = cm_quiet")))
    loc("CM_charter_pp_tt", "Founding takes §Y25§! political power as well as the money"
        " (with the national economy off: §Y50§! political power and no money).")
    out.append(decision(
        "CM_charter", "Charter a military company",
        "A company of our own: a headquarters in the capital, six specialists and two squads to begin with, "
        "$20M of working capital. It takes foreign contracts for its own account and ours, and it has to be paid "
        "every month whether it works or not.",
        "icon = generic_prepare_civil_war", "fire_only_once = no",
        "visible = { cwic_merc_full = yes cwic_merc_eligible = yes NOT = { has_country_flag = cm_company } "
        "NOT = { has_country_flag = cm_dormant } }",
        "available = { custom_trigger_tooltip = { tooltip = CM_charter_pp_tt cwic_merc_d_can_charter = yes } }",
        cost(25),
        block("complete_effect", tip("CM_charter_tt", "The law officers bring the founding papers and we choose the "
                                     "form of the company. The money and the political power are spent when the "
                                     "papers are signed."), run(call("d_charter")))))
    out.append(decision(
        "CM_revive", "Take the company back on the books",
        "The company was laid up when we could no longer keep it. Its papers, its stores and such of its people as "
        "stayed are still there.",
        "icon = generic_prepare_civil_war", "fire_only_once = no",
        "visible = { has_country_flag = cm_dormant cwic_merc_enabled = yes }",
        "available = { cwic_merc_eligible = yes }",
        block("complete_effect", tip("CM_revive_tt", "The company is ours to direct again."), run(call("d_revive")))))
    return out


def company():
    out = []
    out.append(decision(
        "CM_answer", "Answer the tender of [From.GetNameDef]",
        "[From.GetNameDefCap] asks for §Y[From.CM_job]§!: $[?From.cm_quote|0]M over [?From.cm_term|0] days. "
        "The staff proposes an officer, a squad and a load before anything is signed.",
        "icon = generic_army_support", "fire_only_once = no",
        "target_root_trigger = { is_ai = no cwic_merc_has_company = yes }",
        "target_array = global.cm_board",
        "target_trigger = { FROM = { " + check("cm_phase = 1") + " NOT = { has_war_with = ROOT } "
        "OR = { NOT = { has_variable = cm_invite } " + check("cm_invite = ROOT.id") + " } } }",
        "available = { cwic_merc_based = yes custom_trigger_tooltip = { tooltip = " +
        loc("CM_answer_slot_tt", "A deployment is free ([?cm_clients^num|0] of [?cm_slots|0] in use).") + " " +
        check("cm_clients^num < cm_slots") + " } custom_trigger_tooltip = { tooltip = " +
        loc("CM_answer_loyal_tt", "The company's loyalty is 20 or more.") + " " + check("cm_loyalty > 19") + " } }",
        block("complete_effect", tip("CM_answer_tt", "The operations room draws up its proposal."), run(call("d_answer")))))
    out.append(decision(
        "CM_recall", "Recall our people from [From.GetNameDef]",
        "The squad comes home at once. The client keeps what it has not yet paid, and the contract goes into the "
        "record as broken off by us.",
        "icon = generic_break_treaty", "fire_only_once = no",
        "target_root_trigger = { is_ai = no cwic_merc_has_company = yes " + check("cm_clients^num > 0") + " }",
        "target_array = cm_clients",
        "target_trigger = { FROM = { " + check("cm_phase = 2") + " has_variable = cm_provider " +
        check("cm_provider = ROOT.id") + " } }",
        block("complete_effect", tip("CM_recall_tt", "Service with [From.GetNameDef] ends today. "
                                     "§R$[?From.cm_escrow|0]M§! of the fee is given up."), run(call("d_recall")))))
    out.append(decision(
        "CM_subsidy", "Vote the company a subsidy",
        "Ten million from the treasury to the company's account, for a payroll it cannot meet or a purchase it "
        "cannot wait for.",
        "icon = generic_fundraising", "fire_only_once = no", "visible = { cwic_merc_has_company = yes }", cost(10),
        block("complete_effect", tip("CM_subsidy_tt", "The company receives §G$10M§!."), run(call("d_subsidy")))))
    loc("CM_funds10_tt", "The company holds $10M or more.")
    loc("CM_funds3_tt", "The company holds $3M or more.")
    out.append(decision(
        "CM_dividend", "Draw a dividend",
        "Five million of the company's earnings go to the treasury. The men see where the money they earned went.",
        "icon = generic_industry", "fire_only_once = no", "days_re_enable = 30",
        "visible = { cwic_merc_has_company = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_funds10_tt NOT = { " + check("cm_funds < 10") + " } } }",
        block("complete_effect", tip("CM_dividend_tt", "The treasury receives §G$5M§!. Loyalty §R-6§!."),
              run(call("d_dividend")))))
    out.append(decision(
        "CM_settlement", "Settle the pay claims",
        "Arrears, allowances for the families and the claims nobody has answered: three million of the company's "
        "own money clears the list.",
        "icon = eng_trade_unions_support", "fire_only_once = no", "days_re_enable = 30",
        "visible = { cwic_merc_has_company = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_funds3_tt NOT = { " + check("cm_funds < 3") + " } } }",
        block("complete_effect", tip("CM_settlement_tt", "The company pays §R$3M§!. Loyalty §G+10§!, morale §G+5§!."),
              run(call("d_settlement")))))
    loc("CM_exposure10_tt", "The company's exposure is 10 or more.")
    out.append(decision(
        "CM_security", "Order a security review",
        "Who has seen which papers, who drinks with which correspondent. The review is ours to order, and it "
        "costs us favours rather than money.",
        "icon = oppression", "fire_only_once = no", "days_re_enable = 30", "cost = 15",
        "visible = { cwic_merc_has_company = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_exposure10_tt " + check("cm_exposure > 9") + " } }",
        block("complete_effect", tip("CM_security_tt", "Exposure §G-10§!."), run(call("d_security")))))
    out.append(decision(
        "CM_open_register", "Open the company register",
        "The staff list with every specialist's file, and the reports of contracts closed. The register shows; "
        "it decides nothing.",
        "icon = generic_research", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + check("cm_reg_open = 0") + " }",
        block("complete_effect", run(call("d_open_register")))))
    return out


def decisions(old_desk=True):
    out = employer()
    kept = []
    if old_desk:
        # Codex's desk stays reachable until buildings, recruitment, stores and programmes are decisions too.
        loc("CM_register", "Open the old company desk")
        loc("CM_register_desc", "The first interface of the company, kept until the rest of its business has moved "
            "into decisions: buildings, recruitment, squads, stores and programmes are still done there.")
        kept.append(block("CM_register", "icon = generic_research cost = 0 fire_only_once = no",
                          "visible = { is_ai = no cwic_merc_has_company = yes NOT = { check_variable = { cm_open_ui = 1 } } }",
                          "complete_effect = { hidden_effect = { cwic_merc_open = yes } }", "ai_will_do = { factor = 0 }"))
    loc("CM_kahle", "Authorize the Kahle Brigade")
    loc("CM_kahle_desc", "Establish a separate military organization under an international volunteer charter. "
        "The civilian solidarity program continues its work.")
    kahle = block(
        "CM_kahle", "icon = mercenary cost = 0 fire_only_once = yes",
        "visible = { has_country_flag = cm_kahle_permitted cwic_merc_enabled = yes NOT = { has_country_flag = cm_company } }",
        "available = { cwic_merc_eligible = yes has_political_power > 24 OR = { AND = { cwic_economy_enabled = yes "
        "NOT = { check_variable = { currentMoney < 0.025 } } } AND = { cwic_economy_disabled = yes has_political_power > 49 } } }",
        "complete_effect = { cwic_merc_setup = yes set_variable = { cm_site = capital } set_country_flag = cm_kahle "
        "set_variable = { cm_name = 7 } set_variable = { cm_charter = 3 } cwic_merc_establish_company = yes }",
        "ai_will_do = { factor = 0 }")
    write("common/decisions/CWIC_Mercenaries.txt", join(
        "# Written by _tools/mercenaries/decisions.py. Effects: common/scripted_effects/CWIC_Mercenaries_orders.txt.",
        block("CM_affairs", *out, kahle), block("CM_company", *company(), *kept)))


def events():
    data = ("§Y[CM_job]§! ([CM_privacy])\\n[CM_scope]\\nFee $[?cm_quote|0]M     Term [?cm_term|0] days     "
            "Danger [?cm_threat|0] in 100")
    selector("order_grade", [("cwic_merc_is_field = yes", "\\nFormation: [CM_package]")], "")
    afford = "cwic_merc_can_afford_contract = yes cwic_merc_job_valid = yes"
    firms = []
    for k in (1, 2, 3):
        name = choices(f"short{k}", f"cm_short{k}", FIRMS, f"Veterans of [?global.cm_founder^cm_short{k}.GetName]")
        # The event frame holds five options (seen in the game run of 2026-12-21): the third firm is offered
        # only when the country's own company is not.
        third = " NOT = { cwic_merc_d_own_ready = yes }" if k == 3 else ""
        firms.append((f"Engage {name} ([?cm_win{k}|0] in 100).",
                      "trigger = { " + check(f"cm_short{k} > 0") + " " + afford + third + " }",
                      tip(f"CM_engage_tt_{k}", "The whole fee is set aside and a quarter of it paid over at once. "
                          "The firm starts today."), pick(k, "d_engage")))
    event(20, "The order on the minister's desk",
          "The file is complete: the work wanted, the fee and the term. It remains to say who is to have it. An "
          "order put to open tender lies thirty days on the international board, and the first company whose "
          "government lets it sign takes the work. A firm engaged by name starts at once, with its own men and "
          "its own stores, and answers to no government but ours while we pay.\\n\\n" + data + "[CM_order_grade]",
          "GFX_report_event_generic_read_write",
          ("Put it out to open tender.", "trigger = { " + afford + " }",
           tip("CM_tender_tt", "The whole fee is set aside for thirty days. If no company signs, it comes back."),
           run(call("d_tender"))),
          *firms,
          ("Give the work to [CM_company].", "trigger = { cwic_merc_has_company = yes cwic_merc_d_own_ready = yes " + afford + " }",
           tip("CM_own_tt", "The fee is set aside for our own company, and its staff proposes a team."),
           run(call("d_own"))),
          ("Withdraw the order.", run(call("d_drop"))))
    sizes = ["Militia: three battalions.", "Light infantry: four battalions.",
             "Mobile infantry: five lorried battalions.", "Professionals: six battalions."]
    event(21, "A formation for the front",
          "The general staff asks for men it does not have to train. A contract formation fights under our command "
          "for its term and then goes home; sooner, if we stop paying or lose the capital. It is paid in four parts, "
          "a quarter down. The better the formation, the more the treasury must set aside, and it will not be sent "
          "to an army already larger than its government can keep in the field.\\n\\n"
          "§Y[CM_job]§!     Term [?cm_term|0] days     Danger [?cm_threat|0] in 100",
          "GFX_report_event_military_planning",
          *[(sizes[g - 1] + f" $[?cm_fg{g}|0]M.",
             "trigger = { " + tmp("cmt_bill", f"cm_fg{g}") + " " + call("d_can_pay") + " }",
             pick(g, "d_grade")) for g in (1, 2, 3, 4)],
          ("Withdraw the order.", run(call("d_drop"))))
    terms = [("A state military corporation.", "The ministry appoints the board. Loyalty is easier to keep; so is the "
              "trail back to us: exposure risk §R+10§! on every contract."),
             ("A private company.", "A commercial house that happens to have one shareholder. Every deployment costs "
              "it §G$1M§! less, and it lives or dies by punctual pay."),
             ("A corps of international volunteers.", "Men who come for the cause. It may serve only governments of our "
              "own persuasion, our allies, or ourselves."),
             ("A veterans' association.", "Old soldiers looking after their own. They begin with experience and train "
              "their replacements cheaply."),
             ("A front for the intelligence service.", "On paper a trading house. Exposure risk §G-10§! on every "
              "contract.")]
    loc("CM_found_cost_tt", "§R$25M§! and §R25§! political power. The company opens with $20M, six specialists and "
        "two squads in [?cm_site.GetName].")
    event(22, "The founding papers",
          "The law officers have drawn the articles five ways. Each puts the same $20M of working capital into the "
          "company and costs the same $5M to set up. They differ in whom the company answers to, and so in what it "
          "is good for and how easily its work is traced to this government. The form can be changed later, at a "
          "price in money and in the goodwill of the men.\\n\\nThe company will be housed in §Y[?cm_site.GetName]§!.",
          "GFX_report_event_generic_sign_treaty1",
          *[(name, "trigger = { cwic_merc_can_found = yes }", "custom_effect_tooltip = CM_found_cost_tt",
             tip(f"CM_found_tt_{i}", text), pick(i, "d_found")) for i, (name, text) in seq(terms)],
          # Five forms fill the frame. This one is there only so the event can never be without an option.
          ("Put the papers away.", "trigger = { NOT = { cwic_merc_can_found = yes } }"))
    for k in (1, 3):
        choices(f"pk{k}_call", f"cm_pk{k}_s", CALLSIGNS, start=0)
        choices(f"pk{k}_role", f"cm_srole^cm_pk{k}_s", SQUADS)
    selector("pk3_line", [(check("cm_pk3_ok = 1"),
                          "\\n§YThe second team§!: squad [CM_pk3_call] ([CM_pk3_role]), the best squad kept at home. "
                          "Success [?cm_pk3_odds|0], wounds [?cm_pk3_injury|0], exposure [?cm_pk3_leak|0]. "
                          "Outlay $[?cm_pk3_cost|0]M.")], "")
    selector("pk_note", [("OR = { " + check("cm_pk1_ok = 1") + " " + check("cm_pk2_ok = 1") + " " + check("cm_pk3_ok = 1") + " }", "")],
             "\\n\\n§RThe staff cannot put a team together.§! Either no squad is fit to go, no officer is free, the stores "
             "are empty, the company cannot meet the outlay, or the client will not have us: field service wants a "
             "company of the third level, discreet work a standing of 20, covert work a standing of 30 and "
             "agents of our own to cover it.")
    event(23, "The staff's proposal",
          "The operations room has read the tender of [?cm_employer.GetNameDef] and proposes an officer, a squad "
          "and a load. The figures are the staff's own estimate, out of a hundred, and the staff has been wrong "
          "before. The outlay is the company's own money, spent whatever happens; the fee is paid a quarter down "
          "and the rest on a good result.\\n\\n"
          "§Y[CM_brief]§!     Fee $[?cm_fee|0]M     [?cm_period|0] days     Danger [?cm_risk|0] in 100\\n"
          "Officer: [CM_first] [CM_last]     Load: [CM_load]\\n\\n"
          "§YAs they stand§!: squad [CM_pk1_call] ([CM_pk1_role]). Success [?cm_pk1_odds|0], wounds "
          "[?cm_pk1_injury|0], exposure [?cm_pk1_leak|0]. Outlay $[?cm_pk1_cost|0]M.\\n"
          "§YFully prepared§!: the same squad with extra transport, medical cover and a reserve. Success "
          "[?cm_pk2_odds|0], wounds [?cm_pk2_injury|0], exposure [?cm_pk2_leak|0]. Outlay $[?cm_pk2_cost|0]M."
          "[CM_pk3_line][CM_pk_note]",
          "GFX_report_event_military_planning",
          ("Send them as they stand.", "trigger = { " + check("cm_pk1_ok = 1") + " }", pick(1, "d_send")),
          ("Send them fully prepared.", "trigger = { " + check("cm_pk2_ok = 1") + " }", pick(2, "d_send")),
          ("Send the second team.", "trigger = { " + check("cm_pk3_ok = 1") + " }", pick(3, "d_send")),
          ("Let the tender lie.", run(call("d_decline"))))
    event(24, "Named for a contract",
          "The [From.GetAdjective] government has put an order on the international board and named our company "
          "for it. While the invitation stands no other house may sign. It lapses with the tender, thirty days "
          "after it was posted, and nothing obliges us to answer.\\n\\n"
          "§Y[From.CM_job]§!     Fee $[?From.cm_quote|0]M     [?From.cm_term|0] days",
          "GFX_report_event_generic_read_write",
          ("The company's board will look at it.",
           tip("CM_named_tt", "The tender can be answered from the company's decisions.")))
    event(25, "The file came back unsigned",
          "By the time our signature reached the board the tender had gone to another house, or lapsed, or the "
          "team we meant to send was no longer free. Nothing has been spent and nobody has left the compound.",
          "GFX_report_event_generic_read_write", ("Noted.",))
    write("events/CWIC_Mercenaries_orders.txt", join(
        "# Written by _tools/mercenaries/decisions.py: the events the decisions open (ids 20 and up).", *EVENTS))


def build(old_desk=True):
    categories()
    decisions(old_desk)
    events()
