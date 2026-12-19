"""Batch 4: build DIR [--disabled] [--human-speed] or check --mode enabled|disabled FRESH.log RELOAD.log.

Start hands-off with -start_tag=SWE in 1949 (day 1 = 23 May). Day 1 loads the real focus trees of the 17
funded starts onto AI host countries, completes each target's prerequisite chain (rewards run) and gives
each host a scratch AI plan whose ai_national_focuses lists only its target, so the AI takes it as soon
as `available` lets it. Cash is pinned daily (debt to zero) until the paid flag appears:
  SWE 583 (25 D) on ICE/LUX/IRE/NZL/URG at -1, 0, 24.99999, 25 and 25.00001: only the last may start.
  PDG 415 (50 D, two completion blocks) on POR at 50.00001, then cash pinned to 0 while it runs.
  PAK 346 (25 D) on ECU at 30; d+3 Hardline_Afghanistan_Stance (cancels), d+6 stance cleared and cash
      pinned to 0: the paid order restarts without a second charge.
  KMT 430 (50 D) on BOL at 50.00001; MLA 639 (25 D) on CUB at 25.00001; SAU 626 (50 D) on PAR at 60.
  MLA 640 on GUA at 100 and SWE 587 on HON at 100, each after its exclusive alternative: never start.
  ECU's stance is cleared daily outside the test window: PAK_Afghan_Relations.1 can set it first.
SWE (the start tag) gets its tree with 583's prerequisites and is pinned to 0 D while AI. The day-6
checkpoint falls inside the PDG, PAK, KMT, MLA and SAU orders. Reload it as human SWE and stay paused:
cancel the AI's running focus, open the tree from the Political screen and search "Ljungaverk".
  console `eval_effect SWE = { set_variable = { currentMoney = 25 } }`: hover the focus (red cross, no
          Shift+Click start offered) and Shift+Click it twice: it must not start;
  console 25.00001: hover (green tick), Shift+Click it twice: one start, Full leaves 0.00001.
Unpause at top speed and run past the 1 August close. The daily h pins (25, then 25.00001 until
paid, then 0) only hold cash steady between steps.
"""
import argparse
import re
import sys
from decimal import Decimal as D
from pathlib import Path

import ordinary_finance_census as census
from jap_finance_runtime import MOD, RULES, disabled_rules
from special_project_census import first, values

MARK = 'FFR;'
PREFIX = 'common/national_focus/'
SWE_TARGET = 'SWE_Produce_Heavy_Water_in_Ljungaverk'
# host: (tree, target, cash, extra prerequisites to complete, expectation)
HOSTS = {
    'ICE': ('SWE_50s', SWE_TARGET, '-1', (), 'refuse'),
    'LUX': ('SWE_50s', SWE_TARGET, '0', (), 'refuse'),
    'IRE': ('SWE_50s', SWE_TARGET, '24.99999', (), 'refuse'),
    'NZL': ('SWE_50s', SWE_TARGET, '25', (), 'refuse'),
    'URG': ('SWE_50s', SWE_TARGET, '25.00001', (), 'pay'),
    'POR': ('COM_GREECE', 'PDG_Construct_Hotels_in_Amaliado', '50.00001', (), 'deplete'),
    'ECU': ('60s_PAK_Ayub_Khan_1965', 'PAK_Reduce_Restrictions_On_Frontier_Tribes', '30', (), 'restart'),
    'BOL': ('KMT_1950s_Victory', 'KMT_Crackdown_on_Organized_Crime', '50.00001', (), 'pay'),
    'CUB': ('MLA_60s', 'MLA_The_Burmese_Civil_War', '25.00001', (), 'pay'),
    'PAR': ('Saudi_60s', 'SAU_expansion_of_the_great_mosque_of_mecca', '60', (), 'pay'),
    'GUA': ('MLA_60s', 'MLA_Malaysian_Boots_on_the_Ground', '100', ('MLA_Industrial_Support',), 'refuse'),
    'HON': ('SWE_50s', 'SWE_Continue_the_Domestic_Program', '100', ('SWE_Join_NATO_for_American_Nukes',), 'refuse'),
}
# Focuses that must never complete on the host: exclusive alternatives.
EXCLUDED = {'URG': 'SWE_Seek_Norwegian_Heavy_Water', 'BOL': 'KMT_Utilize_Organized_Crime_Connetions'}
RESTART = {'stance': 3, 'clear': 6}
CHECKPOINT = 6
STATE = ('[?global.ffr_day];[?global.ffr_h];[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num];[?ffr_paid];'
         '[?ffr_refused];[?ffr_progress];[?ffr_done];[?ffr_alt];[?ffr_r1];[?ffr_r2]')
FIELDS = ('day', 'h', 'cash', 'debt', 'rows', 'paid', 'refused', 'progress', 'done', 'alt', 'r1', 'r2')
# Reward markers read after completion: (first block, second block) as effects setting ffr_r1/ffr_r2.
REWARDS = {
    'PDG_Construct_Hotels_in_Amaliado': (
        '186 = { if = { limit = { non_damaged_building_level = { building = office_park level = 3 } } '
        'PREV = { set_temp_variable = { ffr_r1 = 1 } } } }',
        'set_temp_variable = { ffr_r2 = 186.tourism_infrastructure }'),
    'PAK_Reduce_Restrictions_On_Frontier_Tribes': ('set_temp_variable = { ffr_r1 = 445.Tribal_Resistance }', ''),
    'SAU_expansion_of_the_great_mosque_of_mecca': ('set_temp_variable = { ffr_r1 = CG_Effiency }',
                                                   'set_temp_variable = { ffr_r2 = 1124.tourism_infrastructure }'),
}


def focus_index():
    mod = census.Mod(None)
    found = {}
    for path in mod.paths:
        if path.startswith(PREFIX):
            for focus, item in census.focus_definitions(mod.parse(path)):
                found.setdefault(focus, item[2])
    return found


def chain(focuses, target):
    """Prerequisites of target down to the roots, first alternative of each group, roots first."""
    order = []

    def visit(focus):
        for group in values(focuses[focus], 'prerequisite'):
            parent = next(i[2] for i in group if i[0] == 'focus')
            if parent not in order:
                visit(parent)
                order.append(parent)
    visit(target)
    return order


def flag_var(var, trigger):
    return f'set_temp_variable = {{ {var} = 0 }} if = {{ limit = {{ {trigger} }} set_temp_variable = {{ {var} = 1 }} }}'


def snapshot(tag, target, kind):
    alt = EXCLUDED.get(tag)
    r1, r2 = REWARDS.get(target, ('', ''))
    return (f'{tag} = {{ {flag_var("ffr_paid", f"has_country_flag = cwic_focus_paid_{target}")} '
            f'{flag_var("ffr_refused", f"has_country_flag = cwic_focus_refused_{target}")} '
            f'{flag_var("ffr_progress", f"focus_progress = {{ focus = {target} progress > 0 }}")} '
            f'{flag_var("ffr_done", f"has_completed_focus = {target}")} '
            f'{flag_var("ffr_alt", f"has_completed_focus = {alt}") if alt else "set_temp_variable = { ffr_alt = 0 }"} '
            f'set_temp_variable = {{ ffr_r1 = 0 }} set_temp_variable = {{ ffr_r2 = 0 }} {r1} {r2} '
            f'log = "{MARK}{kind};{tag};{target};{STATE}" }}')


def day(d):
    return f'check_variable = {{ global.ffr_day = {d} }}'


def pin(tag, target, cash):
    return (f'{tag} = {{ if = {{ limit = {{ NOT = {{ has_country_flag = cwic_focus_paid_{target} }} '
            f'NOT = {{ has_completed_focus = {target} }} }} set_variable = {{ currentMoney = {cash} }} '
            f'set_variable = {{ currentDebt = 0 }} }} }}')


def plans():
    out = []
    for tag, (_, target, _, _, _) in {**HOSTS, 'SWE': (None, SWE_TARGET, None, None, None)}.items():
        out.append(f'ffr_plan_{tag} = {{ name = "FFR {tag}" desc = "" allowed = {{ original_tag = {tag} }} '
                   f'enable = {{ always = yes }} abort = {{ always = no }} ai_national_focuses = {{ {target} }} '
                   f'weight = {{ factor = 1000 }} }}')
    return '\n'.join(out) + '\n'


def build(directory, disabled, human_speed):
    focuses = focus_index()
    for _, target, _, extra, _ in HOSTS.values():
        if 'cwic_try_elective_spend' not in census.render(focuses[target]):
            raise ValueError(f'{target}: migrated start not present')
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules',
                'common/ai_strategy_plans', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    if not human_speed:
        (out / 'common/defines/zz_ffr.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')
    (out / 'common/ai_strategy_plans/zz_ffr.txt').write_text(plans())
    setups = []
    for tag, (tree, target, cash, extra, _) in {**HOSTS, 'SWE': ('SWE_50s', SWE_TARGET, '0', (), '')}.items():
        done = ' '.join(f'complete_national_focus = {f}' for f in [*chain(focuses, target), *extra])
        setups.append(f'{tag} = {{ set_variable = {{ currentMoney = 0 }} set_variable = {{ currentDebt = 0 }} '
                      f'load_focus_tree = {tree} {done} }}')
    pins = ' '.join(pin(tag, target, cash) for tag, (_, target, cash, _, kind) in HOSTS.items() if kind != 'deplete')
    pdg = HOSTS['POR']
    deplete = (f'POR = {{ if = {{ limit = {{ has_country_flag = cwic_focus_paid_{pdg[1]} }} '
               f'set_variable = {{ currentMoney = 0 }} }} else_if = {{ limit = {{ NOT = {{ has_completed_focus = {pdg[1]} }} }} '
               f'set_variable = {{ currentMoney = {pdg[2]} }} set_variable = {{ currentDebt = 0 }} }} }}')
    pak = HOSTS['ECU'][1]
    restart = (f'ECU = {{ if = {{ limit = {{ has_country_flag = cwic_focus_paid_{pak} NOT = {{ has_country_flag = ffr_stance_done }} }} '
               f'add_to_variable = {{ ffr_paid_days = 1 }} '
               f'if = {{ limit = {{ check_variable = {{ ffr_paid_days = {RESTART["stance"]} }} }} '
               f'set_country_flag = Hardline_Afghanistan_Stance log = "{MARK}event;ECU;stance" }} '
               f'if = {{ limit = {{ check_variable = {{ ffr_paid_days = {RESTART["clear"]} }} }} '
               f'clr_country_flag = Hardline_Afghanistan_Stance set_country_flag = ffr_stance_done '
               f'set_variable = {{ currentMoney = 0 }} log = "{MARK}event;ECU;clear" }} }} '
               f'if = {{ limit = {{ has_country_flag = ffr_stance_done }} set_variable = {{ currentMoney = 0 }} }} '
               f'if = {{ limit = {{ OR = {{ has_country_flag = ffr_stance_done NOT = {{ check_variable = {{ ffr_paid_days > '
               f'{RESTART["stance"] - 1} }} }} }} }} clr_country_flag = Hardline_Afghanistan_Stance }} }}')
    swe_ai = 'SWE = { if = { limit = { is_ai = yes } set_variable = { currentMoney = 0 } set_variable = { currentDebt = 0 } } }'
    human = f'''
   add_to_variable = {{ global.ffr_h = 1 }}
   {snapshot('SWE', SWE_TARGET, 'human')}
   if = {{ limit = {{ check_variable = {{ global.ffr_h < 6 }} }} set_variable = {{ currentMoney = 25 }} }}
   else_if = {{ limit = {{ NOT = {{ has_country_flag = cwic_focus_paid_{SWE_TARGET} }} NOT = {{ has_completed_focus = {SWE_TARGET} }} }}
    set_variable = {{ currentMoney = 25.00001 }} }}
   else = {{ set_variable = {{ currentMoney = 0 }} }}
   if = {{ limit = {{ check_variable = {{ global.ffr_h = 75 }} }} log = "{MARK}done;reload" }}'''
    watch = ' '.join(snapshot(tag, target, 'ai') for tag, (_, target, _, _, _) in HOSTS.items())
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.ffr_day = 1 }}
  if = {{ limit = {{ {day(1)} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}
   {' '.join(setups)}
  }}
  {watch}
  {pins} {deplete} {restart} {swe_ai}
  if = {{ limit = {{ {day(CHECKPOINT)} }} set_variable = {{ global.ffr_ckpt = 1 }} }}
  SWE = {{ if = {{ limit = {{ is_ai = no }} {human} }} }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "{MARK}close;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.ffr_day = 62 }} }} log = "{MARK}done;fresh" }}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced batch 4 fixture')
    (out / 'common/on_actions/zz_ffr.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_ffr.txt').write_text('last_date = 1950.1.1\ntests = { ffr_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.ffr_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Focus Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def records(path):
    out = []
    for line in Path(path).read_text(errors='replace').splitlines():
        if MARK not in line:
            continue
        parts = line.split(MARK, 1)[1].split(';')
        if parts[0] in ('ai', 'human'):
            out.append((parts[0], parts[1], parts[2], dict(zip(FIELDS, (D(p) for p in parts[3:])))))
        else:
            out.append((parts[0], parts[1] if len(parts) > 1 else '', '', parts[2:]))
    return out


PRICES = {focus: D(price) for focus, (_, price, _) in census.FOCUS_PAID.items()}


def check_host(tag, rows, full, failures, start_index=0):
    tree, target, cash, _, kind = HOSTS[tag]
    price, cash = PRICES[target], D(cash)
    rows = rows[start_index:]
    if len(rows) < 3:
        failures.append(f'{tag}: too few observations')
        return
    paid_at = next((n for n, r in enumerate(rows) if r['paid']), None)
    done_rows = [r for r in rows if r['done']]
    if kind == 'refuse':
        # Without a start there is no focus posting; close-day debt on pinned cash is the monthly close.
        if paid_at is not None or done_rows or any(r['progress'] or r['refused'] for r in rows):
            failures.append(f'{tag}: {target} started at {cash} D')
        return
    if paid_at is None:
        failures.append(f'{tag}: {target} never paid at {cash} D')
        return
    before, after = rows[paid_at - 1], rows[paid_at]
    want = cash - price if full else cash
    if after['cash'] != want:
        failures.append(f'{tag}: cash after start {after["cash"]} != {want}')
    if after['debt'] != before['debt'] or after['rows'] != before['rows']:
        failures.append(f'{tag}: start borrowed ({before["debt"]}->{after["debt"]} debt, '
                        f'rows {before["rows"]}->{after["rows"]})')
    if not done_rows:
        failures.append(f'{tag}: {target} not delivered')
        return
    done = rows.index(done_rows[0])
    if any(r['paid'] for r in rows[done:]):
        failures.append(f'{tag}: paid flag not consumed on delivery')
    if tag in EXCLUDED and any(r['alt'] for r in rows):
        failures.append(f'{tag}: exclusive alternative {EXCLUDED[tag]} also completed')
    if target in REWARDS:
        first_block, second_block = rows[done]['r1'], rows[done]['r2']
        if not first_block or rows[done - 1]['r1'] == first_block and target != 'PDG_Construct_Hotels_in_Amaliado':
            failures.append(f'{tag}: first completion block missing ({rows[done - 1]["r1"]} -> {first_block})')
        if REWARDS[target][1] and full and second_block <= rows[done - 1]['r2']:
            failures.append(f'{tag}: second completion block missing ({rows[done - 1]["r2"]} -> {second_block})')
    if kind == 'restart':
        idle = [n for n in range(paid_at, done) if not rows[n]['progress']]
        if not idle:
            failures.append(f'{tag}: PAK stance did not cancel the paid order')
            return
        resumed = next((n for n in range(idle[-1] + 1, done + 1) if rows[n]['progress'] or rows[n]['done']), None)
        # The AI may resume on a monthly close day, so allow the close's own borrowing but never a second price.
        if resumed is None or rows[resumed]['debt'] - rows[resumed - 1]['debt'] >= price \
                or rows[resumed]['cash'] != 0:
            failures.append(f'{tag}: paid restart charged or borrowed again')


def check(paths, mode):
    fresh, reload = (records(p) for p in paths)
    failures = []
    full = mode == 'enabled'
    if not any(r[0] == 'mode' and r[1] == mode for r in fresh):
        failures.append(f'fresh log is not {mode}')
    for name, rec in (('fresh', fresh), ('reload', reload)):
        if not any(r[0] == 'done' for r in rec):
            failures.append(f'{name}: no completion marker')
    for tag in HOSTS:
        rows = [r for kind, t, _, r in fresh if kind == 'ai' and t == tag]
        check_host(tag, rows, full, failures)
        if HOSTS[tag][4] != 'refuse':
            again = [r for kind, t, _, r in reload if kind == 'ai' and t == tag]
            if again and not any(r['done'] for r in again) and any(r['done'] for r in rows):
                failures.append(f'{tag}: reload lost the delivery')
            price = PRICES[HOSTS[tag][1]]
            # After delivery, events diverge between runs; a second charge can only happen inside the order.
            end = next((r['day'] for r in rows if r['done']), None)
            by_day = {r['day']: r for r in rows if end is None or r['day'] <= end}
            if any(r['day'] in by_day and (by_day[r['day']]['cash'] - r['cash'] >= price / 2
                                           or r['debt'] - by_day[r['day']]['debt'] >= price / 2) for r in again):
                failures.append(f'{tag}: charged again after reload')
            if again and again[-1]['paid']:
                failures.append(f'{tag}: paid flag survived delivery after reload')
    human = [r for kind, _, _, r in reload if kind == 'human']
    try:
        # The exact-25 refusal is a UI observation (no Shift+Click start offered); the log proves one payment.
        paid = next(n for n, r in enumerate(human) if r['paid'])
        post = human[paid]
        pre = human[paid - 1] if paid else post
        cash_ok = post['cash'] == D('.00001') if full else post['cash'] >= 25
        if not cash_ok or post['debt'] != pre['debt'] or post['rows'] != pre['rows']:
            failures.append(f'human: paid start left {post["cash"]} D or borrowed')
        if any(r['debt'] - post['debt'] >= 25 for r in human[paid:]):
            failures.append('human: 583 charged again')
        delivered = [r for r in human if r['done']]
        if not delivered:
            failures.append('human: 583 not delivered')
        elif any(r['paid'] for r in human[human.index(delivered[0]):]):
            failures.append('human: paid flag not consumed')
    except StopIteration:
        failures.append('human: 583 never paid')
    print('\n'.join(failures) or f'check OK ({mode})')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('dir')
    b.add_argument('--disabled', action='store_true')
    b.add_argument('--human-speed', action='store_true')
    c = sub.add_parser('check')
    c.add_argument('--mode', choices=('enabled', 'disabled'), required=True)
    c.add_argument('fresh')
    c.add_argument('reload')
    args = parser.parse_args()
    if args.cmd == 'build':
        build(args.dir, args.disabled, args.human_speed)
        return 0
    return check((args.fresh, args.reload), args.mode)


if __name__ == '__main__':
    sys.exit(main())
