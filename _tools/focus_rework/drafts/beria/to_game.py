"""Write the Beria draft into game files.

Usage (from drafts/): python beria/to_game.py <mod folder>   e.g. "../../../Cold War Iron Curtain"

Reads beria/data.py and writes:
  common/national_focus/SOV_Beria_Struggle.txt   chapter 1 tree  (SOV_Beria_Struggle)
  common/national_focus/SOV_Beria_Union.txt      chapter 2 tree  (SOV_Beria_Union)
  common/national_focus/SOV_Beria_Plans.txt      the three objective plans (shared focuses)
  common/national_focus/SOV_Zhukov_Coup.txt      the coup tree   (SOV_Zhukov_Coup)
  common/scripted_effects/SOV_Beria_Forces_Effects.txt
  common/scripted_triggers/SOV_Beria_Forces_Triggers.txt
  common/decisions/categories/SOV_Beria_Forces_Category.txt, common/decisions/SOV_Beria_Forces.txt
  events/SOV_Beria.txt
  localisation/english/SOV_Beria_l_english.yml
Re-running overwrites these files; edit data.py or the tables below, not the output.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1]
ns = {}
exec(compile(open(os.path.join(HERE, 'data.py'), encoding='utf-8').read(), 'data.py', 'exec'), ns)
N = [x for x in ns['N'] if x['k'] in ('focus', 'obj')]
by = {x['id']: x for x in N}

# ---------- ids ----------
def gid(i):
    i = i[2:] if i.startswith('B_') else i
    return 'SOV_br_' + re.sub(r'_+', '_', i).strip('_').lower()  # SOV_beria_* clashes (case-insensitively) with SOV_Beria_New.txt
GID = {x['id']: gid(x['id']) for x in N}
assert len(set(GID.values())) == len(GID), 'duplicate game ids'

# ---------- which tree ----------
def tree_of(x):
    if x['id'].startswith('Z'): return 'coup'
    if x['k'] == 'obj':
        return 'plan_mil' if x['x'] < 10.5 else ('plan_six' if x['y'] < 4.5 else 'plan_seven')
    if x['x'] >= 42.5: return 'union'
    return 'struggle'
TREES = {
    'struggle': dict(id='SOV_Beria_Struggle', file='SOV_Beria_Struggle.txt', shared=['plan_mil']),
    'union': dict(id='SOV_Beria_Union', file='SOV_Beria_Union.txt', shared=['plan_mil', 'plan_six', 'plan_seven']),
    'coup': dict(id='SOV_Zhukov_Coup', file='SOV_Zhukov_Coup.txt', shared=[]),
}
ROOT = {'plan_mil': 'M0', 'plan_six': 'S0', 'plan_seven': 'T0'}
# x offsets so every tree starts near 0 (game x is an integer: draft columns x2)
XOFF = {'plan_mil': 0, 'plan_six': 0, 'plan_seven': 0, 'struggle': -22, 'union': -43, 'coup': -39}
CLICK_SHIFT = {'struggle': 22, 'union': 44, 'coup': 0}   # clicked focuses sit right of the plans (game units)

# ---------- the Four Forces ----------
FORCE_WORDS = [('MVD up', 'SOV_beria_mvd_up'), ('MVD down', 'SOV_beria_mvd_down')]
for f in ('Army', 'People', 'Party'):
    FORCE_WORDS += [(f'{f} irritated', f'SOV_beria_{f.lower()}_irritate'), (f'{f} calmed', f'SOV_beria_{f.lower()}_calm')]
def force_effects(x):
    txt = ' '.join(s for s in x['fx'] if s.startswith('Forces:'))
    return [eff + ' = yes' for word, eff in FORCE_WORDS if word in txt]
def force_effects_from_text(s):
    return [eff + ' = yes' for word, eff in FORCE_WORDS if word in s]

# ---------- extra effects per clicked focus (beyond the forces) ----------
EXTRA = {
    'B_Assemble_State_Stabilization_Commision': ['add_political_power = 50'],
    'B_Rely_on_MVD_Forces': ['set_country_flag = SOV_beria_mvd_guards_moscow'],
    'B_Use_Zhukov_s_Authority': ['set_country_flag = SOV_beria_zhukov_minister'],
    'B_Appoint_Merkulov_as_Head_MVD': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_Merkulov_in_Power'],
    'B_Strengthen_MVD_Positions': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_MVD_IN_CONTROL'],
    'B_End_State_of_Emergency': ['remove_ideas = SOV_Beria_State_of_Emergency', 'SOV_beria_coup_check = yes'],
    'B_XXIth_CPSU_Congress': ['SOV_beria_coup_check = yes', 'country_event = { id = sov_beria.3 days = 1 }'],
    'B_Temporary_Extraordinary_Economic_Comissi': ['country_event = { id = sov_beria.1 days = 45 }'],
    'B_Analyze_NEP': ['step_towards_market = yes'],
    'B_Rehabilitate_Kondratiev_Ideas': ['step_towards_market = yes', 'step_towards_private = yes'],
    'B_Prepare_New_Economic_Legal_Framework': ['step_towards_market = yes'],
    'B_Form_House_Construction_Cooperatives': ['increase_welfare_rate = yes'],
    'B_Abolitions_of_Passport_restriction': ['add_stability = 0.02'],
    'B_Restart_Korenizatsiya': ['custom_effect_tooltip = SOV_beria_republics_tt', 'add_to_variable = { russian_opinion = -10 }', 'SOV_sotu_add_SOV_Beria_National_Reforms = yes'],
    'B_Denounce_the_Excesses_of_Forced_Russific': ['custom_effect_tooltip = SOV_beria_republics_tt', 'add_to_variable = { russian_opinion = -5 }'],
    "B_Promote_Soviet_Patriotism_Over_Russian_C": ['custom_effect_tooltip = SOV_beria_republics_tt', 'add_to_variable = { russian_opinion = -5 }'],
    'B_Rely_on_Local_Government_of_SSR_s': ['custom_effect_tooltip = SOV_beria_republics_tt', 'add_to_variable = { russian_opinion = -5 }'],
    'B_Proclaim_Normalizatsiya': ['set_country_flag = Soviet_Detente'],
    'B_Promote_the_Peaceful_Competition_Policy': ['add_named_threat = { threat = -5 name = SOV_beria_peaceful_competition }'],
    'B_Incorporate_Tech_Specialists_into_the_Pr': ['add_political_power = 50'],
    'B_XXIIth_CPSU_Congress': ['set_country_flag = SOV_beria_xxii_congress'],
    'B_XXIIIth_CPSU_Congress': ['set_country_flag = SOV_beria_xxiii_congress'],
    'FK': ['set_country_flag = SOV_beria_korean_armistice', 'if = { limit = { country_exists = KPA } KPA = { add_opinion_modifier = { target = SOV modifier = small_decrease } } }'],
    'FG': ['set_country_flag = SOV_beria_german_question'],
    'FGa': ['set_country_flag = SOV_beria_sell_the_gdr', 'if = { limit = { country_exists = DDR } DDR = { add_opinion_modifier = { target = SOV modifier = large_decrease } } }', 'if = { limit = { country_exists = WGR } WGR = { add_opinion_modifier = { target = SOV modifier = medium_increase } } }'],
    'FGb': ['set_country_flag = SOV_beria_stand_by_ulbricht', 'if = { limit = { country_exists = DDR } DDR = { add_opinion_modifier = { target = SOV modifier = small_increase } } }'],
    'FY': ['set_country_flag = SOV_beria_letter_to_rankovic', 'if = { limit = { country_exists = YUG } YUG = { add_opinion_modifier = { target = SOV modifier = medium_increase } } }'],
    'FI': ['set_country_flag = SOV_beria_geneva'],
    'FC': ['if = { limit = { country_exists = PRC } PRC = { add_opinion_modifier = { target = SOV modifier = medium_increase } } }'],
    'FA': ['set_country_flag = SOV_beria_austrian_treaty'],
    'FW': ['set_country_flag = SOV_beria_warsaw_treaty'],
    'FJ': ['if = { limit = { country_exists = JAP } JAP = { add_opinion_modifier = { target = SOV modifier = small_increase } } }'],
    'Z1': ['step_towards_planned = yes'],
    'Z3': ['set_variable = { SOV_beria_mvd = 1 }', 'remove_ideas = SOV_MVD_IN_CONTROL'],
}
# objective rewards (bypass_effect), by theme head
OBJ_REWARD = {
    'MG': ['army_experience = 10'], 'MR': ['add_breakthrough_points = { specialization = specialization_space value = 1 }'],
    'MP': ['air_experience = 10'], 'MN': ['navy_experience = 10'], 'MV': [],
    'S1': ['increase_welfare_rate = yes'], 'S2': ['add_political_power = 25'], 'S3': ['add_political_power = 25'],
    'S4': ['increase_service_policy = yes'], 'S5': ['add_political_power = 25'],
    'T1': ['add_political_power = 25'], 'T2': ['add_political_power = 25'], 'T3': ['add_political_power = 25'],
    'T4': ['increase_welfare_rate = yes'], 'T5': ['step_towards_market = yes'],
}
# objective conditions: (tooltip text, trigger). Each objective bypasses when all hold.
COND = {
    'M0': [], 'S0': [('Beria\'s Union proclaimed', 'has_completed_focus = SOV_br_beria_s_union')],
    'T0': [('XXII Congress held', 'has_country_flag = SOV_beria_xxii_congress')],
    'MG': [('140 divisions in the field', 'has_army_size = { size > 139 }')],
    'MR': [('An ICBM in stock', 'has_equipment = { icbm_equipment > 0 }')],
    'MP': [('Radar around Moscow at level 2 (state 219)', '219 = { radar_station > 1 }')],
    'MN': [('200 ships', 'has_navy_size = { size > 199 }')],
    'MV': [('MVD power at level 3', 'check_variable = { SOV_beria_mvd > 2 }')],
    'MG1': [('4,000 main battle tanks', 'has_equipment = { mbt_equipment > 3999 }')],
    'MG2': [('6,000 motorised and mechanised vehicles', 'has_equipment = { motorized_equipment > 5999 }')],
    'MR1': [('5 ICBMs', 'has_equipment = { icbm_equipment > 4 }')],
    'MR2': [('50 nuclear weapons', 'num_of_nukes > 49')],
    'MP1': [('Moscow anti-air at level 3 (state 219)', '219 = { anti_air_building > 2 }'), ('Sergo Beria\'s bureau funded', 'has_country_flag = SOV_beria_funded_sergo')],
    'MP2': [('2,000 interceptors', 'has_equipment = { rocket_interceptor_equipment > 1999 }')],
    'MN1': [('90 surface combatants', 'has_navy_size = { size > 89 type = screen_ship }')],
    'MN2': [('150 submarines', 'has_navy_size = { size > 149 type = submarine }'), ('A submarine-launched missile', 'has_equipment = { slbm_equipment > 0 }')],
    'MV1': [('MVD guards Moscow (Rely on MVD Forces)', 'has_country_flag = SOV_beria_mvd_guards_moscow'), ('MVD power at level 4', 'check_variable = { SOV_beria_mvd > 3 }')],
    'MV2': [('MVD Officer in Every Workshop or MVD Oversight of National Councils', 'OR = { has_completed_focus = SOV_br_mvd_officer_in_every_workshop has_completed_focus = SOV_br_mvd_oversight_of_national_councils }')],
    'MZ': [],
    'S1': [('90 civilian factories', 'num_of_civilian_factories > 89')],
    'S2': [('15 synthetic refineries', 'synthetic_refinery > 14')],
    'S3': [('400 agro-industrial complexes', 'agri_industrial_complex > 399')],
    'S4': [('40 office parks', 'office_park > 39')],
    'S5': [('360 state infrastructure', 'state_infrastructure > 359')],
    'S1a': [('110 civilian factories', 'num_of_civilian_factories > 109')],
    'S1b': [('Skilled labour: public services spending above 10', 'check_variable = { public_services_level_value > 10 }')],
    'S2a': [('25 synthetic refineries', 'synthetic_refinery > 24')],
    'S2b': [('Heavy machinery: 60 military factories', 'num_of_military_factories > 59')],
    'S3a': [('450 agro-industrial complexes', 'agri_industrial_complex > 449')],
    'S3b': [('Kolkhoz prices raised', 'has_completed_focus = SOV_br_emergency_rise_of_purchase_prices_from_k')],
    'S4a': [('60 office parks', 'office_park > 59')],
    'S4b': [('Housing cooperatives founded', 'has_completed_focus = SOV_br_form_house_construction_cooperatives'), ('Welfare spending above 10', 'check_variable = { welfare_level_value > 10 }')],
    'S5a': [('Moscow state infrastructure at level 5 (state 219)', '219 = { state_infrastructure > 4 }')],
    'S5b': [('1,000 infrastructure', 'infrastructure > 999')],
    'SZ': [],
    'T1': [('40 synthetic refineries', 'synthetic_refinery > 39')],
    'T2': [('8 nuclear power plants', 'nuclear_powerplant > 7')],
    'T3': [('500 agro-industrial complexes', 'agri_industrial_complex > 499')],
    'T4': [('140 civilian factories', 'num_of_civilian_factories > 139')],
    'T5': [('Tech exchange with the West proposed', 'has_completed_focus = SOV_br_propose_tech_exchange_with_western_corpo')],
    'T1a': [('50 synthetic refineries', 'synthetic_refinery > 49')],
    'T1b': [('120 fossil-fuel power plants', 'fossil_fuel_powerplant > 119')],
    'T2a': [('12 nuclear power plants', 'nuclear_powerplant > 11')],
    'T2b': [('40 renewable power plants', 'renewable_powerplant > 39')],
    'T3a': [('525 agro-industrial complexes', 'agri_industrial_complex > 524')],
    'T3b': [('550 agro-industrial complexes', 'agri_industrial_complex > 549')],
    'T4a': [('170 civilian factories', 'num_of_civilian_factories > 169')],
    'T4b': [('Skilled workers paid: welfare spending above 12', 'check_variable = { welfare_level_value > 12 }')],
    'T5a': [('Special economic zones: 90 office parks', 'office_park > 89')],
    'T5b': [('Market economy reached', 'has_keynesian_economy = yes')],
    'TZ': [],
}
# capstones need all ten objectives
for cap, kids in (('MZ', ['MG1','MG2','MR1','MR2','MP1','MP2','MN1','MN2','MV1','MV2']), ('SZ', ['S1a','S1b','S2a','S2b','S3a','S3b','S4a','S4b','S5a','S5b']), ('TZ', ['T1a','T1b','T2a','T2b','T3a','T3b','T4a','T4b','T5a','T5b'])):
    COND[cap] = [('All ten objectives of the plan fulfilled', ' '.join(f'has_completed_focus = {GID[k]}' for k in kids))]

ICON = {
    'struggle': 'GFX_Purge_Hardliners', 'union': 'GFX_Restart_the_Korenizatsiya', 'coup': 'GFX_Big_Zhukov_Coup_Succeed',
    'plan_mil': 'GFX_SOV_Round_Up_The_Armed_Forces', 'plan_six': 'GFX_Communist_Heavy_Industry', 'plan_seven': 'GFX_Begin_the_7_year_plan'}
ICON_KEYWORDS = [('Zhukov', 'GFX_Appoint_Zhukov_to_the_Defense_Ministry'), ('MVD', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'), ('Merkulov', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'),
    ('Abakumov', 'GFX_Execute_Viktor_Abakumov'), ('Stalin', 'GFX_Destalinization'), ('De-Stalin', 'GFX_Destalinization'), ('Amnesty', 'GFX_Amnesty_for_political_prisoners'),
    ('Rehabilit', 'GFX_Halt_the_Purges'), ('Hardliners', 'GFX_Purge_Hardliners'), ('Congress', 'GFX_Focus_Congress_of_Soviets'), ('Korenizatsiya', 'GFX_Restart_the_Korenizatsiya'),
    ('Housing', 'GFX_GDR_Plattenbau_Housing'), ('House', 'GFX_GDR_Plattenbau_Housing'), ('Kolkhoz', 'GFX_Invest_in_Agriculture'), ('Religio', 'GFX_Generic_Religion'),
    ('German', 'GFX_Dream_of_United_Germany'), ('GDR', 'GFX_Dream_of_United_Germany'), ('Ulbricht', 'GFX_Dream_of_United_Germany'), ('Korea', 'GFX_Joint_Korean_civilian_development'),
    ('Rankovi', 'GFX_Normalize_Yugoslav_Relations'), ('Geneva', 'GFX_Indochina_Peace'), ('Beijing', 'GFX_Renounce_Chinese_border_claims'), ('Austria', 'GFX_Austrian_State_Treaty'),
    ('Warsaw', 'GFX_COMECON'), ('Japan', 'GFX_Japanese_peace_treaty_compromise'), ('Coexistence', 'GFX_Launch_International_detente'), ('Deport', 'GFX_Deport_Georgian_SSR_Minority_Populations'),
    ('Tatar', 'GFX_Restart_the_Korenizatsiya'), ('Army', 'GFX_SOV_Army'), ('Navy', 'GFX_SOV_Navy'), ('Fleet', 'GFX_SOV_Navy'), ('Air', 'GFX_SOV_AF'), ('Rocket', 'GFX_SOV_accelerate_the_space_race'),
    ('R-7', 'GFX_SOV_accelerate_the_space_race'), ('Nuclear', 'GFX_Participate_in_Euratom'), ('Chemi', 'GFX_Build_up_chemical_industry'), ('Petrochem', 'GFX_Build_Petrochemical_plants_in_baku'),
    ('Consumer', 'GFX_Develop_consumer_hubs'), ('Vehicle', 'GFX_One_Family_one_car'), ('Electronics', 'GFX_Manufacture_TVs'), ('Irrigation', 'GFX_Irrigation_Canals'), ('Waters', 'GFX_Irrigation_Canals'),
    ('Tractor', 'GFX_Agricultural_Mechanization'), ('Mechanis', 'GFX_Agricultural_Mechanization'), ('Transport', 'GFX_Improve_inner_oblast_highways'), ('Highway', 'GFX_Improve_inner_oblast_highways'),
    ('West', 'GFX_Encourage_European_tech_transfer'), ('Conglomerates', 'GFX_Insert_the_conglomerates_in_the_global_economy'), ('Fuel', 'GFX_Build_Petrochemical_plants_in_baku'),
    ('Komsomol', 'GFX_Raise_Komsomol_funding'), ('Corruption', 'GFX_Crackdown_on_Party_Corruption'), ('Presidium', 'GFX_Empower_the_Presidium'), ('Party', 'GFX_Denounce_party_factionalism'),
    ('Satellite', 'GFX_Expand_eastern_European_commissions_power'), ('Eastern Bloc', 'GFX_Expand_eastern_European_commissions_power'), ('Non-Aligned', 'GFX_Indian_industrial_kickstart')]
def icon(x, tree):
    for k, g in ICON_KEYWORDS:
        if k.lower() in x['n'].lower(): return g
    return ICON[tree]

def ix(v): return int(round(v * 2))
SAME = lambda a, b: tree_of(by[a['id']]) == tree_of(b) or tree_of(b).startswith('plan')

def focus_block(x, tree, shared=False):
    kw = 'shared_focus' if shared else 'focus'
    gx = ix(x['x'] + XOFF[tree])
    gy = int(round(x['y']))
    L = [f'\t{kw} = {{', f'\t\tid = {GID[x["id"]]}', f'\t\ticon = {icon(x, tree)}', '\t\ttext_icon = Soviet_focus_style',
         '\t\tsearch_filters = { IC_FILTER }', f'\t\tcost = {round((x["c"] or 35) / 5)}', f'\t\tx = {gx}', f'\t\ty = {gy}']
    for g in x['pre']:
        ps = [p for p in g.split('|') if p in GID and SAME(x, by[p])]
        if ps: L.append('\t\tprerequisite = { ' + ' '.join(f'focus = {GID[p]}' for p in ps) + ' }')
    if x['ex']:
        L.append('\t\tmutually_exclusive = { ' + ' '.join(f'focus = {GID[e]}' for e in x['ex'] if e in GID) + ' }')
    if x['k'] == 'obj':
        conds = COND.get(x['id'], [])
        L.append('\t\tavailable = {')
        for t, trig in conds:
            L.append(f'\t\t\tcustom_trigger_tooltip = {{ tooltip = {GID[x["id"]]}_c{conds.index((t, trig))}_tt {trig} }}')
        L.append('\t\t\thidden_trigger = { always = no }')
        L.append('\t\t}')
        L.append('\t\tbypass = { ' + (' '.join(trig for _, trig in conds) if conds else 'always = yes') + ' }')
        rew = force_effects_from_text(' '.join(x['fx'])) + OBJ_REWARD.get(x['id'][:2] if x['id'][:2] in OBJ_REWARD else x['id'][:1], [])
        if x['id'] in OBJ_REWARD: rew = force_effects_from_text(' '.join(x['fx'])) + OBJ_REWARD[x['id']]
        rew = rew or ['add_political_power = 10']
        L.append('\t\tbypass_effect = { ' + ' '.join(rew) + ' }')
        L.append('\t\tcompletion_reward = { effect_tooltip = { ' + ' '.join(rew) + ' } }')
        L.append('\t\tai_will_do = { factor = 0 }')
    else:
        av = []
        if x['f']: av.append(f'date > {x["f"]}')
        if x['u']: av.append(f'date < {x["u"]}')
        if av: L.append('\t\tavailable = { ' + ' '.join(av) + ' }')
        if x['u']: L.append(f'\t\tbypass = {{ date > {x["u"]} }}')
        rew = force_effects(x) + EXTRA.get(x['id'], [])
        if not rew: rew = ['add_political_power = 25']
        L.append('\t\tcompletion_reward = {')
        for r in rew: L.append(f'\t\t\t{r}')
        L.append('\t\t}')
        L.append('\t\tai_will_do = { factor = %s }' % ('1' if x['alt'] else '10'))
    L.append('\t}')
    return '\n'.join(L)

def tree_file(key):
    t = TREES[key]
    out = ['focus_tree = {', f'\tid = {t["id"]}', '\tcountry = { factor = 0 }', '\tdefault = no', '\treset_on_civilwar = no',
           '\tinitial_show_position = { x = 0 y = 0 }']
    for p in t['shared']:
        out.append(f'\tshared_focus = {GID[ROOT[p]]}')
    for x in N:
        if tree_of(x) == key:
            x2 = dict(x); x2['x'] = x['x'] + CLICK_SHIFT[key] / 2.0
            out.append(focus_block(x2, key))
    out.append('}')
    return '\n'.join(out) + '\n'

def plans_file():
    out = ['# Objective plans for the Beria trees: never clicked, completed by bypass. Generated by to_game.py.']
    for x in N:
        k = tree_of(x)
        if k.startswith('plan'):
            out.append(focus_block(x, k, shared=True))
    return '\n'.join(out) + '\n'

EFFECTS = '''# The Four Forces (Beria's route). Generated by to_game.py.
# SOV_beria_mvd: MVD power 1 to 4. SOV_beria_army / _people / _party: irritation 0 (content) to 3; 2 or more counts as irritated.
SOV_beria_forces_init = {
	set_variable = { SOV_beria_mvd = 2 }
	set_variable = { SOV_beria_army = 1 }
	set_variable = { SOV_beria_people = 1 }
	set_variable = { SOV_beria_party = 1 }
}
'''
for v, lo, hi, up, down in (('mvd', 1, 4, 'up', 'down'), ('army', 0, 3, 'irritate', 'calm'), ('people', 0, 3, 'irritate', 'calm'), ('party', 0, 3, 'irritate', 'calm')):
    EFFECTS += f'''SOV_beria_{v}_{up} = {{
	custom_effect_tooltip = SOV_beria_{v}_{up}_tt
	add_to_variable = {{ SOV_beria_{v} = 1 }}
	clamp_variable = {{ var = SOV_beria_{v} min = {lo} max = {hi} }}
}}
SOV_beria_{v}_{down} = {{
	custom_effect_tooltip = SOV_beria_{v}_{down}_tt
	add_to_variable = {{ SOV_beria_{v} = -1 }}
	clamp_variable = {{ var = SOV_beria_{v} min = {lo} max = {hi} }}
}}
'''
EFFECTS += '''# At End State of Emergency and at the XXI Congress: two or more irritated forces bring Zhukov's coup.
SOV_beria_coup_check = {
	custom_effect_tooltip = SOV_beria_coup_check_tt
	hidden_effect = {
		if = {
			limit = { SOV_beria_two_irritated = yes }
			country_event = { id = sov_beria.2 days = 7 }
		}
	}
}
'''
TRIGGERS = '''# The Four Forces (Beria's route). Generated by to_game.py.
SOV_beria_two_irritated = {
	OR = {
		AND = { check_variable = { SOV_beria_army > 1 } check_variable = { SOV_beria_people > 1 } }
		AND = { check_variable = { SOV_beria_army > 1 } check_variable = { SOV_beria_party > 1 } }
		AND = { check_variable = { SOV_beria_people > 1 } check_variable = { SOV_beria_party > 1 } }
	}
}
'''
CATEGORY = '''SOV_beria_forces_category = {
	icon = generic_propaganda
	picture = GFX_decision_cat_generic_mefo_bills
	allowed = { original_tag = SOV }
	visible = { OR = { has_focus_tree = SOV_Beria_Struggle has_focus_tree = SOV_Beria_Union } }
}
'''
DECISIONS = '''SOV_beria_forces_category = {
	SOV_beria_analyze = {
		icon = generic_research
		cost = 10
		days_re_enable = 60
		complete_effect = { custom_effect_tooltip = SOV_beria_forces_status_tt }
		ai_will_do = { factor = 0 }
	}
	SOV_beria_fund_sons_projects = {
		icon = generic_research
		cost = 75
		visible = { NOT = { has_country_flag = SOV_beria_funded_sergo } }
		complete_effect = {
			set_country_flag = SOV_beria_funded_sergo
			increase_strategic_forces_policy = yes
			SOV_beria_army_irritate = yes
		}
		ai_will_do = { factor = 1 }
	}
}
'''
EVENTS = '''add_namespace = sov_beria
# Generated by to_game.py.

country_event = {	# Housing problems get worse
	id = sov_beria.1
	title = sov_beria.1.t
	desc = sov_beria.1.d
	picture = GFX_report_event_generic_factory
	is_triggered_only = yes
	option = { name = sov_beria.1.a SOV_beria_people_irritate = yes }
}

country_event = {	# Zhukov's coup
	id = sov_beria.2
	title = sov_beria.2.t
	desc = sov_beria.2.d
	picture = GFX_report_event_soviet_soldiers
	is_triggered_only = yes
	option = {
		name = sov_beria.2.a
		create_country_leader = { name = "Georgy Zhukov" picture = "Georgy_Zhukov_60s.dds" ideology = marxism_leninism }
		set_country_flag = SOV_zhukov_coup
		load_focus_tree = { tree = SOV_Zhukov_Coup keep_completed = no }
	}
}

country_event = {	# The XXI Congress: Beria's Union
	id = sov_beria.3
	title = sov_beria.3.t
	desc = sov_beria.3.d
	picture = GFX_report_event_soviet_purge_trial
	is_triggered_only = yes
	trigger = { NOT = { has_country_flag = SOV_zhukov_coup } }
	option = {
		name = sov_beria.3.a
		load_focus_tree = { tree = SOV_Beria_Union keep_completed = yes }
	}
}
'''

def loc():
    L = ['﻿l_english:', ' # Beria trees. Generated by to_game.py (names from the team outline; descriptions are draft text).']
    q = lambda s: s.replace('"', "'")
    for x in N:
        g = GID[x['id']]
        L.append(f' {g}:0 "{q(x["n"])}"')
        desc = ' '.join(s for s in x['fx'] if not s.startswith('Forces:')) or x['n']
        L.append(f' {g}_desc:0 "{q(desc)}"')
        if x['k'] == 'obj':
            for i, (t, _) in enumerate(COND.get(x['id'], [])):
                L.append(f' {g}_c{i}_tt:0 "{q(t)}"')
    for v, a, b in (('mvd', 'up', 'down'), ('army', 'irritate', 'calm'), ('people', 'irritate', 'calm'), ('party', 'irritate', 'calm')):
        name = {'mvd': 'MVD power', 'army': 'The Army', 'people': 'The People', 'party': 'The Party'}[v]
        L.append(f' SOV_beria_{v}_{a}_tt:0 "{name}: §R{"up" if v == "mvd" else "more irritated"}§! (now [?SOV_beria_{v}])"')
        L.append(f' SOV_beria_{v}_{b}_tt:0 "{name}: §G{"down" if v == "mvd" else "calmer"}§! (now [?SOV_beria_{v}])"')
    L += [' SOV_beria_republics_tt:0 "The republics gain at Russia\'s expense (§Yrussian_opinion§! falls)."',
          ' SOV_beria_struggle_begins_tt:0 "§YBeria\'s power struggle begins:§! the Four Forces open and the Beria tree loads."',
          ' soviet_leader_change.1.o.Beria:0 "Comrade Beria takes charge of the state"',
          ' SOV_beria_coup_check_tt:0 "§YThe Four Forces are checked.§! If two or more of the Army, the People and the Party are irritated (2 or more), §RZhukov takes power§!."',
          ' SOV_beria_forces_status_tt:0 "MVD power: [?SOV_beria_mvd] of 4\\nArmy irritation: [?SOV_beria_army] of 3\\nPeople irritation: [?SOV_beria_people] of 3\\nParty irritation: [?SOV_beria_party] of 3\\nTwo forces at 2 or more at a check means Zhukov\'s coup."',
          ' SOV_beria_forces_category:0 "The Four Forces"', ' SOV_beria_forces_category_desc:0 "Beria rules through the MVD. The Army, the People and the Party must not turn against him together."',
          ' SOV_beria_analyze:0 "Analyze the Four Forces"', ' SOV_beria_fund_sons_projects:0 "Fund Sergo\'s Projects"',
          ' sov_beria.1.t:0 "Housing Problems Got Worse"', ' sov_beria.1.d:0 "The emergency commission\'s figures are worse than feared: millions still live in barracks and dugouts, and the amnesty has crowded the cities."', ' sov_beria.1.a:0 "Something must be done."',
          ' sov_beria.2.t:0 "Zhukov\'s Coup"', ' sov_beria.2.d:0 "With the army, the people and the Party all turning against the Minister of Internal Affairs, Marshal Zhukov has moved troops into Moscow. Beria is under arrest."', ' sov_beria.2.a:0 "The Marshal takes charge."',
          ' sov_beria.3.t:0 "Beria\'s Union"', ' sov_beria.3.d:0 "The XXI Congress has confirmed the course of the last six years. The emergency is over; the Union Beria wanted begins."', ' sov_beria.3.a:0 "Forward."']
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
        toks = re.findall(r'"[^"]*"|[{}]|[^\s{}"]+(?:\s*[<>=]+\s*(?:"[^"]*"|[^\s{}"]+))?|[<>=]+', s)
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
    return '\n'.join(out) + '\n'

def w(rel, text, bom=False):
    if rel.endswith('.txt'): text = pretty(text)
    p = os.path.join(MOD, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='\n').write(text.lstrip('﻿') if bom else text)
    print('wrote', rel)

for key, t in TREES.items():
    w(f'common/national_focus/{t["file"]}', tree_file(key))
w('common/national_focus/SOV_Beria_Plans.txt', plans_file())
w('common/scripted_effects/SOV_Beria_Forces_Effects.txt', EFFECTS)
w('common/scripted_triggers/SOV_Beria_Forces_Triggers.txt', TRIGGERS)
w('common/decisions/categories/SOV_Beria_Forces_Category.txt', CATEGORY)
w('common/decisions/SOV_Beria_Forces.txt', DECISIONS)
w('events/SOV_Beria.txt', EVENTS)
w('localisation/english/SOV_Beria_l_english.yml', loc(), bom=True)
