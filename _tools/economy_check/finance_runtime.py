"""Build and inspect a disposable, in-engine Finance acceptance overlay.

    python _tools/economy_check/finance_runtime.py build DIR
    python _tools/economy_check/finance_runtime.py check --mode enabled FRESH.log RELOAD.log

The overlay mutates DDR and must only be used in an isolated scratch profile. Each Struggle for
Africa row runs against the pre-migration legacy effect from the same opening state as its oracle.
"""
import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

MARKER = 'CWIC_FIN_ACCEPT;'
COLUMNS = (
    ('cash', 'currentMoney'), ('debt', 'currentDebt'), ('payment', 'currentDebtPayments'),
    ('fx', 'CWIC_fx_reserves'), ('totals_n', 'debtTotalsArray^num'), ('totals_0', 'debtTotalsArray^0'),
    ('payments_n', 'debtPaymentArray^num'), ('payments_0', 'debtPaymentArray^0'),
    ('owners_n', 'debtOwnerArray^num'), ('owners_0', 'debtOwnerArray^0'),
    ('status_n', 'debtOwnerDomesticStatusArray^num'), ('status_0', 'debtOwnerDomesticStatusArray^0'),
    ('interest_n', 'debtInterestArray^num'), ('interest_0', 'debtInterestArray^0'),
    ('pp', 'political_power'), ('stability', 'stability'), ('war', 'has_war_support'),
    ('pop', 'party_popularity@communism'), ('education', 'education_level_value'),
    ('deck_n', 'CURRENT_GDR_CARD_DECK^num'), ('hand', 'fa_hand'),
    ('decisions_n', 'ddr_current_card_decisions^num'), ('decision', 'fa_decision'),
    ('selected', 'GDR_CURRENT_CARD_VALUE'), ('mods', 'fa_mods'), ('flags', 'fa_flags'),
    ('idea', 'fa_idea'), ('bop', 'fa_bop'), ('op_wgr', 'fa_op_wgr'), ('op_wgr_in', 'fa_op_wgr_in'),
    ('op_alg', 'fa_op_alg'), ('op_alg_in', 'fa_op_alg_in'), ('op_cmr', 'fa_op_cmr'),
    ('op_cmr_in', 'fa_op_cmr_in'), ('preview', 'fa_preview'))
FIELDS = tuple(name for name, _ in COLUMNS)
LEDGER = FIELDS[1:14]
REWARDS = ('pp', 'stability', 'war', 'pop', 'education', 'mods', 'flags', 'idea', 'bop',
           'op_wgr', 'op_wgr_in', 'op_alg', 'op_alg_in', 'op_cmr', 'op_cmr_in')
MODIFIERS = ('gdr_african_education_program_modifier', 'gdr_african_field_ops_modifier',
             'gdr_trade_liberalization_modifier', 'gdr_africa_trade_focus_modifier',
             'gdr_clandestine_africa_ops_modifier', 'gdr_radio_africa_modifier', 'local_agitprop_drive',
             'gdr_kikuyu_training_program_modifier', 'gdr_underground_syndicalist_print_modifier')
FLAGS = ('gdr_recognized_fln', 'gdr_fln_arms_support', 'gdr_support_bamileke', 'flag_name_here')
COSTS = {1: '.10', 2: '.15', 3: None, 4: '.05', 5: '.08', 6: None, 7: '.20', 8: '.05', 9: None,
         10: '.10', 11: '.12', 12: '.04'}
# Independent expectations per decision: modifier bits, flag bits, timed idea, support bucket,
# communist popularity, war support and education changes.
EXPECTED = {1: (1, 8, 0, 1, '.01', 0, 0), 2: (2, 8, 0, 0, '.02', 1, 0), 3: (4, 8, 0, 0, '.01', 0, 0),
            4: (0, 1, 0, 0, 0, 0, 0), 5: (12, 8, 0, 0, 0, 0, 0), 6: (0, 8, 0, 0, '.01', 0, 0),
            7: (16, 2, 0, 0, 0, 0, 0), 8: (32, 8, 1, 0, '.01', 0, 0), 9: (68, 8, 0, 0, '.02', 0, 0),
            10: (128, 8, 0, 2, 0, 0, 1), 11: (0, 4, 0, 1, 0, 0, 0), 12: (256, 8, 1, 0, 0, 0, 0)}
# Effects of each row before the Finance migration (b3c54ad407), money call included.
LEGACY = {
    1: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.1 } cwic_change_money = yes
add_stability = 0.01
add_popularity = { ideology = communism popularity = 0.01 }
add_dynamic_modifier = { modifier = gdr_african_education_program_modifier days = 365 }
add_power_balance_value = { id = GDR_Government_Support value = 0.04 tooltip_side = DDR_government_approval }''',
    2: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.15 } cwic_change_money = yes
add_war_support = 0.02
add_popularity = { ideology = communism popularity = 0.02 }
add_dynamic_modifier = { modifier = gdr_african_field_ops_modifier days = 365 }''',
    3: '''add_political_power = -15
add_stability = -0.01
add_popularity = { ideology = communism popularity = 0.01 }
custom_effect_tooltip = gdr_africa_propaganda_tt
add_dynamic_modifier = { modifier = gdr_trade_liberalization_modifier days = 730 }''',
    4: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.05 } cwic_change_money = yes
set_country_flag = gdr_recognized_fln
clr_country_flag = flag_name_here
add_opinion_modifier = { target = ALG modifier = gdr_recognition_of_fln_opinion }''',
    5: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.08 } cwic_change_money = yes
add_dynamic_modifier = { modifier = gdr_africa_trade_focus_modifier days = 730 }
add_dynamic_modifier = { modifier = gdr_trade_liberalization_modifier days = 730 }''',
    6: '''add_political_power = -15
add_stability = -0.01
add_popularity = { ideology = communism popularity = 0.01 }
custom_effect_tooltip = gdr_western_arms_propaganda_tt
add_stability = 0.01''',
    7: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.2 } cwic_change_money = yes
set_country_flag = gdr_fln_arms_support
clr_country_flag = flag_name_here
add_opinion_modifier = { target = ALG modifier = gdr_fln_arms_support_opinion }
add_dynamic_modifier = { modifier = gdr_clandestine_africa_ops_modifier days = 365 }''',
    8: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.05 } cwic_change_money = yes
add_popularity = { ideology = communism popularity = 0.01 }
add_dynamic_modifier = { modifier = gdr_radio_africa_modifier days = 730 }
add_timed_idea = { idea = local_intellectual_mobilization days = 365 }
add_opinion_modifier = { target = WGR modifier = gdr_western_blame_penalty }''',
    9: '''add_political_power = -15
add_popularity = { ideology = communism popularity = 0.02 }
custom_effect_tooltip = gdr_mau_mau_condemn_tt
add_dynamic_modifier = { modifier = local_agitprop_drive days = 120 }
add_dynamic_modifier = { modifier = gdr_trade_liberalization_modifier days = 730 }''',
    10: '''increase_education_rate = yes
add_political_power = -15
set_temp_variable = { money_change_temp = -0.1 } cwic_change_money = yes
add_dynamic_modifier = { modifier = gdr_kikuyu_training_program_modifier days = 730 }
add_power_balance_value = { id = GDR_Government_Support value = 0.1 tooltip_side = DDR_government_approval }''',
    11: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.12 } cwic_change_money = yes
set_country_flag = gdr_support_bamileke
clr_country_flag = flag_name_here
add_opinion_modifier = { target = CMR modifier = gdr_bamileke_autonomy_support }
add_power_balance_value = { id = GDR_Government_Support value = 0.04 tooltip_side = DDR_government_approval }''',
    12: '''add_political_power = -15
set_temp_variable = { money_change_temp = -0.04 } cwic_change_money = yes
add_dynamic_modifier = { modifier = gdr_underground_syndicalist_print_modifier days = 365 }
add_timed_idea = { idea = local_intellectual_mobilization days = 365 }''',
}
PAID = tuple(d for d, cost in COSTS.items() if cost)
FREE = tuple(d for d, cost in COSTS.items() if not cost)
PAID_CASES = ('below', 'exact', 'above', 'zero', 'negative', 'pp15', 'pp16', 'stale_funds', 'wrong_card',
              'stale_selection', 'missing_hand', 'wrong_list', 'wrong_row', 'hidden', 'map',
              'control', 'success', 'duplicate', 'repeat')
FREE_CASES = ('zero', 'negative', 'pp15', 'wrong_card', 'hidden', 'control', 'success', 'duplicate', 'repeat')
ACCEPTS = {'above', 'pp16', 'success', 'repeat', 'reload_success', 'reload_above', 'edu_cap'}
FREE_ACCEPTS = {'zero', 'negative'}
D = Decimal
STEP = D('.00001')


def money(value):
    return f'{D(value):.5f}'


def case_names():
    names = [f'{kind}_{d}' for d in PAID for kind in PAID_CASES]
    names += [f'{kind}_{d}' for d in FREE for kind in FREE_CASES]
    names += ['edu_cap_control', 'edu_cap', 'row_negative', 'row_overflow', 'mandatory', 'api', 'grant',
              'legacy_exact', 'pre_save', 'reload_duplicate']
    names += [f'reload_success_{d}' for d in COSTS] + [f'reload_exact_{d}' for d in PAID]
    names += [f'reload_above_{d}' for d in PAID]
    return names


CASES = {name: number for number, name in enumerate(case_names())}


def support_effects():
    bits = '\n'.join(f'if = {{ limit = {{ has_dynamic_modifier = {{ modifier = {m} }} }} add_to_temp_variable = {{ fa_mods = {2 ** k} }} }}'
                     for k, m in enumerate(MODIFIERS))
    flags = '\n'.join(f'if = {{ limit = {{ has_country_flag = {f} }} add_to_temp_variable = {{ fa_flags = {2 ** k} }} }}'
                      for k, f in enumerate(FLAGS))
    opinions = '\n'.join(f'''set_temp_variable = {{ fa_op_{tag.lower()} = -999 }}
set_temp_variable = {{ fa_op_{tag.lower()}_in = -999 }}
if = {{ limit = {{ country_exists = {tag} }} set_temp_variable = {{ fa_op_{tag.lower()} = opinion@{tag} }} set_temp_variable = {{ fa_op_{tag.lower()}_in = {tag}.opinion@DDR }} }}'''
                         for tag in ('WGR', 'ALG', 'CMR'))
    values = ';'.join(f'[?{expr}|.5]' for _, expr in COLUMNS)
    removals = '\n'.join(f'remove_dynamic_modifier = {{ modifier = {m} }}' for m in MODIFIERS)
    return f'''fa_snap = {{
set_temp_variable = {{ fa_mods = 0 }}
{bits}
set_temp_variable = {{ fa_flags = 0 }}
{flags}
set_temp_variable = {{ fa_idea = 0 }}
if = {{ limit = {{ has_idea = local_intellectual_mobilization }} set_temp_variable = {{ fa_idea = 1 }} }}
set_temp_variable = {{ fa_bop = 9 }}
if = {{ limit = {{ power_balance_value = {{ id = GDR_Government_Support value > -0.00001 }} power_balance_value = {{ id = GDR_Government_Support value < 0.00001 }} }} set_temp_variable = {{ fa_bop = 0 }} }}
if = {{ limit = {{ power_balance_value = {{ id = GDR_Government_Support value > 0.03999 }} power_balance_value = {{ id = GDR_Government_Support value < 0.04001 }} }} set_temp_variable = {{ fa_bop = 1 }} }}
if = {{ limit = {{ power_balance_value = {{ id = GDR_Government_Support value > 0.09999 }} power_balance_value = {{ id = GDR_Government_Support value < 0.10001 }} }} set_temp_variable = {{ fa_bop = 2 }} }}
set_temp_variable = {{ fa_hand = 0 }}
if = {{ limit = {{ is_in_array = {{ CURRENT_GDR_CARD_DECK = 1 }} }} set_temp_variable = {{ fa_hand = 1 }} }}
{opinions}
set_temp_variable = {{ fa_decision = -1 }}
set_temp_variable = {{ fa_preview = 0 }}
if = {{
 limit = {{ check_variable = {{ fa_row > -1 }} check_variable = {{ fa_row < ddr_current_card_decisions^num }} }}
 set_temp_variable = {{ fa_decision = ddr_current_card_decisions^fa_row }}
 set_temp_variable = {{ i = fa_row }}
 if = {{ limit = {{ gdr_card_decision_enabled = yes }} set_temp_variable = {{ fa_preview = 1 }} }}
}}
log = "{MARKER}row;[?fa_case|.0];[?fa_phase|.0];{values}"
}}
fa_prep = {{
set_variable = {{ CWIC_fx_reserves = 91 }}
set_variable = {{ currentDebt = 7 }}
set_variable = {{ currentDebtPayments = 0.2 }}
clear_array = debtTotalsArray
clear_array = debtPaymentArray
clear_array = debtOwnerArray
clear_array = debtOwnerDomesticStatusArray
clear_array = debtInterestArray
add_to_array = {{ debtTotalsArray = 7 }}
add_to_array = {{ debtPaymentArray = 0.2 }}
add_to_array = {{ debtOwnerArray = 1 }}
add_to_array = {{ debtOwnerDomesticStatusArray = 2 }}
add_to_array = {{ debtInterestArray = 0.05 }}
set_variable = {{ show_gdr_gui = 1 }}
set_variable = {{ DDR_Map_View = 0 }}
set_variable = {{ GDR_CURRENT_CARD_VALUE = 1 }}
clear_array = CURRENT_GDR_CARD_DECK
add_to_array = {{ CURRENT_GDR_CARD_DECK = 1 }}
add_card_id_1_decisions = yes
{removals}
clr_country_flag = gdr_recognized_fln
clr_country_flag = gdr_fln_arms_support
clr_country_flag = gdr_support_bamileke
set_country_flag = flag_name_here
remove_ideas = local_intellectual_mobilization
remove_opinion_modifier = {{ target = WGR modifier = gdr_western_blame_penalty }}
remove_opinion_modifier = {{ target = ALG modifier = gdr_recognition_of_fln_opinion }}
remove_opinion_modifier = {{ target = ALG modifier = gdr_fln_arms_support_opinion }}
remove_opinion_modifier = {{ target = CMR modifier = gdr_bamileke_autonomy_support }}
add_power_balance_value = {{ id = GDR_Government_Support value = -2 }}
add_power_balance_value = {{ id = GDR_Government_Support value = 1 }}
set_variable = {{ education_level_value = 10 }}
refresh_education_policy_rate = yes
set_stability = 0.5
set_war_support = 0.5
set_popularities = {{ communism = 50 maoism = 1 trotskyism = 1 socialist = 10 democratic = 8 liberal = 5 centrist = 5 conservative = 5 neutrality = 5 nationalist = 4 monarchism = 2 fascism = 2 islamism = 1 radical_shiaism = 1 }}
}}
'''


def snap(case, phase, row):
    return f'''set_temp_variable = {{ fa_case = {CASES[case]} }}
set_temp_variable = {{ fa_phase = {phase} }}
set_temp_variable = {{ fa_row = {row} }}
fa_snap = yes
'''


def prep(cash='1', pp=500):
    return f'''fa_prep = yes
set_variable = {{ currentMoney = {cash} }}
set_political_power = {pp}
'''


def action(case, row, setup='', before=''):
    return setup + before + snap(case, 0, row) + f'''set_temp_variable = {{ i = {row} }}
gdr_card_state_pseudo_decision_effect = yes
log = "{MARKER}temps;{CASES[case]};[?cwic_elective_cost|.5]"
''' + snap(case, 1, row)


def control(case, d, setup):
    return setup + snap(case, 0, d - 1) + LEGACY[d] + '\ngdr_consume_selected_card = yes\n' + snap(case, 1, d - 1)


def redraw():
    return '''set_variable = { CURRENT_GDR_CARD_DECK^0 = 1 }
set_variable = { GDR_CURRENT_CARD_VALUE = CURRENT_GDR_CARD_DECK^0 }
add_card_id_1_decisions = yes
'''


def family_cases(d):
    row, cost = d - 1, COSTS[d]
    other = 2 if d == 1 else 1
    common = {
        'pp15': prep('1', 15), 'wrong_card': prep() + 'add_to_array = { CURRENT_GDR_CARD_DECK = 2 }\nset_variable = { GDR_CURRENT_CARD_VALUE = 2 }\n',
        'hidden': prep() + 'set_variable = { show_gdr_gui = 0 }\n', 'zero': prep('0'), 'negative': prep('-1'),
    }
    text = []
    for kind in PAID_CASES if cost else FREE_CASES:
        name = f'{kind}_{d}'
        if kind == 'control':
            text.append(control(name, d, prep()))
        elif kind == 'duplicate':
            text.append(action(name, row))
        elif kind == 'repeat':
            text.append(action(name, row, before=redraw()))
        elif kind == 'success':
            text.append(action(name, row, prep()))
        elif kind in common:
            text.append(action(name, row, common[kind]))
        elif kind == 'below':
            text.append(action(name, row, prep(money(D(cost) - STEP))))
        elif kind == 'exact':
            text.append(action(name, row, prep(money(cost))))
        elif kind == 'above':
            text.append(action(name, row, prep(money(D(cost) + STEP))))
        elif kind == 'pp16':
            text.append(action(name, row, prep('1', 16)))
        elif kind == 'stale_funds':
            text.append(action(name, row, prep(), f'''set_temp_variable = {{ i = {row} }}
set_variable = {{ fa_stale_preview = 0 }}
if = {{ limit = {{ gdr_card_decision_enabled = yes }} set_variable = {{ fa_stale_preview = 1 }} }}
log = "{MARKER}preview;{d};[?fa_stale_preview|.0]"
set_variable = {{ currentMoney = {money(D(cost) - STEP)} }}
'''))
        elif kind == 'stale_selection':
            text.append(action(name, row, prep() + 'add_to_array = { CURRENT_GDR_CARD_DECK = 6 }\nset_variable = { GDR_CURRENT_CARD_VALUE = 6 }\nadd_card_id_6_decisions = yes\n'))
        elif kind == 'missing_hand':
            text.append(action(name, row, prep() + 'clear_array = CURRENT_GDR_CARD_DECK\nadd_to_array = { CURRENT_GDR_CARD_DECK = -1 }\n'))
        elif kind == 'wrong_list':
            text.append(action(name, row, prep() + 'add_card_id_7_decisions = yes\n'))
        elif kind == 'wrong_row':
            text.append(action(name, row, prep() + f'set_variable = {{ ddr_current_card_decisions^{row} = {other} }}\n'))
        elif kind == 'map':
            text.append(action(name, row, prep() + 'set_variable = { DDR_Map_View = 1 }\n'))
        else:
            raise AssertionError(kind)
    return ''.join(text)


def build(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    for sub in ('events', 'common/on_actions', 'common/scripted_effects', 'tests'):
        (directory / sub).mkdir(parents=True, exist_ok=True)
    edu = '''set_variable = { education_level_value = 20 }
refresh_education_policy_rate = yes
'''
    cases = ''.join(family_cases(d) for d in COSTS)
    cases += control('edu_cap_control', 10, prep() + edu) + action('edu_cap', 9, prep() + edu)
    cases += action('row_negative', -1, prep()) + action('row_overflow', 12, prep())
    direct = prep('0') + snap('mandatory', 0, 0) + '''set_variable = { ReserveMaxBorrowable = 10 }
set_variable = { ReserveCurrentInterestRate = 5 }
set_temp_variable = { money_change_temp = -0.5 }
cwic_change_money = yes
''' + snap('mandatory', 1, 0) + '''set_variable = { currentMoney = 1 }
''' + snap('api', 0, 0) + f'''set_temp_variable = {{ cwic_elective_cost = 0.1 }}
cwic_try_elective_spend = yes
log = "{MARKER}api;first;[?currentMoney|.5];[?cwic_elective_cost|.5];[?cwic_elective_paid|.5]"
cwic_try_elective_spend = yes
log = "{MARKER}api;again;[?currentMoney|.5];[?cwic_elective_cost|.5];[?cwic_elective_paid|.5]"
set_temp_variable = {{ cwic_elective_cost = 2 }}
cwic_try_elective_spend = yes
log = "{MARKER}api;poor;[?currentMoney|.5];[?cwic_elective_cost|.5];[?cwic_elective_paid|.5]"
''' + snap('api', 1, 0) + '''set_variable = { currentMoney = 1 }
''' + snap('grant', 0, 0) + f'''set_temp_variable = {{ money_change_temp = 0.25 }}
cwic_change_money = yes
log = "{MARKER}grant;[?currentMoney|.5]"
''' + snap('grant', 1, 0)
    legacy = prep('0.1') + snap('legacy_exact', 0, 0) + '''set_temp_variable = { money_change_temp = -0.1 }
cwic_change_money = yes
''' + snap('legacy_exact', 1, 0)
    fresh = f'''if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARKER}mode;disabled" }}
else = {{ log = "{MARKER}mode;enabled" }}
if = {{ limit = {{ is_ai = yes }} log = "{MARKER}actor;[THIS.GetTag];[GetDateText];ai" }}
else = {{ log = "{MARKER}actor;[THIS.GetTag];[GetDateText];human" }}
''' + cases + direct + legacy + action('pre_save', 9, prep()) + f'''
log = "{MARKER}fresh_done"
'''
    reload = action('reload_duplicate', 9)
    reload += ''.join(action(f'reload_success_{d}', d - 1, prep()) for d in COSTS)
    reload += ''.join(action(f'reload_exact_{d}', d - 1, prep(money(COSTS[d]))) for d in PAID)
    reload += ''.join(action(f'reload_above_{d}', d - 1, prep(money(D(COSTS[d]) + STEP))) for d in PAID)
    reload += f'log = "{MARKER}reload_done"\n'
    events = f'''add_namespace = cwic_fin_accept
country_event = {{
 id = cwic_fin_accept.1
 hidden = yes
 is_triggered_only = yes
 immediate = {{
{fresh}
 }}
}}
country_event = {{
 id = cwic_fin_accept.2
 hidden = yes
 is_triggered_only = yes
 immediate = {{
{reload}
 }}
}}
'''
    hooks = '''on_actions = {
 on_daily_USA = {
  effect = {
   add_to_variable = { global.fin_accept_day = 1 }
   if = { limit = { check_variable = { global.fin_accept_day = 1 } country_exists = DDR } DDR = { country_event = { id = cwic_fin_accept.1 } } }
   if = { limit = { check_variable = { global.fin_accept_day = 4 } country_exists = DDR } DDR = { country_event = { id = cwic_fin_accept.2 } } }
  }
 }
}
'''
    tests = '''last_date = 1950.1.1
tests = {
 finance_checkpoint = {
  success = { always = no }
  fail = { check_variable = { global.fin_accept_day = 2 } }
 }
}
'''
    (directory / 'events/cwic_finance_acceptance.txt').write_text(events, encoding='utf-8')
    (directory / 'common/scripted_effects/cwic_finance_acceptance.txt').write_text(support_effects(), encoding='utf-8')
    (directory / 'common/on_actions/cwic_finance_acceptance.txt').write_text(hooks, encoding='utf-8')
    (directory / 'tests/cwic_finance_acceptance.txt').write_text(tests, encoding='utf-8')
    print(directory)


def number(text):
    return D(text.replace(',', ''))


def parse(paths):
    names = {number: name for name, number in CASES.items()}
    rows, temps, api, markers, grants, modes, previews, actors = {}, {}, {}, [], [], [], {}, []
    for path in paths:
        for line in Path(path).read_text(encoding='utf-8-sig', errors='replace').splitlines():
            if MARKER not in line:
                continue
            pieces = line.split(MARKER, 1)[1].split(';')
            kind = pieces[0]
            if kind == 'row':
                if len(pieces) != 3 + len(FIELDS):
                    raise ValueError(f'{path}: malformed row: {line}')
                key = (names[int(number(pieces[1]))], 'before' if number(pieces[2]) == 0 else 'after')
                if key in rows:
                    raise ValueError(f'duplicate row {key}')
                rows[key] = dict(zip(FIELDS, map(number, pieces[3:])))
            elif kind == 'temps':
                temps[names[int(pieces[1])]] = number(pieces[2])
            elif kind == 'api':
                if len(pieces) != 5 or pieces[1] in api:
                    raise ValueError(f'{path}: malformed or duplicate API row')
                api[pieces[1]] = tuple(map(number, pieces[2:]))
            elif kind == 'grant':
                grants.append(number(pieces[1]))
            elif kind == 'mode':
                modes.append(pieces[1])
            elif kind == 'preview':
                previews[int(pieces[1])] = number(pieces[2])
            elif kind == 'actor':
                actors.append(pieces[1:])
            elif kind in ('fresh_done', 'reload_done', 'observer_enabled'):
                markers.append(kind)
            else:
                raise ValueError(f'{path}: unknown marker {kind}')
    return rows, temps, api, [m for m in markers if m != 'observer_enabled'], grants, modes, previews, actors


def classify(case):
    kind, _, tail = case.rpartition('_')
    return (kind, int(tail)) if tail.isdigit() else (case, 10)


def check_accept(case, before, after, mode, reference, failures):
    kind, d = classify(case)
    reset = kind != 'repeat'
    cost = D(COSTS[d] or 0) if mode == 'enabled' else D(0)
    for field in LEDGER:
        if before[field] != after[field]:
            failures.append(f'{case}: {field} changed {before[field]} -> {after[field]}')
    if after['cash'] != before['cash'] - cost:
        failures.append(f'{case}: cash {before["cash"]} -> {after["cash"]}, expected cost {cost}')
    pp = D(35) if case == 'edu_cap' else D(-15)
    if after['pp'] - before['pp'] != pp:
        failures.append(f'{case}: PP delta {after["pp"] - before["pp"]}, expected {pp}')
    if after['decisions_n'] != 0 or after['selected'] != -1 or after['hand'] != 0 or after['deck_n'] != before['deck_n']:
        failures.append(f'{case}: card not consumed exactly once')
    if before['preview'] != 1 or after['preview'] != 0:
        failures.append(f'{case}: preview {before["preview"]} -> {after["preview"]}, expected 1 -> 0')
    mods, flags, idea, bop, pop, war, education = EXPECTED[d]
    observed = (after['mods'], after['flags'], after['idea'], after['bop'] if reset else bop)
    if reset and (before['mods'] != 0 or before['flags'] != 8 or before['idea'] != 0 or before['bop'] != 0):
        failures.append(f'{case}: opening content state was not reset')
    if observed != (mods, flags, idea, bop):
        failures.append(f'{case}: modifiers/flags/idea/support {observed}, expected {(mods, flags, idea, bop)}')
    if after['pop'] - before['pop'] != D(pop):
        failures.append(f'{case}: communist popularity delta {after["pop"] - before["pop"]}, expected {pop}')
    if (after['war'] > before['war']) != bool(war) or (not war and after['war'] != before['war']):
        failures.append(f'{case}: war support {before["war"]} -> {after["war"]}')
    if after['education'] - before['education'] != (0 if case == 'edu_cap' else education):
        failures.append(f'{case}: education {before["education"]} -> {after["education"]}')
    if reference:
        control_before, control_after = reference
        for field in REWARDS if reset else ('pp', 'stability', 'war', 'pop', 'education'):
            if after[field] - before[field] != control_after[field] - control_before[field]:
                failures.append(f'{case}: {field} delta {after[field] - before[field]}, legacy '
                                f'{control_after[field] - control_before[field]}')


def check(paths, mode):
    rows, temps, api, markers, grants, modes, previews, actors = parse(paths)
    failures = []
    if len(paths) != 2:
        failures.append('require separate fresh and reload log segments')
    else:
        first = Path(paths[0]).read_text(encoding='utf-8-sig', errors='replace')
        second = Path(paths[1]).read_text(encoding='utf-8-sig', errors='replace')
        if MARKER + 'fresh_done' not in first or MARKER + 'reload_done' in first or MARKER + 'reload_done' not in second or MARKER + 'fresh_done' in second:
            failures.append('fresh and reload markers not separated by log segment')
    if len(actors) != 1 or actors[0][0] != 'DDR' or actors[0][-1] not in ('ai', 'human'):
        failures.append(f'unexpected actor: {actors}')
    else:
        print('actor:', ';'.join(actors[0]))
    if modes != [mode]:
        failures.append(f'game rule mode {modes}, expected {mode}')
    if previews != {d: D(1) for d in PAID}:
        failures.append(f'stale previews were not all eligible: {previews}')
    if markers != ['fresh_done', 'reload_done']:
        failures.append(f'incomplete or duplicate markers: {markers}')
    accepted = rejected = 0
    for case in CASES:
        if case in ('mandatory', 'api', 'grant', 'legacy_exact', 'edu_cap_control') or case.startswith('control_'):
            continue
        before, after = rows.get((case, 'before')), rows.get((case, 'after'))
        if before is None or after is None:
            failures.append(f'{case}: missing before/after')
            continue
        if temps.get(case) != 0:
            failures.append(f'{case}: cwic_elective_cost left at {temps.get(case)}')
        kind, d = classify(case)
        accept = kind in ACCEPTS or case == 'pre_save' or (kind in FREE_ACCEPTS and d in FREE)
        if accept:
            accepted += 1
            reference = None
            name = 'edu_cap_control' if case == 'edu_cap' else f'control_{d}'
            if kind != 'reload_success' and case != 'pre_save':
                reference = rows.get((name, 'before')), rows.get((name, 'after'))
                if None in reference:
                    failures.append(f'{case}: missing legacy control {name}')
                    reference = None
            check_accept(case, before, after, mode, reference, failures)
        else:
            rejected += 1
            for field in FIELDS:
                if before[field] != after[field]:
                    failures.append(f'{case}: {field} changed {before[field]} -> {after[field]}')
            if before['preview'] != 0:
                failures.append(f'{case}: preview {before["preview"]}, expected 0')
    for case in [f'control_{d}' for d in COSTS] + ['edu_cap_control']:
        row = rows.get((case, 'before'))
        if row is None or row['preview'] != 1:
            failures.append(f'{case}: opening row missing or not eligible')
    for d in PAID:
        for case, cash in ((f'below_{d}', D(COSTS[d]) - STEP), (f'exact_{d}', D(COSTS[d])),
                           (f'above_{d}', D(COSTS[d]) + STEP), (f'reload_exact_{d}', D(COSTS[d]))):
            row = rows.get((case, 'before'))
            if row is None or row['cash'] != cash:
                failures.append(f'{case}: opening cash was not {cash}')
        row = rows.get((f'above_{d}', 'after'))
        if row is not None and row['cash'] != (STEP if mode == 'enabled' else D(COSTS[d]) + STEP):
            failures.append(f'above_{d}: closing cash {row["cash"]}')
        if rows.get((f'pp15_{d}', 'before'), {}).get('pp') != 15:
            failures.append(f'pp15_{d}: PP boundary setup did not reach exactly 15')
    for d in FREE:
        for case in (f'zero_{d}', f'negative_{d}'):
            row = rows.get((case, 'before'))
            if row is None or row['cash'] > 0:
                failures.append(f'{case}: opening cash was positive')
    saved, loaded = rows.get(('pre_save', 'after')), rows.get(('reload_duplicate', 'before'))
    if saved and loaded:
        for field in ('mods', 'flags', 'idea', 'education', 'deck_n', 'hand', 'decisions_n', 'selected') + LEDGER:
            if saved[field] != loaded[field]:
                failures.append(f'reload: persisted {field} changed {saved[field]} -> {loaded[field]}')
    else:
        failures.append('reload: missing pre-save or post-load snapshot')
    before, after = rows.get(('legacy_exact', 'before')), rows.get(('legacy_exact', 'after'))
    if before is None or after is None:
        failures.append('legacy exact: missing before/after')
    else:
        expected = D(0) if mode == 'enabled' else before['cash']
        if after['cash'] != expected or after['debt'] != before['debt'] or after['totals_n'] != before['totals_n'] or after['fx'] != before['fx']:
            failures.append('legacy exact: unexpected cash, debt or FX')
    before, after = rows.get(('mandatory', 'before')), rows.get(('mandatory', 'after'))
    if before is None or after is None:
        failures.append('mandatory: missing before/after')
    elif mode == 'enabled':
        if after['debt'] != before['debt'] + D('.5'):
            failures.append('mandatory: expected 0.5 principal')
        for field in ('totals_n', 'payments_n', 'owners_n', 'status_n', 'interest_n'):
            if after[field] != before[field] + 1:
                failures.append(f'mandatory: {field} did not grow by one')
        for field in ('totals_0', 'payments_0', 'owners_0', 'status_0', 'interest_0', 'fx'):
            if before[field] != after[field]:
                failures.append(f'mandatory: existing {field} changed')
    elif any(before[field] != after[field] for field in FIELDS):
        failures.append('mandatory: Disabled changed state')
    for case in ('api', 'grant'):
        before, after = rows.get((case, 'before')), rows.get((case, 'after'))
        if before is None or after is None:
            failures.append(f'{case}: missing financial snapshots')
        elif any(before[field] != after[field] for field in LEDGER):
            failures.append(f'{case}: debt schedule or FX changed')
    expected_first = D('.9') if mode == 'enabled' else D('1')
    expected_api = {'first': (expected_first, D(0), D(1)),
                    'again': (expected_first, D(0), D(0)),
                    'poor': (expected_first, D(0), D(0))}
    if api != expected_api:
        failures.append(f'API rows {api}, expected {expected_api}')
    if grants != [D('1.25') if mode == 'enabled' else D('1')]:
        failures.append(f'grant {grants}')
    for failure in failures:
        print('FAIL', failure)
    if not failures:
        print(f'PASS {mode}: {rejected} rejected, {accepted} accepted against legacy controls, API and grant; reload marker present')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    b = subs.add_parser('build')
    b.add_argument('directory')
    c = subs.add_parser('check')
    c.add_argument('--mode', required=True, choices=('enabled', 'disabled'))
    c.add_argument('logs', nargs='+')
    args = parser.parse_args()
    try:
        if args.command == 'build':
            build(args.directory)
            return 0
        return int(check(args.logs, args.mode))
    except (OSError, ValueError, InvalidOperation, KeyError) as exc:
        print(f'ERROR {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
