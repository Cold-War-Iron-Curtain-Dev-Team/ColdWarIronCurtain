"""Create a private hands-off overlay. Does not change the installed game or player settings."""

import json
import re
from collections import defaultdict
from pathlib import Path

from engine import ROOT, STATES, aft, block, cat, member, when


def render(compact=False):
    days = defaultdict(list)

    def act(day, *scripts):
        days[day].extend(scripts)

    def probe(day, label, check):
        act(day, when(check, 'log = "YU_TEST|' + label + '|PASS"', 'log = "YU_TEST|' + label + '|FAIL"'))

    probe(2, "start", "cwic_started_from_1980_bookmark = yes has_global_flag = yu_active")
    act(3, "YUG = { yu_district = yes }")
    probe(4, "republics", "YUG = { owns_state = 107 } " + " ".join(member(t) for t in STATES))
    probe(
        4,
        "land",
        "BOS = { owns_state = 2114 owns_state = 2115 owns_state = 2116 } SER = { owns_state = 1498 owns_state = 1065 } SLV = { owns_state = 1673 }",
    )
    act(
        5,
        "YUG = { yu_budget = yes set_global_flag = yu_emergency_motion yu_open_motion = yes yu_count = yes }",
    )
    probe(6, "deadlock", "check_variable = { global.yu_yes = 4 } check_variable = { global.yu_no = 4 }")
    act(6, "YUG = { yu_open_motion = yes set_variable = { global.yu_BOS_pressure = 4 } yu_count = yes }")
    probe(7, "fifth_vote", "has_global_flag = yu_emergency check_variable = { global.yu_yes = 5 }")
    act(7, "YUG = { yu_leave_SLV = yes yu_leave_CRO = yes yu_leave_MAC = yes yu_leave_BOS = yes }")
    probe(
        8,
        "withdrawals",
        "check_variable = { global.yu_members = 2 } CRO = { is_subject = no } BOS = { is_subject = no }",
    )
    probe(8, "timed_choice", "YUG = { has_country_flag = yu_choice }")
    act(8, "YUG = { yu_fry = yes }")
    probe(
        9,
        "three_seats",
        "has_global_flag = yu_fry NOT = { has_global_flag = yu_chamber } "
        + member("SER")
        + " "
        + member("MNT"),
    )
    act(9, "BOS = { yu_form_SRP = yes yu_form_HRB = yes yu_form_WBH = yes } CRO = { yu_form_RSK = yes }")
    probe(
        10,
        "enclaves",
        "BOS = { owns_state = 104 owns_state = 2114 } SRP = { owns_state = 923 } HRB = { owns_state = 1489 } WBH = { owns_state = 2115 } RSK = { owns_state = 1491 }",
    )
    act(10, "BOS = { yu_washington = yes }")
    act(13, 'log = "YU_TEST|begin_dayton"', "BOS = { yu_dayton = yes }")
    act(15, 'log = "YU_TEST|begin_kosovo"', "SER = { yu_form_KOS = yes }")
    probe(
        14,
        "dayton",
        "has_global_flag = yu_dayton BOS = { owns_state = 104 } SRP = { is_subject_of = BOS } FBH = { is_subject_of = BOS }",
    )
    probe(17, "kosovo", "KOS = { owns_state = 1065 owns_state = 1482 }")
    act(
        17,
        'log = "YU_TEST|begin_withdrawal"',
        "MNT = { set_country_flag = yu_negotiated } YUG = { yu_leave_MNT = yes set_global_flag = yu_closing }",
    )
    act(18, "YUG = { yu_succession_check = yes }")
    probe(
        18,
        "release",
        "YUG = { owns_state = 107 has_country_flag = yu_ending } SER = { is_subject_of = YUG } MNT = { is_subject = no }",
    )
    probe(
        19,
        "interval",
        "YUG = { owns_state = 107 has_country_flag = yu_ending } SER = { is_subject_of = YUG }",
    )
    for day in (19, 20, 21):
        act(day, "if = { limit = { country_exists = YUG } YUG = { yu_succession_check = yes } }")
    probe(
        22,
        "separation",
        "SER = { owns_state = 107 is_subject = no } MNT = { is_subject = no } NOT = { country_exists = YUG }",
    )
    act(22, 'log = "YU_TEST|END"')
    if compact:
        # Preserve script order and give AI handovers at least one daily tick.
        groups = ((2, 3, 4, 5, 6, 7), (8, 9, 10), (13,), (14, 15), (17,), (18,), (19,), (20,), (21,), (22,))
        days = {i: [line for day in group for line in days[day]] for i, group in enumerate(groups, 2)}
    return block(
        "on_actions",
        block(
            "on_daily_USA",
            block(
                "effect",
                cat(
                    *(
                        when(aft(f"1980.1.{day}") + f" date < 1980.1.{day + 1}", cat(*lines))
                        for day, lines in sorted(days.items())
                    )
                ),
            ),
        ),
    )


def profile(dest, compact=False, historical=False):
    dest.mkdir(parents=True, exist_ok=False)
    mod = dest / "mod"
    overlay = mod / "yutest"
    for d in ("common/on_actions", "common/bookmarks", "common/defines", "tests"):
        (overlay / d).mkdir(parents=True)
    source = (ROOT.parent / "Cold_War_Iron_Curtain.mod").read_text(encoding="utf-8-sig")
    (mod / "yu.mod").write_text(
        re.sub("(?m)^path=.*$", f'path="{ROOT.as_posix()}"', source), encoding="utf-8"
    )
    (mod / "yutest.mod").write_text(
        'name="YU isolated check"\npath="'
        + overlay.as_posix()
        + '"\ndependencies={ "Cold War Iron Curtain Dev Build" }\nreplace_path="common/bookmarks"\nreplace_path="tests"\n',
        encoding="utf-8",
    )
    (dest / "dlc_load.json").write_text(
        json.dumps({"disabled_dlcs": [], "enabled_mods": ["mod/yu.mod", "mod/yutest.mod"]})
    )
    (dest / "settings.txt").write_text(
        'graphics={ size={ x=1280 y=720 } fullScreen=no borderless=no vsync=no multi_sampling=0 maxanisotropy=0 } \nmaster_volume=0.000000\nmusic_volume=0.000000\nautosave="YEARLY"\nsave_as_binary=no\nsave_career_to_cloud=no\nmapRenderingOptions={ draw_trees=no draw_buildings=no draw_shadows=no draw_units=no draw_weather_effects=no draw_postfx=no draw_water_reflections=no high_gfx_shaders=no texture_quality=2 }\n'
    )
    # Hands-off starts can use the slowest speed despite -start_speed. Only
    # remove the real-time delay in this private profile. All ticks still run.
    (overlay / "common/defines/zzz_yu.lua").write_text(
        'NDefines.NGame.START_DATE = "1980.1.1.12"\n'
        "NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n"
    )
    (overlay / "common/bookmarks/1980.txt").write_text(
        (ROOT / "common/bookmarks/1980.txt")
        .read_text(encoding="utf-8-sig")
        .replace('default_country = "USA"', 'default_country = "USA"\n\t\tdefault = yes'),
        encoding="utf-8",
    )
    if historical:
        from historical import install_observer

        install_observer(dest, overlay)
        return
    (overlay / "common/on_actions/yu_test.txt").write_text(render(compact), encoding="utf-8")
    (overlay / "tests/test_AI.txt").write_text(
        "last_date = 1980.1.26\ntests = { yu_end = { success = { NOT = { date < 1980.1.23 } SER = { owns_state = 107 } } fail = { date > 1980.1.25 } } }\n"
    )


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--compact", action="store_true", help="Accelerated succession and front regression")
    mode.add_argument("--historical", action="store_true", help="Chronological 1980–2008, observation only")
    args = cli.parse_args()
    profile(args.destination.resolve(), args.compact, args.historical)
