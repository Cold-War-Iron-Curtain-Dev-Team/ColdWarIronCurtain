# Turn the drawio outline into n(...) lines for the clicked tree, with my annotations.
import json, re, sys
P = json.load(open(sys.argv[1]))['Страница 1']
C, E = P['cells'], P['edges']
slug = lambda s: 'B_' + re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')[:40]
pre = {}
for a, b, s in E:
    if a in C and b in C and C[a]['v'] and C[b]['v']:
        pre.setdefault(b, []).append(a)
ECON = {"Launch the Sixth Five-Year Plan","Accelerate Consumer Goods Factories","Expand Fuel Extraction in Siberia","Institute Skilled Labor Bonus System","Upgrade Tractor & Machinery Production","Reorganize Public Distribution Networks","Encourage Heavy Machinery Exports","Deploy Pilot Housing Projects","Revamp Transport Infrastructure within greater Moscow Area","Assess Midway Outcomes of the 6th Plan","Accelerate Petrochemical Industry Growth","Develop Modern Irrigation in Central Asia","Expand Nuclear Power Infrastructure","Increase Collective Farm Mechanization","Upgrade Civilian Vehicle Manufacturing","Raise Skilled Worker Salaries","Reform the Collective Procurement Quotas","Launch Consumer Electronics Factories","Roll Out High-Speed Rail Connections","Reorganize into a Second Seventh Year Plan","Prioritize Chemical and Plastics Industry","Advance Nuclear Energy Integration","Bolster Light-Industry Export Targets","Public-Private Research Collaboratives","Open Special Economic Zones","Create Soviet Conglomerates","Welcome Western Investments","Assess Midway Outcomes of the 2th Plan"}
SKIP = ECON | {"Housing Problems Got Worse","Back to Reforms","1961","Analyze","Fund Son's Projects","The MVD","The Army","The People","The Party"}
A = json.load(open(sys.argv[2]))  # annotations
out = []
ids = {k: slug(v['v']) for k, v in C.items() if v['v']}
for k, v in sorted(C.items(), key=lambda kv: (kv[1]['y'], kv[1]['x'])):
    name = v['v']
    if not name or name in SKIP or ' focus of ' in name or v['fill'] == 'none' or len(name) > 90 or v['x'] < -200 or v['x'] > 2400:
        continue
    ch = 1 if v['y'] <= 1240 else 2
    if ch == 1:
        x, y = 22 + v['x'] / 160, (v['y'] - 40) / 100 + 1
    else:
        x, y = 43 + (v['x'] + 120) / 160, (v['y'] - 1400) / 100
    a = A.get(name, {})
    ps = [ids[p] for p in pre.get(k, []) if C[p]['v'] not in SKIP]
    join = a.get('join', 'or' if len(ps) > 1 else 'and')
    pl = ['|'.join(ps)] if (ps and join == 'or') else ps
    if name == "Beria's Union": pl = ['B_XXIth_CPSU_Congress']
    if name == 'Elect New Presidium Members': pass
    if name == 'End State of Emergency': pl = ['B_Rely_on_Local_Government_of_SSR_s|B_Empower_MVD_in_SSR_s|B_Create_MVD_Special_Commissions']
    args = [repr(ids[k]), repr(name), f'{x:g}', f'{y:g}', str(a.get('c', 50)), repr(pl)]
    kw = []
    if 'ex' in a:
        allids = set(ids.values())
        exl = [next(i for i in allids if i == e or i.startswith(e) or (len(i) >= 40 and e.startswith(i))) for e in a['ex']]
        kw.append(f'ex={exl!r}')
    for key in ('f', 'u'):
        if key in a: kw.append(f'{key}={a[key]!r}')
    kw.append(f"tag={a.get('t','lever')!r}")
    if a.get('alt'): kw.append('alt=1')
    fx = a.get('fx', [])
    if a.get('F'): fx = ['Forces: ' + a['F']] + fx
    kw.append(f'fx={fx!r}')
    kw.append(f"was={['Your draft: ' + name]!r}")
    if a.get('lk'): kw.append(f"lk={a['lk']!r}")
    out.append(f"n({', '.join(args)}, {', '.join(kw)})")
print('\n'.join(out))
