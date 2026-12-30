"""Observational HOI4 checks for a new, unaccelerated 1980 campaign through 2008.

The overlay only reads game state and emits log markers. No choices or transfer
effects are called here. A failed checkpoint must never end the campaign early.
"""

import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from engine import STATES, aft, block, cat, check, flag, has, member, no, when

HERE = Path(__file__).resolve().parent
OBS = HERE.parent / "observer_1980"
sys.path.insert(0, str(OBS))
from native_tests import DATES, trigger

END = date(2008, 12, 31)
LIVE = "cwic_started_from_1980_bookmark = yes is_historical_focus_on = yes yu_historical = yes NOT = { any_country = { is_ai = no } }"


def checks():
    rows = defaultdict(list)

    def record(iso, key, condition):
        rows[date.fromisoformat(iso)].append((key, condition))

    record(
        "1980-01-02",
        "start",
        LIVE + " " + has("active") + " YUG = { owns_state = 107 has_focus_tree = yu_YUG_tree }",
    )
    record("1980-05-20", "succession", "YUG = { has_country_flag = tito_dead }")
    for year in range(1981, 1990):
        record(
            f"{year}-12-20",
            f"chair_{year}",
            "YUG = { " + flag("seen_chair_" + str(year)) + " owns_state = 107 }",
        )
    record(
        "1990-01-08",
        "district",
        has("chamber") + " YUG = { owns_state = 107 } " + check("global.yu_members", "=", 6),
    )
    for tag, states in STATES.items():
        record(
            "1990-01-08",
            "republic_" + tag,
            member(tag)
            + " "
            + tag
            + " = { has_focus_tree = yu_"
            + tag
            + "_tree "
            + " ".join(f"owns_state = {i}" for i in states)
            + " }",
        )
        poll = "election" if tag == "BOS" else "poll"
        record("1991-01-15", "election_" + tag, tag + " = { " + flag("seen_" + poll + "_1990") + " }")
    record("1990-07-25", "sds", "BOS = { " + flag("seen_sds_1990") + " }")
    record(
        "1991-03-16",
        "four_to_four",
        has("deadlock") + " " + check("global.yu_yes", "=", 4) + " " + check("global.yu_no", "=", 4),
    )
    record("1991-07-20", "brioni", has("brioni") + " SLV = { is_subject = no }")
    record("1991-09-01", "knin", "RSK = { owns_state = 1491 } CRO = { is_subject = no }")
    record("1991-10-05", "skopje", "MAC = { is_subject = no owns_state = 106 }")
    record(
        "1992-06-01",
        "federal_charter",
        has("fry")
        + " "
        + no(has("chamber"))
        + " "
        + member("SER")
        + " "
        + member("MNT")
        + " YUG = { owns_state = 107 }",
    )
    record(
        "1992-06-01",
        "bosnian_war",
        has("bos_war") + " BOS = { owns_state = 104 has_war_with = SRP } SRP = { owns_state = 923 }",
    )
    record("1993-05-30", "assembly_vote", has("plan_rejected"))
    record(
        "1993-10-15",
        "governments",
        "HRB = { owns_state = 1489 } WBH = { owns_state = 2115 } BOS = { owns_state = 2114 } SRP = { owns_state = 923 }",
    )
    record(
        "1994-05-01",
        "washington",
        has("washington") + " FBH = { is_subject_of = BOS } NOT = { country_exists = HRB }",
    )
    record("1995-08-01", "srebrenica", has("srebrenica"))
    record("1995-08-01", "indictment", has("indictment"))
    record("1995-10-01", "knin_return", "CRO = { owns_state = 1491 } NOT = { country_exists = RSK }")
    record(
        "1996-01-15",
        "dayton",
        has("dayton")
        + " BOS = { owns_state = 104 NOT = { has_war_with = SRP } } FBH = { is_subject_of = BOS } SRP = { is_subject_of = BOS }",
    )
    record("1996-08-30", "retirement", has("retired"))
    record("1998-02-01", "oversight", has("bonn"))
    record("1998-04-05", "kosovo_crisis", has("kos_war"))
    record("1999-07-01", "unmik", has("kos_government") + " KOS = { owns_state = 1065 owns_state = 1482 }")
    record("2000-11-20", "belgrade", has("transition"))
    record("2001-02-12", "cabinet", "SER = { " + flag("djindjic_cabinet") + " }")
    record("2001-09-30", "ohrid", has("ohrid"))
    record("2003-03-15", "state_union", has("state_union") + " " + member("SER") + " " + member("MNT"))
    record("2005-11-20", "defence", has("common_defence"))
    record(
        "2006-06-02", "pre_separation", "YUG = { owns_state = 107 } " + member("SER") + " " + member("MNT")
    )
    record(
        "2006-06-20",
        "separation",
        has("separated")
        + " NOT = { country_exists = YUG } SER = { owns_state = 107 is_subject = no } MNT = { is_subject = no }",
    )
    record("2008-03-20", "declaration", has("kos_declared"))
    record("2008-08-31", "custody", has("custody"))
    record("2008-12-31", "end_observer", LIVE)
    record(
        "2008-12-31",
        "successors",
        " ".join(f"country_exists = {t}" for t in [*STATES, "FBH", "SRP", "KOS"])
        + " NOT = { country_exists = YUG }",
    )
    with (OBS / "checkpoints.csv").open(encoding="utf-8-sig") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            # Match the existing world observer's dates. Log separate results
            # for each row so a single wrong leader cannot mask ownership errors.
            for iso in DATES:
                if row["from"] <= iso <= row["through"]:
                    record(iso, f"world_{i}_{row['tag']}_{row['kind']}", trigger(row))
    return rows


def stamp(day):
    return f"{day.year}.{day.month}.{day.day}"


def observe():
    years = defaultdict(list)
    for day, tests in sorted(checks().items()):
        logs = []
        for key, condition in tests:
            marker = f"YU_HIST|{day.isoformat()}|{key}|"
            logs.append(when(condition, f'log = "{marker}PASS"', f'log = "{marker}FAIL"'))
        if day == END:
            logs.append('log = "YU_HIST|FINISH|2008-12-31"')
        # Guard with a real game date. HOI4 uses a 365-day calendar.
        nxt = date.fromordinal(day.toordinal() + 1)
        years[day.year].append(when(aft(stamp(day)) + " date < " + stamp(nxt), cat(*logs)))
    dates = cat(*(when(aft(f"{y}.1.1") + f" date < {y + 1}.1.1", cat(*lines)) for y, lines in years.items()))
    clock = when("date < 1980.1.12", 'log = "YU_HIST|DAY|[GetDateText]"')
    monitor = block("on_daily_USA", block("effect", cat(clock, dates)))
    monthly = block(
        "on_monthly_USA",
        block(
            "effect",
            cat(
                'log = "YU_HIST|MONTH|[GetDateText]"',
                when(no("AND = { " + LIVE + " }"), 'log = "YU_HIST|INVALID_OBSERVER|[GetDateText]"'),
            ),
        ),
    )
    return block("on_actions", cat(monitor, monthly)) + "\n"


def install_observer(dest: Path, overlay: Path):
    (dest / "gameplaysettings.txt").write_text(
        'gameplaysettings={ difficulty="normal" ironman=0 historical=1 }\n', encoding="utf-8"
    )
    (overlay / "common/on_actions/yu_observe.txt").write_text(observe(), encoding="utf-8")
    # Don't make the first historical mismatch end this diagnostic.
    (overlay / "tests/test_AI.txt").write_text(
        "last_date = 2009.1.4\ntests = { yu_historical_end = { success = { NOT = { date < 2009.1.1 } } fail = { date > 2009.1.2 } } }\n",
        encoding="utf-8",
    )
    with (dest / "expected.csv").open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream)
        out.writerow(["date", "key", "condition"])
        for day, items in sorted(checks().items()):
            for key, test in items:
                out.writerow([day.isoformat(), key, test])
