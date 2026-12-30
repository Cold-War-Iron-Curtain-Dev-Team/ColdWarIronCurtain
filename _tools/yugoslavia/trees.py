"""Distinct regional priorities with mutually exclusive constitutional choices."""

from branches import extra
from engine import add, aft, block, cat, flag, has, loc, mark, no, setg, write

# Each pair gives the policy and what changes. Branches are exclusive within a row.
paths = {
    "YUG": [
        (
            "The rotating Presidency",
            "Hand the chair to the next republic or province on time each May.",
        ),
        (
            "Refinance the foreign debt",
            "Give creditors a repayment schedule and rebuild trust in the federal budget.",
        ),
        ("Protect regional transfers", "Keep the development fund open for the poorer republics."),
        ("Cut the import bill", "Ration foreign exchange to guarantee the next debt instalment."),
        (
            "The collective command",
            "Consult the six republican defence staffs on the army’s responsibilities.",
        ),
        ("A charter for the union", "Publish rules for a common market and a shared military command."),
        ("Belgrade and the Adriatic", "Settle access to the naval bases before the next budget."),
        ("Civilian authority over the army", "Make the defence ministry answer to elected representatives."),
    ],
    "SLV": [
        ("The Ljubljana assembly", "Reconvene delegates from the communes and the export industries."),
        ("The DEMOS coalition", "Negotiate the timetable for constitutional change."),
        ("A common customs area", "Keep access to the Yugoslav market through a negotiated agreement."),
        ("The sovereignty referendum", "Prepare a mandate for the republic to control its own frontier."),
        (
            "Territorial Defence depots",
            "Secure local inventories before the federal command requests their transfer.",
        ),
        ("The Brioni talks", "Arrange the withdrawal of garrisons and reopen border crossings."),
        ("The port of Koper", "Restore cargo routes between the Adriatic and Central Europe."),
        ("Markets beyond the Alps", "Diversify trade while protecting jobs in the industrial towns."),
    ],
    "CRO": [
        ("A new Sabor", "Bring opposition deputies and local councils into the assembly."),
        ("The constitutional commission", "Resolve the status of municipalities outside Zagreb."),
        ("Guarantees for Knin", "Offer minority representation and local control of policing."),
        ("Authority from Zagreb", "Concentrate police and administrative powers in the capital."),
        ("The National Guard", "Organize defence around the republic’s depots and transport links."),
        ("Reopen the Dalmatian roads", "Restore access to coastal towns when checkpoints are lifted."),
        ("The Erdut commitments", "Prepare mixed police patrols and the return of municipal records."),
        ("Rebuild Vukovar", "Restore housing and public services for returning residents."),
    ],
    "BOS": [
        ("The republican assembly", "Establish the rules for a multiparty election."),
        ("Municipal lists", "Build local support in towns where no party can govern alone."),
        ("A joint Presidency", "Seek cross-party guarantees for the constitution."),
        ("An autonomous caucus", "Let the SDS bargain independently of its coalition partners."),
        (
            "The Territorial Defence register",
            "Count weapons and reserve formations under republican authority.",
        ),
        (
            "Negotiations in Sarajevo",
            "Keep the three parties talking through each constitutional dispute.",
        ),
        ("The common institutions", "Arrange a shared civil service and one voice abroad."),
        ("Reopen the municipal registers", "Restore the documentation families need to return home."),
    ],
    "SER": [
        ("The Serbian Presidency", "Establish an executive accountable to the Serbian assembly."),
        ("The two provinces", "Negotiate the role of the provincial administrations."),
        ("Protected autonomy", "Give Kosovo and Vojvodina a voice in domestic policy."),
        ("Central direction", "Put the provincial police and security services under Belgrade."),
        ("Federal procurement", "Audit the industrial contracts that support the JNA."),
        ("The border on the Drina", "Review the terms of assistance to governments across the river."),
        ("An opposition coalition", "Permit independent election observers and a common opposition list."),
        ("Reopen regional trade", "Restore commercial ties across the former internal borders."),
    ],
    "MNT": [
        ("The assembly in Titograd", "Secure a mandate for negotiations with Belgrade."),
        ("The Bar railway", "Agree on access for goods arriving at the port."),
        ("A republican veto", "Require the assembly to approve new federal obligations."),
        ("A close union", "Guarantee a steady contribution to federal institutions."),
        ("The Bay of Kotor", "Provide dockyard services for the ships still in federal hands."),
        ("A coastal development plan", "Protect local employment from the loss of maritime traffic."),
        ("A distinct negotiating mandate", "Allow the elected government to question the terms of union."),
        ("The status referendum", "Prepare the electoral commission and a register of voters."),
    ],
    "MAC": [
        ("An assembly in Skopje", "Give new parties representation in the republican legislature."),
        ("The coalition arithmetic", "Bring ethnic Albanian representatives into cabinet talks."),
        ("Municipal language rights", "Adopt local language guarantees before a crisis begins."),
        ("A centralized administration", "Keep public appointments under national ministries."),
        ("Garrison negotiations", "Arrange the departure or continued presence of federal troops."),
        ("The southern frontier", "Preserve trading access while the recognition dispute continues."),
        ("Representation in public service", "Expand recruitment in the northwest."),
        ("Police reform", "Put local oversight into practice in mixed municipalities."),
    ],
    "SRP": [
        ("The Assembly at Pale", "Settle what the president may decide without the deputies."),
        ("Relations with Belgrade", "Seek financial commitments without surrendering political authority."),
        ("Civilian review", "Require commanders to answer to the Assembly and permit relief convoys."),
        ("The military staff", "Give the military staff a larger role in negotiations."),
        ("Ceasefire observers", "Register the front line and give monitors access to it."),
        ("The negotiating delegation", "Bring a territorial proposal back to the deputies for ratification."),
        ("An entity election", "Separate the party leadership from the office of president."),
        (
            "Reconstruction in Banja Luka",
            "Reopen public offices and support the return of displaced families.",
        ),
    ],
    "RSK": [
        ("The councils of Knin", "Convene delegates from the local municipalities."),
        ("Roads through Lika", "Arrange access to markets across the front."),
        ("Municipal autonomy", "Negotiate language and policing guarantees with Zagreb."),
        ("A separate administration", "Seek backing from Belgrade for a separate negotiating mandate."),
        ("The ceasefire line", "Set up a liaison office for military observers."),
        ("A plan for reintegration", "Guarantee the rights of residents before demobilization."),
        ("Property claims", "Record the claims of those driven from their homes."),
        ("The civilian handover", "Prepare the last municipal budget before a settlement."),
    ],
    "HRB": [
        ("The Mostar councils", "Establish a common administration for the municipalities."),
        ("A delegation to Zagreb", "Ask Zagreb for supplies and assistance."),
        ("An agreement with Sarajevo", "Maintain a joint chain of command."),
        ("Independent command", "Organize defence through the local military council."),
        ("The Neretva crossings", "Keep access open for medical services and food deliveries."),
        ("Washington delegates", "Agree what to ask for before the Federation talks."),
        ("Cantonal authority", "Secure powers for the cantons under a new constitution."),
        ("A shared Mostar", "Restore public services across the divided city."),
    ],
    "WBH": [
        ("The frontier administration", "Organize a civil service in Velika Kladuša."),
        ("The Agrokomerc network", "Reopen the food processing and distribution network."),
        ("Trade with Bihać", "Reach an agreement on local elections and cross-border commerce."),
        ("Seek outside protection", "Negotiate access to supplies through neighbouring authorities."),
        ("The border roads", "Protect delivery routes for the enclave."),
        ("A local ceasefire", "Arrange a monitored withdrawal from contested positions."),
        ("The return of workers", "Restore livelihoods for families who have lost their homes."),
        ("A municipal settlement", "Transfer authority to elected councils."),
    ],
    "FBH": [
        ("The federal assembly", "Settle which powers belong to the Federation and which to the cantons."),
        ("The cantonal map", "Give municipalities a say in where the cantonal borders run."),
        ("Cantonal discretion", "Let local councils administer schools and hospitals."),
        ("Common standards", "Establish a Federation budget for services across cantons."),
        ("Joint defence planning", "Integrate the former commands under civilian supervision."),
        ("Two members in Sarajevo", "Prepare the Bosniak and Croat elections to the common Presidency."),
        ("Housing claims", "Reopen the process of returning occupied homes."),
        ("The Federation budget", "Settle outstanding obligations with Sarajevo."),
    ],
    "KOS": [
        ("The interim council", "Create an administration with civilian oversight."),
        ("Bilingual records", "Reconstruct the municipal registers in both languages."),
        ("Minority guarantees", "Reserve seats and protect the rights of returning families."),
        ("A stronger executive", "Concentrate authority in the provisional government."),
        ("Civil protection", "Establish emergency services under international supervision."),
        ("The assembly elections", "Set out the rules for a representative assembly."),
        ("The status delegation", "Send negotiators to the talks on final status."),
        ("External representation", "Open a permanent channel for diplomatic contacts."),
    ],
}
effects = {
    "CRO": setg("knin_pact"),
    "SER": setg("kos_agreement"),
    "MAC": setg("early_ohrid"),
    "WBH": mark("local_pact"),
    "BOS": add("yu_coalition", 12),
    "SRP": setg("peace_talks"),
    "MNT": mark("audit"),
    "SLV": mark("negotiated"),
    "YUG": setg("investment"),
    "HRB": setg("alliance"),
    "RSK": mark("talks"),
    "FBH": add("global.yu_relief", 2),
    "KOS": add("yu_trust", 8),
}
for t, rows in paths.items():
    initial = [
        f"id = yu_{t}_tree",
        "country = { factor = 0 modifier = { add = 100 tag = " + t + " has_country_flag = yu_participant } }",
        "default = no",
    ]
    prefix = "yu_" + t + "_priority_"
    bonuses = [
        "add_political_power = 40",
        cat(add("yu_trust", 5), "add_stability = 0.02"),
        cat(effects[t], add("yu_trust", 8), "add_stability = 0.02"),
        cat(add("yu_defence", 10), "add_political_power = 25", mark("central")),
        cat(add("yu_defence", 8), "army_experience = 12"),
        cat("add_stability = 0.03", add("yu_trust", 5)),
        "add_political_power = 50",
        cat("add_stability = 0.04", add("yu_rebuilt", 3)),
    ]
    icons = [
        "political_pressure",
        "production",
        "improve_relations",
        "intelligence_exchange",
        "army_motorized",
        "improve_relations",
        "political_pressure",
        "production",
    ]
    for i, (title, desc) in enumerate(rows):
        k = loc(prefix + str(i), title)
        loc(k + "_desc", desc)
        prereqs = [[], [0], [1], [1], [0], [2, 3], [5], [6]][i]
        x, y = [(3, 0), (2, 1), (1, 2), (3, 2), (5, 1), (2, 3), (2, 4), (2, 5)][i]
        ai = "factor = 4"
        if i in (2, 3):
            historical = 3 if t in ("SLV", "CRO", "MAC", "SER", "SRP", "RSK", "HRB", "WBH", "MNT") else 2
            if i != historical:
                ai += " modifier = { factor = 0 yu_historical = yes }"
        year = (
            (1980 if t == "YUG" else 1990)
            if i < 5
            else (1987 if t == "YUG" else 1991)
            if i == 5
            else 1995
            if t not in ("RSK", "HRB", "WBH")
            else 1994
        )
        if t == "YUG" and i == 5:
            year = 1990
        if t == "BOS" and i in (2, 3):
            year = 1991
        if t == "YUG" and i in (6, 7):
            year = 1992
        gate = aft(str(year) + ".1.1")
        if t == "BOS" and i == 3:
            gate += " " + flag("sds") + " " + no(has("srp"))
        if t == "MNT" and i == 7:
            gate += " " + has("fry")
        if t == "CRO" and i == 2:
            gate += " " + no(has("formed_RSK"))
        if t == "SER" and i == 2:
            gate += " " + no(has("kos_war")) + " " + no(has("kos_government"))
        icon = "GFX_goal_generic_" + icons[i]
        if i == 4:
            icon = "GFX_YUG_Army"
        special = {
            ("YUG", 0): "Award_Further_Powers_To_Presidency",
            ("YUG", 1): "Prevent_Serb_Banking_Dominance",
            ("YUG", 2): "Empower_Autonomous_Republics",
            ("YUG", 6): "Navy",
            ("MNT", 4): "Navy",
            ("SLV", 2): "Implement_Uniform_Customs_Rate",
            ("SLV", 7): "Increase_Exports_to_COMECON_and_EEC",
            ("HRB", 1): "Excavate_Mostar_Aluminium",
            ("SER", 2): "Empower_Autonomous_Republics",
            ("CRO", 2): "A_Serbian_and_Dalmatian_Autonomy",
            ("FBH", 2): "Empower_Autonomous_Republics",
        }
        if (t, i) in special:
            icon = "GFX_YUG_" + special[t, i]
        initial.append(
            block(
                "focus",
                cat(
                    "id = " + k,
                    "icon = " + icon,
                    f"x = {x} y = {y} cost = 7",
                    "prerequisite = { " + " ".join("focus = " + prefix + str(a) for a in prereqs) + " }"
                    if prereqs
                    else "",
                    "mutually_exclusive = { focus = " + prefix + str(5 - i) + " }" if i in (2, 3) else "",
                    "available = { " + gate + " }",
                    "ai_will_do = { " + ai + " }",
                    block("completion_reward", bonuses[i]),
                ),
            )
        )
    initial.extend(extra(t))
    write(f"common/national_focus/YU_{t}_campaign.txt", block("focus_tree", cat(*initial)))
