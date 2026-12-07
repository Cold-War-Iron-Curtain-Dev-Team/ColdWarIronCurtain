"""Shared kit for the 1966-1985 leader trees: draft nodes, the shared Five-Year Plan objectives, effect wording, page tables.

In a draft's data.py:   from kit import new, fyp, meta, O ; n, N = new() ; fyp(n, [8, 9, 10]) ; ... ; META = meta(...)
Build a draft:          python kitbuild.py <draft>        (sched.py, shape.py, tables.js, build.py)
Game files:             a to_game.py uses KitCfg (gamegen.Cfg with FYP ids and effects read from the card text).

The Five-Year Plans are one shared file (SOV_FYP_Plans.txt): every tree of the period includes the plans it lives through,
so the economy runs on the same objectives whoever rules. A tree's own politics are its clicked focuses.
"""
import re

O = 'objective'

def new():
    N = []
    def n(id, name, x, y, cost=50, pre=(), ex=(), f=None, u=None, tag='lever', alt=0, hist=0, fx=(), was=(), obj=None, kind=None, lk=()):
        N.append(dict(lk=[list(l) for l in lk], id=id, n=name, x=x, y=y, c=cost, pre=list(pre), ex=list(ex), f=f, u=u, t=tag, alt=alt, hist=hist,
                      fx=list(fx), w=list(was), obj=obj, k=kind or ('obj' if obj is not None else 'focus')))
    return n, N

# ---------------- the shared Five-Year Plans ----------------
CIV = lambda k: (f'{k} civilian factories', f'num_of_civilian_factories > {k - 1}')
MIL = lambda k: (f'{k} military factories', f'num_of_military_factories > {k - 1}')
AGR = lambda k: (f'{k} agro-industrial complexes', f'agri_industrial_complex > {k - 1}')
FOS = lambda k: (f'{k} fossil-fuel power plants', f'fossil_fuel_powerplant > {k - 1}')
NUC = lambda k: (f'{k} nuclear power plants', f'nuclear_powerplant > {k - 1}')
REN = lambda k: (f'{k} renewable power plants', f'renewable_powerplant > {k - 1}')
ICBM = lambda k: (f'{k} ICBMs', f'has_equipment = {{ icbm_equipment > {k - 1} }}')
SLBM = lambda k: (f'{k} submarine-launched missiles', f'has_equipment = {{ slbm_equipment > {k - 1} }}')
SUBS = lambda k: (f'{k} submarines', f'has_navy_size = {{ size > {k - 1} type = submarine }}')
NUKES = lambda k: (f'{k} nuclear weapons', f'num_of_nukes > {k - 1}')
BOMB = lambda k: (f'{k} strategic bombers', f'has_equipment = {{ strat_bomber_equipment > {k - 1} }}')
WEL = lambda k: (f'Welfare spending above {k}', f'check_variable = {{ welfare_level_value > {k} }}')
STAB = lambda k: (f'Stability above {k}%', f'has_stability > {k / 100}')

SOTU = lambda var, v: (f'SOV_sotu_ensure = yes add_to_variable = {{ SOV_sotu_{var} = {v} tooltip = SOV_BRZ_sotu_{var}_tt }} '
                       'hidden_effect = { force_update_dynamic_modifier = yes }')
SECTOR_REWARD = {'I': SOTU('production_factory_efficiency_gain_factor', 0.02), 'A': SOTU('food_income_bonus', 0.02),
                 'E': SOTU('industrial_capacity_factory', 0.01), 'D': SOTU('production_speed_arms_factory_factor', 0.03),
                 'L': SOTU('stability_factor', 0.01)}
SECTORS = [('I', 'Industry'), ('A', 'Agriculture'), ('E', 'Energy'), ('D', 'Defence'), ('L', 'Living Standards')]
# plan -> (title, start, end, origin (x, y), {sector: (target, [(kid name, target), (kid name, target)])})
PLANS = {
    8: ('The Eighth Five-Year Plan', '1966.1.1', '1970.12.31', (0, 0), {
        'I': (CIV(180), [('The Togliatti Car Works', CIV(190)), ('Chemicals and Plastics', CIV(200))]),
        'A': (AGR(550), [('Land Reclamation', AGR(575)), ('Fertiliser for the Kolkhozes', AGR(600))]),
        'E': (FOS(140), [('The Krasnoyarsk Dam', REN(35)), ('Novovoronezh', NUC(3))]),
        'D': (MIL(95), [('Strategic Parity', ICBM(300)), ('The Ocean Fleet', SUBS(200))]),
        'L': (WEL(9), [('The Five-Day Week', WEL(10)), ('A Television in Every Flat', STAB(60))])}),
    9: ('The Ninth Five-Year Plan', '1971.1.1', '1975.12.31', (11, 0), {
        'I': (CIV(200), [('The KamAZ Truck Works', CIV(210)), ('Western Licences', CIV(220))]),
        'A': (AGR(600), [('The Non-Black-Earth Programme', AGR(625)), ('Grain Reserves', AGR(650))]),
        'E': (FOS(150), [('Samotlor Oil', FOS(160)), ('The Leningrad Reactors', NUC(5))]),
        'D': (MIL(100), [('The SS-18', ICBM(500)), ('The Delta Submarines', SLBM(100))]),
        'L': (WEL(10), [('Consumer Goods', STAB(65)), ('Polyclinics', WEL(11))])}),
    10: ('The Tenth Five-Year Plan', '1976.1.1', '1980.12.31', (0, 5), {
        'I': (CIV(220), [('Efficiency and Quality', CIV(230)), ('Atommash', CIV(240))]),
        'A': (AGR(650), [('Agro-Industrial Integration', AGR(675)), ('Private Plots Tolerated', AGR(700))]),
        'E': (FOS(160), [('West Siberian Gas', FOS(170)), ('Kursk and Chernobyl', NUC(7))]),
        'D': (MIL(105), [('MIRVs', ICBM(800)), ('The Arsenal', NUKES(5000))]),
        'L': (WEL(11), [('Housing for Families', STAB(70)), ('Pensions Raised', WEL(12))])}),
    11: ('The Eleventh Five-Year Plan', '1981.1.1', '1985.12.31', (11, 5), {
        'I': (CIV(240), [('Robots on the Line', CIV(250)), ('Microelectronics', CIV(260))]),
        'A': (AGR(700), [('The Food Programme', AGR(725)), ('Agro-Industrial Associations', AGR(750))]),
        'E': (FOS(170), [('The Urengoy Pipeline', FOS(180)), ('Fast Reactors', NUC(9))]),
        'D': (MIL(110), [('Parity Kept', ICBM(1000)), ('The Tu-160', BOMB(100))]),
        'L': (WEL(12), [('The Shops Filled', STAB(75)), ('A Shorter Queue', WEL(13))])}),
    12: ('The Twelfth Five-Year Plan', '1986.1.1', '1990.12.31', (0, 0), {
        'I': (CIV(260), [('Acceleration', CIV(270)), ('Machine Building First', CIV(280))]),
        'A': (AGR(750), [('Gosagroprom', AGR(775)), ('Family Leases', AGR(800))]),
        'E': (FOS(180), [('Siberian Gas for Europe', FOS(190)), ('Safer Reactors', NUC(10))]),
        'D': (MIL(110), [('Parity Kept', ICBM(1000)), ('Reasonable Sufficiency', NUKES(8000))]),
        'L': (WEL(13), [('A Flat for Every Family by 2000', STAB(70)), ('The Shops Filled', WEL(14))])}),
}
FYP_COND, FYP_REWARD = {}, {}

def fyp(n, plans):
    """Add the shared plan objectives to a draft (ids FYP<plan>...; game ids SOV_fyp<plan>...)."""
    for p in plans:
        title, start, end, (x0, y0), sec = PLANS[p]
        r = f'FYP{p}'
        n(r, title, x0 + 4.5, y0, 0, tag=O, obj=[[f'From {start[:4]}', 1, 1]], fx=[f'Opens on {start}: always bypassed'], was=['Shared Five-Year Plan'])
        FYP_COND[r] = [(f'The plan opens in {start[:4]}', f'date > {start}')]; FYP_REWARD[r] = ['add_political_power = 25']
        kids = []
        for i, (code, sname) in enumerate(SECTORS):
            (lab, trig), k2 = sec[code]
            sid = f'{r}{code}'
            n(sid, sname, x0 + 0.5 + 2 * i, y0 + 1, 0, [r], tag=O, obj=[[lab, 0, 1]], fx=[lab], was=['Shared Five-Year Plan'])
            FYP_COND[sid] = [(lab, trig)]; FYP_REWARD[sid] = [SECTOR_REWARD[code]]
            for j, (kname, (klab, ktrig)) in enumerate(k2):
                kid = f'{sid}{j + 1}'
                n(kid, kname, x0 + 2 * i + j, y0 + 2, 0, [sid], tag=O, obj=[[klab, 0, 1]], fx=[klab], was=['Shared Five-Year Plan'])
                FYP_COND[kid] = [(klab, ktrig)]; FYP_REWARD[kid] = [SECTOR_REWARD[code]]
                kids.append(kid)
        z = f'{r}Z'
        n(z, title.replace('The ', '') + ' Fulfilled', x0 + 4.5, y0 + 3, 0, kids, tag=O, obj=[['Objectives fulfilled', 0, 10]], fx=['All ten objectives: stability and political power'], was=['Shared Five-Year Plan'])
        FYP_COND[z] = [('All ten objectives of the plan fulfilled', ' '.join(f'has_completed_focus = SOV_{k.lower()}' for k in kids))]
        FYP_REWARD[z] = ['add_stability = 0.03', 'add_political_power = 100']

def plan_branches(plans):
    return [[PLANS[p][0].replace('The ', ''), PLANS[p][3][0], PLANS[p][3][0] + 9, 1] for p in plans]

# ---------------- effects read from the card text ----------------
WORDS = [  # (lower-case phrase in fx, effect)
    ('stability up', 'add_stability = 0.03'), ('stability down', 'add_stability = -0.03'),
    ('war support up', 'add_war_support = 0.03'), ('war support down', 'add_war_support = -0.03'),
    ('party content', 'add_political_power = 50'), ('party irritated', 'add_political_power = -30'),
    ('people content', SOTU('stability_factor', 0.01)), ('people calmed', SOTU('stability_factor', 0.01)),
    ('people irritated', SOTU('stability_factor', -0.01)),
    ('army content', 'army_experience = 15'), ('army calmed', 'army_experience = 15'),
    ('research up', SOTU('research_speed_factor', 0.01)), ('planning speed up', SOTU('planning_speed', 0.05)),
    ('productivity up', SOTU('production_factory_efficiency_gain_factor', 0.02)),
    ('production efficiency up', SOTU('production_factory_efficiency_gain_factor', 0.02)),
    ('military production up', SOTU('production_speed_arms_factory_factor', 0.03)),
    ('consumer goods up', SOTU('consumer_goods_factor', -0.01)), ('food up', SOTU('food_income_bonus', 0.02)),
    ('trade up', SOTU('trade_opinion_factor', 0.05)), ('manpower up', SOTU('monthly_population', 0.02)),
    ('kgb efficiency up', SOTU('decryption_factor', 0.05)), ('political power up', SOTU('political_power_factor', 0.05)),
    ('computerization up', 'add_to_variable = { computerization = 0.05 tooltip = Computerization_tt }'),
    ('army experience', 'army_experience = 25'), ('navy experience', 'navy_experience = 25'), ('air experience', 'air_experience = 25'),
]
OPIN = re.compile(r'\b([A-Z]{3}) opinion (up|down)')

def infer(text, meters=()):
    """Effect lines for one card: the shared phrases, 'TAG opinion up/down', and the tree's meters [(regex, fn(match) -> line)]."""
    low, out = text.lower(), []
    for w_, e in WORDS:
        if w_ in low and e not in out: out.append(e)
    for tag, d in OPIN.findall(text):
        out.append(f'if = {{ limit = {{ country_exists = {tag} }} {tag} = {{ add_opinion_modifier = {{ target = SOV modifier = {"small_increase" if d == "up" else "small_decrease"} }} }} }}')
    REP = ['ukrainian', 'uzbekistani', 'georgian', 'kazakhstani', 'estonian', 'latvian', 'lithuanian', 'armenian', 'azerbaijani']
    for d in re.findall(r'[Rr]epublic opinions (up|down)', text):
        out += [f'add_to_variable = {{ {r}_opinion = {3 if d == "up" else -3} }}' for r in REP]
    for d in re.findall(r'Baltic opinions (up|down)', text):
        out += [f'add_to_variable = {{ {r}_opinion = {3 if d == "up" else -3} }}' for r in ('estonian', 'latvian', 'lithuanian')]
    for r, d in re.findall(r'\b([a-z]+_opinion) (up|down)', text):
        out.append(f'add_to_variable = {{ {r} = {5 if d == "up" else -5} }}')
    for rx, fn in meters:
        for m in re.finditer(rx, text):
            out.append(fn(m))
    return out

# ---------------- page metadata ----------------
def meta(out, title, hero_h, hero_p, sub, nav, first, end_label, branches, plans, cols, rows=8, panel=None, foreign=(), note=None,
         links_p='', moved_h='Left for later', moved_p='', zones=None):
    m = dict(out=out, title=title, hero_h=hero_h, hero_p=hero_p, window='Soviet Union · National Focus', sub=sub,
             nav=[['Plans', 0]] + nav, histx=22, first=first, end_label=end_label, path_btn='Show default path', path_label='default path step',
             timeline_h='Timeline check: the default path against the dates', links_p=links_p, moved_h=moved_h, moved_p=moved_p,
             note=note or 'Leaders plan (Newtrees.drawio) and the existing Soviet trees, 7 Dec 2026. The Five-Year Plans are shared by every tree of the period. Objective targets are proposals; progress numbers are samples. Nothing was tested in game.',
             zones=zones or [['Shared Five-Year Plans: completed by playing, never clicked', 0, 20], ['Clicked tree', 22, cols - 1]],
             branches=plan_branches(plans) + branches, cols=cols, split=0, foreign=list(foreign), inlay=[9.2, 21], rows=rows)
    m['panel'] = dict(x=0, y=rows - 0.6, w=21, html=panel) if panel else None
    if not panel: m.pop('panel')
    return m

def tables_js(EV=(), MV=(), DF=(), INB=(), FLG=()):
    import json
    return ''.join(f'const {k}={json.dumps(list(v), ensure_ascii=False)};\n' for k, v in (('EV', EV), ('MV', MV), ('DF', DF), ('INB', INB), ('FLG', FLG)))

# ---------------- game files ----------------
def kit_cfg(gamegen, N, prefix, extra, cond_extra=None, avail=None, meters=(), icon=None, obj_reward_extra=None, tree_of=None, xoff=None):
    """A gamegen.Cfg whose FYP nodes use the shared ids and whose rewards come from infer() plus extra."""
    cond = dict(FYP_COND); cond.update(cond_extra or {})
    rew = dict(FYP_REWARD); rew.update(obj_reward_extra or {})
    class KitCfg(gamegen.Cfg):
        def word_effects(self, x):
            return infer(' '.join(x['fx']), meters)
    c = KitCfg(N, prefix, tree_of or (lambda x: 'plan' if x['id'].startswith('FYP') else 'main'), xoff or {'main': 0, 'plan': 0}, [], extra, rew, cond,
               icon or default_icon, avail)
    for x in N:
        if x['id'].startswith('FYP'): c.gid[x['id']] = 'SOV_' + x['id'].lower()
    return c

ICONS = [('congress', 'GFX_Focus_Congress_of_Soviets'), ('plenum', 'GFX_Focus_Congress_of_Soviets'), ('constitution', 'GFX_Focus_Congress_of_Soviets'),
         ('kgb', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'), ('purge', 'GFX_Beria_Execution_Goal'), ('stalin', 'GFX_Destalinization'),
         ('china', 'GFX_Renounce_Chinese_border_claims'), ('beijing', 'GFX_Renounce_Chinese_border_claims'), ('mao', 'GFX_Renounce_Chinese_border_claims'),
         ('germany', 'GFX_Dream_of_United_Germany'), ('berlin', 'GFX_Dream_of_United_Germany'), ('bonn', 'GFX_Dream_of_United_Germany'),
         ('helsinki', 'GFX_Launch_International_detente'), ('salt', 'GFX_Launch_International_detente'), ('détente', 'GFX_Launch_International_detente'),
         ('detente', 'GFX_Launch_International_detente'), ('summit', 'GFX_Launch_International_detente'), ('america', 'GFX_Launch_International_detente'),
         ('warsaw', 'GFX_COMECON'), ('comecon', 'GFX_COMECON'), ('bloc', 'GFX_COMECON'), ('prague', 'GFX_COMECON'), ('poland', 'GFX_COMECON'),
         ('army', 'GFX_SOV_Round_Up_The_Armed_Forces'), ('marshal', 'GFX_Appoint_Zhukov_to_the_Defense_Ministry'), ('defence', 'GFX_Appoint_Zhukov_to_the_Defense_Ministry'),
         ('vietnam', 'GFX_Indochina_Peace'), ('korea', 'GFX_Indochina_Peace'), ('ukrain', 'GFX_Restart_the_Korenizatsiya'), ('republic', 'GFX_Restart_the_Korenizatsiya'),
         ('nation', 'GFX_Restart_the_Korenizatsiya'), ('language', 'GFX_Restart_the_Korenizatsiya'), ('farm', 'GFX_Invest_in_Agriculture'),
         ('grain', 'GFX_Invest_in_Agriculture'), ('kolkhoz', 'GFX_Invest_in_Agriculture'), ('housing', 'GFX_GDR_Plattenbau_Housing'),
         ('consumer', 'GFX_Develop_consumer_hubs'), ('shop', 'GFX_Develop_consumer_hubs'), ('presidium', 'GFX_Empower_the_Presidium'),
         ('politburo', 'GFX_Empower_the_Presidium'), ('party', 'GFX_Empower_the_Presidium')]
def default_icon(x, key):
    if key == 'plan':
        s = x['id'][3:].lstrip('0123456789')[:1]
        return {'I': 'GFX_Develop_consumer_hubs', 'A': 'GFX_Invest_in_Agriculture', 'E': 'GFX_Develop_consumer_hubs', 'D': 'GFX_SOV_Round_Up_The_Armed_Forces',
                'L': 'GFX_GDR_Plattenbau_Housing'}.get(s, 'GFX_Focus_Congress_of_Soviets')
    for k, g in ICONS:
        if k in x['n'].lower(): return g
    return 'GFX_Empower_the_Presidium'

def leader(name, pic, ideology='marxism_leninism', desc=None):
    return f'create_country_leader = {{ name = "{name}" {f"desc = {desc} " if desc else ""}picture = "{pic}" ideology = {ideology} }}'

# ---------------- the AI's default path (from beria/from_drawio/autoorder.py) ----------------
def auto_order(N, start, end, skip=()):
    """Greedy default path: non-alt focuses, the first non-alt of each exclusive group, dated focuses taken before they slip."""
    import datetime as dt
    D = lambda x: dt.date(*map(int, x.split('.')))
    F = [x for x in N if x['k'] == 'focus' and not x['alt'] and x['id'] not in skip]
    by = {x['id']: x for x in F}
    t, E = D(start), D(end)
    done, excl, order = {x['id'] for x in N if x['k'] == 'event'}, set(), []
    ok = lambda x: all(any(q in done for q in p.split('|')) for p in x['pre'])
    while True:
        av = [x for x in F if x['id'] not in done and x['id'] not in excl and ok(x)]
        if not av: break
        dated = sorted([x for x in av if x['f']], key=lambda x: D(x['f']))
        due = [x for x in dated if D(x['f']) <= t]
        pend = sorted([x for x in F if x['f'] and x['id'] not in done and x['id'] not in excl], key=lambda x: D(x['f']))
        def ancestors(k):
            out, st = set(), [k]
            while st:
                for g in by[st.pop()]['pre']:
                    alts = [q for q in g.split('|') if q in by and q not in excl]
                    if not alts or any(q in done for q in alts): continue
                    if alts[0] not in out: out.add(alts[0]); st.append(alts[0])
            return {a for a in out if a not in done}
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
        if e > E: break
        t = e; done.add(c['id']); order.append(c['id']); excl.update(c['ex'])
    return order

# ---------------- game writing helpers ----------------
def meter(var, temp, label, lo=0, hi=100):
    """A 0-100 style meter: the scripted effect <var>_change (reads temp) and its tooltip loc."""
    eff = (f'{var}_change = {{\n\tcustom_effect_tooltip = {var}_change_tt\n\tadd_to_variable = {{ {var} = {temp} }}\n'
           f'\tclamp_variable = {{ var = {var} min = {lo} max = {hi} }}\n}}\n')
    return eff, f' {var}_change_tt:0 "§Y{label}§! changes by [?{temp}] (now [?{var}])"'

def meter_rx(word, temp, var):
    return (re.escape(word) + r' ([+-]\d+)', lambda m: f'set_temp_variable = {{ {temp} = {int(m.group(1))} }} {var}_change = yes')

def write_shared_plans(gg):
    n, N = new(); fyp(n, sorted(PLANS))
    c = kit_cfg(gg, N, 'SOV_fyp_', {})
    gg.w('common/national_focus/SOV_FYP_Plans.txt', c.plans_text('# The shared Five-Year Plans, 1966-1985 (8th to 11th). Generated by _tools/focus_rework/drafts/kit.py.'))
    gg.w('localisation/english/SOV_FYP_Plans_l_english.yml', '\n'.join(['﻿l_english:', ' # Shared Five-Year Plans. Generated by kit.py.'] + c.loc_lines()) + '\n', bom=True)

def plan_roots(N):
    return [x['id'] for x in N if re.fullmatch(r'FYP\d+', x['id'])]

def tree_loc(cfg):
    return [l for l in cfg.loc_lines() if not l.startswith(' SOV_fyp')]

def with_shared_plans(ns, plans):
    """A draft's clicked focuses plus the shared Five-Year Plans in place of the draft's own objective plans."""
    n, P = new(); fyp(n, plans)
    return [x for x in ns['N'] if x['k'] == 'focus'] + P

def death_event(ns_id, i, flag, date, effect):
    """A hidden polling event that fires on a real death date for a route flag."""
    return (f'country_event = {{\n\tid = {ns_id}.{i}\n\thidden = yes\n\ttrigger = {{ original_tag = SOV has_country_flag = {flag} date > {date} }}\n'
            f'\tmean_time_to_happen = {{ days = 1 }}\n\tfire_only_once = yes\n\timmediate = {{ {effect} }}\n}}\n')
