"""Batch 2d: build DIR [--disabled] [--human-speed] or check --mode enabled|disabled FRESH.log RELOAD.log.

Start hands-off MAL in 1949. Reload the day-eight checkpoint as MAL at human speed.
Tax relief starts blocked at .2 D; advance a day, buy, then advance one day for exact
3.5 D and another for funded affirmative action. Tax relief's cooldown alone is shortened
(to five days). Leave the game running until it reopens and the June close has logged.
"""
import argparse
import sys
from decimal import Decimal as D
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules
from ordinary_finance_census import MAL_CATEGORY, MAL_FILE, first, parse, render

TAX = 'MAL_enact_chinese_business_tax_relief'
ACTION = 'MAL_public_affirmative_policy_malays'
RURAL = 'MAL_malay_rural_grants'
EDU = 'MAL_expand_malay_education_network'
SCHOOL = 'MAL_grant_chinese_school_autonomy'
SERVICE = 'MAL_support_chinese_in_local_government'
CASES = {
    TAX: ('.2', 15, '.1'), ACTION: ('3.5', 40, '-.045'), RURAL: ('3', 30, '-.035'),
    EDU: ('2', 20, '-.03'), SCHOOL: ('3', 30, '.04'), SERVICE: ('3.5', 40, '.05'),
}
LEDGER = ('currentMoney', 'political_power', 'power_balance_value', 'currentDebt', 'debtTotalsArray^num',
          'debtPaymentArray^num', 'debtOwnerArray^num', 'CWIC_fx_reserves', 'education_level_value',
          'public_services_level_value', 'lower_middle_tax_level_value', 'corporate_tax_level_value',
          'CorruptionLevel', 'mfa_idea', 'mfa_slots')


def snapshot(name, phase):
    fields = ';'.join(f'[?{key}|.5]' for key in LEDGER)
    slots = ''
    if name == RURAL:
        count = ' '.join(f'if = {{ limit = {{ free_building_slots = {{ building = industrial_complex size > {n} '
                         'include_locked = no } } add_to_variable = { MAL.mfa_slots = 1 } }' for n in range(42))
        slots = f'set_variable = {{ mfa_slots = 0 }} every_owned_state = {{ {count} }}'
    return (f'{slots} set_temp_variable = {{ mfa_idea = 0 }} if = {{ limit = {{ has_idea = rural_development_spirit }} '
            f'set_temp_variable = {{ mfa_idea = 1 }} }} log = "MFA;{name};{phase};{fields}"')


def probes(items):
    blocks = []
    for name, (amount, pp, _) in CASES.items():
        gate = render(first(items[name], 'custom_cost_trigger'))
        complete = render(first(items[name], 'complete_effect'))
        price = D(amount)
        for stage, cash, power in [('negative', -1, pp), ('zero', 0, pp), ('below', price - D('.00001'), pp),
                                   ('exact', price, pp), ('short_pp', price + 1, pp - 1),
                                   ('paid', price + D('.00001'), pp), ('limit', price + 1, pp)]:
            if stage == 'limit' and name not in (EDU, SCHOOL, SERVICE, TAX):
                continue
            level = 20 if stage == 'limit' else 10
            tax = 1 if stage == 'limit' else 5
            blocks.append(f'set_variable = {{ currentMoney = {cash} }} set_political_power = {power} '
                          f'set_variable = {{ education_level_value = {level} }} '
                          f'set_variable = {{ public_services_level_value = {level} }} '
                          f'set_variable = {{ lower_middle_tax_level_value = {tax} }} '
                          f'set_variable = {{ corporate_tax_level_value = {tax} }} '
                          f'if = {{ limit = {{ {gate} }} log = "MFA;{name};{stage};yes" }} '
                          f'else = {{ log = "MFA;{name};{stage};no" }}')
            if stage in ('exact', 'short_pp', 'paid', 'limit'):
                blocks.extend((snapshot(name, stage + '_before'), complete, snapshot(name, stage + '_after')))
    return '\n'.join(blocks)


def build(directory, disabled, human_speed):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/decisions', 'common/bookmarks', 'common/defines', 'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    if not human_speed:
        (out / 'common/defines/zz_mfa.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')
    source = (MOD / MAL_FILE).read_text(encoding='utf-8-sig')
    group = first(parse(source), MAL_CATEGORY)
    items = {name: body for name, _, body, _ in group}
    if len(items) != 20:
        raise ValueError('expected 20 MAL decisions')
    for name, _, body, start in reversed(group):
        pos = source.index('complete_effect = {', start) + len('complete_effect = {')
        end = source.index('\n\t\t}', pos)
        before = f'log = "MFA;activation;{name}"'
        after = ''
        if name in (TAX, ACTION):
            before += ' ' + snapshot(name, 'click_before')
            after = snapshot(name, 'click_after')
            if name == TAX:
                after += ' set_variable = { mfa_tax_clicked = 1 }'
        source = source[:pos] + ' ' + before + source[pos:end] + '\n\t\t\t' + after + source[end:]
        if name == TAX:
            source = source[:start] + source[start:].replace('days_re_enable = 365', 'days_re_enable = 5', 1)
    (out / MAL_FILE).write_text(source, encoding='utf-8')
    actions = f'''on_actions = {{
 on_startup = {{ effect = {{ MAL = {{ set_variable = {{ currentMoney = 0 }} }} }} }}
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.mfa_day = 1 }}
  MAL = {{
   if = {{ limit = {{ check_variable = {{ global.mfa_day = 1 }} }}
    set_global_flag = cwic_ft_obs_enabled
    if = {{ limit = {{ cwic_economy_disabled = yes }} log = "MFA;mode;disabled" }} else = {{ log = "MFA;mode;enabled" }}
    every_owned_state = {{ add_extra_state_shared_building_slots = 5 }}
    {probes(items)}
    set_variable = {{ lower_middle_tax_level_value = 5 }} set_variable = {{ corporate_tax_level_value = 5 }}
    refresh_lower_middle_tax_rate = yes refresh_corporate_tax_rate = yes
    set_variable = {{ currentMoney = 100 }} set_political_power = 500
   }}
   if = {{ limit = {{ check_variable = {{ global.mfa_day = 8 }} }}
    set_variable = {{ currentMoney = 0.2 }} set_political_power = 500 {snapshot('save', 'checkpoint')}
   }}
   if = {{ limit = {{ is_ai = no check_variable = {{ global.mfa_day > 8 }} }}
    if = {{ limit = {{ check_variable = {{ global.mfa_day = 9 }} }} {snapshot('save', 'restored')} }}
    if = {{ limit = {{ NOT = {{ check_variable = {{ mfa_tax_clicked = 1 }} }} }} set_variable = {{ currentMoney = 0.20001 }} }}
    else = {{
     add_to_variable = {{ mfa_since_tax = 1 }}
     if = {{ limit = {{ check_variable = {{ mfa_since_tax = 1 }} }} set_variable = {{ currentMoney = 3.5 }} }}
     if = {{ limit = {{ check_variable = {{ mfa_since_tax = 2 }} }} set_variable = {{ currentMoney = 3.50001 }} }}
    }}
    log = "MFA;human;[?global.mfa_day];[?currentMoney|.5];[?mfa_since_tax]"
   }}
   if = {{ limit = {{ is_ai = yes check_variable = {{ global.mfa_day = 10 }} }} log = "MFA;done;fresh" }}
  }}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced MAL fixture')
    (out / 'common/on_actions/zz_mfa.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_mfa.txt').write_text('last_date = 1950.1.1\ntests = { mfa_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.mfa_day = 8 } } } }\n')
    (out / 'descriptor.mod').write_text('name="MAL Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def records(path):
    result = {}
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if 'MFA;' in line:
            name, stage, *fields = line.split('MFA;', 1)[1].strip().split(';')
            key = name, stage
            if key in result:
                raise ValueError(f'duplicate {key}')
            result[key] = fields
    return result


def check(paths, mode):
    fresh, reload = map(records, paths)
    errors = []

    def row(data, name, stage):
        fields = data[name, stage]
        return dict(zip(LEDGER, (D(v.replace(',', '')) for v in fields), strict=True))

    def outcome(data, name, stage, paid):
        amount, pp, balance = CASES[name]
        a = row(data, name, stage + '_before')
        b = row(data, name, stage + '_after')
        want = dict(a)
        if paid:
            if mode == 'enabled':
                want['currentMoney'] -= D(amount)
            want['political_power'] -= pp
            # The dynamic variable reports magnitude. Only the human tax click crosses to the Chinese side.
            side = 1 if stage == 'click' and name == ACTION else -1
            want['power_balance_value'] = abs(side * a['power_balance_value'] + D(balance))
            if name in (EDU, SCHOOL, SERVICE):
                if stage == 'limit':
                    want['political_power'] += 50
                else:
                    want['public_services_level_value' if name == SERVICE else 'education_level_value'] += 1
            elif name == TAX:
                for field in ('lower_middle_tax_level_value', 'corporate_tax_level_value'):
                    want[field] = max(1, a[field] - 1)
            elif name == ACTION:
                want['CorruptionLevel'] = min(1, a['CorruptionLevel'] + D('.005'))
            elif name == RURAL:
                want['mfa_idea'] = 1
                want['mfa_slots'] += 1
        for field, target in want.items():
            if b[field] != target:
                errors.append(f'{name} {stage} {field}: {a[field]} -> {b[field]}, expected {target}')

    if ('mode', mode) not in fresh or ('done', 'fresh') not in fresh or any(k == 'activation' for k, _ in fresh):
        errors.append('wrong mode, incomplete fresh run or AI purchase')
    for name in CASES:
        for stage in ('negative', 'zero', 'below', 'exact', 'short_pp', 'paid', 'limit'):
            if stage == 'limit' and name not in (EDU, SCHOOL, SERVICE, TAX):
                continue
            paid = stage in ('paid', 'limit')
            if fresh.get((name, stage)) != [('yes' if paid else 'no')]:
                errors.append(f'{name} {stage}: incorrect gate')
            if stage in ('exact', 'short_pp', 'paid', 'limit'):
                outcome(fresh, name, stage, paid)
    saved, restored = row(fresh, 'save', 'checkpoint'), row(reload, 'save', 'restored')
    for field in LEDGER:
        if field != 'political_power' and saved[field] != restored[field]:
            errors.append(f'reload {field}: {saved[field]} -> {restored[field]}')
    for name in (TAX, ACTION):
        if row(reload, name, 'click_before')['currentMoney'] != D(CASES[name][0]) + D('.00001'):
            errors.append(f'{name}: expected a human purchase one unit above the price')
        outcome(reload, name, 'click', True)
    if not any(k == 'human' and D(fields[1]) >= 6 for (k, _), fields in reload.items()):
        errors.append('reload did not run through the shortened cooldown')
    print('\n'.join(errors) or 'check OK: gates, cash, PP, balance, rewards, debt, AI, reload and human purchases')
    return bool(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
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
