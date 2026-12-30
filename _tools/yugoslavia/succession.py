"""Elections, treaty ratification, succession and negotiated handovers."""

from engine import (
    NAMES,
    STATES,
    access,
    add,
    aft,
    anyof,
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
    leader,
    loc,
    mark,
    member,
    no,
    schedule,
    scoped,
    setg,
    timed,
    trig,
    unmark,
    val,
    when,
)
from federation import C, L, freed, switch

elections = [
    (
        "SLV",
        "1990.4.8",
        "Milan Kučan",
        "Social_Democratic",
        "Jože Pučnik",
        "Slovenia goes to the polls",
        "Slovenia holds its first multiparty election. The DEMOS coalition campaigns for a vote on sovereignty, and its candidate Jože Pučnik faces Milan Kučan for the presidency. The winner will have to negotiate what leaving would cost the republic’s exporters.",
    ),
    (
        "CRO",
        "1990.5.30",
        "Franjo Tuđman",
        "conservative",
        "Ivica Račan",
        "The first sitting of the Sabor",
        "The elected Sabor meets today to choose the republic’s president. Franjo Tuđman’s HDZ holds the majority and wants a new constitution. The Serb councils around Knin are asking what place that constitution will leave them.",
    ),
    (
        "MAC",
        "1990.11.11",
        "Kiro Gligorov",
        "Social_Democratic",
        "Ljubčo Georgievski",
        "A divided assembly in Skopje",
        "Macedonia votes today in its first multiparty election, and no party expects to govern alone. Any cabinet will need partners. They must first agree whether the federal garrisons stay in the republic or leave.",
    ),
    (
        "SER",
        "1990.12.9",
        "Slobodan Milošević",
        "socialist",
        "Vuk Drašković",
        "A presidency for Serbia",
        "Serbia holds its first multiparty election for president. The office takes its mandate from the voters, not from the federal institutions. Its holder can influence Kosovo and Vojvodina but cannot cast their two votes in the federal Presidency.",
    ),
    (
        "MNT",
        "1990.12.23",
        "Momir Bulatović",
        "socialist",
        "Ljubiša Stanković",
        "The runoff in Titograd",
        "Momir Bulatović and Ljubiša Stanković meet in the second round for the presidency. The ports and the federal payroll tie Montenegro to Belgrade. Stanković’s reformists want the republic to negotiate on its own account.",
    ),
]
for n, (t, d, who, party, alt, title, desc) in enumerate(elections, 10):
    event(
        n,
        title,
        desc,
        (
            "Back " + who + ".",
            cat(leader(who, party), mark("mandate"), add("yu_defence", 6)),
            (100, 67),
        ),
        (
            "Back " + alt + ".",
            cat(
                leader(alt, "Social_Democratic" if t == "CRO" else "liberal"),
                mark("opposition"),
                add("yu_trust", 10),
            ),
            (0, 33),
        ),
    )
    schedule(t, d, "poll", ev(n), flag("participant"))
    event(
        n + 10,
        "A cabinet review in " + NAMES[t],
        {"SLV": "Export orders, pensions and the republic’s open accounts with Belgrade dominate the assembly’s review of the cabinet.", "CRO": "Housing, pensions and the status of the municipalities outside Zagreb dominate the Sabor’s review of the cabinet.", "MAC": "Jobs, language rights and appointments to the public service dominate the assembly’s review of the cabinet in Skopje.", "SER": "Wages, pensions and the powers of the two provinces dominate the assembly’s review of the cabinet.", "MNT": "The ports, the railway to Bar and the cost of the republic’s ties to Belgrade dominate the assembly’s review of the cabinet."}[t] + " The opposition wants every commitment made since 1990 audited.",
        ("Renew the governing mandate.", cat("add_stability = 0.03", add("yu_trust", 4)), (100, 55)),
        (
            "Form a reform cabinet with " + alt + ".",
            cat(leader(alt, "liberal"), "add_political_power = 35", mark("audit")),
            (0, 45),
        ),
    )
    schedule(t, "1996.11.3", "second_poll", ev(n + 10), flag("participant"))
event(
    30,
    "Six replies to the same draft",
    "Four papers are on the table in Belgrade. One lets each assembly arrange its own departure. The other three keep a common state with a stronger or a weaker centre. Whichever the federal government puts forward, each of the six assemblies will answer for itself.",
    (
        "Negotiate separate withdrawals.",
        setg("exit_plan"),
        "factor = 75 modifier = { factor = 0 yu_renewal = yes }",
    ),
    (
        "Offer a democratic federation.",
        cat(setg("reform"), add(C, 8)),
        "factor = 25 modifier = { factor = 0 yu_historical = yes }",
    ),
    (
        "Propose a confederation.",
        cat(setg("loose"), add(C, 5)),
        "factor = 18 modifier = { factor = 0 OR = { yu_historical = yes yu_renewal = yes } }",
    ),
    (
        "Retain the socialist constitution.",
        cat(setg("socialist"), add(L, 8)),
        "factor = 14 modifier = { factor = 0 OR = { yu_historical = yes yu_renewal = yes } }",
    ),
)
schedule("YUG", "1991.4.1", "draft", ev(30), has("chamber"))
trig("treaty", anyof(has("reform"), has("loose"), has("socialist")))
event(
    31,
    "The draft reaches our assembly",
    "The federal government has sent our assembly its draft for a new union. Every version keeps a common foreign policy, and the confederal one leaves the republics a larger share of their own taxes. Refusing does not end the matter: it opens separate talks on withdrawal.",
    (
        "Ratify the draft.",
        cat(mark("ratified"), add(C, 3)),
        "factor = 80 modifier = { factor = 2 yu_renewal = yes } modifier = { factor = 2 check_variable = { yu_trust > 50 } }",
    ),
    (
        "Reserve the right to withdraw.",
        cat(mark("refused"), add(C, -3)),
        "factor = 20 modifier = { factor = 0 yu_renewal = yes }",
    ),
)
schedule(
    "YUG", "1991.5.1", "ratify", cat(*(when(member(t), call(t, 31)) for t in STATES)), "yu_treaty = yes", 25
)
fx(
    "ratification",
    cat(
        "set_global_flag = cwic80_yug_federation",
        setg("ratified"),
        when(
            has("loose"),
            "set_cosmetic_tag = yu_confederation",
            when(has("socialist"), "set_cosmetic_tag = yu_socialist", "set_cosmetic_tag = yu_renewed"),
        ),
        *(
            when(
                member(t) + " " + t + " = { " + flag("ratified") + " }",
                scoped(t, cat("add_stability = 0.03", when(has("loose"), add("yu_defence", 10)))),
            )
            for t in STATES
        ),
    ),
)
schedule(
    "YUG",
    "1991.6.10",
    "ratified",
    cat(
        val("global.yu_consents", 0),
        *(
            when(member(t) + " " + t + " = { " + flag("ratified") + " }", add("global.yu_consents", 1))
            for t in STATES
        ),
        when(
            check("global.yu_consents", ">", 1),
            "yu_ratification = yes",
            cat(
                clear("reform"),
                clear("socialist"),
                clear("loose"),
                setg("exit_plan"),
                *(scoped(t, unmark("ratified")) for t in STATES),
                ev(32),
            ),
        ),
    ),
    "yu_treaty = yes " + " ".join(f"{t} = {{ {anyof(flag('ratified'), flag('refused'))} }}" for t in STATES),
    16,
)


event(
    32,
    "The draft lapses",
    "Fewer than two assemblies have signed the draft. The federal cabinet will hear each republic’s withdrawal terms separately. No new constitution has entered into force.",
    ("Open separate talks with each republic.", add(C, -5)),
)


def military_dispute(t):
    if t == "SLV":
        return cat(
            setg("ten_days"),
            "add_timed_idea = { idea = yu_conference days = 14 }",
            when(
                "country_exists = YUG", "YUG = { declare_war_on = { target = SLV type = annex_everything } }"
            ),
            "country_event = { id = yu.41 days = 10 }",
        )
    if t == "CRO":
        return cat(setg("split_dispute"), call("YUG", 42))
    return cat(mark("disputed"), "add_stability = -0.02")


for i, (t, d) in enumerate(
    zip(STATES, ["1991.6.25", "1991.6.25", "1992.3.3", "1992.3.30", "1992.3.31", "1991.9.8"]), 50
):
    leave = t not in ("SER", "MNT")
    conflict = t in ("CRO", "SLV")
    effect = f"YUG = {{ yu_leave_{t} = yes }}"
    event(
        i,
        "The future of " + NAMES[t],
        "The assembly must choose. It can stay in the union, leave on a timetable agreed with the army, or leave at once and claim the depots on its soil. What the garrisons hand over depends on our local defence, the dues we have paid and how firmly the army still answers to Belgrade.",
        (
            "Agree on withdrawal and temporary access.",
            cat(mark("negotiated"), effect, "add_stability = 0.03"),
            (100 if leave and not conflict else 0, 42),
        ),
        (
            "Contest the federal terms.",
            cat(unmark("negotiated"), effect, military_dispute(t)),
            (100 if conflict else 0, 20),
        ),
        (
            "Stay in the union.",
            cat(mark("ratified"), unmark("refused"), add(C, 4)),
            (0 if leave else 100, 38),
        ),
    )
    schedule(
        t,
        d,
        "mandate",
        ev(i),
        flag("member") + " " + no(flag("ratified")) + " " + anyof(has("exit_plan"), flag("refused")),
        18,
    )
    decision(
        "renegotiate_" + t,
        "Reopen the terms of membership",
        "Call a new assembly vote on membership. Leaving changes the army’s access to our territory and our share of federal equipment.",
        f"tag = {t} " + flag("member") + " " + aft("1992.6.1") + " " + no(has("fry")),
        ev(i),
        80,
        365,
    )
event(
    41,
    "The border posts fall silent",
    "After ten days of fighting, European Community mediators offer a ceasefire and a timetable for the withdrawal of federal troops. The border posts would pass to the Slovene authorities.",
    (
        "Accept the ceasefire.",
        cat(when("has_war_with = YUG", "white_peace = YUG"), setg("brioni"), "add_stability = 0.03"),
        (100, 82),
    ),
    ("Continue the confrontation.", add(C, -5), (0, 18)),
)
event(
    42,
    "A fleet without a home port",
    "Croatia is revoking federal access to the naval base at Split. Montenegro could give the fleet a home in the Bay of Kotor. Otherwise the navy must ask Zagreb for a temporary lease.",
    ("Request access to the Bay of Kotor.", call("MNT", 43), 90, "country_exists = MNT"),
    ("Ask Zagreb for an extension.", call("CRO", 44), 10),
)
event(
    43,
    "The federal fleet requests a berth",
    "The federal navy asks for a home port on our coast. Hosting the fleet keeps the dockyards at work, but it leaves the use of the base to Belgrade.",
    (
        "Keep the naval base open.",
        # A member republic already gives the federation access; granting it twice logs an error.
        cat(
            when("NOT = { gives_military_access_to = YUG }", access("YUG")),
            setg("bar_access"),
            add("yu_trust", 4),
        ),
        (100, 75),
    ),
    ("Require a new agreement.", cat(access("YUG", "no"), clear("bar_access"), call("CRO", 44)), (0, 25)),
)
event(
    44,
    "A lease at Split",
    "Belgrade asks for three more months at Split to move its ships. A lease keeps the withdrawal orderly. A refusal shuts the base to the fleet at once.",
    (
        "Permit a temporary lease.",
        cat(
            access("YUG"),
            timed("lease", 90),
            "YUG = { country_event = { id = yu.801 days = 91 } }",
            "add_political_power = 15",
        ),
    ),
    ("Refuse the request.", cat(access("YUG", "no"), add(L, -4))),
)
for k, title in [
    ("confederation", "Confederation of Yugoslav Republics"),
    ("socialist", "Socialist Federal Republic of Yugoslavia"),
    ("renewed", "Union of Yugoslav Republics"),
    ("fry", "Federal Republic of Yugoslavia"),
    ("union", "Serbia and Montenegro"),
]:
    loc("yu_" + k, title)
    loc("yu_" + k + "_DEF", "the " + title if k != "union" else title)
    loc("yu_" + k + "_ADJ", "Yugoslav" if k != "union" else "Serbian and Montenegrin")
fx(
    "fry",
    cat(
        "yu_close_chamber = yes",
        setg("fry"),
        "set_cosmetic_tag = yu_fry",
        "yu_capacity_update = yes",
        leader("Dobrica Ćosić", "Social_Democratic"),
        ev(61),
        call("SER", 62),
        call("MNT", 62),
    ),
)
event(
    60,
    "The remaining republics",
    "Serbia and Montenegro are the only republics left in the federation. A new charter would keep a common army and foreign service and leave each republic its own government.",
    ("Present the federal charter.", cat(setg("charter"), call("SER", 63), call("MNT", 63)), (100, 80)),
    ("Wind up the federation and settle accounts.", setg("closing"), (0, 20)),
)
event(
    61,
    "A smaller union",
    "Only Serbia and Montenegro now pay into the federal treasury. The new government in Belgrade must negotiate directly with them. The remaining formations answer to the federal command.",
    ("Publish the new accounts.", mark("federal_charter")),
)
event(
    62,
    "A new division of powers",
    "Our assembly retains domestic authority and the right to question federal expenses. The foreign ministry and the army remain in federal hands.",
    ("Keep our own cabinet.", mark("republican_charter")),
)
event(
    63,
    "Two signatures for the charter",
    "The proposed charter maintains the federal district in Belgrade. Both assemblies must sign before the government can take office.",
    ("Sign on behalf of the republic.", mark("sign"), (100, 80)),
    ("Decline and negotiate separation.", setg("closing"), (0, 20)),
)
two = member("SER") + " " + member("MNT") + " " + check("global.yu_members", "=", 2)
schedule("YUG", "1992.4.20", "charter", ev(60), two, 8)
schedule(
    "YUG",
    "1992.4.27",
    "fry",
    "yu_fry = yes",
    two
    + " "
    + has("charter")
    + " SER = { has_country_flag = yu_sign } MNT = { has_country_flag = yu_sign } "
    + no(has("closing")),
    90,
)


# Re-evaluate delayed exits and dissolution independently of the old chair calendar.
def merge(src, dst):
    return cat(
        scoped(
            dst,
            cat(
                f"add_to_variable = {{ currentMoney = {src}.currentMoney }}",
                val(src + ".currentMoney", 0),
                f"annex_country = {{ target = {src} transfer_troops = yes }}",
            ),
        )
    )


def handover(src, dst, n, body="", fallback=()):
    # The event resolves before the last state is transferred. Never take over a human seat.
    finish = "yu_merge_" + src + " = yes"
    fx("merge_" + src, when(f"country_exists = {src} country_exists = {dst}", cat(body, merge(src, dst))))
    event(
        n,
        "The last sitting of the government",
        "This government has reached its last day. Its territory, forces and treasury pass to its successor. You may continue the campaign as any successor that no other player holds; if none is free, your campaign ends here.",
        *(
            (
                f"Continue as {NAMES[t]}.",
                cat(switch(src, t), finish),
                0,
                f"is_ai = no country_exists = {t} {t} = {{ is_ai = yes }}",
            )
            for t in (dst, *fallback)
        ),
        (
            "Conclude the handover.",
            finish,
            1,
            anyof(
                "is_ai = yes",
                no(
                    anyof(
                        *(
                            f"AND = {{ country_exists = {t} {t} = {{ is_ai = yes }} }}"
                            for t in (dst, *fallback)
                        )
                    )
                ),
            ),
        ),
    )


# The last district is surrounded by Serbia. Freeing Serbia from YUG there
# makes the engine build an unmatched front. Keep the successor attached
# until it absorbs the district, and release any other remaining members.
fx(
    "prepare_handover",
    when(
        no(flag("ending")) + " country_exists = SER",
        cat(
            mark("ending"),
            setg("closing"),
            "country_event = { id = yu.65 days = 2 }",
            'log = "CWIC-YU|handover|release"',
            "yu_close_chamber = yes",
            *(
                when(
                    member(t),
                    cat(
                        freed(t),
                        scoped(t, cat(unmark("member"), mark("independent"), "drop_cosmetic_tag = yes")),
                    ),
                )
                for t in STATES
                if t != "SER"
            ),
            when(member("SER"), val("global.yu_members", 1), val("global.yu_members", 0)),
        ),
    ),
)
handover(
    "YUG",
    "SER",
    65,
    cat(
        'log = "CWIC-YU|handover|transfer"',
        clear("district"),
        clear("fry"),
        setg("separated"),
        scoped(
            "SER",
            cat(
                when(flag("member"), cat(unmark("member"), "drop_cosmetic_tag = yes")),
                mark("independent"),
                mark("receive_capital"),
            ),
        ),
        val("global.yu_members", 0),
    ),
    ("MNT",),
)
fx(
    "succession_check",
    cat(
        when(
            two + " " + no(has("fry")) + " " + no(has("closing")) + " " + no(flag("seen_charter_1992")),
            cat(mark("seen_charter_1992"), ev(60)),
        ),
        when(
            two
            + " "
            + no(has("fry"))
            + " "
            + no(has("closing"))
            + " "
            + has("charter")
            + " SER = { has_country_flag = yu_sign } MNT = { has_country_flag = yu_sign }",
            "yu_fry = yes",
        ),
        when(
            anyof(check("global.yu_members", "<", 2), has("closing"))
            + " "
            + no(flag("ending"))
            + " country_exists = SER",
            "yu_prepare_handover = yes",
        ),
    ),
)
event(
    66,
    "The federal contribution",
    "The federal cabinet asks our assembly for a supplementary payment to keep the army funded. The other republic has received the same request and will answer for itself.",
    (
        "Approve supplementary funding.",
        cat(
            when(
                "cwic_economy_enabled = yes " + check("currentMoney", ">", 0.19),
                cat(add("currentMoney", -0.2), add("YUG.currentMoney", 0.2)),
            ),
            add(L, 4),
            add(C, 1),
        ),
    ),
    ("Demand an audit first.", cat(add(C, -2), mark("audit"), "add_political_power = 12")),
)
decision(
    "federal_levy",
    "Convene the two assemblies",
    "Ask each republic for a supplementary contribution. The assemblies decide independently.",
    "tag = YUG " + has("fry") + " " + member("MNT") + " " + member("SER"),
    cat(call("SER", 66), call("MNT", 66)),
    35,
    365,
)
decision(
    "port_review",
    "Review federal access to the coast",
    "Reopen the terms on which the federal navy uses our ports. Command of the fleet stays with the federal government.",
    "tag = MNT " + has("fry"),
    ev(43),
    15,
    365,
)
decision(
    "reopen_union",
    "Seek a referendum on the union",
    "Ask the voters whether Montenegro should stay in the joint state.",
    "tag = MNT " + has("fry") + " " + aft("1997.1.1"),
    ev(70),
    60,
    730,
)
schedule(
    "YUG",
    "1997.7.23",
    "milosevic",
    leader("Slobodan Milošević", "socialist"),
    has("fry") + " SER = { has_country_flag = yu_mandate }",
)
schedule(
    "SER",
    "1997.7.24",
    "serbian_successor",
    leader("Dragan Tomić", "socialist"),
    has("fry") + " " + flag("mandate"),
)
schedule(
    "SER",
    "1997.12.29",
    "serbian_election",
    leader("Milan Milutinović", "socialist"),
    has("fry") + " " + flag("mandate"),
)
event(
    67,
    "The count in Belgrade",
    "The opposition has called a general strike over the presidential returns. Crowds have reached the federal assembly. The republican governments are waiting to see who controls the federal ministries.",
    (
        "Recognize Vojislav Koštunica.",
        cat(leader("Vojislav Koštunica"), setg("transition"), "add_stability = 0.04"),
        (100, 75),
    ),
    ("Order another count.", cat("add_stability = -0.12", add(C, -9)), (0, 25)),
)
schedule("YUG", "2000.10.5", "october", ev(67), has("fry") + " " + flag("seen_milosevic_1997"))
schedule(
    "YUG",
    "2003.2.4",
    "union",
    cat(
        "set_cosmetic_tag = yu_union",
        setg("state_union"),
        leader("Svetozar Marović", "Social_Democratic"),
        ev(68),
    ),
    has("fry"),
)
event(
    68,
    "The State Union",
    "The Federal Republic of Yugoslavia becomes the State Union of Serbia and Montenegro. The joint institutions keep a narrower mandate. Both republics retain their governments, and a later referendum can end the union.",
    ("Publish the new charter.", add(C, 4)),
)
event(
    70,
    "A vote on independence",
    "Montenegro has put the union to a referendum. If the republic leaves, the two assemblies must divide the joint ministries, the fleet and the outstanding debts.",
    (
        "Accept the vote for separation.",
        cat(mark("negotiated"), "YUG = { yu_leave_MNT = yes set_global_flag = yu_closing }"),
        (100, 62),
    ),
    ("Renew the common institutions.", add(C, 8), (0, 38)),
)
schedule("MNT", "2006.6.3", "separation", ev(70), has("state_union") + " " + member("MNT"))
