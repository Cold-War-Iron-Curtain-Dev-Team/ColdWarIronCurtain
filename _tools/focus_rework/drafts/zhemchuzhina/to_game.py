"""Write the Zhemchuzhina draft into game files.

Usage (from drafts/): python zhemchuzhina/to_game.py <mod folder>   e.g. "../../../Cold War Iron Curtain"

Writes:
  common/national_focus/SOV_Zhemchuzhina.txt         the clicked tree (SOV_Zhemchuzhina, loaded by SOV_ZKH.1 option b)
  common/national_focus/SOV_Zhemchuzhina_Plans.txt   the two objective plans (shared focuses)
  common/scripted_effects/SOV_Zhemchuzhina_Effects.txt
  events/SOV_Zhemchuzhina.txt
  localisation/english/SOV_Zhemchuzhina_l_english.yml
Formatting helpers (pretty, w) come from zhukov/to_game.py. Re-running overwrites these files.
"""
import os, re, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('zh', os.path.join(HERE, '..', 'zhukov', 'to_game.py'))
zh = importlib.util.module_from_spec(spec); spec.loader.exec_module(zh)   # its writing is guarded by __main__
pretty, w = zh.pretty, zh.w

ns = {}
exec(compile(open(os.path.join(HERE, 'data.py'), encoding='utf-8').read(), 'data.py', 'exec'), ns)
N = [x for x in ns['N'] if x['k'] in ('focus', 'obj')]
by = {x['id']: x for x in N}
GID = {x['id']: 'SOV_zm_' + x['id'].lower() for x in N}

def tree_of(x):
    if x['k'] == 'obj': return 'plan_econ' if x['x'] < 10.5 else 'plan_arms'
    return 'main'
ROOT = {'plan_econ': 'A0', 'plan_arms': 'B0'}

WORDS = [("Stalin's Name +1", 'SOV_zm_stalin_name_up')]
for f in ('Army', 'People', 'Party'):
    WORDS += [(f'{f} irritated', f'SOV_beria_{f.lower()}_irritate'), (f'{f} calmed', f'SOV_beria_{f.lower()}_calm')]
def word_effects(x):
    txt = ' '.join(x['fx'])
    return [e + ' = yes' for w_, e in WORDS if w_ in txt]

OP = lambda tag, m: f'if = {{ limit = {{ country_exists = {tag} }} {tag} = {{ add_opinion_modifier = {{ target = SOV modifier = {m} }} }} }}'
EXTRA = {
    'G0': ['custom_effect_tooltip = SOV_zm_stalin_name_tt'],
    'G1': ['SOV_beria_army_irritate = yes', 'set_country_flag = SOV_zm_zhukov_retired'],
    'G5': ['SOV_beria_army_calm = yes'],
    'G4a': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_MGBMVD'], 'G4b': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_KGB'],
    'G9': ['set_country_flag = SOV_zm_masherov_heir'],
    'S8': ['set_variable = { SOV_zm_stalin_name = 5 }'], 'S7': ['add_stability = 0.03'], 'S5': [OP('USA', 'small_decrease')],
    'S4': ['add_to_variable = { georgian_opinion = -5 }', 'add_to_variable = { estonian_opinion = -5 }'],
    'C7': ['add_stability = -0.03'], 'C3': ['add_political_power = 25'],
    'E1': ['step_towards_planned = yes'], 'E2': ['country_event = { id = sov_zhemch.1 days = 1 }'], 'E4': ['step_towards_planned = yes'],
    'E6': ['add_to_variable = { computerization = 0.05 tooltip = Computerization_tt }'], 'E7': ['add_political_power = 25'],
    'W0': ['clr_country_flag = Soviet_Detente', 'add_named_threat = { threat = 3 name = SOV_zm_confrontation }'],
    'K1': ['set_country_flag = SOV_zm_letter_to_mao', OP('PRC', 'medium_increase')], 'K2': [OP('YUG', 'medium_decrease')],
    'K3': [OP('PRC', 'small_increase'), OP('ALB', 'medium_increase')], 'K4': [OP('VIN', 'medium_increase')],
    'K5': ['set_country_flag = SOV_zm_joint_front_asia', OP('PRC', 'medium_increase')], 'K6': [OP('PRC', 'small_increase')],
    'I1': ['set_country_flag = SOV_zm_israeli_communists'], 'I2': [OP('ISR', 'medium_increase'), OP('EGY', 'small_decrease')],
    'I3a': ['set_country_flag = SOV_zm_backs_maki'], 'I3b': ['set_country_flag = SOV_zm_backs_rakah'],
    'I4': ['country_event = { id = sov_zhemch.2 days = 1 }'], 'I5': ['add_political_power = 25'],
    'R1': ['set_country_flag = SOV_zm_komintern'], 'R2': ['set_country_flag = SOV_zm_cuba_missiles', OP('CUB', 'medium_increase')],
    'R6': [OP('CUB', 'medium_increase')], 'R7a': ['set_country_flag = SOV_zm_crushed_prague', 'army_experience = 15'],
    'R7b': [OP('CZE', 'small_decrease')], 'R9': [OP('POL', 'small_decrease')],
}
OBJ_REWARD = {'AS': ['add_political_power = 25'], 'AC': ['add_political_power = 25'], 'AE': ['add_political_power = 25'],
              'AK': ['add_political_power = 25'], 'AY': ['add_political_power = 25'],
              'BR': ['army_experience = 10'], 'BN': ['navy_experience = 10'], 'BA': ['add_political_power = 25'],
              'BC': ['add_political_power = 25'], 'BW': ['army_experience = 10'],
              'AZ': ['add_stability = 0.05'], 'BZ': ['army_experience = 50']}
F = lambda k: f'has_completed_focus = {GID[k]}'
COND = {
    'A0': [], 'B0': [],
    'AS': [('180 civilian factories', 'num_of_civilian_factories > 179')],
    'AS1': [('A New Stakhanovite Movement', F('E3'))],
    'AS2': [('90 military factories', 'num_of_military_factories > 89')],
    'AC': [('1,000 infrastructure', 'infrastructure > 999')],
    'AC1': [('1,100 infrastructure', 'infrastructure > 1099')],
    'AC2': [('525 agro-industrial complexes', 'agri_industrial_complex > 524')],
    'AE': [('130 fossil-fuel power plants', 'fossil_fuel_powerplant > 129')],
    'AE1': [('30 renewable power plants', 'renewable_powerplant > 29')],
    'AE2': [('3 nuclear power plants', 'nuclear_powerplant > 2')],
    'AK': [('500 agro-industrial complexes', 'agri_industrial_complex > 499')],
    'AK1': [('Phase Out Commodity Production', F('E4'))],
    'AK2': [('550 agro-industrial complexes', 'agri_industrial_complex > 549')],
    'AY': [('Invest in Cybernetics', F('E6'))],
    'AY1': [('Computerization above 0.1', 'check_variable = { computerization > 0.1 }')],
    'AY2': [('Celebrate Soviet Scientists', F('E7'))],
    'BR': [('60 ICBMs', 'has_equipment = { icbm_equipment > 59 }')],
    'BR1': [('200 ICBMs', 'has_equipment = { icbm_equipment > 199 }')],
    'BR2': [('Cuba prepared for invasion', F('R2'))],
    'BN': [('180 submarines', 'has_navy_size = { size > 179 type = submarine }')],
    'BN1': [('16 submarine-launched missiles', 'has_equipment = { slbm_equipment > 15 }')],
    'BN2': [('90 surface combatants', 'has_navy_size = { size > 89 type = screen_ship }')],
    'BA': [('The Shock Brigade of the World Proletariat', F('R8'))],
    'BA1': [('Arms for Hanoi', F('K4'))],
    'BA2': [('The Six-Day War answered', F('I4'))],
    'BC': [('A Letter to Mao', F('K1'))],
    'BC1': [('2,000 interceptors', 'has_equipment = { rocket_interceptor_equipment > 1999 }')],
    'BC2': [('A Joint Front in Asia', F('K5'))],
    'BW': [('160 divisions', 'has_army_size = { size > 159 }')],
    'BW1': [('180 divisions', 'has_army_size = { size > 179 }')],
    'BW2': [('Prague settled', f'OR = {{ {F("R7a")} {F("R7b")} }}')],
}
for cap, p in (('AZ', 'A'), ('BZ', 'B')):
    kids = [x['id'] for x in N if x['k'] == 'obj' and x['id'][0] == p and len(x['id']) == 3 and x['id'][2].isdigit()]
    assert len(kids) == 10, kids
    COND[cap] = [('All ten objectives of the plan fulfilled', ' '.join(F(k) for k in kids))]

ICON = {'main': 'GFX_Destalinization', 'plan_econ': 'GFX_Communist_Heavy_Industry', 'plan_arms': 'GFX_SOV_Round_Up_The_Armed_Forces'}
ICON_KEYWORDS = [('Stalin', 'GFX_Destalinization'), ('Mausoleum', 'GFX_Destalinization'), ('Cult', 'GFX_Destalinization'),
    ('MVD', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'), ('KGB', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'), ('Security', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'),
    ('Marshal', 'GFX_Appoint_Zhukov_to_the_Defense_Ministry'), ('Zhukov', 'GFX_Appoint_Zhukov_to_the_Defense_Ministry'),
    ('Congress', 'GFX_Focus_Congress_of_Soviets'), ('Cadres', 'GFX_Raise_Komsomol_funding'), ('Komsomol', 'GFX_Raise_Komsomol_funding'),
    ('Old Guard', 'GFX_Empower_the_Presidium'), ('Kaganovich', 'GFX_Empower_the_Presidium'), ('Molotov', 'GFX_Empower_the_Presidium'),
    ('Atheis', 'GFX_Generic_Religion'), ('Planning', 'GFX_Communist_Heavy_Industry'), ('Production', 'GFX_Communist_Heavy_Industry'),
    ('Stakhanov', 'GFX_Communist_Heavy_Industry'), ('Price', 'GFX_Develop_consumer_hubs'), ('Cybernetic', 'GFX_Manufacture_TVs'),
    ('Scien', 'GFX_Manufacture_TVs'), ('Mao', 'GFX_Renounce_Chinese_border_claims'), ('China', 'GFX_Renounce_Chinese_border_claims'),
    ('Asia', 'GFX_Renounce_Chinese_border_claims'), ('Zhenbao', 'GFX_Renounce_Chinese_border_claims'), ('Hanoi', 'GFX_Indochina_Peace'),
    ('Israel', 'GFX_Launch_International_detente'), ('Maki', 'GFX_Launch_International_detente'), ('Rakah', 'GFX_Launch_International_detente'),
    ('Jews', 'GFX_Launch_International_detente'), ('Komintern', 'GFX_COMECON'), ('Bloc', 'GFX_COMECON'), ('Polish', 'GFX_COMECON'),
    ('Prague', 'GFX_COMECON'), ('Dubček', 'GFX_COMECON'), ('Cuba', 'GFX_SOV_Navy'), ('Confrontation', 'GFX_SOV_Army')]
def icon(x, tree):
    for k, g in ICON_KEYWORDS:
        if k.lower() in x['n'].lower(): return g
    return ICON[tree]

def ix(v): return int(round(v * 2))
def same(a, b): return tree_of(a) == tree_of(b) or tree_of(b).startswith('plan')

def focus_block(x, tree, shared=False):
    kw = 'shared_focus' if shared else 'focus'
    L = [f'\t{kw} = {{', f'\t\tid = {GID[x["id"]]}', f'\t\ticon = {icon(x, tree)}', '\t\ttext_icon = Soviet_focus_style',
         '\t\tsearch_filters = { IC_FILTER }', f'\t\tcost = {round((x["c"] or 35) / 5)}', f'\t\tx = {ix(x["x"])}', f'\t\ty = {int(round(x["y"]))}']
    for g in x['pre']:
        ps = [p for p in g.split('|') if p in GID and same(x, by[p])]
        if ps: L.append('\t\tprerequisite = { ' + ' '.join(f'focus = {GID[p]}' for p in ps) + ' }')
    if x['ex']:
        L.append('\t\tmutually_exclusive = { ' + ' '.join(f'focus = {GID[e]}' for e in x['ex'] if e in GID) + ' }')
    if x['k'] == 'obj':
        conds = COND.get(x['id'], [])
        L.append('\t\tavailable = {')
        for i, (t, trig) in enumerate(conds):
            L.append(f'\t\t\tcustom_trigger_tooltip = {{ tooltip = {GID[x["id"]]}_c{i}_tt {trig} }}')
        L += ['\t\t\thidden_trigger = { always = no }', '\t\t}']
        L.append('\t\tbypass = { ' + (' '.join(trig for _, trig in conds) if conds else 'always = yes') + ' }')
        rew = OBJ_REWARD.get(x['id']) or OBJ_REWARD.get(x['id'][:2]) or ['add_political_power = 10']
        L.append('\t\tbypass_effect = { ' + ' '.join(rew) + ' }')
        L.append('\t\tcompletion_reward = { effect_tooltip = { ' + ' '.join(rew) + ' } }')
        L.append('\t\tai_will_do = { factor = 0 }')
    else:
        if x['f']: L.append(f'\t\tavailable = {{ date > {x["f"]} }}')
        rew = word_effects(x) + EXTRA.get(x['id'], []) or ['add_political_power = 25']
        L += ['\t\tcompletion_reward = {'] + [f'\t\t\t{r}' for r in rew] + ['\t\t}']
        L.append('\t\tai_will_do = { factor = %s }' % ('1' if x['alt'] else '10'))
    L.append('\t}')
    return '\n'.join(L)

def tree_file():
    out = ['focus_tree = {', '\tid = SOV_Zhemchuzhina', '\tcountry = { factor = 0 }', '\tdefault = no', '\treset_on_civilwar = no',
           '\tinitial_show_position = { x = 0 y = 0 }']
    out += [f'\tshared_focus = {GID[r]}' for r in ROOT.values()]
    out += [focus_block(x, 'main') for x in N if tree_of(x) == 'main']
    return '\n'.join(out + ['}']) + '\n'

def plans_file():
    out = ['# Zhemchuzhina\'s objective plans: never clicked, completed by bypass. Generated by zhemchuzhina/to_game.py.']
    out += [focus_block(x, tree_of(x), shared=True) for x in N if tree_of(x).startswith('plan')]
    return '\n'.join(out) + '\n'

EFFECTS = '''# The neo-Stalinist route. Generated by zhemchuzhina/to_game.py.
# SOV_zm_stalin_name: how far the 1956 condemnation is undone, 0 to 5.
SOV_zm_init = {
	set_variable = { SOV_zm_stalin_name = 0 }
	set_country_flag = SOV_zm_route
}
SOV_zm_stalin_name_up = {
	custom_effect_tooltip = SOV_zm_stalin_name_up_tt
	add_to_variable = { SOV_zm_stalin_name = 1 }
	clamp_variable = { var = SOV_zm_stalin_name min = 0 max = 5 }
	add_stability = 0.01
}
'''
CHOICES = {
    1: ('Novocherkassk', 'Meat and butter prices rose this morning. The locomotive works at Novocherkassk are on strike and the crowd is marching on the party committee.',
        [('Restore order as Stalin would have.', 'add_stability = 0.02 SOV_beria_people_irritate = yes'), ('Cancel the price rise.', 'add_stability = -0.01 SOV_beria_people_calm = yes')]),
    2: ('The Six-Day War', 'Israel has struck Egypt, Syria and Jordan. The Arab states ask for arms; the Israeli communists ask Moscow not to break with Israel.',
        [('Arm the Arabs and break with Israel.', 'if = { limit = { country_exists = EGY } EGY = { add_opinion_modifier = { target = SOV modifier = medium_increase } } } if = { limit = { country_exists = ISR } ISR = { add_opinion_modifier = { target = SOV modifier = large_decrease } } }'),
         ('Keep the Israeli line.', 'if = { limit = { country_exists = ISR } ISR = { add_opinion_modifier = { target = SOV modifier = medium_increase } } } if = { limit = { country_exists = EGY } EGY = { add_opinion_modifier = { target = SOV modifier = medium_decrease } } }')]),
}
def events():
    L = ['add_namespace = sov_zhemch', '# Generated by zhemchuzhina/to_game.py.', '']
    for i, (t, d, opts) in CHOICES.items():
        L += ['country_event = {', f'\tid = sov_zhemch.{i}', f'\ttitle = sov_zhemch.{i}.t', f'\tdesc = sov_zhemch.{i}.d',
              '\tpicture = GFX_report_event_soviet_purge_trial', '\tis_triggered_only = yes']
        for j, (_, eff) in enumerate(opts):
            L += ['\toption = {', f'\t\tname = sov_zhemch.{i}.{"ab"[j]}', f'\t\t{eff}', f'\t\tai_chance = {{ base = {10 if j == 0 else 5} }}', '\t}']
        L += ['}', '']
    L += ['country_event = {\t# Zhemchuzhina dies, 1 April 1970 (her real date)', '\tid = sov_zhemch.20', '\thidden = yes',
          '\ttrigger = { original_tag = SOV has_country_flag = SOV_zm_route NOT = { has_country_flag = SOV_zm_dead } date > 1970.03.31 }',
          '\tmean_time_to_happen = { days = 1 }', '\tfire_only_once = yes',
          '\timmediate = { set_country_flag = SOV_zm_dead country_event = SOV_ZKH.2 }', '}', '']
    return '\n'.join(L)

def loc():
    L = ['﻿l_english:', ' # Zhemchuzhina tree. Generated by zhemchuzhina/to_game.py.']
    q = lambda s: s.replace('"', "'")
    for x in N:
        g = GID[x['id']]
        L += [f' {g}:0 "{q(x["n"])}"', f' {g}_desc:0 "{q(" ".join(x["fx"]) or x["n"])}"']
        if x['k'] == 'obj':
            L += [f' {g}_c{i}_tt:0 "{q(t)}"' for i, (t, _) in enumerate(COND.get(x['id'], []))]
    for i, (t, d, opts) in CHOICES.items():
        L += [f' sov_zhemch.{i}.t:0 "{q(t)}"', f' sov_zhemch.{i}.d:0 "{q(d)}"'] + [f' sov_zhemch.{i}.{"ab"[j]}:0 "{q(o)}"' for j, (o, _) in enumerate(opts)]
    L += [' SOV_zm_stalin_name_up_tt:0 "Stalin\'s Name: §Rrestored further§! (now [?SOV_zm_stalin_name] of 5)"',
          ' SOV_zm_stalin_name_tt:0 "§YStalin\'s Name§! opens at 0 of 5: each step undoes part of the 1956 condemnation."']
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    w('common/national_focus/SOV_Zhemchuzhina.txt', tree_file())
    w('common/national_focus/SOV_Zhemchuzhina_Plans.txt', plans_file())
    w('common/scripted_effects/SOV_Zhemchuzhina_Effects.txt', EFFECTS)
    w('events/SOV_Zhemchuzhina.txt', events())
    w('localisation/english/SOV_Zhemchuzhina_l_english.yml', loc(), bom=True)
