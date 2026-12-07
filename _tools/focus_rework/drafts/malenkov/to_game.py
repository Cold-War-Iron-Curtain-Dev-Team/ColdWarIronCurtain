"""Write the Malenkov draft into game files.

Usage (from drafts/): python malenkov/to_game.py <mod folder>
Three trees: SOV_Malenkov_Union (1956-62, loaded by the Troika's XX Congress), SOV_Malenkov_Community (1962-77),
SOV_Malenkov_ESU (1977-88); SOV_Malenkov_Plans.txt (shared plans); effects, triggers, events, localisation.
SOV_Beria_Malenkov.txt stays on disk, unreachable.
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gamegen as gg

ns = gg.load('malenkov')
N = [x for x in ns['N'] if x['k'] in ('focus', 'obj')]
def tree_of(x):
    if x['k'] == 'obj': return 'plan_corp' if x['x'] < 10.5 else 'plan_joint'
    return 'union' if x['x'] < 49 else 'community' if x['x'] < 81 else 'esu'
TREES = {'union': ('SOV_Malenkov_Union', 'SOV_Malenkov_Union.txt'), 'community': ('SOV_Malenkov_Community', 'SOV_Malenkov_Community.txt'),
         'esu': ('SOV_Malenkov_ESU', 'SOV_Malenkov_ESU.txt')}
XOFF = {'plan_corp': 0, 'plan_joint': 0, 'union': 0, 'community': -28, 'esu': -60}
WORDS = [('Technocrats +1', 'SOV_ml_technocrats_up = yes'), ('Apparatus calmed', 'SOV_ml_technocrats_down = yes'),
         ('Apparatus irritated', 'add_stability = -0.01'), ('People content', 'add_stability = 0.01'), ('Food up', 'add_political_power = 15'),
         ('research up', 'add_political_power = 15'), ('Production efficiency', 'add_political_power = 15')]

class MlCfg(gg.Cfg):
    def word_effects(self, x):
        out = super().word_effects(x)
        for sign, num in re.findall(r'Integration ([+-])(\d+)', ' '.join(x['fx'])):
            out.append(f'set_temp_variable = {{ ml_d = {"-" if sign == "-" else ""}{num} }} SOV_ml_integration_change = yes')
        return out

OP = gg.OP
ANNEX = lambda tag: [f'set_country_flag = SOV_ml_rep_{tag}', f'if = {{ limit = {{ country_exists = {tag} }} annex_country = {{ target = {tag} transfer_troops = yes }} }}']
EXTRA = {
    'T0': ['custom_effect_tooltip = SOV_ml_mechanics_tt'], 'T2': ['add_political_power = -25'],
    'T5': ['custom_effect_tooltip = SOV_ml_crisis_tt'], 'T6a': ['add_stability = -0.03'],
    'C3': ['custom_effect_tooltip = SOV_ml_conglomerates_tt'], 'C4': ['increase_welfare_rate = yes'], 'C8': ['step_towards_market = yes'],
    'G1': ['add_stability = 0.02'], 'G3': ['add_political_power = 25'],
    'B1a': [OP('HUN', 'medium_increase')], 'B1b': ['army_experience = 10'], 'B2': [OP('POL', 'medium_increase')],
    'B6': ['set_global_flag = SOV_ml_community_founded', 'news_event = { id = sov_malenkov.3 days = 1 }'],
    'W1': ['add_political_power = 25'], 'W3': [OP('JAP', 'medium_increase')], 'W4': [OP('PRC', 'medium_increase')],
    'W5': [OP('FRA', 'small_increase'), OP('ENG', 'small_increase')], 'W6': ['country_event = { id = sov_malenkov.10 days = 1 }'],
    'W9': ['country_event = { id = sov_malenkov.11 days = 1 }'], 'W7': [OP('VIN', 'small_increase')], 'W8': [OP('WGR', 'small_increase')],
    'W10': [OP('JAP', 'small_increase'), OP('PRC', 'small_increase')],
    'P1': ['custom_effect_tooltip = SOV_ml_crisis_tt'], 'P2': ['step_towards_market = yes'],
    'A1': [OP('BUL', 'medium_increase'), 'set_country_flag = SOV_ml_bul_asked'], 'A2': [OP('MON', 'medium_increase')],
    'A7a': [OP('ROM', 'medium_decrease')], 'A8': ['country_event = { id = sov_malenkov.12 days = 1 }'], 'A9': [OP('YUG', 'medium_increase')],
    'V1': [OP('USA', 'small_increase')], 'V2': [OP('WGR', 'medium_increase')], 'V3': [OP('VIN', 'medium_increase')],
    'V5': [OP('USA', 'small_increase')], 'V8': [OP('PRC', 'medium_increase')],
    'U0': ['set_global_flag = SOV_ml_union_founded', 'news_event = { id = sov_malenkov.4 days = 1 }'],
    'R1': ANNEX('BUL'), 'R2x': ANNEX('DDR'), 'R3': ANNEX('CZE'), 'R4': ANNEX('HUN'), 'R5': ANNEX('MON'),
    'R6': ['country_event = { id = sov_malenkov.13 days = 1 }'], 'R7': ['country_event = { id = sov_malenkov.14 days = 1 }'],
    'R10': ['add_stability = 0.05'], 'K7': ['set_country_flag = SOV_ml_elections'],
    'Q2': ['add_political_power = 25'], 'Q3': ['add_to_variable = { computerization = 0.05 }'],
    'S3': ['country_event = { id = sov_malenkov.15 days = 1 }'], 'Z1': ['add_political_power = 10'],
    'Z3': [OP('PRC', 'medium_increase')], 'Z7': [OP('USA', 'medium_increase')],
}
TEC = ('Technocrats at -1 or above', 'check_variable = { SOV_ml_technocrats > -2 }')
ACC = lambda tag, name, i, op: (f'Integration above {i} and {name} likes the Union (opinion above {op})', f'check_variable = {{ SOV_ml_integration > {i} }} {tag} = {{ has_opinion = {{ target = SOV value > {op} }} }}')
AVAIL = {'T6a': TEC, 'P4a': TEC, 'B6': ('Integration above 24', 'check_variable = { SOV_ml_integration > 24 }'),
         'U0': ('Integration above 69', 'check_variable = { SOV_ml_integration > 69 }'),
         'R1': ACC('BUL', 'Bulgaria', 69, 49), 'R2x': ACC('DDR', 'the GDR', 79, 49), 'R3': ACC('CZE', 'Czechoslovakia', 79, 49),
         'R4': ACC('HUN', 'Hungary', 79, 49), 'R5': ACC('MON', 'Mongolia', 69, 24)}
OBJ_REWARD = {'AG': ['add_political_power = 25'], 'AC': ['increase_welfare_rate = yes'], 'AF': ['add_stability = 0.02'], 'AH': ['add_political_power = 25'],
              'AT': ['add_political_power = 25'], 'AZ': ['SOV_ml_technocrats_up = yes'],
              'BE': ['set_temp_variable = { ml_d = 5 } SOV_ml_integration_change = yes'], 'BI': ['set_temp_variable = { ml_d = 5 } SOV_ml_integration_change = yes'],
              'BS': ['set_temp_variable = { ml_d = 5 } SOV_ml_integration_change = yes'], 'BF': ['set_temp_variable = { ml_d = 5 } SOV_ml_integration_change = yes'],
              'BT': ['set_temp_variable = { ml_d = 5 } SOV_ml_integration_change = yes'], 'BZ': ['set_temp_variable = { ml_d = 20 } SOV_ml_integration_change = yes']}
F = lambda k: f'has_completed_focus = SOV_ml_{k.lower()}'
COND = {'A0': [], 'B0': [('The European Socialist Community founded', 'has_global_flag = SOV_ml_community_founded')],
    'AG': [('150 civilian factories', 'num_of_civilian_factories > 149')], 'AG1': [('One Family, One Car', F('C7'))],
    'AG2': [('20 synthetic refineries', 'synthetic_refinery > 19')], 'AC': [('Consumer Goods Shift', F('C4'))],
    'AC1': [('One Family, One Car', F('C7'))], 'AC2': [('180 civilian factories', 'num_of_civilian_factories > 179')],
    'AF': [('450 agro-industrial complexes', 'agri_industrial_complex > 449')], 'AF1': [('Red Family Farms', F('G5'))],
    'AF2': [('500 agro-industrial complexes', 'agri_industrial_complex > 499')], 'AH': [('900 infrastructure', 'infrastructure > 899')],
    'AH1': [('Welfare spending above 8', 'check_variable = { welfare_level_value > 8 }')], 'AH2': [('1,000 infrastructure', 'infrastructure > 999')],
    'AT': [('50 office parks', 'office_park > 49')], 'AT1': [('Computerization above 0.05', 'check_variable = { computerization > 0.05 }')],
    'AT2': [('80 office parks', 'office_park > 79')],
    'BE': [('Integration above 20', 'check_variable = { SOV_ml_integration > 20 }')], 'BE1': [('Integration above 35', 'check_variable = { SOV_ml_integration > 35 }'), ('Date 1964', 'date > 1964.1.1')],
    'BE2': [('Integration above 30', 'check_variable = { SOV_ml_integration > 30 }')], 'BI': [('Community Conglomerates', F('E6'))],
    'BI1': [('Integration above 40', 'check_variable = { SOV_ml_integration > 40 }'), ('Date 1964', 'date > 1964.1.1')], 'BI2': [('Hungarian Aviation', F('E8'))],
    'BS': [('Integration above 25', 'check_variable = { SOV_ml_integration > 25 }')], 'BS1': [('Purge Lysenko', F('G3'))],
    'BS2': [('Integration above 50', 'check_variable = { SOV_ml_integration > 50 }'), ('Date 1967', 'date > 1967.1.1')],
    'BF': [('The Bank for Economic Cooperation', F('E2'))], 'BF1': [('The Bank for Economic Cooperation', F('E2'))], 'BF2': [('The International Investment Bank', F('E5'))],
    'BT': [('Integration above 30', 'check_variable = { SOV_ml_integration > 30 }')], 'BT1': [('Freedom of Movement', F('E4'))],
    'BT2': [('Integration above 55', 'check_variable = { SOV_ml_integration > 55 }')],
}
for cap, p in (('AZ', 'A'), ('BZ', 'B')):
    kids = [x['id'] for x in N if x['k'] == 'obj' and x['id'][0] == p and len(x['id']) == 3 and x['id'][2].isdigit()]
    assert len(kids) == 10, kids
    COND[cap] = [('All ten objectives of the plan fulfilled', ' '.join(F(k) for k in kids))]
ICONS = [('Technocrat', 'GFX_Empower_the_Presidium'), ('Apparatus', 'GFX_Empower_the_Presidium'), ('Plenum', 'GFX_Focus_Congress_of_Soviets'),
         ('Party', 'GFX_Focus_Congress_of_Soviets'), ('Conglomerate', 'GFX_Communist_Heavy_Industry'), ('Corporat', 'GFX_Communist_Heavy_Industry'),
         ('Council', 'GFX_Communist_Heavy_Industry'), ('Union', 'GFX_Communist_Heavy_Industry'), ('Consumer', 'GFX_Develop_consumer_hubs'),
         ('Car', 'GFX_Develop_consumer_hubs'), ('Agricultur', 'GFX_Invest_in_Agriculture'), ('Farm', 'GFX_Invest_in_Agriculture'),
         ('Plots', 'GFX_Invest_in_Agriculture'), ('Fertilizer', 'GFX_Invest_in_Agriculture'), ('Lysenko', 'GFX_Invest_in_Agriculture'),
         ('Community', 'GFX_COMECON'), ('Comecon', 'GFX_COMECON'), ('Treaty', 'GFX_COMECON'), ('Republic', 'GFX_COMECON'), ('Ruble', 'GFX_COMECON'),
         ('Bank', 'GFX_COMECON'), ('Market', 'GFX_COMECON'), ('Accession', 'GFX_COMECON'), ('Détente', 'GFX_Launch_International_detente'),
         ('West', 'GFX_Launch_International_detente'), ('SALT', 'GFX_Launch_International_detente'), ('Helsinki', 'GFX_Launch_International_detente'),
         ('China', 'GFX_Renounce_Chinese_border_claims'), ('Chinese', 'GFX_Renounce_Chinese_border_claims'), ('Berlin', 'GFX_Dream_of_United_Germany'),
         ('Deutschemark', 'GFX_Dream_of_United_Germany'), ('Ostpolitik', 'GFX_Dream_of_United_Germany'), ('Space', 'GFX_SOV_accelerate_the_space_race'),
         ('Sputnik', 'GFX_SOV_accelerate_the_space_race'), ('Euratom', 'GFX_Participate_in_Euratom'), ('Election', 'GFX_Focus_Congress_of_Soviets'),
         ('Constitution', 'GFX_Focus_Congress_of_Soviets'), ('Housing', 'GFX_GDR_Plattenbau_Housing')]
def icon(x, key):
    for k, g in ICONS:
        if k.lower() in x['n'].lower(): return g
    return 'GFX_Communist_Heavy_Industry'

cfg = MlCfg(N, 'SOV_ml_', tree_of, XOFF, WORDS, EXTRA, OBJ_REWARD, COND, icon, AVAIL)

EFFECTS = '''# Malenkov's route. Generated by malenkov/to_game.py.
# SOV_ml_integration 0-100: how far the bloc is one economy and one polity. SOV_ml_technocrats -3..+3: technocrats against the apparatus.
SOV_ml_init = {
	set_variable = { SOV_ml_integration = 0 }
	set_variable = { SOV_ml_technocrats = 1 }
	set_country_flag = SOV_ml_route
}
SOV_ml_integration_change = {
	custom_effect_tooltip = SOV_ml_integration_change_tt
	add_to_variable = { SOV_ml_integration = ml_d }
	clamp_variable = { var = SOV_ml_integration min = 0 max = 100 }
}
SOV_ml_technocrats_up = {
	custom_effect_tooltip = SOV_ml_technocrats_up_tt
	add_to_variable = { SOV_ml_technocrats = 1 }
	clamp_variable = { var = SOV_ml_technocrats min = -3 max = 3 }
}
SOV_ml_technocrats_down = {
	custom_effect_tooltip = SOV_ml_technocrats_down_tt
	add_to_variable = { SOV_ml_technocrats = -1 }
	clamp_variable = { var = SOV_ml_technocrats min = -3 max = 3 }
}
'''
CAND = [('RUS', 'Nikolai Ryzhkov', None), ('BUL', 'Todor Zhivkov', 'SOV_ml_rep_BUL'), ('DDR', 'Erich Honecker', 'SOV_ml_rep_DDR'),
        ('CZE', 'Gustáv Husák', 'SOV_ml_rep_CZE'), ('HUN', 'János Kádár', 'SOV_ml_rep_HUN'), ('MON', 'Jambyn Batmönkh', 'SOV_ml_rep_MON'),
        ('POL', 'Wojciech Jaruzelski', 'SOV_ml_rep_POL'), ('ROM', 'Nicolae Ceaușescu', 'SOV_ml_rep_ROM')]
CHOICES = {
    10: ('The Berlin Question', 'West Berlin drains the GDR. Khrushchev would have issued an ultimatum.',
         [('Propose a free city.', 'add_political_power = 25'), ('No ultimatum: talk with the West.', 'if = { limit = { country_exists = USA } USA = { add_opinion_modifier = { target = SOV modifier = small_increase } } }')]),
    11: ('Missiles for Cuba?', 'Castro asks for protection. The marshals propose missiles.',
         [('No missiles: aid and advisers.', 'if = { limit = { country_exists = CUB } CUB = { add_opinion_modifier = { target = SOV modifier = small_increase } } }'),
          ('Send the missiles.', 'set_country_flag = SOV_ml_cuba_missiles add_named_threat = { threat = 5 name = SOV_ml_cuba }')]),
    12: ('Prague 1968', 'Dubček’s reforms go further than the Community treaty allows.',
         [('Reform is the Community’s business: tolerate it.', 'set_temp_variable = { ml_d = 5 } SOV_ml_integration_change = yes'),
          ('Community troops to Prague.', 'set_temp_variable = { ml_d = -10 } SOV_ml_integration_change = yes army_experience = 10')]),
    13: ('The Polish Question', 'Gdańsk is on strike and Solidarity speaks for ten million.',
         [('A Polish republic with free unions.', 'set_country_flag = SOV_ml_rep_POL if = { limit = { country_exists = POL } annex_country = { target = POL transfer_troops = yes } }', 'check_variable = { SOV_ml_integration > 84 }'),
          ('A negotiated association.', 'if = { limit = { country_exists = POL } POL = { add_opinion_modifier = { target = SOV modifier = medium_increase } } }'),
          ('Martial law.', 'set_global_flag = Solidarity_Crushed add_stability = -0.03')]),
    14: ('Ceaușescu’s Romania', 'Bucharest has kept its distance since 1964.',
         [('Annex Romania as a republic.', 'set_country_flag = SOV_ml_rep_ROM if = { limit = { country_exists = ROM } annex_country = { target = ROM transfer_troops = yes } }', 'check_variable = { SOV_ml_integration > 89 }'),
          ('Keep Romania associated.', 'add_political_power = 25'),
          ('Isolate Bucharest.', 'if = { limit = { country_exists = ROM } ROM = { add_opinion_modifier = { target = SOV modifier = large_decrease } } }')]),
    15: ('Chernobyl', 'Reactor four at Chernobyl has exploded.',
         [('Tell the Union and the world.', 'add_stability = -0.03 if = { limit = { country_exists = USA } USA = { add_opinion_modifier = { target = SOV modifier = small_increase } } }'),
          ('Cover it up.', 'add_stability = 0.01')]),
    30: ('The Union Elects a President', 'The Union votes for its president, as the constitution requires every five years.',
         [(f'{name} ({tag}) is elected.', f'create_country_leader = {{ name = "{name}" ideology = marxism_leninism }} country_event = {{ id = sov_malenkov.30 days = 1825 }}', f'has_country_flag = {flag}' if flag else None)
          for tag, name, flag in CAND]),
}
TIMED = '''country_event = {	# chapter 2: the Treaty of Moscow in force
	id = sov_malenkov.1
	hidden = yes
	trigger = { original_tag = SOV has_country_flag = SOV_ml_route has_completed_focus = SOV_ml_b6 date > 1962.03.24 NOT = { has_country_flag = SOV_ml_ch2 } }
	mean_time_to_happen = { days = 1 }
	immediate = { set_country_flag = SOV_ml_ch2 load_focus_tree = { tree = SOV_Malenkov_Community keep_completed = yes } }
}
country_event = {	# chapter 3: the Treaty of Union
	id = sov_malenkov.2
	hidden = yes
	trigger = { original_tag = SOV has_country_flag = SOV_ml_route has_completed_focus = SOV_ml_p6 date > 1977.10.06 NOT = { has_country_flag = SOV_ml_ch3 } }
	mean_time_to_happen = { days = 1 }
	immediate = { set_country_flag = SOV_ml_ch3 load_focus_tree = { tree = SOV_Malenkov_ESU keep_completed = yes } }
}
news_event = {
	id = sov_malenkov.3
	title = sov_malenkov.3.t
	desc = sov_malenkov.3.d
	picture = GFX_report_event_soviet_purge_trial
	major = yes
	show_major = { CWIC_news_regional = yes }
	is_triggered_only = yes
	option = { name = sov_malenkov.3.a }
}
news_event = {
	id = sov_malenkov.4
	title = sov_malenkov.4.t
	desc = sov_malenkov.4.d
	picture = GFX_report_event_soviet_purge_trial
	major = yes
	is_triggered_only = yes
	option = { name = sov_malenkov.4.a }
}
country_event = {	# Malenkov dies, 14 January 1988 (his real date)
	id = sov_malenkov.20
	hidden = yes
	trigger = { original_tag = SOV has_country_flag = SOV_ml_route NOT = { has_country_flag = SOV_ml_dead } date > 1988.01.13 }
	mean_time_to_happen = { days = 1 }
	fire_only_once = yes
	immediate = { set_country_flag = SOV_ml_dead if = { limit = { has_country_flag = SOV_ml_elections } country_event = sov_malenkov.30 } else = { create_country_leader = { name = "Nikolai Ryzhkov" ideology = marxism_leninism } } }
}
'''

if __name__ == '__main__':
    for key, (tid, fn) in TREES.items():
        gg.w(f'common/national_focus/{fn}', cfg.tree_text(tid, key, ['A0', 'B0']))
    gg.w('common/national_focus/SOV_Malenkov_Plans.txt', cfg.plans_text('# Malenkov objective plans. Generated by malenkov/to_game.py.'))
    gg.w('common/scripted_effects/SOV_Malenkov_Effects.txt', EFFECTS)
    ev, eloc = gg.choice_events('sov_malenkov', CHOICES)
    gg.w('events/SOV_Malenkov.txt', ev + '\n' + TIMED)
    loc = ['﻿l_english:', ' # Malenkov trees. Generated by malenkov/to_game.py.'] + cfg.loc_lines() + eloc + [
        ' sov_malenkov.3.t:0 "The Treaty of Moscow"', ' sov_malenkov.3.d:0 "Seven socialist states have founded the European Socialist Community in Moscow, one year after the Treaty of Rome."', ' sov_malenkov.3.a:0 "Two communities in Europe."',
        ' sov_malenkov.4.t:0 "The European Socialist Union"', ' sov_malenkov.4.d:0 "The Treaty of Union is in force: the Community becomes one state, and its members vote to become union republics."', ' sov_malenkov.4.a:0 "A new state in Europe."',
        ' SOV_ml_mechanics_tt:0 "§YIntegration§! ([?SOV_ml_integration] of 100) gates the Treaty of Moscow (25), the Treaty of Union (70) and each accession. §YTechnocrats against the Apparatus§! ([?SOV_ml_technocrats], from -3 to +3) is read when the apparatus strikes in June 1957 and October 1964."',
        ' SOV_ml_crisis_tt:0 "If the §YTechnocrats§! are below -1, Malenkov can only compromise."',
        ' SOV_ml_integration_change_tt:0 "§YIntegration§! changes by [?ml_d] (now [?SOV_ml_integration] of 100)"',
        ' SOV_ml_technocrats_up_tt:0 "§YTechnocrats§! +1 (now [?SOV_ml_technocrats])"', ' SOV_ml_technocrats_down_tt:0 "§YTechnocrats§! -1, the apparatus is bought off (now [?SOV_ml_technocrats])"',
        ' SOV_ml_conglomerates_tt:0 "Opens the conglomerate objectives."']
    gg.w('localisation/english/SOV_Malenkov_l_english.yml', '\n'.join(loc) + '\n', bom=True)
