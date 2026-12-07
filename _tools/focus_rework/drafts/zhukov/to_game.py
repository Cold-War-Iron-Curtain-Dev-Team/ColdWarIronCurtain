"""Write the Zhukov draft into game files.

Usage (from drafts/): python zhukov/to_game.py <mod folder>   e.g. "../../../Cold War Iron Curtain"

Reads zhukov/data.py and writes:
  common/national_focus/SOV_Zhukov_Coup.txt    chapter 1, the military government (tree SOV_Zhukov_Coup, loaded by sov_beria.2)
  common/national_focus/SOV_Zhukov_Union.txt   chapter 2, Zhukov's Union (tree SOV_Zhukov_Union, loaded by SOV_ZKH.1)
  common/national_focus/SOV_Zhukov_Plans.txt   the two objective plans (shared focuses)
  common/scripted_effects/SOV_Zhukov_Effects.txt, common/scripted_triggers/SOV_Zhukov_Triggers.txt
  events/SOV_Zhukov.txt
  localisation/english/SOV_Zhukov_l_english.yml
The Four Forces (SOV_beria_*) come from the Beria files. Re-running overwrites these files.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1]
ns = {}
exec(compile(open(os.path.join(HERE, 'data.py'), encoding='utf-8').read(), 'data.py', 'exec'), ns)
N = [x for x in ns['N'] if x['k'] in ('focus', 'obj')]
by = {x['id']: x for x in N}

GID = {x['id']: 'SOV_zh_' + x['id'].lower() for x in N}

def tree_of(x):
    if x['k'] == 'obj': return 'plan_power' if x['x'] < 10.5 else 'plan_econ'
    return 'union' if x['x'] >= 46 else 'coup'
TREES = {
    'coup': dict(id='SOV_Zhukov_Coup', file='SOV_Zhukov_Coup.txt'),
    'union': dict(id='SOV_Zhukov_Union', file='SOV_Zhukov_Union.txt'),
}
ROOT = {'plan_power': 'A0', 'plan_econ': 'B0'}
XOFF = {'plan_power': 0, 'plan_econ': 0, 'coup': 0, 'union': -25}   # plans use game x 0-40; clicked focuses start at 44

# ---------- the forces and the Old Guard, read from the effect text ----------
WORDS = [('Old Guard up', 'SOV_zh_old_guard_up'), ('Old Guard down', 'SOV_zh_old_guard_down')]
for f in ('Army', 'People', 'Party'):
    WORDS += [(f'{f} irritated', f'SOV_beria_{f.lower()}_irritate'), (f'{f} calmed', f'SOV_beria_{f.lower()}_calm')]
def word_effects(x):
    txt = ' '.join(x['fx'])
    return [e + ' = yes' for w_, e in WORDS if w_ in txt]

OP = lambda tag, m: f'if = {{ limit = {{ country_exists = {tag} }} {tag} = {{ add_opinion_modifier = {{ target = SOV modifier = {m} }} }} }}'
EXTRA = {
    'J0': ['custom_effect_tooltip = SOV_zh_old_guard_tt'],
    'P1': ['set_variable = { SOV_beria_mvd = 1 }', 'remove_ideas = SOV_MVD_IN_CONTROL'],
    'P2a': ['news_event = { id = Beria_Arriest.1 days = 1 }'],
    'P4': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_KGB'],
    'A1': ['army_experience = 25'],
    'A4': ['army_experience = 15'],
    'R1': ['step_towards_planned = yes'],
    'R3a': ['add_to_variable = { russian_opinion = -5 }'],
    'R3b': ['add_to_variable = { russian_opinion = 5 }'],
    'E3': ['country_event = { id = sov_zhukov.1 days = 1 }'],
    'E4': ['country_event = { id = SOV_ZKH.1 days = 1 }'],
    'F0': ['set_country_flag = SOV_zh_isolation', 'clr_country_flag = Soviet_Detente'],
    'F2': ['country_event = { id = sov_zhukov.2 days = 1 }'],
    'F3': ['set_country_flag = SOV_zh_havana_agreement', OP('CUB', 'medium_increase')],
    'F4': ['add_war_support = 0.03', OP('USA', 'medium_decrease')],
    'F5': ['set_country_flag = SOV_zh_advisers_in_china', OP('PRC', 'medium_increase')],
    'F6': ['set_country_flag = SOV_zh_backs_lumumba'],
    'F7': ['add_stability = 0.02'],
    'F8': ['every_country = { limit = { is_subject_of = ROOT } add_opinion_modifier = { target = ROOT modifier = small_increase } }'],
    'C0': ['set_country_flag = SOV_zh_union'],
    'K2': ['country_event = { id = sov_zhukov.3 days = 1 }'],
    'K3': ['add_stability = 0.02'],
    'K5': ['add_war_support = 0.02'],
    'K7a': ['set_country_flag = SOV_zh_heir_ustinov'],
    'K7b': ['set_country_flag = SOV_zh_heir_andropov'],
    'G2': ['navy_experience = 25'], 'G3': ['add_political_power = 50'], 'G4': ['army_experience = 15'],
    'M1a': ['step_towards_market = yes'], 'M1b': ['increase_strategic_forces_policy = yes'],
    'M2': ['increase_welfare_rate = yes'], 'M4': ['increase_welfare_rate = yes'], 'M5': ['add_stability = 0.02'],
    'S1': ['country_event = { id = sov_zhukov.4 days = 1 }'], 'S2': ['country_event = { id = sov_zhukov.5 days = 1 }'],
    'S3': ['add_war_support = 0.03'],
    'W1a': ['set_country_flag = SOV_zh_operation_anadyr'], 'W1b': ['set_country_flag = SOV_zh_no_missiles_cuba', OP('CUB', 'small_decrease')],
    'W2': ['set_country_flag = SOV_zh_sino_soviet_alliance', OP('PRC', 'large_increase')],
    'W3': [OP('VIN', 'medium_increase')],
    'W4': ['country_event = { id = sov_zhukov.6 days = 1 }'],
    'W5': ['navy_experience = 15', 'set_country_flag = SOV_zh_mediterranean_squadron'],
    'W6a': ['set_country_flag = SOV_zh_operation_danube', 'army_experience = 15'],
    'W6b': [OP('CZE', 'medium_increase')],
    'W7': [OP('RAJ', 'medium_increase')], 'W8': [OP('WGR', 'medium_increase')], 'W9': [OP('USA', 'small_increase')],
    'W10': [OP('EGY', 'medium_increase')],
    'A8': ['army_experience = 25'], 'R5': ['add_to_variable = { russian_opinion = 5 }'],
    'F10': [OP('PRC', 'small_increase')], 'W11': [OP('USA', 'small_increase')],
    'W12': [OP('RAJ', 'small_increase'), OP('PAK', 'small_increase')], 'W13': [OP('VIN', 'small_increase'), OP('RAJ', 'small_increase')],
    'W16': [OP('PRC', 'medium_increase')], 'W14': ['add_stability = 0.01'], 'W15': ['navy_experience = 15'],
    'G6': ['add_political_power = 25'], 'G7': ['army_experience = 25'], 'S4': ['add_war_support = 0.02'], 'S7': ['add_manpower = 50000'],
}
OBJ_REWARD = {'AR': ['add_breakthrough_points = { specialization = specialization_space value = 1 }'], 'AN': ['navy_experience = 10'],
              'AV': ['air_experience = 10'], 'AG': ['army_experience = 10'], 'AW': ['army_experience = 10'],
              'BC': ['add_political_power = 25'], 'BE': ['add_political_power = 25'], 'BH': ['increase_welfare_rate = yes'],
              'BA': ['add_political_power = 25'], 'BS': ['add_breakthrough_points = { specialization = specialization_space value = 1 }'],
              'AZ': ['army_experience = 50', 'set_country_flag = SOV_zh_power_restored'], 'BZ': ['SOV_beria_people_calm = yes', 'SOV_beria_party_calm = yes']}
F = lambda k: f'has_completed_focus = {GID[k]}'
COND = {
    'A0': [], 'B0': [],
    'AR': [('10 ICBMs', 'has_equipment = { icbm_equipment > 9 }')],
    'AR1': [('60 ICBMs', 'has_equipment = { icbm_equipment > 59 }')],
    'AR2': [('300 nuclear weapons', 'num_of_nukes > 299')],
    'AN': [('180 submarines', 'has_navy_size = { size > 179 type = submarine }')],
    'AN1': [('16 submarine-launched missiles', 'has_equipment = { slbm_equipment > 15 }')],
    'AN2': [('90 surface combatants', 'has_navy_size = { size > 89 type = screen_ship }')],
    'AV': [('Margelov\'s Airborne adopted', F('G4'))],
    'AV1': [('Margelov\'s Airborne adopted', F('G4')), ('180 divisions', 'has_army_size = { size > 179 }')],
    'AV2': [('300 transport planes', 'has_equipment = { transport_plane_equipment > 299 }')],
    'AG': [('4,000 main battle tanks', 'has_equipment = { mbt_equipment > 3999 }')],
    'AG1': [('100,000 infantry weapons', 'has_equipment = { infantry_equipment > 99999 }')],
    'AG2': [('6,000 motorised and mechanised vehicles', 'has_equipment = { motorized_equipment > 5999 }')],
    'AW': [('One Command for the Pact', F('F8'))],
    'AW1': [('One Command for the Pact', F('F8')), ('150 divisions', 'has_army_size = { size > 149 }')],
    'AW2': [('Operation Danube or the Mediterranean Squadron', f'OR = {{ {F("W6a")} {F("W5")} }}')],
    'BC': [('40 synthetic refineries', 'synthetic_refinery > 39')],
    'BC1': [('525 agro-industrial complexes', 'agri_industrial_complex > 524')],
    'BC2': [('150 civilian factories', 'num_of_civilian_factories > 149')],
    'BE': [('120 fossil-fuel power plants', 'fossil_fuel_powerplant > 119')],
    'BE1': [('140 fossil-fuel power plants', 'fossil_fuel_powerplant > 139')],
    'BE2': [('2 nuclear power plants', 'nuclear_powerplant > 1')],
    'BH': [('Welfare spending above 10', 'check_variable = { welfare_level_value > 10 }')],
    'BH1': [('Military Towns built', F('M4'))],
    'BH2': [('1,000 infrastructure', 'infrastructure > 999')],
    'BA': [('500 agro-industrial complexes', 'agri_industrial_complex > 499')],
    'BA1': [('550 agro-industrial complexes', 'agri_industrial_complex > 549')],
    'BA2': [('Pensions for collective farmers', F('M2'))],
    'BS': [('Gagarin', F('F7'))],
    'BS1': [('Gagarin', F('F7')), ('60 office parks', 'office_park > 59')],
    'BS2': [('Science cities: 80 office parks', 'office_park > 79')],
}
for cap, p in (('AZ', 'A'), ('BZ', 'B')):
    kids = [x['id'] for x in N if x['k'] == 'obj' and x['id'][0] == p and len(x['id']) == 3 and x['id'][2].isdigit()]
    assert len(kids) == 10, kids
    COND[cap] = [('All ten objectives of the plan fulfilled', ' '.join(F(k) for k in kids))]

ICON = {'coup': 'GFX_Big_Zhukov_Coup_Succeed', 'union': 'GFX_Appoint_Zhukov_to_the_Defense_Ministry',
        'plan_power': 'GFX_SOV_Round_Up_The_Armed_Forces', 'plan_econ': 'GFX_Begin_the_7_year_plan'}
ICON_KEYWORDS = [('Beria', 'GFX_Beria_Execution_Goal'), ('MVD', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'), ('KGB', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'),
    ('Stalin', 'GFX_Destalinization'), ('Cult', 'GFX_Destalinization'), ('Congress', 'GFX_Focus_Congress_of_Soviets'), ('Korenizatsiya', 'GFX_Restart_the_Korenizatsiya'),
    ('Cadres', 'GFX_Restart_the_Korenizatsiya'), ('Party', 'GFX_Denounce_party_factionalism'), ('Delegate', 'GFX_Empower_the_Presidium'), ('Molotov', 'GFX_Empower_the_Presidium'),
    ('Berlin', 'GFX_Dream_of_United_Germany'), ('Bonn', 'GFX_Dream_of_United_Germany'), ('China', 'GFX_Renounce_Chinese_border_claims'), ('Sino', 'GFX_Renounce_Chinese_border_claims'),
    ('Pact', 'GFX_COMECON'), ('Détente', 'GFX_Launch_International_detente'), ('Isolation', 'GFX_Launch_International_detente'), ('Test Ban', 'GFX_Launch_International_detente'),
    ('SALT', 'GFX_Launch_International_detente'), ('Gagarin', 'GFX_SOV_accelerate_the_space_race'), ('Rocket', 'GFX_SOV_accelerate_the_space_race'),
    ('Navy', 'GFX_SOV_Navy'), ('Fleet', 'GFX_SOV_Navy'), ('Squadron', 'GFX_SOV_Navy'), ('Gorshkov', 'GFX_SOV_Navy'), ('Air', 'GFX_SOV_AF'), ('U-2', 'GFX_SOV_AF'),
    ('Army', 'GFX_SOV_Army'), ('Command', 'GFX_SOV_Army'), ('Ground', 'GFX_SOV_Army'), ('Conscription', 'GFX_SOV_Army'), ('Military', 'GFX_SOV_Army'),
    ('Housing', 'GFX_GDR_Plattenbau_Housing'), ('Towns', 'GFX_GDR_Plattenbau_Housing'), ('Farm', 'GFX_Invest_in_Agriculture'), ('Grain', 'GFX_Invest_in_Agriculture'),
    ('Chemi', 'GFX_Build_up_chemical_industry'), ('Gas', 'GFX_Build_Petrochemical_plants_in_baku'), ('Nuclear', 'GFX_Participate_in_Euratom'),
    ('Reform', 'GFX_Encourage_European_tech_transfer'), ('Industry', 'GFX_Communist_Heavy_Industry'), ('Price', 'GFX_Develop_consumer_hubs')]
def icon(x, tree):
    for k, g in ICON_KEYWORDS:
        if k.lower() in x['n'].lower(): return g
    return ICON[tree]

def ix(v): return int(round(v * 2))
def same(a, b): return tree_of(a) == tree_of(b) or tree_of(b).startswith('plan')

def focus_block(x, tree, shared=False):
    kw = 'shared_focus' if shared else 'focus'
    L = [f'\t{kw} = {{', f'\t\tid = {GID[x["id"]]}', f'\t\ticon = {icon(x, tree)}', '\t\ttext_icon = Soviet_focus_style',
         '\t\tsearch_filters = { IC_FILTER }', f'\t\tcost = {round((x["c"] or 35) / 5)}', f'\t\tx = {ix(x["x"] + XOFF[tree])}', f'\t\ty = {int(round(x["y"]))}']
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
        L.append('\t\t\thidden_trigger = { always = no }')
        L.append('\t\t}')
        L.append('\t\tbypass = { ' + (' '.join(trig for _, trig in conds) if conds else 'always = yes') + ' }')
        rew = OBJ_REWARD.get(x['id']) or OBJ_REWARD.get(x['id'][:2]) or ['add_political_power = 10']
        L.append('\t\tbypass_effect = { ' + ' '.join(rew) + ' }')
        L.append('\t\tcompletion_reward = { effect_tooltip = { ' + ' '.join(rew) + ' } }')
        L.append('\t\tai_will_do = { factor = 0 }')
    else:
        if x['f']: L.append(f'\t\tavailable = {{ date > {x["f"]} }}')
        rew = word_effects(x) + EXTRA.get(x['id'], [])
        if not rew: rew = ['add_political_power = 25']
        L.append('\t\tcompletion_reward = {')
        L += [f'\t\t\t{r}' for r in rew]
        L.append('\t\t}')
        L.append('\t\tai_will_do = { factor = %s }' % ('1' if x['alt'] else '10'))
    L.append('\t}')
    return '\n'.join(L)

def tree_file(key):
    t = TREES[key]
    out = ['focus_tree = {', f'\tid = {t["id"]}', '\tcountry = { factor = 0 }', '\tdefault = no', '\treset_on_civilwar = no',
           '\tinitial_show_position = { x = 0 y = 0 }']
    out += [f'\tshared_focus = {GID[r]}' for r in ROOT.values()]
    out += [focus_block(x, key) for x in N if tree_of(x) == key]
    return '\n'.join(out + ['}']) + '\n'

def plans_file():
    out = ['# Zhukov\'s objective plans: never clicked, completed by bypass. Generated by zhukov/to_game.py.']
    out += [focus_block(x, tree_of(x), shared=True) for x in N if tree_of(x).startswith('plan')]
    return '\n'.join(out) + '\n'

EFFECTS = '''# Zhukov's route. Generated by zhukov/to_game.py. The Four Forces (SOV_beria_*) carry over from Beria's tree.
# SOV_zh_old_guard: the Molotov-Kaganovich-Zhemchuzhina group, 0 to 3. Read at the XXII Congress.
SOV_zh_init = {
	set_variable = { SOV_zh_old_guard = 1 }
	SOV_beria_army_calm = yes
}
SOV_zh_old_guard_up = {
	custom_effect_tooltip = SOV_zh_old_guard_up_tt
	add_to_variable = { SOV_zh_old_guard = 1 }
	clamp_variable = { var = SOV_zh_old_guard min = 0 max = 3 }
}
SOV_zh_old_guard_down = {
	custom_effect_tooltip = SOV_zh_old_guard_down_tt
	add_to_variable = { SOV_zh_old_guard = -1 }
	clamp_variable = { var = SOV_zh_old_guard min = 0 max = 3 }
}
'''
TRIGGERS = '''# Zhukov's route. Generated by zhukov/to_game.py.
# The XXII Congress elects Polina Zhemchuzhina when the Old Guard is at 3, or at 2 with the Party irritated.
SOV_zh_old_guard_wins = {
	custom_trigger_tooltip = {
		tooltip = SOV_zh_old_guard_wins_tt
		OR = {
			check_variable = { SOV_zh_old_guard > 2 }
			AND = { check_variable = { SOV_zh_old_guard > 1 } check_variable = { SOV_beria_party > 1 } }
		}
	}
}
'''
# choice events: id -> (title, desc, [(option text, effects)])
CHOICES = {
    1: ('The Molotov Question', 'Molotov, Kaganovich and Polina Zhemchuzhina ask to return to the Party. Their friends in the provinces are many.',
        [('Readmit them.', 'SOV_zh_old_guard_up = yes SOV_beria_party_calm = yes'), ('Keep them out.', 'SOV_zh_old_guard_down = yes')]),
    2: ('The Berlin Wall', 'Ulbricht asks for leave to close the sector border in Berlin before the GDR bleeds dry.',
        [('Let him build it.', 'set_country_flag = SOV_zh_berlin_wall if = { limit = { country_exists = DDR } DDR = { add_opinion_modifier = { target = SOV modifier = medium_increase } } }'),
         ('Forbid it.', 'if = { limit = { country_exists = DDR } DDR = { add_stability = -0.05 } } SOV_beria_people_calm = yes')]),
    3: ('Novocherkassk', 'Meat and butter prices rose this morning. The workers of the locomotive plant at Novocherkassk are on strike and marching on the city.',
        [('Send the troops.', 'add_stability = 0.02 SOV_beria_people_irritate = yes'), ('The army will not fire on workers.', 'add_stability = -0.02 SOV_beria_people_calm = yes SOV_beria_army_calm = yes')]),
    4: ('Ivan Denisovich', 'Novy Mir wants to print a camp story by an unknown teacher, Solzhenitsyn.',
        [('Publish it.', 'SOV_beria_people_calm = yes SOV_zh_old_guard_down = yes'), ('Ban it.', 'SOV_beria_party_calm = yes')]),
    5: ('The Sinyavsky-Daniel Trial', 'Two writers published abroad under false names. The KGB wants a trial.',
        [('Try them.', 'SOV_beria_party_calm = yes SOV_beria_people_irritate = yes'), ('Release them.', 'SOV_beria_people_calm = yes SOV_beria_party_irritate = yes')]),
    6: ('The Partial Test Ban', 'London and Washington offer to stop nuclear tests in the air, in space and under water.',
        [('Sign.', 'if = { limit = { country_exists = USA } USA = { add_opinion_modifier = { target = SOV modifier = small_increase } } } add_named_threat = { threat = -2 name = SOV_zh_test_ban }'),
         ('Keep testing.', 'add_war_support = 0.02 SOV_beria_army_calm = yes')]),
}
def events():
    L = ['add_namespace = sov_zhukov', '# Generated by zhukov/to_game.py.', '']
    for i, (t, d, opts) in CHOICES.items():
        L += ['country_event = {', f'\tid = sov_zhukov.{i}', f'\ttitle = sov_zhukov.{i}.t', f'\tdesc = sov_zhukov.{i}.d',
              '\tpicture = GFX_report_event_soviet_purge_trial', '\tis_triggered_only = yes']
        for j, (_, eff) in enumerate(opts):
            L += ['\toption = {', f'\t\tname = sov_zhukov.{i}.{"ab"[j]}', f'\t\t{eff}', f'\t\tai_chance = {{ base = {10 if j == 0 else 5} }}', '\t}']
        L += ['}', '']
    L += ['country_event = {\t# Zhukov dies, 18 June 1974 (his real date)', '\tid = sov_zhukov.20', '\thidden = yes',
          '\ttrigger = { original_tag = SOV has_country_flag = SOV_zh_union NOT = { has_country_flag = SOV_zh_dead } date > 1974.06.17 }',
          '\tmean_time_to_happen = { days = 1 }', '\tfire_only_once = yes',
          '\timmediate = { set_country_flag = SOV_zh_dead country_event = SOV_ZKH.3 }', '}', '']
    return '\n'.join(L)

def loc():
    L = ['﻿l_english:', ' # Zhukov trees. Generated by zhukov/to_game.py.']
    q = lambda s: s.replace('"', "'")
    for x in N:
        g = GID[x['id']]
        L.append(f' {g}:0 "{q(x["n"])}"')
        L.append(f' {g}_desc:0 "{q(" ".join(x["fx"]) or x["n"])}"')
        if x['k'] == 'obj':
            L += [f' {g}_c{i}_tt:0 "{q(t)}"' for i, (t, _) in enumerate(COND.get(x['id'], []))]
    for i, (t, d, opts) in CHOICES.items():
        L += [f' sov_zhukov.{i}.t:0 "{q(t)}"', f' sov_zhukov.{i}.d:0 "{q(d)}"'] + [f' sov_zhukov.{i}.{"ab"[j]}:0 "{q(o)}"' for j, (o, _) in enumerate(opts)]
    L += [' SOV_zh_old_guard_up_tt:0 "The Old Guard: §Rstronger§! (now [?SOV_zh_old_guard] of 3)"',
          ' SOV_zh_old_guard_down_tt:0 "The Old Guard: §Gweaker§! (now [?SOV_zh_old_guard] of 3)"',
          ' SOV_zh_old_guard_tt:0 "§YThe Old Guard§! (Molotov, Kaganovich, Zhemchuzhina) opens at 1 of 3. At the XXII Congress, 3, or 2 with the Party irritated, elects §RPolina Zhemchuzhina§!."',
          ' SOV_zh_old_guard_wins_tt:0 "The Old Guard is at 3, or at 2 with the Party irritated"',
          ' SOV_ZKH.1.t:0 "The XXII Congress Elects a General Secretary"',
          ' SOV_ZKH.1.desc:0 "Two and a half years after the arrest of Beria, the Marshal has kept his word: the delegates vote."',
          ' SOV_ZKH.1.a:0 "Zhukov is elected."', ' SOV_ZKH.1.b:0 "The Old Guard carries the hall: Polina Zhemchuzhina."',
          ' SOV_ZKH.2.t:0 "Death of Polina Zhemchuzhina"', ' SOV_ZKH.2.desc:0 "The General Secretary has died."', ' SOV_ZKH.2.a:0 "Masherov succeeds her."',
          ' SOV_ZKH.3.t:0 "Death of Marshal Zhukov"', ' SOV_ZKH.3.desc:0 "Georgy Konstantinovich Zhukov has died. The Politburo must choose between the defence industry and the KGB."',
          ' SOV_ZKH.3.a:0 "Ustinov."', ' SOV_ZKH.3.b:0 "Andropov."',
          ' SOV_ZKH.4.t:0 "Death of Dmitry Ustinov"', ' SOV_ZKH.4.desc:0 "The General Secretary has died."', ' SOV_ZKH.4.a:0 "Ivashutin succeeds him."',
          ' SOV_ZKH.5.t:0 "Death of Yuri Andropov"', ' SOV_ZKH.5.desc:0 "The General Secretary has died."', ' SOV_ZKH.5.a:0 "Chebrikov succeeds him."']
    return '\n'.join(L) + '\n'

def pretty(text):
    """Re-indent Paradox script so every block opens and closes on its own line (the repo lint reads it line by line)."""
    out, depth = [], 0
    for line in text.split('\n'):
        s = line.strip()
        if '#' in s and not s.startswith('#') and '"' not in s.split('#', 1)[0]:
            s, c = s.split('#', 1); s = s.strip(); out.append('\t' * depth + '#' + c.rstrip())
        if not s or s.startswith('#'):
            out.append('\t' * depth + s if s else ''); continue
        toks = re.findall(r'"(?:[^"\\]|\\.)*"|[{}]|[^\s{}"]+(?:\s*[<>=]+\s*(?:"(?:[^"\\]|\\.)*"|[^\s{}"]+))?|[<>=]+', s)   # strings may hold \" (create_unit)
        cur = []
        def flush():
            if cur: out.append('\t' * depth + ' '.join(cur)); cur.clear()
        for tk in toks:
            if tk == '{':
                cur.append('{'); flush(); depth += 1
            elif tk == '}':
                flush(); depth -= 1; out.append('\t' * depth + '}')
            elif re.fullmatch(r'[<>=]+', tk) or (cur and re.fullmatch(r'[<>=]+', cur[-1])):
                cur.append(tk)
            else:
                flush(); cur.append(tk)
        flush()
    assert depth == 0, 'unbalanced braces'
    return '\n'.join(out) + '\n'

def w(rel, text, bom=False):
    if rel.endswith('.txt'): text = pretty(text)
    p = os.path.join(MOD, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='\n').write(text.lstrip('﻿') if bom else text)
    print('wrote', rel)

if __name__ == '__main__':
    for key, t in TREES.items():
        w(f'common/national_focus/{t["file"]}', tree_file(key))
    w('common/national_focus/SOV_Zhukov_Plans.txt', plans_file())
    w('common/scripted_effects/SOV_Zhukov_Effects.txt', EFFECTS)
    w('common/scripted_triggers/SOV_Zhukov_Triggers.txt', TRIGGERS)
    w('events/SOV_Zhukov.txt', events())
    w('localisation/english/SOV_Zhukov_l_english.yml', loc(), bom=True)
