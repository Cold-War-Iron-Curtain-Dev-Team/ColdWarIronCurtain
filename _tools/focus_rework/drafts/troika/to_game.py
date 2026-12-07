"""Write the Troika draft into game files.

Usage (from drafts/): python troika/to_game.py <mod folder>
Writes SOV_Troika_Tree.txt (tree SOV_Troika_Tree), SOV_Troika_Plans.txt, SOV_Troika_Effects.txt, events/SOV_Troika_Tree.txt and
localisation. Loaded by soviet_leader_change.1 (Troika option). The old SOV_Troika.txt stays on disk, unreachable.
The XX Congress (sov_troika.20) loads SOV_Khruschev (Pospelov) or SOV_Malenkov_Union (Shatalin).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gamegen as gg

ns = gg.load('troika')
N = [x for x in ns['N'] if x['k'] in ('focus', 'obj')]
tree_of = lambda x: ('plan_course' if x['x'] < 10.5 else 'plan_arsenal') if x['k'] == 'obj' else 'main'
WORDS = [("Khrushchev's faction gains a seat", 'SOV_tk_khr_up = yes'), ("Malenkov's faction gains a seat", 'SOV_tk_mal_up = yes'),
         ("Khrushchev's faction loses a seat", 'SOV_tk_khr_down = yes'), ("Malenkov's faction loses a seat", 'SOV_tk_mal_down = yes'),
         ("Beria's faction loses its seats", 'set_variable = { SOV_tk_ber = 0 }'), ('Party content', 'add_political_power = 25'),
         ('Party irritated', 'add_political_power = -25'), ('stability up', 'add_stability = 0.02')]
OP = gg.OP
EXTRA = {
    'T0': ['custom_effect_tooltip = SOV_tk_seats_tt'],
    'BAr': ['news_event = { id = Beria_Arriest.1 days = 1 }', 'set_country_flag = SOV_tk_beria_arrested'],
    'BT': ['country_event = { id = SOV_STL.13 days = 1 }'], 'BC': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_MGB_ongoing_Purge'],
    'T3': ['country_event = { id = SOV_STL.1 days = 1 }'], 'T4': ['country_event = { id = SOV_STL.5 days = 1 }'],
    'T6': ['SOV_sotu_add_SOV_Cancelled_Stalin_Projects = yes'],
    'T9': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_KGB'], 'T10': ['SOV_clear_security_spirit = yes', 'add_ideas = SOV_KGB_Improved'],
    'T11': ['country_event = { id = sov_troika.10 days = 1 }'],
    'K3': ['if = { limit = { country_exists = UKR } UKR = { add_state_core = 137 } }', 'add_to_variable = { ukrainian_opinion = 5 }'],
    'K4a': ['unlock_decision_category_tooltip = Khrushchev_Plan_Decisions'], 'K4b': ['unlock_decision_category_tooltip = Malenkov_Plan_Decisions'],
    'K6': ['add_to_variable = { Soviet_Agriculture_farmBonus = 0.025 }'],
    'K10': ['unlock_decision_tooltip = SOV_Eliminate_Excesses_in_design_and_construction_decision'],
    'K8': ['country_event = { id = SOV_STL.17 days = 1 }', 'set_country_flag = SOV_tk_pospelov'],
    'M7': ['unlock_decision_tooltip = SOV_Discuss_Construction_Simplification_and_Introduction_of_Prefab_Buildings'],
    'M5': ['SOV_clear_political_spirit = yes', 'add_ideas = SOV_Party_Privileges_Cut'],
    'M6': ['SOV_clear_political_spirit = yes', 'add_ideas = SOV_Condemnetion_of_Bureaucratism_and_Corruption'],
    'M9': ['country_event = { id = SOV_STL.16 days = 1 }', 'set_country_flag = SOV_tk_shatalin'],
    'M2': ['increase_welfare_rate = yes'], 'M3': ['increase_welfare_rate = yes'],
    'S1': ['country_event = { id = sov_troika.1 days = 1 }'], 'S2': ['country_event = { id = sov_troika.2 days = 1 }'],
    'S3': ['country_event = { id = sov_troika.3 days = 1 }'], 'S4': ['country_event = { id = sov_troika.4 days = 1 }'],
    'S5': ['country_event = { id = sov_troika.5 days = 1 }'], 'S7': ['country_event = { id = sov_troika.6 days = 1 }'],
    'G1': ['country_event = { id = sov_troika.7 days = 1 }'], 'G5': ['set_global_flag = SOV_tk_warsaw_treaty'],
    'F2': ['news_event = { id = SOV_STL.7 days = 1 }', OP('PRC', 'medium_increase')], 'F4': [OP('PRC', 'small_increase')],
    'Y1': ['every_country = { limit = { is_in_faction_with = SOV } country_event = SOV_STL.2 }'],
    'Y2': [OP('YUG', 'small_increase')], 'Y3': [OP('HUN', 'small_increase')], 'Y4': ['news_event = { id = SOV_STL.8 days = 1 }', OP('YUG', 'medium_increase')],
    'G7': ['news_event = { id = SOV_STL.9 days = 1 }', OP('WGR', 'small_increase')], 'G6': [OP('FIN', 'medium_increase')],
    'F6': [OP('JAP', 'small_increase')], 'F5': [OP('RAJ', 'medium_increase')],
}
KW = ('Khrushchev won the January 1955 plenum', 'has_country_flag = SOV_tk_khrushchev_won')
MH = ('Malenkov held the premiership at the January 1955 plenum', 'has_country_flag = SOV_tk_malenkov_held')
AVAIL = {'K7': KW, 'K8': KW, 'M8': MH, 'M9': MH}
OBJ_REWARD = {'AC': ['increase_welfare_rate = yes'], 'AF': ['add_stability = 0.02'], 'AH': ['add_stability = 0.02'], 'AE': ['add_political_power = 25'],
              'AT': ['add_political_power = 25'], 'BN': ['add_political_power = 25'], 'BL': ['air_experience = 10'], 'BR': ['add_political_power = 25'],
              'BA': ['army_experience = 10'], 'BF': ['navy_experience = 10'], 'AZ': ['SOV_tk_mal_up = yes'], 'BZ': ['army_experience = 25']}
F = lambda k: f'has_completed_focus = SOV_tk_{k.lower()}'
COND = {'A0': [], 'B0': [],
    'AC': [('95 civilian factories', 'num_of_civilian_factories > 94')], 'AC1': [('110 civilian factories', 'num_of_civilian_factories > 109')],
    'AC2': [('Consumer Goods before Steel', F('M3'))], 'AF': [('150 agro-industrial complexes', 'agri_industrial_complex > 149')],
    'AF1': [('The Virgin Lands', F('K4a'))], 'AF2': [('Raise Kolkhoz Purchase Prices', F('M4'))],
    'AH': [('Welfare spending above 6', 'check_variable = { welfare_level_value > 6 }')], 'AH1': [('Prefabricated Housing or the construction reform', f'OR = {{ {F("M7")} {F("K10")} }}')],
    'AH2': [('Welfare spending above 8', 'check_variable = { welfare_level_value > 8 }')], 'AE': [('90 fossil-fuel power plants', 'fossil_fuel_powerplant > 89')],
    'AE1': [('10 renewable power plants', 'renewable_powerplant > 9')], 'AE2': [('1 nuclear power plant', 'nuclear_powerplant > 0')],
    'AT': [('The Geneva Summit', F('G8'))], 'AT1': [('Relations with Bonn', F('G7'))], 'AT2': [('India, Burma and Afghanistan', F('F5'))],
    'BN': [('10 nuclear weapons', 'num_of_nukes > 9')], 'BN1': [('20 nuclear weapons', 'num_of_nukes > 19')], 'BN2': [('50 nuclear weapons', 'num_of_nukes > 49')],
    'BL': [('100 strategic bombers', 'has_equipment = { strat_bomber_equipment > 99 }')], 'BL1': [('200 strategic bombers', 'has_equipment = { strat_bomber_equipment > 199 }')],
    'BL2': [('300 strategic bombers', 'has_equipment = { strat_bomber_equipment > 299 }')], 'BR': [('Sputnik-era rocketry: date 1955', 'date > 1955.1.1')],
    'BR1': [('Date 1955.6', 'date > 1955.6.1')], 'BR2': [('Date 1956', 'date > 1956.1.1')],
    'BA': [('2,000 main battle tanks', 'has_equipment = { mbt_equipment > 1999 }')], 'BA1': [('50,000 infantry weapons', 'has_equipment = { infantry_equipment > 49999 }')],
    'BA2': [('At most 175 divisions', 'NOT = { has_army_size = { size > 175 } }')], 'BF': [('100 submarines', 'has_navy_size = { size > 99 type = submarine }')],
    'BF1': [('40 surface combatants', 'has_navy_size = { size > 39 type = screen_ship }')], 'BF2': [('140 submarines', 'has_navy_size = { size > 139 type = submarine }')],
}
for cap, p in (('AZ', 'A'), ('BZ', 'B')):
    kids = [x['id'] for x in N if x['k'] == 'obj' and x['id'][0] == p and len(x['id']) == 3 and x['id'][2].isdigit()]
    assert len(kids) == 10, kids
    COND[cap] = [('All ten objectives of the plan fulfilled', ' '.join(F(k) for k in kids))]
ICONS = [('Beria', 'GFX_Beria_Execution_Goal'), ('KGB', 'GFX_Apoint_Merkolouv_as_head_of_the_MVD'), ('Stalin', 'GFX_Destalinization'),
         ('Cult', 'GFX_Destalinization'), ('Victims', 'GFX_Destalinization'), ('Plenum', 'GFX_Focus_Congress_of_Soviets'), ('Commission', 'GFX_Focus_Congress_of_Soviets'),
         ('Bulganin', 'GFX_Empower_the_Presidium'), ('Court', 'GFX_Empower_the_Presidium'), ('Presidium', 'GFX_Empower_the_Presidium'), ('Camp', 'GFX_Empower_the_Presidium'),
         ('Virgin', 'GFX_Invest_in_Agriculture'), ('Kolkhoz', 'GFX_Invest_in_Agriculture'), ('Agricultur', 'GFX_Invest_in_Agriculture'),
         ('Housing', 'GFX_GDR_Plattenbau_Housing'), ('Construction', 'GFX_GDR_Plattenbau_Housing'), ('Consumer', 'GFX_Develop_consumer_hubs'),
         ('China', 'GFX_Renounce_Chinese_border_claims'), ('Port Arthur', 'GFX_Renounce_Chinese_border_claims'), ('Korea', 'GFX_Indochina_Peace'),
         ('Geneva', 'GFX_Launch_International_detente'), ('Bonn', 'GFX_Dream_of_United_Germany'), ('Berlin', 'GFX_Dream_of_United_Germany'),
         ('Uprising', 'GFX_Dream_of_United_Germany'), ('Reparations', 'GFX_Dream_of_United_Germany'), ('Warsaw', 'GFX_COMECON'), ('Comecon', 'GFX_COMECON'),
         ('Tito', 'GFX_COMECON'), ('Belgrade', 'GFX_COMECON'), ('Nagy', 'GFX_COMECON'), ('Bloc', 'GFX_COMECON'), ('Zhukov', 'GFX_Appoint_Zhukov_to_the_Defense_Ministry'),
         ('Defence', 'GFX_Appoint_Zhukov_to_the_Defense_Ministry'), ('Crimea', 'GFX_Restart_the_Korenizatsiya')]
def icon(x, key):
    for k, g in ICONS:
        if k.lower() in x['n'].lower(): return g
    return {'main': 'GFX_Empower_the_Presidium', 'plan_course': 'GFX_Develop_consumer_hubs', 'plan_arsenal': 'GFX_SOV_Round_Up_The_Armed_Forces'}[key]

cfg = gg.Cfg(N, 'SOV_tk_', tree_of, {'main': 0, 'plan_course': 0, 'plan_arsenal': 0}, WORDS, EXTRA, OBJ_REWARD, COND, icon, AVAIL)

EFFECTS = '''# The Troika route. Generated by troika/to_game.py.
# Seats per faction, copied from the Stalin Presidium count at Stalin's death (SOV_succession_count_seats).
SOV_tk_init = {
	SOV_succession_count_seats = yes
	set_variable = { SOV_tk_mal = SOV_succ_seats_2 }
	set_variable = { SOV_tk_ber = SOV_succ_seats_3 }
	set_variable = { SOV_tk_khr = SOV_succ_seats_4 }
	set_country_flag = SOV_tk_route
}
SOV_tk_khr_up = { custom_effect_tooltip = SOV_tk_khr_up_tt add_to_variable = { SOV_tk_khr = 1 } }
SOV_tk_khr_down = { custom_effect_tooltip = SOV_tk_khr_down_tt add_to_variable = { SOV_tk_khr = -1 } clamp_variable = { var = SOV_tk_khr min = 0 } }
SOV_tk_mal_up = { custom_effect_tooltip = SOV_tk_mal_up_tt add_to_variable = { SOV_tk_mal = 1 } }
SOV_tk_mal_down = { custom_effect_tooltip = SOV_tk_mal_down_tt add_to_variable = { SOV_tk_mal = -1 } clamp_variable = { var = SOV_tk_mal min = 0 } }
'''
SWING = lambda name: [(f'{name} sides with Khrushchev.', 'SOV_tk_khr_up = yes'), (f'{name} sides with Malenkov.', 'SOV_tk_mal_up = yes')]
CHOICES = {
    1: ('Courting Molotov', 'Molotov wants no reconciliation with Tito and a say in foreign policy. Whoever promises it gets his vote.', SWING('Molotov')),
    2: ('Courting Kaganovich', 'Kaganovich wants heavy industry and his railways funded.', SWING('Kaganovich')),
    3: ('Courting Mikoyan', 'Mikoyan wants trade and consumer goods.', SWING('Mikoyan')),
    4: ('Courting Voroshilov', 'The head of state is old and vain, and his vote counts.', SWING('Voroshilov')),
    5: ('The Malenkov-Bulganin Question', 'Bulganin has worked with Malenkov for years. Can he be pried away?', SWING('Bulganin')),
    6: ('Courting Bulganin', 'Bulganin will be premier under whoever wins.', SWING('Bulganin')),
    7: ('The June Uprising', 'Workers in East Berlin are on strike and in the streets.',
        [('Send in the tanks.', 'add_political_power = 25 if = { limit = { country_exists = DDR } DDR = { add_stability = 0.05 } }'),
         ('Order the SED to make concessions.', 'if = { limit = { country_exists = DDR } DDR = { add_opinion_modifier = { target = SOV modifier = medium_increase } } }')]),
    10: ('The January Plenum', 'The Central Committee meets to judge the New Course. The count in the Presidium decides.',
         [('Malenkov resigns as premier; Bulganin replaces him.', 'set_country_flag = SOV_tk_khrushchev_won SOV_clear_political_spirit = yes add_ideas = SOV_Malenkov_Resignation create_country_leader = { name = "Nikita Khrushchev" desc = "pol_desc_khrushchev" picture = "Nikita_Khrushchev_50s.dds" ideology = marxism_leninism }',
           'check_variable = { var = SOV_tk_khr value = SOV_tk_mal compare = greater_than }'),
          ('Malenkov holds the premiership.', 'set_country_flag = SOV_tk_malenkov_held', 'NOT = { check_variable = { var = SOV_tk_khr value = SOV_tk_mal compare = greater_than } }')]),
}
XX = '''country_event = {	# the XX Congress, 14 Feb 1956
	id = sov_troika.20
	hidden = yes
	trigger = { original_tag = SOV has_country_flag = SOV_tk_route NOT = { has_global_flag = Twentieth_Congress_of_the_CPSU } date > 1956.02.13 OR = { has_country_flag = SOV_tk_pospelov has_country_flag = SOV_tk_shatalin } }
	mean_time_to_happen = { days = 1 }
	fire_only_once = yes
	immediate = {
		set_global_flag = Twentieth_Congress_of_the_CPSU
		if = {
			limit = { has_country_flag = SOV_tk_pospelov }
			country_event = cpsu.20
			load_focus_tree = { tree = SOV_Khruschev keep_completed = yes }
			set_global_flag = gensec_khrushev
			gensec_khrushev_super_event = yes
			remove_ideas = Suchyi_voyny
			complete_national_focus = SOV_khrushchevs_struggle_for_power
			country_event = { id = soviet_leader_change.5 days = 490 }
		}
		else = {
			country_event = CPSU20.2
			remove_ideas = Suchyi_voyny
			SOV_ml_init = yes
			load_focus_tree = { tree = SOV_Malenkov_Union keep_completed = no }
		}
		PRC = { complete_national_focus = PRC_50s_The_Twentieth_Congress_of_CPSU }
	}
}
'''

if __name__ == '__main__':
    gg.w('common/national_focus/SOV_Troika_Tree.txt', cfg.tree_text('SOV_Troika_Tree', 'main', ['A0', 'B0']))
    gg.w('common/national_focus/SOV_Troika_Plans.txt', cfg.plans_text('# Troika objective plans. Generated by troika/to_game.py.'))
    gg.w('common/scripted_effects/SOV_Troika_Effects.txt', EFFECTS)
    ev, eloc = gg.choice_events('sov_troika', CHOICES)
    gg.w('events/SOV_Troika_Tree.txt', ev + '\n' + XX)
    loc = ['﻿l_english:', ' # Troika tree. Generated by troika/to_game.py.'] + cfg.loc_lines() + eloc + [
        ' SOV_tk_seats_tt:0 "§YPresidium seats§! carry over from Stalin\'s death: Khrushchev [?SOV_tk_khr], Malenkov [?SOV_tk_mal], Beria [?SOV_tk_ber]. The January 1955 plenum reads them."',
        ' SOV_tk_khr_up_tt:0 "§YKhrushchev\'s faction§! gains a Presidium seat"', ' SOV_tk_khr_down_tt:0 "§YKhrushchev\'s faction§! loses a Presidium seat"',
        ' SOV_tk_mal_up_tt:0 "§YMalenkov\'s faction§! gains a Presidium seat"', ' SOV_tk_mal_down_tt:0 "§YMalenkov\'s faction§! loses a Presidium seat"']
    gg.w('localisation/english/SOV_Troika_Tree_l_english.yml', '\n'.join(loc) + '\n', bom=True)
