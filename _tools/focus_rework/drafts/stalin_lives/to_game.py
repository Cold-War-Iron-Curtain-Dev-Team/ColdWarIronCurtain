"""Write the Stalin-lives draft, version 3 (1953-1956), into game files. Usage (from drafts/): python stalin_lives/to_game.py <mod folder>

- Focuses (SOV_Stalin_Lives_Tree): direction only. Each branch grows a national spirit (three tiers, two variants where the
  branch forks); every other focus does something concrete: factories, farms, railways, research bonuses, Stalin's favour.
- Decisions (three categories): the trials and purges, the great projects, the population transfers (their effects copied from
  the old SOV_Stalin_Lives.txt focuses), and the arms deals abroad.
- Events: East Berlin, the Korean armistice, the H-bomb, Geneva, Abakumov, the Warsaw Treaty on their real dates.
- Icons: rich.pick_icon, no repeats.
The XX Congress (sov_stalin_lives.20) hands over to the favourite: Kaganovich, Malenkov or Khrushchev.
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gamegen as gg, kit, rich

MOD = sys.argv[1]
ns = gg.load('stalin_lives')
N = [x for x in ns['N'] if x['k'] == 'focus']
SOTU = kit.SOTU
STATE = lambda core, eff, k=1: ' '.join(f'random_owned_controlled_state = {{ limit = {{ is_core_of = {core} free_building_slots = {{ building = industrial_complex size > 0 include_locked = yes }} }} {eff} }}' for _ in range(k))
BUILD = lambda core, typ, k=1: STATE(core, f'add_building_construction = {{ type = {typ} level = 1 instant_build = yes }}', k)
TECH = lambda cat, uses=1: f'add_tech_bonus = {{ bonus = 0.5 uses = {uses} category = {cat} }}'
OP = gg.OP

# ---------------- the one national spirit ----------------
S = {}
S['last'] = rich.Spirit('SOV_sl_last', 'Stalin\'s Last Years', 'socialist_utopia', [{'political_power_factor': 0.1, 'stability_factor': -0.05}],
                        'The old man suspects everyone. His heirs court him and watch each other.')
LAST = S['last']

# ---------------- the Presidium (SOV_Stalin_presidium_effects.txt) ----------------
def P(*ops, tt=None):
    """ops: ('in', char, seat) appoint, ('out', char) dismiss, ('seat', seat) new seat, ('drop', seat) abolish seat, ('side', char, faction)."""
    out = []
    for o in ops:
        if o[0] == 'in': out.append(f'set_temp_variable = {{ pres_char = SOV_pres_char_id_{o[1]} }} set_temp_variable = {{ pres_min = SOV_pres_min_id_{o[2]} }} SOV_pres_appoint = yes')
        elif o[0] == 'out': out.append(f'set_temp_variable = {{ pres_char = SOV_pres_char_id_{o[1]} }} SOV_pres_dismiss = yes')
        elif o[0] == 'seat': out.append(f'set_temp_variable = {{ pres_min = SOV_pres_min_id_{o[1]} }} SOV_pres_add_seat = yes')
        elif o[0] == 'drop': out.append(f'set_temp_variable = {{ pres_min = SOV_pres_min_id_{o[1]} }} SOV_pres_remove_seat = yes')
        elif o[0] == 'side': out.append(f'set_variable = {{ SOV_pres_{o[1]}_faction = {o[2]} }}')
    return (f'custom_effect_tooltip = {tt} ' if tt else '') + 'hidden_effect = { ' + ' '.join(out) + ' }'
PTT = {}   # tooltip key -> text
def PT(key, text, *ops): PTT[key] = text; return P(*ops, tt=key)
REL = lambda who, d: f'add_to_variable = {{ SOV_pres_{who}_relation = {d} }} clamp_variable = {{ var = SOV_pres_{who}_relation min = -100 max = 100 }}'
FAVOURED = 'SOV_sl_fav'   # faction Stalin favours: 1 old guard, 2 Malenkov, 4 Khrushchev
COUNT = 'SOV_succession_count_seats = yes custom_effect_tooltip = SOV_sl_count_tt'
DIV = lambda name, tmpl, xp=0.5: f'capital_scope = {{ create_unit = {{ division = "name = \\"{name}\\" division_template = \\"{tmpl}\\" start_experience_factor = {xp} start_equipment_factor = 1" owner = SOV }} }}'
ON_BORDER = lambda tag, eff, k=1: ' '.join(f'random_owned_controlled_state = {{ limit = {{ any_neighbor_state = {{ is_owned_by = {tag} }} }} {eff} }}' for _ in range(k))
CAMP = 'POL CZE HUN ROM BUL DDR ALB MON'.split()

R = {   # concrete rewards for every focus
    'A0': [LAST.add(), 'if = { limit = { NOT = { has_country_flag = SOV_pres_initialized } } SOV_pres_init = yes }', 'set_country_flag = SOV_sl_court_open', COUNT],
    'A1': [PT('SOV_sl_a1_tt', 'Saburov is removed from Gosplan: Malenkov\'s faction loses a seat.', ('out', 'saburov')), REL('malenkov', -15), 'set_country_flag = SOV_sl_golubtsova_open'],
    'A2': [PT('SOV_sl_a2_tt', 'Suslov becomes Second Secretary (a new seat); Shepilov, Khrushchev\'s man, takes Ideology: Khrushchev\'s faction gains a seat.',
              ('seat', 'second_secretary'), ('in', 'suslov', 'second_secretary'), ('in', 'shepilov', 'ideology')), 'add_political_power = 50'],
    'A3': [PT('SOV_sl_a3_tt', 'Kosygin becomes Deputy Premier (a new seat); Pervukhin takes Light Industry: Malenkov\'s faction gains a seat.',
              ('seat', 'deputy_premier'), ('in', 'kosygin', 'deputy_premier'), ('in', 'pervukhin', 'light_industry')), SOTU('production_factory_efficiency_gain_factor', 0.05)],
    'A4': [PT('SOV_sl_a4_tt', 'Zhukov takes a new War Ministry seat and sides with Khrushchev: Khrushchev\'s faction gains a seat.',
              ('seat', 'war'), ('in', 'zhukov', 'war'), ('side', 'zhukov', 4)), DIV('1-ya Gvardeyskaya Strelkovaya Diviziya', 'Gvardeyskaya Strelkovaya Diviziya'),
           DIV('2-ya Gvardeyskaya Strelkovaya Diviziya', 'Gvardeyskaya Strelkovaya Diviziya'), 'army_experience = 50'],
    'A5a': [f'set_variable = {{ {FAVOURED} = 1 }}', PT('SOV_sl_a5a_tt', 'Bulganin goes over to the old guard: Khrushchev\'s faction loses a seat, the old guard gains one.', ('side', 'bulganin', 1)), REL('kaganovich', 25)],
    'A5b': [f'set_variable = {{ {FAVOURED} = 2 }}', PT('SOV_sl_a5b_tt', 'Gromyko enters as First Deputy Premier (a new seat): Malenkov\'s faction gains a seat.',
               ('seat', 'first_deputy'), ('in', 'gromyko', 'first_deputy')), REL('malenkov', 25)],
    'A5c': [f'set_variable = {{ {FAVOURED} = 4 }}', PT('SOV_sl_a5c_tt', 'Mikoyan changes sides: Malenkov\'s faction loses a seat, Khrushchev\'s gains one.', ('side', 'mikoyan', 4)), REL('khrushchev', 25)],
    'A6': [PT('SOV_sl_a6_tt', 'Shelepin enters on a new security seat as Khrushchev\'s man: Khrushchev\'s faction gains a seat.',
              ('seat', 'dep_security'), ('in', 'shelepin', 'dep_security'), ('side', 'shelepin', 4)), SOTU('political_power_factor', 0.05)],
    'A7': [PT('SOV_sl_a7_tt', 'The Bureau replaces the full Presidium: Andreyev and the Kolkhoz seat go (the old guard loses a seat).', ('out', 'andreyev'), ('drop', 'kolkhoz')), 'add_political_power = 75'],
    'A8': ['custom_effect_tooltip = SOV_sl_a8_tt', f'set_variable = {{ SOV_pres_voroshilov_faction = {FAVOURED} }}', 'add_stability = 0.05'],
    'A9': [f'remove_ideas = {LAST.key(0)}', COUNT, 'news_event = { id = Stalin.1 days = 1 }'],
    'A10': [COUNT, 'country_event = { id = sov_stalin_lives.20 days = 1 }'],
    'B0': ['set_country_flag = SOV_sl_projects_open', BUILD('SOV', 'industrial_complex')],
    'B1': [BUILD('SOV', 'arms_factory', 3), REL('malenkov', -20)],
    'B2': [PT('SOV_sl_b2_tt', 'Pervukhin chairs Gosplan (Saburov is removed if he still holds it): Malenkov\'s faction keeps the seat.', ('in', 'pervukhin', 'gosplan')),
           SOTU('planning_speed', 0.1), 'set_country_flag = SOV_sl_plan6', 'custom_effect_tooltip = SOV_sl_carry_plan_tt'],
    'B3': [BUILD('KAZ', 'agri_industrial_complex', 3), 'set_country_flag = SOV_sl_virgin', 'custom_effect_tooltip = SOV_sl_carry_virgin_tt'],
    'B4': [STATE('SOV', 'add_building_construction = { type = infrastructure level = 1 instant_build = yes }', 4), REL('kaganovich', 20)],
    'B5a': [BUILD('SOV', 'industrial_complex', 2), 'add_stability = -0.05', 'add_ideas = Suchyi_voyny'],
    'B5b': ['add_manpower = 150000', 'add_stability = 0.05', 'set_country_flag = SOV_sl_amnesty', 'custom_effect_tooltip = SOV_sl_carry_amnesty_tt'],
    'B6': [BUILD('SOV', 'industrial_complex', 2), TECH('industry')],
    'B7': [STATE('SOV', 'add_resource = { type = steel amount = 8 }', 2), BUILD('SOV', 'arms_factory')],
    'B8': ['add_stability = 0.03', 'set_country_flag = SOV_sl_plan6', 'custom_effect_tooltip = SOV_sl_carry_plan_tt'],
    'B9': [BUILD('SOV', 'renewable_powerplant'), BUILD('SOV', 'fossil_fuel_powerplant'), TECH('energy')],
    'C0': ['set_country_flag = SOV_sl_transfers_open', 'add_political_power = 50'],
    'C1a': ['set_country_flag = SOV_sl_harsh', 'add_stability = -0.03'], 'C1b': ['set_country_flag = SOV_sl_lenient'] + kit.infer('Republic opinions up'),
    'C2': ['add_to_variable = { russian_opinion = 10 }', REL('kaganovich', 10)] + kit.infer('Republic opinions down'),
    'C3': ['add_political_power = 75', 'set_country_flag = SOV_sl_caucasus_open'],
    'C4': ['set_country_flag = SOV_sl_kazakh_open', BUILD('KAZ', 'agri_industrial_complex', 2)],
    'C5': ['add_stability = 0.03'] + kit.infer('Republic opinions down'),
    'C6': ['if = { limit = { check_variable = { SOV_sl_transfers > 4 } } add_stability = 0.10 } else = { add_stability = 0.03 }'],
    'D0': [PT('SOV_sl_d0_tt', 'Kruglov, Beria\'s man, is removed: the MVD seat stands empty.', ('out', 'kruglov')), 'set_country_flag = SOV_sl_trial14_open'],
    'D1': [PT('SOV_sl_d1_tt', 'Abakumov goes and the MGB seat is abolished; Ignatiev takes the MVD for the old guard.', ('out', 'abakumov'), ('drop', 'mgb'), ('in', 'ignatiev', 'mvd')), 'add_command_power = 25'],
    'D2': ['add_stability = -0.03', 'add_political_power = 100'],
    'D3': [DIV('MVD Pogranichnaya Diviziya 1', 'Strelkovaya Diviziya', 0.3), DIV('MVD Pogranichnaya Diviziya 2', 'Strelkovaya Diviziya', 0.3), DIV('MVD Pogranichnaya Diviziya 3', 'Strelkovaya Diviziya', 0.3),
           STATE('SOV', 'add_building_construction = { type = bunker level = 2 province = { all_provinces = yes limit_to_border = yes } instant_build = yes }', 2)],
    'D4a': [PT('SOV_sl_d4a_tt', 'Molotov and Mikoyan are expelled: the old guard and Malenkov\'s faction (or Khrushchev\'s, if Mikoyan changed sides) each lose a seat.', ('out', 'molotov'), ('out', 'mikoyan')), 'add_stability = -0.10'],
    'D4b': ['add_stability = 0.05', REL('molotov', 30), REL('mikoyan', 30)],
    'D5': [TECH('decryption_tech'), 'set_country_flag = SOV_sl_germany_open'],
    'D6': [PT('SOV_sl_d6_tt', 'A KGB seat is created and Ignatiev moves there; he votes with the man Stalin favours.', ('seat', 'kgb'), ('in', 'ignatiev', 'kgb')), f'set_variable = {{ SOV_pres_ignatiev_faction = {FAVOURED} }}'],
    'F0': ['set_country_flag = SOV_sl_abroad_open', 'add_war_support = 0.03'],
    'F1': ['PRC = { give_military_access = SOV }', 'set_country_flag = SOV_sl_lushun', OP('PRC', 'medium_decrease'), 'navy_experience = 25'],
    'F2': ['set_country_flag = SOV_sl_yug_open', OP('YUG', 'large_decrease'), 'army_experience = 15'],
    'F3': ['set_global_flag = SOV_sl_austria_kept', 'set_country_flag = SOV_sl_austria_open'],
    'F4': ['add_nuclear_bombs = 5', TECH('nuclear_reactor')],
    'F5': ['custom_effect_tooltip = SOV_sl_f5_tt', 'hidden_effect = { set_temp_variable = { New_sphere_leader = SOV.id } '
           + ' '.join(f'if = {{ limit = {{ country_exists = {t} has_government = communism }} {t} = {{ add_to_sphere = yes }} }}' for t in ('PRC', 'VIN')) + ' }'],
    'F6': [TECH('icbm', 2)],
    'F7': ['every_country = { limit = { check_variable = { Sphere_Leader = SOV.id } } give_military_access = SOV }'],
}
NOREWARD = [x['id'] for x in N if x['id'] not in R]
assert not NOREWARD, NOREWARD

class Cfg(gg.Cfg):
    def word_effects(self, x): return []
used = set()
ICON = {}
FIX = {'A10': 'GFX_twentieth_congress_of_the_cpsu', 'F2': 'GFX_Enact_A_Complete_Embargo_On_Yugoslavia', 'F1': 'GFX_BluewaterNavy',
       'C4': 'GFX_Restructuring_the_Kazakh_SSR', 'C2': 'GFX_Encourage_Russian_Language_Education', 'C3': 'GFX_SOV_decree_lifting_restrictions_of_deported_caucasus_people',
       'D5': 'GFX_Counter_Insurgency', 'F5': 'GFX_COMECON', 'F7': 'GFX_Launch_International_detente', 'F3': 'GFX_Austrian_Army',
       'B0': 'GFX_SOV_sixth_five_year_plan', 'B2': 'GFX_generic_focus_ussr_soviet_ministry', 'A8': 'GFX_generic_focus_ussr_stalin_and_the_decree'}
def icon(x, key):
    if x['id'] not in ICON: ICON[x['id']] = rich.pick_icon(x['n'], ' '.join(x['fx']), used, override=FIX.get(x['id']))
    return ICON[x['id']]
cfg = Cfg(N, 'SOV_sl_', lambda x: 'main', {'main': 0}, [], R, {}, {}, icon)

# ---------------- decisions ----------------
src = open(os.path.join(MOD, 'common/national_focus/SOV_Stalin_Lives.txt'), encoding='utf-8-sig', errors='ignore').read()
def blocks(t, key):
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
OLD = {re.search(r'\bid\s*=\s*(\w+)', b).group(1): b for b in blocks(src, 'shared_focus')}
def old(fid):
    rs = [re.sub(r'#[^\n]*', '', b[b.index('{') + 1:b.rindex('}')]).strip() for b in blocks(OLD[fid], 'completion_reward')]
    return ' '.join(r for r in rs if r) or 'add_political_power = 25'
F = lambda f: f'has_country_flag = {f}'
COURT = [
    ('SOV_sl_khrushchev_trial', 'The Khrushchev Trial', 'His years in Ukraine are put before a closed court.', 75, None, F('SOV_sl_court_open'), old('SOV_Stalin_The_Khrushchev_Trial') + ' ' + PT('SOV_sl_ktrial_tt', 'Khrushchev loses the Ukrainian seat: his faction loses a seat.', ('out', 'khrushchev')) + ' add_stability = -0.03', 1),
    ('SOV_sl_golubtsova', 'The Golubtsova Affair', 'Malenkov\'s wife and her circle at the Energy Institute investigated.', 50, F('SOV_sl_golubtsova_open'), None, old('SOV_Stalin_The_Golubtsova_Affair') + ' ' + PT('SOV_sl_golub_tt', 'Popov, Malenkov\'s man in Moscow, is removed: Malenkov\'s faction loses a seat.', ('out', 'popov')), 1),
    ('SOV_sl_gromyko_purge', 'Purge Gromyko and Ponomarenko', 'Two of Malenkov\'s men removed from the apparatus.', 50, None, F('SOV_sl_court_open'), old('SOV_Stalin_Purge_Gromyko_and_Ponomarenko') + ' ' + PT('SOV_sl_gpurge_tt', 'Gromyko and Pervukhin are removed: Malenkov\'s faction loses up to two seats.', ('out', 'gromyko'), ('out', 'pervukhin')) + ' add_political_power = 50', 1),
    ('SOV_sl_trial14', 'The Trial of the Fourteen', 'Beria\'s men tried in public.', 50, None, F('SOV_sl_trial14_open'), old('SOV_Stalin_Trial_of_the_14') + ' add_stability = -0.02 add_political_power = 50', 5),
]
PROJ = [
    ('SOV_sl_river_reversal', 'The Northern River Reversal', 'Siberian rivers turned south to water Central Asia.', 75, None, F('SOV_sl_projects_open'), old('SOV_Stalin_Begin_Construction_on_the_Great_Northern_River_Reversal_Project') + ' set_country_flag = SOV_sl_reversal_done custom_effect_tooltip = SOV_sl_carry_canal_tt', 5),
    ('SOV_sl_pechora', 'Divert the Pechora into the Volga', 'The second stage: the Volga basin refilled.', 75, None, F('SOV_sl_reversal_done'), old('SOV_Stalin_Divert_the_Pechora_River_into_the_Volga_Basin'), 5),
    ('SOV_sl_caspian_fish', 'Revitalise the Caspian Fisheries', 'Fish farms on the Caspian.', 50, None, F('SOV_sl_projects_open'), old('SOV_Stalin_Revitalize_the_Caspian_Fisheries'), 5),
    ('SOV_sl_caspian_irrigation', 'New Caspian Irrigation', 'Canals for the Caspian lowlands.', 50, None, F('SOV_sl_projects_open'), old('SOV_Stalin_New_Caspian_Irrigation_Schemes'), 5),
]
TR = lambda i, oid, name, desc, gate, cost=50, ai=2: (f'SOV_sl_tr_{i}', name, desc, cost, F('SOV_sl_transfers_open'), gate, old(oid) + ' add_to_variable = { SOV_sl_transfers = 1 }', ai)
TRANS = [
    TR('ca_prep', 'SOV_Stalin_Prepare_Central_Asian_Population_Transfers', 'Prepare Central Asian Transfers', 'Lists drawn up for the resettlements.', F('SOV_sl_transfers_open')),
    TR('arm_azr', 'SOV_The_Armenian_Azeri_Border_Problem', 'The Armenia-Azeri Border', 'Commissions on Karabakh and Nakhchivan.', F('SOV_sl_caucasus_open')),
    TR('karabakh_arm', 'SOV_Transfer_Nagorno_Karabakh_to_Armenia', 'Karabakh to Armenia', 'The autonomous oblast handed to Yerevan.', F('SOV_sl_caucasus_open') + ' ' + F('SOV_sl_lenient')),
    TR('karabakh_nakh', 'SOV_Transfer_Nagorno_Karabakh_and_Nakhchivan', 'Karabakh and Nakhchivan to Armenia', 'Both territories handed to Yerevan.', F('SOV_sl_caucasus_open') + ' ' + F('SOV_sl_lenient')),
    TR('deport_arm', 'SOV_Deport_Armenians_from_Nagorno_Karabakh_and_Nakhchivan', 'Deport the Karabakh Armenians', 'The Armenian population moved out.', F('SOV_sl_caucasus_open') + ' ' + F('SOV_sl_harsh')),
    TR('deport_azr', 'SOV_Deport_Azeri_Populations_in_Armenian_SSR', 'Deport the Azeris of Armenia', 'The Azeri population moved out.', F('SOV_sl_caucasus_open') + ' ' + F('SOV_sl_harsh')),
    TR('georgia', 'SOV_Stalin_Deport_Georgian_SSR_Minority_Populations', 'Deport Georgia\'s Minorities', 'Mingrelians and others moved east.', F('SOV_sl_caucasus_open') + ' ' + F('SOV_sl_harsh')),
    TR('kazakh', 'SOV_Restructuring_the_Kazakh_SSR', 'Restructure the Kazakh SSR', 'New oblast borders in Kazakhstan.', F('SOV_sl_kazakh_open')),
    TR('nekaz', 'SOV_Incorporate_Northeastern_Kazakhistan_into_Russia', 'Northeastern Kazakhstan to Russia', 'The Russian-majority north joined to the RSFSR.', F('SOV_sl_kazakh_open')),
    TR('karakalpak', 'SOV_Transfer_Karakalpak_ASSR_to_Kazakh_SSR', 'Karakalpakia to Kazakhstan', 'The ASSR moved from Uzbekistan.', F('SOV_sl_kazakh_open')),
    TR('korean', 'SOV_Establish_the_Korean_SSR', 'The Korean SSR', 'The Koryo-saram given a republic.', F('SOV_sl_lenient')),
    TR('german', 'SOV_Establish_the_German_SSR', 'The German SSR', 'The deported Volga Germans given a republic in Kazakhstan.', F('SOV_sl_lenient')),
    TR('chechens', 'SOV_Deport_Chechens_to_Tajikistan', 'Deport the Chechens to Tajikistan', 'The exiles moved again.', F('SOV_sl_harsh')),
    TR('turkic', 'SOV_Sorting_Out_the_Turkic_SSR_Mess', 'Sort Out the Turkic SSRs', 'Borders between the Central Asian republics settled.', F('SOV_sl_kazakh_open')),
    TR('ukr', 'SOV_Transfer_Central_Asian_Ukranians_to_Ukraine', 'Central Asian Ukrainians Home', 'Ukrainians in Central Asia resettled in Ukraine.', F('SOV_sl_lenient')),
    TR('armca', 'SOV_Send_Central_Asian_Armenians_to_Armenia', 'Central Asian Armenians Home', 'Armenians resettled in Armenia.', F('SOV_sl_lenient')),
]
ABROAD = [
    ('SOV_sl_germany_traitors', 'Deport Traitors in Germany', 'The MVD rounds up enemies in the Soviet zone.', 50, F('SOV_sl_germany_open'), None, old('SOV_Stalin_Deport_Traitorous_Elements_in_Germany'), 2),
    ('SOV_sl_egypt_arms', 'Arms for Egypt', 'Czech-made weapons for Nasser, as in September 1955.', 50, F('SOV_sl_egypt_open'), 'date > 1955.9.1', OP('EGY', 'medium_increase') + ' add_war_support = 0.02', 5),
    ('SOV_sl_vietminh', 'Aid for the Viet Minh', 'Weapons through China for Ho Chi Minh.', 50, F('SOV_sl_egypt_open'), 'date < 1954.7.21', OP('VIN', 'medium_increase') + ' VIN = { add_equipment_to_stockpile = { type = infantry_equipment amount = 3000 producer = SOV } }', 5),
    ('SOV_sl_korea_arms', 'Rearm the Korean People\'s Army', 'Rifles and guns sent across the Yalu while the war lasts.', 50, None, 'has_global_flag = korean_war country_exists = KPA',
     'KPA = { add_equipment_to_stockpile = { type = infantry_equipment amount = 5000 producer = SOV } } set_variable = { Volunteer_Allowance^KPA = 5 }', 5),
    ('SOV_sl_yug_buildup', 'Build Up on the Yugoslav Border', 'Divisions move into Hungary, Romania and Bulgaria; Belgrade is warned.', 75, F('SOV_sl_yug_open'), 'country_exists = YUG',
     ON_BORDER('YUG', 'add_building_construction = { type = bunker level = 1 province = { all_provinces = yes limit_to_border = yes } instant_build = yes }') + ' '
     + ' '.join(f'if = {{ limit = {{ country_exists = {t} }} {t} = {{ capital_scope = {{ create_unit = {{ division = "division_template = \\"Strelkovaya Diviziya\\" start_experience_factor = 0.3" owner = SOV }} }} }} }}' for t in ('HUN', 'ROM', 'BUL'))
     + ' set_country_flag = SOV_sl_yug_buildup add_war_support = 0.05 ' + OP('YUG', 'large_decrease'), 2),
    ('SOV_sl_yug_war', 'Intervene in Yugoslavia', 'The camp marches on Tito. Hungary, Romania and Bulgaria join the war.', 100, F('SOV_sl_yug_buildup'), 'country_exists = YUG NOT = { has_war_with = YUG }',
     'declare_war_on = { target = YUG type = topple_government } ' + ' '.join(f'if = {{ limit = {{ country_exists = {t} }} {t} = {{ add_to_war = {{ targeted_alliance = SOV enemy = YUG }} }} }}' for t in ('HUN', 'ROM', 'BUL')), 0),
    ('SOV_sl_austria', 'Proclaim a Socialist Austria', 'The Soviet zone becomes the Austrian Democratic Republic, inside the camp.', 100, F('SOV_sl_austria_open'), 'owns_state = 152 owns_state = 1119 NOT = { country_exists = ADR }',
     'release_puppet = ADR set_temp_variable = { New_sphere_leader = SOV.id } ADR = { add_to_sphere = yes } ' + OP('AUS', 'large_decrease') + ' add_war_support = 0.03', 1),
]
CATS = [('SOV_sl_court_cat', 'Stalin\'s Court', 'generic_propaganda', F('SOV_sl_route'), COURT), ('SOV_sl_projects_cat', 'The Great Projects', 'generic_construction', F('SOV_sl_route'), PROJ),
        ('SOV_sl_transfers_cat', 'Population Transfers', 'generic_civil_support', F('SOV_sl_route') + ' ' + F('SOV_sl_transfers_open'), TRANS),
        ('SOV_sl_abroad_cat', 'The Molotov Doctrine Abroad', 'generic_operation', F('SOV_sl_route') + ' ' + F('SOV_sl_abroad_open'), ABROAD)]

# ---------------- dated events ----------------
EVS = [
    (1, '1953.06.16', 'Uprising in East Berlin', 'Building workers on the Stalinallee have struck against higher norms, and the strike has spread across the GDR.', 'GFX_report_event_soviet_tanks',
     [('Send in the tanks.', 'add_political_power = 25 ' + OP('DDR', 'small_decrease')), ('Order the SED to cancel the norms.', OP('DDR', 'medium_increase') + ' add_political_power = -25')], False),
    (2, '1953.07.26', 'The Korean Armistice', 'At Panmunjom the negotiators have an armistice ready. Stalin can let it be signed or keep China fighting.', 'GFX_report_event_generic_communist_congress',
     [('Let it be signed.', 'add_stability = 0.03 ' + OP('PRC', 'small_increase')), ('Keep the war going.', 'add_war_support = 0.03 ' + OP('PRC', 'small_decrease') + ' KPA = { add_equipment_to_stockpile = { type = infantry_equipment amount = 5000 producer = SOV } }')], False),
    (3, '1953.08.11', 'The Soviet Hydrogen Bomb', 'The Soviet Union has tested the RDS-6s, a thermonuclear device, at Semipalatinsk.', 'GFX_news_event_first_soviet_nuke',
     [('Our answer to the Americans.', 'add_war_support = 0.05'), ('The arms race enters a new stage.', '')], True),
    (4, '1954.04.25', 'The Geneva Conference', 'The powers meet on Korea and Indochina. Molotov leads the Soviet delegation.', 'GFX_report_event_generic_communist_congress',
     [('Partition Vietnam at the 17th parallel.', OP('VIN', 'small_increase') + ' add_stability = 0.02'), ('Back Ho Chi Minh to the end.', OP('VIN', 'medium_increase') + ' add_war_support = 0.02')], False),
    (5, '1954.12.18', 'The Abakumov Trial', 'Viktor Abakumov, former minister of state security, stands trial in Leningrad.', 'GFX_report_event_soviet_purge_trial',
     [('Shoot him.', 'add_political_power = 50'), ('Prison only.', 'add_stability = 0.02')], False),
    (6, '1955.05.13', 'The Warsaw Treaty', 'The people\'s democracies are ready to sign a treaty of friendship and mutual assistance in Warsaw.', 'GFX_report_event_generic_military_parade',
     [('Sign it: one command for the camp.', 'add_war_support = 0.03 set_global_flag = SOV_warsaw_pact_founded army_experience = 15'), ('Bilateral treaties are enough.', 'add_political_power = 50')], False),
]

EFF = ('# Stalin lives. Generated by stalin_lives/to_game.py.\n# Beria is arrested in March 1953 (soviet_leader_change.1 option B); Stalin favours the old guard until a focus says otherwise.\n'
       'SOV_sl_init = {\n\tset_country_flag = SOV_sl_route\n\tset_variable = { SOV_sl_fav = 1 }\n\tset_variable = { SOV_sl_transfers = 0 }\n'
       '\tif = { limit = { NOT = { has_country_flag = SOV_pres_initialized } } SOV_pres_init = yes }\n\t' + P(('out', 'beria'), ('drop', 'dep_atomic')) + '\n}\n')
LOCX = []
SEATS = lambda a, b, op: f'check_variable = {{ var = SOV_succ_seats_{a} value = SOV_succ_seats_{b} compare = {op} }}'
CLEAR = f'remove_ideas = {LAST.key(0)}'
IF = lambda f, fid: f'if = {{ limit = {{ has_country_flag = {f} }} complete_national_focus = {fid} }} '
KAG = ('retire_country_leader = yes ' + kit.leader('Lazar Kaganovich', 'Lazar_Kaganovich_50sLate.dds', 'SOV_stalinism') + ' country_event = CPSU20.1 '
       'load_focus_tree = { tree = SOV_Kaganovich keep_completed = yes } complete_national_focus = SOV_Kaganovichs_Union remove_ideas = gossnab '
       + IF('SOV_sl_reversal_done', 'SOV_Continue_Stalins_Central_Asian_Canals') + IF('SOV_sl_virgin', 'SOV_Attempt_Limited_Teslina_Campaign_In_Kazakhstan')
       + IF('SOV_sl_plan6', 'SOV_Introduce_the_Fifth_Five_Years_Plan'))
MAL = ('retire_country_leader = yes ' + kit.leader('Georgy Malenkov', 'Georgy_Malenkov_50s.dds', 'marxism_leninism', 'pol_desc_malenkov') + ' country_event = CPSU20.2 '
       'SOV_ml_init = yes load_focus_tree = { tree = SOV_Malenkov_Union keep_completed = no } '
       + IF('SOV_sl_plan6', 'SOV_ml_t3') + IF('SOV_sl_lenient', 'SOV_ml_c4'))
KHR = ('retire_country_leader = yes ' + kit.leader('Nikita Khrushchev', 'Nikita_Khrushchev_50s.dds', 'marxism_leninism', 'pol_desc_khrushchev') + ' country_event = cpsu.20 '
       'load_focus_tree = { tree = SOV_Khruschev keep_completed = yes } set_global_flag = gensec_khrushev gensec_khrushev_super_event = yes '
       'complete_national_focus = SOV_khrushchevs_struggle_for_power country_event = { id = soviet_leader_change.5 days = 490 } '
       + IF('SOV_sl_virgin', 'SOV_development_of_virgin_and_fallow_lands') + IF('SOV_sl_amnesty', 'SOV_close_gulags_institution') + IF('SOV_sl_plan6', 'SOV_sixth_five_year_plan'))
COMMON = f' set_global_flag = Twentieth_Congress_of_the_CPSU remove_ideas = Suchyi_voyny hidden_effect = {{ {CLEAR} }} PRC = {{ complete_national_focus = PRC_50s_The_Twentieth_Congress_of_CPSU }}'
CHOICES = {20: ('Stalin Retires', 'At the XX Congress Stalin, seventy-seven, announces that he will step down as General Secretary. The Congress elects the man he has favoured.',
                [('Kaganovich, the Iron Commissar.', KAG + COMMON, SEATS(1, 2, 'greater_than_or_equals') + ' ' + SEATS(1, 4, 'greater_than_or_equals')),
                 ('Malenkov, the apparatus man.', MAL + COMMON, SEATS(2, 1, 'greater_than') + ' ' + SEATS(2, 4, 'greater_than_or_equals')),
                 ('Khrushchev, the farmer.', KHR + COMMON, SEATS(4, 1, 'greater_than') + ' ' + SEATS(4, 2, 'greater_than'))])}

if __name__ == '__main__':
    t = cfg.tree_text('SOV_Stalin_Lives_Tree', 'main', [])
    t = t.replace('\tfocus = {', '\tshared_focus = SOV_st_m0\n\tshared_focus = SOV_The_Fourth_and_Fifth_Five_Year_Plan\n\tinlay_window = { id = SOV_Stalin_presidium_inlay position = { x = 1180 y = 20 } }\n\tfocus = {', 1)
    gg.w('common/national_focus/SOV_Stalin_Lives_Tree.txt', t)
    gg.w('common/ideas/SOV_Stalin_Lives_ideas.txt', rich.ideas_file(S.values(), '# Stalin lives: national spirits of the branches. Generated by stalin_lives/to_game.py.'))
    gg.w('common/scripted_effects/SOV_Stalin_Lives_Effects.txt', EFF)
    cats, decs, dloc = [], [], []
    for cat, title, ic, vis, items in CATS:
        c, d, l = rich.decisions_text(cat, title, ic, vis, items); cats.append(c); decs.append(d); dloc += l
    gg.w('common/decisions/categories/SOV_Stalin_Lives_categories.txt', '# Generated by stalin_lives/to_game.py.\n' + '\n'.join(cats))
    gg.w('common/decisions/SOV_Stalin_Lives_decisions.txt', '# Generated by stalin_lives/to_game.py.\n' + '\n'.join(decs))
    ev, eloc = gg.choice_events('sov_stalin_lives', CHOICES)
    for i, date, title, desc, pic, opts, news in EVS:
        e, l = rich.dated('sov_stalin_lives', i, 'SOV_sl_route', date, title, desc, opts, pic, news); ev += '\n' + e; eloc += l
    gg.w('events/SOV_Stalin_Lives_Tree.txt', ev)
    loc = ['﻿l_english:', ' # Stalin lives (1953-1956). Generated by stalin_lives/to_game.py.'] + kit.tree_loc(cfg) + eloc + LOCX + dloc + [l for s in S.values() for l in s.loc()] + [
           ' SOV_sl_count_tt:0 "§YPresidium seats§!: old guard (Kaganovich) [?SOV_succ_seats_1], Malenkov\'s [?SOV_succ_seats_2], Khrushchev\'s [?SOV_succ_seats_4]. At the XX Congress the largest faction takes the Union; the old guard wins a tie."',
           ' SOV_sl_a8_tt:0 "Voroshilov\'s vote goes to the faction Stalin favours."',
           ' SOV_sl_f5_tt:0 "China and the Viet Minh, if communist, join the Soviet sphere."',
           ' SOV_sl_carry_plan_tt:0 "§GCarries over§!: Kaganovich starts with his Five-Year Plan done, Khrushchev with his Sixth Plan, Malenkov with Pervukhin at Gosplan."',
           ' SOV_sl_carry_virgin_tt:0 "§GCarries over§!: Khrushchev starts with the Virgin Lands done, Kaganovich with his Kazakh campaign."',
           ' SOV_sl_carry_amnesty_tt:0 "§GCarries over§!: Khrushchev starts with the camps closed."',
           ' SOV_sl_carry_canal_tt:0 "§GCarries over§!: Kaganovich starts with the river reversal under way."'] + [f' {k}:0 "{v}"' for k, v in PTT.items()]
    gg.w('localisation/english/SOV_Stalin_Lives_Tree_l_english.yml', '\n'.join(loc) + '\n', bom=True)
    print('icons', len(set(ICON.values())), 'of', len(ICON), '; decisions', sum(len(c[4]) for c in CATS), '; events', len(EVS))
