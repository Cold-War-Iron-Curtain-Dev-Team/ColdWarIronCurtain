"""The decision layer: two decision categories, their decisions and the events they open.

Play happens here. Every decision and every event option calls one effect of
common/scripted_effects/CWIC_Mercenaries_orders.txt (hand-kept), so the tests can run it.
The windows written by register.py only show.
"""
from catalogue import *
from common import *
import texts

EVENTS = ["add_namespace = cwic_merc"]

# Icon of the order decision for each kind of work, in the order of JOBS.
JOB_ICONS = ["hol_draw_up_staff_plans", "generic_construction", "generic_trucks", "generic_merge_plant_materiel",
             "generic_air", "infiltrate_state", "generic_army_support", "generic_police_action", "generic_welfare",
             "generic_military", "generic_tank", "generic_operation"]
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
        opts.append(block("option", "name = " + loc(f"{key}.o{j + 1}", texts.option(n, j + 1, text)), *body))
    EVENTS.append(join(texts.sources(n), block("country_event", "id = " + key, *texts.head(n, key, title, desc),
                       "picture = " + picture, "is_triggered_only = yes", extra, *opts)))


def pick(n, effect_name):
    return run(put("cm_pick", n), call(effect_name))


def categories():
    loc("CM_affairs", "Private Military Affairs")
    loc("CM_affairs_desc", "From quiet advisory missions to full combat battalions, defense services can be bought on the open market. "
        "Use this office to commission overseas contractors, hire independent firms directly, or charter a state-backed private military company. "
        "Posted tenders hold the full contract fee in escrow for 30 days.")
    loc("CM_company", "The Company")
    loc("CM_company_desc", "Oversight desk for our state-backed private military company: bid on foreign tenders, manage active deployments, "
        "and handle treasury transfers, pay disputes, and security reviews. Review personnel files and closed reports in the Company Register.")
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
    loc("CM_order_tt", "Drafts the contract brief and opens contractor selection. No funds are spent until an option is authorized.")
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
        out.append(decision(f"CM_order_{i}", "Contract: " + title,
                            f"{texts.JOB_NOTES[i - 1]}\\n\\nTerm: {length}. Fee: {price}. Risk: {threat} in 100.",
                            "icon = " + JOB_ICONS[i - 1], "fire_only_once = no", "visible = { " + seen + " }", ready,
                            cost(shown),
                            block("complete_effect", "custom_effect_tooltip = CM_order_tt", pick(i, "d_order"))))
    out.append(decision(
        "CM_invite", "Invite [From.GetNameDef]'s Company",
        "Our tender is currently posted on the international market. Issuing a direct invitation reserves the contract "
        "exclusively for the company sponsored by [From.GetNameDef] and notifies its government. If they decline or let "
        "the 30-day window expire, the tender lapses and escrow returns in full.",
        "icon = generic_political_discourse", "fire_only_once = no",
        "target_root_trigger = { is_ai = no " + check("cm_phase = 1") + " NOT = { has_variable = cm_invite } }",
        "target_array = global.cm_sponsors",
        "target_trigger = { FROM = { cwic_merc_has_company = yes NOT = { tag = ROOT } NOT = { has_war_with = ROOT } } }",
        "available = { FROM = { cwic_merc_based = yes } }",
        block("complete_effect", tip("CM_invite_tt", "Reserves the open tender exclusively for [From.GetNameDef]'s company."),
              run(call("d_invite")))))
    out.append(decision(
        "CM_withdraw", "Withdraw Open Tender",
        "No contractor has signed this tender yet. Pulling it off the market cancels the solicitation and releases the entire escrow back to the treasury.",
        "icon = generic_break_treaty", "fire_only_once = no",
        "visible = { " + check("cm_phase = 1") + " }",
        block("complete_effect", tip("CM_withdraw_tt", "Cancels the open tender and refunds §G$[?cm_escrow|0]M§! to the treasury."),
              run(call("d_cancel")))))
    out.append(decision(
        "CM_terminate", "Terminate Active Contract",
        "End the contract immediately. Installments already disbursed remain with the contractor, while any unearned balance "
        "still held in escrow returns to our treasury. Deployed combat formations stand down and exit the front at once.",
        "icon = generic_break_treaty", "fire_only_once = no",
        "visible = { " + check("cm_phase = 2") + " }",
        block("complete_effect", tip("CM_terminate_tt", "Terminates the active contract early. §G$[?cm_escrow|0]M§! in unearned escrow returns to the treasury."),
              run(call("d_cancel")))))
    loc("CM_renew_days_tt", "Contract formation is within its final 30 days of service.")
    out.append(decision(
        "CM_renew", "Renew Field Formation Contract",
        "Within the final thirty days of a combat tour, we can extend the engagement for another full term. Renewal "
        "disburses the remaining balance of the current contract and places a new full-term fee into escrow.",
        "icon = generic_military", "fire_only_once = no",
        "visible = { " + check("cm_phase = 2") + " cwic_merc_is_field = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_renew_days_tt " + check("cm_days < 31") + " } "
        "cwic_merc_can_afford_contract = yes cwic_merc_job_valid = yes }",
        block("complete_effect", tip("CM_renew_tt", "Extends service by [?cm_term|0] days for §R$[?cm_quote|0]M§!."),
              run(call("d_renew")))))
    out.append(decision(
        "CM_quiet_on", "Switch to Discreet Contracting",
        "Route future defense tenders through commercial cut-outs and offshore intermediaries instead of open ministry "
        "announcements. Discreet contracts carry a $3M broker surcharge, require contractors with at least 20 Standing, "
        "and add 6% exposure risk on completion.",
        "icon = generic_operation", "fire_only_once = no",
        "visible = { cwic_merc_eligible = yes NOT = { has_country_flag = cm_quiet } }",
        block("complete_effect", tip("CM_quiet_on_tt", "Future tenders will be posted as §YDiscreet§! (+$3M fee, requires 20 Standing, +6% exposure risk)."),
              "set_country_flag = cm_quiet")))
    out.append(decision(
        "CM_quiet_off", "Restore Public Contracting",
        "Dismiss the commercial intermediaries and post future defense tenders openly under official ministry auspices.",
        "icon = generic_political_discourse", "fire_only_once = no",
        "visible = { has_country_flag = cm_quiet }",
        block("complete_effect", tip("CM_quiet_off_tt", "Future tenders will be posted as §YPublic§! contracts."),
              "clr_country_flag = cm_quiet")))
    loc("CM_charter_pp_tt", "Chartering requires §Y25§! Political Power plus the $25M outlay (with the national economy disabled: §Y50§! Political Power total).")
    out.append(decision(
        "CM_charter", *texts.DECISIONS["CM_charter"],
        "icon = generic_prepare_civil_war", "fire_only_once = no",
        "visible = { cwic_merc_full = yes cwic_merc_eligible = yes NOT = { has_country_flag = cm_company } "
        "NOT = { has_country_flag = cm_dormant } }",
        "available = { custom_trigger_tooltip = { tooltip = CM_charter_pp_tt cwic_merc_d_can_charter = yes } }",
        cost(25),
        block("complete_effect", tip("CM_charter_tt", "Opens the Articles of Incorporation to select a corporate charter. Political Power and funds are spent upon signing."), run(call("d_charter")))))
    out.append(decision(
        "CM_revive", "Reactivate Suspended Company",
        "Our state-backed contractor was placed on inactive status when conditions prevented active operations. Its "
        "corporate charter, surviving equipment stores, and remaining personnel dossiers are ready to return to active duty.",
        "icon = generic_prepare_civil_war", "fire_only_once = no",
        "visible = { has_country_flag = cm_dormant cwic_merc_enabled = yes }",
        "available = { cwic_merc_eligible = yes }",
        block("complete_effect", tip("CM_revive_tt", "Restores the company to active operational status."), run(call("d_revive")))))
    return out


def company():
    out = []
    out.append(decision(
        "CM_answer", *texts.DECISIONS["CM_answer"],
        "icon = generic_army_support", "fire_only_once = no",
        "target_root_trigger = { is_ai = no cwic_merc_has_company = yes }",
        "target_array = global.cm_board",
        "target_trigger = { FROM = { " + check("cm_phase = 1") + " NOT = { has_war_with = ROOT } "
        "OR = { NOT = { has_variable = cm_invite } " + check("cm_invite = ROOT.id") + " } } }",
        "available = { cwic_merc_based = yes custom_trigger_tooltip = { tooltip = " +
        loc("CM_answer_slot_tt", "At least one deployment slot is free ([?cm_clients^num|0] of [?cm_slots|0] in use).") + " " +
        check("cm_clients^num < cm_slots") + " } custom_trigger_tooltip = { tooltip = " +
        loc("CM_answer_loyal_tt", "Company Loyalty is at least 20.") + " " + check("cm_loyalty > 19") + " } }",
        block("complete_effect", tip("CM_answer_tt", "Operations staff prepares a deployment proposal for review."), run(call("d_answer")))))
    out.append(decision(
        "CM_recall", "Recall Detachment from [From.GetNameDef]",
        "Order our deployed squad back to headquarters immediately. The client keeps all unearned escrow, and the "
        "aborted contract is logged in the after-action archive as a sponsor withdrawal.",
        "icon = generic_break_treaty", "fire_only_once = no",
        "target_root_trigger = { is_ai = no cwic_merc_has_company = yes " + check("cm_clients^num > 0") + " }",
        "target_array = cm_clients",
        "target_trigger = { FROM = { " + check("cm_phase = 2") + " has_variable = cm_provider " +
        check("cm_provider = ROOT.id") + " } }",
        block("complete_effect", tip("CM_recall_tt", "Ends service with [From.GetNameDef] immediately, forfeiting §R$[?From.cm_escrow|0]M§! in unearned escrow."), run(call("d_recall")))))
    out.append(decision(
        "CM_subsidy", *texts.DECISIONS["CM_subsidy"],
        "icon = generic_fundraising", "fire_only_once = no", "visible = { cwic_merc_has_company = yes }", cost(10),
        block("complete_effect", tip("CM_subsidy_tt", "Transfers §G$10M§! into the company's operating account."), run(call("d_subsidy")))))
    loc("CM_funds10_tt", "Company holds at least $10M in operating funds.")
    loc("CM_funds3_tt", "Company holds at least $3M in operating funds.")
    out.append(decision(
        "CM_dividend", "Extract Corporate Dividend",
        "Remit $5M of accumulated contract profits from the company's accounts back to the national treasury. Senior "
        "cadres resent watching hard-earned field revenue siphoned off by the ministry.",
        "icon = generic_industry", "fire_only_once = no", "days_re_enable = 30",
        "visible = { cwic_merc_has_company = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_funds10_tt NOT = { " + check("cm_funds < 10") + " } } }",
        block("complete_effect", tip("CM_dividend_tt", "Transfers §G$5M§! to the national treasury. Loyalty §R-6§!."),
              run(call("d_dividend")))))
    out.append(decision(
        "CM_settlement", "Settle Pay & Benefit Claims",
        "Disburse $3M directly from company reserves to clear overdue field bonuses, family allowances, and outstanding "
        "personnel claims across the roster.",
        "icon = eng_trade_unions_support", "fire_only_once = no", "days_re_enable = 30",
        "visible = { cwic_merc_has_company = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_funds3_tt NOT = { " + check("cm_funds < 3") + " } } }",
        block("complete_effect", tip("CM_settlement_tt", "Spends §R$3M§! from company funds. Loyalty §G+10§!, Morale §G+5§!."),
              run(call("d_settlement")))))
    loc("CM_exposure10_tt", "Company Exposure is at least 10.")
    out.append(decision(
        "CM_security", *texts.DECISIONS["CM_security"],
        "icon = oppression", "fire_only_once = no", "days_re_enable = 30", "cost = 15",
        "visible = { cwic_merc_has_company = yes }",
        "available = { custom_trigger_tooltip = { tooltip = CM_exposure10_tt " + check("cm_exposure > 9") + " } }",
        block("complete_effect", tip("CM_security_tt", "Company Exposure §G-10§!."), run(call("d_security")))))
    out.append(decision(
        "CM_open_register", "Open Company Register",
        "Review the company's active personnel roster, individual specialist ratings, and archived after-action reports.",
        "icon = generic_research", "fire_only_once = no",
        "visible = { cwic_merc_has_company = yes " + check("cm_reg_open = 0") + " }",
        block("complete_effect", run(call("d_open_register")))))
    return out


def decisions(old_desk=True):
    out = employer()
    kept = []
    if old_desk:
        # Codex's desk stays reachable until buildings, recruitment, stores and programmes are decisions too.
        loc("CM_register", "Open Operations Desk")
        loc("CM_register_desc", "Access the full headquarters operations desk to oversee compound construction, "
            "specialist recruitment, squad training, ordnance procurement, and R&D field trials.")
        kept.append(block("CM_register", "icon = generic_research cost = 0 fire_only_once = no",
                          "visible = { is_ai = no cwic_merc_has_company = yes NOT = { check_variable = { cm_open_ui = 1 } } }",
                          "complete_effect = { hidden_effect = { cwic_merc_open = yes } }", "ai_will_do = { factor = 0 }"))
    loc("CM_kahle", "Authorize the Kahle Brigade")
    loc("CM_kahle_desc", "Charter an independent military expeditionary formation under an international volunteer "
        "mandate. East Germany's civilian solidarity program continues operating alongside it.")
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
    data = ("§Y[CM_job]§! ([CM_privacy])\\n[CM_scope]\\nFee: $[?cm_quote|0]M  |  Duration: [?cm_term|0] Days  |  "
            "Risk: [?cm_threat|0]%")
    selector("order_grade", [("cwic_merc_is_field = yes", " Grade of formation: [CM_package].")], "")
    afford = "cwic_merc_can_afford_contract = yes cwic_merc_job_valid = yes"
    firms = []
    for k in (1, 2, 3):
        name = choices(f"short{k}", f"cm_short{k}", FIRMS, f"Veterans of [?global.cm_founder^cm_short{k}.GetName]")
        # The event frame holds five options (seen in the game run of 2026-12-21): the third firm is offered
        # only when the country's own company is not.
        third = " NOT = { cwic_merc_d_own_ready = yes }" if k == 3 else ""
        firms.append(("",
                      "trigger = { " + check(f"cm_short{k} > 0") + " " + afford + third + " }",
                      tip(f"CM_engage_tt_{k}", "Places the full fee in escrow and disburses 25% immediately. The contractor mobilizes today."), pick(k, "d_engage")))
    event(20, "", "",
          "GFX_report_event_generic_read_write",
          ("", "trigger = { " + afford + " }",
           tip("CM_tender_tt", "Places the full fee in escrow for 30 days. Unfilled tenders refund in full."),
           run(call("d_tender"))),
          *firms,
          ("", "trigger = { cwic_merc_has_company = yes cwic_merc_d_own_ready = yes " + afford + " }",
           tip("CM_own_tt", "Reserves the contract for our own company and opens the staff deployment proposal."),
           run(call("d_own"))),
          ("", run(call("d_drop"))))
    sizes = ["Militia Package (3 Battalions)", "Light Infantry Package (4 Battalions)",
             "Mobile Infantry Package (5 Motorized Battalions)", "Professional Package (6 Veteran Battalions)"]
    event(21, "Contract Combat Formation",
          "The general staff is requesting combat-ready manpower that does not have to be drafted, trained, and equipped "
          "from scratch. A contracted expeditionary formation fights under our theater command for its agreed term before "
          "standing down - or immediately if escrow lapses or the capital falls.\\n\\nPayment is structured in four "
          "installments with 25% due at mobilization. Heavier grades deliver stronger combat power at a higher escrow "
          "commitment, and no broker will dispatch troops to an army already exceeding its national division ceiling.\\n\\n"
          "§Y[CM_job]§!  |  Duration: [?cm_term|0] Days  |  Risk: [?cm_threat|0]%",
          "GFX_report_event_military_planning",
          *[(sizes[g - 1] + f" - $[?cm_fg{g}|0]M",
             "trigger = { " + tmp("cmt_bill", f"cm_fg{g}") + " " + call("d_can_pay") + " }",
             pick(g, "d_grade")) for g in (1, 2, 3, 4)],
          ("Cancel the request.", run(call("d_drop"))))
    terms = [("State Defense Corporation", "Ministry-appointed directors keep tight oversight over morale and Loyalty, "
              "but state ties are hard to conceal: §R+10%§! exposure risk on every contract."),
             ("Private Military Company", "A commercial defense firm answering to a single quiet shareholder. Cuts "
              "deployment overhead by §G$1M§! per mission, though missed payroll hits Loyalty hard."),
             ("International Volunteer Corps", "Ideologically motivated cadres recruited cheaply. May only accept "
              "contracts from aligned governments, allies, or our own ministry."),
             ("Veterans' Association", "Demobilized career soldiers running their own syndicate. Starts with stronger "
              "veteran experience and lowers recruitment and payroll costs."),
             ("Intelligence Front", "Incorporated overseas as a commercial trading and aviation shell. Cuts operational "
              "exposure risk by §G-10%§! on every contract.")]
    loc("CM_found_cost_tt", "Costs §R$25M§! and §R25§! Political Power. Opens with $20M operating capital, 6 specialists, and 2 squads in [?cm_site.GetName].")
    event(22, "", "",
          "GFX_report_event_generic_sign_treaty1",
          *[("", "trigger = { cwic_merc_can_found = yes }", "custom_effect_tooltip = CM_found_cost_tt",
             tip(f"CM_found_tt_{i}", text), pick(i, "d_found")) for i, (name, text) in seq(terms)],
          # Five forms fill the frame. This one is there only so the event can never be without an option.
          ("", "trigger = { NOT = { cwic_merc_can_found = yes } }"))
    for k in (1, 3):
        choices(f"pk{k}_call", f"cm_pk{k}_s", CALLSIGNS, start=0)
        choices(f"pk{k}_role", f"cm_srole^cm_pk{k}_s", SQUADS)
    ok3 = check("cm_pk3_ok = 1")
    selector("pk3_line", [(call("fam_" + family) + " " + ok3, texts.PK3[family]) for family in ("us", "uk")] +
             [(ok3, texts.PK3["gen"])], "")
    selector("pk_note", [("OR = { " + check("cm_pk1_ok = 1") + " " + check("cm_pk2_ok = 1") + " " + ok3 + " }", "")],
             texts.PK_NOTE)
    event(23, "", "",
          "GFX_report_event_military_planning",
          ("", "trigger = { " + check("cm_pk1_ok = 1") + " }", pick(1, "d_send")),
          ("", "trigger = { " + check("cm_pk2_ok = 1") + " }", pick(2, "d_send")),
          ("", "trigger = { " + ok3 + " }", pick(3, "d_send")),
          ("", run(call("d_decline"))))
    event(24, "Direct Contract Invitation",
          "A diplomatic cable from the [From.GetAdjective] defense ministry confirms they have posted a tender on the "
          "international board and reserved bidding rights exclusively for our company.\\n\\nNo rival contractor may sign "
          "while the invitation holds. The reservation runs for thirty days from posting, and our board remains free to "
          "accept or let the window lapse.\\n\\n"
          "§Y[From.CM_job]§!  |  Fee: $[?From.cm_quote|0]M  |  Duration: [?From.cm_term|0] Days",
          "GFX_report_event_generic_read_write",
          ("Forward the cable to the company board.",
           tip("CM_named_tt", "The reserved tender can be reviewed and answered under The Company decisions.")))
    event(25, "Contract Filing Unsuccessful",
          "Our signed contract dossier came back unexecuted from the international board. Either a competing firm closed "
          "the tender first, the thirty-day solicitation window expired, or part of our designated detachment ceased to be "
          "available before mobilization cleared.\\n\\nNo operating funds were deducted and no personnel departed the compound.",
          "GFX_report_event_generic_read_write", ("Understood.",))
    write("events/CWIC_Mercenaries_orders.txt", join(
        "# Written by _tools/mercenaries/decisions.py: the events the decisions open (ids 20 and up).", *EVENTS))


def build(old_desk=True):
    categories()
    decisions(old_desk)
    events()
