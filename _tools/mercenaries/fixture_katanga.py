"""Write the game check of the engine under the Katanga scenes: a test mod that needs no click.

    python -B _tools/mercenaries/fixture_katanga.py

Not part of the mod. It depends on the isolated copy of CWIC (see fixture.py). On the first day
of a new game, in the United States' daily on_action, it makes Katanga as congo.3 does (the four
states, the flag of the secession), puts it at war with a country that cannot reach it, and then
runs in Katanga's scope what the scenes' answers run, taken from the generated events themselves:

  the three officers recruited in the history file, a command given and taken back;
  scene 45's first answer (the February stage: the firm engaged, the named battalion, its captain);
  scene 46's second answer (the ore of state 1430 before and after);
  scene 47's first answer (the contract ended, the battalion and every command gone).

It writes one line a check to game.log, each starting CWIC_MERCFX|kat, and prints pages 45 to 47
as the game reads them for Katanga (title, text with the varying paragraph and the live figures,
answers, tooltips). The first day is complete at the line CWIC_MERCFX|kat_day1.

The mercenary scripts believe it is 15 November 1962 (every test of the date is answered for
that day), so a game left running reaches the real monthly call on 1 February: scene 46 is then
sent to Katanga for the 28th, and its pages log their arrival and the answer taken. The same
pulse logs how the engine answers "date > D" on day D itself. Console events for a run with
clicks: cwic_run.1 (the February offer, for the country played), cwic_run.2 (the state of things).
Enable mod/CWIC_Merc_Base.mod and mod/CWIC_Merc_Katanga.mod; system.log must say
"Active Mod Count: 2".
"""
import re

from fixture import COPY, COPY_NAME, MOD, PROFILE, TAG, effect, flags, put, say, scope, snap, yes
from fixture_papers import frozen, indent, number

TARGET = COPY.parent / "merc-katanga"
TODAY = "1962.11.15"
PEOPLE = ("trinquier", "faulques", "schramme")
PAGES = (45, 145, 46, 146, 47, 147)
SCENES = (MOD / "events/CWIC_Mercenaries_scenes.txt").read_text(encoding="utf-8-sig")
OFFER = put(cm_case=2, cm_job=10, cm_grade=3, cm_unit=1, cm_garrison=0, cm_offer=45, cm_stage_id=201)


def block(n):
    """Event n as the generated file has it."""
    start = SCENES.index(f"\tid = cwic_merc.{n}\n")
    end = SCENES.find("\ncountry_event = {", start)
    return SCENES[start:end if end > 0 else len(SCENES)]


def answer(n, letter):
    """What an answer does, without its label, its tooltip, its weight and any event it sends."""
    text = block(n)
    start = text.index(f"\t\tname = cwic_merc.{n}.{letter}\n")
    body = text[start:text.index("\n\t}\n", start)].splitlines()[1:]
    kept, depth = [], 0
    for line in body:
        line = line.strip()
        if depth == 0 and line.startswith(("custom_effect_tooltip", "ai_chance", "country_event", "trigger =")):
            continue
        if depth == 0 and line == "hidden_effect = {":
            depth = 1
            continue
        if depth:
            depth += line.count("{") - line.count("}")
            if depth == 0:
                continue
        kept.append(line)
    assert kept, (n, letter)
    return "\n".join(kept)


def texts():
    """Scripted texts that read each page's title, text, answers and tooltips."""
    out, lines = [], {}
    for n in PAGES:
        text = block(n)
        keys = dict(t=re.search(r"\ttitle = (\S+)\n", text).group(1), d=re.search(r"\tdesc = (\S+)\n", text).group(1))
        names = re.findall(r"\t\tname = (\S+)\n", text)
        tips = re.findall(r"custom_effect_tooltip = (\S+)", text)
        for k, key in enumerate(names):
            keys[f"o{k}"] = key
        for k, key in enumerate(tips):
            keys[f"p{k}"] = key
        for short, key in keys.items():
            out.append(f"defined_text = {{\n\tname = kat_{short}_{n}\n\ttext = {{ localization_key = {key} }}\n}}\n")
        lines[n] = (f"[kat_t_{n}]|[kat_d_{n}]|ANSWERS: " + " / ".join(f"[kat_o{k}_{n}]" for k in range(len(names))) +
                    "|TIPS: " + " / ".join(f"[kat_p{k}_{n}]" for k in range(len(tips))))
    return "".join(out), lines


SCRIPTED, LINES = texts()


def page(n, label):
    return f'log = "{TAG}|kat_page|{n}|{label}|[THIS.GetTag]|{LINES[n]}"'


def roles(label):
    """Who holds a command: three ways of asking, the flag the scripts keep, and the count."""
    return "\n".join([
        flags(f"kat_roles_{label}",
              **{f"{p}_role": f"any_character = {{ is_character = KAG_cm_{p} is_corps_commander = yes }}" for p in PEOPLE},
              **{f"{p}_army": f"any_army_leader = {{ is_character = KAG_cm_{p} }}" for p in PEOPLE},
              **{f"{p}_flag": f"has_country_flag = cm_lead_{p}" for p in PEOPLE}),
        flags(f"kat_roles_scope_{label}", **{p: f"KAG_cm_{p} = {{ is_corps_commander = yes }}" for p in PEOPLE}),
        snap(f"kat_count_{label}", leaders="army_leaders^num", divisions="num_divisions")])


def ore(label):
    return "\n".join([
        "1430 = {\n\tset_variable = { global.kat_cr = resource@chromium }\n"
        "\tset_variable = { global.kat_al = resource@aluminium }\n\tset_variable = { global.kat_st = resource@steel }\n}",
        f'log = "{TAG}|kat_ore_{label}|chromium=[?global.kat_cr|1]|aluminium=[?global.kat_al|1]|steel=[?global.kat_st|1]"'])


CONTRACT = dict(phase="cm_phase", case="cm_case", job="cm_job", grade="cm_grade", unit="cm_unit", vendor="cm_vendor",
                days="cm_days", term="cm_term", quote="cm_quote", money="currentMoney", divisions="num_divisions",
                leaders="army_leaders^num")
TEMPLATE = 'has_template = "CWIC - Contract Mobile"'

KATANGA = [
    flags("kat_people", **{p: f"has_character = KAG_cm_{p}" for p in PEOPLE}),
    "if = {\n\tlimit = { has_war = no }\n\tdeclare_war_on = { target = NEP type = annex_everything }\n}",
    yes("setup"), put(currentMoney=5000), "add_political_power = 500",
    flags("kat_state", exists="exists = yes", war="has_war = yes", eligible=yes("eligible"),
          seceded="has_global_flag = katanga_seceded", ai="is_ai = yes"),

    # A command given and taken back.
    roles("none"),
    yes("lead_trinquier"), yes("lead_faulques"), roles("led"),
    yes("unlead_trinquier"), yes("unlead_faulques"), roles("unled"),

    # Scene 45, as the campaign offers it in February 1962, and its first answer.
    OFFER, yes("quote"),
    flags("kat_offer", afford=yes("can_afford_contract"), valid=yes("job_valid"), case_valid=yes("case_valid"),
          garrison=yes("garrison")),
    snap("kat_offered", **CONTRACT),
    page(45, "offered"), page(145, "offered"),
    answer(145, "a"),
    snap("kat_hired", **CONTRACT),
    flags("kat_hired_flags", template=TEMPLATE, busy="check_variable = { global.cm_busy^4 = 1 }"),
    roles("hired"),

    # Scene 46 and its second answer: the charges are blown.
    page(46, "pledge"), page(146, "pledge"),
    ore("before"), answer(146, "b"), ore("after"),
    flags("kat_blown", flag="has_global_flag = cm_kolwezi_blown"),

    # Scene 47 after the dams went, and its first answer: every foreign officer leaves.
    page(47, "blown"), page(147, "blown"),
    answer(147, "a"),
    snap("kat_left", **CONTRACT),
    flags("kat_left_flags", template=TEMPLATE, busy="check_variable = { global.cm_busy^4 = 1 }",
          angola="has_global_flag = cm_kat_angola"),
    roles("left"),

    # The same pages with the works standing, and the world as it was for the days that follow.
    "clr_global_flag = cm_kolwezi_blown", "clr_global_flag = cm_kat_angola",
    page(47, "standing"), page(147, "standing"),
]

DAY_ONE = [
    say("kat_begin", "[GetDateText]"),
    flags("kat_world", historical="is_historical_focus_on = yes", katanga="country_exists = KAG",
          congo="country_exists = DOC", afghanistan="country_exists = AFG"),
    "set_global_flag = katanga_seceded",
    scope("KAG", "transfer_state = 538", "transfer_state = 1428", "transfer_state = 1429", "transfer_state = 1430",
          "declare_war_on = { target = AFG type = annex_everything }"),
    scope("KAG", *KATANGA),
    "set_global_flag = kat_a", say("kat_day1", "complete")]

STATE = "\n".join([snap("kat_now", **CONTRACT), roles("now"),
                   flags("kat_now_flags", template=TEMPLATE, war="has_war = yes", ai="is_ai = yes",
                         blown="has_global_flag = cm_kolwezi_blown", angola="has_global_flag = cm_kat_angola",
                         paid="has_global_flag = cm_kat_paid", sent46="has_country_flag = cm_scene_46")])
EVENTS = [
    (1, "The February offer for the country played", "\n".join([yes("setup"), put(currentMoney=5000), OFFER, yes("quote")])),
    (2, "The state of things, in the log", STATE),
]

MONTH = "\n".join([
    flags("kat_month", after_today="date > 1949.2.1", before_tomorrow="date < 1949.2.2",
          after_yesterday="date > 1949.1.31", before_today="date < 1949.2.1"),
    say("kat_month_at", "[GetDateText]")])


def watched(text):
    """The scene events, each page logging its arrival and each answer that it was taken."""
    for n in PAGES:
        head = f"\tid = cwic_merc.{n}\n"
        assert "immediate" not in block(n), n
        text = text.replace(head, head + f'\timmediate = {{ log = "{TAG}|kat_arrive|{n}|[THIS.GetTag]|[GetDateText]" }}\n')
        for letter in re.findall(rf"\t\tname = cwic_merc\.{n}\.(\w+)\n", block(n)):
            name = f"\t\tname = cwic_merc.{n}.{letter}\n"
            text = text.replace(name, name + f'\t\tlog = "{TAG}|kat_pick|{n}.{letter}|[THIS.GetTag]|[GetDateText]"\n')
    return text


if __name__ == "__main__":
    head = "# Generated by _tools/mercenaries/fixture_katanga.py. A test fixture: not part of the mod.\n"
    once = "limit = { tag = USA NOT = { has_global_flag = kat_a } }"
    actions = (head + "on_actions = {\n\ton_daily = {\n\t\teffect = {\n"
               f"\t\t\tif = {{\n\t\t\t\tlimit = {{ tag = USA }}\n\t\t\t\t{say('kat_day', '[GetDateText]')}\n\t\t\t}}\n"
               f"\t\t\tif = {{\n\t\t\t\t{once}\n\t\t\t\tcwic_kat_a = yes\n\t\t\t}}\n"
               "\t\t}\n\t}\n\ton_monthly = {\n\t\teffect = {\n"
               "\t\t\tif = {\n\t\t\t\tlimit = { OR = { tag = USA tag = KAG } }\n" + indent(MONTH, 4) + "\n\t\t\t}\n"
               "\t\t}\n\t}\n}\n")
    events = head + "add_namespace = cwic_run\n" + "".join(
        f"# {what}\ncountry_event = {{\n\tid = cwic_run.{n}\n\thidden = yes\n\tis_triggered_only = yes\n"
        f"\timmediate = {{\n{indent(body, 2)}\n\t\tlog = \"{TAG}|kat_run|{n}|[THIS.GetTag]\"\n\t}}\n}}\n"
        for n, what, body in EVENTS)
    files = {
        "common/scripted_effects/zz_cwic_merc_katanga_effects.txt": head + effect("cwic_kat_a", DAY_ONE),
        "common/on_actions/zz_cwic_merc_katanga_on_actions.txt": actions,
        "common/scripted_localisation/zz_cwic_merc_katanga.txt": head + SCRIPTED,
        "events/zz_cwic_merc_katanga.txt": events,
        "events/CWIC_Mercenaries_scenes.txt": watched(SCENES),
        "descriptor.mod": f'name="CWIC Mercenary Katanga Fixture"\nversion="1"\ndependencies={{\n\t"{COPY_NAME}"\n}}\n',
    }
    today = number(TODAY)
    for path in sorted((MOD / "common").rglob("*Mercenaries*.txt")):
        text, count = frozen(path.read_text(encoding="utf-8-sig"), today)
        if count:
            files[path.relative_to(MOD).as_posix()] = text
            print("date tests answered:", count, "in", path.relative_to(MOD).as_posix())
    for old in sorted(TARGET.rglob("*"), reverse=True) if TARGET.exists() else []:
        if old.is_file():
            old.unlink()
    for rel, text in files.items():
        path = TARGET / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    lines = (MOD / "descriptor.mod").read_text(encoding="utf-8-sig").splitlines()
    lines = [line for line in lines if not line.strip().startswith(("path", "name"))]
    base = "\n".join([f'name="{COPY_NAME}"'] + lines + [f'path="{COPY.as_posix()}"']) + "\n"
    (PROFILE / "mod" / "CWIC_Merc_Base.mod").write_bytes(base.encode("utf-8"))
    (PROFILE / "mod" / "CWIC_Merc_Katanga.mod").write_bytes(
        (files["descriptor.mod"] + 'path="' + TARGET.as_posix() + '"\n').encode("utf-8"))
    checks = sum(text.count(TAG + "|kat") for text in files.values())
    print("Katanga fixture written to", TARGET, "as on", TODAY, "with", checks, "log lines")
