"""Build and inspect a disposable runtime overlay for batch 2a (RGO development decisions).

    python _tools/economy_check/rgo_finance_runtime.py build DIR [--disabled] [--human-speed]
    python _tools/economy_check/rgo_finance_runtime.py check --mode enabled FRESH.log RELOAD.log [--no-clicks]

Run only in an isolated game profile. The fresh run (hands-off USA) pins each case country's cash
through price - .00001 and the exact price (two days each), 0 and -1 (one day each), then price + .00001 until the AI
buys, and checkpoints on day 12. The binary reload as the human USA pins USA at exactly 360 for two
days (preview), then 360.00001 for a click, and runs until the fresh purchases have been rewarded.
The overlay zeroes the case countries' cash at startup (before the Disabled seed can buy) and
shortens global.RGOConstructionLength to 6 days. --disabled writes a BOM-free copy of the
game rules with the CWIC_economy option bodies swapped.
"""
import argparse
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import ordinary_finance_census as census

D = Decimal
MARKER = 'RFA;'
RULES = 'common/game_rules/00_game_rules.txt'
MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
# tag: (price, technologies granted, states given infrastructure 5, AI desire flag)
CASES = {'POL': ('120', ('excavation_I',), (87,), 'AI_desire_coal'),
         'CZE': ('240', ('excavation_II',), (72,), 'AI_desire_chromium'),
         'HUN': ('360', ('excavation_III',), (1479,), 'AI_desire_oil'),
         'SOV': ('360', ('excavation_I', 'civil_engineering_III'), (192,), None),
         'USA': ('360', (), (377,), None)}
STAGES = ((1, 'below'), (3, 'exact'), (5, '0'), (6, '-1'), (7, 'above'))
OFFSET = {'below': D('-0.00001'), 'exact': D(0), 'above': D('0.00001')}
HUMAN_EXACT_DAYS = 2
RECONSTRUCTION_DAYS = 6
CHECKPOINT_DAY = 12
LONG = {'SOV'}  # literal 365-day construction: payment only


def decisions(mod=None):
    """{tag: [(decision, duration variable, state, reward flag)]} from the worktree RGO files."""
    mod = mod or census.Mod(None)
    out = defaultdict(list)
    for item in census.rgo(mod):
        source = item['source']
        if item['file'].endswith('northamerica.txt'):
            tag = 'USA'
        elif item['file'].endswith('indevalpha.txt'):
            tag = 'SOV'
        else:
            tag = re.search(r'original_tag = (\w+)', item['allowed']).group(1)
        remove = source[source.index('remove_effect = {'):]
        flag = re.search(r'set_state_flag = (?:\{ flag = )?(\w+)', remove)
        state = re.findall(r'\b(\d+) = \{', remove[:flag.start()])[-1]
        out[tag].append((item['decision'], item['days_remove'], int(state), flag.group(1)))
    return out


def price(tag, stage):
    return CASES[tag][0] if stage == 'exact' else str(D(CASES[tag][0]) + OFFSET[stage]) if stage in OFFSET else stage


def counters(tag, items):
    paid = ' '.join(f'if = {{ limit = {{ check_variable = {{ {var} > 0 }} }} add_to_variable = {{ rfa_paid = 1 }} }}'
                    for _, var, _, _ in items)
    rewarded = ' '.join(f'if = {{ limit = {{ {state} = {{ has_state_flag = {flag} }} }} add_to_variable = {{ rfa_rewarded = 1 }} }}'
                        for _, _, state, flag in items)
    base = ('if = { limit = { NOT = { has_country_flag = rfa_based } } set_country_flag = rfa_based '
            'set_variable = { rfa_paid_base = rfa_paid } set_variable = { rfa_rewarded_base = rfa_rewarded } }')
    return (f'{tag} = {{ set_variable = {{ rfa_paid = 0 }} set_variable = {{ rfa_rewarded = 0 }} {paid} {rewarded} {base} '
            f'subtract_from_variable = {{ rfa_paid = rfa_paid_base }} subtract_from_variable = {{ rfa_rewarded = rfa_rewarded_base }} '
            f'set_variable = {{ rfa_pp = political_power }} }}')


def log(tag, key):
    return (f'log = "RFA;day;{tag};{key};[?global.rfa_day];[GetDateText];[?{tag}.currentMoney|.5];[?{tag}.currentDebt|.5];'
            f'[?{tag}.debtTotalsArray^num];[?{tag}.rfa_pp|.5];[?{tag}.rfa_paid];[?{tag}.rfa_rewarded]"')


def setup():
    out = ['set_variable = { global.RGOConstructionLength = %d }' % RECONSTRUCTION_DAYS]
    for tag, (_, techs, states, _) in CASES.items():
        grant = ' '.join(f'{t} = 1' for t in techs)
        out.append(f'{tag} = {{ {f"set_technology = {{ {grant} }}" if grant else ""} add_political_power = 100 }}')
        for state in states:
            out.append(f'{state} = {{ add_building_construction = {{ type = state_infrastructure level = 3 instant_build = yes }} }}')
            out.append(f'if = {{ limit = {{ {state} = {{ state_infrastructure > 2 }} }} log = "RFA;infra;{state};yes;" }} '
                       f'else = {{ log = "RFA;infra;{state};no;" }}')
    return '\n   '.join(out)


def fresh_pins():
    out = []
    for tag, (_, _, _, desire) in CASES.items():
        wish = f'set_country_flag = {desire}' if desire else ''
        for index, (day, stage) in enumerate(STAGES):
            end = STAGES[index + 1][0] if index + 1 < len(STAGES) else 99
            out.append(f'if = {{ limit = {{ check_variable = {{ global.rfa_day > {day - 1} }} check_variable = {{ global.rfa_day < {end} }} '
                       f'{tag} = {{ check_variable = {{ rfa_paid = 0 }} }} }} {tag} = {{ set_variable = {{ currentMoney = {price(tag, stage)} }} {wish} }} }}')
        after = '360' if tag == 'USA' else '0'
        out.append(f'if = {{ limit = {{ {tag} = {{ check_variable = {{ rfa_paid > 0 }} }} }} '
                   f'{tag} = {{ set_variable = {{ currentMoney = {after} }} clr_country_flag = {desire or "rfa_none"} }} }}')
    return '\n  '.join(out)


def human():
    return (f'add_to_variable = {{ global.rfa_human = 1 }} '
            f'if = {{ limit = {{ NOT = {{ has_global_flag = rfa_reload }} }} set_global_flag = rfa_reload '
            f'set_variable = {{ global.rfa_usa_start = USA.rfa_paid }} log = "RFA;reload;[GetDateText];[?global.rfa_usa_start]" }} '
            f'if = {{ limit = {{ check_variable = {{ USA.rfa_paid = global.rfa_usa_start }} }} '
            f'if = {{ limit = {{ check_variable = {{ global.rfa_human < {HUMAN_EXACT_DAYS + 1} }} }} USA = {{ set_variable = {{ currentMoney = 360 }} }} }} '
            f'else = {{ USA = {{ set_variable = {{ currentMoney = 360.00001 }} }} }} }}')


def build(directory, disabled, human_speed):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=False)
    for sub in ('common/on_actions', 'common/bookmarks', 'common/defines', 'common/game_rules', 'tests'):
        (out / sub).mkdir(parents=True)
    bookmark = 'common/bookmarks/the_gathering_storm.txt'
    (out / bookmark).write_bytes((MOD / bookmark).read_bytes())
    rules = (MOD / RULES).read_bytes()
    if rules.startswith(b'\xef\xbb\xbf'):
        raise ValueError('game rules unexpectedly carry a BOM')
    if disabled:
        text = rules.decode('ascii')
        full = ('default = {\r\n\t\tname = FULL\r\n\t\ttext = "RULE_OPTION_CWIC_ECONOMY_FULL"\r\n'
                '\t\tdesc = "RULE_CWIC_ECONOMY_FULL_DESC"\r\n\t}')
        off = ('option = {\r\n\t\tname = DISABLED\r\n\t\ttext = "RULE_OPTION_CWIC_DISABLED"\r\n'
               '\t\tdesc = "RULE_CWIC_ECONOMY_DISABLED_DESC"\r\n\t\tallow_achievements = no\r\n\t}')
        if text.count(full + '\r\n\t' + off) != 1:
            raise ValueError('CWIC_economy rule bodies not found exactly once')
        text = text.replace(full + '\r\n\t' + off,
                            'default = ' + off[len('option = '):] + '\r\n\toption = ' + full[len('default = '):])
        rules = text.encode('ascii')
    (out / RULES).write_bytes(rules)
    if not human_speed:
        (out / 'common/defines/zz_rfa.lua').write_text(
            'NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n', encoding='utf-8')
    items = decisions()
    count = ' '.join(counters(tag, items[tag]) for tag in CASES)
    logs = lambda key: ' '.join(log(tag, key) for tag in CASES)
    reload_pins = ' '.join(f'{tag} = {{ set_variable = {{ currentMoney = 0 }} }}' for tag in CASES if tag != 'USA')
    startup = ' '.join(f'{tag} = {{ set_variable = {{ currentMoney = 0 }} }}' for tag in CASES)
    (out / 'common/on_actions/zz_rfa_accept.txt').write_text(f'''on_actions = {{
 on_startup = {{ effect = {{ {startup} log = "RFA;startup;[?USA.currentMoney|.5]" }} }}
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.rfa_day = 1 }}
  if = {{ limit = {{ check_variable = {{ global.rfa_day = 1 }} }}
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "RFA;mode;disabled" }} else = {{ log = "RFA;mode;enabled" }}
   {setup()}
   log = "RFA;tiers;[?global.RGOTierOne|.5];[?global.RGOTierTwo|.5];[?global.RGOTierThree|.5];[?global.RGOConstructionLength]"
  }}
  {count}
  if = {{ limit = {{ is_ai = yes }} {logs('fresh')}
  {fresh_pins()}
  }}
  if = {{ limit = {{ is_ai = no }} {human()} {logs('reload')} {reload_pins} }}
  if = {{ limit = {{ check_variable = {{ global.rfa_day = {CHECKPOINT_DAY} }} }} set_variable = {{ global.rfa_ckpt = 1 }} log = "RFA;checkpoint;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.rfa_day = {CHECKPOINT_DAY + 1} }} }} set_variable = {{ global.rfa_ckpt = 2 }} }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "RFA;gdp;USA;[GetDateText];[?cwic_gdp_monthly|.5]" }}
  if = {{ limit = {{ is_ai = yes check_variable = {{ global.rfa_day = {CHECKPOINT_DAY + 1} }} }} log = "RFA;done;fresh;[GetDateText]" }}
  if = {{ limit = {{ is_ai = no check_variable = {{ global.rfa_human = 16 }} }} log = "RFA;done;reload;[GetDateText]" }}
 }} }}
}}
''', encoding='utf-8')
    (out / 'tests/zz_rfa_accept.txt').write_text('''last_date = 1950.1.1
tests = { rfa_checkpoint = { success = { always = no } fail = { check_variable = { global.rfa_ckpt = 1 } } } }
''', encoding='utf-8')
    (out / 'descriptor.mod').write_text('name="RGO Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n', encoding='utf-8')
    print(out.resolve())


CASH, DEBT, ROWS, PP, PAID, REWARDED = range(6)


def parse_log(path):
    rows, marks = defaultdict(dict), defaultdict(int)
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if MARKER not in line:
            continue
        parts = line.split(MARKER, 1)[1].split(';')
        if parts[0] == 'day':
            _, tag, key, day, date = parts[:5]
            rows[key, tag][int(D(day))] = (date, [D(v.replace(',', '') or '0') for v in parts[5:]])
        else:
            marks[tuple(parts)] += 1
    return rows, marks


def check_fresh(rows, mode, failures):
    """No purchase in the below/exact/0/-1 stages; one at price + .00001; cash after .00001 in Full only.

    The log runs before the daily pin, so day d shows the outcome of the cash pinned on day d - 1."""
    bought = {}
    for tag in CASES:
        series = rows['fresh', tag]
        for index, (day, stage) in enumerate(STAGES[:-1]):
            end = STAGES[index + 1][0]
            window = [series.get(d) for d in range(day + 1, end + 1)]
            if None in window:
                failures.append(f'{tag} {stage}: missing logs')
                continue
            pinned = D(price(tag, stage))
            for date, v in window:
                if v[PAID] or v[CASH] != pinned:
                    failures.append(f'{tag} {stage}: bought or cash moved on {date} ({v[CASH]}, paid {v[PAID]})')
            if window[0][1][DEBT] != window[-1][1][DEBT] or window[0][1][ROWS] != window[-1][1][ROWS]:
                failures.append(f'{tag} {stage}: debt moved')
        hits = sorted(d for d, (_, v) in series.items() if v[PAID])
        if not hits:
            failures.append(f'{tag}: AI did not buy at {price(tag, "above")}')
            continue
        day = hits[0]
        date, after = series[day]
        _, before = series[day - 1]
        bought[tag] = day
        want = D('0.00001') if mode == 'enabled' else D(price(tag, 'above'))
        if after[PAID] != 1:
            failures.append(f'{tag}: {after[PAID]} purchases at once')
        if after[CASH] != want and '1 June' not in date:
            failures.append(f'{tag}: cash after purchase {after[CASH]} on {date}, expected {want}')
        if after[DEBT] > before[DEBT] or after[ROWS] > before[ROWS]:
            failures.append(f'{tag}: debt or debt rows grew at purchase')
        print(f'{tag}: bought on {date} (day {day}), cash {before[CASH]} -> {after[CASH]}, '
              f'political power {before[PP]} -> {after[PP]}')
    return bought


def check_reload(rows, marks, mode, failures, clicks, bought):
    reload = {tag: rows['reload', tag] for tag in CASES}
    if not any(reload.values()):
        failures.append('reload: no logs')
        return
    for tag in CASES:
        series = reload[tag]
        last_date, last = series[max(series)]
        if tag not in LONG and tag in bought and last[REWARDED] < 1:
            failures.append(f'{tag}: purchase not rewarded by {last_date}')
        if last[REWARDED] > last[PAID]:
            failures.append(f'{tag}: rewards without payment ({last[REWARDED]} > {last[PAID]})')
        days = sorted(series)
        for earlier, later in zip(days, days[1:]):
            a, b = series[earlier][1], series[later][1]
            if b[REWARDED] > a[REWARDED] and (b[DEBT] > a[DEBT] or b[ROWS] > a[ROWS]):
                failures.append(f'{tag}: debt grew with the reward on {series[later][0]}')
    usa = reload['USA']
    days = sorted(usa)
    start = usa[days[0]][1][PAID]
    exact = [usa[d] for d in days[1:HUMAN_EXACT_DAYS + 1]]
    if any(v[PAID] != start for _, v in exact):
        failures.append('human USA bought at exactly 360')
    if clicks:
        hits = [d for d in days if usa[d][1][PAID] > start]
        if not hits:
            failures.append('human USA click at 360.00001 did not buy')
        else:
            date, after = usa[hits[0]]
            want = D('0.00001') if mode == 'enabled' else D('360.00001')
            if after[CASH] != want:
                failures.append(f'human USA cash after click {after[CASH]} on {date}, expected {want}')
            if after[DEBT] > usa[hits[0] - 1][1][DEBT]:
                failures.append('human USA debt grew at the click')


def check(paths, mode, clicks):
    fresh, fresh_marks = parse_log(paths[0])
    reload, reload_marks = parse_log(paths[1])
    failures = []
    if fresh_marks.get(('mode', mode), 0) != 1:
        failures.append(f'fresh run mode is not {mode}')
    if not any(k[:2] == ('done', 'fresh') for k in fresh_marks):
        failures.append('fresh run did not finish')
    if not any(k[:2] == ('done', 'reload') for k in reload_marks):
        failures.append('reload did not finish')
    if not any(k[0] == 'gdp' for k in fresh_marks):
        failures.append('no June close logged')
    for state in sorted({s for _, _, states, _ in CASES.values() for s in states}):
        if not any(k[:3] == ('infra', str(state), 'yes') for k in fresh_marks):
            failures.append(f'state {state} infrastructure not raised')
    bought = check_fresh(fresh, mode, failures)
    check_reload(reload, reload_marks, mode, failures, clicks, bought)
    print('\n'.join(failures) or f'check OK: {mode}, {len(bought)} AI purchases at price + .00001, '
                                 f'none at or below; rewards after reload{", human click" if clicks else ""}')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    b = sub.add_parser('build')
    b.add_argument('directory')
    b.add_argument('--disabled', action='store_true')
    b.add_argument('--human-speed', action='store_true')
    c = sub.add_parser('check')
    c.add_argument('--mode', choices=('enabled', 'disabled'), required=True)
    c.add_argument('--no-clicks', action='store_true')
    c.add_argument('logs', nargs=2)
    args = parser.parse_args()
    if args.command == 'build':
        build(args.directory, args.disabled, args.human_speed)
        return 0
    return check(args.logs, args.mode, not args.no_clicks)


if __name__ == '__main__':
    sys.exit(main())
