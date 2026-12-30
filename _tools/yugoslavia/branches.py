"""Narrative focus branches added to the domestic programme of each government."""

from engine import (
    STATES,
    add,
    block,
    call,
    cat,
    clear,
    ev,
    event,
    flag,
    has,
    loc,
    mark,
    member,
    no,
    setg,
    val,
    when,
)


def extra(t):
    # Each branch has one political entry condition. Late access to an office never
    # invalidates the earlier part of a player's focus tree.
    out = []
    origin = "yu_" + t + "_priority_0"

    def branch(x, gate, steps):
        prev = origin
        for row, (k, title, desc, effect) in enumerate(steps, 1):
            key = loc("yu_" + t + "_" + k, title)
            loc(key + "_desc", desc)
            out.append(
                block(
                    "focus",
                    cat(
                        "id = " + key,
                        "icon = GFX_goal_generic_"
                        + ["political_pressure", "improve_relations", "production", "intelligence_exchange"][
                            (row - 1) % 4
                        ],
                        f"x = {x} y = {row} cost = 8",
                        "prerequisite = { focus = " + prev + " }",
                        "available = { " + gate + " }",
                        "ai_will_do = { factor = 3 }",
                        block("completion_reward", effect),
                    ),
                )
            )
            prev = key

    if t == "YUG":
        branch(
            7,
            "date < 1990.1.1",
            [
                (
                    "loans",
                    "The London Club",
                    "Secure new credit lines for factories importing western machinery.",
                    cat("add_stability = 0.025", add("global.yu_cohesion", 3)),
                ),
                (
                    "payments",
                    "Repayment priorities",
                    "Let the development bank protect projects in the least developed regions.",
                    cat(setg("investment"), add("global.yu_cohesion", 3)),
                ),
                (
                    "presidium",
                    "The party congress",
                    "Consult republican organizations before drafting a new party statute.",
                    add("global.yu_cohesion", 5),
                ),
                (
                    "strikes",
                    "Workers’ councils",
                    "Make wage negotiations public. A settlement can repair some of the damage from austerity.",
                    cat(clear("cuts"), "add_stability = 0.04"),
                ),
            ],
        )
        branch(
            9,
            has("chamber"),
            [
                (
                    "charter",
                    "Circulate the draft charter",
                    "Sound out the six governments before calling a federal vote.",
                    add("global.yu_cohesion", 5),
                ),
                (
                    "payroll",
                    "A common payroll",
                    "Secure the support of officers who fear the disappearance of the federal budget.",
                    add("global.yu_loyalty", 8),
                ),
                (
                    "customs",
                    "A shared customs office",
                    "Give contributing republics a stake in customs revenue.",
                    cat(*(when(member(tag), add(tag + ".yu_trust", 6)) for tag in STATES)),
                ),
                (
                    "reconcile",
                    "Reconcile the delegations",
                    "Offer the provinces a fresh hearing on demands for autonomy.",
                    cat(add("global.yu_cohesion", 7), clear("deadlock")),
                ),
            ],
        )
        branch(
            11,
            has("fry"),
            [
                (
                    "ministry",
                    "Joint foreign ministry",
                    "Assign remaining diplomatic missions to the common ministry.",
                    "add_political_power = 40",
                ),
                (
                    "bar",
                    "The fleet at Bar",
                    "Put the naval agreement before the Montenegrin assembly.",
                    call("MNT", 43),
                ),
                (
                    "finance",
                    "A two-republic budget",
                    "Obtain separate votes on the federal appropriation.",
                    cat(call("SER", 66), call("MNT", 66)),
                ),
                (
                    "election",
                    "An electoral commission",
                    "Register opposition observers for the federal count.",
                    cat(mark("observers"), "add_stability = 0.04"),
                ),
            ],
        )
    elif t == "BOS":
        branch(
            7,
            flag("sds") + " " + no(has("srp")),
            [
                (
                    "congress",
                    "The SDS municipal network",
                    "Give the local branches a common programme for negotiations in Sarajevo.",
                    cat(add("yu_sds", 5), add("yu_coalition", 8)),
                ),
                (
                    "committee",
                    "Krajišnik’s committee",
                    "Bring assembly deputies into the cabinet talks.",
                    add("yu_coalition", 12),
                ),
                (
                    "delegation",
                    "Meet the other caucuses",
                    "Gain support for a joint nomination to the republican Presidency.",
                    add("yu_coalition", 10),
                ),
            ],
        )
        branch(
            9,
            flag("member") + " " + has("chamber"),
            [
                (
                    "envoy",
                    "The Bosnian delegate",
                    "Ask the delegate to hear proposals from the coalition parties.",
                    add("global.yu_BOS_ties", 1),
                ),
                (
                    "mediators",
                    "A bridge to Skopje",
                    "Agree a joint line with Macedonia on the federal budget.",
                    cat(add("global.yu_MAC_ties", 1), add("global.yu_cohesion", 3)),
                ),
                (
                    "turn",
                    "Prepare the next chair",
                    "Accept the principle of rotation even if another delegation controls the next meeting.",
                    add("yu_coalition", 6),
                ),
            ],
        )
        branch(
            11,
            has("dayton"),
            [
                (
                    "returns",
                    "Annex Seven",
                    "Prioritize the right of return and restore missing municipal records.",
                    add("global.yu_relief", 3),
                ),
                (
                    "grants",
                    "A second donor conference",
                    "Raise a new round of funding for both entities.",
                    add("global.yu_relief", 6),
                ),
                (
                    "council",
                    "The Council of Ministers",
                    "Bring disputed claims back to the common institutions.",
                    cat(val("global.yu_veto", 0), ev(137)),
                ),
            ],
        )
    elif t == "SRP":
        branch(
            7,
            has("bos_war"),
            [
                (
                    "assembly",
                    "The deputies and the staff",
                    "Reassert civilian control over military decisions.",
                    mark("assembly_control"),
                ),
                (
                    "crossings",
                    "Crossings on the Drina",
                    "Ask Serbia to sponsor another round of talks.",
                    when("country_exists = SER", call("SER", 250)),
                ),
                (
                    "monitors",
                    "Access for monitors",
                    "Accept international supervision of civilian relief.",
                    cat(setg("corridors"), add("yu_trust", 6)),
                ),
            ],
        )
        branch(
            9,
            has("dayton"),
            [
                (
                    "elections",
                    "An elected Assembly",
                    "Hold elections so the government outlasts any one leader.",
                    "add_political_power = 40",
                ),
                (
                    "claims",
                    "A list of housing claims",
                    "Submit a new request to the central government.",
                    cat(setg("claim_SRP"), call("BOS", 137)),
                ),
                (
                    "police",
                    "Civilian policing",
                    "Separate domestic policing from the wartime command.",
                    cat(add("yu_trust", 8), "add_stability = 0.04"),
                ),
            ],
        )
    elif t in STATES:
        branch(
            7,
            flag("member"),
            [
                (
                    "accounts",
                    "Scrutinize the federal accounts",
                    "Publish the cost of the common ministries and force a debate on arrears.",
                    cat(mark("audit"), add("yu_trust", 4)),
                ),
                (
                    "delegates",
                    "A mandate for the delegation",
                    "A direct mandate makes the representative more receptive to the government.",
                    when(has("chamber"), add("global.yu_" + t + "_ties", 1), "add_political_power = 20"),
                ),
                (
                    "autonomy",
                    "Guarantees of self-government",
                    "Include a guarantee of municipal powers in the next common programme.",
                    cat(add("global.yu_cohesion", 4), "add_stability = 0.02"),
                ),
            ],
        )
        branch(
            9,
            flag("independent") + " OR = { has_war = no has_global_flag = yu_settled }",
            [
                (
                    "missions",
                    "Open foreign missions",
                    "Transfer diplomatic work from the former federal service to the new foreign ministry.",
                    "add_political_power = 35",
                ),
                (
                    "accounts_new",
                    "An independent treasury",
                    "Settle payments left over from the federal administration.",
                    cat(add("yu_trust", 6), "add_stability = 0.02"),
                ),
                (
                    "treaties",
                    "Bilateral agreements",
                    "Restore local trading arrangements across the new border.",
                    cat(add("yu_rebuilt", 3), "add_stability = 0.02"),
                ),
            ],
        )
    else:
        agenda = {
            "HRB": ("Talks with Sarajevo", "BOS", "Request a ceasefire along the Neretva."),
            "RSK": (
                "A delegation to Zagreb",
                "CRO",
                "Seek a monitored agreement for the frontier districts.",
            ),
            "WBH": (
                "A market in Bihać",
                "BOS",
                "Ask the Bosnian government to lift the restrictions on local trade.",
            ),
            "KOS": (
                "Talks with Belgrade",
                "SER",
                "Open negotiations on freedom of movement and missing records.",
            ),
            "FBH": (
                "A schedule for the cantons",
                "BOS",
                "Put the cantons’ reconstruction demands on the common agenda.",
            ),
        }
        name, target, desc = agenda[t]
        branch(
            7,
            "country_exists = " + target,
            [
                ("liaison", name, desc, call(target, 251)),
                (
                    "relief",
                    "Relief distribution",
                    "Record the location of displaced families and publish eligibility rules.",
                    cat(add("yu_rebuilt", 1), add("yu_trust", 6)),
                ),
                (
                    "guarantees",
                    "Municipal guarantees",
                    "Give local councils a say in the administration of relief.",
                    "add_stability = 0.03",
                ),
            ],
        )
    return out


event(
    250,
    "The delegation from Pale",
    "The Assembly at Pale asks Serbia to sponsor a fresh round of talks. Committing to mediation will limit the military assistance we can send across the Drina.",
    ("Sponsor the negotiations.", cat(setg("peace_talks"), add("SRP.yu_trust", 6)), (0, 45)),
    ("Withhold support.", add("SRP.yu_trust", -4), (100, 55)),
)
event(
    251,
    "A request for direct talks",
    "[From.GetName] has asked to open a civilian liaison office. Municipal officials want a channel for discussing property records, transit and relief.",
    ("Receive the delegation.", cat(add("yu_trust", 3), "FROM = { add_to_variable = { yu_trust = 6 } }"), 75),
    ("Refer the request to international mediators.", "add_political_power = 10", 25),
)
