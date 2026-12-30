"""Small writers for the repeated Clausewitz structures used by the Yugoslav campaign."""

from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
LOC, FX, TR, EV, DEC, DATES = {}, {}, {}, {}, {}, defaultdict(list)
NAMES = {
    "YUG": "Yugoslavia",
    "SLV": "Slovenia",
    "CRO": "Croatia",
    "BOS": "Bosnia and Herzegovina",
    "SER": "Serbia",
    "MNT": "Montenegro",
    "MAC": "Macedonia",
    "SRP": "Republika Srpska",
    "HRB": "Herzeg-Bosnia",
    "WBH": "Western Bosnia",
    "RSK": "Republic of Serbian Krajina",
    "FBH": "Federation of Bosnia and Herzegovina",
    "KOS": "Kosovo",
}
STATES = {
    "SLV": [102, 1494, 1495, 1673],
    "CRO": [109, 103, 163, 736, 1490, 1491, 1492, 1493, 1669],
    "BOS": [104, 923, 1487, 1488, 1489, 2114, 2115, 2116],
    "SER": [1498, 45, 108, 206, 1065, 1185, 1482, 1496, 1497, 1499, 1500, 1501],
    "MNT": [1485, 105, 1486],
    "MAC": [106, 1483, 1484],
}
ENTRY = {
    "RSK": (1491, 3974),
    "HRB": (1489, 11872),
    "WBH": (2115, 18045),
    "FBH": (1488, 6799),
    "SRP": (923, 9588),
    "KOS": (1065, 6940),
}


def write(path, text, loc=False):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    s = (
        ("\n".join(line.rstrip() for line in text.strip().splitlines()) + "\n")
        .replace("\n", "\r\n")
        .encode("utf-8-sig" if loc else "utf-8")
    )
    if not p.exists() or p.read_bytes() != s:
        p.write_bytes(s)


def loc(k, v):
    assert k not in LOC or LOC[k] == v, k
    LOC[k] = v
    return k


def block(k, body):
    return f"{k} = {{\n" + "\n".join("\t" + line for line in body.strip().splitlines()) + "\n}"


def cat(*lines):
    return "\n".join(x for x in lines if x)


def scoped(tag, body):
    return block(tag, body)


def when(test, yes, no=""):
    return cat(block("if", cat("limit = { " + test + " }", yes)), block("else", no) if no else "")


def fx(k, v):
    assert k not in FX, k
    FX[k] = v


def trig(k, v):
    assert k not in TR, k
    TR[k] = v


def has(k):
    return "has_global_flag = yu_" + k


def setg(k):
    return "set_global_flag = yu_" + k


def clear(k):
    return "clr_global_flag = yu_" + k


def flag(k):
    return "has_country_flag = yu_" + k


def mark(k):
    return "set_country_flag = yu_" + k


def unmark(k):
    return "clr_country_flag = yu_" + k


def timed(k, days):
    return f"set_country_flag = {{ flag = yu_{k} value = 1 days = {days} }}"


def no(test):
    return "NOT = { " + test + " }"


def anyof(*tests):
    return "OR = { " + " ".join(tests) + " }"


def val(k, v):
    return f"set_variable = {{ {k} = {v} }}"


def add(k, v):
    return f"add_to_variable = {{ {k} = {v} }}"


def mult(k, v):
    return f"multiply_variable = {{ {k} = {v} }}"


def check(k, op, n):
    return f"check_variable = {{ {k} {op} {n} }}"


def aft(d):
    return "NOT = { date < " + d + " }"


def ev(n):
    return "country_event = yu." + str(n)


def call(tag, n):
    return f"{tag} = {{ {ev(n)} }}"


def ai(weight):
    # A tuple gives historical and open-game weights. Conditions are mutually exclusive.
    if isinstance(weight, tuple):
        a, b = weight
        return f"ai_chance = {{ factor = {b} modifier = {{ yu_historical = yes factor = {a / b:g} }} }}"
    if isinstance(weight, str):
        return "ai_chance = { " + weight + " }"
    return f"ai_chance = {{ factor = {weight} }}"


def event(n, title, desc, *choices, pic="GFX_report_event_generic_parliament"):
    assert n not in EV, n
    key = "yu." + str(n)
    loc(key + ".t", title)
    loc(key + ".d", desc)
    parts = [
        f"id = {key}",
        f"title = {key}.t",
        f"desc = {key}.d",
        f"picture = {pic}",
        "is_triggered_only = yes",
    ]
    for i, choice in enumerate(choices or [("Continue.", "add_political_power = 5")]):
        name, effect, *opts = choice
        weight = opts[0] if opts else 1
        trigger = opts[1] if len(opts) > 1 else ""
        option = loc(key + "." + chr(97 + i + (i >= 3)), name)
        parts.append(
            block(
                "option",
                cat(
                    f"name = {option}", "trigger = { " + trigger + " }" if trigger else "", ai(weight), effect
                ),
            )
        )
    EV[n] = block("country_event", cat(*parts))


def schedule(tag, d, k, body, test="", days=1):
    dt = date(*map(int, d.split(".")))
    k = k + "_" + str(dt.year)
    end = dt + timedelta(days=days)
    limit = f"{aft(d)} date < {end.year}.{end.month}.{end.day} " + no(flag("seen_" + k)) + " " + test
    DATES[tag, dt.year].append(
        when(limit, cat(mark("seen_" + k), body, 'log = "CWIC-YU|[GetDateText]|[ROOT.GetTag]|' + k + '"'))
    )


def decision(k, title, desc, show, body, cost=0, wait=0, test="", weight=0, icon="generic_decision"):
    key = loc("yu_" + k, title)
    loc(key + "_desc", desc)
    assert key not in DEC
    DEC[key] = block(
        key,
        cat(
            "icon = " + icon,
            block("visible", show),
            block("available", test or "always = yes"),
            "cost = " + str(cost),
            f"days_re_enable = {wait}" if wait else "fire_only_once = yes",
            "ai_will_do = { factor = " + str(weight) + " }",
            block("complete_effect", body),
        ),
    )


PICS = {
    "Radovan Karadžić": "SRP/Radovan_Karadzic",
    "Alija Izetbegović": "BOS/Alija_Izetbegovic",
    "Slobodan Milošević": "SER/Milosevic",
    "Franjo Tuđman": "CRO/Tudman",
}


def leader(name, party="conservative", pic=None):
    ide = {
        "conservative": "conservatism",
        "Social_Democratic": "social_democrat",
        "liberal": "liberalism",
        "socialist": "neocommunism",
        "trotskyism": "titoism",
    }[party]
    portrait = pic or PICS.get(name, "leader_unknown")
    return cat(
        f"set_politics = {{ ruling_party = {party} elections_allowed = no }}",
        f'create_country_leader = {{ name = "{name}" picture = "gfx/leaders/{portrait}.dds" ideology = {ide} }}',
    )


def access(t, enable="yes"):
    return cat(
        *(
            f"diplomatic_relation = {{ country = {t} relation = {kind} active = {enable} }}"
            for kind in ("military_access", "docking_rights")
        )
    )


def transfer(src, dest, ids):
    return cat(
        *(when(f"{i} = {{ is_owned_by = {src} }}", f"{i} = {{ transfer_state_to = {dest} }}") for i in ids)
    )


def focus(t):
    return f"load_focus_tree = {{ tree = yu_{t}_tree keep_completed = yes }}"


def member(t):
    return t + " = { is_subject_of = YUG " + flag("member") + " }"


# Governments that outlast a Bosnian government and can close its war. See yu_war_watch.
WATCH = ("YUG", "SER", "CRO", "BOS", "SRP")


def write_all():
    write("common/scripted_effects/YU_campaign.txt", "\n\n".join(block("yu_" + k, v) for k, v in FX.items()))
    write("common/scripted_triggers/YU_campaign.txt", "\n\n".join(block("yu_" + k, v) for k, v in TR.items()))
    write("events/YU_campaign.txt", "add_namespace = yu\n\n" + "\n\n".join(EV[n] for n in sorted(EV)))
    write("common/decisions/YU_campaign.txt", block("yu_affairs", "\n\n".join(DEC.values())))
    write(
        "common/decisions/categories/YU_campaign.txt",
        block(
            "yu_affairs",
            cat(
                "icon = generic_political_actions",
                "allowed = { always = yes }",
                "visible = { has_global_flag = yu_active has_country_flag = yu_participant }",
                "priority = 100",
            ),
        ),
    )
    loc("yu_affairs", "Yugoslavia and its successors")
    loc(
        "yu_affairs_desc",
        "Federal cohesion  §Y[?global.yu_cohesion|0]§!     Army loyalty  §Y[?global.yu_loyalty|0]§!     Local defence  §Y[?yu_defence|0]§!\\nTrust  §Y[?yu_trust|0]§!     Dues paid  §Y[?yu_paid|2]§!     Arrears  §Y[?yu_arrears|2]§!     Displaced communities  §Y[?yu_displaced|0]§!",
    )
    actions = []
    for tag in NAMES:
        years = []
        for (t, y), effects in sorted(DATES.items()):
            if t != tag:
                continue
            years.append(when(aft(str(y) + ".1.1") + f" date < {y + 1}.1.1", cat(*effects)))
        if years or tag == "YUG":
            pre = (
                when(
                    "cwic_started_from_1980_bookmark = yes date < 1980.2.1 " + no(has("active")),
                    "yu_begin = yes",
                )
                if tag == "YUG"
                else ""
            )
            tick = ""
            if tag == "YUG":
                tick = cat(
                    "yu_chamber_tick = yes",
                    when(has("district") + " " + aft("1992.7.27"), "yu_succession_check = yes"),
                )
            elif tag == "BOS":
                tick = when(has("dayton_offer"), "yu_peace_check = yes")
            elif tag == "SER":
                tick = when(
                    flag("receive_capital") + " owns_state = 107",
                    cat(unmark("receive_capital"), "set_capital = { state = 107 }"),
                )
            if tag in WATCH:
                tick = cat(tick, "yu_war_watch = yes")
            actions.append(
                block(
                    "on_daily_" + tag,
                    block("effect", cat(pre, when(has("active") + " date < 2009.1.1", cat(tick, *years)))),
                )
            )
    actions.append(
        block(
            "on_monthly_YUG", block("effect", when(has("district") + " date < 2009.1.1", "yu_budget = yes"))
        )
    )
    write("common/on_actions/YU_campaign.txt", block("on_actions", "\n\n".join(actions)))
    write(
        "localisation/english/YU_campaign_l_english.yml",
        "l_english:\n"
        + "\n".join(
            " " + k + ':0 "' + v.replace('"', r"\"").replace("\n", r"\n") + '"' for k, v in LOC.items()
        ),
        True,
    )
