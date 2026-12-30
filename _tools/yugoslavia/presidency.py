"""The federal chamber has one persistent record per seat, never one per player."""

from engine import (
    NAMES,
    STATES,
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
    leader,
    loc,
    mark,
    member,
    mult,
    no,
    schedule,
    setg,
    timed,
    val,
    when,
    write,
)

# Seat, name, portrait in the mod, constitutional preference, confidence in the army.
SEATS = [
    ("SER", "Borisav Jović", "Borisav_Jovic", "Centralist", 4),
    ("CRO", "Stjepan Mesić", "Stjepan_Mesic", "Sovereigntist", -5),
    ("SLV", "Janez Drnovšek", "Janez_Drnovsek", "Reformist", -4),
    ("BOS", "Bogić Bogićević", None, "Federalist", -3),
    ("MAC", "Vasil Tupurkovski", None, "Mediator", -2),
    ("MNT", "Nenad Bućin", None, "Centralist", 3),
    ("KOS", "Riza Sapunxhiu", None, "Provincial", 1),
    ("VOJ", "Jugoslav Kostić", None, "Centralist", 4),
]
loc("yu_vote_header", "PRESIDENCY OF YUGOSLAVIA")
loc("yu_lobby_yes", "Support")
loc("yu_lobby_no", "Oppose")
loc("yu_close", "Close")
loc(
    "yu_open_help",
    "Each appeal costs 15 political power. Personal loyalties can outweigh your request. A motion requires five votes.",
)
texts = []


def defined(name, items, default):
    variants = []
    for n, (condition, title) in enumerate(items + [("always = yes", default)]):
        key = loc("yu_" + name + "_" + str(n), title)
        variants.append(block("text", cat("trigger = { " + condition + " }", "localization_key = " + key)))
    texts.append(block("defined_text", cat("name = Yu" + name, *variants)))
    return "[Yu" + name + "]"


def text(k, x, y, w, h, size=16):
    return (
        f'instantTextBoxType = {{ name = "{k}" position = {{ x = {x} y = {y} }} '
        f'font = "hoi_{size}mbs" text = "{k}" maxWidth = {w} maxHeight = {h} format = center }}'
    )


def btn(k, label, x, y):
    return f'buttonType = {{ name = "{k}" position = {{ x = {x} y = {y} }} quadTextureSprite = "GFX_button_94x31" buttonText = "{label}" buttonFont = "hoi_16mbs" }}'


def tile(k, x, y, w, h):
    return f'containerWindowType = {{ name = "{k}" position = {{ x = {x} y = {y} }} size = {{ width = {w} height = {h} }} background = {{ name = "bg" quadTextureSprite = "GFX_tiled_window_small" }} }}'


def pv(t):
    return "global.yu_" + t + "_"


def active(t):
    return (
        member("SER" if t == "VOJ" else t) if t != "KOS" else member("SER") + " " + no(has("kos_government"))
    )


init = [setg("chamber"), val("global.yu_chair", 3)]
opening = [setg("motion"), val("global.yu_days", 14), val("global.yu_yes", 0), val("global.yu_no", 0)]
count = [val("global.yu_yes", 0), val("global.yu_no", 0)]
ui = [
    tile("back", 0, 0, 904, 550),
    text("yu_vote_header", 65, 18, 774, 24, 18),
    btn("exit", "yu_close", 790, 10),
    text("yu_chair_line", 20, 45, 864, 28),
]
effects = ["exit_click = { clr_country_flag = yu_display }"]
conditions = []
gfx = []
chairs = []
for i, (t, name, pic, ide, bias) in enumerate(SEATS, 1):
    p = pv(t)
    title = NAMES.get(t, "Vojvodina")
    init.extend([val(p + "loyalty", bias), val(p + "ties", 0), val(p + "pressure", 0), val(p + "vote", 0)])
    opening.extend([val(p + "vote", 0), val(p + "pressure", 0)])
    # A vacancy cannot erase a ballot. Ineligible or unfilled seats abstain.
    seat_ok = active(t) + " " + no(has(t + "_vacant"))
    score = cat(
        val(p + "score", p + "loyalty"),
        add(p + "score", p + "pressure"),
        add(p + "score", p + "ties"),
        when(
            has("compact_motion"),
            cat(mult(p + "score", -1), add(p + "score", p + "pressure"), add(p + "score", p + "pressure")),
        ),
        when(has("compact_motion") + " " + check("global.yu_cohesion", ">", 60), add(p + "score", 3)),
        when(has("centralized"), add(p + "score", 1)) if t in ("KOS", "VOJ") else "",
        when(check(p + "score", ">", 0), val(p + "vote", 1), val(p + "vote", -1)),
    )
    count.append(when(check(p + "vote", "=", 0) + " " + seat_ok, score))
    count.append(
        when(
            check(p + "vote", ">", 0),
            add("global.yu_yes", 1),
            when(check(p + "vote", "<", 0), add("global.yu_no", 1)),
        )
    )
    x, y = 16 + (i - 1) % 4 * 219, 80 + (i - 1) // 4 * 188
    ui.append(tile("seat_" + t, x, y, 214, 184))
    alt = [(no(active(t)), "Withdrawn"), (has(t + "_vacant"), "Vacant")]
    if t == "BOS":
        alt.append((has("kar_seat"), "R. Karadžić"))
    if t == "MNT":
        alt.append((has("mnt_kostic"), "Branko Kostić"))
    if t == "KOS":
        alt.append((has("kos_bajramovic"), "Sejdo Bajramović"))
    if t == "CRO":
        alt.append(("date < 1990.8.25", "Stipe Šuvar"))
    alt.append((has(t + "_replacement"), "Assembly delegate"))
    person = defined(t + "Name", alt, name)
    chairs.append((check("global.yu_chair", "=", i) + " " + seat_ok, title))
    vote = defined(
        t + "Vote",
        [(check(p + "vote", "=", 1), "§GYes§!"), (check(p + "vote", "=", -1), "§RNo§!")],
        "Pending",
    )
    loc("yu_seat_" + t, "§Y" + ("Bosnia" if t == "BOS" else title) + "§!")
    loc("yu_name_" + t, person)
    loc(
        "yu_pos_" + t,
        defined(
            t + "Position",
            [(has(t + "_replacement"), "Mandated"), (has("kar_seat"), "SDS")]
            if t == "BOS"
            else [(has(t + "_replacement"), "Mandated")],
            ide,
        )
        + "\\nLoyalty [?"
        + p
        + "loyalty|0+]\\nTies [?"
        + p
        + "ties|0+]",
    )
    loc("yu_status_" + t, vote + "   Appeals [?" + p + "pressure|0+]")
    ui.extend(
        [
            text("yu_seat_" + t, x + 2, y + 7, 210, 20),
            text("yu_name_" + t, x + 1, y + 28, 212, 21),
            text("yu_pos_" + t, x + 71, y + 52, 138, 65),
            text("yu_status_" + t, x + 2, y + 118, 210, 21),
        ]
    )
    images = []
    if t == "BOS":
        images.append((has("kar_seat"), "SRP/Radovan_Karadzic"))
    if t == "MNT":
        images.append((has("mnt_kostic"), "YUG/Branko_Kostic"))
    if t == "KOS":
        images.append((has("kos_bajramovic"), "YUG/Sejdo_Bajramovic"))
    if pic:
        images.append(("date > 1990.8.24" if t == "CRO" else "always = yes", "YUG/" + pic))
    for n, (cond, path) in enumerate(images + [("always = yes", "leader_unknown")]):
        k = "yu_pic_" + t + str(n)
        gfx.append(f'spriteType = {{ name = "GFX_{k}" texturefile = "gfx/leaders/{path}.dds" }}')
        ui.append(
            f'iconType = {{ name = "{k}" position = {{ x = {x + 20} y = {y + 48} }} spriteType = "GFX_{k}" scale = 0.26 }}'
        )
        visible = seat_ok + " " + no(has(t + "_replacement")) + " " + cond
        conditions.append(
            block(
                k + "_visible",
                visible
                if n < len(images)
                else no(
                    "AND = { "
                    + seat_ok
                    + " "
                    + no(has(t + "_replacement"))
                    + " "
                    + anyof(*("AND = { " + c + " }" for c, _ in images))
                    + " }"
                )
                if images
                else "always = yes",
            )
        )
    for n, direction in enumerate([1, -1]):
        k = "appeal_" + t + str(n)
        ui.append(btn(k, "yu_lobby_yes" if not n else "yu_lobby_no", x + 10 + 100 * n, y + 141))
        test = f"{has('motion')} {seat_ok} has_political_power > 14 {check(p + 'vote', '=', 0)} {check(p + 'pressure', '<' if not n else '>', 6 * direction)}"
        conditions.append(block(k + "_click_enabled", test))
        effects.append(
            block(
                k + "_click", when(test, cat("add_political_power = -15", add(p + "pressure", direction * 2)))
            )
        )
    home = "SER" if t in ("KOS", "VOJ") else t
    eligible = "tag = " + home + " " + has("chamber") + " " + seat_ok
    decision(
        "recall_" + t,
        "Recall " + title + "’s delegate",
        "The seat is vacant for ten days. The new delegate will follow the assembly’s mandate. A ballot already cast stands.",
        eligible,
        cat(
            setg(t + "_vacant"),
            add("global.yu_cohesion", -2),
            f"country_event = {{ id = yu.{610 + i} days = 10 }}",
            cat(clear("kar_seat"), when(has("kar_chair"), "YUG = { yu_end_chair = yes }"))
            if t == "BOS"
            else "",
            clear("mnt_kostic") if t == "MNT" else "",
            clear("kos_bajramovic") if t == "KOS" else "",
        ),
        50,
        365,
    )
    event(
        610 + i,
        "A new mandate for " + title,
        "The assembly can instruct its incoming representative to defend federal authority or hold out for local powers.",
        (
            "Defend the centre.",
            cat(clear(t + "_vacant"), setg(t + "_replacement"), val(p + "loyalty", 2), val(p + "ties", 0)),
        ),
        (
            "Defend local powers.",
            cat(clear(t + "_vacant"), setg(t + "_replacement"), val(p + "loyalty", -2), val(p + "ties", 0)),
        ),
    )
    decision(
        "talk_" + t,
        "Meet " + title + "’s delegation",
        "Build a lasting relationship with this representative. Better ties increase support for federal authority.",
        has("chamber")
        + " "
        + seat_ok
        + " "
        + anyof("tag = YUG", "tag = " + home, "AND = { tag = BOS " + flag("sds") + " }"),
        add(p + "ties", 1),
        20,
        120,
        check(p + "ties", "<", 3),
    )

chair = defined("Chair", chairs, "Vacant")
question = defined(
    "Question",
    [(has("compact_motion"), "Common budget"), (has("emergency_motion"), "Emergency powers")],
    "No motion",
)
loc(
    "yu_chair_line",
    "Chair  "
    + chair
    + "     /     "
    + question
    + "     /     [?global.yu_days|0] days     /     [?global.yu_yes|0] for   [?global.yu_no|0] against",
)
ui.extend([text("yu_open_help", 26, 469, 852, 40), btn("budget", "yu_table", 407, 506)])
loc("yu_table", "Propose")
conditions.append(
    block(
        "budget_click_enabled",
        "tag = YUG " + no(has("motion")) + " " + no(flag("voted")) + " has_political_power > 24",
    )
)
effects.append(block("budget_click", cat("add_political_power = -25", "yu_start_budget = yes")))
write("interface/YU_presidency.gfx", block("spriteTypes", cat(*gfx)))
write(
    "interface/YU_presidency.gui",
    block(
        "guiTypes",
        block(
            "containerWindowType",
            cat(
                'name = "yu_chamber_window"',
                "orientation = CENTER",
                "position = { x = -452 y = -275 }",
                "size = { width = 904 height = 550 }",
                "moveable = yes",
                *ui,
            ),
        ),
    ),
)
write("common/scripted_localisation/YU_presidency.txt", "\n\n".join(texts))
write(
    "common/scripted_guis/YU_presidency.txt",
    block(
        "scripted_gui",
        block(
            "yu_chamber_gui",
            cat(
                "context_type = player_context",
                'window_name = "yu_chamber_window"',
                block(
                    "visible",
                    has("chamber") + " " + flag("display") + " " + anyof("tag = YUG", flag("member")),
                ),
                block("triggers", cat(*conditions)),
                block("effects", cat(*effects)),
            ),
        ),
    ),
)
decision(
    "chamber",
    "Open the federal Presidency",
    "Review the eight seats. Propose a common budget as the federal government or lobby representatives during a vote.",
    has("chamber") + " is_ai = no " + anyof("tag = YUG", flag("member")) + " " + no(flag("display")),
    mark("display"),
    0,
    1,
)
fx("setup_seats", cat(*init))
fx("open_motion", cat(*opening, timed("voted", 120)))
fx("start_budget", cat(clear("emergency_motion"), setg("compact_motion"), "yu_open_motion = yes"))
result = cat(
    *count,
    clear("motion"),
    when(
        check("global.yu_yes", ">", 4),
        cat(
            add("global.yu_cohesion", 4),
            when(
                has("emergency_motion"),
                cat(setg("emergency"), add("global.yu_loyalty", 12), ev(609)),
                add("global.yu_fund", 3),
            ),
            ev(603),
        ),
        cat(
            add("global.yu_cohesion", -4),
            when(check("global.yu_yes", "=", 4) + " " + check("global.yu_no", "=", 4), setg("deadlock")),
            ev(604),
        ),
    ),
    *[when(member(t), call(t, 605)) for t in STATES],
)
fx("count", when(has("motion"), result))
fx(
    "chamber_tick",
    when(
        has("chamber") + " " + has("motion"),
        cat(add("global.yu_days", -1), when(check("global.yu_days", "<", 1), "yu_count = yes")),
    ),
)
fx(
    "close_chamber",
    cat(
        clear("chamber"),
        clear("motion"),
        clear("emergency_motion"),
        clear("compact_motion"),
        val("global.yu_days", 0),
    ),
)
event(
    609,
    "A mandate from the Presidency",
    "Five delegates have authorized emergency measures. The general staff expects control of federal installations. Republican leaders want a binding deadline before the constitutional talks.",
    (
        "Limit the mandate to federal installations.",
        cat(add("global.yu_cohesion", 4), setg("limited_mandate")),
        (100, 65),
    ),
    (
        "Give the general staff broader authority.",
        cat(
            add("global.yu_cohesion", -9),
            setg("army_mandate"),
            *(
                when(member(t), t + " = { " + cat(add("yu_trust", -10), add("yu_defence", 8)) + " }")
                for t in STATES
            ),
        ),
        (0, 35),
    ),
)
event(
    600,
    "Emergency powers",
    "The generals have asked for exceptional powers. Five members must agree. The delegation from Bosnia has made clear that it will take its own decision.",
    ("Open the chamber.", mark("display"), 0, "is_ai = no"),
    ("Let the representatives deliberate.", "add_political_power = 5"),
)
schedule(
    "YUG",
    "1991.3.1",
    "emergency",
    cat(
        clear("compact_motion"),
        setg("emergency_motion"),
        "yu_open_motion = yes",
        ev(600),
        *(when(member(t), call(t, 600)) for t in STATES),
    ),
    has("chamber"),
)
for i, title in [
    (603, "The Presidency approves the motion"),
    (604, "The Presidency refuses the motion"),
    (605, "The federal vote is in"),
]:
    event(
        i,
        title,
        "[YuQuestion] received [?global.yu_yes|0] votes in favour and [?global.yu_no|0] against. Approval requires five. The Presidency records a single ballot for each seat.",
        ("Read the roll call.", mark("display"), 0, "is_ai = no"),
        ("File the record.", "add_political_power = 3"),
    )
schedule(
    "YUG",
    "1991.3.17",
    "resign",
    cat(setg("MNT_vacant"), setg("KOS_vacant"), ev(606)),
    has("deadlock") + " " + has("chamber"),
)
event(
    606,
    "Resignations after the deadlock",
    "The seats of Montenegro and Kosovo are vacant. New delegates must be named before the talks resume.",
    ("Contact the assemblies.", add("global.yu_loyalty", -5)),
)
schedule(
    "YUG",
    "1991.3.28",
    "successors",
    cat(
        clear("MNT_vacant"),
        clear("KOS_vacant"),
        setg("mnt_kostic"),
        setg("kos_bajramovic"),
        val(pv("MNT") + "loyalty", 4),
        val(pv("KOS") + "loyalty", 4),
    ),
    has("chamber") + " " + has("deadlock"),
)
for y in range(1990, 2002):
    idx = [1, 2, 6, 7, 5, 8, 4, 3][(y - 1990) % 8]
    effects = val("global.yu_chair", idx)
    if y >= 1992:
        # An empty seat cannot take the chair. Find the next sitting representative.
        for step in reversed(range(1, 8)):
            other = [1, 2, 6, 7, 5, 8, 4, 3][(y - 1990 + step) % 8]
            alt_t = SEATS[other - 1][0]
            if step == 7:
                replacement = val("global.yu_chair", 0)
            replacement = when(
                active(alt_t) + " " + no(has(alt_t + "_vacant")), val("global.yu_chair", other), replacement
            )
        this_t = SEATS[idx - 1][0]
        effects = when(active(this_t) + " " + no(has(this_t + "_vacant")), effects, replacement)
    if y == 1991:
        effects = when(
            has("deadlock") + " " + has("exit_plan"),
            cat(val("global.yu_chair", 0), setg("chair_dispute"), ev(607)),
            cat(effects, "promote_character = YUG_stjepan_mesic"),
        )
    if y >= 1992:
        effects = cat(
            effects,
            when(has("kar_chair") + " " + no(check("global.yu_chair", "=", 4)), "yu_end_chair = yes"),
            when(
                has("kar_seat") + " " + check("global.yu_chair", "=", 4) + " " + no(has("kar_chair")),
                cat(leader("Radovan Karadžić"), setg("kar_chair"), call("BOS", 608)),
            ),
        )
    schedule("YUG", str(y) + ".5.15", "rotation", effects, has("chamber"))
fx(
    "end_chair",
    cat(
        clear("kar_chair"),
        "set_politics = { ruling_party = trotskyism } promote_character = YUG_janez_drnovsek",
    ),
)
event(
    607,
    "The chair stands vacant",
    "The Presidency has failed to confirm Mesić as its next chair. Ballots already cast stand. An agreement can restore the rotation before talks resume.",
    ("Seek outside mediation.", add("global.yu_cohesion", -3), (100, 58)),
    (
        "Confirm Mesić at once.",
        cat(clear("chair_dispute"), val("global.yu_chair", 2), "promote_character = YUG_stjepan_mesic"),
        (0, 42),
    ),
)
schedule(
    "YUG",
    "1991.6.30",
    "mesic",
    cat(clear("chair_dispute"), val("global.yu_chair", 2), "promote_character = YUG_stjepan_mesic"),
    has("chair_dispute") + " " + has("chamber"),
)
event(
    608,
    "Bosnia takes the federal chair",
    "The turn has come to the Bosnian representative. Karadžić can put an agreement on the table, but still needs five votes.",
    ("Submit the common budget.", when(no(has("motion")), "YUG = { yu_start_budget = yes }")),
    ("Consult the other delegations first.", add("global.yu_cohesion", 3)),
)
