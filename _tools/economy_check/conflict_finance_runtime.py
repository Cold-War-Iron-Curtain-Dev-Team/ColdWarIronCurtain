"""Build and inspect a disposable conflict-finance runtime overlay.

    python _tools/economy_check/conflict_finance_runtime.py build DIR
    python _tools/economy_check/conflict_finance_runtime.py check --mode enabled FRESH.log RELOAD.log

Run only in an isolated game profile. The overlay deliberately changes country and state data.
"""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conflict_finance_census as census

D = Decimal
STEP = D('0.00001')
BOUNDARIES = ('below', 'exact', 'above', 'zero', 'negative')
MARKER = 'CFA;'
LEDGER_VARS = ('currentMoney', 'currentDebt', 'currentDebtPayments', 'CWIC_fx_reserves',
               'debtTotalsArray^num', 'debtPaymentArray^num', 'debtOwnerArray^num',
               'debtOwnerDomesticStatusArray^num', 'debtInterestArray^num', 'political_power', 'cwic_elective_cost')
LEDGER = ';'.join(f'[?{name}|.5]' for name in LEDGER_VARS)


def tables():
    rows = census.census(census.ORACLE)
    malaya = [r for r in rows if r['system'] == 'malaya']
    vie = [r for r in rows if r['system'].startswith('vie_')]
    return malaya, vie


def boundaries(cost):
    return dict(zip(BOUNDARIES, (cost - STEP, cost, cost + STEP, D(0), D(-1))))


def displays():
    triggers = census.parse(census.read(census.ORACLE, census.VIE_TRIGGERS))
    result = {}
    for action, trigger in (('vie_open_diplomacy', 'VIE_Can_Open_Diplomacy_trigger'),
                            ('vie_promise_funds', 'VIE_Can_Promise_Funds_trigger')):
        body = next(v for n, _, v, _ in triggers if n == trigger)
        for _, _, clause, _ in census.first(body, 'OR'):
            text = census.render(clause)
            display = int(re.search(r'VIE_STATE_DISPLAY = (\d+)', text).group(1))
            state = int(re.search(r'\b(\d+) = \{ resistance <', text).group(1))
            result[action, display] = state
    return result


def debt_arrays(key, side):
    arrays = ('debtTotalsArray', 'debtPaymentArray', 'debtOwnerArray',
              'debtOwnerDomesticStatusArray', 'debtInterestArray')
    return '\n'.join(
        f'for_each_loop = {{ array = {name} index = cfa_ix '
        f'log = "CFA;array;{key};{side};{name};[?cfa_ix];[?{name}^cfa_ix|.5]" }}'
        for name in arrays)


def malaya_case(phase, row, case, cash, insurgency='normal', mla_cash='1'):
    number = row['id']
    state = 1892 if number == 1106 else 924 if number == 1203 else 960
    muslim = 50 if number == 1006 else 20
    active = 'set_country_flag' if insurgency == 'insurgency' or number in (1010, 1110) else 'clr_country_flag'
    owner = 'MLA' if number // 100 == 17 else 'SIA' if number // 100 == 19 else 'MAL'
    return f'''
clear_array = malaya_gui_decisions_list
add_to_array = {{ malaya_gui_decisions_list = {number} }}
set_temp_variable = {{ i = 0 }}
set_variable = {{ currentMoney = {cash} }}
set_political_power = 500
clr_country_flag = Recent_MLA_State_Decision
set_temp_variable = {{ cwic_elective_cost = 5 }}
set_temp_variable = {{ cfa_reward_id = 0 }}
MLA = {{ set_variable = {{ currentMoney = {mla_cash} }} {active} = active_insurgency }}
{owner} = {{ transfer_state = {state} }}
{state} = {{
 clr_state_flag = Decision_{number}_Completed
 set_state_flag = is_jungle_state
 add_core_of = SWK
 set_variable = {{ state_population_k = 100 }}
 set_variable = {{ StateBuddhismTotal = 20 }}
 set_variable = {{ StateMuslimTotal = {muslim} }}
 set_variable = {{ StateChristianTotal = 20 }}
 set_variable = {{ StateOtherTotal = 20 }}
 set_variable = {{ StateIslamSunni = 20 }}
 set_variable = {{ state_infrastructure = 0 }}
 set_variable = {{ emergency_control = 0 }}
}}
log = "CFA;row;{phase};{number};{case};{insurgency};{mla_cash};before;{LEDGER};[?MLA.currentMoney|.5]"
{debt_arrays(f'row;{phase};{number};{case};{insurgency};{mla_cash}', 'before')}
MLA = {{ log = "CFA;mla;{phase};{number};{case};{insurgency};{mla_cash};before;{LEDGER}" {debt_arrays(f'mla;{phase};{number};{case};{insurgency};{mla_cash}', 'before')} }}
{state} = {{
 if = {{ limit = {{ malaya_state_decision_enabled = yes }} ROOT = {{ log = "CFA;eligible;{phase};{number};{case};{insurgency};{mla_cash}" }} }}
 mla_malaya_state_pseudo_decision_effect = yes
}}
if = {{ limit = {{ check_variable = {{ cfa_reward_id = {number} }} }} log = "CFA;rowflag;{phase};{number};{case};{insurgency};{mla_cash}" }}
if = {{ limit = {{ has_country_flag = Recent_MLA_State_Decision }} log = "CFA;cooldown;{phase};{number};{case};{insurgency};{mla_cash}" }}
log = "CFA;row;{phase};{number};{case};{insurgency};{mla_cash};after;{LEDGER};[?MLA.currentMoney|.5]"
{debt_arrays(f'row;{phase};{number};{case};{insurgency};{mla_cash}', 'after')}
MLA = {{ log = "CFA;mla;{phase};{number};{case};{insurgency};{mla_cash};after;{LEDGER}" {debt_arrays(f'mla;{phase};{number};{case};{insurgency};{mla_cash}', 'after')} }}
'''


def vie_case(phase, row, case, cash, state):
    action, display = row['system'], row['id']
    effect = 'VIE_OpenDiplomacy_effect' if action == 'vie_open_diplomacy' else 'VIE_PromiseFunds_effect'
    trigger = 'VIE_Can_Open_Diplomacy_trigger' if action == 'vie_open_diplomacy' else 'VIE_Can_Promise_Funds_trigger'
    return f'''
set_variable = {{ currentMoney = {cash} }}
set_political_power = 500
set_variable = {{ VIE_STATE_DISPLAY = {display} }}
set_temp_variable = {{ cwic_elective_cost = 5 }}
transfer_state = {state}
clr_global_flag = Indochina_War_Over
set_variable = {{ global.Indochina_War_Next_Phase_B_Points = 0 }}
FRA = {{ set_variable = {{ StruggleInvolvedNationsIndochinaProEthnicScore = 0 }} }}
{state} = {{ remove_core_of = VIE add_core_of = FRA if = {{ limit = {{ NOT = {{ has_resistance = yes }} }} start_resistance = FRA }} add_compliance = -100 add_resistance = -100 set_building_level = {{ type = state_infrastructure level = 0 instant_build = yes }} }}
log = "CFA;vie;{phase};{action};{display};{case};before;{LEDGER};[?FRA.StruggleInvolvedNationsIndochinaProEthnicScore|.5];[?global.Indochina_War_Next_Phase_B_Points|.5]"
{debt_arrays(f'vie;{phase};{action};{display};{case}', 'before')}
if = {{ limit = {{ {trigger} = yes }} log = "CFA;vie_eligible;{phase};{action};{display};{case}" }}
{effect} = yes
log = "CFA;vie;{phase};{action};{display};{case};after;{LEDGER};[?FRA.StruggleInvolvedNationsIndochinaProEthnicScore|.5];[?global.Indochina_War_Next_Phase_B_Points|.5]"
{debt_arrays(f'vie;{phase};{action};{display};{case}', 'after')}
{state} = {{
 if = {{ limit = {{ compliance > 0 }} ROOT = {{ log = "CFA;vie_state;{phase};{action};{display};{case}" }} }}
 if = {{ limit = {{ state_infrastructure > 0 }} ROOT = {{ log = "CFA;vie_infra;{phase};{action};{display};{case}" }} }}
}}
'''


def malaya_matrix(phase, malaya):
    chunks = []
    for row in malaya:
        for case, cash in boundaries(row['debit_d']).items():
            chunks.append(malaya_case(phase, row, case, cash))
        if row['id'] == 1000:
            chunks.append(malaya_case(phase, row, 'above', row['debit_d'] + STEP, 'insurgency'))
        if row['id'] == 1104:
            for cash in ('0.07999', '0.08', '0.08001'):
                chunks.append(malaya_case(phase, row, 'above', row['debit_d'] + STEP, 'normal', cash))
    if phase == 'fresh':
        row = next(r for r in malaya if r['id'] == 1003)
        chunks.append(malaya_case(phase, row, 'above', row['debit_d'] + STEP, 'checkpoint'))
    return ''.join(chunks) + f'\nlog = "CFA;matrix_done;malaya;{phase}"\n'


def vie_matrix(phase, vie, states):
    return ''.join(vie_case(phase, r, case, cash, states[r['system'], r['id']])
                   for r in vie for case, cash in boundaries(r['gate_d']).items()) + \
        f'\nlog = "CFA;matrix_done;vie;{phase}"\n'


def ai_matrix(tag, number, cost):
    chunks = []
    for case, cash in boundaries(cost).items():
        chunks.append(f'''
clear_array = malaya_gui_decisions_list
add_to_array = {{ malaya_gui_decisions_list = {number} }}
set_variable = {{ currentMoney = {cash} }}
set_political_power = 500
clr_country_flag = Recent_MLA_State_Decision
MLA = {{ set_country_flag = active_insurgency }}
every_state = {{
 limit = {{ MAL_emergency_is_contest_state = yes }}
 set_variable = {{ emergency_control = -100 }}
}}
960 = {{
 set_state_flag = is_jungle_state
 set_variable = {{ emergency_control = 50 }}
 clr_state_flag = Decision_{number}_Completed
}}
log = "CFA;ai;{tag};{case};before;{LEDGER}"
{debt_arrays(f'ai;{tag};{case}', 'before')}
set_temp_variable = {{ MAL_emergency_ai_skip = 1 }}
for_loop_effect = {{
 start = 0
 end = 50
 value = cfa_attempt
 if = {{
  limit = {{ check_variable = {{ MAL_emergency_ai_skip = 1 }} NOT = {{ has_country_flag = Recent_MLA_State_Decision }} }}
  MAL_emergency_ai_turn = yes
 }}
}}
log = "CFA;ai;{tag};{case};after;{LEDGER}"
{debt_arrays(f'ai;{tag};{case}', 'after')}
if = {{ limit = {{ has_country_flag = Recent_MLA_State_Decision }} log = "CFA;ai_cooldown;{tag};{case}" }}
''')
    return ''.join(chunks)


def instrumented_malaya(rows):
    source = census.read(None, census.MALAYA)
    pattern = re.compile(r'(check_variable\s*=\s*\{\s*ROOT\.malaya_gui_decisions_list\^i\s*=\s*(\d+)\s*\}'
                         r'(?:(?!check_variable\s*=\s*\{\s*ROOT\.malaya_gui_decisions_list\^i).)*?'
                         r'mla_malaya_apply_decision\s*=\s*yes)', re.S)
    found = []

    def add_marker(match):
        number = int(match.group(2))
        found.append(number)
        return match.group(1) + f'\nROOT = {{ set_temp_variable = {{ cfa_reward_id = {number} }} }}'

    source = pattern.sub(add_marker, source)
    if sorted(found) != sorted(row['id'] for row in rows):
        raise ValueError('could not instrument every Malaya reward exactly once')
    return source


def build(directory):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/scripted_effects', 'history/units', 'tests'):
        (out / sub).mkdir(parents=True)
    malaya, vie = tables()
    states = displays()
    costs = {r['id']: r['debit_d'] for r in malaya}
    original = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain' / census.MALAYA
    encoding = 'utf-8-sig' if original.read_bytes().startswith(b'\xef\xbb\xbf') else 'utf-8'
    (out / census.MALAYA).write_text(instrumented_malaya(malaya), encoding=encoding)
    (out / 'descriptor.mod').write_text('name="Conflict Finance Acceptance"\nsupported_version="1.20.*"\n', encoding='utf-8')
    (out / 'history/units/CFA_fixture.txt').write_text('''division_template = {
 name = "CFA Fixture"
 regiments = { infantry = { x = 0 y = 0 } }
}
units = {
 division = { name = "CFA 1" location = 12215 division_template = "CFA Fixture" start_equipment_factor = 1 }
 division = { name = "CFA 2" location = 12215 division_template = "CFA Fixture" start_equipment_factor = 1 }
}
''', encoding='utf-8')
    (out / 'common/on_actions/zz_cfa_accept.txt').write_text(f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.cfa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.cfa_day = 1 }} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "CFA;mode;disabled" }} else = {{ log = "CFA;mode;enabled" }}
  }}
  if = {{ limit = {{ check_variable = {{ global.cfa_day = 2 }} }} set_variable = {{ global.cfa_ckpt = 1 }} log = "CFA;checkpoint;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.cfa_day = 3 }} }} set_variable = {{ global.cfa_ckpt = 2 }} }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "CFA;gdp;USA;[GetDateText];[?cwic_gdp_monthly|.5]" }}
  if = {{ limit = {{ check_variable = {{ global.cfa_day = 15 }} }} log = "CFA;done;[GetDateText]" }}
 }} }}
 on_daily_ENG = {{ effect = {{
  add_to_variable = {{ cfa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ cfa_day = 1 }} }}
   MAL = {{ complete_national_focus = MAL_Implement_the_Briggs_Plan complete_national_focus = MAL_Fortify_the_Rubber_Plantations add_equipment_to_stockpile = {{ type = infantry_equipment_0 amount = 50000 }} }}
   set_country_flag = gurkha_divisions_available
   add_equipment_to_stockpile = {{ type = infantry_equipment_0 amount = 50000 }}
   add_manpower = 10000
   load_oob = "CFA_fixture"
   960 = {{ add_building_construction = {{ type = radar_station level = 1 instant_build = yes }} add_building_construction = {{ type = air_base level = 1 instant_build = yes }} add_building_construction = {{ type = industrial_complex level = 1 instant_build = yes }} }}
   1704 = {{ add_building_construction = {{ type = radar_station level = 1 instant_build = yes }} }}
   {malaya_matrix('fresh', malaya)}
  }}
  if = {{ limit = {{ check_variable = {{ cfa_day = 3 }} }} if = {{ limit = {{ has_country_flag = Recent_MLA_State_Decision }} log = "CFA;cooldown_reload;yes" }} else = {{ log = "CFA;cooldown_reload;no" }} }}
  if = {{ limit = {{ check_variable = {{ cfa_day = 7 }} }}
   clr_global_flag = MAL_EMERGENCY_GENERAL_UPRISING
   clr_global_flag = MAL_EMERGENCY_MLA_Victory
   clr_global_flag = MAL_EMERGENCY_MAL_Victory
   clr_global_flag = MAL_EMERGENCY_NEGOTIATED_PEACE
   MLA = {{ transfer_state = 791 }}
   add_equipment_to_stockpile = {{ type = infantry_equipment_0 amount = 50000 }}
   add_manpower = 10000
   load_oob = "CFA_fixture"
   {malaya_matrix('post', malaya)}
  }}
 }} }}
 on_daily_VIE = {{ effect = {{
  add_to_variable = {{ cfa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ cfa_day = 1 }} }} {vie_matrix('fresh', vie, states)} }}
  if = {{ limit = {{ check_variable = {{ cfa_day = 7 }} }} {vie_matrix('post', vie, states)} }}
 }} }}
 on_daily_MLA = {{ effect = {{
  if = {{ limit = {{ NOT = {{ has_country_flag = cfa_ai_tested }} }} set_country_flag = cfa_ai_tested {ai_matrix('MLA', 1001, costs[1001])} }}
 }} }}
 on_daily_MAL = {{ effect = {{
  if = {{ limit = {{ NOT = {{ has_country_flag = cfa_ai_tested }} }} set_country_flag = cfa_ai_tested {ai_matrix('MAL', 1107, costs[1107])} }}
 }} }}
}}
''', encoding='utf-8')
    (out / 'tests/zz_cfa_accept.txt').write_text('''last_date = 1951.1.1
tests = { cfa_checkpoint = { success = { always = no } fail = { check_variable = { global.cfa_ckpt = 1 } } } }
''', encoding='utf-8')
    print(out.resolve())


def check(paths, mode):
    malaya, vie = tables()
    rows = {str(r['id']): r for r in malaya}
    vrows = {(r['system'], str(r['id'])): r for r in vie}
    failures = []
    total = Counter()
    for index, path in enumerate(paths):
        pairs, marks, arrays = {}, Counter(), {}
        finance_closes = 0
        for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
            if 'CWIC_FT1;USA;' in line and ';close;' in line:
                finance_closes += 1
            if MARKER not in line:
                continue
            parts = line.split(MARKER, 1)[1].split(';')
            kind = parts[0]
            if kind == 'array':
                side = parts.index('before') if 'before' in parts else parts.index('after')
                key = tuple(parts[1:side])
                arrays.setdefault(key, {}).setdefault(parts[side], []).append(tuple(parts[side + 1:]))
            elif kind in ('row', 'vie', 'ai', 'mla'):
                side = parts.index('before') if 'before' in parts else parts.index('after')
                key = tuple(parts[:side])
                pair = pairs.setdefault(key, {})
                if parts[side] in pair:
                    failures.append(f'{path}: duplicate {key} {parts[side]}')
                pair[parts[side]] = [D(v.replace(',', '')) for v in parts[side + 1:]]
            else:
                marks[tuple(parts)] += 1
        phases = ('post',) if index else ('fresh', 'post')
        if not index and marks['mode', mode] != 1:
            failures.append(f'{path}: missing mode {mode}')
        if index and (any(k[1] == 'fresh' for k in pairs) or marks['mode', mode]):
            failures.append(f'{path}: fresh campaign repeated during reload')
        if index and marks['cooldown_reload', 'yes'] != 1:
            failures.append(f'{path}: cooldown not retained on reload')
        if not any(key[0] == 'gdp' for key in marks):
            failures.append(f'{path}: missing June GDP observation')
        if mode == 'enabled' and not finance_closes:
            failures.append(f'{path}: missing USA finance close')
        for phase in phases:
            for kind in ('malaya', 'vie'):
                if marks['matrix_done', kind, phase] != 1:
                    failures.append(f'{path}: missing {phase} {kind} matrix')
            for number in rows:
                for case in BOUNDARIES:
                    if ('row', phase, number, case, 'normal', '1') not in pairs:
                        failures.append(f'{path}: missing {phase} row {number} {case}')
                    if ('mla', phase, number, case, 'normal', '1') not in pairs:
                        failures.append(f'{path}: missing {phase} MLA ledger for {number} {case}')
            for action, display in vrows:
                for case in BOUNDARIES:
                    if ('vie', phase, action, display, case) not in pairs:
                        failures.append(f'{path}: missing {phase} {action} {display} {case}')
            for key in (('row', phase, '1000', 'above', 'insurgency', '1'),
                        *(('row', phase, '1104', 'above', 'normal', value)
                          for value in ('0.07999', '0.08', '0.08001'))):
                if key not in pairs:
                    failures.append(f'{path}: missing {key}')
        if not index:
            if ('row', 'fresh', '1003', 'above', 'checkpoint', '1') not in pairs:
                failures.append(f'{path}: missing actual checkpoint action')
            for tag in ('MLA', 'MAL'):
                for case in BOUNDARIES:
                    if ('ai', tag, case) not in pairs:
                        failures.append(f'{path}: missing AI {tag} {case}')
        for key, pair in pairs.items():
            if set(pair) != {'before', 'after'}:
                failures.append(f'{path}: incomplete {key}')
                continue
            before, after = pair['before'], pair['after']
            kind, phase = key[:2]
            if kind == 'mla':
                snapshot = arrays.get(key, {})
                if before[1:9] != after[1:9] or snapshot.get('before', []) != snapshot.get('after', []) or len(snapshot.get('before', [])) != sum(before[4:9]):
                    failures.append(f'{path}: {key} MLA debt, FX or arrays changed')
                paid = key[3] == 'above' or rows[key[2]]['debit_d'] == 0
                if key[2] == '1000' and key[4] == 'insurgency' and after[9] != before[9] + 10:
                    failures.append(f'{path}: {key} missing insurgency PP')
                if not paid and (after[0] != before[0] or after[9] != before[9]):
                    failures.append(f'{path}: {key} MLA cash or PP changed unpaid')
                total['mla'] += 1
                continue
            if kind == 'ai':
                tag, case = key[1:]
                cost = rows['1001' if tag == 'MLA' else '1107']['debit_d']
                paid = case == 'above'
                if before[0] != boundaries(cost)[case] or before[9] != 500:
                    failures.append(f'{path}: {key} incorrect AI boundary or PP')
                if after[0] != before[0] - (cost if paid and mode == 'enabled' else 0) or before[1:9] != after[1:9]:
                    failures.append(f'{path}: AI {tag} {case} ledger changed unexpectedly')
                snapshot = arrays.get(key, {})
                if snapshot.get('before', []) != snapshot.get('after', []) or len(snapshot.get('before', [])) != sum(before[4:9]):
                    failures.append(f'{path}: AI {tag} {case} debt array snapshot changed or incomplete')
                if after[9] != before[9] - (25 if paid else 0) or bool(marks['ai_cooldown', tag, case]) != paid:
                    failures.append(f'{path}: AI {tag} {case} PP/cooldown did not match expected action')
                total['ai'] += 1
                continue
            row = rows[key[2]] if kind == 'row' else vrows[key[2], key[3]]
            case = key[3] if kind == 'row' else key[4]
            free = kind == 'row' and row['debit_d'] == 0
            paid = case == 'above' or free
            cost = row['debit_d'] if kind == 'row' else row['gate_d']
            if before[0] != boundaries(cost)[case] or before[9] != 500:
                failures.append(f'{path}: {key} incorrect starting cash or PP')
            if kind == 'row' and before[11] != D(key[5]):
                failures.append(f'{path}: {key} incorrect MLA cash')
            expected_cash = before[0] - (cost if paid and mode == 'enabled' else 0)
            if after[0] != expected_cash:
                failures.append(f'{path}: {key} cash {before[0]} -> {after[0]}, expected {expected_cash}')
            if before[1:9] != after[1:9]:
                failures.append(f'{path}: {key} debt, FX or debt array counts changed')
            if after[10] != 0:
                failures.append(f'{path}: {key} elective cost was not cleared: {after[10]}')
            snapshot = arrays.get(key, {})
            if snapshot.get('before', []) != snapshot.get('after', []):
                failures.append(f'{path}: {key} debt array entries changed')
            if len(snapshot.get('before', [])) != sum(before[4:9]):
                failures.append(f'{path}: {key} debt array snapshot incomplete')
            if kind == 'row':
                eligible = marks[('eligible',) + key[1:]]
                flag = marks[('rowflag',) + key[1:]]
                cooldown = marks[('cooldown',) + key[1:]]
                if bool(eligible) != paid or bool(flag) != paid or bool(cooldown) != paid:
                    failures.append(f'{path}: {key} eligible={eligible} rowflag={flag} cooldown={cooldown}, expected {paid}')
                if after[9] != before[9] - (25 if paid else 0):
                    failures.append(f'{path}: {key} PP {before[9]} -> {after[9]}')
                mla_delta = D(0)
                if paid and mode == 'enabled':
                    if key[2] == '1000' and key[4] == 'normal':
                        mla_delta = D('0.06')
                    if key[2] == '1104' and before[11] > D('0.08'):
                        mla_delta = -D('0.08')
                if after[11] != before[11] + mla_delta:
                    failures.append(f'{path}: {key} MLA cash {before[11]} -> {after[11]}, expected delta {mla_delta}')
            else:
                eligible = marks[('vie_eligible',) + key[1:]]
                if bool(eligible) != paid:
                    failures.append(f'{path}: {key} eligible={eligible}, expected {paid}')
                pp = row['gate_pp'] + 1
                if after[9] != before[9] - (pp if paid else 0):
                    failures.append(f'{path}: {key} PP {before[9]} -> {after[9]}')
                if bool(marks[('vie_state',) + key[1:]]) != paid:
                    failures.append(f'{path}: {key} state compliance did not match expected action')
                if bool(marks[('vie_infra',) + key[1:]]) != (paid and key[2] == 'vie_open_diplomacy'):
                    failures.append(f'{path}: {key} state infrastructure did not match expected action')
                award = 15 if paid and key[2] == 'vie_open_diplomacy' else 0
                phase_points = 25 if paid and key[2] == 'vie_open_diplomacy' else 0
                if after[11] != before[11] + award or after[12] != before[12] + phase_points:
                    failures.append(f'{path}: {key} struggle score/phase {before[11:13]} -> {after[11:13]}')
            total[kind] += 1
    print(f'cases: Malaya {total["row"]}, VIE {total["vie"]}, AI {total["ai"]}')
    print('\n'.join(failures[:100]) or f'conflict finance runtime check OK ({mode})')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    build_parser = sub.add_parser('build')
    build_parser.add_argument('directory')
    check_parser = sub.add_parser('check')
    check_parser.add_argument('--mode', required=True, choices=('enabled', 'disabled'))
    check_parser.add_argument('logs', nargs=2, metavar=('FRESH', 'RELOAD'))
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
