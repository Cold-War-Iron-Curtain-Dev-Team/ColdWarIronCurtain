"""Run python -B _tools/mercenaries/build.py [--check] from the checkout."""
import art
import tables
import desk
import roster
import trading
from common import *

def content():
    LOC.update({
        "CM_rule":"Private military affairs", "CM_full":"International market",
        "CM_full_desc":"Countries may sponsor companies, hire contractors and accept foreign work.",
        "CM_historical":"Historical companies only", "CM_historical_desc":"Historical firms and explicit alternate-history charters remain available. Generic firms are excluded.",
        "CM_disabled":"Disabled", "CM_disabled_desc":"Suppress the contract market and company management. Existing national formations remain in play.",
        "CM_affairs":"Private Military Affairs", "CM_affairs_desc":"Open the register to found a company or hire contractors. Offers reserve government funds for 30 days.",
        "CM_register":"Open the military contracting office", "CM_register_desc":"Browse funded contracts, manage a sponsored company or hire an independent firm.",
        "CM_kahle":"Authorize the Kahle Brigade", "CM_kahle_desc":"Establish a separate military organization under an international volunteer charter. The civilian solidarity program continues its work.",
        "CM_contacts":"Military contracting contacts", "CM_contacts_desc":"Procurement contacts reduce the next quoted fee by one million.",
        "CM_link":"Gain procurement contacts for 180 days. New contracts cost one million less.",
        "CM_bar":"Dismiss contracted formations, cancel outstanding tenders and close military recruitment.",
        "CM_volunteer":"Unlock a separate decision to form the Kahle Brigade.",
        "cm_repair_crews":"Contract repair crews", "cm_routes":"Escorted supply routes", "cm_advisers":"Foreign advisory staff",
        "cm_good_service":"Honored the military contract", "cm_leak_scandal":"Exposed confidential dealings",
    })
    write("common/decisions/categories/CWIC_Mercenaries.txt",block("CM_affairs",
          "icon = infiltration priority = 59 allowed = { always = yes }",
          "visible = { cwic_merc_enabled = yes is_ai = no NOT = { tag = UNS } }"))
    write("common/decisions/CWIC_Mercenaries.txt",block("CM_affairs",
        block("CM_register","icon = mercenaries cost = 0 fire_only_once = no",
            "visible = { is_ai = no cwic_merc_enabled = yes NOT = { check_variable = { cm_open_ui = 1 } } }",
            "complete_effect = { hidden_effect = { cwic_merc_open = yes } }","ai_will_do = { factor = 0 }"),
        block("CM_kahle","icon = mercenary cost = 0 fire_only_once = yes",
            "visible = { has_country_flag = cm_kahle_permitted cwic_merc_enabled = yes NOT = { has_country_flag = cm_company } }",
            "available = { cwic_merc_eligible = yes has_political_power > 24 OR = { AND = { cwic_economy_enabled = yes NOT = { check_variable = { currentMoney < 0.025 } } } AND = { cwic_economy_disabled = yes has_political_power > 49 } } }",
            "complete_effect = { cwic_merc_setup = yes set_variable = { cm_site = capital } set_country_flag = cm_kahle set_variable = { cm_name = 7 } set_variable = { cm_charter = 3 } cwic_merc_establish_company = yes }",
            "ai_will_do = { factor = 0 }")))
    out = ["add_namespace = cwic_merc"]
    def event(n,title,description,*choices):
        k=f"cwic_merc.{n}"
        opts=[]
        for j,(text,reward,*extra) in enumerate(choices):
            option=loc(k+"."+chr(97+j),text)
            opts.append(block("option","name = "+option,*extra,reward))
        out.append(block("country_event","id = "+k,"title = "+loc(k+".t",title),"desc = "+loc(k+".d",description),
                         "is_triggered_only = yes","trigger = { cwic_merc_enabled = yes }",*opts))
    event(1,"The final account",
          "The quartermaster has checked the manifests against the figures from the field. A copy will remain in the register for the next officer who takes this assignment.\\n\\n[CM_logjob]  /  [?cm_log_country^cm_log.GetName]\\n[CM_outcome]     Payment $[?cm_log_paid^cm_log|0]M\\nPersonnel  [CM_injury]     Equipment  [CM_damage]\\nBattalions lost  [?cm_log_loss^cm_log|0]",
          ("Read the register.",join(call("open"),put("cm_tab",10)),"ai_chance = { factor = 0 }"),("File the report.",""))
    event(2,"An empty payroll envelope",
          "The paymaster brought the envelopes back from the barracks unopened. The men know what an empty envelope weighs. A delegation will return on Friday to hear whether the government will stand behind the company.",
          ("Advance ten million.",join(tmp("cm_transfer",-10),call("national"),tmp("cm_delta",10),call("change_funds")),
           "trigger = { OR = { AND = { cwic_economy_enabled = yes check_variable = { currentMoney > 0.009 } } AND = { cwic_economy_disabled = yes has_political_power > 9 } } }"),
          ("Ask for more time.",add("cm_loyalty",-3)))
    event(3,"The officers’ petition",
          "The petition names the men who never came back and the families waiting for their allowances. Three officers have signed it in full view of the commandant. Their signatures also appear on incorporation papers filed across town. We have a short time to settle the matter.",
          ("Guarantee the allowances.",join("add_political_power = -30",tmp("cm_delta",25),call("change_loyalty")),"trigger = { has_political_power > 29 }"),
          ("Open an inquiry.",join("add_stability = -0.01",tmp("cm_delta",10),call("change_loyalty"))),
          ("Reject the petition.",""))
    event(4,"The compound has fallen",
          "The last message from headquarters listed the vehicles already on the road. Stores and half-built workshops remain behind. The director can move the office to the capital now or leave a skeleton staff nearby while the government chooses a new location.",
          ("Evacuate to the capital.",join(put("cm_site","capital"),call("move")),"trigger = { capital_scope = { is_owned_by = PREV is_controlled_by = PREV } }"),
          ("Recover the stores first.",join(put("cm_site","capital"),call("move"),"set_country_flag = { flag = cm_moving days = 60 }",add("cm_gear^2",1)),
           "trigger = { capital_scope = { is_owned_by = PREV is_controlled_by = PREV } check_variable = { cm_damage^2 > 0 } }","subtract_from_variable = { cm_damage^2 = 1 }"),
          ("Wait for liberation.",""))
    event(5,"Names struck from the rolls",
          "The morning muster left gaps in the ranks. The departing veterans took their service papers and the few stores they could carry. Personnel officers have begun circulating lists of men looking for new employers.",
          ("Open the recruiting office.","set_country_flag = cm_displaced_staff"))
    event(6,"A larger charter","The inspector has signed the new establishment tables. The company can now support a larger staff and more formations. Its next payroll will be calculated on the expanded establishment.",("Issue the orders.",""))
    event(7,"Thirty days of service remain","The client’s command post has requested written instructions for the last month of service. A renewal requires payment for a full additional tour. Without it the formation will return home.",
          ("Renew the engagement.",call("renew"),"trigger = { cwic_merc_can_afford_contract = yes check_variable = { cm_phase = 2 } check_variable = { cm_days < 31 } check_variable = { cm_signed_serial = cm_renewal_notice } }","ai_chance = { factor = 0 }"),("Prepare to withdraw.",""))
    event(8,"An extra name on the manifest","A mechanic who kept the evacuation vehicles running has asked to stay with the company. The workshop chief will vouch for the work. The security office still wants an interview.",
          ("Offer an interview.","set_country_flag = cm_rescue"),("Pay the fare home.","clr_country_flag = cm_rescue"))
    event(9,"A successful field trial","The prototype came back with its paint worn away and a notebook full of corrections. Engineering believes the design is ready. The company can retain it, offer a license to the government or sell the rights outright.",
          ("Convene the design board.",join(call("open"),put("cm_tab",5)),"ai_chance = { factor = 0 }"),("File the results.",""))
    event(10,"A contractor speaks to the press",
          "A correspondent has obtained the passenger list and traced the charter payments to a government office. The ambassador wants a statement before the morning edition goes to press.",
          ("Acknowledge the contract.",join("add_political_power = -10",put("cm_exposure",25))),("Decline to comment.","add_stability = -0.01"))
    narratives=[
        ["An estate manager has brought in a map of the roads that lorries no longer travel after dusk. A convoy escort would put the mills back in touch with the railway.",
         "Drivers are using three different routes through the plantations. The district officer wants a survey before he promises another convoy.",
         "With the outlying camps closing, families and mechanics are waiting beside the road. The last vehicles will need room for passengers."],
        ["The provincial treasury has received the first requests for foreign advisers. Each name on the list will have to be explained to the observers arriving at the airfield.",
         "The provincial command wants a reserve it can call on at short notice. The contractor wants a guarantee of payment before the next train departs.",
         "Accounts are coming due in the mining towns. A final contingent could cover the withdrawal, if we can pay the men through the end of the crisis."],
        ["Reports from the east arrive faster than the staff can correct its maps. Officers have recommended approaching 5 Commando for a temporary formation.",
         "The airfield has room for another evacuation flight. A hospital and a mission station have sent separate passenger lists.",
         "Vehicles left beside the road are being stripped for parts. The depots want a recovery party before the rains return."],
        ["The National Guard wants instructors who can remain through a complete intake. Vinnell is among the firms being considered. A written syllabus is part of the tender.",
         "The instructors have asked for a second intake and permanent classrooms. The ministry wants Saudi officers working beside them on every course.",
         "The last class will be led by local instructors. Foreign advisers will supervise examinations and hand the course records to the Guard."]]
    desk.selector("case_note",[(check(f"cm_case = {case}")+" "+check(f"cm_campaign_stage = {j}"),s)
                   for case,rows in enumerate(narratives,1) for j,s in enumerate(rows)],"The situation has changed. Review the current orders.")
    event(11,"A request for contractors","[CM_case_note]\\n\\n[CM_job]     $[?cm_quote|0]M     [?cm_term|0] days",
          ("Review bids.",join(call("open"),put("cm_tab",8)),"trigger = { check_variable = { cm_case > 0 } }"),
          ("Authorize an open tender.",call("offer_contract"),"trigger = { check_variable = { cm_case > 0 } cwic_merc_can_afford_contract = yes }"),
          ("Use our own services.",put("cm_case",0)))
    event(12,"Lessons from the contract","The last instructor has turned in the keys. The ministry can keep a small staff to preserve what the field team learned, or release the personnel to the veteran placement office.",
          ("Keep the training staff.","army_experience = 2 if = { limit = { check_variable = { cm_local_faculty > 1 } } add_dynamic_modifier = { modifier = cm_advisers days = 180 } }"),("Publish the vacancies.","set_country_flag = cm_displaced_staff"))
    event(13,"The road beyond the checkpoint",
          "A driver has brought a list of settlements the escorts passed without stopping. The district officer wants to send the same vehicles back with food and letters. The police would prefer to keep them at the roadblock, where the new patrol can watch the approaches.",
          ("Take the letters through.","add_stability = 0.005"),
          ("Keep the patrol.", "if = { limit = { MAL_emergency_contest_active = yes } set_temp_variable = { emergency_momentum_shift = -2 } MLA_shift_emergency_momentum = yes }"))
    event(14,"The provincial pay book",
          "The signatures in the pay book would settle an argument with our foreign officers. They would also give the observers a list of men to question at the airfield. The finance secretary has asked for instructions before the morning inspection.",
          ("Show the register.","add_political_power = -10 add_stability = 0.005"),
          ("Withhold the names.","add_to_variable = { badboy = 0.5 } cwic_merc_contacts = yes"))
    event(15,"Officers for the next column",
          "The operations room has two sets of orders. One sends the mobile column back to the field with the same foreign officers. The other breaks it up, taking the most experienced sergeants to a school where Congolese officers can learn to command the next column themselves.",
          ("Train local officers.","army_experience = 5"),
          ("Keep the veterans close.","set_country_flag = cm_displaced_staff cwic_merc_contacts = yes"))
    event(16,"The instructors’ last class",
          "The Guard has invited the ministry to an exercise run by its newest officers. Their notebooks contain translated lessons, complete with the local corrections the foreign instructors penciled in. The ministry must decide who will teach from them next term.",
          ("Prepare a local syllabus.", "army_experience = 3 add_to_variable = { cm_local_faculty = 1 }"),
          ("Renew technical assistance.","cwic_merc_contacts = yes add_dynamic_modifier = { modifier = cm_advisers days = 60 }"))
    write("events/CWIC_Mercenaries.txt",join(*out))

if __name__ == "__main__":
    tables.tables()
    tables.units()
    art.art()
    content()
    desk.head()
    roster.roster()
    trading.trading()
    lines = ["l_english:"]
    for key,value in LOC.items():
        assert '"' not in value and "\n" not in value, key
        lines.append(f' {key}:0 "{value}"')
    write("localisation/english/CWIC_Mercenaries_l_english.yml",join(*lines),True)
    if DIFF:
        raise SystemExit("Generated output differs\n"+"\n".join(DIFF))
    print("Verified" if "--check" in sys.argv else "Built",len(LOC),"strings,",len(desk.actions),"actions and",len(art.SPRITES),"sprites.")
