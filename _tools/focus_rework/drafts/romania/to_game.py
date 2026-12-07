"""Write the Romania draft (1949 to Stalin's death) into game files. Usage (from drafts/): python romania/to_game.py <mod folder>
- New tree ROM_Stalin_Era (default for ROM at weight 20, above 1950s_ROM and the Gheorghiu-Dej tree at 10).
- A draft focus that replaces focuses of 1950s_ROM or ROM_50s_Gheorghe_Georghiu_Dejs copies their completion rewards; the ids
  stay in those trees. When Stalin dies (or on 6 Mar 1953) rom_stalin_era.20 loads 1950s_ROM and completes the 1950s_ROM focuses
  this tree already played, so nothing is played twice.
- The two objective plans (the State Plan, the People's Army) are written with game triggers below.
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gamegen as gg, kit

MOD = sys.argv[1]
ns = gg.load('romania')
N = [x for x in ns['N'] if x['k'] in ('focus', 'obj')]
def blocks(t, key, top='\t'):
    out = []
    for m in re.finditer(r'(?m)^\s*' + key + r'\s*=\s*\{', t):
        d, j = 0, m.end() - 1
        while True:
            if t[j] == '{': d += 1
            elif t[j] == '}':
                d -= 1
                if d == 0: break
            j += 1
        out.append(t[m.start():j + 1])
    return out
OLD, TREE = {}, {}
for f in ('1950s_ROM.txt', 'ROM_50s_Gheorghe_Georghiu_Dej.txt'):
    t = open(os.path.join(MOD, 'common/national_focus', f), encoding='utf-8-sig', errors='ignore').read()
    for b in blocks(t, 'focus'):
        m = re.search(r'\bid\s*=\s*(\w+)', b)
        if m: OLD[m.group(1)] = b; TREE[m.group(1)] = f
LOC = {}
for f in os.listdir(os.path.join(MOD, 'localisation/english')):
    if f.endswith('.yml'):
        for l in open(os.path.join(MOD, 'localisation/english', f), encoding='utf-8-sig', errors='ignore'):
            m = re.match(r'\s+([\w.\-]+):\d*\s*"(.*)"', l)
            if m: LOC[m.group(1)] = m.group(2)
norm = lambda s: re.sub(r'[^a-z]', '', s.lower())
NAME2ID = {}
for i in OLD:
    NAME2ID.setdefault(norm(LOC.get(i, '')), i)
    NAME2ID.setdefault(norm(re.sub(r'^ROM_', '', i).replace('_', ' ')), i)
MAP = {}
for x in N:
    if x['k'] != 'focus': continue
    ids = []
    for w in x['w']:
        for part in re.split(r';\s*', w):
            i = NAME2ID.get(norm(part))
            if i and i not in ids: ids.append(i)
    MAP[x['id']] = ids
def inner(b): return b[b.index('{') + 1:b.rindex('}')]
clean = lambda s: re.sub(r'#[^\n]*', '', s).strip()
OLDREW = {k: [clean(inner(b)) for o in v for b in blocks(OLD[o], 'completion_reward') if clean(inner(b))] for k, v in MAP.items()}
EXTRA = {k: list(v) for k, v in OLDREW.items() if v}
EXTRA['P0'] = ['set_variable = { ROM_rd_home = 50 }', 'custom_effect_tooltip = ROM_rd_balance_tt'] + EXTRA.get('P0', [])
for k, e in {'S1': ['set_country_flag = ROM_rd_officers_purged'], 'S4': ['set_country_flag = ROM_rd_canal_camps'], 'M2': ['set_country_flag = ROM_rd_soviet_advisers'],
             'K3': ['set_country_flag = ROM_rd_collectives_founded'], 'M4': ['add_political_power = 25'],
             'S6a': ['if = { limit = { country_exists = ISR } ISR = { add_opinion_modifier = { target = ROM modifier = medium_increase } } }'],
             'P5b': ['set_country_flag = ROM_rd_pauker_leads']}.items():
    EXTRA.setdefault(k, []).extend(e)
AVAIL = {'P5a': ('The home communists are above 55 in the party balance', 'check_variable = { ROM_rd_home > 55 }'), 'Q1': ('The Korean War has begun', 'has_global_flag = korean_war'), 'Q2': ('The Korean War has begun', 'has_global_flag = korean_war'),
         'T3': ('Moscow has lifted the blockade of Yugoslavia', 'SOV = { has_completed_focus = SOV_lift_the_blockade }')}
F = lambda k: f'has_completed_focus = ROM_rd_{k.lower()}'
COND = {'E0': [], 'R0': [],
    'EH': [('20 civilian factories', 'num_of_civilian_factories > 19')], 'EH1': [('24 civilian factories', 'num_of_civilian_factories > 23')], 'EH2': [('28 civilian factories', 'num_of_civilian_factories > 27')],
    'EO': [('140 oil', 'has_resources_amount = { resource = oil amount > 139 }')], 'EO1': [('170 oil', 'has_resources_amount = { resource = oil amount > 169 }')], 'EO2': [('200 oil', 'has_resources_amount = { resource = oil amount > 199 }')],
    'EE': [('6 fossil-fuel power plants', 'fossil_fuel_powerplant > 5')], 'EE1': [('A hydro power plant', 'renewable_powerplant > 0')], 'EE2': [('10 fossil-fuel power plants', 'fossil_fuel_powerplant > 9')],
    'ET': [('32 factories', 'num_of_factories > 31')], 'ET1': [('The canal labour camps are running', 'has_country_flag = ROM_rd_canal_camps')], 'ET2': [('38 factories', 'num_of_factories > 37')],
    'EA': [('6 agro-industrial complexes', 'agri_industrial_complex > 5')], 'EA1': [('10 agro-industrial complexes', 'agri_industrial_complex > 9')], 'EA2': [('Collectives founded', 'has_country_flag = ROM_rd_collectives_founded')],
    'RA': [('14 divisions', 'has_army_size = { size > 13 }')], 'RA1': [('9,000 infantry weapons', 'has_equipment = { infantry_equipment > 8999 }')], 'RA2': [('80 medium tanks', 'has_equipment = { mbt_equipment > 79 }')],
    'RF': [('120 aircraft deployed', 'has_deployed_air_force_size = { size > 119 }')], 'RF1': [('40 jet fighters', 'has_equipment = { jet_fighter_equipment > 39 }')], 'RF2': [('200 aircraft deployed', 'has_deployed_air_force_size = { size > 199 }')],
    'RN': [('18 ships', 'has_navy_size = { size > 17 }')], 'RN1': [('2 naval dockyards', 'num_of_naval_factories > 1')], 'RN2': [('25 ships', 'has_navy_size = { size > 24 }')],
    'RP': [('The pre-war officer corps purged', 'has_country_flag = ROM_rd_officers_purged')], 'RP1': [('Army experience above 20', 'has_army_experience > 20')],
    'RP2': [('Soviet advisers in the ministries', 'has_country_flag = ROM_rd_soviet_advisers')],
    'RW': [('16 divisions', 'has_army_size = { size > 15 }')], 'RW1': [('The Bărăgan deportations', F('S5'))], 'RW2': [('18 divisions', 'has_army_size = { size > 17 }')]}
for cap, p in (('EZ', 'E'), ('RZ', 'R')):
    kids = [x['id'] for x in N if x['k'] == 'obj' and x['id'][0] == p and len(x['id']) == 3]
    COND[cap] = [('Four objectives of the plan fulfilled', 'count_triggers = { amount = 4 ' + ' '.join(F(k) for k in kids) + ' }')]
REW = {'E0': ['add_political_power = 25'], 'EH': ['add_political_power = 25'], 'EO': ['add_political_power = 25'], 'EE': ['add_political_power = 25'], 'ET': ['add_political_power = 25'],
       'EA': ['add_stability = 0.02'], 'EZ': ['add_stability = 0.05', 'add_political_power = 100'], 'R0': ['army_experience = 10'], 'RA': ['army_experience = 10'],
       'RF': ['air_experience = 10'], 'RN': ['navy_experience = 10'], 'RP': ['add_political_power = 25'], 'RW': ['army_experience = 10'], 'RZ': ['army_experience = 25', 'set_country_flag = ROM_rd_soviet_model_army']}
for x in N:
    if x['k'] == 'obj' and x['id'] not in REW: REW[x['id']] = REW.get(x['id'][:2], ['add_political_power = 10'])
BAL = (r'[Bb]alance toward the (home communists|Muscovites)', lambda m: f'set_temp_variable = {{ rd_d = {10 if m.group(1) == "home communists" else -10} }} ROM_rd_home_change = yes')
EFF, MLOC = kit.meter('ROM_rd_home', 'rd_d', 'The home communists')
class C(gg.Cfg):
    def word_effects(self, x):
        out = [l.replace('SOV', 'ROM') if 'target = SOV' in l else l for l in kit.infer(' '.join(x['fx']), [BAL])]
        return out if not OLDREW.get(x['id']) else [l for l in out if 'ROM_rd_home' in l]
cfg = C(N, 'ROM_rd_', lambda x: 'plan' if x['k'] == 'obj' else 'main', {'main': 0, 'plan': 0}, [], EXTRA, REW, COND,
        lambda x, k: (re.search(r'\n\s*icon\s*=\s*(\S+)', OLD[MAP[x['id']][0]]).group(1) if MAP.get(x['id']) and re.search(r'\n\s*icon\s*=\s*(\S+)', OLD[MAP[x['id']][0]]) else 'GFX_goal_generic_political_pressure'), AVAIL)
DONE_1950S = sorted({o for v in MAP.values() for o in v if TREE[o] == '1950s_ROM.txt'})
LOAD = ('add_namespace = rom_stalin_era\n\ncountry_event = {\n\tid = rom_stalin_era.20\n\thidden = yes\n\ttrigger = { original_tag = ROM has_focus_tree = ROM_Stalin_Era date > 1953.03.06 }\n'
        '\tmean_time_to_happen = { days = 1 }\n\tfire_only_once = yes\n\timmediate = {\n\t\tload_focus_tree = { tree = 1950s_ROM keep_completed = no }\n'
        + ''.join(f'\t\tif = {{ limit = {{ has_completed_focus = ROM_rd_{k.lower()} }} complete_national_focus = {o} }}\n' for k, v in MAP.items() for o in v if TREE[o] == '1950s_ROM.txt')
        + '\t}\n}\n')
if __name__ == '__main__':
    t = cfg.tree_text('ROM_Stalin_Era', 'main', [x['id'] for x in N if x['id'] in ('E0', 'R0')])
    t = t.replace('\tcountry = {\n\t\tfactor = 0\n\t}', '\tcountry = { factor = 0 modifier = { add = 20 tag = ROM } }').replace('\tcountry = { factor = 0 }', '\tcountry = { factor = 0 modifier = { add = 20 tag = ROM } }')
    gg.w('common/national_focus/ROM_Stalin_Era.txt', t)
    gg.w('common/national_focus/ROM_Stalin_Era_Plans.txt', cfg.plans_text('# Romania 1949-1953: the State Plan and the People\'s Army. Generated by romania/to_game.py.'))
    gg.w('common/scripted_effects/ROM_Stalin_Era_Effects.txt', '# Romania 1949-1953. Generated by romania/to_game.py.\n# ROM_rd_home 0-100 (starts 50): the home communists against the Muscovites.\n' + EFF)
    gg.w('events/ROM_Stalin_Era.txt', LOAD)
    loc = ['﻿l_english:', ' # Romania 1949-1953. Generated by romania/to_game.py.'] + cfg.loc_lines() + [MLOC,
           ' ROM_rd_balance_tt:0 "§YThe party balance§!: the home communists [?ROM_rd_home] of 100 against the Muscovites. Above 55 Gheorghiu-Dej can purge Pauker and Luca."']
    gg.w('localisation/english/ROM_Stalin_Era_l_english.yml', '\n'.join(loc) + '\n', bom=True)
    print('mapped', sum(1 for v in MAP.values() if v), 'of', len(MAP), '; 1950s_ROM focuses completed at handover:', len(DONE_1950S))
