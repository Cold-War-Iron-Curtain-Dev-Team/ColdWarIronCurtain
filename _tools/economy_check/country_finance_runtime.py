"""Batch 2e: build DIR [--disabled] [--human-speed] or check --mode enabled|disabled FRESH.log RELOAD.log.

Start hands-off SOV in 1949 (23 May). Day 1 runs direct probes of fifteen migrated decisions in USA
or SOV scope: cash -1, 0, one tick below, exact and one tick above, PP one short and exact, stale
targets, timers, cancellation, duplicate expiry, concurrent states, the armor branches and the WGR
lock. Focus, ownership and tag prerequisites are replaced in the probe text only (listed in CASES).
Day 2 activates two fixture decisions carrying the oracle native modifiers for parity. Days 2-6 stage
SOV cash for the AI's 25 D farm (granted the ministry idea): -1, 0, 24.99999, 25, then 25.00001.
Reload the day-eight checkpoint as human SOV at human speed: Turkey costs exactly .3 D until the
first human tick after a blocked click, then .30001; Light Industry (timer shortened to three days,
focus replaced by a fixture flag) costs exactly 100 D, then 100.00001. Leave it running past the
June close and the light-industry expiry.
"""
import argparse
import re
import sys
from decimal import Decimal as D
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules
from ordinary_finance_census import COUNTRY_OWNERS, first, parse, render

MARK = 'CDF;'
LEDGER = ('currentMoney', 'political_power', 'currentDebt', 'debtTotalsArray^num', 'debtPaymentArray^num',
          'debtOwnerArray^num', 'CWIC_fx_reserves', 'cdf_m1', 'cdf_m2')
FILES = {'beijing': 'common/decisions/Beijing_pact_decisions.txt', 'c80': 'common/decisions/CWIC_1980_recovery.txt',
         'fin': 'common/decisions/FIN_1990s.txt', 'fre': 'common/decisions/FRE.txt',
         'huk': 'common/decisions/Huks_Insurgency.txt', 'ino': 'common/decisions/Indonesia.txt',
         'kmt': 'common/decisions/KMT_China_decisions.txt', 'prc': 'common/decisions/PRC_50s.txt',
         'pak': 'common/decisions/Pakistan_Elections_GUI_decsions.txt', 'sov': 'common/decisions/SOV.txt',
         'wgr': 'common/decisions/WGR.txt'}
AMALGAMATION = 'PRC_50s_socialist_transformation_Amalgamation_of_small_and_medium_sized_cooperatives'
EDUCATE = 'PRC_50s_socialist_transformation_Educate_farmers_on_the_advantages_of_cooperation'
TURKEY = 'SOV_Renounce_claims_on_Turkish_territory'
LIGHT = 'SOV_Capital_Investments_Into_Light_Industry'
FARM = 'SOV_KHR_Ext_sovnarkhoz_farm_construction'
LIGHT_FOCUS = 'has_completed_focus = SOV_accept_malenkovmolotovvoroshilov_agricultural_plan'


def flag(name, state=None):
    test = f'{state} = {{ has_state_flag = {name} }}' if state else f'has_country_flag = {name}'
    return f'if = {{ limit = {{ {test} }} add_to_temp_variable = {{ cdf_m = 1 }} }}'


def value(expression):
    return f'set_temp_variable = {{ cdf_m = {expression} }}'


# name: (file, scope, price, PP pass, PP short, PP delta when paid, substitutions, m1, m2, setup, paid m1/m2 delta)
# A delta of None means "changed" (a random draw); the reset effect restores the pre-stage state.
CASES = {
    'cwic80_district_grants': ('c80', 'USA', '0.5', 20, 19, -5, {}, flag('cwic80_district_grants'), '',
                               'clr_country_flag = cwic80_district_grants', (1, 0)),
    'FIN90_rural_relief': ('fin', 'USA', '1', 45, 44, -45, {}, value('FIN_90S_COALITION_SUPPORT'),
                           value('FIN_90S_DEPRESSION_SEVERITY'),
                           'set_variable = { FIN_90S_COALITION_SUPPORT = 50 } set_variable = { FIN_90S_DEPRESSION_SEVERITY = 50 }',
                           (6, -3)),
    'FRE_CEFEO_Land_Settlement': ('fre', 'USA', '0.05', 15, 14, 0, {'FROM': 'event_target:cdf_a'},
                                  'if = { limit = { event_target:cdf_a = { has_dynamic_modifier = { modifier = VIE_Mobilized_Civil_Action_Cadres } } } add_to_temp_variable = { cdf_m = 1 } }',
                                  value('stability'),
                                  'set_stability = 0.5 event_target:cdf_a = { remove_dynamic_modifier = { modifier = VIE_Mobilized_Civil_Action_Cadres } }',
                                  (1, D('-0.01'))),
    'huks_recruit_government_troops': ('huk', 'USA', '0.5', 200, 199, -200, {}, flag('cwic_paid_huks_recruit_government_troops'),
                                       '', 'clr_country_flag = cwic_paid_huks_recruit_government_troops', (1, 0)),
    'Indonesia_4': ('ino', 'USA', '0.15', 100, None, 0, {}, flag('cwic_paid_Indonesia_4'),
                    'if = { limit = { has_idea = INO_Bandung_Sea_of_Fire_2 } add_to_temp_variable = { cdf_m = 1 } }',
                    'clr_country_flag = cwic_paid_Indonesia_4 add_ideas = INO_Bandung_Sea_of_Fire_2', (1, 0)),
    AMALGAMATION: ('prc', 'USA', '1.5', D('3.6'), D('3.59999'), D('-3.6'), {}, flag('cwic_paid_' + AMALGAMATION), '',
                   f'clr_country_flag = cwic_paid_{AMALGAMATION} set_variable = {{ PRC_50s_socialist_transformation_mao_cost = 3.60 }}',
                   (1, 0)),
    EDUCATE: ('prc', 'USA', '0.1', 5, 4, -5, {}, flag('cwic_paid_' + EDUCATE), '', f'clr_country_flag = cwic_paid_{EDUCATE}',
              (1, 0)),
    TURKEY: ('sov', 'SOV', '0.3', 100, None, 0, {'stalin_dead': 'cdf_stalin_dead'},
             'if = { limit = { 793 = { is_core_of = SOV } } add_to_temp_variable = { cdf_m = 1 } }', '',
             'set_global_flag = cdf_stalin_dead add_state_core = 793', (-1, 0)),
    'FRE_ECO_Build_River_Levees': ('fre', 'USA', '0.05', 100, None, 0,
                                   {'FROM': 'event_target:cdf_a', 'has_completed_focus = FRE_ECO_River_Dikes': 'always = yes'},
                                   flag('cwic_paid_FRE_ECO_Build_River_Levees', 'event_target:cdf_a'),
                                   flag('cwic_paid_FRE_ECO_Build_River_Levees', 'event_target:cdf_b'),
                                   'event_target:cdf_a = { clr_state_flag = cwic_paid_FRE_ECO_Build_River_Levees }',
                                   (1, 0)),
    'Subsidize_Urban_State_Enterprises': ('kmt', 'USA', '30', 50, 49, -50,
                                          {'has_completed_focus = KMT_National_Corporations_Department': 'always = yes'},
                                          value('modifier@civilian_factory_use'),
                                          flag('cwic_paid_Subsidize_Urban_State_Enterprises'),
                                          'clr_country_flag = cwic_paid_Subsidize_Urban_State_Enterprises '
                                          'remove_dynamic_modifier = { modifier = CHI_Subsidize_Urban_State_Enterprises_modifier }',
                                          (2, 1)),
    LIGHT: ('sov', 'SOV', '100', 100, None, 0, {LIGHT_FOCUS: 'always = yes'}, value('modifier@consumer_goods_factor'),
            flag('cwic_paid_' + LIGHT), f'clr_country_flag = cwic_paid_{LIGHT} '
            f'remove_dynamic_modifier = {{ modifier = {LIGHT}_modifier }} clr_country_flag = completed_{LIGHT}',
            (D('0.05'), 1)),
    'WGR_Request_American_Armor': ('wgr', 'USA', '10', 150, 149, -150,
                                   {'FROM = { tag = USA }': 'always = yes',
                                    'has_completed_focus = WGR_Junta_Speidel_Receive_American_Tanks_and_Armored_Vehicles': 'has_country_flag = cdf_tanks',
                                    'has_completed_focus = WGR_Junta_Speidel_Receive_American_Anti_Tank_Weapons_and_TDs': 'has_country_flag = cdf_tds'},
                                   value('num_equipment@motorized_equipment_1'), '', 'set_country_flag = cdf_tanks', (200, 0)),
    'Reconstruction_of_Kiel': ('wgr', 'USA', '25', 201, 200, -200, {'owns_state = 1626': 'always = yes'},
                               flag('WGR_City_Currently_Being_Rebuilt'), flag('cwic_paid_Reconstruction_of_Kiel'),
                               'clr_country_flag = WGR_City_Currently_Being_Rebuilt clr_country_flag = cwic_paid_Reconstruction_of_Kiel',
                               (1, 1)),
    'PRC_Develope_Laos': ('beijing', 'USA', '200', 100, 99, -100,
                          {'has_completed_focus = PRC_SOV_Found_the_Bejing_Pact': 'always = yes',
                           'LAO = { is_subject_of = PRC }': 'always = yes'}, '', '', '', (0, 0)),
    'PAK_Build_Campaign_Infrastructure_in_Punjab': ('pak', 'USA', '5', 100, None, 0, {'tag = PAK': 'always = yes'},
                                                    value('440.PNA_Support'), '', 'set_variable = { 440.PNA_Support = 10 }',
                                                    (None, 0)),
}
CASH = (('negative', '-1'), ('zero', '0'), ('below', None), ('exact', None), ('paid', None))


def decisions():
    out = {}
    for key, path in FILES.items():
        for _, _, group, _ in parse((MOD / path).read_text(encoding='utf-8-sig')):
            for name, _, body, _ in group if isinstance(group, list) else ():
                if isinstance(body, list):
                    out[name] = body
    return out


def fields(body, subs):
    def sub(text):
        for old, new in subs.items():
            text = text.replace(old, new)
        return text
    get = lambda key: sub(render(first(body, key, [])))
    return {key: get(key) for key in ('custom_cost_trigger', 'available', 'complete_effect', 'remove_effect',
                                      'cancel_effect')}


def snapshot(case, stage, m1, m2):
    marks = ''.join(f'set_temp_variable = {{ cdf_m = 0 }} {m} set_temp_variable = {{ cdf_{n} = cdf_m }} '
                    for n, m in (('m1', m1), ('m2', m2)))
    return f'{marks}log = "{MARK}{case};{stage};' + ';'.join(f'[?{k}|.5]' for k in LEDGER) + '"'


def probe(name, case, f, stages):
    _, _, price, pp, short, _, _, m1, m2, setup, _ = case
    price = D(price)
    gate = f['custom_cost_trigger'] + ' ' + f['available']
    blocks = []
    for stage, cash, power in stages:
        blocks.append(f'{setup} set_variable = {{ currentMoney = {cash} }} set_political_power = {power} '
                      f'if = {{ limit = {{ {gate} }} log = "{MARK}{name};{stage};yes" }} '
                      f'else = {{ log = "{MARK}{name};{stage};no" }} '
                      f'{snapshot(name, stage + "_before", m1, m2)} {f["complete_effect"]} '
                      f'{snapshot(name, stage + "_after", m1, m2)}')
    return blocks


def extra(name, f, items):
    """Timer, cancellation, stale target and branch steps after the paid stage, in the same scope."""
    def step(label, effect):
        case = CASES[name]
        return f'{snapshot(name, label + "_before", case[7], case[8])} {effect} {snapshot(name, label + "_after", case[7], case[8])}'
    funded = 'set_variable = { currentMoney = 1000 } set_political_power = 500'
    if name == 'Indonesia_4':
        return [step('remove', f['remove_effect']), step('remove_again', f['remove_effect']),
                'add_ideas = INO_Bandung_Sea_of_Fire_2 set_variable = { currentMoney = 0.15 }',
                step('unpaid', f['complete_effect']), step('unpaid_remove', f['remove_effect']),
                funded, step('repaid', f['complete_effect']), step('cancel', f['cancel_effect']),
                step('cancel_remove', f['remove_effect'])]
    if name == EDUCATE or name in ('Subsidize_Urban_State_Enterprises', LIGHT):
        return [step('remove', f['remove_effect']), step('remove_again', f['remove_effect'])]
    if name == 'FRE_CEFEO_Land_Settlement':
        return [funded, step('stale_target', f['complete_effect'])]
    if name == 'FRE_ECO_Build_River_Levees':
        other = f['complete_effect'].replace('event_target:cdf_a', 'event_target:cdf_b')
        remove = f['remove_effect']
        return [funded, step('second_state', other), step('remove', remove), step('remove_again', remove),
                step('remove_second', remove.replace('event_target:cdf_a', 'event_target:cdf_b'))]
    if name == 'WGR_Request_American_Armor':
        return [funded, 'clr_country_flag = cdf_tanks set_country_flag = cdf_tds', step('td_branch', f['complete_effect']),
                funded, 'clr_country_flag = cdf_tds', step('neither', f['complete_effect']),
                'set_country_flag = cdf_tanks set_variable = { currentMoney = 10 }', step('stale_tanks', f['complete_effect']),
                'clr_country_flag = cdf_tanks']
    if name == 'Reconstruction_of_Kiel':
        frank = fields(items['Reconstruction_of_Frankfurt'], {'owns_state = 1630': 'always = yes'})
        return [funded, step('locked_other', frank['complete_effect']), step('other_remove', frank['remove_effect']),
                step('remove', f['remove_effect']), step('remove_again', f['remove_effect'])]
    return []


def probes(items):
    out = {'USA': [], 'SOV': []}
    for name, case in CASES.items():
        _, scope, price, pp, short, _, subs, *_ = case
        f = fields(items[name], subs)
        price = D(price)
        stages = [(stage, cash or (price - D('0.00001') if stage == 'below' else price if stage == 'exact'
                                    else price + D('0.00001')), pp) for stage, cash in CASH]
        if short is not None:
            stages.insert(4, ('short_pp', price + 1, short))
        blocks = probe(name, case, f, stages)
        if name == AMALGAMATION:
            for label, cost, power in (('pp15_short', 15, D('14.99999')), ('pp15', 15, 15), ('unset', 0, 500),
                                       ('negative_cost', -1, 500)):
                variant = (case[0], scope, case[2], power, None, 0, subs, case[7], case[8],
                           case[9].replace('= 3.60', f'= {cost}'), case[10])
                cash = price + D('0.00001')
                blocks += probe(name, variant, f, [(label, cash, power)])
        blocks += extra(name, f, items)
        out[scope].append(' '.join(blocks))
    return out


def instrument(text, names):
    """Log every 2e activation; snapshot the two human-clicked SOV decisions around their completion."""
    items = parse(text)
    inserts = []
    for _, _, group, _ in items:
        for name, _, body, offset in group if isinstance(group, list) else ():
            if name not in names:
                continue
            start = text.index('complete_effect', offset)
            brace = text.index('{', start) + 1
            depth, pos = 1, brace
            while depth:
                depth += {'{': 1, '}': -1}.get(text[pos], 0)
                pos += 1
            before = f' log = "{MARK}activation;{name};[?currentMoney|.5];[?political_power|.5]"'
            after = ''
            if name in (TURKEY, LIGHT):
                m = CASES[name]
                before += ' ' + snapshot(name, 'click_before', m[7], m[8])
                after = ' ' + snapshot(name, 'click_after', m[7], m[8]) + f' set_country_flag = cdf_clicked_{name} '
            inserts += [(brace, before), (pos - 1, after)]
    for pos, add in sorted(inserts, reverse=True):
        text = text[:pos] + add + text[pos:]
    return text


def overlay_sov(text):
    start = text.index(f'{TURKEY} = {{')
    end = text.index('SOV_156_projects = {', start)
    text = text[:start] + text[start:end].replace('has_global_flag = stalin_dead', 'has_global_flag = cdf_stalin_dead') + text[end:]
    start = text.index(f'{LIGHT} = {{')
    end = text.index('SOV_Strengthen_MTS_Workers_Training = {', start)
    body = text[start:end].replace(LIGHT_FOCUS, 'has_country_flag = cdf_light').replace('days_remove = 180', 'days_remove = 3')
    if body.count('cdf_light') != 3 or 'days_remove = 3' not in body:
        raise ValueError('light industry fixture access not applied')
    return text[:start] + body + text[end:]


def overlay_categories(text):
    """The Malenkov category is hidden behind the same focus; reveal it with the fixture flag."""
    start = text.index('Malenkov_Plan_Decisions = {')
    old = f'visible = {{\n\t\t{LIGHT_FOCUS}\n\t}}'
    if text.count(old, start, start + 400) != 1:
        raise ValueError('Malenkov category gate not found')
    head, tail = text[:start], text[start:]
    return head + tail.replace(old, 'visible = {\n\t\thas_country_flag = cdf_light\n\t}', 1)


def build(directory, disabled, human_speed):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/decisions/categories', 'common/bookmarks', 'common/defines',
                'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    if not human_speed:
        (out / 'common/defines/zz_cdf.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')
    from ordinary_finance_census import Mod, census
    oracle = Mod('64710ea523')
    names = {r['container'] for r in census(oracle.rev, oracle) if r['subbatch'] == '2e country decisions'}
    for path in COUNTRY_OWNERS:
        text = (MOD / path).read_text(encoding='utf-8-sig').replace('\r\n', '\n')
        if path == FILES['sov']:
            text = overlay_sov(text)
        (out / path).write_text(instrument(text, names), encoding='utf-8')
    categories = 'common/decisions/categories/SOV_decision_categories.txt'
    (out / categories).write_text(overlay_categories((MOD / categories).read_text(encoding='utf-8-sig')
                                                     .replace('\r\n', '\n')), encoding='utf-8')
    items = decisions()
    blocks = probes(items)
    (out / 'common/decisions/categories/zz_cdf.txt').write_text(
        'cdf_parity = { priority = 99999 icon = generic_construction allowed = { tag = USA } }\n')
    (out / 'common/decisions/zz_cdf.txt').write_text('cdf_parity = {\n' + ''.join(
        f' cdf_native_{kind} = {{ icon = generic_construction allowed = {{ tag = USA }} visible = {{ always = no }} '
        f'cost = 0 days_remove = 2 modifier = {{ {mod} }} complete_effect = {{ log = "{MARK}parity;{kind};activated" }} }}\n'
        for kind, mod in (('cic', 'civilian_factory_use = 2'), ('cg', 'consumer_goods_factor = 0.05'))) + '}\n')
    parity = (f'log = "{MARK}parity;[?global.cdf_day];[?modifier@civilian_factory_use|.5];'
              f'[?modifier@consumer_goods_factor|.5];[?num_of_civilian_factories_available_for_projects|.5]"')
    stages = {2: '-1', 3: '0', 4: '24.99999', 5: '25'}
    pins = ' '.join(f'if = {{ limit = {{ check_variable = {{ global.cdf_day = {d} }} }} set_variable = {{ currentMoney = {c} }} }}'
                    for d, c in stages.items())
    actions = f'''on_actions = {{
 on_startup = {{ effect = {{ USA = {{ set_variable = {{ currentMoney = 0 }} }} SOV = {{ set_variable = {{ currentMoney = 0 }} }} }} }}
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.cdf_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.cdf_day = 1 }} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}
   USA = {{
    capital_scope = {{ save_event_target_as = cdf_a }}
    random_owned_state = {{ limit = {{ is_capital = no }} save_event_target_as = cdf_b }}
    {' '.join(blocks['USA'])}
    set_variable = {{ currentMoney = 0 }} set_political_power = 500
   }}
   SOV = {{
    {' '.join(blocks['SOV'])}
    clr_global_flag = cdf_stalin_dead set_variable = {{ currentMoney = 0 }} set_political_power = 500
   }}
  }}
  USA = {{ if = {{ limit = {{ check_variable = {{ global.cdf_day < 7 }} }} {parity} }}
   if = {{ limit = {{ check_variable = {{ global.cdf_day = 2 }} }} activate_decision = cdf_native_cic activate_decision = cdf_native_cg {parity} }} }}
  SOV = {{
   if = {{ limit = {{ is_ai = yes check_variable = {{ global.cdf_day > 1 }} check_variable = {{ global.cdf_day < 8 }} }}
    if = {{ limit = {{ check_variable = {{ global.cdf_day = 2 }} }} add_ideas = SOV_KHR_Ext_Agriculture_Ministry_Dissolved }}
    log = "{MARK}ai;[?global.cdf_day];[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num]"
    {pins}
    if = {{ limit = {{ check_variable = {{ global.cdf_day > 5 }} }} set_variable = {{ currentMoney = 25.00001 }} }}
   }}
   if = {{ limit = {{ check_variable = {{ global.cdf_day = 8 }} }}
    set_variable = {{ global.cdf_ckpt = 1 }} set_variable = {{ currentMoney = 0.3 }} set_political_power = 500
    {snapshot('save', 'checkpoint', '', '')}
   }}
   if = {{ limit = {{ is_ai = no check_variable = {{ global.cdf_day > 8 }} }}
    add_to_variable = {{ global.cdf_human = 1 }}
    if = {{ limit = {{ check_variable = {{ global.cdf_human = 1 }} }} {snapshot('save', 'restored', '', '')} add_state_core = 793 }}
    set_global_flag = cdf_stalin_dead set_country_flag = cdf_light
    if = {{ limit = {{ NOT = {{ has_country_flag = cdf_clicked_{TURKEY} }} }}
     if = {{ limit = {{ check_variable = {{ global.cdf_human = 1 }} }} set_variable = {{ currentMoney = 0.3 }} }}
     else = {{ set_variable = {{ currentMoney = 0.30001 }} }}
    }}
    else_if = {{ limit = {{ NOT = {{ has_country_flag = cdf_clicked_{LIGHT} }} }}
     add_to_variable = {{ cdf_light_ticks = 1 }}
     if = {{ limit = {{ check_variable = {{ cdf_light_ticks = 1 }} }} set_variable = {{ currentMoney = 100 }} }}
     else = {{ set_variable = {{ currentMoney = 100.00001 }} }}
    }}
    set_temp_variable = {{ cdf_m = 0 }} {CASES[LIGHT][8]}
    log = "{MARK}human;[?global.cdf_day];[?currentMoney|.5];[?political_power|.5];[?modifier@consumer_goods_factor|.5];[?cdf_m]"
   }}
  }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "{MARK}close;[GetDateText]" }}
  if = {{ limit = {{ SOV = {{ is_ai = yes }} check_variable = {{ global.cdf_day = 11 }} }} log = "{MARK}done;fresh" }}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced 2e fixture')
    (out / 'common/on_actions/zz_cdf.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_cdf.txt').write_text('last_date = 1950.1.1\ntests = { cdf_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.cdf_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Country Decision Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def records(path):
    result = {}
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if MARK in line:
            name, stage, *rest = line.split(MARK, 1)[1].strip().split(';')
            key = name, stage
            if name in ('activation', 'ai', 'human', 'parity', 'close'):
                result.setdefault(key, []).append(rest)
                continue
            if key in result:
                raise ValueError(f'duplicate {key}')
            result[key] = rest
    return result


def check(paths, mode):
    fresh, reload = map(records, paths)
    errors = []

    def row(data, name, stage):
        return dict(zip(LEDGER, (D(v.replace(',', '')) for v in data[name, stage]), strict=True))

    def expect(data, name, stage, money=0, pp=0, m1=0, m2=0):
        a, b = row(data, name, stage + '_before'), row(data, name, stage + '_after')
        want = dict(a)
        want['currentMoney'] += money if mode == 'enabled' else 0
        want['political_power'] += pp
        for key, delta in (('cdf_m1', m1), ('cdf_m2', m2)):
            if delta is None:
                if b[key] == a[key]:
                    errors.append(f'{name} {stage} {key}: unchanged, expected a draw')
                want[key] = b[key]
            else:
                want[key] += delta
        for key in LEDGER:
            if b[key] != want[key]:
                errors.append(f'{name} {stage} {key}: {a[key]} -> {b[key]}, expected {want[key]}')

    if ('mode', mode) not in fresh or ('done', 'fresh') not in fresh:
        errors.append('wrong mode or incomplete fresh run')
    for name, case in CASES.items():
        price, short, pp, delta = D(case[2]), case[4], case[5], case[10]
        stages = ['negative', 'zero', 'below', 'exact'] + (['short_pp'] if short is not None else []) + ['paid']
        for stage in stages:
            paid = stage == 'paid'
            if fresh.get((name, stage)) != ['yes' if paid else 'no']:
                errors.append(f'{name} {stage}: incorrect gate {fresh.get((name, stage))}')
            if paid:
                expect(fresh, name, stage, -price, pp, *delta)
            else:
                expect(fresh, name, stage)
    flagged = lambda *steps: [expect(fresh, *s) for s in steps]
    ino = 'Indonesia_4'
    flagged((ino, 'remove', 0, 0, -1, -1), (ino, 'remove_again'), (ino, 'unpaid'), (ino, 'unpaid_remove'),
            (ino, 'repaid', D('-0.15'), 0, 1, 0), (ino, 'cancel', 0, 0, -1, 0), (ino, 'cancel_remove'))
    flagged((EDUCATE, 'remove', 0, 0, -1, 0), (EDUCATE, 'remove_again'))
    flagged(('Subsidize_Urban_State_Enterprises', 'remove', 0, 0, -2, -1), ('Subsidize_Urban_State_Enterprises', 'remove_again'))
    flagged((LIGHT, 'remove', 0, 0, D('-0.05'), -1), (LIGHT, 'remove_again'))
    flagged(('FRE_CEFEO_Land_Settlement', 'stale_target'))
    lev = 'FRE_ECO_Build_River_Levees'
    flagged((lev, 'second_state', D('-0.05'), 0, 0, 1), (lev, 'remove', 0, 0, -1, 0), (lev, 'remove_again'),
            (lev, 'remove_second', 0, 0, 0, -1))
    arm = 'WGR_Request_American_Armor'
    flagged((arm, 'td_branch', -10, -150, 200, 0), (arm, 'neither'), (arm, 'stale_tanks'))
    kiel = 'Reconstruction_of_Kiel'
    flagged((kiel, 'locked_other'), (kiel, 'other_remove'), (kiel, 'remove', 0, 0, -1, -1), (kiel, 'remove_again'))
    for label, paid, pp in (('pp15_short', False, 0), ('pp15', True, -15), ('unset', False, 0), ('negative_cost', False, 0)):
        if fresh.get((AMALGAMATION, label)) != ['yes' if paid else 'no']:
            errors.append(f'{AMALGAMATION} {label}: incorrect gate')
        expect(fresh, AMALGAMATION, label, D('-1.5') if paid else 0, pp, 1 if paid else 0, 0)
    native = fresh.get(('parity', 'cic'), []) + fresh.get(('parity', 'cg'), [])
    days = {int(key[1]): [[D(v.replace(',', '')) for v in r] for r in recs]
            for key, recs in fresh.items() if key[0] == 'parity' and key[1].isdigit()}
    if len(native) != 2:
        errors.append('native fixture decisions did not activate')
    if not all(d in days for d in (1, 3, 6)):
        errors.append('missing parity samples')
    else:
        base, active, after = days[1][0], days[3][0], days[6][0]
        if [active[0] - base[0], active[1] - base[1]] != [2, D('0.05')] or after[:2] != base[:2]:
            errors.append(f'native modifier parity: day 1 {base}, day 3 {active}, day 6 {after}')
    activations = [(key[1], r[0]) for key, recs in fresh.items() if key[0] == 'activation' for r in recs]
    if activations != [(FARM, '25.00001')]:
        errors.append(f'fresh activations {activations}, expected one AI farm purchase at 25.00001')
    saved, restored = row(fresh, 'save', 'checkpoint'), row(reload, 'save', 'restored')
    for key in LEDGER:
        if key != 'political_power' and saved[key] != restored[key]:
            errors.append(f'reload {key}: {saved[key]} -> {restored[key]}')
    for name, price, deltas in ((TURKEY, '0.3', (-1, 0)), (LIGHT, '100', (D('0.05'), 1))):
        if row(reload, name, 'click_before')['currentMoney'] != D(price) + D('0.00001'):
            errors.append(f'{name}: expected one human purchase one tick above the price')
        expect(reload, name, 'click', -D(price), 0, *deltas)
    clicked = row(reload, LIGHT, 'click_before')
    human = [(int(day), D(cg), m) for (key, day), recs in reload.items() if key == 'human' for _, _, cg, m in recs]
    if not any(cg == clicked['cdf_m1'] and m == '0' and day > 3 for day, cg, m in human
               if any(m2 == '1' and d2 < day for d2, _, m2 in human)):
        errors.append(f'light industry did not expire after reload: {human}')
    print('\n'.join(errors) or 'check OK: gates, PP, cash, debt, timers, cancellation, targets, branches, '
                               'lock, parity, AI, reload and human purchases')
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
