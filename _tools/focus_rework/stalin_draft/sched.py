"""Walk the draft's historical path day by day and write data.json for build.py.

Fails (exit 1) if a prerequisite is missing, a dated focus starts more than
35 days after its date floor, a deadline is missed, or the path runs past
Stalin's death. Usage: python sched.py
"""
import datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import N

START, END, SLIP = '1949.5.23', '1953.3.5', 35
ORDER = ('G1 G2 P0 C1 F0 A1a C2 K1b K2 I1 S1 I3 C3a S2 K3a I5b Y1 G3 B1 K4a '
         'S5 Y2b C4a B3 G5a G4a W1a G6 G7 B4a C5 C7a').split()

D = lambda s: dt.date(*map(int, s.split('.')))
by = {x['id']: x for x in N}
for x in N:
    x['hist'] = int(x['id'] in ORDER)

done, t, bad = set(), D(START), []
for i in ORDER:
    f = by[i]
    for p in f['pre']:
        if not any(q in done for q in p.split('|')):
            bad.append(f'{i}: prerequisite {p} not done')
    s = max(t, D(f['f'])) if f['f'] else t
    e = s + dt.timedelta(f['c'])
    note = ''
    if f['f']:
        slip = (s - D(f['f'])).days
        note = f'slip {slip}'
        if slip > SLIP:
            bad.append(f'{i}: starts {slip} days after {f["f"]}')
    if f['u']:
        note = 'deadline ' + ('ok' if e <= D(f['u']) else 'MISSED')
        if e > D(f['u']):
            bad.append(f'{i}: misses deadline {f["u"]}')
    print(f'{i:5} {s} -> {e} {note}')
    t = e
    done.add(i)
if t > D(END):
    bad.append(f'path ends {t}, after {END}')
print(f'end {t}, slack {(D(END) - t).days} days, '
      f'{sum(x["k"] == "focus" for x in N)} clickable, {sum(x["k"] == "obj" for x in N)} objectives')
json.dump(dict(N=N, H=ORDER), open(os.path.join(HERE, 'data.json'), 'w'))
if bad:
    sys.exit('\n'.join(bad))
