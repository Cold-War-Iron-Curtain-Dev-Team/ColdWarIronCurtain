"""Walk a draft's historical path day by day and write <draft>/data.json for build.py.

The draft folder holds data.py with N (nodes), ORDER (the AI's historical
order), START, END and META. A node's `av` lists completed-focus checks that
are enforced like prerequisites but not drawn as lines. Fails (exit 1) if a prerequisite is missing, a
dated focus starts more than 35 days after its date floor, a deadline is
missed, or the path runs past END. Usage: python sched.py stalin
"""
import datetime as dt, json, os, sys

SLIP = 35
folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1])
src = os.path.join(folder, 'data.py')
d = type('Draft', (), {})()
ns = {}
exec(compile(open(src, encoding='utf-8').read(), src, 'exec'), ns)  # no import: no stale .pyc
d.__dict__.update(ns)

D = lambda s: dt.date(*map(int, s.split('.')))
by = {x['id']: x for x in d.N}
for x in d.N:
    x['hist'] = int(x['id'] in d.ORDER)

done, t, bad = {x['id'] for x in d.N if x['k'] == 'event'}, D(d.START), []
for i in d.ORDER:
    f = by[i]
    for p in f['pre'] + f.get('av', []):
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
if t > D(d.END):
    bad.append(f'path ends {t}, after {d.END}')
print(f'end {t}, slack {(D(d.END) - t).days} days, '
      f'{sum(x["k"] == "focus" for x in d.N)} clickable, {sum(x["k"] == "obj" for x in d.N)} objectives')
meta = dict(d.META, start=d.START, end=d.END)
json.dump(dict(N=d.N, H=d.ORDER, META=meta), open(os.path.join(folder, 'data.json'), 'w'))
if bad:
    sys.exit('\n'.join(bad))
