"""Write the Stalin-lives draft, version 2 (1953-1956), into game files. Usage (from drafts/): python stalin_lives/to_game.py <mod folder>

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
FAV = lambda who, d: f'set_temp_variable = {{ sl_d = {d} }} SOV_sl_{who}_change = yes'
STATE = lambda core, eff, k=1: ' '.join(f'random_owned_controlled_state = {{ limit = {{ is_core_of = {core} free_building_slots = {{ building = industrial_complex size > 0 include_locked = yes }} }} {eff} }}' for _ in range(k))
BUILD = lambda core, typ, k=1: STATE(core, f'add_building_construction = {{ type = {typ} level = 1 instant_build = yes }}', k)
TECH = lambda cat, uses=1: f'add_tech_bonus = {{ bonus = 0.5 uses = {uses} category = {cat} }}'
OP = gg.OP

# ---------------- national spirits ----------------
S = {}
def spirit(sid, name, pic, tiers, desc): S[sid] = rich.Spirit(f'SOV_sl_{sid}', name, pic, tiers, desc)
spirit('court', 'Stalin\'s Court', 'socialist_utopia', [{'political_power_gain': 0.1, 'stability_factor': -0.02}, {'political_power_gain': 0.15}, {'political_power_gain': 0.2, 'stability_factor': 0.03}],
       'The heirs court the old man and watch each other.')
spirit('gulag', 'The Great Construction Projects', 'generic_production_bonus', [{'production_speed_buildings_factor': 0.05}, {'production_speed_buildings_factor': 0.15, 'stability_factor': -0.05}, {'production_speed_buildings_factor': 0.2, 'stability_factor': -0.03}],
       'Canals, dams and railways built by the camps.')
spirit('amnesty', 'The Great Construction Projects (Amnesty)', 'generic_production_bonus', [{'production_speed_buildings_factor': 0.05}, {'production_speed_buildings_factor': 0.08, 'stability_factor': 0.03, 'monthly_population': 0.05}, {'production_speed_buildings_factor': 0.12, 'stability_factor': 0.05, 'monthly_population': 0.05}],
       'The projects go on with free labour after the amnesty.')
spirit('harsh', 'Stalin\'s Map', 'generic_disjointed_gov', [{'political_power_gain': 0.05, 'stability_factor': -0.03}, {'political_power_gain': 0.08, 'stability_factor': -0.01}],
       'Nations punished for their disloyalty, the map redrawn from Moscow.')
spirit('lenient', 'Stalin\'s Map (Loyal Republics)', 'generic_pp_unity_bonus', [{'stability_factor': 0.03}, {'stability_factor': 0.05, 'political_power_gain': 0.03}],
       'Republics rewarded for loyalty.')
spirit('terror', 'The Organs', 'KGB', [{'encryption_factor': 0.1, 'decryption_factor': 0.1}, {'encryption_factor': 0.15, 'decryption_factor': 0.15, 'political_power_gain': 0.1, 'stability_factor': -0.05}, {'encryption_factor': 0.2, 'decryption_factor': 0.2, 'political_power_gain': 0.1, 'stability_factor': -0.03}],
       'The security organs answer to Stalin alone.')
spirit('law', 'The Organs (Socialist Legality)', 'KGB', [{'encryption_factor': 0.1, 'decryption_factor': 0.1}, {'encryption_factor': 0.15, 'decryption_factor': 0.15, 'stability_factor': 0.03}, {'encryption_factor': 0.2, 'decryption_factor': 0.2, 'stability_factor': 0.05}],
       'After Beria the organs are held to the law, more or less.')
spirit('molotov', 'The Molotov Doctrine', 'generic_comecon', [{'war_support_factor': 0.05, 'opinion_gain_monthly_factor': 0.1}, {'war_support_factor': 0.08, 'opinion_gain_monthly_factor': 0.15}, {'war_support_factor': 0.1, 'opinion_gain_monthly_factor': 0.2, 'stability_factor': 0.02}],
       'No retreat anywhere: the camp holds together and pushes outward.')
C, G, A, H, L, T, W, M = S['court'], S['gulag'], S['amnesty'], S['harsh'], S['lenient'], S['terror'], S['law'], S['molotov']
GULAG_UP = lambda t: f'if = {{ limit = {{ has_completed_focus = SOV_sl_b5b }} {A.up(t)} }} else = {{ {G.up(t)} }}'
ORG_UP = lambda t: f'if = {{ limit = {{ has_completed_focus = SOV_sl_d4b }} {W.up(t)} }} else = {{ {T.up(t)} }}'
MAP_UP = lambda t: f'if = {{ limit = {{ has_completed_focus = SOV_sl_c1b }} {L.up(t)} }} else = {{ {H.up(t)} }}'

R = {   # concrete rewards for every focus
    'A0': [C.add(), 'set_country_flag = SOV_sl_court_open', 'custom_effect_tooltip = SOV_sl_favour_tt'],
    'A1': [FAV('mal', -10), FAV('kag', 5), 'set_country_flag = SOV_sl_golubtsova_open'],
    'A2': ['add_political_power = 100', SOTU('party_popularity_stability_factor', 0.05)],
    'A3': [SOTU('production_factory_efficiency_gain_factor', 0.05)],
    'A4': ['army_experience = 50', FAV('khr', 5)],
    'A5a': [FAV('kag', 15), SOTU('planning_speed', 0.1)], 'A5b': [FAV('mal', 15), SOTU('consumer_goods_factor', -0.03)],
    'A5c': [FAV('khr', 15), SOTU('modifier_agriculture_output', 0.05)],
    'A6': [FAV('khr', 5), SOTU('political_power_factor', 0.05)],
    'A7': [C.up(1), FAV('kag', 5)],
    'A8': ['if = { limit = { has_completed_focus = SOV_sl_a5a } ' + FAV('kag', 10) + ' } if = { limit = { has_completed_focus = SOV_sl_a5b } ' + FAV('mal', 10) + ' } if = { limit = { has_completed_focus = SOV_sl_a5c } ' + FAV('khr', 10) + ' }', 'add_stability = 0.05'],
    'A9': [C.up(2), 'news_event = { id = Stalin.1 days = 1 }'],
    'A10': ['country_event = { id = sov_stalin_lives.20 days = 1 }'],
    'B0': [G.add(), 'set_country_flag = SOV_sl_projects_open'],
    'B1': [BUILD('SOV', 'arms_factory', 2), FAV('mal', -5)], 'B2': [SOTU('planning_speed', 0.1), FAV('kag', 5)],
    'B3': [BUILD('KAZ', 'agri_industrial_complex', 2), FAV('khr', 5)],
    'B4': [STATE('SOV', 'add_building_construction = { type = infrastructure level = 1 instant_build = yes }', 3), FAV('kag', 5)],
    'B5a': [G.up(1), 'add_ideas = Suchyi_voyny'], 'B5b': [f'hidden_effect = {{ remove_ideas = {G.key(0)} }}', A.up(1), FAV('khr', 5)],
    'B6': [BUILD('SOV', 'industrial_complex', 2), TECH('industry')], 'B7': [TECH('rgo'), BUILD('SOV', 'arms_factory'), FAV('kag', 5)],
    'B8': [GULAG_UP(2), 'add_stability = 0.03'], 'B9': [BUILD('SOV', 'renewable_powerplant'), BUILD('SOV', 'fossil_fuel_powerplant'), TECH('energy')],
    'C0': ['set_country_flag = SOV_sl_transfers_open', 'add_political_power = 50'],
    'C1a': [H.add(), 'set_country_flag = SOV_sl_harsh'], 'C1b': [L.add(), 'set_country_flag = SOV_sl_lenient'] + kit.infer('Republic opinions up'),
    'C2': ['add_to_variable = { russian_opinion = 10 }', FAV('kag', 5)], 'C3': ['add_political_power = 75', 'set_country_flag = SOV_sl_caucasus_open'],
    'C4': ['set_country_flag = SOV_sl_kazakh_open', BUILD('KAZ', 'agri_industrial_complex', 2)],
    'C5': ['add_stability = 0.03'] + kit.infer('Republic opinions down'), 'C6': [MAP_UP(1), 'add_stability = 0.03'],
    'D0': [T.add(), 'set_country_flag = SOV_sl_trial14_open'], 'D1': ['add_command_power = 25', 'army_experience = 15'],
    'D2': [FAV('mal', -5), 'add_political_power = 50'],
    'D3': [STATE('SOV', 'add_building_construction = { type = bunker level = 2 province = { all_provinces = yes limit_to_border = yes } instant_build = yes }', 2), 'army_experience = 15'],
    'D4a': [T.up(1), FAV('kag', 5)], 'D4b': [f'hidden_effect = {{ remove_ideas = {T.key(0)} }}', W.up(1)],
    'D5': [TECH('decryption_tech'), 'set_country_flag = SOV_sl_germany_open'], 'D6': [ORG_UP(2)],
    'F0': [M.add()], 'F1': ['navy_experience = 25', OP('PRC', 'small_decrease')], 'F2': [M.up(1), OP('YUG', 'medium_decrease')],
    'F3': ['add_war_support = 0.03', 'set_country_flag = SOV_sl_austria_kept'], 'F4': [TECH('nuclear_reactor', 2)],
    'F5': [SOTU('trade_opinion_factor', 0.1), 'set_country_flag = SOV_sl_egypt_open'], 'F6': [TECH('icbm', 2)], 'F7': [M.up(2)],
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
    ('SOV_sl_khrushchev_trial', 'The Khrushchev Trial', 'His years in Ukraine are put before a closed court.', 75, None, F('SOV_sl_court_open'), old('SOV_Stalin_The_Khrushchev_Trial') + ' ' + FAV('khr', -15) + ' add_stability = -0.03', 1),
    ('SOV_sl_golubtsova', 'The Golubtsova Affair', 'Malenkov\'s wife and her circle at the Energy Institute investigated.', 50, F('SOV_sl_golubtsova_open'), None, old('SOV_Stalin_The_Golubtsova_Affair') + ' ' + FAV('mal', -10), 1),
    ('SOV_sl_gromyko_purge', 'Purge Gromyko and Ponomarenko', 'Two of Malenkov\'s men removed from the apparatus.', 50, None, F('SOV_sl_court_open'), old('SOV_Stalin_Purge_Gromyko_and_Ponomarenko') + ' ' + FAV('mal', -5) + ' add_political_power = 50', 1),
    ('SOV_sl_trial14', 'The Trial of the Fourteen', 'Beria\'s men tried in public.', 50, None, F('SOV_sl_trial14_open'), old('SOV_Stalin_Trial_of_the_14') + ' ' + FAV('mal', -5) + ' add_stability = -0.02', 5),
]
PROJ = [
    ('SOV_sl_river_reversal', 'The Northern River Reversal', 'Siberian rivers turned south to water Central Asia.', 75, None, F('SOV_sl_projects_open'), old('SOV_Stalin_Begin_Construction_on_the_Great_Northern_River_Reversal_Project') + ' set_country_flag = SOV_sl_reversal_done ' + FAV('kag', 5), 5),
    ('SOV_sl_pechora', 'Divert the Pechora into the Volga', 'The second stage: the Volga basin refilled.', 75, None, F('SOV_sl_reversal_done'), old('SOV_Stalin_Divert_the_Pechora_River_into_the_Volga_Basin'), 5),
    ('SOV_sl_caspian_fish', 'Revitalise the Caspian Fisheries', 'Fish farms on the Caspian.', 50, None, F('SOV_sl_projects_open'), old('SOV_Stalin_Revitalize_the_Caspian_Fisheries'), 5),
    ('SOV_sl_caspian_irrigation', 'New Caspian Irrigation', 'Canals for the Caspian lowlands.', 50, None, F('SOV_sl_projects_open'), old('SOV_Stalin_New_Caspian_Irrigation_Schemes'), 5),
]
TR = lambda i, oid, name, desc, gate, cost=50, ai=2: (f'SOV_sl_tr_{i}', name, desc, cost, F('SOV_sl_transfers_open'), gate, old(oid), ai)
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
    ('SOV_sl_vietminh', 'Aid for the Viet Minh', 'Weapons through China for Ho Chi Minh.', 50, F('SOV_sl_egypt_open'), 'date < 1954.7.21', OP('VIN', 'medium_increase'), 5),
]
CATS = [('SOV_sl_court_cat', 'Stalin\'s Court', 'generic_propaganda', F('SOV_sl_route'), COURT), ('SOV_sl_projects_cat', 'The Great Projects', 'generic_construction', F('SOV_sl_route'), PROJ),
        ('SOV_sl_transfers_cat', 'Population Transfers', 'generic_civil_support', F('SOV_sl_route') + ' ' + F('SOV_sl_transfers_open'), TRANS),
        ('SOV_sl_abroad_cat', 'The Molotov Doctrine Abroad', 'generic_operation', F('SOV_sl_route'), ABROAD)]

# ---------------- dated events ----------------
EVS = [
    (1, '1953.06.16', 'Uprising in East Berlin', 'Building workers on the Stalinallee have struck against higher norms, and the strike has spread across the GDR.', 'GFX_report_event_soviet_tanks',
     [('Send in the tanks.', 'add_political_power = 25 ' + OP('DDR', 'small_decrease')), ('Order the SED to cancel the norms.', OP('DDR', 'medium_increase') + ' add_political_power = -25')], False),
    (2, '1953.07.26', 'The Korean Armistice', 'At Panmunjom the negotiators have an armistice ready. Stalin can let it be signed or keep China fighting.', 'GFX_report_event_generic_communist_congress',
     [('Let it be signed.', 'add_stability = 0.03 ' + OP('PRC', 'small_increase')), ('Keep the war going.', 'add_war_support = 0.03 ' + OP('PRC', 'small_decrease'))], False),
    (3, '1953.08.11', 'The Soviet Hydrogen Bomb', 'The Soviet Union has tested the RDS-6s, a thermonuclear device, at Semipalatinsk.', 'GFX_news_event_first_soviet_nuke',
     [('Our answer to the Americans.', 'add_war_support = 0.05'), ('The arms race enters a new stage.', '')], True),
    (4, '1954.04.25', 'The Geneva Conference', 'The powers meet on Korea and Indochina. Molotov leads the Soviet delegation.', 'GFX_report_event_generic_communist_congress',
     [('Partition Vietnam at the 17th parallel.', OP('VIN', 'small_increase') + ' add_stability = 0.02'), ('Back Ho Chi Minh to the end.', OP('VIN', 'medium_increase') + ' add_war_support = 0.02')], False),
    (5, '1954.12.18', 'The Abakumov Trial', 'Viktor Abakumov, former minister of state security, stands trial in Leningrad.', 'GFX_report_event_soviet_purge_trial',
     [('Shoot him.', 'add_political_power = 50'), ('Prison only.', 'add_stability = 0.02')], False),
    (6, '1955.05.13', 'The Warsaw Treaty', 'The people\'s democracies are ready to sign a treaty of friendship and mutual assistance in Warsaw.', 'GFX_report_event_generic_military_parade',
     [('Sign it: one command for the camp.', 'add_war_support = 0.03 set_global_flag = SOV_warsaw_pact_founded army_experience = 15'), ('Bilateral treaties are enough.', 'add_political_power = 50')], False),
]

EFF = '# Stalin lives. Generated by stalin_lives/to_game.py.\n# Stalin\'s favour among his heirs (0-100).\nSOV_sl_init = {\n\tset_variable = { SOV_sl_kag = 30 }\n\tset_variable = { SOV_sl_mal = 30 }\n\tset_variable = { SOV_sl_khr = 20 }\n\tset_country_flag = SOV_sl_route\n}\n'
LOCX = []
for v, label in (('kag', 'Kaganovich'), ('mal', 'Malenkov'), ('khr', 'Khrushchev')):
    e, l = kit.meter(f'SOV_sl_{v}', 'sl_d', f'Stalin\'s favour for {label}'); EFF += e; LOCX.append(l)
GE = lambda a, b: f'check_variable = {{ var = SOV_sl_{a} value = SOV_sl_{b} compare = greater_than_or_equals }}'
GT = lambda a, b: f'check_variable = {{ var = SOV_sl_{a} value = SOV_sl_{b} compare = greater_than }}'
CLEAR = ' '.join(f'remove_ideas = {s.key(t)}' for s in S.values() for t in range(len(s.tiers)))
KAG = ('retire_country_leader = yes ' + kit.leader('Lazar Kaganovich', 'Lazar_Kaganovich_50sLate.dds', 'SOV_stalinism') + ' country_event = CPSU20.1 '
       'load_focus_tree = { tree = SOV_Kaganovich keep_completed = yes } complete_national_focus = SOV_Kaganovichs_Union remove_ideas = gossnab')
MAL = ('retire_country_leader = yes ' + kit.leader('Georgy Malenkov', 'Georgy_Malenkov_50s.dds', 'marxism_leninism', 'pol_desc_malenkov') + ' country_event = CPSU20.2 '
       'SOV_ml_init = yes load_focus_tree = { tree = SOV_Malenkov_Union keep_completed = no }')
KHR = ('retire_country_leader = yes ' + kit.leader('Nikita Khrushchev', 'Nikita_Khrushchev_50s.dds', 'marxism_leninism', 'pol_desc_khrushchev') + ' country_event = cpsu.20 '
       'load_focus_tree = { tree = SOV_Khruschev keep_completed = yes } set_global_flag = gensec_khrushev gensec_khrushev_super_event = yes '
       'complete_national_focus = SOV_khrushchevs_struggle_for_power country_event = { id = soviet_leader_change.5 days = 490 }')
COMMON = f' set_global_flag = Twentieth_Congress_of_the_CPSU remove_ideas = Suchyi_voyny hidden_effect = {{ {CLEAR} }} PRC = {{ complete_national_focus = PRC_50s_The_Twentieth_Congress_of_CPSU }}'
CHOICES = {20: ('Stalin Retires', 'At the XX Congress Stalin, seventy-seven, announces that he will step down as General Secretary. The Congress elects the man he has favoured.',
                [('Kaganovich, the Iron Commissar.', KAG + COMMON, f'{GE("kag", "mal")} {GE("kag", "khr")}'),
                 ('Malenkov, the apparatus man.', MAL + COMMON, f'{GT("mal", "kag")} {GE("mal", "khr")}'),
                 ('Khrushchev, the farmer.', KHR + COMMON, f'{GT("khr", "kag")} {GT("khr", "mal")}')])}

if __name__ == '__main__':
    t = cfg.tree_text('SOV_Stalin_Lives_Tree', 'main', [])
    t = t.replace('\tfocus = {', '\tshared_focus = SOV_st_m0\n\tshared_focus = SOV_The_Fourth_and_Fifth_Five_Year_Plan\n\tfocus = {', 1)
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
           ' SOV_sl_favour_tt:0 "§YStalin\'s favour§!: Kaganovich [?SOV_sl_kag], Malenkov [?SOV_sl_mal], Khrushchev [?SOV_sl_khr]. At the XX Congress the favourite succeeds him."']
    gg.w('localisation/english/SOV_Stalin_Lives_Tree_l_english.yml', '\n'.join(loc) + '\n', bom=True)
    print('icons', len(set(ICON.values())), 'of', len(ICON), '; decisions', sum(len(c[4]) for c in CATS), '; events', len(EVS))
