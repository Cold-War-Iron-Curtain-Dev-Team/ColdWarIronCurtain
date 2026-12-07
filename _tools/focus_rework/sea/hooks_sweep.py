"""Regional hooks sweep for Southeast Asia: who sends what to whom, which flags cross families.

Usage (from repo root): python _tools/focus_rework/sea/hooks_sweep.py > _tools/focus_rework/sea/hooks.md

Static and approximate: an event call's sender is the nearest preceding `id = ...` (focus, event or decision),
scopes are read from the `TAG = {` line itself. Commented lines are skipped.
"""
import collections, os, re, sys

MOD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Cold War Iron Curtain')
REGIONS = {
    'Indochina': 'VIN VIE FRE LAO LOS CAM PQC CCC NLF FUL NUN TAI THO TAM TRP MEO PAO KHR KMP',
    'Burma': 'BRM BCP YAN KAY KND KNN SHA MNL KOK KAC ROH ARA CPB CHN',
    'Malaya and Borneo': 'MLA MAL SGP SWK NBO BRU',
    'Indonesia': 'INO',
    'Philippines': 'PHI HUK',
    'Thailand': 'SIA TTM',
}
REGION = {t: r for r, ts in REGIONS.items() for t in ts.split()}
SEA = set(REGION)
DIRS = ['common/national_focus', 'events', 'common/decisions', 'common/scripted_effects', 'common/scripted_triggers', 'common/on_actions',
        'common/ai_strategy_plans', 'common/scripted_guis', 'common/scripted_localisation', 'common/ideas', 'common/dynamic_modifiers']
SKIP = re.compile(r'/(Old|Need Fix|Need Finished|NEP To Fix|FOR HOTFIX|Trees for 0\.35|Coded|USA 1980s|_disabled)/')
CALL = re.compile(r'\b([A-Z]{3})\s*=\s*\{\s*(country_event|news_event)\s*=\s*(?:\{[^}]*?\bid\s*=\s*)?([\w.]+)')
ID = re.compile(r'^\s*id\s*=\s*([\w.]+)')
DEC = re.compile(r'^\t([A-Za-z_]\w+)\s*=\s*\{')  # decision block at depth 1 inside a category
FLAG_SET = re.compile(r'\bset_global_flag\s*=\s*(?:\{\s*flag\s*=\s*)?([\w@^.]+)')
FLAG_GET = re.compile(r'\bhas_global_flag\s*=\s*(?:\{\s*flag\s*=\s*)?([\w@^.]+)')
FOCUS_DEF = re.compile(r'^\s*id\s*=\s*(\w+)')
FOCUS_READ = re.compile(r'\bhas_completed_focus\s*=\s*(\w+)')
TAGLINE = re.compile(r'\b(?:tag|original_tag)\s*=\s*([A-Z]{3})\b')


def files():
    for d in DIRS:
        for root, _, fs in os.walk(os.path.join(MOD, d)):
            if SKIP.search(root.replace(os.sep, '/') + '/'):
                continue
            if d == 'common/national_focus' and root != os.path.join(MOD, d):
                continue  # parked subfolders
            for f in fs:
                if f.endswith('.txt'):
                    yield os.path.join(root, f)


def rel(p):
    return os.path.relpath(p, MOD).replace(os.sep, '/')


def owner(path, text):
    """Region a file belongs to: by its name, else the SEA region holding most of its `tag =` lines (60%+), else None."""
    name = os.path.basename(path)
    for t in sorted(SEA):
        if re.match(rf'(\d+s_)?{t}[_ \-.]', name):
            return REGION[t]
    for word, r in (('Indochina', 'Indochina'), ('Burma', 'Burma'), ('Malay', 'Malaya and Borneo'), ('Indonesia', 'Indonesia'),
                    ('Huk', 'Philippines'), ('MYR', 'Burma'), ('Brunei', 'Malaya and Borneo'), ('siam', 'Thailand'),
                    ('indonesia', 'Indonesia'), ('Cambodia', 'Indochina'), ('Laos', 'Indochina'), ('Vietnam', 'Indochina')):
        if word in name:
            return r
    tags = TAGLINE.findall(text)
    c = collections.Counter(REGION[t] for t in tags if t in SEA)
    if c and c.most_common(1)[0][1] >= 0.6 * len(tags):
        return c.most_common(1)[0][0]
    return None


calls, sets, gets, fdef, freads = [], collections.defaultdict(set), collections.defaultdict(set), {}, []
own = {}
for p in files():
    text = open(p, encoding='utf-8-sig', errors='replace').read()
    rp = rel(p)
    own[rp] = owner(p, text)
    ctx, depth, scopes, pend = '?', 0, [], None  # scopes: (tag, depth inside it); pend: (tag, kind) awaiting `id =`
    for i, line in enumerate(text.splitlines(), 1):
        line = line.split('#', 1)[0]
        if not line.strip():
            continue
        m = ID.match(line)
        if m and pend is None and depth <= 2:
            ctx = m.group(1)
            if '/national_focus/' in rp:
                fdef[m.group(1)] = rp
        elif depth == 1 and '/decisions/' in rp and DEC.match(line):
            ctx = DEC.match(line).group(1)
        one = CALL.findall(line)
        for t, kind, ev in one:
            calls.append((rp, i, ctx, t, kind, ev))
        if not one:
            if pend and m:
                calls.append((rp, i, ctx, pend[0], pend[1], m.group(1)))
                pend = None
            km = re.search(r'\b(country_event|news_event)\s*=\s*([\w.]+|\{)', line)
            if km and scopes:
                if km.group(2) == '{':
                    pend = (scopes[-1][0], km.group(1))
                else:
                    calls.append((rp, i, ctx, scopes[-1][0], km.group(1), km.group(2)))
            sm = re.match(r'^\s*([A-Z]{3})\s*=\s*\{\s*$', line)
            if sm and sm.group(1) not in ('AND', 'NOT'):
                scopes.append((sm.group(1), depth + 1))
        depth += line.count('{') - line.count('}')
        while scopes and depth < scopes[-1][1]:
            scopes.pop()
        if pend and depth < 1:
            pend = None
        for f in FLAG_SET.findall(line):
            sets[f].add(rp)
        for f in FLAG_GET.findall(line):
            gets[f].add(rp)
        for f in FOCUS_READ.findall(line):
            freads.append((rp, i, f))

out = sys.stdout.write
out('# Southeast Asia hooks sweep\n\nGenerated by `hooks_sweep.py` from live trees, events, decisions, scripted effects and on_actions. '
    'Regions: ' + '; '.join(f'**{r}** {ts}' for r, ts in REGIONS.items()) + '.\n\n'
    'A file\'s region is the SEA region whose tags it names most (or whose prefix it carries); "outside" means it names none.\n\n')

# 1. Inbound: someone outside the target's region sends it an event.
out('## 1. Requests into each region from outside it\n\n')
for r in REGIONS:
    rows = [c for c in calls if REGION.get(c[3]) == r and own[c[0]] != r]
    out(f'### {r} ({len(rows)})\n\n')
    if not rows:
        out('None.\n\n')
        continue
    out('| Receiver | Event | Sender (focus/event/decision) | File:line | Sender region |\n|---|---|---|---|---|\n')
    for rp, i, ctx, t, kind, ev in sorted(rows, key=lambda c: (c[3], c[0], c[1])):
        out(f'| {t} | `{ev}`{" (news)" if kind == "news_event" else ""} | `{ctx}` | `{rp}:{i}` | {own[rp] or "outside"} |\n')
    out('\n')

# 2. Outbound: SEA content sending to powers outside SEA.
out('## 2. Requests from Southeast Asia to the outside world\n\n| Receiver | Event | Sender | File:line | From region |\n|---|---|---|---|---|\n')
for rp, i, ctx, t, kind, ev in sorted(calls, key=lambda c: (c[3], c[0], c[1])):
    if own[rp] and t not in SEA and kind == 'country_event':
        out(f'| {t} | `{ev}` | `{ctx}` | `{rp}:{i}` | {own[rp]} |\n')

# 3. Cross-region inside SEA.
out('\n## 3. Requests between Southeast Asian regions\n\n| From | To | Receiver | Event | Sender | File:line |\n|---|---|---|---|---|---|\n')
for rp, i, ctx, t, kind, ev in sorted(calls, key=lambda c: (own[c[0]] or '', c[3])):
    if own[rp] and t in SEA and REGION[t] != own[rp]:
        out(f'| {own[rp]} | {REGION[t]} | {t} | `{ev}` | `{ctx}` | `{rp}:{i}` |\n')

# 4. Global flags crossing the region boundary.
out('\n## 4. Global flags crossing a region boundary\n\nSet in one region (or outside), read in another.\n\n| Flag | Set in | Read in |\n|---|---|---|\n')
for f in sorted(set(sets) | set(gets)):
    sr = {own[p] or 'outside' for p in sets.get(f, ())}
    gr = {own[p] or 'outside' for p in gets.get(f, ())}
    if not (sr | gr) & set(REGIONS) or not sr or not gr or sr == gr:
        continue
    show = lambda ps: '<br>'.join(f'`{p}`' for p in sorted(ps)[:4]) + (f' +{len(ps) - 4}' if len(ps) > 4 else '')
    out(f'| `{f}` | {show(sets[f])} | {show(gets[f])} |\n')
orph = sorted(f for f in gets if f not in sets and any(own[p] for p in gets[f]))
out(f'\n### Flags SEA content reads that nothing sets ({len(orph)})\n\n' + ', '.join(f'`{f}`' for f in orph) + '\n')
dead = sorted(f for f in sets if f not in gets and any(own[p] for p in sets[f]))
out(f'\n### Flags SEA content sets that nothing reads ({len(dead)})\n\n' + ', '.join(f'`{f}`' for f in dead) + '\n')

# 5. Focus reads across families.
out('\n## 5. SEA focuses read by another region or outside\n\n| Focus | Defined in | Read in |\n|---|---|---|\n')
by = collections.defaultdict(list)
for rp, i, f in freads:
    if f in fdef and own.get(fdef[f]) and own[rp] != own[fdef[f]]:
        by[f].append(f'`{rp}:{i}`')
for f in sorted(by):
    out(f'| `{f}` | `{fdef[f]}` | {"<br>".join(by[f][:4])}{" +" + str(len(by[f]) - 4) if len(by[f]) > 4 else ""} |\n')

# 6. Counts.
out('\n## 6. Counts\n\n| Region | Inbound from outside | Outbound to outside | Distinct outside senders |\n|---|---|---|---|\n')
for r in REGIONS:
    inb = [c for c in calls if REGION.get(c[3]) == r and own[c[0]] != r]
    ob = [c for c in calls if own[c[0]] == r and c[3] not in SEA and c[4] == 'country_event']
    out(f'| {r} | {len(inb)} | {len(ob)} | {len({c[0] for c in inb})} |\n')
