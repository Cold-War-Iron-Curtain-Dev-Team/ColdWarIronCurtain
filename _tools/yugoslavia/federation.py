"""The 1980 start, the six republics and the federal balance sheet."""

from engine import (
    NAMES,
    STATES,
    access,
    add,
    anyof,
    block,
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
    loc,
    mark,
    member,
    mult,
    no,
    schedule,
    scoped,
    setg,
    timed,
    transfer,
    trig,
    unmark,
    val,
    when,
    write,
)

# Named domestic commanders are held out of the random pool. CWIC already
# apportions state debt in cwic_transfer_state_debt on its monthly GDP pass.
RESERVED = "has_character_flag = yu_reserved_officer"
write(
    "common/characters/YU_campaign.txt",
    block(
        "characters",
        block(
            "YUG_yu_mladic",
            cat(
                'name = "Ratko Mladić"',
                'portraits = { army = { large = "gfx/leaders/leader_unknown.dds" } }',
            ),
        ),
    ),
)
schedule(
    "YUG",
    "1991.7.1",
    "knin_staff",
    cat(
        "add_corps_commander_role = { character = YUG_yu_mladic skill = 2 attack_skill = 2 defense_skill = 2 planning_skill = 2 logistics_skill = 2 }",
        "YUG_yu_mladic = { set_character_flag = yu_reserved_officer }",
    ),
    has("district") + " has_character = YUG_yu_mladic",
)
trig(
    "historical",
    "OR = { has_game_rule = { rule = CWIC_1980_YUGOSLAVIA option = DAYTON } AND = { has_game_rule = { rule = CWIC_1980_YUGOSLAVIA option = DEFAULT } cwic80_historical_ai = yes } }",
)
trig("renewal", "has_game_rule = { rule = CWIC_1980_YUGOSLAVIA option = FEDERATION }")
trig("union_alive", has("district") + " " + no(has("fry")) + " " + no(has("closing")))
fx(
    "begin",
    cat(
        setg("active"),
        mark("participant"),
        focus("YUG"),
        val("global.yu_cohesion", 55),
        val("global.yu_loyalty", 65),
        val("yu_trust", 50),
        val("global.yu_fund", 0),
    ),
)


def crisis(n, d, title, text, a, x, b, y):
    event(n, title, text, (a, x, (100, 55)), (b, y, (0, 45)))
    schedule("YUG", d, str(n), ev(n))


C = "global.yu_cohesion"
L = "global.yu_loyalty"
schedule(
    "YUG",
    "1980.5.4",
    "tito",
    cat(
        "set_country_flag = tito_dead",
        "retire_character = YUG_josip_broz_tito",
        "promote_character = YUG_lazar_kolisevski",
        ev(1),
    ),
)
event(
    1,
    "After Tito",
    "Josip Broz Tito is dead. The constitution passes his office to a collective Presidency whose chair changes hands every year. No member of it has his authority, and the next chair inherits the foreign creditors along with the office.",
    ("Convene the collective Presidency.", add(C, 3), (100, 60)),
    ("Give the executive council emergency authority.", cat(add(C, -6), add(L, 6)), (0, 40)),
)
for year, who in enumerate(
    [
        "cvijetin_mijatovic",
        "sergej_kraigher",
        "petar_stambolic",
        "miko_spiljak",
        "veselin_djuranovic",
        "radovan_vlajkovic",
        "sinan_hasani",
        "lazar_mojsov",
        "raif_dizdarevic",
        "janez_drnovsek",
        "borisav_jovic",
    ],
    1980,
):
    schedule("YUG", f"{year}.5.15", "chair", f"promote_character = YUG_{who}", no(has("fry")))
crisis(
    2,
    "1981.3.11",
    "The students of Pristina",
    "A protest over food and lodging at the University of Pristina has spilled into the town. Provincial leaders want a hearing. The security services want authority to clear the streets.",
    "Declare an emergency.",
    cat(add(C, -7), add(L, 4), setg("kos_emergency")),
    "Hear the provincial delegation.",
    cat(add(C, 5), setg("provincial_compact"), "add_political_power = -35"),
)
crisis(
    3,
    "1983.1.15",
    "The next foreign payment",
    "Banks will move the repayment date if the government restrains imports. Local councils warn that a shortage of components will idle entire shifts.",
    "Cut regional investment.",
    cat(add(C, -7), "add_stability = -0.02", setg("cuts")),
    "Protect the development fund.",
    cat(add(C, 5), "add_political_power = -45", setg("investment")),
)
crisis(
    4,
    "1987.12.7",
    "A petition in Ljubljana",
    "Editors are demanding a public debate on the future of the union. Ljubljana wants control of the hearings. Other republics are watching how Belgrade responds.",
    "Refer the petition to the federal authorities.",
    cat(add(C, -5), setg("slv_grievance")),
    "Let the assembly hold public hearings.",
    cat(add(C, 5), "add_political_power = -25"),
)
crisis(
    5,
    "1989.3.28",
    "Amendments in Belgrade",
    "The Serbian assembly has amended its constitution to put the police and courts of Kosovo and Vojvodina under Belgrade. Both provinces keep their seats in the federal Presidency. The other republics are asking whose instructions those two votes will now follow.",
    "Accept the changes.",
    cat(add(C, -8), setg("centralized")),
    "Protect provincial powers by agreement.",
    cat(add(C, 7), setg("provincial_compact")),
)
crisis(
    6,
    "1989.12.18",
    "Marković and the dinar",
    "The new currency programme depends on wage restraint. Export industries welcome the promise of stable prices, while indebted workplaces are asking who will cover the first missed payroll.",
    "Back the stabilization programme.",
    cat(add(C, 4), "add_stability = 0.03"),
    "Leave wage policy to the republics.",
    cat(add(C, -2), setg("local_pay")),
)

# New subjects have domestic control but no automatic path to integration.
write(
    "common/autonomous_states/YU_republic.txt",
    block(
        "autonomy_state",
        """id = autonomy_yu_republic
min_freedom_level = 0.54
rule = { can_not_declare_war = yes can_decline_call_to_war = yes }
modifier = { autonomy_manpower_share = 0.0 can_master_build_for_us = 1 }
ai_subject_wants_higher = { factor = 0 }
ai_overlord_wants_lower = { factor = 0 }
ai_overlord_wants_garrison = { always = no }
can_take_level = { always = no }
can_lose_level = { always = no }""",
    ),
)
loc("autonomy_yu_republic", "Constituent republic")
loc(
    "autonomy_yu_republic_desc",
    "A republic runs its own domestic affairs. Only a constitutional settlement changes its status.",
)


def subject(t):
    return cat(f"puppet = {t}", f"set_autonomy = {{ target = {t} autonomy_state = autonomy_yu_republic }}")


def freed(t):
    return when(
        f"{t} = {{ is_subject_of = YUG }}",
        f"set_autonomy = {{ target = {t} autonomy_state = autonomy_free }}",
    )


def switch(src, t):
    return when(
        f"{src} = {{ is_ai = no }} country_exists = {t} {t} = {{ is_ai = yes }}",
        f"{t} = {{ change_tag_from = {src} }}",
    )


def follow(src, t, key, condition, desc=""):
    decision(
        "follow_" + key,
        "Continue as " + NAMES[t],
        desc or "Take over this government and play it from today. Its agreements, debts and forces stay as they are, and the government you leave carries on without you.",
        f"tag = {src} is_ai = no {condition} country_exists = {t} {t} = {{ is_ai = yes }}",
        switch(src, t),
        icon="generic_independence",
    )


shares = {"SLV": 0.14, "CRO": 0.22, "BOS": 0.16, "SER": 0.31, "MNT": 0.03, "MAC": 0.07}
start = cat(
    setg("district"),
    timed("choice", 365),
    val("global.yu_cash", "currentMoney"),
    when(check("global.yu_cash", "<", 0), val("global.yu_cash", 0)),
    val("global.yu_members", 6),
)
budget = []
for t, states in STATES.items():
    first = states[0]
    setup = cat(
        mark("participant"),
        mark("member"),
        "inherit_technology = YUG",
        f"set_capital = {{ state = {first} }}",
        focus(t),
        val("yu_trust", C),
        val("yu_defence", 20),
        val("yu_paid", 0),
        val("yu_arrears", 0),
        val("yu_displaced", 0),
        when(has("investment"), add("yu_trust", 6)),
        when(has("cuts"), add("yu_trust", -5)),
        when(has("slv_grievance"), cat(add("yu_trust", -12), add("yu_defence", 8))) if t == "SLV" else "",
        when(has("cuts") + " " + check("yu_trust", "<", 35), timed("reluctant", 92)),
        when(has("provincial_compact"), add("yu_trust", 5)) if t == "SER" else "",
        when(has("centralized"), add("yu_trust", 8 if t == "SER" else -4)),
        "set_politics = { ruling_party = trotskyism elections_allowed = no }",
        access("YUG"),
        f"set_cosmetic_tag = yu_{t}_republic",
        when(
            "cwic_economy_enabled = yes",
            cat(
                val("yu_opening", "global.yu_cash"),
                mult("yu_opening", shares[t]),
                add("currentMoney", "yu_opening"),
                "subtract_from_variable = { YUG.currentMoney = yu_opening }",
            ),
        ),
    )
    start += "\n" + cat(transfer("YUG", t, states), subject(t), scoped(t, setup), access(t))
    loc("yu_" + t + "_republic", "SR " + NAMES[t])
    loc("yu_" + t + "_republic_DEF", "the Socialist Republic of " + NAMES[t])
    loc(
        "yu_" + t + "_republic_ADJ",
        {
            "SLV": "Slovene",
            "CRO": "Croatian",
            "SER": "Serbian",
            "MAC": "Macedonian",
            "MNT": "Montenegrin",
            "BOS": "Bosnian",
        }[t],
    )
    follow("YUG", t, t, flag("choice") + " " + member(t))
    due = cat(
        val("yu_due", "grossdomesticproduct"),
        mult("yu_due", 0.0005),
        when(has("loose") + " " + flag("ratified"), mult("yu_due", 0.60)),
        when(has("state_union"), mult("yu_due", 0.65)),
        "clamp_variable = { var = yu_due min = 0.01 max = 2 }",
        when(
            anyof(flag("withhold"), flag("reluctant")),
            cat(add("yu_arrears", "yu_due"), add("yu_trust", -1)),
            when(
                check("currentMoney", "<", "yu_due"),
                cat(add("yu_arrears", "yu_due"), mark("shortfall")),
                cat(
                    unmark("shortfall"),
                    "subtract_from_variable = { currentMoney = yu_due }",
                    add("YUG.currentMoney", "yu_due"),
                    add("yu_paid", "yu_due"),
                ),
            ),
        ),
    )
    budget.append(
        when(
            member(t),
            scoped(
                t,
                cat(add("YUG.yu_capacity", "grossdomesticproduct"), when("cwic_economy_enabled = yes", due)),
            ),
        )
    )
    # A settlement is charged once, against what is still in federal hands.
    frac = round(shares[t] * 0.70, 3)

    def share(amount, navy, t=t):
        return f"transfer_units_fraction = {{ target = {t} size = {amount} army_ratio = {amount} stockpile_ratio = {min(0.45, round(amount * 1.2, 3))} air_ratio = {round(amount * 0.55, 3)} navy_ratio = {navy} keep_unit_leaders_trigger = {{ OR = {{ has_trait = old_guard {RESERVED} }} }} }}"

    transfer_test = when(
        f"{t} = {{ {anyof(flag('negotiated'), check('yu_defence', '>', 45))} }} "
        + anyof(check(L, "<", 60), f"{t} = {{ {flag('negotiated')} }}"),
        share(frac, 0.3 if t == "CRO" else 0.15 if t == "MNT" else 0),
        share(round(frac * 0.38, 3), 0.08 if t == "CRO" else 0),
    )
    # The middle band rewards consistent funding even without a clean exit.
    funded = check(t + ".yu_paid", ">", 0) + " " + check(t + ".yu_arrears", "<", 0.01)
    compensation = when(
        funded, share(round(frac * 0.75, 3), 0.15 if t == "CRO" else 0), share(round(frac * 0.45, 3), 0)
    )
    assets = when(
        check(C, "<", 25) + " " + no(t + " = { " + flag("negotiated") + " }"), compensation, transfer_test
    )
    finance = when(
        "cwic_economy_enabled = yes",
        cat(
            val("yu_cash_share", "currentMoney"),
            mult("yu_cash_share", frac),
            f"subtract_from_variable = {{ yu_cash_share = {t}.yu_arrears }}",
            when(
                check("yu_cash_share", "<", 0),
                cat(
                    val(t + ".yu_unsettled", "yu_cash_share"),
                    mult(t + ".yu_unsettled", -1),
                    val("yu_cash_share", 0),
                ),
            ),
            "subtract_from_variable = { currentMoney = yu_cash_share }",
            add(t + ".currentMoney", "yu_cash_share"),
            val(t + ".yu_arrears", 0),
        ),
    )
    fx(
        "leave_" + t,
        when(
            member(t),
            cat(
                freed(t),
                assets,
                finance,
                add("global.yu_members", -1),
                add(C, -5),
                "set_global_flag = cwic80_yug_republics",
                scoped(
                    t,
                    cat(
                        unmark("member"),
                        mark("independent"),
                        "drop_cosmetic_tag = yes",
                        unmark("withhold"),
                        when(flag("negotiated"), timed("lease", 90), access("YUG", "no")),
                        unmark("display"),
                        when(
                            "tag = BOS",
                            cat(clear("kar_seat"), when(has("kar_chair"), "YUG = { yu_end_chair = yes }")),
                        ),
                    ),
                ),
                access(t, "no"),
                when(
                    f"{t} = {{ {flag('negotiated')} }}",
                    f"country_event = {{ id = yu.{800 + list(STATES).index(t)} days = 91 }}",
                ),
                "yu_capacity_update = yes",
            ),
        ),
    )
    event(
        800 + list(STATES).index(t),
        "The basing agreement expires",
        f"The temporary rights negotiated with {NAMES[t]} have expired. The remaining detachments need a permanent host.",
        (
            "Withdraw the remaining detachments.",
            when(
                f"country_exists = {t} " + no(member(t)) + " " + t + " = { " + no(flag("lease")) + " }",
                scoped(t, access("YUG", "no")),
            ),
        ),
    )
fx(
    "capacity_update",
    cat(
        val("yu_capacity", "grossdomesticproduct"),
        *(when(member(t), add("yu_capacity", t + ".grossdomesticproduct")) for t in STATES),
    ),
)
fx("budget", cat(val("yu_capacity", "grossdomesticproduct"), *budget))
fx("district", cat(start, "yu_setup_seats = yes", "yu_capacity_update = yes", ev(7)))
event(
    7,
    "The republics take office",
    "The federal government keeps Belgrade and command of the JNA. Each of the six republics now appoints its own government and pays a share of its output into the federal budget. To play a republic, open §YYugoslavia and its successors§! in the Decisions menu within the year, and choose Bosnia before July to see the founding of the SDS.",
    ("Stay in Belgrade for now.", "add_political_power = 25"),
    ("Follow events in Sarajevo.", switch("YUG", "BOS"), 0, "is_ai = no BOS = { is_ai = yes }"),
)
schedule(
    "YUG",
    "1990.1.1",
    "district",
    "yu_district = yes",
    " ".join(
        ["owns_state = 107"]
        + ["NOT = { country_exists = " + t + " }" for t in STATES]
        + [f"owns_state = {i}" for states in STATES.values() for i in states[:1]]
    ),
    90,
)
decision(
    "restore_dues",
    "End the dispute over regional transfers",
    "The assembly stopped its federal dues for three months in protest at the last decade’s cuts. Resume payment now. Instalments already missed stay on the books as arrears.",
    flag("reluctant") + " " + flag("member") + " cwic_economy_enabled = yes",
    cat(unmark("reluctant"), add(C, 2), add("yu_trust", 3)),
    10,
    0,
)
decision(
    "withhold",
    "Suspend federal dues",
    "Withhold contributions for three months. Arrears count against the final settlement.",
    "cwic_economy_enabled = yes " + flag("member") + " " + no(flag("withhold")),
    cat(timed("withhold", 92), add(C, -3)),
    15,
    150,
)
decision(
    "settle",
    "Settle outstanding dues",
    "Send the full balance owed to the federal treasury.",
    flag("member") + " cwic_economy_enabled = yes " + check("yu_arrears", ">", 0),
    cat(
        "subtract_from_variable = { currentMoney = yu_arrears }",
        add("YUG.currentMoney", "yu_arrears"),
        add("yu_paid", "yu_arrears"),
        val("yu_arrears", 0),
        add(C, 2),
    ),
    0,
    90,
    no(check("currentMoney", "<", "yu_arrears")),
)
decision(
    "drill",
    "Call the Territorial Defence staff",
    "Exercises raise Local defence by ten. A republic that leaves without an agreement keeps more federal equipment when its Local defence is high.",
    flag("member") + " " + check("yu_defence", "<", 90),
    cat(add("yu_defence", 10), add(L, -1), "army_experience = 3"),
    20,
    120,
)
decision(
    "advance",
    "Request a development advance",
    "The republic could not meet its dues. Ask the federal treasury for an advance equal to the arrears.",
    flag("shortfall") + " " + flag("member"),
    cat(
        "subtract_from_variable = { YUG.currentMoney = yu_arrears }",
        add("currentMoney", "yu_arrears"),
        unmark("shortfall"),
    ),
    15,
    120,
    no(check("YUG.currentMoney", "<", "yu_arrears")),
)
