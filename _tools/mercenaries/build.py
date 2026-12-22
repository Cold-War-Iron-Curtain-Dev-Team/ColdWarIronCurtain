"""Run python -B _tools/mercenaries/build.py [--check] from the checkout."""
import art
import tables
import desk
import roster
import trading
import decisions
import register
from common import *

def content():
    LOC.update({
        "CM_rule":"Private Military Affairs", "CM_full":"Open International Market",
        "CM_full_desc":"Nations may charter state-backed private military companies, hire independent contractors, and bid on foreign defense tenders.",
        "CM_historical":"Historical Contractors Only", "CM_historical_desc":"Restricts the market to historical Cold War firms and explicit alternate-history charters such as the Kahle Brigade. Generic contractors are excluded.",
        "CM_disabled":"Disabled", "CM_disabled_desc":"Disables the private military market and company management. Pre-existing national formations remain active.",
        "CM_contacts":"Defense Procurement Contacts", "CM_contacts_desc":"Established broker relationships reduce the next quoted contract fee by $1M.",
        "CM_link":"Gain Defense Procurement Contacts for 180 days, reducing new contract quotes by $1M.",
        "CM_bar":"Dismiss contracted formations, cancel open tenders, and close private military recruitment.",
        "CM_volunteer":"Unlocks a dedicated decision to charter the Kahle Brigade.",
        "cm_repair_crews":"Contract Repair Crews", "cm_routes":"Escorted Supply Corridors", "cm_advisers":"Foreign Military Advisers",
        "cm_good_service":"Honored Defense Contract", "cm_leak_scandal":"Exposed Covert Contractor",
    })
    # The decision categories, the decisions and the events they open are written by decisions.py.
    out = ["add_namespace = cwic_merc"]
    def event(n,title,description,*choices):
        k=f"cwic_merc.{n}"
        opts=[]
        for j,(text,reward,*extra) in enumerate(choices):
            option=loc(k+"."+chr(97+j),text)
            opts.append(block("option","name = "+option,*extra,reward))
        out.append(block("country_event","id = "+k,"title = "+loc(k+".t",title),"desc = "+loc(k+".d",description),
                         "is_triggered_only = yes","trigger = { cwic_merc_enabled = yes }",*opts))
    event(1,"After-Action Dossier",
          "The operations desk and comptroller have reconciled the final field dispatches against the escrow ledger and equipment manifests. All disbursements, casualty tallies, and materiel assessments have been certified and entered into the permanent company archive.\\n\\nA duplicate dossier remains on file for the next operations officer assigned to this theater.\\n\\nOperation: §Y[CM_logjob]§!  |  Client: [?cm_log_country^cm_log.GetName]\\nOutcome: [CM_outcome]  |  Settlement: $[?cm_log_paid^cm_log|0]M\\nPersonnel: [CM_injury]  |  Equipment: [CM_damage]  |  Battalions Lost: [?cm_log_loss^cm_log|0]",
          ("Open the Company Register.",join(put("cm_reg_page",2),call("d_open_register")),"trigger = { cwic_merc_has_company = yes }","ai_chance = { factor = 0 }"),("Archive the dossier.",""))
    event(2,"Missed Payroll at the Compound",
          "The monthly operating wire failed to clear our correspondent bank this morning, leaving the paymaster to lock the cashbox and walk back from the barracks with unissued envelopes. By dusk, detachment commanders and workshop mechanics were crowding the mess hall, comparing unpaid vouchers and asking whether the ministry has cut the company loose.\\n\\nA delegation of senior cadre will report to headquarters on Friday morning for a straight answer. Without an immediate $10M sovereign cash injection to steady the operating account, morale will buckle fast - and career contractors who stop drawing pay rarely wait long for promises.",
          ("Authorize a $10M emergency credit.",join(tmp("cm_transfer",-10),call("national"),tmp("cm_delta",10),call("change_funds")),
           "trigger = { OR = { AND = { cwic_economy_enabled = yes check_variable = { currentMoney > 0.009 } } AND = { cwic_economy_disabled = yes has_political_power > 9 } } }"),
          ("Tell the paymaster to stall for time.",add("cm_loyalty",-3)))
    event(3,"The Officers' Grievance",
          "A typed memorandum reached the director's desk this morning, signed in full view of the duty roster by three senior detachment commanders. It lists every contractor killed or invalided out over the past year alongside the overdue death benefits and family stipends still stalled in ministry accounting.\\n\\nCounterintelligence appended a sharper cover note of its own: the same three officers quietly incorporated a shelf company through an offshore commercial registry last week and have been sounding out brokers abroad. If their grievances go unanswered, a walkout will carry veteran cadres and client contacts straight into the open market.\\n\\nThe government has a narrow window to guarantee the allowances in full, open a formal inquiry, or reject the memorandum outright.",
          ("Guarantee every allowance in full.",join("add_political_power = -30",tmp("cm_delta",25),call("change_loyalty")),"trigger = { has_political_power > 29 }"),
          ("Convene a ministry board of inquiry.",join("add_stability = -0.01",tmp("cm_delta",10),call("change_loyalty"))),
          ("Reject the memorandum.",""))
    event(4,"Headquarters Overrun",
          "Encrypted radio traffic from the company compound cut off shortly after dawn as hostile forces closed the approach roads. The final telex confirmed that the duty convoy got clear with cipher pads, personnel dossiers, and the light motor pool, leaving half-built workshops, fuel dumps, and heavy spares behind.\\n\\nWith the headquarters state compromised, active development programs and new overseas deployments are suspended. The director can re-establish the office in the capital immediately on emergency credit, delay relocation to salvage damaged weapons stores before abandoning the sector, or keep a skeletal liaison cell near the front until friendly forces retake the ground.",
          ("Relocate headquarters to the capital.",join(put("cm_site","capital"),call("move")),"trigger = { capital_scope = { is_owned_by = PREV is_controlled_by = PREV } }"),
          ("Salvage the heavy stores first.",join(put("cm_site","capital"),call("move"),"set_country_flag = { flag = cm_moving days = 60 }",add("cm_gear^2",1)),
           "trigger = { capital_scope = { is_owned_by = PREV is_controlled_by = PREV } check_variable = { cm_damage^2 > 0 } }","subtract_from_variable = { cm_damage^2 = 1 }"),
          ("Wait for the sector to be retaken.",""))
    event(5,"Breakaway Syndicate",
          "Morning muster at the compound revealed empty bunks across the veteran quarters and a forced padlock on the small-arms cage. Senior specialists cleared out overnight with their service jackets, foreign broker contacts, and whatever weapons crates fit in the back of a utility truck.\\n\\nBy noon, defense brokers abroad were already circulating the name of a newly registered independent contractor staffed by our former personnel. While the breakaway syndicate enters the international market as a direct competitor, news of the upheaval has also drawn displaced veterans looking for steadier contracts to the recruiting gate.",
          ("Open the recruiting desk to replacements.","set_country_flag = cm_displaced_staff"))
    event(6,"Expanded Corporate Charter",
          "The defense procurement board and treasury auditors have countersigned the company's revised table of organization. Completed foreign contracts, growing international standing, and an expanded command staff have qualified the enterprise for a higher corporate tier.\\n\\nThe amended charter raises personnel billets, expands active squad ceilings, and broadens operational authority across overseas theaters. Accounting notes that next month's payroll will scale immediately to reflect the enlarged establishment.",
          ("Issue the new establishment orders.",""))
    event(7,"Thirty-Day Contract Notice",
          "A priority cable arrived from the client's theater command requesting written instructions for the final thirty days of contracted field service. Our detachment remains in the line, but charter airlift for repatriation must be booked within the fortnight unless the engagement is extended.\\n\\nRenewing the contract settles the unpaid balance of the current tour and places a full additional term into escrow immediately. Without renewed funding, the contractor will stand down on schedule and pull its battalions off the front.",
          ("Fund a full renewal term.",call("renew"),"trigger = { cwic_merc_can_afford_contract = yes check_variable = { cm_phase = 2 } check_variable = { cm_days < 31 } check_variable = { cm_signed_serial = cm_renewal_notice } }","ai_chance = { factor = 0 }"),("Prepare demobilization orders.",""))
    event(8,"Volunteer from the Extraction Zone",
          "When the evacuation flight cleared the tarmac, the loadmaster found an extra name penciled onto the bottom of the passenger manifest: a seasoned diesel and airframe mechanic who spent forty-eight hours keeping our damaged extraction vehicles running under sporadic fire.\\n\\nThe motor-pool chief vouches unreservedly for his work under pressure and wants him added to the engineering roster immediately. The security office insists on a full background interview before issuing compound credentials, though the company can simply pay his passage home instead.",
          ("Clear him for a security interview.","set_country_flag = cm_rescue"),("Pay his passage home.","clr_country_flag = cm_rescue"))
    event(9,"Prototype Field Trial Validated",
          "The experimental hardware returned from active theater battered, carbon-scored, and accompanied by a thick notebook of field corrections from the detachment commander. After tearing the kit down in the workshop, the chief engineer has certified the design for full operational production.\\n\\nThe design board now faces a clear commercial and strategic choice: retain the hardware exclusively for our own deployments, license the technical package to the sponsor's national defense establishments for a one-time research boost, or sell the commercial rights outright on the arms market for $50M.",
          ("Convene the design board.",join(call("open"),put("cm_tab",5)),"ai_chance = { factor = 0 }"),("File the trial dossier for later.",""))
    event(10,"Press Expose on State-Backed Contractors",
          "An investigative wire-service correspondent has matched chartered cargo tail numbers from a recent overseas deployment to a chain of shell invoices routed through a government office. The draft story names key personnel, traces the front company's holding account directly to state funds, and cites an unnamed former contractor speaking off the record.\\n\\nOur ambassador has requested an official statement before the morning editions go to press, while opposition lawmakers and rival embassies prepare formal inquiries.\\n\\nAcknowledging the arrangement spends domestic political capital to cap further speculation; declining comment keeps the ministry's hands off the record at the cost of sustained public controversy.",
          ("Acknowledge the contract and contain the fallout.",join("add_political_power = -10",put("cm_exposure",25))),("Decline comment and deny involvement.","add_stability = -0.01"))
    narratives=[
        ["Planters and tin-mine managers from Perak have laid a marked road map across the operations table: communist guerrilla ambushes have shut every estate road after dusk. Without armored convoy escorts to reconnect the rubber mills and dredging sites to the main railhead, rural output and government authority will falter together.",
         "Supply drivers have begun improvising three separate back-country tracks through the plantations to dodge roadside mines. The district security committee refuses to clear another convoy until trained reconnaissance teams survey the jungle approaches and locate active insurgent staging camps.",
         "As outlying estate camps consolidate behind fortified New Village perimeters, managers, technicians, and local families remain cut off along the upper river roads. A fast extraction detachment with airlift or armored transport is needed to pull them out before the monsoon closes the tracks."],
        ["The provincial treasury in Elisabethville has received urgent requests from the Katangese Gendarmerie for veteran foreign military advisers to organize battalion staffs. Every European name added to the contract roster will draw sharp scrutiny from United Nations observers arriving at Luano Airfield.",
         "With pressure mounting around the mining railheads of Jadotville and Kolwezi, provincial command is demanding a professional rapid-reaction reserve on immediate standby. The brokers representing foreign cadres will not board the next charter flight until full payment is guaranteed in hard currency.",
         "Overdue accounts and foreign-exchange bills are coming due across the copper belt as diplomatic isolation deepens. A final short-term extraction and rear-guard contract could secure key personnel and treasury assets if the province can fund the men through the end of the crisis."],
        ["Situation cables from Stanleyville and the eastern provinces are arriving faster than headquarters can update the wall maps, with Simba rebel columns overrunning regular army garrisons along the river. Senior officers have urged the ministry to engage 5 Commando and raise a motorized foreign combat column before the east is lost.",
         "The forward airstrip remains open long enough for another emergency extraction flight, though rebel patrols are closing on the perimeter. A provincial hospital and two outlying mission stations have radioed separate passenger lists of doctors, nurses, and stranded civilians.",
         "Disabled armored cars, trucks, and heavy weapons abandoned along the eastern roads are already being stripped by local militias. Ordnance depots are requesting an armed recovery party to haul salvageable vehicles back to Leopoldville before seasonal rains turn the dirt highways impassable."],
        ["Riyadh's modernization drive for the Saudi Arabian National Guard requires seasoned foreign instructors capable of running a complete mechanized infantry syllabus from first intake to graduation. Vinnell Corporation is among the leading bidders under review, with strict contractual milestones covering classroom and field curricula.",
         "The initial training detachment has requested authorization for a second intake alongside permanent tactical classrooms and live-fire ranges. The Ministry of Defense insists that Saudi officers serve directly alongside foreign instructors on every course to ensure institutional handover.",
         "The final qualifying intake will be commanded and taught primarily by Saudi cadres trained under earlier phases. Foreign advisers will remain on contract only to supervise final field examinations and transfer the completed training manuals and course records to the National Guard."]]
    desk.selector("case_note",[(check(f"cm_case = {case}")+" "+check(f"cm_campaign_stage = {j}"),s)
                   for case,rows in enumerate(narratives,1) for j,s in enumerate(rows)],"The operational situation has shifted. Review current contract orders.")
    event(11,"Operational Contracting Request",
          "A priority procurement brief has reached the defense ministry from theater headquarters, requesting private contract support to cover an immediate operational shortfall.\\n\\n[CM_case_note]\\n\\n§Y[CM_job]§!  |  Quoted Fee: $[?cm_quote|0]M  |  Duration: [?cm_term|0] Days",
          ("Review contractor bids.",join(call("d_shortlist"),"country_event = { id = cwic_merc.20 }"),"trigger = { check_variable = { cm_case > 0 } check_variable = { cm_phase = 0 } }"),
          ("Post an open international tender.",call("offer_contract"),"trigger = { check_variable = { cm_case > 0 } cwic_merc_can_afford_contract = yes }"),
          ("Handle it with regular forces.",put("cm_case",0)))
    event(12,"Contract Completion: Institutional Handover",
          "The final foreign instructor has signed off the closing audit and turned in the range keys. Over three successive contract phases, external contractors filled critical gaps that regular establishments lacked the cadres or time to cover.\\n\\nThe ministry can now retain a permanent core of training staff to codify the doctrine and field lessons inside our own armed forces, or close out the bureau and release the returning personnel into the veteran hiring pool.",
          ("Retain a permanent training cadre.","army_experience = 2 if = { limit = { check_variable = { cm_local_faculty > 1 } } add_dynamic_modifier = { modifier = cm_advisers days = 180 } }"),("Release personnel to the veteran pool.","set_country_flag = cm_displaced_staff"))
    event(13,"Beyond the Jungle Checkpoint",
          "A convoy driver returning from the Perak estates has handed the district office a handwritten list of isolated rubber settlements that our armed escorts bypassed without stopping. Word has spread that guerrilla tax collectors are already moving back into the unpatrolled hamlets after dark.\\n\\nThe district officer wants to dispatch the same armored vehicles back up the track with rice, medical supplies, and mail to keep civilian morale intact. Police commanders argue the vehicles belong at the main Briggs Plan checkpoint, where a tightened cordon can choke off insurgent supply lines before dawn.",
          ("Run relief and mail to the outlying estates.","add_stability = 0.005"),
          ("Keep the armored patrol on the checkpoint.", "if = { limit = { MAL_emergency_contest_active = yes } set_temp_variable = { emergency_momentum_shift = -2 } MLA_shift_emergency_momentum = yes }"))
    event(14,"The Elisabethville Pay Ledger",
          "A leather-bound disbursement ledger from the provincial treasury sits open on the finance secretary's desk. Its signed pay vouchers would immediately settle a bitter dispute over back wages with our foreign officers - men whose cooperation keeps the provincial gendarmerie on the rails.\\n\\nThose same signatures, however, would hand United Nations observers waiting at Luano Airfield a complete nominal roll of every European mercenary on Katanga's payroll. The finance secretary needs firm instructions before the morning inspection team arrives.",
          ("Produce the ledger for inspection.","add_political_power = -10 add_stability = 0.005"),
          ("Withhold the roster and protect the cadres.","add_to_variable = { badboy = 0.5 } cwic_merc_contacts = yes"))
    event(15,"Commanders for the Next Column",
          "Two competing operational directives sit side by side in the Leopoldville war room. The first keeps our hardened foreign officers at the head of the mobile flying column, sending them straight back toward the eastern river crossings while momentum favors the government.\\n\\nThe second pulls the most experienced contract sergeants and junior officers off the line to staff an accelerated command school, giving Congolese officers the tactical training to lead the next column without relying indefinitely on foreign guns for hire.",
          ("Detail veterans to train Congolese officers.","army_experience = 5"),
          ("Keep the foreign cadres leading the column.","set_country_flag = cm_displaced_staff cwic_merc_contacts = yes"))
    event(16,"The Last Foreign Intake",
          "Senior officers of the Saudi Arabian National Guard have invited the Ministry of Defense to observe a live-fire combined-arms maneuver run entirely by its newest graduating officers. The platoon leaders' field notebooks are filled with Arabic-translated tactical drills, margins still covered in corrections penciled in by their American contract instructors.\\n\\nWith the initial training cycle complete, Riyadh must decide whether to hand full instructional authority over to a permanent Saudi faculty next term or extend foreign technical assistance to lock in the Guard's modernization.",
          ("Transition to a Saudi-led training syllabus.", "army_experience = 3 add_to_variable = { cm_local_faculty = 1 }"),
          ("Extend foreign technical assistance.","cwic_merc_contacts = yes add_dynamic_modifier = { modifier = cm_advisers days = 60 }"))
    write("events/CWIC_Mercenaries.txt",join(*out))

if __name__ == "__main__":
    tables.tables()
    tables.units()
    register.art()
    art.art()
    content()
    desk.head()
    roster.roster()
    trading.trading()
    # The decision layer and the register come after the old desk: they reuse its scripted texts.
    decisions.build()
    register.build()
    write("common/scripted_localisation/CWIC_Mercenaries.txt",join(*SELECTORS))
    lines = ["l_english:"]
    for key,value in LOC.items():
        assert '"' not in value and "\n" not in value, key
        # A single dollar sign opens a key reference in game text: the mod writes a literal one doubled.
        # The curly apostrophe is outside the game fonts' range.
        value = value.replace("$$", "$").replace("$", "$$").replace("\u2019", "'")
        lines.append(f' {key}:0 "{value}"')
    write("localisation/english/CWIC_Mercenaries_l_english.yml",join(*lines),True)
    if DIFF:
        raise SystemExit("Generated output differs\n"+"\n".join(DIFF))
    print("Verified" if "--check" in sys.argv else "Built",len(LOC),"strings,",len(desk.actions),"actions and",len(art.SPRITES),"sprites.")
