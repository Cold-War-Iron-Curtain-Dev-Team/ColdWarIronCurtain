"""Batch 6: build DIR [--disabled] [--human-speed] or check --mode enabled|disabled FRESH.log RELOAD.log.

Start hands-off with -start_tag=CAM in 1949 (day 1 = 23 May). Day 1 completes CAM_Expand_Indigenous_Units
for CAM; day 5 unlocks Disaster_Relieft_Act for the USA. While CAM is AI the fixture starts the real
CAM_Raise_Indigenous_Units with activate_decision (cost trigger bypassed, as for a stale click):
  d2 -1 D, d33 exactly .5 D (both unpaid); d64 .50001 D (paid), then cash pinned to 0 until the d94
  expiry (paid delivery after depletion); d96 0 D (unpaid); d127-145 cash 10 with no scripted start
  (AI window); d146, d177, d208 10 D (paid; counter 2, 3, 4); d239 10 D with the counter at 4 (stale,
  unpaid). Fresh ends at d272.
Congress (USA AI, automatic queue): Disaster_Relieft_Act starts d6 with support pinned to pass and cash
pinned to .5 (shortfall of 1 borrowed on passage); Medicaid_Eligibility_Expansion_Act_Vote unlocked d40,
support pinned to fail, cash .5 (no charge); Food_for_Peace_Act unlocked d80 starts when the queue
reaches it (bills the AI unlocks meanwhile may go first), support pinned to pass and cash pinned to
exactly 1.5 (pays to zero). Resolutions avoid the monthly closes.
The day-75 checkpoint falls inside the paid CAM order and the Medicaid vote. Reload it as human CAM:
  d96-100 cash exactly .5: hover (red cost) and click (must not start);
  d101 on cash .50001 until the decision is active, then 0: hover, click once (paid), delivery 30 days later;
  after that delivery switch to USA in the console and hover Food_for_Peace_Act (preview, no posting).
Reload ends at d260, after Food for Peace passes.
"""
import argparse
import sys
from decimal import Decimal as D
from pathlib import Path

from jap_finance_runtime import MOD, RULES, disabled_rules

MARK = 'OFR;'
DECISION = 'CAM_Raise_Indigenous_Units'
PAID_FLAG = 'cwic_paid_CAM_Raise_Indigenous_Units'
COUNTER = 'CAM_Raise_Indigenous_Units_Decision_var'
BILLS = {'Disaster_Relieft_Act': ('Disaster_Relieft_Act_Vote', 5, 'pass', '0.5', 'usa_disaster_relief', D('1.5')),
         'Medicaid_Eligibility_Expansion_Act_Vote': ('Medicaid_Eligibility_Expansion_Act_Vote', 40, 'fail', '0.5',
                                                     'usa_medicaid_expansion', D('2.5')),
         'Food_for_Peace_Act': ('Food_for_Peace_Act_vote', 80, 'pass', '1.5', 'usa_food_for_peace', D('1.5'))}
# Scripted CAM starts while CAM is AI: day -> cash at activation.
STARTS = {2: '-1', 33: '0.5', 64: '0.50001', 96: '0', 146: '10', 177: '10', 208: '10', 239: '10'}
DEPLETE = range(65, 94)
# Monthly closes (the 1st) from 23 May 1949: debt and cash move there for reasons outside this fixture.
CLOSES = (10, 40, 71, 102, 132, 163, 193, 224, 255)
AI_WINDOW = range(127, 146)
CAM_STATE = ('[?global.ofr_day];[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num];[?' + COUNTER + '|0];'
             '[?ofr_flag];[?ofr_active];[?num_divisions];[?ofr_focus]')
USA_STATE = ('[?global.ofr_day];[?currentMoney|.5];[?currentDebt|.5];[?debtTotalsArray^num];[?ofr_passing];'
             '[?usa_last_bill_result|0];[?usa_introduced_congress_bills^num];'
             + ';'.join(f'[?ofr_{b}]' for b in BILLS) + ';' + ';'.join(f'[?ofr_idea_{b}]' for b in BILLS))
CAM_FIELDS = ('day', 'cash', 'debt', 'rows', 'counter', 'flag', 'active', 'divisions', 'focus')
USA_FIELDS = ('day', 'cash', 'debt', 'rows', 'passing', 'result', 'introduced', *(f'active_{b}' for b in BILLS),
              *(f'idea_{b}' for b in BILLS))


def flag_var(var, trigger):
    return f'set_variable = {{ {var} = 0 }} if = {{ limit = {{ {trigger} }} set_variable = {{ {var} = 1 }} }}'


def cam_log(kind):
    return (f'CAM = {{ {flag_var("ofr_flag", f"has_country_flag = {PAID_FLAG}")} '
            f'{flag_var("ofr_active", f"has_decision = {DECISION}")} '
            f'{flag_var("ofr_focus", "has_completed_focus = CAM_Expand_Indigenous_Units")} '
            f'log = "{MARK}cam;{kind};{CAM_STATE}" }}')


def usa_log():
    marks = ' '.join(flag_var(f'ofr_{b}', f'has_decision = {b}') + ' ' + flag_var(f'ofr_idea_{b}', f'has_idea = {idea}')
                     for b, (_, _, _, _, idea, _) in BILLS.items())
    return f'{flag_var("ofr_passing", "has_country_flag = law_passing")} {marks} log = "{MARK}usa;{USA_STATE}"'


def day(d):
    return f'check_variable = {{ global.ofr_day = {d} }}'


def build(directory, disabled, human_speed):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    (out / RULES).write_bytes(disabled_rules(rules) if disabled else rules)
    if not human_speed:
        (out / 'common/defines/zz_ofr.lua').write_text('NDefines.NGame.GAME_SPEED_SECONDS = { 0, 0, 0, 0, 0 }\n')
    starts = ' '.join(f'if = {{ limit = {{ {day(d)} }} set_variable = {{ currentMoney = {cash} }} '
                      f'activate_decision = {DECISION} {cam_log("start")} }}' for d, cash in STARTS.items())
    scripted = f'''
   if = {{ limit = {{ NOT = {{ has_global_flag = ofr_human }} }}
    {starts}
    if = {{ limit = {{ check_variable = {{ global.ofr_day > {AI_WINDOW.start - 1} }} check_variable = {{ global.ofr_day < {AI_WINDOW.stop} }} }}
     set_variable = {{ currentMoney = 10 }} }}
   }}
   if = {{ limit = {{ check_variable = {{ global.ofr_day > {DEPLETE.start - 1} }} check_variable = {{ global.ofr_day < {DEPLETE.stop} }} }}
    set_variable = {{ currentMoney = 0 }} }}'''
    human = f'''
   if = {{ limit = {{ is_ai = no }} set_global_flag = ofr_human }}
   if = {{ limit = {{ has_global_flag = ofr_human }}
    if = {{ limit = {{ check_variable = {{ global.ofr_day > 95 }} check_variable = {{ global.ofr_day < 101 }} }} set_variable = {{ currentMoney = 0.5 }} }}
    if = {{ limit = {{ check_variable = {{ global.ofr_day > 100 }} NOT = {{ has_country_flag = ofr_clicked }} }}
     if = {{ limit = {{ has_decision = {DECISION} }} set_country_flag = ofr_clicked {cam_log("clicked")} }}
     else = {{ set_variable = {{ currentMoney = 0.50001 }} }} }}
    if = {{ limit = {{ has_country_flag = ofr_clicked has_decision = {DECISION} }} set_variable = {{ currentMoney = 0 }} }}
   }}'''
    unlocks = ' '.join(f'if = {{ limit = {{ {day(d)} }} set_country_flag = {flag} }}'
                       for _, (flag, d, _, _, _, _) in BILLS.items())
    # Cash is pinned from a bill's second day, so the day a bill starts still shows the previous resolution.
    pins = ' '.join(f'if = {{ limit = {{ has_decision = {b} }} '
                    f'if = {{ limit = {{ has_country_flag = ofr_seen_{b} }} set_variable = {{ currentMoney = {cash} }} }} '
                    f'set_country_flag = ofr_seen_{b} '
                    + ('set_variable = { supseat = 400 } set_variable = { supseat_sen = 90 }' if outcome == 'pass'
                       else 'set_variable = { supseat = 0 } set_variable = { supseat_sen = 0 }') + ' }'
                    for b, (_, _, outcome, cash, _, _) in BILLS.items())
    actions = f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.ofr_day = 1 }}
  if = {{ limit = {{ {day(1)} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "{MARK}mode;disabled" }} else = {{ log = "{MARK}mode;enabled" }}
   CAM = {{ complete_national_focus = CAM_Expand_Indigenous_Units }}
  }}
  {unlocks}
  {pins}
  CAM = {{ {human} }}
  CAM = {{ {scripted} }}
  {cam_log("day")}
  {usa_log()}
  if = {{ limit = {{ {day(75)} }} set_variable = {{ global.ofr_ckpt = 1 }} }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "{MARK}close;[GetDateText]" }}
  if = {{ limit = {{ NOT = {{ has_global_flag = ofr_human }} {day(272)} }} log = "{MARK}done;fresh" }}
  if = {{ limit = {{ has_global_flag = ofr_human {day(260)} }} log = "{MARK}done;reload" }}
 }} }}
}}
'''
    if actions.count('{') != actions.count('}'):
        raise ValueError('unbalanced batch 6 fixture')
    (out / 'common/on_actions/zz_ofr.txt').write_text(actions, encoding='utf-8')
    (out / 'tests/zz_ofr.txt').write_text('last_date = 1951.1.1\ntests = { ofr_checkpoint = { success = { always = no } '
                                          'fail = { check_variable = { global.ofr_ckpt = 1 } } } }\n')
    (out / 'descriptor.mod').write_text('name="Decision Obligation Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n')


def records(path):
    cam, usa, other = {}, {}, []
    for line in Path(path).read_text(errors='replace').splitlines():
        if MARK not in line:
            continue
        parts = line.split(MARK, 1)[1].split(';')
        if parts[0] == 'cam':
            row = dict(zip(CAM_FIELDS, (D(p) for p in parts[2:])))
            cam.setdefault(parts[1], {})[int(row['day'])] = row
        elif parts[0] == 'usa':
            row = dict(zip(USA_FIELDS, (D(p) for p in parts[1:])))
            usa[int(row['day'])] = row
        else:
            other.append(parts)
    return cam, usa, other


def ledger(before, after):
    return before['debt'] == after['debt'] and before['rows'] == after['rows']


def expiry(days, start):
    """First logged day after start on which the order is no longer active."""
    return next((d for d in sorted(days) if d > start and days[d]['active'] == 0), None)


def check_cam(cam, full, failures, label, starts, orders):
    """starts: scripted day -> cash; orders: activation day -> paid (expected delivery)."""
    days, starts_seen = cam.get('day', {}), cam.get('start', {})
    for d, cash in starts.items():
        start = starts_seen.get(d)
        if start is None:
            failures.append(f'{label} CAM d{d}: no scripted start')
            continue
        price_ok = D(cash) > D('0.5') and start['counter'] <= 3
        want = (D(cash) - D('0.5') if full and price_ok else D(cash))
        if start['cash'] != want or start['flag'] != (1 if price_ok else 0) or start['active'] != 1:
            failures.append(f'{label} CAM d{d} at {cash}: start {start}, expected cash {want}, paid {price_ok}')
        if d - 1 in days and not ledger(days[d - 1], start):
            failures.append(f'{label} CAM d{d}: debt or rows changed at activation')
    for start, paid in orders.items():
        d = expiry(days, start)
        if d is None or d - 1 not in days:
            failures.append(f'{label} CAM order of d{start}: no observed expiry')
            continue
        before, after = days[d - 1], days[d]
        if after['flag'] != 0:
            failures.append(f'{label} CAM expiry d{d}: paid flag left {after}')
        if after['counter'] - before['counter'] != (1 if paid else 0):
            failures.append(f'{label} CAM expiry d{d}: counter {before["counter"]} -> {after["counter"]}')
        if paid and after['divisions'] <= before['divisions']:
            failures.append(f'{label} CAM expiry d{d}: no new division ({before["divisions"]} -> {after["divisions"]})')
        if d not in CLOSES and (not ledger(before, after)
                                or (after['cash'] != before['cash'] and d not in STARTS and d != AI_WINDOW.start)):
            failures.append(f'{label} CAM expiry d{d}: ledger moved {before} -> {after}')
        later = days.get(d + 2)
        if later and later['counter'] != after['counter']:
            failures.append(f'{label} CAM expiry d{d}: counter moved again ({after["counter"]} -> {later["counter"]})')
        print(f'{label} CAM order d{start} -> expiry d{d}{" (monthly close)" if d in CLOSES else ""}: '
              f'{"paid" if paid else "unpaid"}, counter '
              f'{before["counter"]} -> {after["counter"]}, divisions {before["divisions"]} -> {after["divisions"]}, '
              f'cash {before["cash"]} -> {after["cash"]}, debt {before["debt"]} -> {after["debt"]}')


def check_bills(usa, full, failures, label, window):
    for bill, (_, _, outcome, cash, _, price) in BILLS.items():
        active = [d for d, r in usa.items() if r[f'active_{bill}'] == 1 and d in window]
        if not active:
            continue
        end = max(active)
        before, after = usa.get(end), usa.get(end + 1)
        if before is None or after is None:
            failures.append(f'{label} {bill}: resolution not bracketed')
            continue
        passed = after[f'idea_{bill}'] == 1
        if passed != (outcome == 'pass') or after['result'] != (1 if outcome == 'pass' else 2):
            failures.append(f'{label} {bill}: expected {outcome}, got result {after["result"]} idea {passed}')
        if outcome == 'fail' or not full:
            want_cash, want_debt = D(cash), before['debt']
        else:
            want_cash, want_debt = max(D(cash) - price, D(0)), before['debt'] + max(price - D(cash), D(0))
        if before['cash'] != D(cash) or after['debt'] != want_debt or after['cash'] != want_cash:
            failures.append(f'{label} {bill} ({outcome}, cash {cash}): cash {before["cash"]} -> {after["cash"]}, '
                            f'debt {before["debt"]} -> {after["debt"]}; expected cash {want_cash}, debt {want_debt}')
        later = usa.get(end + 3)
        if later and later['debt'] != after['debt']:
            failures.append(f'{label} {bill}: debt moved after resolution ({after["debt"]} -> {later["debt"]})')
        print(f'{label} {bill}: {outcome} on d{end + 1}; cash {before["cash"]} -> {after["cash"]}, '
              f'debt {before["debt"]} -> {after["debt"]}, rows {before["rows"]} -> {after["rows"]}, '
              f'queue {"released" if after["passing"] == 0 or after["introduced"] > before["introduced"] else "held"}')


def check(paths, mode):
    (fcam, fusa, fother), (rcam, rusa, rother) = (records(p) for p in paths)
    full = mode == 'enabled'
    failures = []
    if ['mode', mode] not in fother:
        failures.append(f'fresh log is not {mode}')
    for name, other in (('fresh', fother), ('reload', rother)):
        if not any(p[0] == 'done' for p in other):
            failures.append(f'{name}: no completion marker')
    if fcam.get('day', {}).get(2, {}).get('focus') != 1:
        failures.append('CAM focus not completed on day 1')
    check_cam(fcam, full, failures, 'fresh', STARTS, {d: D(c) > D('0.5') and d != 239 for d, c in STARTS.items()})
    depleted = fcam.get('day', {}).get(93)
    if depleted and (depleted['cash'] != 0 or depleted['flag'] != 1):
        failures.append(f'fresh CAM: paid order not held through depletion {depleted}')
    ai_starts = [d for d in AI_WINDOW if fcam.get('day', {}).get(d, {}).get('active') == 1]
    print(f'fresh CAM AI window d{AI_WINDOW.start}-{AI_WINDOW.stop - 1} at 10 D: '
          + (f'active on {ai_starts}' if ai_starts else 'no unscripted start'))
    check_bills(fusa, full, failures, 'fresh', range(1, 273))
    # Reload: the paid d64 order resumes and delivers without a second charge.
    days = rcam.get('day', {})
    first = days.get(min(days)) if days else None
    if not first or first['active'] != 1 or first['flag'] != 1 or first['cash'] != 0:
        failures.append(f'reload CAM: paid order not restored mid-timer {first}')
    check_cam(rcam, full, failures, 'reload', {}, {64: True})
    exact = [days[d] for d in range(97, 101) if d in days]
    if not exact or any(r['active'] for r in exact) or any(r['cash'] != D('0.5') for r in exact):
        failures.append(f'reload CAM: exact .5 window started an order or cash moved {exact}')
    clicked = rcam.get('clicked', {})
    if len(clicked) != 1:
        failures.append(f'reload CAM: expected one human click, saw {sorted(clicked)}')
    else:
        (d, row), = clicked.items()
        if row['cash'] != (D('0.00001') if full else D('0.50001')) or row['flag'] != 1:
            failures.append(f'reload CAM human click on d{d}: {row}')
        before = days.get(d - 1)
        if before and not ledger(before, row):
            failures.append(f'reload CAM human click on d{d}: debt or rows changed')
        print(f'reload CAM human click seen d{d}: cash {before and before["cash"]} -> {row["cash"]}, '
              f'counter {row["counter"]}')
        check_cam(rcam, full, failures, 'reload', {}, {d: True})
    check_bills(rusa, full, failures, 'reload', range(76, 261))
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
