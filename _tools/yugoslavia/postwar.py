"""Republican elections, contested mandates and the division of defence duties."""

from engine import (
    add,
    call,
    cat,
    check,
    decision,
    ev,
    event,
    flag,
    fx,
    has,
    leader,
    mark,
    member,
    no,
    schedule,
    setg,
    unmark,
    when,
)

# The Podgorica count affects the common treasury without electing a federal leader.
event(
    310,
    "The Montenegrin runoff",
    "The governing party has split. Momir Bulatović wants a closer partnership with Belgrade. Milo Đukanović wants the republic to negotiate its own economic arrangements. A close count will leave the losing faction in the assembly.",
    ("Confirm Đukanović’s victory.", cat(mark("independent_list"), add("yu_trust", 5)), (100, 55)),
    (
        "Return Bulatović to office.",
        cat(leader("Momir Bulatović", "socialist"), mark("joint_list"), add("global.yu_cohesion", 4)),
        (0, 45),
    ),
)
schedule("MNT", "1997.10.19", "runoff", ev(310), flag("participant"))
event(
    311,
    "A separate negotiating mandate",
    "Podgorica can insist on a review of federal payments. Port access has its own agreement. The cabinet can keep that agreement in force while contesting the budget.",
    (
        "Ask Belgrade to publish its accounts.",
        cat(mark("audit"), when(member("MNT"), call("YUG", 312))),
        (100, 70),
    ),
    ("Accept the existing terms.", cat(add("global.yu_cohesion", 3), add("yu_trust", 3)), (0, 30)),
)
schedule(
    "MNT",
    "1998.1.15",
    "mandate_change",
    cat(leader("Milo Đukanović", "Social_Democratic"), when(member("MNT"), ev(311))),
    flag("independent_list"),
)
event(
    312,
    "Podgorica requests the accounts",
    "The Montenegrin government wants to audit common spending before it votes on the next extraordinary levy. A refusal could delay payments.",
    ("Open the federal accounts.", cat(add("MNT.yu_trust", 6), add("global.yu_cohesion", 2)), (0, 55)),
    (
        "Withhold the military annex.",
        cat(
            add("global.yu_cohesion", -4),
            "MNT = { set_country_flag = { flag = yu_withhold value = 1 days = 90 } }",
        ),
        (100, 45),
    ),
)

# The republican cabinet changes independently of both Serbian and federal Presidents.
event(
    313,
    "A mandate for the Serbian assembly",
    "The Democratic Opposition of Serbia is seeking a parliamentary majority. Control of the ministries will determine whether the new assembly can investigate public contracts and reform the police.",
    ("Recognize the opposition majority.", cat(mark("dos"), add("yu_trust", 7)), (100, 70)),
    ("Negotiate a caretaker coalition.", cat(mark("caretaker"), "add_stability = -0.04"), (0, 30)),
)
schedule("SER", "2000.12.23", "assembly_election", ev(313), flag("participant"))
event(
    314,
    "Đinđić presents his cabinet",
    "Zoran Đinđić is seeking the assembly’s confidence as prime minister. The cabinet can begin with an audit of public enterprises or reopen discussions on the powers of the police.",
    ("Publish the public accounts.", cat(mark("cabinet_audit"), "add_stability = 0.03", add("yu_trust", 4))),
    (
        "Begin with the police ministry.",
        cat(mark("civilian_review"), add("yu_trust", 7), when(has("indictment"), mark("archives"))),
    ),
)
schedule("SER", "2001.1.25", "new_cabinet", cat(mark("djindjic_cabinet"), ev(314)), flag("dos"))

event(
    315,
    "Who governs in Banja Luka?",
    "Nikola Poplašen has challenged Biljana Plavšić for the presidency of Republika Srpska. Whoever holds it must still propose a prime minister the Assembly will accept. A stalemate would delay reconstruction and invite the High Representative to step in.",
    (
        "Give Poplašen the mandate.",
        cat(leader("Nikola Poplašen"), mark("presidential_dispute"), add("global.yu_veto", 1)),
        (100, 60),
    ),
    ("Retain Plavšić and negotiate a coalition.", cat(mark("entity_coalition"), add("yu_trust", 5)), (0, 40)),
)
schedule("SRP", "1998.11.4", "entity_mandate", ev(315), has("dayton") + " " + has("retired"))
decision(
    "resolve_cabinet",
    "Submit an agreed candidate for prime minister",
    "Agree a candidate with the Assembly and end the dispute over appointments before the High Representative steps in.",
    "tag = SRP " + flag("presidential_dispute"),
    cat(
        unmark("presidential_dispute"),
        mark("entity_coalition"),
        when(check("global.yu_veto", ">", 0), add("global.yu_veto", -1)),
        add("yu_trust", 4),
    ),
    35,
)
event(
    316,
    "The High Representative intervenes",
    "The High Representative has removed Nikola Poplašen after the dispute over the appointment of a government. The entity administration continues while the presidency is vacant.",
    (
        "Submit to the decision and convene the Assembly.",
        cat(
            unmark("presidential_dispute"),
            mark("vacancy"),
            leader("Caretaker administration"),
            "add_stability = -0.04",
            when(check("global.yu_veto", ">", 0), add("global.yu_veto", -1)),
        ),
    ),
)
schedule(
    "SRP",
    "1999.3.5",
    "intervention",
    ev(316),
    has("dayton") + " " + has("bonn") + " " + flag("presidential_dispute"),
)
event(
    317,
    "A president for Republika Srpska",
    "The SDS has put forward Mirko Šarović for the presidency of Republika Srpska. Reconstruction claims and control of the police divide the Assembly. The result does not touch the common Presidency in Sarajevo, which has its own mandate.",
    ("Confirm Šarović.", cat(leader("Mirko Šarović"), unmark("vacancy"), add("yu_trust", 3)), (100, 65)),
    (
        "Form a cross-party government.",
        cat(
            leader("Coalition administration", "Social_Democratic"),
            unmark("vacancy"),
            mark("entity_coalition"),
            add("yu_trust", 5),
        ),
        (0, 35),
    ),
)
schedule("SRP", "2000.11.27", "entity_count", ev(317), has("dayton") + " " + has("retired"))

# Preserve existing brigades and templates. Change authority through reciprocal
# access and a joint training decision, never a second split of inherited units.
event(
    318,
    "A common defence establishment",
    "Sarajevo proposes a single defence budget and coordinated training. The entities would keep their formations in place and open their facilities to the common command. Both governments must consent.",
    ("Send the proposal to both entities.", cat(call("FBH", 319), call("SRP", 319)), (100, 80)),
    ("Leave defence to the existing commands.", setg("separate_commands"), (0, 20)),
)
schedule(
    "BOS",
    "2005.10.1",
    "defence_reform",
    ev(318),
    has("dayton") + " " + flag("joint_command") + " country_exists = FBH country_exists = SRP",
)
event(
    319,
    "The entity defence ministry",
    "The common command requests access for joint training. Refusing will preserve the current chain of command and close the proposal for both entities.",
    (
        "Approve the joint arrangements.",
        cat(mark("defence_consent"), "BOS = { yu_defence_check = yes }"),
        (100, 70),
    ),
    ("Keep separate commands.", setg("separate_commands"), (0, 30)),
)
fx(
    "defence_check",
    when(
        has("dayton")
        + " "
        + no(has("common_defence"))
        + " "
        + no(has("separate_commands"))
        + " "
        + " ".join(
            t + " = { " + flag("entity_forces") + " " + flag("defence_consent") + " }" for t in ("FBH", "SRP")
        ),
        cat(
            setg("common_defence"),
            *(
                t + " = { diplomatic_relation = { country = BOS relation = military_access active = yes } }"
                for t in ("FBH", "SRP")
            ),
            add("yu_trust", 5),
        ),
    ),
)
decision(
    "training",
    "Hold joint defence exercises",
    "The common command coordinates training at both entities’ facilities. The formations stay with their commands.",
    "tag = BOS " + has("common_defence") + " country_exists = FBH country_exists = SRP",
    cat(
        "army_experience = 5",
        "FBH = { army_experience = 5 }",
        "SRP = { army_experience = 5 }",
        add("yu_trust", 3),
    ),
    30,
    365,
)
