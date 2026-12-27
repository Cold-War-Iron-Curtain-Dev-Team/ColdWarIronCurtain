"""The people's stories: dated pages about some of the twenty, each with the record's answer and one other.

A page asks what Washington does, never what a firm does. The record's answer changes nothing. The other may change what
the person adds to the board, keep them in the role longer, and lean the forecast by two points. An AI country takes the
record's answer without a page. A page whose moment did not come is passed over.

A page is sent a day after the pulse, so that a crisis that ends in the same pulse is settled when the page is read.

    USA_sv_arc_<id>          0 not yet, -1 waits for an answer, 1 the record's, 2 the other, 3 passed over
    USA_sv_arc_gift_<person> 1 adds a second point, -1 adds none (its point may go to another meter)
"""
import json

from script import (BLOCS, ENABLED, METERS, PATHS, Script, add, block, call, check, clamp, load, no, picture, since, unique,
                    var, when, HERE)

POINTS = 2      # toward a path from the other answer
MOST = 6        # Attention
AFTER = {"jobs": [("date > 1997.9.15 " + no("has_global_flag = cwic_pc_timeline_apple_leap") + " " + check("USA_sv_person_jobs_status", "=", 1),
                   "Came back to Apple and was made its chief executive, for the time being.")]}
METER_WORDS = {"ms": "Microsoft Momentum", "bell": "Bell Labs Momentum", "valley": "Silicon Valley Momentum"}
FIRM_WORDS = dict(bell="The Bell System", ibm="IBM", r128="Route 128", valley="Silicon Valley", ms="Microsoft", japan="Japan Inc.")


def words(meter):
    return METER_WORDS.get(meter, meter.title())


def pages(person=None):
    rows = load("arcs")
    return [row for row in rows if person in (None, row["person"])]


def answered(row, answer=2):
    return check(f"USA_sv_arc_{row['id']}", "=", answer)


def month(day):
    names = "January February March April May June July August September October November December".split()
    year, number, _ = map(int, day.split("."))
    return f"{names[number - 1]} {year}"


# What industry.careers() asks about a person.

def longer(person):
    """Conditions under which a person is still in the role after their time on the record."""
    return [f"AND = {{ {answered(row)} date < {row['other']['until']} }}" for row in pages(person) if "until" in row["other"]]


def secured(person):
    """What frees a person from a shortage of Capital."""
    return [no(answered(row)) for row in pages() if person in row["other"].get("secure", ())]


def gifts(person, meter):
    """Lines for the refresh, once the person's own point is given."""
    status, gift = f"USA_sv_person_{person}_status", f"USA_sv_arc_gift_{person}"
    lines = []
    mine = pages(person)
    if any("gift" in row["other"] for row in mine):
        lines.append(when(check(status, "=", 1), add("USA_sv_people_" + meter, gift)))
    for row in mine:
        other = row["other"]
        if "instead" in other:
            # Only while this page's answer still decides: a later page may have given the person a new one.
            lines.append(when(" ".join([check(status, "=", 1), check(gift, "=", -1), answered(row)]),
                              add("USA_sv_people_" + other["instead"], 1)))
        if other.get("next"):
            lines.append(when(" ".join([check(status, "=", 5), answered(row)]), add("USA_sv_people_" + meter, 1)))
    return lines


def person_words(s, row, people):
    """What the other answer does to the person, as a text key: it depends on what an earlier page has done."""
    person, other = people[row["person"]], row["other"]
    name, meter = person["name"].removesuffix(" Jr.").split()[-1], words(person["meter"])
    before = [page for page in pages(row["person"]) if page["id"] < row["id"] and "gift" in page["other"]]
    moved = [page for page in before if page["other"]["gift"] == 0]
    gift, cases = "USA_sv_arc_gift_" + row["person"], []
    if other.get("gift") == 2:
        text = f"{name} raises the {meter} target by §G2§! instead of 1 while active."
        if any(page["other"]["gift"] == 2 for page in before):
            cases.append((check(gift, "=", 1), f"{name} already raises the {meter} target by 2."))
        cases += [(check(gift, "=", -1) + " " + answered(page), f"{name} raises the {meter} target by §G2§! while active, and no longer the "
                   f"{words(page['other']['instead'])} target.") for page in moved]
    elif other.get("gift") == 0:
        text = f"{name} raises the {words(other['instead'])} target by 1 while active, and no longer the {meter} target."
    elif other.get("next"):
        text = f"{name} raises the {meter} target by 1 while at NeXT."
    elif other.get("secure"):
        text = "A shortage of Capital no longer holds back Noyce, Moore or Grove."
    else:
        def stay(verb):
            return f"{name} {verb} active until {month(other['until'])}"
        day = tuple(map(int, row["date"].split(".")))
        gone = day >= tuple(map(int, person["until"].split(".")))
        text = stay("is again" if gone else "stays") + "."
        if other.get("gift") == 1:
            cases += [(check(gift, "=", -1), stay("is again" if gone else "stays") + f", and raises the {meter} target again instead of the "
                       f"{words(page['other']['instead'])} target.") for page in moved]
    base = f"USA_sv_arc_{row['id']}_does"
    if not cases:
        return text
    s.selector(base, [(condition, s.label(f"{base}_{number}", said)) for number, (condition, said) in enumerate(cases, 1)],
               s.label(base + "_0", text))
    return f"[{base}]"


def tooltip(s, row, people):
    other, parts = row["other"], []
    if other.get("attention"):
        parts.append(f"Takes §Y{other['attention']}§! Attention.")
    parts.append(person_words(s, row, people))
    for bloc, amount in other.get("standing", {}).items():
        parts.append(f"{FIRM_WORDS[bloc]} {'gains' if amount > 0 else 'loses'} {abs(amount)} Standing.")
    parts.append(f"The forecast leans toward {path_names()[other['path']]}.")
    return " ".join(parts)


def path_names():
    return {row["key"]: row["name"] for row in json.loads((HERE.parent / "paths.json").read_text(encoding="utf-8"))["paths"]}


def checked(rows, people):
    unique(rows, "id", len(rows))
    for row in rows:
        other, where = row["other"], f"story page {row['id']}"
        assert row["source"].startswith("https://") and row["note"], where
        assert row["person"] in people and other["path"] in PATHS and other["path"] != "rust", where
        assert set(row["record"]) == {"text", "line"}, where + ": the record's answer changes nothing"
        assert set(other) <= {"text", "line", "attention", "standing", "gift", "instead", "until", "next", "secure", "path"}, where
        assert set(other) & {"gift", "until", "next", "secure"}, where + ": the other answer must change the person"
        assert other.get("gift") in (None, 0, 1, 2) and ("instead" in other) == (other.get("gift") == 0), where
        assert other.get("instead", "bell") in METERS and set(other.get("standing", {})) <= set(BLOCS), where
        assert ("{fate}" in row["desc"]) == ("fate" in row), where
    for person in {row["person"] for row in rows}:
        dates = [tuple(map(int, row["date"].split("."))) for row in rows if row["person"] == person]
        assert dates == sorted(dates), person + ": pages in order of date"
    return rows


def answer(s, row, number):
    """What an answer does, once. The refresh at the end shows it on the card at once."""
    name, value, other = f"USA_sv_arc_{row['id']}_answer_{number}", f"USA_sv_arc_{row['id']}", row["other"]
    lines = [var(value, number)]
    if number == 2:
        if other.get("attention"):
            lines += [add("USA_sv_attention", -other["attention"]), clamp("USA_sv_attention", 0, MOST)]
        if "gift" in other:
            lines.append(var("USA_sv_arc_gift_" + row["person"], other["gift"] - 1))
        lines.append(add("USA_sv_ext_path_" + other["path"], POINTS))
        if other.get("standing"):
            lines += [add("USA_sv_stand_" + bloc, amount) for bloc, amount in other["standing"].items()] + [call("USA_sv_bloc_states")]
        lines += [call("USA_sv_refresh_people"), call("USA_sv_sync")]
    s.effect(name, when(ENABLED + " " + check(value, "=", -1), *lines))
    return call(name)


def generate():
    s = Script("stories")
    people = {row["id"]: row for row in load("people")}
    rows = checked(load("arcs"), people)
    s.events.append("add_namespace = USA_SVH")
    seed, pulse = [], []
    for row in rows:
        value, event = f"USA_sv_arc_{row['id']}", f"USA_SVH.{row['id']}"
        first, second = answer(s, row, 1), answer(s, row, 2)
        seed.append(when("date > " + row["date"], var(value, 1)))
        pulse += ["# " + people[row["person"]]["name"] + ". " + row["note"] + " " + row["source"],
                  when(since(row["date"]) + " " + check(value, "=", 0),
                       var(value, -1),
                       "needs" in row and when(no("AND = { " + row["needs"] + " }"), var(value, 3)),
                       when(check(value, "=", -1) + " is_ai = no", f"country_event = {{ id = {event} days = 1 }}"),
                       when(check(value, "=", -1) + " is_ai = yes", first))]
        desc = row["desc"]
        if "fate" in row:
            s.selector(value + "_fate", [(condition, s.label(f"{value}_fate_{number}", text))
                                         for number, (condition, text) in enumerate(row["fate"], 1)],
                       s.label(value + "_fate_0", row["fate_else"]))
            desc = desc.replace("{fate}", f"[{value}_fate]")
        s.label(event + ".t", row["title"])
        s.label(event + ".d", desc)
        options = []
        for letter, kind, action in (("a", "record", first), ("b", "other", second)):
            name = s.label(f"{event}.{letter}", row[kind]["text"])
            tip = s.label(name + "_tt", "Nothing changes." if kind == "record" else tooltip(s, row, people))
            cost = row[kind].get("attention", 0)
            s.label(f"{value}_line_{letter}", row[kind]["line"])
            options.append(block("option", "name = " + name,
                                 cost and "trigger = { " + check("USA_sv_attention", ">", cost - 1) + " }",
                                 "ai_chance = { base = " + ("100" if letter == "a" else "0") + " }",
                                 "custom_effect_tooltip = " + tip, block("hidden_effect", action)))
        s.events.append("# " + row["note"] + "\n# " + row["source"] + "\n" +
                        block("country_event", "id = " + event, "title = " + event + ".t", "desc = " + event + ".d",
                              "picture = " + picture(event, "laboratory"), "is_triggered_only = yes",
                              "trigger = { " + ENABLED + " " + check(value, "=", -1) + " }", *options))
    for key, person in people.items():
        base, mine = "USA_sv_person_" + key, pages(key)
        after = [(condition, s.label(f"USA_sv_arc_after_{key}_{number}", text))
                 for number, (condition, text) in enumerate(AFTER.get(key, []), 1)]
        # The card tells the last thing that happened. Before the first page it tells what the person is after.
        latest = [(answered(row, number), f"USA_sv_arc_{row['id']}_line_{letter}")
                  for row in reversed(mine) for number, letter in ((2, "b"), (1, "a"))]
        s.selector(base + "_line", after + latest, base + "_agenda")
        meter, effects = words(person["meter"]), []
        for row in mine:
            other = row["other"]
            if other.get("next"):
                effects.append((check(base + "_status", "=", 5) + " " + answered(row),
                                s.label(f"{base}_effect_next", f"At NeXT, raises the {meter} target by 1.")))
            if other.get("gift") == 0:
                effects.append((check("USA_sv_arc_gift_" + key, "=", -1) + " " + answered(row),
                                s.label(f"{base}_effect_{row['id']}", f"While active, raises the {words(other['instead'])} target by 1.")))
        if any(row["other"].get("gift") == 2 for row in mine):
            effects.append((check("USA_sv_arc_gift_" + key, "=", 1),
                            s.label(base + "_effect_2", f"While active, raises the {meter} target by 2.")))
        s.selector(base + "_effect_now", effects, base + "_effect")
    s.effect("USA_sv_stories_init", when(ENABLED + " " + no("has_country_flag = USA_sv_stories_ready"),
                                         "set_country_flag = USA_sv_stories_ready",
                                         "# What lies behind a late bookmark, or a campaign begun before the stories, went as on the record.",
                                         *[var("USA_sv_arc_gift_" + person, 0)
                                           for person in dict.fromkeys(row["person"] for row in rows if "gift" in row["other"])],
                                         *seed))
    s.effect("USA_sv_stories", when(ENABLED + " date < 2005.1.1", *pulse))
    return s.files()
