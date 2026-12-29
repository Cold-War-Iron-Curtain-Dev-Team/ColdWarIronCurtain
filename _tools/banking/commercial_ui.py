"""Compile the commercial banking tabs into the existing 520 x 470 window."""


def section(source, key, lines, depth):
    margin = "\t" * depth
    start = margin + "# BEGIN CB " + key + "\n"
    end = margin + "# END CB " + key
    if source.count(start) != 1 or source.count(end) != 1:
        raise ValueError("Missing or duplicate screen section " + key)
    return (source.split(start)[0] + start +
            "".join(margin + line + "\n" for line in lines) + end + source.split(end)[1])


def outputs(mod, text, loc, selector):
    text.update(cb_browse="Compare commercial banks", cb_browse_desc="Open the lending desk to compare terms, negotiate funding and manage public ownership.",
                cb_talk="Credit reserved until day [?cb_expiry|0]. Check terms before signing.",
                cb_unfunded="Check funds, project date, bank solvency and emergency rules.",
                cb_ready="Offer available. Reserve credit to begin negotiations.",
                cb_unwilling="Bank declines. Revise terms or issue a majority order.",
                cb_blocked="No new loans during civil war, default or a systemic crisis.")
    loc.append("""defined_text = {
    name = GetCwicCbStatus
    text = { trigger = { OR = { has_civil_war = yes has_country_flag = CWIC_DEFAULTED cwic_bank_in_crisis = yes } } localization_key = cb_blocked }
    text = { trigger = { cb_fundable = no } localization_key = cb_unfunded }
    text = { trigger = { has_country_flag = cb_talks } localization_key = cb_talk }
    text = { trigger = { cb_willing = no } localization_key = cb_unwilling }
    text = { localization_key = cb_ready }
}""")
    widgets, triggers, effects, actions = [], [], [], []
    def visible(name, page, rule=""):
        clause = page if isinstance(page, str) else "check_variable = { cwic_bank_page = %d }" % page
        triggers.append(f"{name}_visible = {{ {clause} {rule} }}")

    def line(page, row, label, rule=""):
        key = "cb_line_%s_%s" % (page, row)
        text[key] = label
        visible(key, page, rule)
        widgets.extend(["instantTextboxType = {", f'\tname = "{key}"',
                        "\tposition = { x = 18 y = %d }" % (120+23*row),
                        '\tfont = "hoi_16mbs"', f'\ttext = "{key}"',
                        "\tmaxWidth = 485", "\tmaxHeight = 22", "\tformat = left", "}"])

    def button(page, pos, key, label, effect, tip, enabled=""):
        name = "cb_btn_" + key
        text[name] = label
        text[name + "_tt"] = tip
        visible(name, page)
        if enabled:
            triggers.append(f"{name}_click_enabled = {{ {enabled} }}")
        effects.append(f"{name}_click = {{ {name}_action = yes }}")
        actions.append(f"{name}_action = {{ {effect} }}")
        widgets.extend(["buttonType = {", f'\tname = "{name}"',
                        "\tposition = { x = %d y = %d }" % (13+(pos%5)*100, 80 if pos < 0 else 350+(pos//5)*38),
                        '\tquadTextureSprite = "GFX_button_94x31"', '\tbuttonFont = "hoi_16mbs"',
                        f'\tbuttonText = "{name}"', "\tclicksound = click_default", f'\tpdx_tooltip = "{name}_tt"', "}"])

    tabs = ["Offers", "Terms", "Shares", "Ledger", "Policy"]
    for i,title in enumerate(tabs):
        button("check_variable = { cwic_bank_page > 4 }", -5+i, "tab"+str(i), title,
               "set_variable = { cwic_bank_page = %d } cb_rollup = yes cb_preview = yes" % (i+5),
               ["Compare terms for a project.", "Edit a financing package.", "Invest or privatize.",
                "Inspect loans and collections.", "Set domestic lending and insurance targets."][i])
    bank = "§Y[GetCwicCbBank]§!   /   [GetCwicCbRole]     State [?cb_share^cb_pick|2]%"
    project = "§Y[GetCwicCbProject]§!     Order $[?cb_amount|2]M"
    terms = "Bank USD [?cb_draw|2]M    Treasury USD [?cb_public|2]M    APR [?cb_rate|2]%"
    status = "[GetCwicCbStatus]"
    line(5,0,bank)
    line(5,1,project)
    line(5,2,terms)
    line(5,3,"Repay [?cb_term|0] months      Project [?cb_q_duration|0] months")
    line(5,4,"Available USD [?cb_free|2]M     Shortfall USD [?cb_gap|2]M")
    line(5,5,"Bank minimum [?cb_floor|2]%    Specialist match [?cb_fit|0]")
    line(5,6,"Treasury balance $[?currentMoney|3]B")
    line(5,7,"Reserved USD [?cb_held^cb_pick|2]M    Credit needed USD [?cb_needed|2]M")
    line(5,8,status)
    text.update(cb_default_hint="Order requires over 50% ownership. Crunch halves benefits.",
                cb_failure_hint="§R[?cb_failures|0] insolvent bank(s). Open Policy and Rescue.§!",
                cb_loss_hint="Central bank losses pending. Open Policy and Rescue.",
                cb_claim_hint="Deposit claims pending. Open Policy and Rescue.",
                cb_transfer_hint="A territory transfer awaits your reply under Industry.",
                cb_work_hint="A loan is in default. Open Industry to review it.",
                cb_proposal_hint="A historical proposal is available under Policy and History.")
    loc.append("""defined_text = {
    name = GetCwicCbAlert
    text = { trigger = { check_variable = { cb_failures > 0 } } localization_key = cb_failure_hint }
    text = { trigger = { check_variable = { cb_incoming > 0 } } localization_key = cb_transfer_hint }
    text = { trigger = { check_variable = { cb_workouts > 0 } } localization_key = cb_work_hint }
    text = { trigger = { check_variable = { cb_retained < 0 } } localization_key = cb_loss_hint }
    text = { trigger = { check_variable = { cb_claims > 0 } } localization_key = cb_claim_hint }
    text = { trigger = { check_variable = { cb_change > 0 } } localization_key = cb_proposal_hint }
    text = { localization_key = cb_default_hint }
}""")
    line(5,9,"[GetCwicCbAlert]")
    button(5,0,"a","Project A","cb_offer_a = yes","[GetCWICBankLoanABrief]. Load the default terms.")
    button(5,1,"b","Project B","cb_offer_b = yes","[GetCWICBankLoanBBrief]. Load the default terms.")
    button(5,2,"next","Next bank","cb_next = yes","Compare another lender at the same requested terms. Releases the current reservation.")
    button(5,3,"hold","Reserve","cb_hold = yes","Reserve the proposed credit for 30 days. A reservation alone transfers no money.","cb_fundable = yes")
    button(5,4,"cancel","Cancel","cb_cancel = yes cb_rollup = yes cb_preview = yes","Release the current reservation.","has_country_flag = cb_talks")
    held = "cb_fundable = yes has_country_flag = cb_talks check_variable = { cb_expiry > global.num_days } check_variable = { cb_hold_rate = cb_rate }"
    button(5,5,"sign","Accept","cb_confirm = yes","Accept the bank offer after reserving the funds. Both contributions are checked again.",held+" cb_willing = yes")
    button(5,6,"order","Order","cb_order_loan = yes","Override refusal at majority-owned banks. A credit crunch increases missed payments.", held+" check_variable = { cb_share^cb_pick > 50 }")
    button(5,7,"review","Review","set_variable = { cb_review = 1 } cb_preview = yes","Ask the board to reconsider the loan. A board seat requires 25%.","NOT = { check_variable = { cb_share^cb_pick < 25 } }")
    for i,(field,op,label) in enumerate([("public","add_to","Top up"),("amount","subtract_from","Reduce")]):
        button(5,8+i,"gap"+str(i),label,"cb_cancel = yes %s_variable = { cb_%s = cb_gap } cb_rollup = yes cb_preview = yes" % (op,field),
               ["Increase the Treasury contribution by the shortfall.","Reduce the order by the shortfall."][i],"check_variable = { cb_gap > 0 } check_variable = { cb_free > 0 }")
    line(6,0,project)
    line(6,1,terms)
    line(6,2,"Term [?cb_term|0] months    Benefits [?cb_q_duration|0] months")
    line(6,3,"Grace [?cb_q_grace|0] months    [GetCwicCbGrace]")
    line(6,4,"Security $[?cb_q_security|2]M    Guarantee [?cb_q_cover|0]%")
    line(6,5,"Advance at default [?cb_q_early|0] (0 = pay after recovery)")
    line(6,6,"Deferred interest $[?cb_q_reserve|2]M   Step [?cb_step|0]")
    line(6,7,"§YEditing   [GetCwicCbField]§!")
    line(6,9,"Changing terms releases the previous reservation.")
    def cycle(page, pos, name, label, values, tip, extra=""):
        parts = []
        for i,v in enumerate(values):
            parts.append(("if" if not i else "else_if") + " = { limit = { check_variable = { cb_%s = %s } } set_variable = { cb_%s = %s } }" % (name,v,name,values[(i+1)%len(values)]))
        button(page,pos,name+str(page),label," ".join(parts)+extra,tip)
    def editor(page, name, fields, post):
        var = "cb_"+name.lower()
        keys = {}
        for i,(field,label,mi,ma,step) in enumerate(fields):
            keys[i] = var+"_"+str(i)
            text[keys[i]] = label
        loc.append(selector(name,var,keys.items(),keys[0]))
        if len(keys)>1:
            cycle(page,0,name.lower(),"Field",list(keys),"Choose the value to edit.")
        for col,op in enumerate(("subtract","add")):
            ops = []
            for i,(field,label,mi,ma,step) in enumerate(fields):
                ops.append(("if" if i==0 else "else_if")+" = { limit = { check_variable = { %s = %d } } %s = { cb_%s = %s } clamp_variable = { var = cb_%s min = %s max = %s } }" % (var,i,("add_to_variable" if col else "subtract_from_variable"),field,step,field,mi,ma))
            button(page,1+col,name+str(col),["Decrease","Increase"][col]," ".join(ops)+post,"Adjust the highlighted field.")
        cycle(page,3,"step","Step",[1,5,10,50,100,500,1000],"Change amount or duration in smaller or larger steps. Rates change by 0.1 and percentages by one point.")
    refresh = " cb_cancel = yes cb_rollup = yes cb_preview = yes"
    editor(6,"Field",[
        ("amount","Project cost ($M)",1,100000,"cb_step"),("public","Treasury ($M)",0,100000,"cb_step"),
        ("term","Loan months",1,600,"cb_step"),("q_duration","Project months",1,600,"cb_step"),
        ("apr","Proposed APR",0.1,25,0.1),("q_grace","Grace months",0,599,"cb_step"),
        ("q_security","Collateral ($M)",0,100000,"cb_step"),("q_cover","Guaranteed share",0,100,1)],refresh)
    cycle(6,4,"q_mode","Interest",[0,1,2],"Pay, defer or waive interest during grace.",refresh)
    cycle(6,5,"q_early","Timing",[0,1],"Settle after collections or advance the guarantee at default.",refresh)
    line(7,0,bank)
    line(7,1,"Equity USD [?cb_equity^cb_pick|2]M      Value USD [?cb_value^cb_pick|2]M")
    line(7,2,"Investment $[?cb_bid|2]M      Step [?cb_step|0]")
    line(7,3,"New capital [?cb_split|0]%     Balance to current owners")
    line(7,4,"After purchase [?cb_after_pct|2]%      Treasury $[?currentMoney|3]B")
    line(7,5,"Sell up to [?cb_bid|0] percentage points to private buyers")
    line(7,6,"25% board seat     50% joint control     >50% orders")
    line(7,7,"75% restructuring     100% public mandate")
    line(7,8,"§YEditing   [GetCwicCbStake]§!")
    line(7,9,"Preferred project ID [?cb_priority^cb_pick|0]    Current ID [?cb_case|0]")
    editor(7,"Stake",[("bid","Purchase $M / sale points",1,100000,"cb_step"),("split","New capital share",0,100,1)]," cb_preview = yes")
    button(7,4,"buy","Buy","cb_acquire = yes cb_preview = yes","Buy the stated amount in millions. Only new issuance adds capital.","cb_can_buy = yes")
    button(7,5,"sell","Sell","cb_sell = yes cb_preview = yes","Sell up to the displayed number of percentage points. The Treasury receives proceeds.","check_variable = { cb_closed^cb_pick = 0 } check_variable = { cb_share^cb_pick > 0 } check_variable = { cb_equity^cb_pick > 0 }")
    button(7,6,"next2","Next bank","cb_next = yes","Review the next lender.")
    button(7,7,"priority","Prioritize","set_variable = { cb_priority^cb_pick = cb_case } cb_preview = yes","Back the current project. Your influence increases with your share.","check_variable = { cb_share^cb_pick > 0 }")
    line(8,0,bank)
    line(8,1,"Deposits USD [?cb_deposits^cb_pick|2]M    Equity USD [?cb_equity^cb_pick|2]M")
    line(8,2,"Capacity USD [?cb_limit^cb_pick|2]M    Free USD [?cb_room^cb_pick|2]M")
    line(8,3,"Domestic USD [?cb_outstanding^cb_pick|2]M   Held USD [?cb_held^cb_pick|2]M")
    line(8,4,"Overdue USD [?cb_bad^cb_pick|2]M   Foreign USD [?cb_foreign^cb_pick|2]M")
    line(8,5,"§YNational totals§!    Contracts [?cb_l_id^num|0]    Arrears [?cb_a_due^num|0]")
    line(8,6,"Recovered USD [?cb_recovered|2]M      Written off USD [?cb_written|2]M")
    line(8,7,"Contract #[?cb_l_id^cb_cursor|0]     Months left [?cb_l_term^cb_cursor|0]","check_variable = { cb_l_id^num > 0 }")
    line(8,8,"Bank USD [?cb_l_principal^cb_cursor|2]M   Treasury USD [?cb_l_public^cb_cursor|2]M","check_variable = { cb_l_id^num > 0 }")
    line(8,9,"Arrears $[?cb_l_unpaid^cb_cursor|2]M    APR [?cb_l_rate^cb_cursor|2]%","check_variable = { cb_l_id^num > 0 }")
    button(8,0,"next3","Next bank","cb_next = yes","Cycle the bank summary.")
    button(8,1,"loan","Contract","add_to_variable = { cb_cursor = 1 } cb_check_cursor = yes","Cycle through all national contracts.","check_variable = { cb_l_id^num > 0 }")
    line(9,0,"§YDomestic credit targets§!    Active [?cb_target|0]%")
    line(9,1,"Prosperity [?cb_good|0]%     Normal [?cb_normal|0]%     Strain [?cb_strain|0]%")
    line(9,2,"Credit crunch [?cb_crunch|0]%     Systemic crisis [?cb_crisis|0]%")
    line(9,3,"Business minimum [?cb_business|0]% of protected credit")
    line(9,4,"Deposit insurance [?cb_insurance|0]%")
    line(9,5,"Treasury share of central bank profits [?cb_remit|0]%")
    line(9,7,"§YEditing   [GetCwicCbPolicy]§!     Step [?cb_step|0]")
    editor(9,"Policy",[(f,l,0,100,"cb_step") for f,l in zip("good normal strain crunch crisis business insurance remit".split(),
         ["Prosperity","Normal conditions","Strain","Credit crunch","Systemic crisis","Business minimum","Deposit insurance","Profit distribution"])]," cb_targets = yes cb_rollup = yes cb_preview = yes")
    def go(page,pos,name,label,target):
        button(page,pos,name,label,"set_variable = { cwic_bank_page = %d } cb_rollup = yes cb_preview = yes" % target + (" cb_check_history = yes" if target == 14 else ""),"Open "+label.lower()+".")
    go(9,4,"central","Purchases",10)
    go(9,5,"resolution","Rescue",11)
    go(9,6,"structure","Reforms",12)
    go(8,2,"portfolio","Purchases",10)
    go(8,3,"resolve","Rescue",11)
    line(9,6,"Deposit claims USD [?cb_claims|2]M    Central profits USD [?cb_retained|2]M")
    line(9,8,"Government room USD [?cb_publicroom^cb_pick|2]M    Foreign USD [?cb_exportroom^cb_pick|2]M")
    line(12,9,"Government debt at this bank $[?cb_govt^cb_pick|2]M")
    line(10,0,bank)
    line(10,1,"Foreign USD [?cb_foreign^cb_pick|2]M     Over limit USD [?cb_excess^cb_pick|2]M")
    line(10,2,"Loan #[?cb_ticket|0]   Borrower ID [?cb_client|0]    Discount [?cb_discount|0]%")
    line(10,3,"Face USD [?cb_sale|2]M      Purchase price USD [?cb_price|2]M")
    line(10,4,"Treasury USD [?cb_fiscal|2]M    New money USD [?cb_print|2]M    Consent [?cb_consent|0]")
    line(10,5,"Treasury cap $[?cb_budget|0]M      Step [?cb_step|0]")
    line(10,6,"Owed to Treasury USD [?cb_cash_due|2]M     Issued USD [?cb_money_out|2]M")
    line(10,7,"Retained $[?cb_retained|2]M      Profit payout [?cb_remit|0]%")
    line(10,8,"Repayment order    [GetCwicCbOrder]")
    line(10,9,"Above the limit, new foreign loans are suspended.")
    def options(name,var,labels):
        keys = {i:"cb_"+var+"_choice_"+str(i) for i in range(len(labels))}
        text.update({keys[i]:v for i,v in enumerate(labels)})
        loc.append(selector(name,"cb_"+var,keys.items(),keys[0]))
    options("Order","strategy",["Proportional","Treasury first","Withdraw money first"])
    editor(10,"BudgetField",[("budget","Treasury cap",0,100000,"cb_step")]," set_variable = { cb_consent = 0 } cb_preview = yes")
    button(10,4,"source","Next bank","cb_next = yes","Compare foreign portfolios.")
    button(10,5,"claim","Next loan","set_variable = { cb_consent = 0 } cb_cycle_claim = yes","Review the next foreign loan.")
    cycle(10,6,"consent","Consent",[0,1],"Allow issuance for this purchase. 1 means approved.")
    button(10,7,"purchase","Purchase","cb_purchase = yes","Acquire the displayed share. The selling bank bears the discount.","check_variable = { cb_sale > 0 } OR = { check_variable = { cb_print = 0 } check_variable = { cb_consent = 1 } }")
    cycle(10,8,"strategy","Repay",[0,1,2],"Change the treatment of future principal receipts.")
    go(10,9,"centralhelp","Rescue",11)
    options("Recipient","recipient",["Depositors","Selected bank","Central bank loss"])
    options("Funding","funding",["Treasury cash","Money creation","Borrowing"])
    line(11,0,bank)
    line(11,1,"Capital USD [?cb_equity^cb_pick|2]M      Deficit USD [?cb_short|2]M")
    line(11,2,"Deposits USD [?cb_deposits^cb_pick|2]M     Asset returns USD [?cb_assets|2]M")
    line(11,3,"Insurance [?cb_insurance|0]%    Closure adds $[?cb_protection|2]M in claims")
    line(11,4,"Claims USD [?cb_claims|2]M     Uninsured losses USD [?cb_uninsured|2]M")
    line(11,5,"Central profits USD [?cb_retained|2]M     Paid to depositors USD [?cb_compensated|2]M")
    line(11,6,"§Y[GetCwicCbRecipient]§!    via [GetCwicCbFunding]")
    line(11,7,"Up to USD [?cb_rescue_amount|0]M      Step [?cb_step|0]    Cash USD [?currentMoney|3]B")
    line(11,8,"Unpaid claims carry forward until funded.")
    line(11,9,"A bank must have positive equity before lending again.")
    editor(11,"AidField",[("rescue_amount","Amount",1,100000,"cb_step")]," cb_preview = yes")
    button(11,4,"aidbank","Next bank","cb_next = yes","Review the next bank.")
    cycle(11,5,"recipient","Recipient",[0,1,2],"Choose depositors, recapitalization or a central bank deficit.")
    cycle(11,6,"funding","Funding",[0,1,2],"Spend Treasury funds, issue money or borrow on the normal loan schedule.")
    button(11,7,"aid","Pay","cb_rescue = yes","Fund the selected recipient. Borrowing creates a debt. Issuance adds inflation pressure.")
    button(11,8,"protect","Extra aid","cb_emergency_cover = yes cb_preview = yes","Add the selected amount of uninsured losses to outstanding claims.","check_variable = { cb_uninsured > 0 }")
    button(11,9,"liquidate","Bankruptcy","cb_bankruptcy = yes","Close the insolvent bank permanently. Outstanding loans run off. File insured claims.","cb_distressed = yes")
    button(11,10,"national","Take over","if = { limit = { cb_distressed = yes } set_variable = { cb_share^cb_pick = 100 } cb_preview = yes }","Nationalize an insolvent bank at zero equity. Its losses remain.","cb_distressed = yes")
    go(11,11,"resmerge","Reforms",12)
    options("Charter","charter",["Industry","Infrastructure","Agriculture","Foreign trade"])
    line(12,0,bank)
    line(12,1,"Institution #[?cb_pick|0]      Merger partner #[?cb_target_bank|0]")
    line(12,2,"Equity USD [?cb_equity^cb_pick|2]M     Deposits USD [?cb_deposits^cb_pick|2]M")
    line(12,3,"Status [?cb_closed^cb_pick|0]     0 active   1 failed   2 merged")
    line(12,4,"New charter or department    [GetCwicCbCharter]")
    line(12,5,"Split half the capital and deposits into a new bank.")
    line(12,6,"Voluntary mergers need 75% of both institutions.")
    line(12,7,"An insolvent bank can merge into a solvent partner.")
    line(12,8,"A public mandate directs the bank to the selected project.")
    button(12,0,"reformbank","Next bank","cb_next = yes","Select a bank to reorganize.")
    button(12,1,"partner","Partner","add_to_variable = { cb_target_bank = 1 } if = { limit = { NOT = { check_variable = { cb_target_bank < cb_name^num } } } set_variable = { cb_target_bank = 0 } }","Choose a surviving bank by its permanent number.")
    button(12,2,"merge","Merge","set_temp_variable = { cb_historical = 0 } cb_merge = yes","Move claims and deposits to the selected partner. The source closes.","OR = { cb_distressed = yes cb_reorganize = yes }")
    cycle(12,3,"charter","Charter",[0,1,2,3],"Select the specialization of the new bank or state bank department.",refresh)
    button(12,4,"divide","Split","cb_divide_bank = yes","Create a new bank with half this bank's capital and deposit weight. Existing contracts stay with the parent.","cb_reorganize = yes check_variable = { cb_equity^cb_pick > 0 }")
    button(12,5,"mandate","Mandate","set_variable = { cb_priority^cb_pick = cb_case } set_variable = { cb_mandate^cb_pick = cb_case } cb_preview = yes","Grant preferential terms on this project while fully public.","check_variable = { cb_share^cb_pick = 100 } check_variable = { cb_closed^cb_pick = 0 }")
    go(6,6,"sites","Industry",13)
    go(8,4,"sites2","Industry",13)
    go(5,10,"sites3","Industry",13)
    options("Industry","facility",["Order only","Civilian factory","Agricultural complex","Arms factory"])
    line(13,0,"§Y[GetCwicCbIndustry]§!    Proposed state [?cb_site|0]")
    line(13,1,"Full plant cost $[?cb_base|2]M    Sector size [?cb_industry|0]")
    line(13,2,"Select a site before reserving the loan under Offers.")
    valid = "check_variable = { cb_cursor < cb_l_id^num }"
    line(13,3,"Contract #[?cb_l_id^cb_cursor|0]    State [?cb_l_site^cb_cursor|0]     Work [?cb_l_work^cb_cursor|0] / 12",valid)
    line(13,4,"Support [?cb_l_factories^cb_cursor|0]     Factories assigned nationally [?cb_factory_use|0]",valid)
    line(13,5,"Status [?cb_l_status^cb_cursor|0]    0 active   1 takeover   2 liquidated",valid)
    line(13,6,"Foreign owner ID [?cb_l_host^cb_cursor|0]     Collateral $[?cb_l_security^cb_cursor|2]M",valid)
    line(13,7,"Incoming transfer from ID [?cb_incoming|0]     State [?cb_in_site|0]")
    line(13,8,"Offered balance $[?cb_in_amount|2]M     Reply before day [?cb_until|0]","check_variable = { cb_incoming > 0 }")
    line(13,9,"Each assigned factory adds one work point per month.")
    cycle(13,0,"facility","Facility",[0,1,2,3],"Choose a building or a standard order. A full reference investment is required."," set_variable = { cb_site = 0 }"+refresh)
    button(13,1,"site","Next site","cb_pick_site = yes","Find the next controlled state with room for the selected building.","check_variable = { cb_facility > 0 }")
    button(13,2,"workloan","Contract","add_to_variable = { cb_cursor = 1 } cb_check_cursor = yes","Select a national contract.","check_variable = { cb_l_id^num > 0 }")
    button(13,3,"assign","Assign","cb_assign = yes","Commit a free civilian factory to this facility.","cb_unfinished = yes")
    button(13,4,"release","Release","if = { limit = { cb_unfinished = yes } set_variable = { cb_l_factories^cb_cursor = 0 } cb_rollup = yes }","Release all support. Existing progress is preserved.","cb_unfinished = yes")
    for j,(key,label,tip) in enumerate([("reschedule","Restructure","Extend the remaining loan by one year and resume work."),("dispose","Liquidate","Sell collateral at current value against arrears. Abandon any unfinished facility."),("resume","Finish","Resume work under bank management without extending the term.")]):
        button(13,5+j,key,label,"set_temp_variable = { cb_dispose = %d } cb_workout = yes" % j,tip,valid+" check_variable = { cb_l_status^cb_cursor = 1 }")
    button(13,8,"transfer","Transfer","cb_send_site = yes","Offer an unfinished project to the new state owner. A transfer requires sufficient foreign room.","cb_unfinished = yes")
    button(13,9,"agree","Accept","cb_accept_site = yes","Assume the site and remaining project liability. The original lender retains the claim.","check_variable = { cb_incoming > 0 } check_variable = { cb_until > global.num_days }")
    button(13,10,"refuse","Decline","set_variable = { cb_incoming = 0 }","Keep the original borrower liable.","check_variable = { cb_incoming > 0 }")
    line(6,8,"[GetCwicCbIndustry]   State [?cb_site|0]    Eligible [?cb_site_ok|0]")
    go(12,6,"historical","History",14)
    go(9,7,"histpolicy","History",14)
    button(14,0,"yeschange","Approve","cb_accept_history = yes","Accept the displayed proposal once, paying the Treasury cost shown.","check_variable = { cb_change > 0 }")
    button(14,1,"nochange","Decline","cb_decline_history = yes","Keep the current institutions. This proposal will not recur.","check_variable = { cb_change > 0 }")
    go(14,2,"histback","Reforms",12)
    line(14,0,"§Y[GetCwicCbHistory]§!")
    line(14,1,"Treasury cost USD [?cb_event_cost|2]M     Available USD [?currentMoney|3]B")
    line(14,2,"All existing contracts and payment dates carry forward.")
    line(14,3,"Approval may change the roster or public stake.")
    line(14,4,"Declining leaves the current banks in place.")
    line(14,6,"New institutions receive $10M of paid-in capital.")
    line(14,7,"Nationalizations compensate existing private owners.")
    line(14,8,"Mergers combine the two institutions and their claims.")
    line(9,9,"Proposal    [GetCwicCbHistory]")
    yield mod/"common/scripted_effects/CWIC_Commercial_Buttons.txt", "# Generated by commercial_ui.py\n"+"\n".join(actions)+"\n",False
    gui = mod/"interface/CWIC_Banking_Screen.gui"
    sgui = mod/"common/scripted_guis/CWIC_Banking_Screen.txt"
    yield gui,section(gui.read_text(encoding="utf8"),"widgets",widgets,2),False
    script = section(sgui.read_text(encoding="utf8"),"triggers",triggers,3)
    yield sgui,section(script,"effects",effects,3),False
