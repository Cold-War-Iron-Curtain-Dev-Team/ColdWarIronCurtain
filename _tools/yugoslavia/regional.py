"""Croatia and Knin, Kosovo, Macedonia and the successor administrations."""

from bosnia import peace
from engine import (
    add,
    call,
    cat,
    check,
    clear,
    decision,
    ev,
    event,
    flag,
    has,
    loc,
    mark,
    member,
    no,
    schedule,
    setg,
    timed,
    trig,
    when,
)
from federation import C, L, follow, switch
from succession import handover

event(
    200,
    "The autonomy petition at Knin",
    "Serb councils around Knin are organizing a vote on autonomy in answer to the constitutional changes in Zagreb. The Sabor can offer the municipalities guarantees on language and policing, or insist on one law and one police force for the whole republic.",
    ("Reject separate jurisdiction.", setg("knin"), (100, 55)),
    ("Offer binding guarantees on language and police.", cat(setg("knin_pact"), add("yu_trust", 8)), (0, 45)),
)
schedule("CRO", "1990.8.17", "knin", ev(200), flag("participant"))
event(
    201,
    "Barricades on the roads",
    "The federal talks have broken down, and the councils in Knin now block the roads and claim to govern the district themselves. Negotiators are asking Zagreb to delay military action.",
    (
        "Recognize a separate administration on the ground.",
        cat(
            "yu_form_RSK = yes",
            when(
                "country_exists = RSK",
                cat(
                    setg("cro_war"),
                    setg("war_record"),
                    ev(202),
                    "RSK = { country_event = { id = yu.203 days = 5 } }",
                ),
            ),
        ),
        (100, 65),
    ),
    ("Reach an autonomy agreement.", cat(setg("knin_pact"), add("yu_trust", 8)), (0, 35)),
)
schedule(
    "CRO",
    "1991.7.1",
    "rsk",
    ev(201),
    flag("independent") + " " + no(flag("negotiated")) + " " + has("knin") + " " + no(has("knin_pact")),
    120,
)
event(
    202,
    "A government in Knin",
    "The breakaway administration at Knin now controls Lika. Residents driven from the district will need guarantees before they can return. You may stay in Zagreb or follow the new administration.",
    ("Continue in Knin.", switch("CRO", "RSK"), 0, "is_ai = no RSK = { is_ai = yes }"),
    ("Stay in Zagreb.", add("yu_displaced", 4)),
)
event(
    203,
    "The future of the Krajina",
    "The administration can seek a negotiated status in Croatia or escalate the confrontation. A war will displace more families and put the frontier towns at risk.",
    (
        "Contest Zagreb’s authority.",
        cat(
            "add_timed_idea = { idea = yu_conference days = 210 }",
            "declare_war_on = { target = CRO type = annex_everything }",
            add("yu_displaced", 5),
            setg("frontier"),
        ),
        (100, 62),
    ),
    ("Negotiate municipal autonomy.", cat(setg("knin_pact"), clear("cro_war"), ev(204)), (0, 38)),
)
handover("RSK", "CRO", 204, cat(peace("CRO", "RSK"), clear("cro_war"), setg("return_cro")))
schedule(
    "CRO",
    "1992.1.3",
    "vance",
    cat(peace("CRO", "RSK"), "RSK = { remove_ideas = yu_conference }", setg("cro_truce"), ev(205)),
    has("cro_war") + " country_exists = RSK",
)
event(
    205,
    "The ceasefire lines",
    "The ceasefire negotiated by Cyrus Vance has taken hold. The return of displaced residents and the status of the districts behind the lines remain unresolved.",
    ("Open a liaison office.", add("yu_trust", 4)),
    ("Reinforce the frontier.", add("yu_defence", 10)),
)
event(
    206,
    "The end of the ceasefire",
    "Talks with Knin on reintegration have led nowhere. Croatia can retake the districts by force or offer terms guaranteed by outside monitors. An offensive will drive more civilians from their homes.",
    (
        "Resume the offensive.",
        cat(
            when(no("has_war_with = RSK"), "declare_war_on = { target = RSK type = annex_everything }"),
            add("yu_displaced", 6),
            setg("storm"),
            "RSK = { country_event = { id = yu.204 days = 4 } }",
        ),
        (100, 55),
    ),
    ("Offer monitored reintegration.", call("RSK", 207), (0, 45)),
)
event(
    207,
    "An offer from Zagreb",
    "The draft guarantees the municipalities their representation and calls for demobilization under outside observers. Accepting it ends the separate administration and returns the districts to Croatia.",
    ("Accept reintegration.", ev(204)),
    ("Maintain a separate administration.", setg("long_truce")),
)
schedule("CRO", "1995.8.4", "storm", ev(206), has("cro_war") + " country_exists = RSK")
event(
    208,
    "Eastern Slavonia",
    "The Erdut Agreement provides for a transitional administration, demilitarization and the return of displaced residents. Vukovar needs police and public services trusted by both communities.",
    (
        "Work with the transitional authority.",
        cat(setg("untaes"), "163 = { add_dynamic_modifier = { modifier = cwic80_un_administration } }"),
        (100, 70),
    ),
    ("Seek a bilateral settlement.", add("yu_trust", -5), (0, 30)),
)
schedule("CRO", "1995.11.12", "erdut", ev(208), has("frontier") + " owns_state = 163")
schedule(
    "CRO",
    "1998.1.15",
    "reintegration",
    cat(
        "163 = { remove_dynamic_modifier = { modifier = cwic80_un_administration } }",
        clear("untaes"),
        "add_stability = 0.04",
    ),
    has("untaes") + " owns_state = 163",
)
event(
    209,
    "Ljubljana looks west",
    "The European Community has recognized Slovenia, and the republic controls its own frontier. New customs arrangements will decide whether its factories keep their contracts in the former Yugoslav market.",
    ("Negotiate reciprocal access.", cat(add("yu_trust", 8), "add_political_power = 20")),
    (
        "Finance export conversion.",
        "add_tech_bonus = { name = yu_export_bonus bonus = 0.5 uses = 1 category = industry }",
    ),
)
loc("yu_export_bonus", "Export conversion")
schedule("SLV", "1992.1.15", "recognition", ev(209), flag("independent"))
event(
    210,
    "Parallel institutions in Kosovo",
    "Kosovo Albanians have elected an assembly and a president of their own in a vote that Belgrade does not recognize. Teachers and doctors already run schools and clinics outside the provincial administration. Serbia’s answer will decide whether talks remain possible.",
    ("Retain direct administration.", setg("parallel"), (100, 60)),
    ("Guarantee an elected provincial assembly.", cat(setg("kos_agreement"), add("yu_trust", 8)), (0, 40)),
)
schedule("SER", "1992.5.24", "parallel", ev(210), flag("participant") + " owns_state = 1065")
event(
    211,
    "Fighting in Drenica",
    "Guerrilla attacks and police operations in Drenica have killed dozens of people and driven families from their homes. Foreign negotiators want a ceasefire and the right to send monitors. The police answer to Serbia, but the army moves only on federal orders.",
    (
        "Seek military backing.",
        cat(
            setg("kos_war"),
            add("yu_displaced", 6),
            when(
                "yu_has_federal_command = yes", cat(call("YUG", 212), when(member("MNT"), call("MNT", 213)))
            ),
        ),
        (100, 60),
    ),
    ("Accept civilian monitoring and autonomy.", cat(setg("kos_agreement"), add("yu_trust", 8)), (0, 40)),
)
trig("has_federal_command", "country_exists = YUG " + member("SER"))
schedule(
    "SER",
    "1998.3.5",
    "crisis",
    ev(211),
    has("parallel") + " " + no(has("kos_agreement")) + " owns_state = 1065 owns_state = 1482",
)
event(
    212,
    "A request from Serbia",
    "Serbia asks for the army in Kosovo. The federal cabinet would answer for the deployment and for the talks with foreign governments that follow. An agreement now could keep outside powers from intervening.",
    ("Authorize federal deployment.", cat(setg("deployed"), add(L, -8)), (100, 55)),
    ("Insist on mediated talks.", cat(clear("kos_war"), setg("kos_agreement")), (0, 45)),
)
event(
    213,
    "The costs of deployment",
    "The federal cabinet asks Montenegro to let the army move through the republic and to carry part of the cost of the Kosovo deployment. The assembly in Podgorica has its own mandate and is free to refuse.",
    ("Authorize transit.", add(L, 2)),
    ("Withhold financial support.", timed("withhold", 100)),
)
event(
    214,
    "The talks at Rambouillet",
    "The parties disagree over the police, the return of refugees and the presence of international troops. Refusal risks NATO air strikes and further displacement.",
    (
        "Reject the military annex.",
        cat(setg("allied_force"), add("yu_displaced", 5), "add_stability = -0.07"),
        (100, 67),
    ),
    ("Accept the mediated settlement.", cat(clear("kos_war"), setg("kos_agreement")), (0, 33)),
)
schedule("SER", "1999.3.18", "rambouillet", ev(214), has("kos_war"))
event(
    215,
    "Withdrawal from Kosovo",
    "After eleven weeks of NATO air strikes, federal and Serbian forces are withdrawing from Kosovo. A United Nations mission takes over civil administration. The province’s final status is left open.",
    ("Continue with the Kosovo administration.", switch("SER", "KOS"), 0, "is_ai = no KOS = { is_ai = yes }"),
    ("Arrange the withdrawal.", mark("withdrawn")),
)
schedule(
    "SER",
    "1999.6.10",
    "unmik",
    cat(
        "yu_form_KOS = yes",
        when(
            "country_exists = KOS",
            cat(
                setg("kos_government"),
                clear("kos_war"),
                "set_global_flag = cwic80_unmik",
                "KOS = { set_cosmetic_tag = yu_interim }",
                *(
                    f"{i} = {{ add_dynamic_modifier = {{ modifier = cwic80_un_administration }} }}"
                    for i in [1065, 1482]
                ),
                ev(215),
                when("country_exists = YUG", "YUG = { " + timed("choose_KOS", 90) + " }"),
            ),
        ),
    ),
    has("kos_war") + " owns_state = 1065 owns_state = 1482",
)
follow("YUG", "KOS", "federal_KOS", flag("choose_KOS"))
loc("yu_interim", "Kosovo Interim Administration")
loc("yu_interim_DEF", "the Kosovo Interim Administration")
loc("yu_interim_ADJ", "Kosovar")
event(
    216,
    "A declaration in Pristina",
    "The assembly is considering a declaration of independence. Diplomatic recognition and relations with Belgrade will remain contested.",
    (
        "Adopt the declaration.",
        cat(
            setg("kos_declared"),
            "drop_cosmetic_tag = yes",
            "add_political_power = 25",
            when("country_exists = SER", call("SER", 217)),
        ),
        (100, 72),
    ),
    ("Continue status talks.", add("yu_trust", 10), (0, 28)),
)
event(
    217,
    "Kosovo declares independence",
    "The assembly in Pristina has declared Kosovo independent, and Belgrade rejects the declaration. The government can take the question to an international court or deal with Pristina directly on practical matters such as travel, records and the missing.",
    ("Seek international adjudication.", "add_political_power = 10"),
    ("Open direct technical talks.", add("yu_trust", 6)),
)
schedule("KOS", "2008.2.17", "declaration", ev(216), has("kos_government") + " " + no(has("kos_declared")))
event(
    218,
    "The Ohrid negotiations",
    "The future of municipal authority, language rights and representation in public employment is on the table. The negotiators need a timetable for disarmament and reform.",
    (
        "Sign the framework agreement.",
        cat(setg("ohrid"), "add_stability = 0.05", add("yu_trust", 12)),
        (100, 73),
    ),
    ("Reject the timetable.", cat("add_stability = -0.08", add("yu_displaced", 3)), (0, 27)),
)
event(
    219,
    "Pressure in the northwest",
    "Armed Albanian groups have clashed with the police near the Kosovo border, and the mainly Albanian northwest is tense. Reforms to municipal powers and language rights offer a peaceful way out. A purely military answer could widen the fighting.",
    ("Request mediation.", cat(setg("mac_crisis"), "add_stability = -0.03"), (100, 65)),
    ("Pass municipal reforms now.", cat(setg("early_ohrid"), add("yu_trust", 10)), (0, 35)),
)
schedule("MAC", "2001.2.16", "northwest", ev(219), flag("participant") + " " + no(has("early_ohrid")))
schedule("MAC", "2001.8.13", "ohrid", ev(218), has("mac_crisis"))
decision(
    "returns",
    "Fund the return of displaced families",
    "Repair homes and reopen civil registries so that families can go back. The Displaced communities figure measures needs still unmet, not a number of people.",
    check("yu_displaced", ">", 0),
    cat(add("yu_displaced", -1), "add_stability = 0.01"),
    20,
    90,
    weight=1,
)
decision(
    "abdic",
    "Negotiate a local compact",
    "Offer Sarajevo an agreement on trade access and local elections. A compact gives this administration a chance of outlasting the fighting.",
    "tag = WBH " + no(has("settled")),
    cat(mark("local_pact"), add("yu_trust", 8)),
    35,
)
decision(
    "knin_peace",
    "Request an autonomy settlement",
    "Offer to reintegrate the administration in return for local guarantees.",
    "tag = RSK " + has("cro_truce"),
    ev(207),
    20,
    150,
)
decision(
    "federal_compact",
    "Mediate a federal dispute",
    "Use the credit from an approved common budget to reconcile competing ministries and raise Federal cohesion. Each budget the Presidency passes pays for three mediations.",
    "tag = YUG " + has("chamber"),
    cat(add("global.yu_fund", -1), add(C, 5)),
    10,
    90,
    check("global.yu_fund", ">", 0),
)
