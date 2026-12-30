"""Party politics, the splinter administrations, negotiations and the settlement."""

from engine import (
    ENTRY,
    NAMES,
    add,
    aft,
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
    focus,
    fx,
    has,
    leader,
    mark,
    no,
    schedule,
    scoped,
    setg,
    timed,
    transfer,
    unmark,
    val,
    when,
    write,
)
from federation import follow, subject, switch
from succession import handover


def parties():
    event(
        100,
        "The founding congress of the SDS",
        "The Serbian Democratic Party holds its founding congress in Sarajevo. Radovan Karadžić needs branches outside the capital, candidates for the assembly and a position on the republic’s future. Chairing the party gives him no office of state; those are decided at the November election.",
        (
            "Guide Karadžić and the SDS.",
            cat(mark("sds"), val("yu_sds", 30), val("yu_coalition", 35)),
            0,
            "is_ai = no",
        ),
        (
            "Follow the government in Sarajevo.",
            cat(mark("sarajevo"), val("yu_sds", 30), val("yu_coalition", 40)),
        ),
    )
    schedule("BOS", "1990.7.12", "sds", ev(100), flag("participant"))
    for i, place in enumerate(["Banja Luka", "Sarajevo", "Tuzla"]):
        decision(
            "organize_" + str(i),
            "Organize the SDS in " + place,
            "A local list adds five to party support and costs two points of coalition support. Party support stands at [?yu_sds|0]. Forty by election night brings the SDS ten more seats.",
            "tag = BOS " + flag("sds") + " date < 1990.11.18",
            cat(add("yu_sds", 5), add("yu_coalition", -2)),
            10,
        )
    decision(
        "bargain",
        "Open talks with the SDA and HDZ",
        "Win over the other parties before negotiating a new cabinet. Coalition support stands at [?yu_coalition|0].",
        "tag = BOS " + flag("sds") + " " + no(has("srp")),
        add("yu_coalition", 12),
        15,
        60,
    )
    event(
        101,
        "Election night in Sarajevo",
        "The SDA, SDS and HDZ can divide the leading offices or risk another round of talks. The assembly, the collective republican Presidency and the seat in Belgrade are separate contests.",
        (
            "Accept the three-party cabinet.",
            cat(leader("Alija Izetbegović"), mark("coalition"), add("yu_coalition", 12), ev(102)),
            (100, 70),
        ),
        (
            "Offer an SDS-led coalition.",
            cat(mark("coalition"), mark("premier"), ev(103)),
            (0, 15),
            flag("sds") + " " + check("yu_sds", ">", 39) + " " + check("yu_coalition", ">", 40),
        ),
        (
            "Lead the opposition.",
            cat(leader("Alija Izetbegović"), mark("opposition"), "add_political_power = 50"),
            (0, 15),
        ),
    )
    schedule(
        "BOS",
        "1990.11.18",
        "election",
        cat(
            val("yu_assembly_sds", 72),
            val("yu_assembly_sda", 86),
            val("yu_assembly_hdz", 44),
            when(
                check("yu_sds", ">", 39),
                cat(add("yu_assembly_sds", 10), add("yu_assembly_sda", -5), add("yu_assembly_hdz", -5)),
            ),
            ev(101),
        ),
        flag("participant"),
    )
    event(
        102,
        "Three parties, three offices",
        "The SDS holds [?yu_assembly_sds|0] seats in the assembly. Momčilo Krajišnik of the SDS takes its chair, Jure Pelivan of the HDZ becomes prime minister and Alija Izetbegović of the SDA chairs the collective Presidency. Biljana Plavšić and Nikola Koljević sit on the Presidency for the SDS.",
        (
            "Write guarantees into the coalition agreement.",
            cat(add("yu_coalition", 8), add("yu_trust", 5)),
            0,
            flag("sds"),
        ),
        ("Leave the constitutional question open.", mark("open_question")),
    )
    event(
        103,
        "The price of a majority",
        "An SDS-led cabinet can claim the chair of the republican Presidency, but only with votes from beyond its own caucus. It can also settle for ministries and leave Izetbegović in office.",
        (
            "Contest the chair.",
            when(
                check("yu_coalition", ">", 55),
                cat(leader("Radovan Karadžić"), mark("bos_chair"), add("yu_coalition", -15)),
                cat(leader("Alija Izetbegović"), mark("lost_bid"), add("yu_coalition", -8)),
            ),
        ),
        ("Keep the cabinet together.", cat(leader("Alija Izetbegović"), add("yu_coalition", 10))),
    )
    political = "tag = BOS " + flag("sds") + " " + aft("1990.12.1") + " " + no(has("srp"))
    decision(
        "cabinet",
        "Challenge Izetbegović for the chair",
        "A majority needs more than 55 coalition support, which now stands at [?yu_coalition|0]. The SDS can try again after a defeat.",
        political + " " + no(flag("bos_chair")) + " " + no(has("kar_seat")),
        ev(103),
        40,
        365,
    )
    decision(
        "federal_bid",
        "Seek Bosnia’s federal seat",
        "The assembly will send Karadžić to the federal Presidency if coalition support is above 60 and the SDS holds more than 80 seats, leads the cabinet or holds the republican chair. A win replaces the sitting delegate. The seat still casts one vote.",
        political
        + " "
        + flag("member")
        + " "
        + has("chamber")
        + " "
        + no(has("kar_seat"))
        + " "
        + no(has("BOS_vacant")),
        ev(104),
        35,
        300,
    )
    event(
        104,
        "Who speaks for Bosnia?",
        "The assembly is voting on Karadžić’s bid for the republic’s seat in the federal Presidency. Bogić Bogićević insists that the delegate must answer to all of Bosnia. If Karadžić wins, he must give up any republican chair he holds.",
        (
            "Put the nomination to a vote.",
            when(
                check("yu_coalition", ">", 60)
                + " "
                + anyof(check("yu_assembly_sds", ">", 80), flag("premier"), flag("bos_chair")),
                cat(
                    setg("kar_seat"),
                    clear("BOS_replacement"),
                    val("global.yu_BOS_loyalty", 2),
                    val("global.yu_BOS_ties", 0),
                    when(flag("bos_chair"), cat(unmark("bos_chair"), leader("Alija Izetbegović"))),
                    ev(105),
                ),
                cat(mark("lost_bid"), add("yu_coalition", -10), ev(106)),
            ),
        ),
        ("Withdraw in return for another ministry.", add("yu_coalition", 4)),
    )
    event(
        105,
        "One seat in Belgrade",
        "Karadžić has the Bosnian mandate. The federal chair still rotates. Use the Presidency screen to negotiate with the seven other representatives.",
        ("Take the oath.", add("global.yu_cohesion", 3)),
    )
    event(
        106,
        "The nomination fails",
        "The assembly will not replace its delegate. A new coalition agreement could change the arithmetic.",
        ("Return to Sarajevo.", add("yu_coalition", 5)),
    )
    event(
        107,
        "The sovereignty debate",
        "The assembly in Sarajevo has taken up a memorandum on the republic’s sovereignty. SDS deputies who oppose it threaten to walk out and convene an assembly of their own. That would set a rival parliament against the republic’s, though not yet a rival government.",
        ("Allow the walkout.", cat(setg("assembly"), add("yu_coalition", -30)), (100, 55)),
        (
            "Negotiate a joint constitutional guarantee.",
            cat(setg("united"), add("yu_coalition", 15), "add_stability = 0.05"),
            (0, 45),
        ),
    )
    schedule("BOS", "1991.10.24", "assembly", ev(107), flag("participant") + " " + no(flag("ratified")))
    event(
        108,
        "The separate assembly meets",
        "The deputies can authorize a separate administration or reopen negotiations with Sarajevo. Doing so makes a rival claim to govern, but no territory changes hands until Bosnia’s own status is decided.",
        ("Authorize a separate administration.", setg("proclaimed"), (100, 67)),
        ("Resume joint talks.", cat(setg("united"), clear("assembly"), add("yu_coalition", 15)), (0, 33)),
    )
    schedule("BOS", "1992.1.9", "proclamation", ev(108), has("assembly") + " " + no(has("united")))
    decision(
        "reconcile",
        "Offer a coalition guarantee",
        "A constitutional guarantee brings the separate assembly back to Sarajevo before rival governments form. The offer needs more than 40 coalition support.",
        "tag = BOS " + has("assembly") + " " + no(has("srp")),
        cat(setg("united"), clear("assembly"), clear("proclaimed")),
        35,
        0,
        check("yu_coalition", ">", 40),
    )


parties()


def standup(t, src, who, extra=(), party="conservative"):
    sid, prov = ENTRY[t]
    core = cat(*(f"{i} = {{ add_core_of = {t} }}" for i in [sid, *extra]))
    fx(
        "form_" + t,
        when(
            f"{src} = {{ owns_state = {sid} }} NOT = {{ country_exists = {t} }} " + no(has("formed_" + t)),
            cat(
                setg("formed_" + t),
                core,
                transfer(src, t, [sid, *extra]),
                scoped(
                    t,
                    cat(
                        mark("participant"),
                        f"inherit_technology = {src}",
                        f"set_capital = {{ state = {sid} }}",
                        leader(who, party),
                        focus(t),
                        val("yu_trust", 30),
                        val("yu_defence", 30),
                        val("yu_displaced", 0),
                        f'load_oob = "YU_{t}_guard"',
                    ),
                ),
                scoped(src, timed("choose_" + t, 90)),
            ),
        ),
    )
    follow(src, t, src + t, flag("choose_" + t))
    write(
        f"history/units/YU_{t}_guard.txt",
        block(
            "division_template",
            cat(
                f'name = "{t} Territorial Guard"',
                block("regiments", cat(*(f"infantry = {{ x = {j // 3} y = {j % 3} }}" for j in range(6)))),
            ),
        )
        + "\n"
        + block(
            "units",
            cat(
                *(
                    f'division = {{ name = "{j + 1}. {t} Brigade" location = {prov} division_template = "{t} Territorial Guard" start_experience_factor = 0.18 start_equipment_factor = 0.65 }}'
                    for j in range(3 if t in ("SRP", "FBH", "RSK") else 1)
                )
            ),
        ),
    )


standup("SRP", "BOS", "Momčilo Krajišnik", [2116])
standup("HRB", "BOS", "Mate Boban")
standup("WBH", "BOS", "Fikret Abdić", party="Social_Democratic")
standup("FBH", "BOS", "Krešimir Zubak")
standup("RSK", "CRO", "Milan Babić")
standup("KOS", "SER", "Ibrahim Rugova", [1482], "liberal")


def peace(a, b):
    return when(
        f"country_exists = {a} country_exists = {b} {a} = {{ has_war_with = {b} }}",
        f"{a} = {{ white_peace = {b} }}",
    )


def join(t):
    return (f"Continue as {NAMES[t]}.", switch("BOS", t), 0, f"is_ai = no {t} = {{ is_ai = yes }}")


def stay():
    return ("Stay with the government in Sarajevo.", "add_political_power = 10")


event(
    110,
    "Rival governments in Bosnia",
    "The Serb assembly has set up a government of its own at Pale and claims the north and east of the republic. Sarajevo does not recognize it. You may stay with the government in Sarajevo or follow the new administration.",
    join("SRP"),
    stay(),
)
fx(
    "bosnia_break",
    cat(
        "yu_form_SRP = yes",
        when(
            has("formed_SRP"),
            cat(
                setg("srp"),
                clear("kar_seat"),
                clear("kar_chair"),
                when(flag("bos_chair"), cat(unmark("bos_chair"), leader("Alija Izetbegović"))),
                ev(110),
                "SRP = { country_event = { id = yu.111 days = 10 } }",
            ),
        ),
    ),
)
schedule(
    "BOS",
    "1992.4.6",
    "break",
    "yu_bosnia_break = yes",
    flag("independent") + " " + has("proclaimed") + " " + no(has("united")),
    45,
)
event(
    111,
    "The first orders from Pale",
    "The Assembly and the military staff disagree over how much latitude local commanders should have. Sarajevo has proposed a ceasefire. Rejecting it means open war, with civilians and relief convoys in the line of fire.",
    (
        "Reject the proposed settlement.",
        cat(
            setg("bos_war"),
            setg("war_record"),
            "add_timed_idea = { idea = yu_conference days = 1380 }",
            "BOS = { add_timed_idea = { idea = yu_conference days = 1380 } }",
            "declare_war_on = { target = BOS type = annex_everything }",
            add("yu_displaced", 3),
            add("BOS.yu_displaced", 6),
        ),
        (100, 65),
    ),
    (
        "Accept a ceasefire and negotiate autonomy.",
        cat(setg("armistice"), setg("peace_talks"), add("yu_trust", 15)),
        (0, 35),
    ),
)
event(
    112,
    "The siege of Sarajevo",
    "Serb forces hold the hills around Sarajevo, and shelling and sniper fire reach every district. Families queue for water and wait for medical treatment. Relief agencies need a way in, and the city needs a record of its civilian dead.",
    (
        "Protect the relief corridors.",
        cat("add_political_power = -20", add("yu_displaced", 1), setg("corridors")),
    ),
    ("Establish an emergency civilian service.", cat("add_stability = -0.04", add("yu_displaced", 3))),
)
schedule("BOS", "1992.5.1", "siege", ev(112), has("bos_war") + " " + no(has("settled")), 45)
event(
    113,
    "A presidency in Pale",
    "The Assembly has chosen Radovan Karadžić to head the presidency and must now define the authority of the military staff. He faces competing demands from the commanders, the deputies and Belgrade. The government answers for the conduct of its forces and the treatment of civilians.",
    ("Make the Assembly review military commitments.", cat(add("yu_trust", 6), mark("assembly_control"))),
    ("Seek a guarantee from Belgrade.", cat(mark("patron"), add("yu_trust", -4))),
)
schedule(
    "SRP",
    "1992.5.12",
    "pale",
    cat(
        leader("Radovan Karadžić"),
        when(
            "YUG = { has_character = YUG_yu_mladic } " + has("bos_war"),
            "YUG = { YUG_yu_mladic = { set_nationality = SRP } }",
        ),
        ev(113),
    ),
    has("srp"),
)
event(
    114,
    "Mostar and the Croatian community",
    "Mate Boban’s Croatian Community of Herzeg-Bosnia claims executive authority in Mostar and the municipalities around it. If Sarajevo accepts it, the new administration will have to choose between cooperation with the republic and closer ties to Zagreb.",
    (
        "Recognize the separate administration.",
        cat("yu_form_HRB = yes", when(has("formed_HRB"), ev(115))),
        (100, 68),
    ),
    ("Guarantee local representation instead.", setg("mostar_compromise"), (0, 32)),
)
event(
    115,
    "The government in Mostar",
    "Herzeg-Bosnia now governs Mostar. Its future depends on what it can agree with Sarajevo and with Zagreb.",
    join("HRB"),
    stay(),
)
schedule("BOS", "1992.7.3", "mostar", ev(114), has("bos_war") + " " + no(has("settled")))
event(
    116,
    "A dispute over command",
    "Our military council and Sarajevo’s commanders dispute who controls the roads and the supplies that move on them. A joint command could preserve the alliance. A break would bring fresh fighting to the towns along the front.",
    (
        "Break with Sarajevo.",
        cat(
            "add_timed_idea = { idea = yu_conference days = 450 }",
            "declare_war_on = { target = BOS type = annex_everything }",
            setg("croat_war"),
            add("BOS.yu_displaced", 3),
        ),
        (100, 60),
    ),
    ("Keep a joint command.", cat(setg("alliance"), "add_stability = 0.04"), (0, 40)),
)
schedule(
    "HRB",
    "1993.1.15",
    "split",
    ev(116),
    has("bos_war") + " " + no(has("alliance")) + " " + no(has("settled")) + " country_exists = BOS",
)
event(
    117,
    "The Vance–Owen map",
    "The Vance–Owen plan would divide Bosnia into ten provinces under a weak central government. A signature at the talks binds no one until the Assembly ratifies it. Rejection risks losing the support of Belgrade.",
    ("Submit the map for ratification.", ev(118), (100, 72)),
    ("Reject the map without a vote.", setg("plan_rejected"), (0, 28)),
)
event(
    118,
    "The Assembly votes on the map",
    "Deputies from the municipalities that would change hands object to the proposed boundaries. The leadership must decide whether to spend what authority it has left on ratification.",
    ("Let the Assembly refuse the map.", cat(setg("plan_rejected"), add("yu_trust", -6)), (100, 60)),
    ("Press the deputies to ratify it.", cat(setg("plan_signed"), when("country_exists = BOS", call("BOS", 119))), (0, 40)),
)
event(
    119,
    "A provincial settlement",
    "The Assembly in Pale has approved the map. An early agreement also requires consent in Sarajevo and Mostar.",
    ("Accept the provincial plan.", when("country_exists = HRB", call("HRB", 120), "yu_provincial = yes")),
    ("Demand new boundaries.", setg("plan_rejected")),
)
event(
    120,
    "The last signature",
    "Pale and Sarajevo have accepted the provincial map. Mostar’s signature is the last one needed to end the war by agreement. Without it the boundaries go back to the negotiators.",
    ("Sign the provincial plan.", "yu_provincial = yes"),
    ("Send the map back to the negotiators.", setg("plan_rejected")),
)
schedule("SRP", "1993.5.2", "vance", ev(117), has("bos_war") + " " + no(has("settled")))
fx(
    "peace",
    cat(
        *(
            peace(a, b)
            for a, b in [
                ("BOS", "SRP"),
                ("BOS", "HRB"),
                ("BOS", "WBH"),
                ("FBH", "SRP"),
                ("HRB", "SRP"),
                ("FBH", "WBH"),
                ("CRO", "SRP"),
                ("CRO", "BOS"),
                # The federal side is never sent to war here, but a player can take it there.
                ("BOS", "YUG"),
                ("BOS", "SER"),
                ("BOS", "MNT"),
                ("FBH", "YUG"),
                ("HRB", "YUG"),
            ]
        ),
        clear("bos_war"),
        clear("croat_war"),
        "yu_stand_down = yes",
        setg("settled"),
    ),
)
# Either wartime government can lose its last state before a settlement: the
# front-holding orders cover AI-only historical games and nothing else. Every
# dated step that ends the war belongs to BOS or SRP, so whoever is left closes
# it. Wars between the remaining parties run their normal course.
fx(
    "war_watch",
    when(
        has("bos_war")
        + " "
        + no(has("settled"))
        + " "
        + anyof(no("country_exists = BOS"), no("country_exists = SRP")),
        cat(
            clear("bos_war"),
            clear("croat_war"),
            "yu_stand_down = yes",
            setg("settled"),
            'log = "CWIC-YU|[GetDateText]|[ROOT.GetTag]|bosnia_overrun"',
        ),
    ),
)
fx(
    "provincial",
    cat(
        "yu_peace = yes",
        setg("provincial"),
        *(when("country_exists = BOS country_exists = " + t, scoped("BOS", subject(t))) for t in ["SRP", "HRB"]),
    ),
)
event(
    121,
    "The Cazin frontier",
    "Fikret Abdić is organizing an administration around Velika Kladuša. His supporters say local trade can protect food supplies. Bihać remains under Sarajevo’s authority.",
    (
        "Refuse any arrangement with Abdić.",
        cat("yu_form_WBH = yes", when(has("formed_WBH"), ev(122))),
        (100, 70),
    ),
    ("Agree to a local trading council.", add("yu_displaced", -1), (0, 30)),
)
event(
    122,
    "The government at Velika Kladuša",
    "The new administration controls a small border district. Its survival depends on whom it can trade with and whether it can reach terms with Bihać.",
    join("WBH"),
    stay(),
)
schedule("BOS", "1993.9.27", "cazin", ev(121), has("bos_war") + " " + no(has("settled")))
event(
    123,
    "The Washington negotiations",
    "American mediators have put a draft before Sarajevo and Mostar. It would end the fighting between them and join the territory they hold in a Federation with a common government and self-governing cantons.",
    ("Accept the draft.", when("country_exists = HRB", call("HRB", 124), "yu_washington = yes"), (100, 78)),
    ("Withhold consent.", setg("washington_failed"), (0, 22)),
)
event(
    124,
    "A federation with Sarajevo",
    "The Washington draft replaces the government of Herzeg-Bosnia with a Federation shared with Sarajevo, in which the cantons keep local powers. If you sign, you may continue as the Federation, provided no other player holds it.",
    ("Sign the Washington Agreement.", "yu_washington = yes", (100, 82)),
    ("Demand stronger guarantees.", setg("washington_failed"), (0, 18)),
)
schedule("BOS", "1994.3.18", "washington", ev(123), has("bos_war") + " " + no(has("settled")))
handover("HRB", "FBH", 125, peace("BOS", "HRB"), ("BOS",))
handover("WBH", "BOS", 126, peace("BOS", "WBH"), ("FBH",))
fx(
    "washington",
    cat(
        peace("BOS", "HRB"),
        clear("croat_war"),
        "yu_form_FBH = yes",
        when(
            "country_exists = FBH",
            cat(
                setg("washington"),
                when("country_exists = HRB", call("HRB", 125)),
                when("FBH = { is_subject = no }", scoped("BOS", subject("FBH"))),
            ),
        ),
    ),
)
event(
    127,
    "The border closes",
    "Belgrade is closing the Drina crossings to everything but food and medicine until the Assembly accepts a settlement. The deputies must find supplies for another winter or return to the talks.",
    ("Press for a ceasefire.", cat(setg("peace_talks"), add("yu_trust", 5)), (0, 50)),
    ("Maintain the rejection.", cat(mark("isolation"), "add_stability = -0.05"), (100, 50)),
)
schedule("SRP", "1994.8.4", "border", ev(127), has("plan_rejected") + " " + has("bos_war") + " country_exists = BOS")
event(
    128,
    "The Srebrenica genocide",
    "Bosnian Serb forces have murdered thousands of Bosniak men and boys after the fall of Srebrenica. Women, children and elderly people have been forcibly displaced. Survivors need shelter and families are searching for the missing.",
    (
        "Preserve evidence and trace missing people.",
        cat("add_stability = -0.08", add("yu_displaced", 6), mark("missing")),
    ),
)
schedule(
    "BOS",
    "1995.7.18",
    "srebrenica",
    cat(setg("srebrenica"), ev(128), call("SRP", 128)),
    has("bos_war")
    + " "
    + has("srp")
    + " "
    + no(has("armistice"))
    + " "
    + no(has("peace_talks"))
    + " has_war_with = SRP",
)
event(
    129,
    "An indictment at The Hague",
    "The international tribunal at The Hague has indicted Radovan Karadžić for genocide and crimes against humanity. He remains in office and at liberty. The Assembly must prepare for the day he can no longer hold the presidency.",
    ("Prepare a transfer of authority.", cat(setg("indictment"), "add_stability = -0.06")),
)
schedule("SRP", "1995.7.25", "indictment", ev(129), has("war_record") + " " + has("bos_war") + " country_exists = BOS")
schedule("WBH", "1995.8.7", "return", ev(126), flag("participant") + " " + no(flag("local_pact")))


event(
    130,
    "The delegates meet in Dayton",
    "The draft keeps Bosnia and Herzegovina as one state within its recognized borders and divides it into two entities. Sarajevo would keep foreign affairs. The entities would share a three-member Presidency and bargain over reconstruction.",
    (
        "Submit the agreement to the entities.",
        cat(
            setg("dayton_offer"),
            call("SRP", 131),
            when("country_exists = FBH", call("FBH", 131), setg("sign_FBH")),
        ),
        (100, 78),
    ),
    ("Return to the negotiating table.", setg("delay"), (0, 22)),
)
event(
    131,
    "An entity’s consent",
    "The proposed constitution leaves domestic administration to the entities. A common Presidency will conduct foreign affairs. Signing commits the entity to the return of refugees and to international supervision.",
    ("Sign the annexes.", when("tag = SRP", setg("sign_SRP"), setg("sign_FBH")), (100, 78)),
    ("Withhold the signature.", setg("delay"), (0, 22)),
)
schedule(
    "BOS", "1995.11.21", "dayton", ev(130), has("srp") + " " + no(has("settled")) + " country_exists = SRP"
)
decision(
    "summit",
    "Reconvene the peace conference",
    "Reopen the settlement after a failed round. All remaining parties must agree.",
    "tag = BOS country_exists = SRP " + has("delay") + " " + no(has("settled")),
    cat(clear("delay"), clear("dayton_offer"), clear("sign_SRP"), clear("sign_FBH"), ev(130)),
    25,
    120,
    weight=1,
)
fx(
    "dayton",
    cat(
        "yu_peace = yes",
        setg("dayton"),
        "set_global_flag = cwic80_dayton",
        "set_global_flag = USA90_dayton_accords",
        "add_ideas = cwic80_dayton_constitution",
        when(
            "NOT = { country_exists = FBH }",
            "yu_washington = yes",
            when("country_exists = HRB", call("HRB", 125)),
        ),
        when("country_exists = WBH", call("WBH", 126)),
        transfer("BOS", "FBH", [1487, 1489, 2114, 2115]),
        subject("SRP"),
        when("FBH = { is_subject = no }", subject("FBH")),
        "set_capital = { state = 104 }",
        val("global.yu_relief", 12),
        val("global.yu_veto", 0),
        # Keep formations with their existing commands. Moving the same JNA units
        # through a second random split can invalidate the receiving templates.
        "set_country_flag = yu_joint_command",
        "FBH = { set_country_flag = yu_entity_forces }",
        "SRP = { set_country_flag = yu_entity_forces }",
        timed("postwar_choice", 90),
        ev(132),
        call("FBH", 133),
        call("SRP", 133),
    ),
)
fx(
    "peace_check",
    when(
        has("dayton_offer")
        + " "
        + has("sign_SRP")
        + " "
        + has("sign_FBH")
        + " "
        + no(has("settled"))
        + " country_exists = SRP "
        + aft("1995.12.14")
        + " "
        + anyof("country_exists = FBH", "owns_state = 1488"),
        "yu_dayton = yes",
    ),
)
follow("BOS", "SRP", "dayton_srp", flag("postwar_choice"))
follow("BOS", "FBH", "dayton_fbh", flag("postwar_choice"))
for entity, other in [("SRP", "FBH"), ("FBH", "SRP")]:
    for dest in ("BOS", other):
        follow(
            entity,
            dest,
            "dayton_" + entity + "_" + dest,
            has("dayton") + " BOS = { has_country_flag = yu_postwar_choice }",
        )
event(
    132,
    "The common institutions",
    "Sarajevo keeps the common Presidency, foreign affairs and the reconstruction account. Each entity now has its own domestic government. You may continue with any of the three; the agreement stands whichever you choose.",
    join("FBH"),
    join("SRP"),
    stay(),
)
event(
    133,
    "The first entity budget",
    "The entity must restore services, meet its obligations and present claims for reconstruction funds. Its representatives have a voice in the common Presidency.",
    ("Prepare the first request.", mark("claims")),
)
event(
    134,
    "The end of Karadžić’s presidency",
    "Radovan Karadžić has given up the presidency under international pressure, and Biljana Plavšić takes over the entity government. The indictment against him stands, and the cost of reconstruction is unchanged. Your campaign continues under the new leadership.",
    ("Continue under the new leadership.", cat(leader("Biljana Plavšić"), setg("retired"))),
)
schedule("SRP", "1996.7.19", "retirement", ev(134), has("indictment") + " " + has("dayton"), 166)
event(
    135,
    "The common Presidency",
    "Voters in the Federation elect one Bosniak and one Croat. Voters in Republika Srpska elect the Serb member. The three members must agree on a way to handle reconstruction and the return of refugees.",
    ("Seek a common programme.", cat(setg("common_programme"), add("global.yu_relief", 3))),
    ("Protect entity vetoes.", cat(add("global.yu_veto", 1), "add_political_power = 30")),
)
schedule("BOS", "1996.9.14", "common", ev(135), has("dayton"), 100)
event(
    136,
    "The Bonn decisions",
    "The Peace Implementation Council, meeting in Bonn, has authorized the High Representative to impose decisions and remove officials when the institutions cannot carry out the settlement. A veto that drags on may now be answered with a binding decision.",
    ("Reopen implementation talks.", setg("bonn")),
)
schedule("BOS", "1997.12.10", "bonn", ev(136), has("dayton"))
for t in ["SRP", "FBH"]:
    decision(
        "claim_" + t,
        "Submit a reconstruction claim",
        "Ask Sarajevo for a share of the common reconstruction account.",
        f"tag = {t} " + has("dayton") + " " + no(has("claim_" + t)),
        cat(setg("claim_" + t), call("BOS", 137)),
        5,
        120,
        check("global.yu_relief", ">", 2),
        1,
    )
    decision(
        "veto_" + t,
        "Invoke the vital interest procedure",
        "Suspend the aid vote. Repeated vetoes after Bonn risk intervention.",
        f"tag = {t} " + has("dayton"),
        add("global.yu_veto", 1),
        15,
        180,
    )


def grant(t):
    return when(
        has("claim_" + t) + " " + check("global.yu_relief", ">", 2) + " " + check("global.yu_veto", "<", 1),
        cat(
            clear("claim_" + t),
            add("global.yu_relief", -3),
            scoped(t, cat(add("yu_rebuilt", 3), "add_stability = 0.02", ev(138))),
        ),
    )


event(
    137,
    "Requests for reconstruction",
    "The common account holds [?global.yu_relief|0] units. Each approved grant uses three units. A pending veto must be resolved first.",
    (
        "Release funds for both eligible claims.",
        cat(grant("FBH"), grant("SRP")),
        100,
        check("global.yu_veto", "<", 1),
    ),
    ("Negotiate the outstanding objections.", val("global.yu_veto", 0), 10),
)
event(
    138,
    "Reconstruction funds released",
    "Sarajevo has approved the claim. The grant can restore the local administration or support families returning to their homes.",
    ("Reopen the municipal offices.", "add_political_power = 15"),
    (
        "Pay for families to return home.",
        cat(add("yu_displaced", -3), "clamp_variable = { var = yu_displaced min = 0 max = 100 }"),
    ),
)
decision(
    "presidency",
    "Convene the three-member Presidency",
    "Review outstanding claims and the veto register. The common account holds [?global.yu_relief|0] units.",
    "tag = BOS " + has("dayton"),
    ev(137),
    10,
    90,
)
decision(
    "ohr",
    "Request a binding decision",
    "Ask the High Representative to clear a deadlock at a political cost to the central government.",
    "tag = BOS " + has("bonn"),
    cat(val("global.yu_veto", 0), "add_stability = -0.02", grant("FBH"), grant("SRP")),
    25,
    120,
    check("global.yu_veto", ">", 0),
)
event(
    139,
    "Transfer to The Hague",
    "Serbian authorities have arrested Radovan Karadžić and transferred him to the international tribunal. Families of the missing are still awaiting answers.",
    ("Cooperate with the proceedings.", setg("custody")),
)
schedule(
    "SER",
    "2008.7.30",
    "custody",
    ev(139),
    has("indictment") + " " + has("retired") + " " + no(has("custody")),
)
