"""Exercise the actual Finance and Banking actions across two HOI4 restarts.

Inputs are the isolated monthly text saves produced by native_smoke.py and
then phase one. The overlay never changes a player's regular profile.
"""
import argparse
import json
from pathlib import Path
import re
import shutil

from native_smoke import MOD, audit_save, campaign_profile, write


def block(source, key, default=None):
    """Preserve the actual button's script, including its scope and guards."""
    source = re.sub(r"(?m)#.*$", "", source)
    match = re.search(r"(?m)^\s*" + re.escape(key) + r"\s*=\s*\{", source)
    if not match:
        if default is None:
            raise KeyError(key)
        return default
    depth = 1
    for i in range(match.end(), len(source)):
        depth += (source[i] == "{") - (source[i] == "}")
        if not depth:
            return source[match.end():i].strip()
    raise ValueError("Unclosed block " + key)


def button(screen, key):
    name = key if key.startswith("bank_") else "cb_btn_" + key
    if key == "open":
        name = "cwic_bank_screen_open"
    triggers = block(screen, "triggers")
    guards = [block(screen, "visible"), block(triggers, name + "_visible", ""),
              block(triggers, name + "_click_enabled", "")]
    action = block(screen, name + "_click")
    return (f'if = {{ limit = {{ {" ".join(guards)} }} {action} }} '
            f'else = {{ log = "RELOAD_BLOCKED|{name}" }}')


def probe(name, condition):
    return (f'if = {{ limit = {{ {condition} }} log = "RELOAD_TEST|{name}|PASS" }} '
            f'else = {{ log = "RELOAD_TEST|{name}|FAIL" }}')


def trace(name):
    return (f'log = "RELOAD|{name}|[GetDateText]|page=[?cwic_bank_page]|bank=[?cb_pick]'
            '|contracts=[?cb_l_id^num]|commit=[?cb_committed|5]|principal=[?cb_l_principal^0|5]'
            '|term=[?cb_l_term^0]|NPL=[?cb_bad^0|5]|held=[?cb_held^1|5]|draw=[?cb_draw|5]'
            '|rate=[?cb_rate|5]|holdrate=[?cb_hold_rate|5]|expires=[?cb_expiry]'
            '|cash=[?currentMoney|5]|prev=[?cb_last]"')


def steps(year, phase):
    """One action group per day so the running game can also be inspected."""
    chase = 2 if year == 1949 else 35
    common = ("has_country_flag = cwic_cb_active check_variable = { cb_name^num = 5 } "
              f"check_variable = {{ cb_name^1 = {chase} }} check_variable = {{ cb_share^1 = 51 }} "
              "check_variable = { cb_l_id^num = 2 } check_variable = { cb_l_force^1 = 1 } ")
    released = "NOT = { has_country_flag = cb_talks } check_variable = { cb_held^1 = 0 } "
    held = ("has_country_flag = cb_talks check_variable = { cb_held^1 = 97 } "
            "check_variable = { cb_amount = 121 } ")
    booked = ("check_variable = { cb_l_id^num = 3 } check_variable = { cb_l_principal^2 = 97 } "
              "check_variable = { cb_l_public^2 = 24 } check_variable = { cb_l_bank^2 = 1 } ")
    if phase == 1:
        return [
            ("restored", "", common + "check_variable = { cb_l_principal^0 = 88 } "
             "check_variable = { cb_l_principal^1 = 88 } check_variable = { cb_l_term^0 = 22 } "
             "check_variable = { cb_committed = 177.44 } check_variable = { cb_bad^0 = 0.72 } "
             "check_variable = { cb_bad^1 = 0.72 }"),
            ("central", "open", 0), ("sector", "bank_sector", 1),
            ("projects", "bank_projects", 2), ("incoming", "bank_incoming", 3),
            ("offers", "bank_lending a", 5), ("terms", "tab1", 6),
            ("industry", "sites", 13), ("shares", "tab2", 7),
            ("ledger", "tab3 loan", 8), ("purchases", "portfolio", 10),
            ("policy", "tab4", 9), ("rescue", "resolution", 11),
            ("reform", "resmerge", 12), ("history", "historical", 14), ("back", "histback", 12),
            ("cancel", "tab0 a hold cancel", released),
            ("switch", "hold next", released + "check_variable = { cb_pick = 2 }"),
            ("return", "next next next next", "check_variable = { cb_pick = 1 }"),
            ("edit", "tab1 Field1", "check_variable = { cb_amount = 121 } check_variable = { cb_draw = 97 }"),
            ("reserve", "tab0 hold", held + "check_variable = { cb_l_id^num = 2 }"),
            ("close", "bank_close", held + "NOT = { has_country_flag = cwic_bank_screen_open }"),
            ("reopen", "open bank_lending", held + "has_country_flag = cwic_bank_screen_open"),
            ("pending", "tab3", held + "check_variable = { cwic_bank_page = 8 } check_variable = { cb_l_id^num = 2 }"),
        ]
    return [
        ("restored_hold", "", common + held + "check_variable = { cb_partner = 1 } "
         "check_variable = { cb_pick = 1 } check_variable = { cb_expiry > global.num_days } "
         "check_variable = { cb_l_principal^0 = 84 } check_variable = { cb_l_term^0 = 21 }"),
        ("central", "open", 0),
        ("quote", "bank_lending", held + "check_variable = { cb_draw = 97 } check_variable = { cb_public = 24 }"),
        ("terms", "tab1", 6), ("return", "tab0", 5),
        ("accept", "sign", booked + released + "check_variable = { currentMoney = ui_goal }"),
        ("guard", "", booked + released + "check_variable = { currentMoney = ui_goal }"),
        ("ledger", "tab3 loan", 8),
        ("cycle", "next3", booked + "check_variable = { cb_pick = 2 }"),
        ("again", "bank_close open bank_lending tab3", booked + released + "check_variable = { cwic_bank_page = 8 }"),
    ]


def sequence(year, phase):
    gui = MOD / "common/scripted_guis"
    screen = block((gui / "CWIC_Banking_Screen.txt").read_text(encoding="utf-8-sig"), "cwic_banking_screen")
    source = (gui / "Finance_Tab.txt").read_text(encoding="utf-8-sig")
    finance = block(source, "Finance_tab_menu")
    entries = []
    counter = f"ui_phase{phase}"
    for i, (name, keys, condition) in enumerate(steps(year, phase)):
        commands = []
        if i == 0:
            commands += ["clr_country_flag = CWIC_Opening_Gui set_variable = { save_click = 1 }",
                         "close_all_windows = yes", block(source, "finance_tab_open_click")]
        if name == "accept":
            commands.append("set_variable = { ui_goal = currentMoney } subtract_from_variable = { ui_goal = 0.024 }")
        commands.extend(button(finance if k == "open" else screen, k) for k in keys.split())
        if name == "guard":
            # Try the raw action as well as checking the disabled button.
            enabled = block(screen, "cb_btn_sign_click_enabled")
            commands += [probe("sign_disabled", "NOT = { AND = { " + enabled + " } }"),
                         block(screen, "cb_btn_sign_click")]
        if isinstance(condition, int):
            condition = f"check_variable = {{ cwic_bank_page = {condition} }} " + block(screen, "visible")
        commands += [probe(name, condition), trace(name), f"add_to_variable = {{ {counter} = 1 }}"]
        branch = "if" if not i else "else_if"
        entries.append(f"{branch} = {{ limit = {{ check_variable = {{ {counter} = {i} }} }}\n"
                       + "\n".join(commands) + "\n}")
    return ("on_actions = { on_daily_USA = { effect = {\n" + "\n".join(entries)
            + "\nelse = { " + trace("tick") + " }\n} } }")


def build(root, year, phase, source):
    errors = audit_save(source, year, phase - 1)
    if errors:
        raise ValueError(errors[:10])
    script = sequence(year, phase)
    # Keep the same default bookmark as the source profile. Otherwise
    # -continuelastsave loads 1949 history before restoring a 1980 save.
    overlay = campaign_profile(root, year)
    saves = root / "save games"
    saves.mkdir()
    shutil.copyfile(source, saves / "BankStart.hoi4")
    write(root / "continue_game.json", json.dumps(dict(
        filename="BankStart.hoi4", title=f"Bank regression {year}", desc="", date="", is_remote=False)))
    write(overlay / "common/on_actions/cb_ui.txt", script)
    month = (6 if year == 1949 else 2) + phase
    write(overlay / "tests/test_AI.txt",
          f"last_date = {year}.{month}.10\n"
          f"tests = {{ saved_bank_ui = {{ success = {{ date > {year}.{month}.2 }} "
          f"fail = {{ date > {year}.{month}.9 }} }} }}")


def check(root, year, phase):
    log = (root / "logs/game.log").read_text(encoding="utf-8-sig", errors="replace")
    errors = (root / "logs/error.log").read_text(encoding="utf-8-sig", errors="replace")
    expected = re.findall(r"RELOAD_TEST\|(\w+)\|PASS", sequence(year, phase))
    found = re.findall(r"RELOAD_TEST\|(\w+)\|(PASS|FAIL)", log)
    failed = re.findall(r"RELOAD_BLOCKED\|(\w+)", log)
    if found != [(key, "PASS") for key in expected]:
        failed.append(f"Expected {expected}, observed {found}")
    script_errors = [line for line in errors.splitlines() if re.search(
        r"cwic_commercial|cwic_banking_|cb_ui\.txt|\bcb_\w+\b(?!\.hoi4)|cwic_cb_\w+|"
        r"ic_loans_and_interest_rate_effects|finance_tab\.(txt|gui)", line, re.I)]
    print(f"{year} phase {phase}  {len(expected)} expected, {len(found)} observed, "
          f"{len(script_errors)} banking log errors")
    failed.extend(audit_save(root / "save games/autosave.hoi4", year, phase))
    if failed or script_errors:
        for message in failed[:10] + script_errors[:5]:
            print(message)
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--userdir", type=Path, required=True)
    parser.add_argument("--year", type=int, choices=(1949, 1980), required=True)
    parser.add_argument("--phase", type=int, choices=(1, 2), required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--load", type=Path, help="Previous probe's monthly text autosave")
    mode.add_argument("--check", action="store_true", help="Inspect a completed run")
    args = parser.parse_args()
    if args.check:
        check(args.userdir, args.year, args.phase)
    else:
        build(args.userdir.resolve(), args.year, args.phase, args.load)
