"""Build and inspect a disposable runtime overlay for batch 1 (space launches, joint mission).

    python _tools/economy_check/space_finance_runtime.py build DIR [--disabled] [--human-speed]
    python _tools/economy_check/space_finance_runtime.py check --mode enabled FRESH.log RELOAD.log

Run only in an isolated game profile. The fresh run (hands-off USA) drives AI launches for USA and
SOV through pinned cash stages and sends the joint invitation to AI members at five cash levels.
A binary reload as the human USA repeats the AI cases on other countries (SOV probe launch, five
new members) and sends the joint invitation to USA four times: .2 left to time out, .50001 left to
time out, then .5 and .50001 for clicks. --human-speed omits the unbound game-speed define, for the
clicking reload. --disabled writes a BOM-free copy of the game rules with the CWIC_economy option
bodies swapped.
"""
import argparse
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

D = Decimal
MARKER = 'SFA;'
RULES = 'common/game_rules/00_game_rules.txt'
MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
LEDGER_VARS = ('currentMoney', 'currentDebt', 'currentDebtPayments', 'CWIC_fx_reserves', 'debtTotalsArray^num',
               'debtPaymentArray^num', 'debtOwnerArray^num', 'debtOwnerDomesticStatusArray^num',
               'debtInterestArray^num', 'cwic_space_sat_tier', 'cwic_space_crew_tier', 'cwic_space_probe_tier')
CASH, DEBT = 0, 1
FRESH_JOINT = {'ENG': '0.2', 'FRA': '0.5', 'ITA': '0.50001', 'CAN': '0', 'HOL': '-1'}
RELOAD_JOINT = {'BEL': '0.2', 'NOR': '0.5', 'AST': '0.50001', 'DEN': '0', 'LUX': '-1'}
# Launch stages (fresh, days 1-8): (first day, tag, cash pinned, launch expected to be bought there)
STAGES = (('SOV', ((1, '2', None), (3, '2.00001', 'sat'), (5, '5', None), (7, '5.00001', 'crew'))),
          ('USA', ((1, '0', None), (3, '-1', None), (5, '1', None), (7, '1.00001', 'sat'))))
HUMAN = ((1, 'A', '0.2', 'timeout'), (16, 'E', '0.50001', 'timeout'), (31, 'B', '0.5', 'click'),
         (33, 'C', '0.50001', 'click'))


def ledger(tag):
    fields = ';'.join(f'[?{tag}.{name}|.5]' for name in LEDGER_VARS)
    mods = ' '.join(f'if = {{ limit = {{ {tag} = {{ has_dynamic_modifier = {{ modifier = cwic_space_{m}_launch }} }} }} '
                    f'set_temp_variable = {{ sfa_{m} = 1 }} }}' for m in ('satellite', 'crewed', 'probe'))
    flag = (f'if = {{ limit = {{ {tag} = {{ has_country_flag = cwic_space_guest_crew }} }} '
            f'set_temp_variable = {{ sfa_flag = 1 }} }}')
    reset = ' '.join(f'set_temp_variable = {{ {v} = 0 }}' for v in ('sfa_satellite', 'sfa_crewed', 'sfa_probe', 'sfa_flag'))
    return reset, f'{mods} {flag}', f'{fields};[?sfa_satellite];[?sfa_crewed];[?sfa_probe];[?sfa_flag]'


def log(kind, tag, key=''):
    reset, probe, fields = ledger(tag)
    return f'{reset} {probe} log = "SFA;{kind};{tag};{key};[?global.sfa_day];[GetDateText];{fields}"'


def joint(tags):
    out = []
    for tag, cash in tags.items():
        out.append(f'{tag} = {{ set_variable = {{ currentMoney = {cash} }} clr_country_flag = cwic_space_guest_crew }}')
        out.append(f'if = {{ limit = {{ {tag} = {{ cwic_can_afford_upkeep = yes }} }} log = "SFA;upkeep;{tag};yes" }} '
                   f'else = {{ log = "SFA;upkeep;{tag};no" }}')
        out.append(log('jbefore', tag, cash))
        out.append(f'{tag} = {{ country_event = {{ id = cwic_space_joint.1 }} }}')
    return '\n   '.join(out)


def launch_setup():
    flags = ('set_country_flag = cwic_sp_completed_sp_payload_early_satellite '
             'set_country_flag = cwic_sp_completed_sp_crew_orbital_capsule')
    prices = ('set_variable = { cwic_space_cost_sat = 2 } set_variable = { cwic_space_cost_crew = 5 } '
              'set_variable = { cwic_space_cost_probe = 3 }')
    return (f'SOV = {{ {flags} {prices} }} USA = {{ {flags} set_country_flag = cwic_sp_completed_sp_probe_lunar_flyby '
            f'{prices} cwic_space_reusable_launches = yes }} log = "SFA;prices;USA;[?USA.cwic_space_cost_sat|.5];'
            f'[?USA.cwic_space_cost_crew|.5];[?USA.cwic_space_cost_probe|.5];SOV;[?SOV.cwic_space_cost_sat|.5];'
            f'[?SOV.cwic_space_cost_crew|.5]"')


def stage_pins():
    out = []
    for tag, stages in STAGES:
        for index, (day, cash, _) in enumerate(stages):
            end = stages[index + 1][0] if index + 1 < len(stages) else 9
            out.append(f'if = {{ limit = {{ check_variable = {{ global.sfa_day > {day - 1} }} '
                       f'check_variable = {{ global.sfa_day < {end} }} }} {tag} = {{ set_variable = {{ currentMoney = {cash} }} }} '
                       f'log = "SFA;stage;{tag};{cash};[?global.sfa_day]" }}')
    return '\n  '.join(out)


def human_branch():
    out = ['add_to_variable = { global.sfa_human = 1 }', log('human', 'USA', '[?global.sfa_human]')]
    for index, (day, label, cash, how) in enumerate(HUMAN):
        end = HUMAN[index + 1][0] if index + 1 < len(HUMAN) else 60
        out.append(f'if = {{ limit = {{ check_variable = {{ global.sfa_human = {day} }} }} clr_country_flag = cwic_space_guest_crew '
                   f'set_variable = {{ currentMoney = {cash} }} {log("hbefore", "USA", label)} '
                   f'SOV = {{ USA = {{ country_event = {{ id = cwic_space_joint.1 }} }} }} log = "SFA;hsent;USA;{label};{how}" }}')
        out.append(f'if = {{ limit = {{ check_variable = {{ global.sfa_human > {day - 1} }} '
                   f'check_variable = {{ global.sfa_human < {end} }} NOT = {{ has_country_flag = cwic_space_guest_crew }} }} '
                   f'set_variable = {{ currentMoney = {cash} }} }}')
    return '\n   '.join(out)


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
        (out / 'common/defines/zz_sfa.lua').write_text(
            'NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n', encoding='utf-8')
    reload_cases = (f'SOV = {{ set_country_flag = cwic_sp_completed_sp_probe_lunar_flyby '
                    f'set_variable = {{ cwic_space_cost_probe = 3 }} }}\n   {joint(RELOAD_JOINT)}')
    probe_pin = ('if = { limit = { check_variable = { global.sfa_human < 3 } } SOV = { set_variable = { currentMoney = 3 } } } '
                 'else_if = { limit = { check_variable = { global.sfa_human < 5 } } SOV = { set_variable = { currentMoney = 3.00001 } } }')
    (out / 'common/on_actions/zz_sfa_accept.txt').write_text(f'''on_actions = {{
 on_daily_USA = {{ effect = {{
  add_to_variable = {{ global.sfa_day = 1 }}
  if = {{ limit = {{ is_ai = yes }}
   {log('launch', 'SOV')}
   {log('launch', 'USA')}
   {' '.join(log('jday', t) for t in FRESH_JOINT)}
  }}
  if = {{ limit = {{ check_variable = {{ global.sfa_day = 1 }} }}
   set_global_flag = cwic_ft_obs_enabled
   if = {{ limit = {{ cwic_economy_disabled = yes }} log = "SFA;mode;disabled" }} else = {{ log = "SFA;mode;enabled" }}
   {launch_setup()}
   {joint(FRESH_JOINT)}
  }}
  if = {{ limit = {{ is_ai = yes }}
  {stage_pins()}
  }}
  if = {{ limit = {{ check_variable = {{ global.sfa_day = 2 }} }} set_variable = {{ global.sfa_ckpt = 1 }} log = "SFA;checkpoint;[GetDateText]" }}
  if = {{ limit = {{ check_variable = {{ global.sfa_day = 3 }} }} set_variable = {{ global.sfa_ckpt = 2 }} }}
  if = {{ limit = {{ is_ai = no }}
   if = {{ limit = {{ NOT = {{ has_global_flag = sfa_reload }} }} set_global_flag = sfa_reload log = "SFA;reload;[GetDateText]"
    {reload_cases}
   }}
   {log('launch', 'SOV', 'reload')}
   {' '.join(log('jday', t, 'reload') for t in RELOAD_JOINT)}
   {probe_pin}
   {human_branch()}
  }}
  if = {{ limit = {{ date > 1949.6.1 date < 1949.6.3 }} log = "SFA;gdp;USA;[GetDateText];[?cwic_gdp_monthly|.5]" }}
  if = {{ limit = {{ is_ai = yes check_variable = {{ global.sfa_day = 12 }} }} log = "SFA;done;fresh;[GetDateText]" }}
  if = {{ limit = {{ is_ai = no check_variable = {{ global.sfa_human = 36 }} }} log = "SFA;done;reload;[GetDateText]" }}
 }} }}
}}
''', encoding='utf-8')
    (out / 'tests/zz_sfa_accept.txt').write_text('''last_date = 1950.1.1
tests = { sfa_checkpoint = { success = { always = no } fail = { check_variable = { global.sfa_ckpt = 1 } } } }
''', encoding='utf-8')
    (out / 'descriptor.mod').write_text('name="Space Finance Acceptance"\nsupported_version="1.20.*"\n'
                                        'dependencies={ "Cold War Iron Curtain Dev Build" }\n'
                                        'replace_path="tests"\nreplace_path="common/bookmarks"\n', encoding='utf-8')
    print(out.resolve())


def parse_log(path):
    rows, marks = defaultdict(list), defaultdict(int)
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        if MARKER not in line:
            continue
        parts = line.split(MARKER, 1)[1].split(';')
        if parts[0] in ('launch', 'jday', 'jbefore', 'human', 'hbefore'):
            kind, tag, key, day, date = parts[:5]
            rows[kind, tag].append((key, int(D(day or '0')), date, [D(v.replace(',', '')) for v in parts[5:]]))
        else:
            marks[tuple(parts)] += 1
    return rows, marks


MODIFIER = {'sat': 12, 'crew': 13, 'probe': 14}
FLAG = 15


def check_launches(rows, mode, failures):
    """Fresh AI stages: no purchase at or below the price; one at price + .00001, posting only in Full.

    The daily log runs before the pin, so days day+1..end show the outcome of the pinned days."""
    total = 0
    for tag, stages in STAGES:
        series = {day: values for key, day, _, values in rows['launch', tag] if not key}
        for index, (day, cash, bought) in enumerate(stages):
            end = stages[index + 1][0] if index + 1 < len(stages) else 9
            observed = [(d, series.get(d)) for d in range(day + 1, end + 1)]
            if any(v is None for _, v in observed):
                failures.append(f'{tag} stage {cash}: missing daily logs')
                continue
            total += 1
            start = observed[0][1]
            if any(v[DEBT] != start[DEBT] or v[4:9] != start[4:9] for _, v in observed):
                failures.append(f'{tag} stage {cash}: debt or debt rows moved')
            if bought is None:
                if any(v[CASH] != D(cash) for _, v in observed):
                    failures.append(f'{tag} stage {cash}: cash moved without a purchase {[str(v[CASH]) for _, v in observed]}')
                if any(v[MODIFIER['sat']] or v[MODIFIER['crew']] or v[MODIFIER['probe']] for _, v in observed
                       if not (tag == 'SOV' and day >= 5)):
                    failures.append(f'{tag} stage {cash}: a launch was bought at or below its price')
                if tag == 'SOV' and day >= 5 and any(v[MODIFIER['crew']] for _, v in observed):
                    failures.append(f'SOV crew bought at {cash}')
                continue
            hits = [v for _, v in observed if v[MODIFIER[bought]]]
            if not hits:
                failures.append(f'{tag} stage {cash}: AI did not buy {bought}')
                continue
            want = D('0.00001') if mode == 'enabled' else D(cash)
            if hits[0][CASH] != want:
                failures.append(f'{tag} {bought} at {cash}: cash after {hits[0][CASH]}, expected {want}')
    return total


def check_joint(rows, marks, tags, key, mode, failures):
    total = 0
    for tag, cash in tags.items():
        before = [r for r in rows['jbefore', tag] if r[0] == cash]
        after = [r for r in rows['jday', tag] if r[0] == key]
        if len(before) != 1 or not after:
            failures.append(f'{tag}: missing joint logs')
            continue
        start, base = before[0][1], before[0][3]
        later = [v for _, day, _, v in after if day > start + 1]
        if not later:
            failures.append(f'{tag}: no log after the invitation')
            continue
        last = later[min(len(later) - 1, 2)]
        upkeep = marks.get(('upkeep', tag, 'yes'), 0)
        paid = D(cash) > D('0.5') and upkeep
        want_cash = base[CASH] - (D('0.5') if paid and mode == 'enabled' else 0)
        total += 1
        if (last[CASH], last[DEBT], last[4:9], last[FLAG]) != (want_cash, base[DEBT], base[4:9], D(1) if paid else D(0)):
            failures.append(f'{tag} at {cash}: cash/debt/rows/flag {last[CASH]} {last[DEBT]} {last[4:9]} {last[15]}, '
                            f'expected {want_cash} {base[DEBT]} {base[4:9]} {1 if paid else 0}')
    return total


def check_human(rows, mode, failures, clicks):
    """USA invitations: paid only above .5 (cash falls by .5 in Full); debt and debt rows never grow.

    The June close falls inside the timeout windows, so debt is checked day over day, not against the start."""
    total = 0
    series = [(int(D(key)), values) for key, _, _, values in rows['human', 'USA']]
    sent = {r[0]: r for r in rows['hbefore', 'USA']}
    for index, (day, label, cash, how) in enumerate(HUMAN):
        if how == 'click' and not clicks:
            continue
        if label not in sent:
            failures.append(f'human {label}: not sent')
            continue
        end = HUMAN[index + 1][0] if index + 1 < len(HUMAN) else 36
        window = [v for d, v in series if day < d <= end]
        if len(window) < 2:
            failures.append(f'human {label}: no logs')
            continue
        total += 1
        paid = D(cash) > D('0.5')
        flagged = [v for v in window if v[FLAG] == 1]
        if paid != bool(flagged):
            failures.append(f'human {label} at {cash}: flag {bool(flagged)}, expected {paid}')
        for earlier, later in zip(window, window[1:]):
            if later[DEBT] > earlier[DEBT] or any(b > a for a, b in zip(earlier[4:9], later[4:9])):
                failures.append(f'human {label} at {cash}: debt or debt rows grew')
                break
        if paid:
            want = D('0.00001') if mode == 'enabled' else D(cash)
            if flagged[0][CASH] != want:
                failures.append(f'human {label}: cash after payment {flagged[0][CASH]}, expected {want}')
        elif window[-1][CASH] != D(cash):
            failures.append(f'human {label}: cash {window[-1][CASH]} at the end, expected the pinned {cash}')
    return total


def check_probe(rows, mode, failures):
    """Reload: SOV pinned at exactly 3 for two days, then 3.00001."""
    series = sorted((day, values) for key, day, _, values in rows['launch', 'SOV'] if key == 'reload')
    hits = [v for _, v in series if v[MODIFIER['probe']]]
    exact = [v for _, v in series[:3]]
    if not series:
        failures.append('reload: no SOV probe logs')
        return 0
    if any(v[MODIFIER['probe']] for v in exact[:2]):
        failures.append('reload: SOV bought the probe at exactly 3')
    if not hits:
        failures.append('reload: SOV did not buy the probe at 3.00001')
        return 2
    want = D('0.00001') if mode == 'enabled' else D('3.00001')
    if hits[0][CASH] != want:
        failures.append(f'reload: SOV probe cash after {hits[0][CASH]}, expected {want}')
    return 2


def check(paths, mode, clicks):
    failures, total = [], 0
    for index, path in enumerate(paths):
        rows, marks = parse_log(path)
        if not index:
            if marks.get(('mode', mode)) != 1:
                failures.append(f'{path}: missing mode {mode}')
            total += check_launches(rows, mode, failures)
            total += check_joint(rows, marks, FRESH_JOINT, '', mode, failures)
            continue
        if marks.get(('mode', mode)):
            failures.append(f'{path}: fresh setup repeated during reload')
        total += check_joint(rows, marks, RELOAD_JOINT, 'reload', mode, failures)
        total += check_probe(rows, mode, failures)
        total += check_human(rows, mode, failures, clicks)
    print(f'cases: {total}')
    print('\n'.join(failures[:100]) or f'space finance runtime check OK ({mode})')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    build_parser = sub.add_parser('build')
    build_parser.add_argument('directory')
    build_parser.add_argument('--disabled', action='store_true')
    build_parser.add_argument('--human-speed', action='store_true')
    check_parser = sub.add_parser('check')
    check_parser.add_argument('--mode', required=True, choices=('enabled', 'disabled'))
    check_parser.add_argument('--no-clicks', action='store_true', help='reload without the two human clicks')
    check_parser.add_argument('logs', nargs=2, metavar=('FRESH', 'RELOAD'))
    args = parser.parse_args()
    try:
        if args.command == 'build':
            build(args.directory, args.disabled, args.human_speed)
            return 0
        return int(check(args.logs, args.mode, not args.no_clicks))
    except (OSError, ValueError, InvalidOperation, KeyError) as exc:
        print(f'ERROR {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
