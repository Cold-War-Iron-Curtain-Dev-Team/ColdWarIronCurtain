#!/usr/bin/env python3
"""Where growth comes from: every state's output split into its factors, every quarter, and added up for the world.

  growth_sources.py build DIR --years 11 [--start 1980]   calibration overlay that also logs the factors of every state
  growth_sources.py report GAME.log [--tag SOV ...] [--states] [--csv FILE]

Run an overlay with: sandbox.sh go NAME DIR -hands_off -start_tag=USA -start_speed=5
The change of a state's output between two samples is divided over its factors by the logarithmic mean (LMDI), which leaves
no remainder; what the factors do not explain (capacity still being taken up, damage) is shown as lag. Land that is lost to
or won from an occupier is kept apart. Figures are points of the year's starting output, so they add up to growth.
"""
import argparse
import collections
import math
import sys
from pathlib import Path

from trade_runtime import BOOKMARKS, MARK, build_natural

STATE = ('cwic_state_output', 'cwic_base', 'cwic_Y', 'cwic_pi', 'cwic_E', 'cwic_wf', 'cwic_lvl^0', 'cwic_lvl^1', 'cwic_lvl^2', 'cwic_lvl^3',
         'cwic_lvl^4', 'resource@rubber', 'cwic_s_rgo', 'cwic_idle', 'cwic_prod', 'cwic_grw', 'cwic_crop_add', 'trr_pj', 'state_development',
         'development_progress', 'HDI_EDU', 'State_HDI')
COUNTRY = ('grossdomesticproduct', 'cwic_mciv', 'cwic_mofp') + tuple(f'cwic_bon^{i}' for i in range(9)) + (
    'cwic_gr_inv', 'cwic_gr_ord', 'cwic_gr_lead', 'economic_x_axis', 'development_level_value', 'development_funding', 'currentMoney',
    'num_of_civilian_factories', 'development_expenditure', 'development_states_active', 'development_states_blocked',
    'modifier@productivity_factor', 'modifier@workforce_ratio') + tuple(f'cwic_bon_{k}^{i}' for i in range(9) for k in ('base', 't'))
CAUSES = ('growth rules', 'development', 'schooling', 'infrastructure', 'factories', 'offices', 'arms, docks', 'mills', 'farms', 'economic system',
          'population', 'labour supply', 'bonuses', 'start level', 'projects', 'raw materials', 'idle labour', 'lag', 'occupation')


def rows(start):
    state = ';'.join(f'[?{v}|.5]' for v in STATE)
    country = ';'.join(f'[?{v}|.5]' for v in COUNTRY)
    return (f'if = {{ limit = {{ NOT = {{ has_variable = global.trr_q }} }} set_variable = {{ global.trr_q = {0 if start == "1949" else 1} }} '
            'set_temp_variable = { trr_now = 1 } } '
            'else = { set_temp_variable = { trr_now = 0 } add_to_variable = { global.trr_q = 1 } '
            'if = { limit = { check_variable = { global.trr_q > 2 } } set_variable = { global.trr_q = 0 } } '
            'if = { limit = { check_variable = { global.trr_q = 1 } } set_temp_variable = { trr_now = 1 } } } '
            'if = { limit = { check_variable = { trr_now = 1 } } '
            f'log = "{MARK}gsample;[?global.trr_day|.0];[GetYear];[GetMonth]" '
            'every_state = { limit = { owner = { exists = yes } has_variable = cwic_state_output } '
            'owner = { set_temp_variable = { trr_o = THIS.id } } set_temp_variable = { trr_use = 1 } '
            'if = { limit = { cwic_state_occupied = yes } set_temp_variable = { trr_use = 0.5 } } '
            'set_temp_variable = { trr_pj = 0 } for_each_loop = { array = cwic_pj_out value = v add_to_temp_variable = { trr_pj = v } } '
            f'log = "{MARK}gs;[THIS.GetID];[?var:trr_o.GetTag];[?trr_use|.1];{state}" }} '
            f'every_country = {{ log = "{MARK}gc;[THIS.GetTag];{country}" }} }}')


def load(log):
    samples = []
    with open(log, encoding='utf-8', errors='replace') as f:
        for line in f:
            kind, _, rest = line.partition(MARK)[2].partition(';')
            if kind == 'gsample':
                day, year, month = rest.strip().split(';')
                samples.append((int(day), int(year), month, {}, {}))
            elif kind == 'gs':
                sid, tag, use, *v = rest.strip().split(';')
                samples[-1][3][sid] = (tag, float(use), dict(zip(STATE, map(float, v))))
            elif kind == 'gc':
                tag, *v = rest.strip().split(';')
                samples[-1][4][tag] = dict(zip(COUNTRY, map(float, v)))
    return samples


def lmean(a, b):
    return a if abs(a - b) < 1e-9 * max(a, b, 1e-9) else (a - b) / math.log(a / b)


def factors(s, c):
    """The product part of a state's output: multiplicative factors and the pieces of its capacity."""
    grown = (s['cwic_crop_add'] + s['trr_pj']) * s['cwic_grw'] / 100
    mult = {'development': s['cwic_base'], 'schooling': 1.1 ** s['cwic_Y'], 'labour supply': s['cwic_E'], 'start level': s['cwic_prod'],
            'growth rules': s['cwic_grw'] / 100}
    mult['infrastructure'] = s['cwic_pi'] / max(mult['development'] * mult['schooling'], 1e-9)
    pieces = {'factories': (s['cwic_lvl^0'], c['cwic_mciv']), 'offices': (s['cwic_lvl^1'], c['cwic_mofp']), 'arms, docks': (s['cwic_lvl^2'], 1),
              'mills': (s['cwic_lvl^3'], 1), 'farms': (s['cwic_lvl^4'] + 3 * s['resource@rubber'], 1), 'population': (s['cwic_wf'] * 0.02005722, 1)}
    bon = {'factories': c['cwic_bon^0'], 'offices': c['cwic_bon^1'], 'arms, docks': c['cwic_bon^2'], 'mills': (c['cwic_bon^4'] + c['cwic_bon^5']) / 2,
           'farms': c['cwic_bon^6'], 'population': c['cwic_bon^8']}
    size = sum(n * m for n, m in pieces.values())
    mult['bonuses'] = sum(n * m * bon[k] for k, (n, m) in pieces.items()) / size if size > 0 else 1
    plain = s['cwic_state_output'] - s['cwic_s_rgo'] - s['cwic_idle'] * 0.002 - grown
    return plain, mult, pieces, size, grown


def split(a, b, ca, cb):
    """Change of a state's output from sample a to b by cause."""
    out = collections.Counter()
    pa, ma, qa, sa, ga = factors(a, ca)
    pb, mb, qb, sb, gb = factors(b, cb)
    out['raw materials'] = b['cwic_s_rgo'] - a['cwic_s_rgo']
    out['idle labour'] = 0.002 * (b['cwic_idle'] - a['cwic_idle'])
    out['projects'] = gb - ga
    if min(pa, pb, sa, sb, *ma.values(), *mb.values()) <= 0:
        out['lag'] = pb - pa
        return out
    w = lmean(pa, pb)
    for k in ma:
        out[k] += w * math.log(mb[k] / ma[k])
    ls = lmean(sa, sb)
    for k in qa:
        (na, xa), (nb, xb) = qa[k], qb[k]
        out[k] += w * (nb - na) * (xa + xb) / 2 / ls
        out['economic system'] += w * (xb - xa) * (na + nb) / 2 / ls
    out['lag'] += pb - pa - sum(out[k] for k in out if k not in ('raw materials', 'idle labour', 'projects'))
    return out


def changes(old, new):
    """Yields (state, owner then, owner now, start output, change by cause)."""
    for sid, (tb, ub, b) in new[3].items():
        if sid not in old[3]:
            yield sid, None, tb, 0, collections.Counter(occupation=ub * b['cwic_state_output'])
            continue
        ta, ua, a = old[3][sid]
        d = split(a, b, old[4].get(ta) or new[4][tb], new[4].get(tb) or old[4][ta])
        u = (ua + ub) / 2
        d = collections.Counter({k: v * u for k, v in d.items()})
        d['occupation'] += (ub - ua) * (a['cwic_state_output'] + b['cwic_state_output']) / 2
        yield sid, ta, tb, ua * a['cwic_state_output'], d
    for sid, (ta, ua, a) in old[3].items():
        if sid not in new[3]:
            yield sid, ta, None, ua * a['cwic_state_output'], collections.Counter(occupation=-ua * a['cwic_state_output'])


def report(log, tags, states, out):
    s = load(log)
    first = s[0][0]
    marks = [min(range(len(s)), key=lambda i: abs(s[i][0] - first - 365 * y)) for y in range((s[-1][0] - first) // 360 + 1)]
    world, per, big, base, land = [], collections.defaultdict(list), [], [], collections.defaultdict(list)
    for a, b in zip(marks, marks[1:]):
        w, p, bs, pb, ls = collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter(), collections.Counter()
        for i in range(a, b):
            for sid, ta, tb, start, d in changes(s[i], s[i + 1]):
                w.update(d)
                p[ta or tb].update(d)
                bs[sid] += sum(d.values())
                if ta != tb and sid in s[i + 1][3]:
                    moved = s[i + 1][3][sid][1] * s[i + 1][3][sid][2]['cwic_state_output']
                    ls[ta] -= moved
                    ls[tb] += moved
        for tag, use, v in s[a][3].values():
            pb[tag] += use * v['cwic_state_output']
        base.append(sum(pb.values()))
        world.append(w)
        for t in set(p) | set(pb) | set(ls):
            per[t].append((len(world) - 1, pb[t], p[t], ls[t]))
        big.append(bs)
    names = [f'{s[a][1]}-{str(s[b][1])[2:]}' for a, b in zip(marks, marks[1:])]
    spans = [(s[b][0] - s[a][0]) / 365 for a, b in zip(marks, marks[1:])]
    total = sum(u * v['cwic_state_output'] for _, u, v in s[marks[-1]][3].values())
    print(f'World output {base[0] / 10:.0f} -> {total / 10:.0f}, {100 * ((total / base[0]) ** (1 / sum(spans)) - 1):.2f}% a year')

    def table(title, series, bases):
        print(f'\n{title}, points of the year\'s starting output')
        print(f'{"":16}' + ''.join(f'{n:>9}' for n in names) + f'{"mean":>9}')
        for k in CAUSES + ('total',):
            v = [100 * (sum(x.values()) if k == 'total' else x[k]) / max(bv, 1e-9) for x, bv in zip(series, bases)]
            if k == 'total' or max(map(abs, v)) >= 0.05:
                print(f'{k:16}' + ''.join(f'{x:9.2f}' for x in v) + f'{sum(v) / len(v):9.2f}')
    table('World', world, base)
    for t in tags:
        series, bases, moved = [collections.Counter() for _ in names], [0] * len(names), [0] * len(names)
        for y, b, d, m in per[t]:
            series[y], bases[y], moved[y] = d, b, m
        table(t, series, bases)
        print(f'{"land moved":16}' + ''.join(f'{100 * m / max(b, 1e-9):9.2f}' for m, b in zip(moved, bases)))
        for i in marks:
            c = s[i][4].get(t)
            if c:
                print(f'   {s[i][1]}: GDP {c["grossdomesticproduct"]:.1f} inv {c["cwic_gr_inv"]:.2f} order {c["cwic_gr_ord"]:.2f} lead {c["cwic_gr_lead"]:.0f}% x {c["economic_x_axis"]:.0f} dev policy {c["development_level_value"]:.0f} funded {c["development_funding"]:.2f} active {c["development_states_active"]:.0f} civs {c["num_of_civilian_factories"]:.0f} cash {c["currentMoney"]:.1f}')
    print('\nLargest national contributions, points of world growth')
    for y, n in enumerate(names):
        top = sorted(((100 * sum(d.values()) / base[y], t) for t, r in per.items() for yy, b, d, m in r if yy == y), reverse=True)[:8]
        print(f'{n}: ' + ', '.join(f'{t} {v:.2f}' for v, t in top))
    print('\nState development: states and share of output by level')
    for i in marks:
        n, o = collections.Counter(), collections.Counter()
        for _, u, v in s[i][3].values():
            n[int(v['state_development'])] += 1
            o[int(v['state_development'])] += u * v['cwic_state_output']
        print(f'{s[i][1]}: ' + '  '.join(f'{k}: {n[k]} ({100 * o[k] / sum(o.values()):.0f}%)' for k in range(6)))
    if states:
        for y, n in enumerate(names):
            print(f'{n}: ' + ', '.join(f'{sid} ({s[marks[y + 1]][3][sid][0]}) {100 * v / base[y]:.2f}' for sid, v in big[y].most_common(10) if sid in s[marks[y + 1]][3]))
    if out:
        with open(out, 'w') as f:
            f.write('year,tag,start,land,' + ','.join(CAUSES) + '\n')
            for t, r in sorted(per.items()):
                for y, b, d, m in r:
                    f.write(f'{names[y]},{t},{b:.3f},{m:.3f},' + ','.join(f'{d[k]:.3f}' for k in CAUSES) + '\n')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='command', required=True)
    b = sub.add_parser('build')
    b.add_argument('directory')
    b.add_argument('--years', type=int, default=3)
    b.add_argument('--start', choices=tuple(BOOKMARKS), default='1949')
    r = sub.add_parser('report')
    r.add_argument('log')
    r.add_argument('--tag', nargs='*', default=[])
    r.add_argument('--states', action='store_true')
    r.add_argument('--csv')
    a = p.parse_args()
    if a.command == 'build':
        build_natural(a.directory, a.start, years=a.years, extra=rows(a.start))
    else:
        report(a.log, a.tag, a.states, a.csv)


if __name__ == '__main__':
    sys.exit(main())
