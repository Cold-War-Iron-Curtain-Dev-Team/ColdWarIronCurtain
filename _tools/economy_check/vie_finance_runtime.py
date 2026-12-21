"""Build and inspect an isolated VIE finance runtime overlay.

    python _tools/economy_check/vie_finance_runtime.py build DIR [--disabled] [--human-speed]
    python _tools/economy_check/vie_finance_runtime.py check --mode enabled|disabled FRESH.log RELOAD.log

Use an isolated profile, the 1949 bookmark and binary saves. Start hands-off with AI VIE;
keep the log through 2 June. The test checkpoint on day 8 saves after the fresh probes.
Reload as human VIE. After Michelin expires inspect Agricultural Mechanization
at .1 D, buy at .10001 D after the sixth daily tick and run through tick 12.
Michelin's timer alone is shortened. Target probes bind FROM to fixed states.
"""
import argparse
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from special_project_census import first, parse, render
import rgo_finance_runtime as rgo

D = Decimal
MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
MARKER = 'VFA;'
CASES = {
    'VIE_Land_Reform_Measures': ('0.2', 20),
    'Buy_Blackmarket_Guns': ('0.5', 25),
    'VIE_Michelin_Technical_Experts': ('0.025', 0),
    'Huu_USA_Economic_Agreement': ('0.25', 30),
    'VIE_Cadres_To_Barracks': ('0.1', 25),
    'VIE_Cadres_To_Villages': ('0.1', 25),
}


def definitions():
    tree = parse((MOD / 'common/decisions/VIE.txt').read_text(encoding='utf-8-sig'))
    found = {}
    for _, _, category, _ in tree:
        if not isinstance(category, list):
            continue
        for name, _, body, _ in category:
            if name in CASES and isinstance(body, list):
                if name in found:
                    raise ValueError(f'duplicate decision {name}')
                found[name] = body
    if set(found) != set(CASES):
        raise ValueError(f'missing decisions: {set(CASES) - set(found)}')
    for name, body in found.items():
        complete = first(body, 'complete_effect')
        if not isinstance(complete, list) or 'cwic_try_elective_spend = yes' not in render(complete):
            raise ValueError(f'{name}: migrated complete_effect not present')
    return found


def snapshot(case, phase):
    return (f'set_variable = {{ vfa_pp = political_power }} '
            f'set_variable = {{ vfa_ws = has_war_support }} '
            f'log = "VFA;probe;{case};{phase};[?currentMoney|.5];[?currentDebt|.5];'
            f'[?debtTotalsArray^num];[?vfa_pp|.5];[?VIE_ChieuHoi_Cadres|.5];'
            f'[?VIE_Land_Reform_Penalty|.5];[?blackmarket_var|.5];[?vfa_ws|.5];'
            f'[?CWIC_fx_reserves|.5];[?debtPaymentArray^num];[?debtOwnerArray^num];'
            f'[?debtOwnerDomesticStatusArray^num];[?debtInterestArray^num]"')


def probes(items):
    blocks = []
    for name, (price, _) in CASES.items():
        body = items[name]
        gate = render(first(body, 'custom_cost_trigger'))
        effect = render(first(body, 'complete_effect'))
        blocks.append(f'set_political_power = 0 set_variable = {{ currentMoney = {D(price) + 1} }}')
        if CASES[name][1]:
            blocks.append(f'add_political_power = {CASES[name][1] - 1} '
                          f'if = {{ limit = {{ {gate} }} log = "VFA;ppgate;{name};below;yes" }} '
                          f'else = {{ log = "VFA;ppgate;{name};below;no" }} '
                          f'add_political_power = 1 '
                          f'if = {{ limit = {{ {gate} }} log = "VFA;ppgate;{name};exact;yes" }} '
                          f'else = {{ log = "VFA;ppgate;{name};exact;no" }}')
        else:
            blocks.append(f'if = {{ limit = {{ {gate} }} log = "VFA;ppgate;{name};zero;yes" }} '
                          f'else = {{ log = "VFA;ppgate;{name};zero;no" }}')
        blocks.append('set_political_power = 500')
        for stage, amount in (('negative', '-1'), ('zero', '0'),
                              ('below', str(D(price) - D('.00001'))),
                              ('exact', price), ('above', str(D(price) + D('.00001')))):
            blocks.append(f'set_variable = {{ currentMoney = {amount} }} '
                          f'if = {{ limit = {{ {gate} }} log = "VFA;gate;{name};{stage};yes" }} '
                          f'else = {{ log = "VFA;gate;{name};{stage};no" }}')
        # Calling complete_effect at exact cash reproduces a stale preview without
        # depending on an engine UI click between the preview and resolution.
        for stage, amount in (('unpaid', price), ('paid', str(D(price) + D('1')))):
            blocks.append(f'set_variable = {{ currentMoney = {amount} }} '
                          f'set_war_support = 0.5 set_variable = {{ VIE_ChieuHoi_Cadres = 3 }} '
                          f'set_variable = {{ VIE_Land_Reform_Penalty = 0 }} '
                          f'clr_country_flag = Development_Scheme_Cooldown '
                          f'clr_country_flag = VIE_Cadre_Deployment_Cooldown '
                          f'{snapshot(name, stage + "_before")} {effect} {snapshot(name, stage + "_after")}')
            removal = first(body, 'remove_effect')
            if isinstance(removal, list):
                blocks.append(f'{render(removal)} {snapshot(name, stage + "_removed")} '
                              f'{render(removal)} {snapshot(name, stage + "_twice")}')
            cancel = first(body, 'cancel_effect')
            if isinstance(cancel, list):
                blocks.append(f'{render(cancel)} {snapshot(name, stage + "_cancelled")}')
    return '\n   '.join(blocks)


def target_probes():
    tree = parse((MOD / 'common/decisions/VIE.txt').read_text(encoding='utf-8-sig'))
    blocks = []
    for _, _, group, _ in tree:
        for name, _, body, _ in group:
            if not isinstance(body, list) or first(body, 'state_target') != 'yes':
                continue
            if not first(body, 'custom_cost_trigger') or 'cwic_try_elective_spend' not in render(body):
                continue
            def effect(key, state):
                return render(first(body, key)).replace('FROM = {', f'{state} = {{')
            flag = 'cwic_paid_' + name
            blocks.append(f'''set_variable = {{ currentMoney = 5 }}
   {effect('complete_effect', 286)} {effect('complete_effect', 1758)}
   {effect('cancel_effect', 286)}
   if = {{ limit = {{ 286 = {{ NOT = {{ has_state_flag = {flag} }} }} 1758 = {{ has_state_flag = {flag} }} }}
    log = "VFA;target;{name};isolated" }}
   {effect('remove_effect', 1758)}
   if = {{ limit = {{ 1758 = {{ NOT = {{ has_state_flag = {flag} }} }} }} log = "VFA;target;{name};cleared" }}
   clr_country_flag = Development_Scheme_Cooldown''')
    if len(blocks) != 3:
        raise ValueError('expected three state purchases')
    return '\n   '.join(blocks)


def build(directory, disabled, human_speed):
    items = definitions()
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules',
                'common/decisions', 'tests'):
        (out / sub).mkdir(parents=True)
    decisions = 'common/decisions/VIE.txt'
    source = (MOD / decisions).read_bytes()
    anchor = source.index(b'VIE_Michelin_Technical_Experts = {')
    timer = source.index(b'days_remove = 120', anchor)
    (out / decisions).write_bytes(source[:timer] + source[timer:].replace(b'days_remove = 120', b'days_remove = 5', 1))
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / rgo.RULES).read_bytes()
    if disabled:
        text = rules.decode('ascii')
        full = ('default = {\r\n\t\tname = FULL\r\n\t\ttext = "RULE_OPTION_CWIC_ECONOMY_FULL"\r\n'
                '\t\tdesc = "RULE_CWIC_ECONOMY_FULL_DESC"\r\n\t}')
        off = ('option = {\r\n\t\tname = DISABLED\r\n\t\ttext = "RULE_OPTION_CWIC_DISABLED"\r\n'
               '\t\tdesc = "RULE_CWIC_ECONOMY_DISABLED_DESC"\r\n\t\tallow_achievements = no\r\n\t}')
        if text.count(full + '\r\n\t' + off) != 1:
            raise ValueError('CWIC economy rule bodies not found exactly once')
        rules = text.replace(full + '\r\n\t' + off,
                             'default = ' + off[9:] + '\r\n\toption = ' + full[10:]).encode('ascii')
    (out / rgo.RULES).write_bytes(rules)
    if not human_speed:
        (out / 'common/defines/zz_vfa.lua').write_text(
            'NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n', encoding='utf-8')
    (out / 'common/on_actions/zz_vfa_accept.txt').write_text(f'''on_actions = {{
 on_startup = {{ effect = {{ VIE = {{ set_variable = {{ currentMoney = 0 }} }} }} }}
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.vfa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.vfa_day = 1 }} }}
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "VFA;mode;disabled" }} else = {{ log = "VFA;mode;enabled" }}
   set_global_flag = cwic_ft_obs_enabled
   VIE = {{ {probes(items)}
    {target_probes()}
    set_country_flag = Protected_French_Plantation_Owners
    set_variable = {{ currentMoney = 0 }}
   }}
  }}
  if = {{ limit = {{ check_variable = {{ global.vfa_day = 8 }} }} set_variable = {{ global.vfa_ckpt = 1 }} log = "VFA;checkpoint;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.vfa_day = 9 }} }} set_variable = {{ global.vfa_ckpt = 2 }} }}
  if = {{ limit = {{ VIE = {{ is_ai = yes }} check_variable = {{ global.vfa_day > 1 }} check_variable = {{ global.vfa_day < 9 }} }}
   VIE = {{
    if = {{ limit = {{ check_variable = {{ global.vfa_day = 2 }} }} set_variable = {{ currentMoney = -1 }} }}
    if = {{ limit = {{ check_variable = {{ global.vfa_day = 3 }} }} set_variable = {{ currentMoney = 0 }} }}
    if = {{ limit = {{ check_variable = {{ global.vfa_day = 4 }} }} set_variable = {{ currentMoney = 0.02499 }} }}
    if = {{ limit = {{ check_variable = {{ global.vfa_day = 5 }} }} set_variable = {{ currentMoney = 0.025 }} }}
    if = {{ limit = {{ check_variable = {{ global.vfa_day > 5 }} NOT = {{ has_country_flag = cwic_paid_VIE_Michelin_Technical_Experts }} }} set_variable = {{ currentMoney = 0.02501 }} }}
    if = {{ limit = {{ has_country_flag = cwic_paid_VIE_Michelin_Technical_Experts }} log = "VFA;ai;paid;[?global.vfa_day];[?currentMoney|.5]" }}
    else = {{ log = "VFA;ai;unpaid;[?global.vfa_day];[?currentMoney|.5]" }}
   }}
  }}
  if = {{ limit = {{ VIE = {{ is_ai = no }} }}
   add_to_variable = {{ global.vfa_human = 1 }}
   VIE = {{
    if = {{ limit = {{ has_country_flag = cwic_paid_VIE_Michelin_Technical_Experts }} log = "VFA;timer;active;[?global.vfa_human]" }}
    else = {{ log = "VFA;timer;expired;[?global.vfa_human]" }}
    if = {{ limit = {{ check_variable = {{ global.vfa_human < 6 }} }} set_variable = {{ currentMoney = 0.1 }} }}
    else_if = {{ limit = {{ NOT = {{ has_country_flag = cwic_paid_VIE_Agri_Mechanization }} }} set_variable = {{ currentMoney = 0.10001 }} }}
    {snapshot('human_agri', 'daily')}
    if = {{ limit = {{ has_country_flag = cwic_paid_VIE_Agri_Mechanization }} log = "VFA;human;paid;[?global.vfa_human];[?currentMoney|.5]" }}
    else = {{ log = "VFA;human;unpaid;[?global.vfa_human];[?currentMoney|.5]" }}
   }}
  }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "VFA;close;[GetDateText]" }}
  if = {{ limit = {{ VIE = {{ is_ai = yes }} date > 1949.6.1 date < 1949.6.3 }} log = "VFA;done;fresh;[GetDateText]" }}
  if = {{ limit = {{ VIE = {{ is_ai = no }} check_variable = {{ global.vfa_human = 12 }} }} log = "VFA;done;reload;[GetDateText]" }}
 }} }}
}}
''', encoding='utf-8')
    (out / 'tests/zz_vfa_accept.txt').write_text(
        'last_date = 1950.1.1\ntests = { vfa_checkpoint = { success = { always = no } fail = { check_variable = { global.vfa_ckpt = 1 } } } }\n', encoding='utf-8')
    (out / 'descriptor.mod').write_text('name="VIE Finance Acceptance"\nsupported_version="1.20.*"\n'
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


def check(paths, mode):
    fresh, reload = map(read_log, paths)
    errors = []
    if ('mode', mode) not in {key[:2] for key in fresh}:
        errors.append('fresh mode missing or incorrect')
    for logs, phase in ((fresh, 'fresh'), (reload, 'reload')):
        if not any(key[:2] == ('done', phase) for key in logs):
            errors.append(f'{phase}: June completion marker missing')
    def row(name, stage):
        records = fresh.get(('probe', name, stage), [])
        if len(records) != 1:
            errors.append(f'{name} {stage}: expected one record, got {len(records)}')
            return None
        try:
            return [D(x.replace(',', '')) for x in records[0]]
        except InvalidOperation:
            errors.append(f'{name} {stage}: malformed numeric record')
            return None
    for name, (price, pp) in CASES.items():
        pp_stages = (('below', 'no'), ('exact', 'yes')) if pp else (('zero', 'yes'),)
        for stage, expected in pp_stages:
            if fresh.get(('ppgate', name, stage)) != [[expected]]:
                errors.append(f'{name} PP {stage}: gate is not {expected}')
        for stage in ('negative', 'zero', 'below', 'exact', 'above'):
            expected = 'yes' if stage == 'above' else 'no'
            if fresh.get(('gate', name, stage)) != [[expected]]:
                errors.append(f'{name} {stage}: gate is not {expected}')
        for stage in ('unpaid', 'paid'):
            a, b = row(name, stage + '_before'), row(name, stage + '_after')
            if a is None or b is None:
                continue
            delta = D(price) if stage == 'paid' and mode == 'enabled' else D(0)
            if name == 'Huu_USA_Economic_Agreement' and stage == 'paid' and mode == 'enabled':
                delta -= D('.3')
            if b[0] != a[0] - delta:
                errors.append(f'{name} {stage}: cash {a[0]} -> {b[0]}, expected {a[0] - delta}')
            if b[1:3] != a[1:3] or b[8:] != a[8:]:
                errors.append(f'{name} {stage}: debt or debt rows changed')
            if b[3] != a[3] - (pp if stage == 'paid' else 0):
                errors.append(f'{name} {stage}: PP {a[3]} -> {b[3]}')
            if stage == 'unpaid' and b[4:] != a[4:]:
                errors.append(f'{name}: unpaid execution changed outcome variables')
            if stage == 'paid':
                if name.startswith('VIE_Cadres_') and b[4] != a[4] - 1:
                    errors.append(f'{name}: missing cadre charge')
                if name in ('VIE_Cadres_To_Villages', 'VIE_Land_Reform_Measures') and b[5] != a[5] + D('.05'):
                    errors.append(f'{name}: missing reform effect')
            if name not in ('Huu_USA_Economic_Agreement', 'VIE_Land_Reform_Measures'):
                c, d = row(name, stage + '_removed'), row(name, stage + '_twice')
                if name == 'Buy_Blackmarket_Guns' and stage == 'paid' and c:
                    if b[6] not in (1, 2, 3) or c[6] != 0 or a[7] - b[7] != D('.02') or c[7] != a[7]:
                        errors.append(f'{name}: missing roll or war support reversal')
                if c and d and c != d:
                    errors.append(f'{name} {stage}: duplicate removal changed recorded state')
                if stage == 'unpaid' and c and c != b:
                    errors.append(f'{name}: unpaid removal changed recorded state')
    for name in ('State_Industrialization_Ready', 'VIE_Expand_ThienLy_Highway', 'VIE_Expand_French_Plantations'):
        for phase in ('isolated', 'cleared'):
            if ('target', name, phase) not in fresh:
                errors.append(f'{name}: target marker not {phase}')
    for day, value in enumerate(('-1', '0', '.02499', '.025', '.02501'), 2):
        samples = fresh.get(('ai', 'unpaid', str(day)))
        if not samples or D(samples[0][0]) != D(value):
            errors.append(f'AI day {day}: missing unpaid stage {value}')
    if not any(key[:2] == ('human', 'unpaid') and D(records[0][0]) == D('.1')
               for key, records in reload.items()):
        errors.append('human exact-price stage missing')
    for phase in ('active', 'expired'):
        if not any(key[:2] == ('timer', phase) for key in reload):
            errors.append(f'Michelin timer not {phase} on reload')
    for logs, actor, threshold, price in ((fresh, 'ai', 6, '.025'), (reload, 'human', 6, '.1')):
        hits = [(D(key[2]), records[0][0]) for key, records in logs.items() if key[:2] == (actor, 'paid')]
        want = D('.00001') + (D(price) if mode == 'disabled' else 0)
        if not hits or hits[0][0] <= threshold or D(hits[0][1]) != want:
            errors.append(f'{actor}: expected purchase after pin {threshold} leaving {want}, got {hits[:1]}')
    print('\n'.join(errors) if errors else 'check OK: gates, effects, target isolation, AI Michelin, reload expiry and human agriculture')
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
