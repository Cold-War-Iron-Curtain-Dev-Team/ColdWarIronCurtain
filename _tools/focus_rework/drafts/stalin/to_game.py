"""Write the Stalin draft into game files: the new SOV_Stalin tree (1949-1953) and the Arsenal of Socialism objectives.

Usage (from drafts/): python stalin/to_game.py <mod folder>
- A draft focus that replaces an existing focus keeps that focus's id, localisation, completion reward and bypass, so events,
  AI plans and decisions that name it keep working. New focuses get SOV_st_ ids and rewards read from the card text.
- Kept unchanged and re-parented: the post-1953 focuses of the Stalin-lives path (Warsaw Pact, Austria, Belgrade, the 20th
  Congress...) and the event-driven Turkey chain. Kept as shared branches: the Five-Year Plan, the Stalin Notes branch
  (it replaces the draft's three Note focuses), the Troika and Stalin-lives branches.
- The draft's Arsenal of Socialism replaces STALIN_The_Soviet_Armed_Forces (SOV_50s_Military.txt stays on disk).
"""
import os, re, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gamegen as gg, kit

MOD = sys.argv[1]
ns = gg.load('stalin')
N = ns['N']
by = {x['id']: x for x in N}
OLDF = os.path.join(MOD, 'common/national_focus/SOV_Stalin_tree.txt')
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'SOV_Stalin_tree_before.txt'), encoding='utf-8').read()  # the tree as it was

def blocks(t, key, top='\t'):
    out = []
    for m in re.finditer(r'(?m)^' + top + key + r'\s*=\s*\{', t):
        d, j = 0, m.end() - 1
        while True:
            if t[j] == '{': d += 1
            elif t[j] == '}':
                d -= 1
                if d == 0: break
            j += 1
        out.append(t[m.start():j + 1])
    return out
def inner(b):
    return b[b.index('{') + 1:b.rindex('}')]
OLD = {re.search(r'id\s*=\s*(\w+)', b).group(1): b for b in blocks(SRC, 'focus')}
LOC = {}
LOCDIRS = [os.path.join(MOD, 'localisation/english')] + [p for p in [os.environ.get('FULL_LOC', '')] if p]  # FULL_LOC: a full checkout's localisation/english
for f in [os.path.join(d, f) for d in LOCDIRS for f in os.listdir(d) if f.endswith('.yml')]:
    for l in open(f, encoding='utf-8-sig', errors='ignore'):
        m = re.match(r'\s+([\w.\-]+):\d*\s*"(.*)"', l)
        if m: LOC[m.group(1)] = m.group(2)
NAME2ID = {LOC.get(i, '').lower().strip(): i for i in OLD}

DROP = {'G4a', 'G4b', 'G8'}   # the Stalin Notes branch (kept, shared) already plays the Note and a neutral Germany
MANUAL = {'C3a': ['SOV_Stalin_Elevate_Malenkov'], 'C3b': ['SOV_Stalin_Lean_on_Beria'], 'T1': ['SOV_Turkish_NATO_Application'],
          'C11': [], 'I2': [], 'W3': [],
          'V1': ['SOV_Recognize_NV_Sovereignty', 'SOV_Arrange_Meeting_With_Ho', 'SOV_NV_Material_Aid', 'SOV_NV_Sending_Advisors', 'SOV_PAVN_Collaboration'],
          'A1a': ['SOV_Stalin_Soviet_Loan_to_China', 'SOV_Stalin_The_Sino_Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance'],
          'A2': ['SOV_Integrate_Asia_into_the_Eastern_Bloc'], 'F0': ['SOV_Stalin_The_Percentage_Agreement', 'SOV_Stalin_Recognize_the_Peoples_Republic_of_China'],
          'G2': ['SOV_Stalin_Interfere_in_the_1949_West_German_Election', 'SOV_Stalin_Infiltrate_the_KPD_and_West_German_Government'],
          'G3': ['SOV_Stalin_Reinforce_Communist_Ideals_In_East_Germany', 'SOV_Stalin_Provide_Material_Assistance_to_the_Volkspolizei'],
          'R1b': ['SOV_Stalin_Soviet_Intervention_in_the_Greek_Civil_War', 'SOV_Stalin_Assist_in_Greek_Reconstruction', 'SOV_Stalin_Establish_Military_Bases_in_Greece'],
          'Fi': ['SOV_reject_finland_status', 'SOV_meddle_with_the_1950_elections', 'SOV_demand_subordination_of_finland'],
          'W1a': ['SOV_support_for_communist_parties_in_europe', 'SOV_order_french_communist_party_to_stay_low'],
          'S4a': ['SOV_Stalin_Deport_Black_Sea_Greeks', 'SOV_Stalin_Deportation_of_Jehovahs_Witnesses'],
          'S1': ['SOV_Stalin_The_Khabarovsk_War_Crimes_Trials'], 'SF': ['SOV_Stalin_Push_For_Bosphorus_Border_Changes']}
def mapped(x):
    if x['id'] in MANUAL: return MANUAL[x['id']]
    out = []
    for w in x['w']:
        for part in re.split(r';\s*', re.sub(r'\s*\(.*?\)', '', w)):
            i = NAME2ID.get(part.lower().strip())
            if i and i not in out: out.append(i)
    return out
USED = set()
MAP = {}
for x in N:
    if x['k'] == 'focus' and x['id'] not in DROP:
        ids = [i for i in mapped(x) if i not in USED]
        USED.update(ids); MAP[x['id']] = ids
GID = {}
for x in N:
    if x['k'] == 'focus' and x['id'] not in DROP:
        GID[x['id']] = MAP[x['id']][0] if MAP[x['id']] else 'SOV_st_' + x['id'].lower()
    elif x['k'] == 'obj' and x['id'].startswith('M'):
        GID[x['id']] = 'SOV_st_' + x['id'].lower()
XM, XA = -14, -16   # draft x -> game x: 2x + offset (clicked tree from x 24; Arsenal from x 0)
gx = lambda x: int(round(x['x'] * 2 + (XA if x['k'] == 'obj' else XM)))

PRE = {'G6': [['G3']]}  # its parent (Let the Note Lie) is played by the Notes branch
EXTRA = {
    'P0': ['add_political_power = 50'], 'C2': ['add_political_power = 25'],
    'C8': ['SOV_succession_elevate_malenkov = yes'], 'C9': ['add_political_power = 25', 'add_stability = 0.02'],
    'C10': ['add_political_power = 25'], 'C12': ['add_stability = 0.02'], 'C7c': ['set_country_flag = SOV_st_successor_named'],
    'I7': ['add_stability = 0.05'], 'I6': ['add_political_power = 50'], 'I8': ['add_stability = 0.02'],
    'I5a': ['add_stability = 0.03'], 'I5b': [kit.SOTU('research_speed_factor', 0.02)],
    'S1': ['add_political_power = 25'], 'S2': ['add_to_variable = { ukrainian_opinion = -5 }', 'add_stability = 0.02'], 'S3': ['add_stability = 0.02'],
    'S5': ['add_political_power = 50'], 'S4a': [kit.SOTU('production_speed_industrial_complex_factor', 0.05), 'add_stability = -0.02'],
    'S4b': ['add_stability = 0.04'], 'S6': ['add_political_power = 50'],
    'C4b': ['add_political_power = 50'], 'C7c': ['set_country_flag = SOV_st_successor_named', 'add_stability = 0.03'],
    'G5a': ['add_political_power = 50', 'if = { limit = { country_exists = DDR } DDR = { add_stability = -0.05 } }'],
    'G5b': ['if = { limit = { country_exists = DDR } DDR = { add_stability = 0.05 } }'],
    'G9': ['if = { limit = { country_exists = DDR } DDR = { add_stability = -0.03 } }'], 'G7': ['set_country_flag = SOV_st_kvp_founded'],
    'G6': ['if = { limit = { country_exists = DDR } DDR = { add_stability = 0.05 } }', gg.OP('WGR', 'small_decrease')],
    'A1b': [gg.OP('PRC', 'medium_increase')], 'A2': [gg.OP('PRC', 'small_increase')],
    'K1a': ['set_country_flag = SOV_st_kim_held_back'], 'K1b': ['set_country_flag = SOV_st_kim_green_light'],
    'K3b': ['set_country_flag = SOV_st_korea_intervention', 'army_experience = 25'], 'K3c': [gg.OP('PRC', 'small_decrease')],
    'K4a': ['set_country_flag = SOV_st_prolong_korea'], 'K4b': ['set_country_flag = SOV_st_korea_armistice'], 'K5': [gg.OP('KPA', 'medium_increase')],
    'J1': [gg.OP('JAP', 'small_decrease')], 'B1': ['add_political_power = 25'], 'B3': [gg.OP('CZE', 'small_decrease'), 'add_stability = 0.02'],
    'B4a': ['add_political_power = 50'], 'B5': ['add_stability = 0.02'], 'Y2b': ['set_country_flag = SOV_st_plot_against_tito'],
    'Y2c': [gg.OP('YUG', 'medium_increase')], 'IR': ['add_political_power = 25'], 'IRa': [gg.OP('PER', 'medium_increase')],
    'IRb': [gg.OP('PER', 'small_decrease'), 'set_country_flag = SOV_st_backs_tudeh'], 'IRc': ['PER = { add_opinion_modifier = { target = SOV modifier = medium_increase } }'],
    'SF': ['add_political_power = 25'], 'W2': [gg.OP('FRA', 'medium_increase')], 'W3': ['add_political_power = 50'],
    'U1a': ['set_country_flag = SOV_st_returned_to_un'], 'U1b': ['set_country_flag = SOV_st_left_un'], 'F0': ['add_political_power = 25'],
    'V1': [gg.OP('VIN', 'medium_increase')],
}
AVAIL = {
    'A1c': ('The Nationalists won the Chinese Civil War', 'has_global_flag = ROC_Victory'),
    'K3a': ('The Korean War has begun', 'has_global_flag = korean_war'), 'K3b': ('The Korean War has begun', 'has_global_flag = korean_war'),
    'K3c': ('The Korean War has begun', 'has_global_flag = korean_war'), 'K5': ('North Korea won the war', 'has_global_flag = korean_war_north_victory'),
    'IR': ('Iran\'s oil nationalisation movement has begun', 'has_global_flag = PER_oil_nationalisation_movement'),
    'IRc': ('The Tudeh party took power in Iran', 'has_global_flag = PER_tudeh_takeover'),
    'W2': ('France is on its Soviet path', 'FRA = { has_focus_tree = FRA_SOV_50s }'),
}
def reward(x):
    i = x['id']; olds = MAP.get(i, [])
    out = []
    for o in olds:
        for b in blocks(OLD[o], 'completion_reward', '\t\t'):
            s = inner(b).strip()
            if s: out.append(s)
    if not olds:
        out += kit.infer(' '.join(x['fx']))
    out += EXTRA.get(i, [])
    return out or ['add_political_power = 25']

def focus_block(x):
    i = x['id']; G = GID[i]
    L = ['\tfocus = {', f'\t\tid = {G}']
    old = OLD.get(G)
    icon = re.search(r'\n\t\ticon\s*=\s*(\S+)', old).group(1) if old and re.search(r'\n\t\ticon\s*=\s*(\S+)', old) else kit.default_icon(x, 'main')
    L += [f'\t\ticon = {icon}', '\t\ttext_icon = Soviet_focus_style', '\t\tsearch_filters = { IC_FILTER }', '\t\tcancel_if_invalid = no',
          f'\t\tcost = {round((x["c"] or 35) / 5)}', f'\t\tx = {gx(x)}', f'\t\ty = {int(x["y"])}']
    for g in (['|'.join(a) for a in PRE[i]] if i in PRE else x['pre']):
        ps = [GID[p] for p in g.split('|') if p in GID]
        if ps: L.append('\t\tprerequisite = { ' + ' '.join(f'focus = {p}' for p in ps) + ' }')
    if x['ex']:
        ex = [GID[e] for e in x['ex'] if e in GID]
        if ex: L.append('\t\tmutually_exclusive = { ' + ' '.join(f'focus = {e}' for e in ex) + ' }')
    av = ([f'date > {x["f"]}'] if x['f'] else []) + ([f'custom_trigger_tooltip = {{ tooltip = {G}_av_tt {AVAIL[i][1]} }}'] if i in AVAIL else [])
    if av: L.append('\t\tavailable = { ' + ' '.join(av) + ' }')
    for o in MAP.get(i, [])[:1]:
        for b in blocks(OLD[o], 'bypass', '\t\t')[:1]:
            L.append('\t\t' + b.strip())
    L += ['\t\tcompletion_reward = {'] + ['\t\t\t' + r for r in reward(x)] + ['\t\t}']
    L.append('\t\tai_will_do = { factor = %s }' % ('1' if x['alt'] else '10'))
    return '\n'.join(L + ['\t}'])

# post-1953 focuses of the Stalin-lives path and the event-driven Turkey chain: kept, re-parented, placed absolutely
KEEP = {'SOV_krushchev_visit_china': (['A2'], 0, 3), 'SOV_india_burma_afghanistan_visit': (['A2'], 2, 3),
        'SOV_establish_the_warsaw_pact': (['@SOV_india_burma_afghanistan_visit'], 2, 4),
        'SOV_Stalin_Propose_a_neutral_unified_Austria': (['G9'], 0, 4), 'SOV_Stalin_Delay_Austrian_Independence': (['G9'], 2, 4),
        'SOV_belgrade_declaration': (['Y2a|Y2b|Y2c'], 0, 3),
        'SOV_Turkey_Fold': (['T1'], -1, 2), 'SOV_Turkey_Defiance': (['T1'], 1, 2), 'SOV_Demand_Turkish_Subordination': (['@SOV_Turkey_Fold'], -1, 3),
        'SOV_Soviet_Turkish_Friendship_Treaty': (['@SOV_Turkey_Defiance'], 1, 3)}
POS = {}
def kept_block(fid):
    pre, dx, y = KEEP[fid]
    b = OLD[fid]
    b = re.sub(r'\n\t\tprerequisite\s*=\s*\{[^{}]*\}', '', b)
    b = re.sub(r'\n\t\trelative_position_id\s*=\s*\w+', '', b)
    b = re.sub(r'\n\t\tx\s*=\s*-?\d+', '', b); b = re.sub(r'\n\t\ty\s*=\s*-?\d+', '', b)
    groups, base = [], None
    for g in pre:
        ids = []
        for p in g.split('|'):
            if p.startswith('@'): ids.append(p[1:]); base = base or POS[p[1:]]
            else: ids.append(GID[p]); base = base or (gx(by[p]), int(by[p]['y']))
        groups.append('\t\tprerequisite = { ' + ' '.join(f'focus = {q}' for q in ids) + ' }')
    x0 = base[0] + dx; POS[fid] = (x0, y + (base[1] if pre[0].startswith('@') else 0) if False else y)
    POS[fid] = (x0, y)
    head = b.index('\n')
    return b[:head] + '\n' + '\n'.join(groups) + f'\n\t\tx = {x0}\n\t\ty = {y}' + b[head:]

def tree():
    out = [SRC[:SRC.index('#Pol')].replace(' shared_focus = STALIN_The_Soviet_Armed_Forces', ' shared_focus = SOV_st_m0  # the Arsenal of Socialism (SOV_Stalin_Arsenal.txt)')]
    out.insert(0, '# The Stalin tree, 1949-1953: rebuilt from _tools/focus_rework/drafts/stalin by stalin/to_game.py.\n')
    out += [focus_block(x) for x in N if x['k'] == 'focus' and x['id'] not in DROP]
    out += [kept_block(f) for f in KEEP]
    out.append(OLD['SOV_Stalin_20th_Congress_of_the_Communist_Party'])
    return '\n'.join(out) + '\n}\n'

ARS_COND = {'M0': [],
    'MA': [('140 divisions', 'has_army_size = { size > 139 }')], 'MF': [('600 jet fighters', 'has_equipment = { jet_fighter_equipment > 599 }')],
    'MD': [('20 radar stations', 'radar_station > 19')], 'MN': [('180 ships', 'has_navy_size = { size > 179 }')],
    'MB': [('Two satellites with 10 divisions', 'count_triggers = { amount = 2 POL = { has_army_size = { size > 9 } } CZE = { has_army_size = { size > 9 } } HUN = { has_army_size = { size > 9 } } ROM = { has_army_size = { size > 9 } } BUL = { has_army_size = { size > 9 } } }')],
    'MA1': [('2,000 main battle tanks', 'has_equipment = { mbt_equipment > 1999 }')], 'MA2': [('50,000 infantry weapons', 'has_equipment = { infantry_equipment > 49999 }')],
    'MF1': [('1,000 jet fighters', 'has_equipment = { jet_fighter_equipment > 999 }')], 'MF2': [('50 strategic bombers', 'has_equipment = { strat_bomber_equipment > 49 }')],
    'MD1': [('25 radar stations', 'radar_station > 24')], 'MD2': [('Date 1952', 'date > 1952.1.1')],
    'MN1': [('30 surface combatants', 'has_navy_size = { size > 29 type = screen_ship }')], 'MN2': [('80 submarines', 'has_navy_size = { size > 79 type = submarine }')],
    'MB1': [('Poland fields 15 divisions', 'POL = { has_army_size = { size > 14 } }')], 'MB2': [('The Barracked People\'s Police founded', 'has_country_flag = SOV_st_kvp_founded')]}
ARS_REW = {'M0': ['add_political_power = 25'], 'MA': ['army_experience = 15'], 'MF': ['air_experience = 15'], 'MD': ['air_experience = 10'], 'MN': ['navy_experience = 15'],
           'MB': ['add_political_power = 25'], 'MZ': ['set_country_flag = SOV_st_joint_command', 'army_experience = 25']}
def arsenal():
    A = [x for x in N if x['k'] == 'obj' and x['id'].startswith('M')]
    kids = [x['id'] for x in A if len(x['id']) == 3]
    ARS_COND['MZ'] = [('Four Arsenal objectives fulfilled', 'count_triggers = { amount = 4 ' + ' '.join(f'has_completed_focus = {GID[k]}' for k in kids) + ' }')]
    out = ['# The Arsenal of Socialism, 1949-1953 (objectives). Generated by stalin/to_game.py; replaces STALIN_The_Soviet_Armed_Forces in the Stalin tree.']
    for x in A:
        G, conds = GID[x['id']], ARS_COND.get(x['id'], [])
        rew = ARS_REW.get(x['id']) or ARS_REW.get(x['id'][:2]) or ['add_political_power = 10']
        L = ['shared_focus = {', f'\tid = {G}', f'\ticon = {kit.default_icon(dict(x, n=x["n"] + " army"), "main")}', '\ttext_icon = Soviet_focus_style',
             '\tsearch_filters = { IC_FILTER }', '\tcost = 7', f'\tx = {gx(x)}', f'\ty = {int(x["y"])}']
        for g in x['pre']:
            ps = [GID[p] for p in g.split('|') if p in GID]
            if ps and x['id'] != 'MZ': L.append('\tprerequisite = { ' + ' '.join(f'focus = {p}' for p in ps) + ' }')
        if x['id'] == 'MZ': L.append('\tprerequisite = { ' + ' '.join(f'focus = {GID[k]}' for k in kids) + ' }')
        L += ['\tavailable = {'] + [f'\t\tcustom_trigger_tooltip = {{ tooltip = {G}_c{j}_tt {t} }}' for j, (_, t) in enumerate(conds)] + ['\t\thidden_trigger = { always = no }', '\t}']
        L.append('\tbypass = { ' + (' '.join(t for _, t in conds) if conds else 'always = yes') + ' }')
        L += ['\tbypass_effect = { ' + ' '.join(rew) + ' }', '\tcompletion_reward = { effect_tooltip = { ' + ' '.join(rew) + ' } }', '\tai_will_do = { factor = 0 }', '}']
        out.append('\n'.join(L))
    return '\n'.join(out) + '\n', A

if __name__ == '__main__':
    gg.w('common/national_focus/SOV_Stalin_tree.txt', tree())
    text, A = arsenal()
    gg.w('common/national_focus/SOV_Stalin_Arsenal.txt', text)
    q = lambda s: s.replace('"', "'")
    loc = ['﻿l_english:', ' # New focuses of the rebuilt Stalin tree. Generated by stalin/to_game.py.']
    for x in N:
        if x['id'] in GID and GID[x['id']].startswith('SOV_st_'):
            G = GID[x['id']]
            loc += [f' {G}:0 "{q(x["n"])}"', f' {G}_desc:0 "{q(" ".join(x["fx"]))}"']
            if x['k'] == 'obj':
                loc += [f' {G}_c{j}_tt:0 "{q(t)}"' for j, (t, _) in enumerate(ARS_COND.get(x['id'], []))]
        elif x['id'] in GID and GID[x['id']] + '_desc' not in LOC:
            loc.append(f' {GID[x["id"]]}_desc:0 "{q(" ".join(x["fx"]))}"')
        if x['id'] in AVAIL:
            loc.append(f' {GID[x["id"]]}_av_tt:0 "{q(AVAIL[x["id"]][0])}"')
    KEEP_DESC = {'SOV_krushchev_visit_china': 'A state visit to Beijing to renew the alliance.', 'SOV_india_burma_afghanistan_visit': 'A tour of the non-aligned south: India, Burma and Afghanistan.',
                 'SOV_establish_the_warsaw_pact': 'A treaty of friendship and mutual assistance for the bloc, answering West Germany in NATO.',
                 'SOV_Stalin_Propose_a_neutral_unified_Austria': 'Austria united and neutral, the occupation armies withdrawn.', 'SOV_Stalin_Delay_Austrian_Independence': 'Keep the Soviet zone and build a socialist Austria.',
                 'SOV_belgrade_declaration': 'Moscow and Belgrade make peace on equal terms.', 'SOV_Turkey_Fold': 'Ankara gives way on the Straits.', 'SOV_Turkey_Defiance': 'Ankara refuses Moscow and turns to NATO.',
                 'SOV_Demand_Turkish_Subordination': 'Press the advantage: bases on the Straits.', 'SOV_Soviet_Turkish_Friendship_Treaty': 'A new treaty of friendship with Turkey.'}
    loc += [f' {k}_desc:0 "{v}"' for k, v in KEEP_DESC.items() if k + '_desc' not in LOC]
    gg.w('localisation/english/SOV_Stalin_rebuild_l_english.yml', '\n'.join(loc) + '\n', bom=True)
    json.dump({'map': MAP, 'dropped_old': sorted(set(OLD) - USED - set(KEEP) - {'SOV_Stalin_20th_Congress_of_the_Communist_Party'})},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'game_map.json'), 'w'), indent=1)
    print('mapped', sum(1 for v in MAP.values() if v), 'new', sum(1 for v in MAP.values() if not v))
