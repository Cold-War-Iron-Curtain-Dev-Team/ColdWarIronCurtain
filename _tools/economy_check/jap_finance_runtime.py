"""Build and inspect an isolated JAP finance runtime overlay (batch 2c).

    python _tools/economy_check/jap_finance_runtime.py build DIR [--disabled] [--human-speed]
    python _tools/economy_check/jap_finance_runtime.py check --mode enabled|disabled FRESH.log RELOAD.log

Use an isolated profile, the 1949 bookmark and binary saves. Start hands-off with AI JAP and keep the
log through 2 June; the test checkpoint on day 8 saves after the fresh stages. Day 1 completes the
category and decision focuses and runs direct gate, unpaid and paid probes on six real decisions.
Days 2-5 pin cash at -1, 0, 4.99999 and 5 D, then 5.00001 D until the AI buys one of the five 5 D
national projects. Reload as human JAP: Fertilizer Aid costs exactly 5 D for human ticks 1-5, then
5.00001 D until clicked. Only the timers of those five projects (6 days) and Fertilizer (5 days)
are shortened.
"""
import argparse
import re
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from special_project_census import first, parse, render

D = Decimal
MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
DECISIONS = 'common/decisions/JAP_decisions.txt'
RULES = 'common/game_rules/00_game_rules.txt'
MARKER = 'JFA;'
FOCUSES = ('JAP_Reverse_Course', 'JAP_Relax_Export_Regulations', 'JAP_The_Income_Doubling_Plan',
           'JAP_We_Love_Amerika', 'JAP_Basic_Agricultural_Act', 'JAP_Basic_Small_Medium_Enterprise_Act',
           'JAP_New_Industrial_City_Construction_Promotion_Act', 'JAP_Special_Industrial_Development_Act',
           'JAP_Taiheyo_Belt_Line_Project', 'JAP_Science_And_Technology_Promotion_Act')
# Probe decision: (price, outcome marker, kind) where kind 'flag' reads a flag or idea, 'var' a variable.
CASES = {
    'JAP_Kurobe_Dam_Decision': ('50', 'has_country_flag = cwic_paid_JAP_Kurobe_Dam_Decision', 'flag'),
    'JAP_Fund_IBJ_Decision': ('25', 'has_idea = JAP_Industrial_Funding', 'flag'),
    'JAP_Subsidise_Chiyoda_Bank_Decision': ('10', 'has_country_flag = Chiyoda_Bank_Subsidised_flag', 'flag'),
    'JAP_Reintegrate_MHI_Decision': ('25', 'has_country_flag = MHI_Reintegrated_flag', 'flag'),
    'JAP_Fertilizer_Aid': ('5', 'JAP_Agricultural_Development', 'var'),
    'JAP_Keihin_Industrial_Park': ('100', 'JAP_Industry_Development', 'var'),
}
AI_PROJECTS = ('JAP_Tokyo_Metro_Marunouchi_Decision', 'JAP_Hakodate_Line_Extension_Decision',
               'JAP_Tohoku_Line_Extension_Decision', 'JAP_Chuo_Line_Electrification_Decision',
               'JAP_Sanyo_Line_Electrification_Decision')
SHORT = {**dict.fromkeys(AI_PROJECTS, 6), 'JAP_Fertilizer_Aid': 5}
AI_STAGES = {2: '-1', 3: '0', 4: '4.99999', 5: '5'}
HUMAN = 'JAP_Fertilizer_Aid'
CLEANUP = ('Chiyoda_Bank_Subsidised_flag', 'MHI_Reintegrated_flag')


def definitions():
    found = {}
    for _, _, group, _ in parse((MOD / DECISIONS).read_text(encoding='utf-8-sig')):
        for name, _, body, _ in group if isinstance(group, list) else ():
            if isinstance(body, list) and name in set(CASES) | set(SHORT):
                if name in found:
                    raise ValueError(f'duplicate decision {name}')
                found[name] = body
    if set(found) != set(CASES) | set(SHORT):
        raise ValueError(f'missing decisions: {set(CASES) | set(SHORT) - set(found)}')
    for name, body in found.items():
        if 'cwic_try_elective_spend = yes' not in render(first(body, 'complete_effect')):
            raise ValueError(f'{name}: migrated complete_effect not present')
    return found


def snapshot(case, phase, marker, kind):
    value = (f'set_temp_variable = {{ jfa_m = {marker} }}' if kind == 'var' else
             f'set_temp_variable = {{ jfa_m = 0 }} if = {{ limit = {{ {marker} }} set_temp_variable = {{ jfa_m = 1 }} }}')
    return (f'{value} set_temp_variable = {{ jfa_f = 0 }} '
            f'if = {{ limit = {{ has_country_flag = cwic_paid_{case} }} set_temp_variable = {{ jfa_f = 1 }} }} '
            f'log = "JFA;probe;{case};{phase};[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num];'
            f'[?jfa_f|0];[?jfa_m|.5];[?debtPaymentArray^num];[?debtOwnerArray^num];[?CWIC_fx_reserves|.5]"')


def probes(items):
    blocks = []
    for name, (price, marker, kind) in CASES.items():
        body = items[name]
        gate = render(first(body, 'custom_cost_trigger'))
        complete = render(first(body, 'complete_effect'))
        removal = first(body, 'remove_effect')
        reset = (f'clr_country_flag = cwic_paid_{name} ' + ' '.join(f'clr_country_flag = {f}' for f in CLEANUP)
                 + ' if = { limit = { has_idea = JAP_Industrial_Funding } remove_ideas = JAP_Industrial_Funding }')
        for stage, amount in (('negative', '-1'), ('zero', '0'), ('below', str(D(price) - D('.00001'))),
                              ('exact', price), ('above', str(D(price) + D('.00001')))):
            blocks.append(f'set_variable = {{ currentMoney = {amount} }} '
                          f'if = {{ limit = {{ {gate} }} log = "JFA;gate;{name};{stage};yes" }} '
                          f'else = {{ log = "JFA;gate;{name};{stage};no" }}')
        # Calling complete_effect at exact cash reproduces a stale activation without a UI click.
        for stage, amount in (('unpaid', price), ('paid', str(D(price) + 1))):
            blocks.append(f'{reset} set_variable = {{ currentMoney = {amount} }} '
                          f'{snapshot(name, stage + "_before", marker, kind)} {complete} '
                          f'{snapshot(name, stage + "_after", marker, kind)}')
            if isinstance(removal, list):
                blocks.append(f'{render(removal)} {snapshot(name, stage + "_removed", marker, kind)} '
                              f'{render(removal)} {snapshot(name, stage + "_twice", marker, kind)}')
        blocks.append(reset)
    return '\n   '.join(blocks)


def shorten(source):
    for name, days in SHORT.items():
        anchor = source.index(f'\t{name} = {{')
        match = re.compile(r'days_remove = \d+').search(source, anchor)
        source = source[:match.start()] + f'days_remove = {days}' + source[match.end():]
    return source


def disabled_rules(rules):
    text = rules.decode('ascii')
    full = ('default = {\r\n\t\tname = FULL\r\n\t\ttext = "RULE_OPTION_CWIC_ECONOMY_FULL"\r\n'
            '\t\tdesc = "RULE_CWIC_ECONOMY_FULL_DESC"\r\n\t}')
    off = ('option = {\r\n\t\tname = DISABLED\r\n\t\ttext = "RULE_OPTION_CWIC_DISABLED"\r\n'
           '\t\tdesc = "RULE_CWIC_ECONOMY_DISABLED_DESC"\r\n\t\tallow_achievements = no\r\n\t}')
    if text.count(full + '\r\n\t' + off) != 1:
        raise ValueError('CWIC economy rule bodies not found exactly once')
    return text.replace(full + '\r\n\t' + off, 'default = ' + off[9:] + '\r\n\toption = ' + full[10:]).encode('ascii')


def build(directory, disabled, human_speed):
    items = definitions()
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules',
                'common/decisions', 'tests'):
        (out / sub).mkdir(parents=True)
    (out / DECISIONS).write_text(shorten((MOD / DECISIONS).read_text(encoding='utf-8')), encoding='utf-8')
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    if not human_speed:
        (out / 'common/defines/zz_jfa.lua').write_text(
            'NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n', encoding='utf-8')
    bought = ' '.join(f'has_decision = {n}' for n in AI_PROJECTS)
    flags = ' '.join(f'has_country_flag = cwic_paid_{n}' for n in AI_PROJECTS)
    pins = ' '.join(f'if = {{ limit = {{ check_variable = {{ global.jfa_day = {day} }} }} '
                    f'set_variable = {{ currentMoney = {cash} }} }}' for day, cash in AI_STAGES.items())
    ledger = '[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num]'
    (out / 'common/on_actions/zz_jfa_accept.txt').write_text(f'''on_actions = {{
 on_startup = {{ effect = {{ JAP = {{ set_variable = {{ currentMoney = 0 }} }} }} }}
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.jfa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.jfa_day = 1 }} }}
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "JFA;mode;disabled" }} else = {{ log = "JFA;mode;enabled" }}
   set_global_flag = cwic_ft_obs_enabled
   JAP = {{
    {' '.join(f'complete_national_focus = {f}' for f in FOCUSES)}
    set_political_power = 500
    set_variable = {{ jfa_agri = JAP_Agricultural_Development }}
    set_variable = {{ jfa_industry = JAP_Industry_Development }}
    {probes(items)}
    set_variable = {{ JAP_Agricultural_Development = jfa_agri }}
    set_variable = {{ JAP_Industry_Development = jfa_industry }}
    set_variable = {{ currentMoney = 0 }}
    log = "JFA;baseline;{ledger}"
   }}
  }}
  if = {{ limit = {{ check_variable = {{ global.jfa_day = 8 }} }} set_variable = {{ global.jfa_ckpt = 1 }} log = "JFA;checkpoint;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.jfa_day = 9 }} }} set_variable = {{ global.jfa_ckpt = 2 }} }}
  if = {{ limit = {{ JAP = {{ is_ai = yes }} check_variable = {{ global.jfa_day > 1 }} check_variable = {{ global.jfa_day < 9 }} }}
   JAP = {{
    if = {{ limit = {{ OR = {{ {bought} }} }} set_global_flag = jfa_ai_bought }}
    if = {{ limit = {{ has_global_flag = jfa_ai_bought }} log = "JFA;ai;paid;[?global.jfa_day];{ledger}" }}
    else = {{ log = "JFA;ai;unpaid;[?global.jfa_day];{ledger}" }}
    {pins}
    if = {{ limit = {{ check_variable = {{ global.jfa_day > 5 }} NOT = {{ has_global_flag = jfa_ai_bought }} }} set_variable = {{ currentMoney = 5.00001 }} }}
   }}
  }}
  if = {{ limit = {{ JAP = {{ is_ai = no }} }}
   add_to_variable = {{ global.jfa_human = 1 }}
   JAP = {{
    if = {{ limit = {{ OR = {{ {flags} }} }} log = "JFA;timer;active;[?global.jfa_human]" }}
    else = {{ log = "JFA;timer;expired;[?global.jfa_human]" }}
    if = {{ limit = {{ has_decision = {HUMAN} }} set_global_flag = jfa_human_bought }}
    if = {{ limit = {{ check_variable = {{ global.jfa_human < 6 }} }} set_variable = {{ currentMoney = 5 }} }}
    else_if = {{ limit = {{ NOT = {{ has_global_flag = jfa_human_bought }} }} set_variable = {{ currentMoney = 5.00001 }} }}
    set_temp_variable = {{ jfa_f = 0 }} if = {{ limit = {{ has_country_flag = cwic_paid_{HUMAN} }} set_temp_variable = {{ jfa_f = 1 }} }}
    if = {{ limit = {{ has_global_flag = jfa_human_bought }} log = "JFA;human;paid;[?global.jfa_human];{ledger};[?jfa_f|0];[?JAP_Agricultural_Development|.5]" }}
    else = {{ log = "JFA;human;unpaid;[?global.jfa_human];{ledger};[?jfa_f|0];[?JAP_Agricultural_Development|.5]" }}
   }}
  }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "JFA;close;[GetDateText]" }}
  if = {{ limit = {{ JAP = {{ is_ai = yes }} date > 1949.6.1 date < 1949.6.3 }} log = "JFA;done;fresh;[GetDateText]" }}
  if = {{ limit = {{ JAP = {{ is_ai = no }} check_variable = {{ global.jfa_human = 14 }} }} log = "JFA;done;reload;[GetDateText]" }}
 }} }}
}}
''', encoding='utf-8')
    (out / 'tests/zz_jfa_accept.txt').write_text(
        'last_date = 1950.1.1\ntests = { jfa_checkpoint = { success = { always = no } fail = { check_variable = { global.jfa_ckpt = 1 } } } }\n',
        encoding='utf-8')
    (out / 'descriptor.mod').write_text('name="JAP Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n', encoding='utf-8')
    print(out.resolve())


def read_log(path):
    result = defaultdict(list)
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if MARKER in line:
            parts = line.split(MARKER, 1)[1].split(';')
            result[tuple(parts[:3])].append(parts[3:])
    return result


def numbers(record):
    return [D(x.replace(',', '')) for x in record]


def check_probes(fresh, mode, errors):
    def row(name, stage):
        records = fresh.get(('probe', name, stage), [])
        if len(records) != 1:
            errors.append(f'{name} {stage}: expected one record, got {len(records)}')
            return None
        try:
            return numbers(records[0])
        except InvalidOperation:
            errors.append(f'{name} {stage}: malformed numeric record')
            return None

    for name, (price, _, kind) in CASES.items():
        for stage in ('negative', 'zero', 'below', 'exact', 'above'):
            want = 'yes' if stage == 'above' else 'no'
            if fresh.get(('gate', name, stage)) != [[want]]:
                errors.append(f'{name} {stage}: gate is not {want}')
        timer = name != 'JAP_Fund_IBJ_Decision'
        for stage in ('unpaid', 'paid'):
            a, b = row(name, stage + '_before'), row(name, stage + '_after')
            if a is None or b is None:
                continue
            paid = stage == 'paid'
            delta = D(price) if paid and mode == 'enabled' else D(0)
            if b[0] != a[0] - delta:
                errors.append(f'{name} {stage}: cash {a[0]} -> {b[0]}, expected {a[0] - delta}')
            if b[1:3] != a[1:3] or b[5:] != a[5:]:
                errors.append(f'{name} {stage}: debt, rows, payments, owners or FX changed')
            if b[3] != (1 if paid and timer else 0):
                errors.append(f'{name} {stage}: payment flag {b[3]} after completion')
            if name == 'JAP_Fund_IBJ_Decision' and b[4] != (1 if paid else 0):
                errors.append(f'{name} {stage}: idea {b[4]} after completion')
            if not timer:
                continue
            c, d = row(name, stage + '_removed'), row(name, stage + '_twice')
            if c is None or d is None:
                continue
            if c != d:
                errors.append(f'{name} {stage}: second expiry changed recorded state')
            if c[3] != 0:
                errors.append(f'{name} {stage}: payment flag survived expiry')
            if c[1:3] != b[1:3]:
                errors.append(f'{name} {stage}: expiry changed debt or rows')
            if not paid and c != b:
                errors.append(f'{name}: unpaid expiry changed recorded state')
            if paid and name != 'JAP_Kurobe_Dam_Decision' and c[4] == b[4]:
                errors.append(f'{name}: paid expiry did not deliver its outcome')
            if paid and kind == 'var':
                grant = c[0] - b[0]
                if (mode == 'enabled') != (grant > 0):
                    errors.append(f'{name}: development receipt {grant} in {mode} mode')


def check(paths, mode):
    fresh, reload = map(read_log, paths)
    errors = []
    if ('mode', mode) not in {key[:2] for key in fresh}:
        errors.append('fresh mode missing or incorrect')
    for logs, phase in ((fresh, 'fresh'), (reload, 'reload')):
        if not any(key[:2] == ('done', phase) for key in logs):
            errors.append(f'{phase}: completion marker missing')
    check_probes(fresh, mode, errors)
    ai = {int(key[2]): (key[1], numbers(records[0])) for key, records in fresh.items() if key[0] == 'ai'}
    for day, cash in AI_STAGES.items():
        state = ai.get(day + 1)
        if not state or state[0] != 'unpaid' or state[1][0] != D(cash):
            errors.append(f'AI day {day}: expected no purchase at {cash}, got {state}')
    bought = sorted(day for day, (state, _) in ai.items() if state == 'paid')
    want = D('.00001') + (D(5) if mode == 'disabled' else 0)
    if not bought or bought[0] <= 6 or ai[bought[0]][1][0] != want:
        errors.append(f'AI: expected one 5 D project bought after the 5.00001 pin leaving {want}, got {bought[:1]}')
    debts = {tuple(state[1][1:]) for state in ai.values()}
    if len(debts) != 1:
        errors.append(f'AI window changed debt or rows: {sorted(debts)}')
    human = {int(key[2]): (key[1], numbers(records[0])) for key, records in reload.items() if key[0] == 'human'}
    exact = [t for t, (state, rec) in human.items() if state == 'unpaid' and rec[0] == 5 and t > 1]
    if not exact:
        errors.append('human exact-price stage missing')
    paid = sorted(t for t, (state, _) in human.items() if state == 'paid')
    if not paid or paid[0] <= 6:
        errors.append(f'human: expected Fertilizer purchase after tick 6, got {paid[:1]}')
    else:
        first_tick = human[paid[0]][1]
        if first_tick[0] != want or first_tick[3] != 1:
            errors.append(f'human: purchase left {first_tick[0]} (want {want}) with flag {first_tick[3]}')
        last = human[max(human)][1]
        if last[3] != 0 or last[4] <= first_tick[4]:
            errors.append(f'human: Fertilizer expiry did not consume the flag and add development: {last}')
        receipt = last[0] - first_tick[0]
        if (mode == 'enabled') != (receipt > 0):
            errors.append(f'human: development receipt {receipt} in {mode} mode')
        if {tuple(rec[1:3]) for t, (_, rec) in human.items() if t >= paid[0]} != {tuple(first_tick[1:3])}:
            errors.append('human: debt or rows changed after the purchase')
    for phase in ('active', 'expired'):
        if not any(key[:2] == ('timer', phase) for key in reload):
            errors.append(f'AI project timer not {phase} on reload')
    print('\n'.join(errors) if errors else
          'check OK: gates, unpaid and paid probes, expiry flags, development receipts, AI boundaries, reload expiry and human purchase')
    return bool(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    b = sub.add_parser('build')
    b.add_argument('directory')
    b.add_argument('--disabled', action='store_true')
    b.add_argument('--human-speed', action='store_true')
    c = sub.add_parser('check')
    c.add_argument('--mode', choices=('enabled', 'disabled'), required=True)
    c.add_argument('logs', nargs=2)
    args = parser.parse_args()
    if args.command == 'build':
        build(args.directory, args.disabled, args.human_speed)
        return 0
    return check(args.logs, args.mode)


if __name__ == '__main__':
    sys.exit(main())
