"""Repeated negotiations and institutional continuity between dated events."""

from engine import (
    add,
    anyof,
    block,
    call,
    cat,
    check,
    clear,
    decision,
    ev,
    event,
    flag,
    fx,
    has,
    loc,
    mark,
    no,
    scoped,
    setg,
    unmark,
    val,
    when,
    write,
)

write(
    "common/ideas/YU_campaign.txt",
    block(
        "ideas",
        block(
            "country",
            block(
                "yu_conference",
                cat(
                    "removal_cost = -1",
                    "picture = YUG_local_militias",
                    "allowed = { always = no }",
                    "allowed_civil_war = { }",
                    "modifier = { surrender_limit = 1.0 ai_get_ally_desire_factor = -1000 ai_call_ally_desire_factor = -1000 ai_join_ally_desire_factor = -1000 }",
                ),
            ),
        ),
    ),
)
loc("yu_conference", "Negotiations under fire")
loc(
    "yu_conference_desc",
    "The authorities have agreed to negotiate the fate of the territory. Other powers are reluctant to enter the fighting while talks continue.",
)
# Sarajevo is a single province. Surrender bonuses alone do not stop the
# engine from annexing a government after its last victory point is overrun.
# Hold the lines at the seats needed by the negotiations. Other fronts keep
# their normal orders. Never constrain a regional player's opponents.
participants = ("BOS", "SRP", "HRB", "WBH", "FBH", "YUG", "SER", "CRO", "MNT")
negotiating = cat(
    "yu_historical = yes",
    has("bos_war"),
    no(has("settled")),
    "date < 1996.1.1",
    "country_exists = BOS",
    "country_exists = SRP",
    *(no(f"AND = {{ country_exists = {t} {t} = {{ is_ai = no }} }}") for t in participants),
)
write(
    "common/ai_strategy/YU_bosnia.txt",
    block(
        "yu_bosnian_negotiations",
        cat(
            block("allowed", anyof(*(f"original_tag = {t}" for t in participants))),
            block("enable", negotiating),
            "abort_when_not_enabled = yes",
            block(
                "ai_strategy",
                cat(
                    "type = front_control",
                    # Sarajevo, Bihać, Velika Kladuša, Banja Luka and Mostar.
                    *(f"state = {i}" for i in (104, 2114, 2115, 923, 1489)),
                    "ratio = 0",
                    "priority = 150",
                    "ordertype = front",
                    "execute_order = no",
                    "manual_attack = no",
                ),
            ),
        ),
    ),
)

# Keep the small parties present until their settlement, without prolonging unrelated wars.
fx(
    "stand_down",
    cat(
        *(
            when(
                f"country_exists = {t} {t} = {{ has_idea = yu_conference }}",
                scoped(t, "remove_ideas = yu_conference"),
            )
            for t in ("SRP", "BOS", "FBH", "HRB", "WBH")
        )
    ),
)
decision(
    "statement",
    "Publish the federal balance sheet",
    "Review what remains under federal control: the governments still contributing, their output, army loyalty and federal cohesion. Publishing the figures commits the government to nothing.",
    "tag = YUG " + has("district"),
    ev(300),
    0,
    7,
)
event(
    300,
    "The federal balance sheet",
    "[?global.yu_members|0] governments still contribute to the common budget. The output that counts towards the federal force limit is [?yu_capacity|2]. Army loyalty is [?global.yu_loyalty|0] and federal cohesion is [?global.yu_cohesion|0]. The latest vote recorded [?global.yu_yes|0] in favour and [?global.yu_no|0] against.",
    ("File the accounts.", mark("accounts_seen")),
)
decision(
    "arrears_agreement",
    "Settle the remaining withdrawal claim",
    "The federal treasury has a claim of [?yu_unsettled|2] against our share. Payment clears the outstanding balance.",
    flag("independent") + " country_exists = YUG cwic_economy_enabled = yes " + check("yu_unsettled", ">", 0),
    cat(
        "subtract_from_variable = { currentMoney = yu_unsettled }",
        add("YUG.currentMoney", "yu_unsettled"),
        val("yu_unsettled", 0),
        add("yu_trust", 5),
    ),
    0,
    0,
    no(check("currentMoney", "<", "yu_unsettled")),
    1,
)
decision(
    "cockpit",
    "Review the Bosnian coalition",
    "See the current caucus totals and the support needed to contest an office.",
    "tag = BOS " + flag("sds") + " " + no(has("srp")),
    ev(301),
    0,
    7,
)
event(
    301,
    "Inside the SDS caucus",
    "Party support stands at [?yu_sds|0] and coalition support at [?yu_coalition|0]. The SDS holds [?yu_assembly_sds|0] seats, the SDA [?yu_assembly_sda|0] and the HDZ [?yu_assembly_hdz|0]. The assembly will elect a new chair with more than 55 coalition support. A federal nomination needs more than 60, together with more than 80 SDS seats, the cabinet or the republican chair.",
    (
        "Convene an opposition meeting.",
        cat(add("yu_coalition", 4), "add_political_power = -10"),
        0,
        flag("opposition") + " has_political_power > 9",
    ),
    ("Publish the minutes.", mark("accounts_seen")),
)
decision(
    "settle_constitution",
    "Agree to an undivided Bosnia",
    "Trade a claim to a separate administration for constitutional guarantees and another chance to contest the cabinet.",
    "tag = BOS " + flag("coalition") + " " + has("assembly") + " " + no(has("srp")),
    cat(setg("united"), clear("assembly"), clear("proclaimed"), add("yu_coalition", 6)),
    30,
    0,
    check("yu_coalition", ">", 35),
)
decision(
    "second_round",
    "Offer a new coalition",
    "Give up part of the opposition programme for another chance to form a coalition.",
    "tag = BOS " + flag("sds") + " " + anyof(flag("lost_bid"), flag("opposition")) + " " + no(has("srp")),
    cat(unmark("lost_bid"), unmark("opposition"), mark("coalition"), add("yu_coalition", 12)),
    30,
    180,
)
decision(
    "public_corridor",
    "Negotiate a humanitarian corridor",
    "Ask the other side to allow independent relief convoys to reach civilians.",
    "tag = BOS " + has("bos_war") + " country_exists = SRP " + no(has("relief_pact")),
    call("SRP", 302),
    15,
    90,
)
event(
    302,
    "The relief convoy",
    "Relief agencies ask for safe passage for a convoy, monitors along the route and a return journey to evacuate patients. The arrangement leaves control of the road where it is.",
    (
        "Sign a monitored agreement.",
        cat(setg("relief_pact"), add("BOS.yu_displaced", -1), add("yu_trust", 5)),
        80,
    ),
    ("Request a new route through the mediators.", add("yu_trust", -2), 20),
)
decision(
    "tribunal",
    "Open the wartime archives",
    "Give the tribunal’s investigators access to wartime records and help displaced families obtain their papers. Cooperation does not settle the indictment or the question of who holds office.",
    anyof("tag = BOS", "tag = SRP", "tag = SER", "tag = FBH") + " " + has("indictment"),
    cat(mark("archives"), add("yu_trust", 5)),
    20,
    0,
    "",
    1,
)
decision(
    "contact",
    "Ask for outside mediation",
    "The Assembly has refused an earlier plan. Ask the mediators to carry a ceasefire offer to Sarajevo before the fighting goes further.",
    "tag = SRP " + has("plan_rejected") + " " + has("bos_war") + " " + no(has("armistice")),
    call("BOS", 303),
    25,
    180,
)
event(
    303,
    "A ceasefire offer from Pale",
    "An armistice would stop the fighting between Sarajevo and Pale. The distribution of powers would still need a peace conference.",
    (
        "Accept a monitored armistice.",
        cat(
            when("has_war_with = SRP", "white_peace = SRP"),
            setg("armistice"),
            setg("peace_talks"),
            clear("bos_war"),
        ),
        65,
    ),
    ("Insist on a full settlement.", setg("delay"), 35),
)

# One shared motion. The Federation chooses for two members and Srpska for one.
decision(
    "shared_vote",
    "Call a vote on the common budget",
    "Put a joint reconstruction appropriation to the three members of the Presidency. It passes with two votes, unless either entity has invoked the vital interest procedure.",
    "tag = BOS "
    + has("dayton")
    + " "
    + no(has("appropriation"))
    + " country_exists = FBH country_exists = SRP",
    cat(
        setg("appropriation"),
        val("global.yu_delegates", 0),
        clear("reply_FBH"),
        clear("reply_SRP"),
        call("FBH", 304),
        call("SRP", 305),
    ),
    25,
    365,
    weight=1,
)


def ballot(tag, n):
    return when(
        has("appropriation") + " " + no(has("reply_" + tag)),
        cat(setg("reply_" + tag), add("global.yu_delegates", n), "BOS = { yu_appropriation = yes }"),
    )


event(
    304,
    "Two members from the Federation",
    "The Bosniak and Croat members must decide whether to back a joint appropriation. One member wants more money sent through cantonal administrations.",
    ("Both members support the budget.", ballot("FBH", 2), 60),
    ("Split the vote.", ballot("FBH", 1), 30),
    ("Both members oppose.", ballot("FBH", 0), 10),
)
event(
    305,
    "The member from Republika Srpska",
    "Sarajevo has put a joint reconstruction appropriation to the Presidency. The Serb member can support common spending or hold out for a larger role for the entity government.",
    ("Support the appropriation.", ballot("SRP", 1), 60),
    ("Withhold consent.", ballot("SRP", 0), 40),
)
fx(
    "appropriation",
    when(
        " ".join(has(k) for k in ("appropriation", "reply_FBH", "reply_SRP")),
        cat(
            clear("appropriation"),
            when(
                check("global.yu_delegates", ">", 1) + " " + check("global.yu_veto", "=", 0),
                cat(add("global.yu_relief", 6), setg("budget_passed")),
                clear("budget_passed"),
            ),
            ev(306),
            call("FBH", 306),
            call("SRP", 306),
        ),
    ),
)
event(
    306,
    "The common budget vote",
    "[?global.yu_delegates|0] of the three members supported the appropriation. It needed two votes and no outstanding veto to pass. The common account now holds [?global.yu_relief|0] units.",
    ("Publish the new appropriation.", mark("accounts_seen"), 1, has("budget_passed")),
    ("Return the proposal to the entities.", mark("objections"), 1, no(has("budget_passed"))),
)
