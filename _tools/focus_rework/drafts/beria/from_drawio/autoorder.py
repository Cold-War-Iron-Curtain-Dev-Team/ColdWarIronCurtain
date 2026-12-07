# Greedy default (AI) path for the Beria draft: non-alt nodes, first non-alt of each exclusive group,
# dated focuses taken before they slip 35 days. Prints ORDER.
import importlib.util, datetime as dt, sys
s = importlib.util.spec_from_file_location('d', sys.argv[1]); d = importlib.util.module_from_spec(s); s.loader.exec_module(d)
D = lambda x: dt.date(*map(int, x.split('.')))
N = [x for x in d.N if x['k'] == 'focus' and not x['alt'] and not x['id'].startswith('Z')]
by = {x['id']: x for x in N}
t, end = D(sys.argv[2]), D(sys.argv[3])
done, excl, order = {'EV0'}, set(), []
ok = lambda x: all(any(q in done for q in p.split('|')) for p in x['pre'])
while True:
    av = [x for x in N if x['id'] not in done and x['id'] not in excl and ok(x)]
    if not av: break
    dated = sorted([x for x in av if x['f']], key=lambda x: D(x['f']))
    due = [x for x in dated if D(x['f']) <= t]
    pend = sorted([x for x in N if x['f'] and x['id'] not in done and x['id'] not in excl], key=lambda x: D(x['f']))
    def ancestors(k):
        out, st = set(), [k]
        while st:
            for g in by[st.pop()]['pre']:
                alts = [q for q in g.split('|') if q in by and q not in excl]
                if not alts or any(q in done for q in alts): continue
                q = alts[0]
                if q not in out: out.add(q); st.append(q)
        return {a for a in out if a not in done}
    # rank undated focuses by the most urgent dated focus they lead to (its date minus the work still needed)
    urg = {}
    for x in pend:
        A = ancestors(x['id'])
        s = (D(x['f']) - t).days - sum(by[a]['c'] for a in A)
        for a in A: urg[a] = min(urg.get(a, 10**6), s)
    und = sorted([x for x in av if not x['f']], key=lambda x: (urg.get(x['id'], 10**6), x['y'], x['x']))
    if due: c = due[0]
    elif und and not (dated and t + dt.timedelta(und[0]['c']) > D(dated[0]['f']) + dt.timedelta(20)): c = und[0]
    elif dated: c = dated[0]
    else: c = und[0]
    s0 = max(t, D(c['f'])) if c['f'] else t
    e = s0 + dt.timedelta(c['c'])
    if e > end: break
    t = e; done.add(c['id']); order.append(c['id']); excl.update(c['ex'])
print(' '.join(order)); print(len(order), t, file=sys.stderr)
