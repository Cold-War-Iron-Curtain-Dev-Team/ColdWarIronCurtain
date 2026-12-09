"""The Stalin tree, 1949-1953, rebuilt to the standard of Stalin lives v5.
Usage (from drafts/): python stalin/v6.py <mod folder>

Every focus is a named 1949-53 project, purge or crisis; rewards land in their real states; the Presidium seats it moves decide
what happens when Stalin dies (soviet_leader_change.1: Beria takes power if his faction holds the most seats, the Troika otherwise,
and Stalin survives if the Beria clique was arrested). Event chains resolve months later. Costs go on the monthly budget.

Kept from the old tree because other files use them (decisions in SOV.txt, ROM_Stalin_Era, SovietUnion_Historical_Events,
sov_jvs.4, the historical AI plan): the ids of the Korean, Vietnamese, Austrian, Yugoslav-blockade and Beria-arrest focuses,
and the post-1953 focuses of the Troika route, copied block for block.
Layout: the Presidium panel covers columns 11-21, rows 0-3; the shared Five-Year Plans sit at columns 1-9, rows 5-9; the Troika
and Advisory branches appear after Stalin's death at columns -1..30, rows 8-20. This tree's own content stays clear of all three.
"""
import html, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import gamegen as gg, rich

MOD = sys.argv[1]
NS = 'sov_stalin49'
TREE = os.path.join(HERE, 'SOV_Stalin_tree_before_v6.txt')   # the tree as it was before v6 (the source of carried-over blocks)
F = lambda f: f'has_country_flag = {f}'
DATE = lambda dt, txt: (txt, f'date > {dt}')

# ---------------- the old tree: blocks to carry over ----------------
def old_blocks(path):
    t = open(path, encoding='utf-8-sig').read()
    out, i = {}, 0
    for m in re.finditer(r'\n\tfocus = \{', t):
        s = m.start() + 1; d = 0
        for j in range(m.end() - 1, len(t)):
            d += {'{': 1, '}': -1}.get(t[j], 0)
            if d == 0: break
        b = t[s:j + 1]; out[re.search(r'\bid = (\w+)', b).group(1)] = b
    return out
OLD = old_blocks(TREE)
def old_part(fid, key):
    """The body of one top-level key (completion_reward, available, ai_will_do) in an old block, or ''."""
    b = OLD[fid]; m = re.search(r'\n\t\t' + key + r' = \{', b)
    if not m: return ''
    d = 0
    for j in range(m.end() - 1, len(b)):
        d += {'{': 1, '}': -1}.get(b[j], 0)
        if d == 0: break
    return b[m.end():j].strip()

# ---------------- Presidium (SOV_Stalin_presidium_effects.txt) ----------------
PTT = {}
def P(*ops, tt=None):
    out = []
    for o in ops:
        if o[0] == 'in': out.append(f'set_temp_variable = {{ pres_char = SOV_pres_char_id_{o[1]} }} set_temp_variable = {{ pres_min = SOV_pres_min_id_{o[2]} }} SOV_pres_appoint = yes')
        elif o[0] == 'out': out.append(f'set_temp_variable = {{ pres_char = SOV_pres_char_id_{o[1]} }} SOV_pres_dismiss = yes')
        elif o[0] == 'seat': out.append(f'set_temp_variable = {{ pres_min = SOV_pres_min_id_{o[1]} }} SOV_pres_add_seat = yes')
        elif o[0] == 'drop': out.append(f'set_temp_variable = {{ pres_min = SOV_pres_min_id_{o[1]} }} SOV_pres_remove_seat = yes')
        elif o[0] == 'side': out.append(f'set_variable = {{ SOV_pres_{o[1]}_faction = {o[2]} }}')
    return (f'custom_effect_tooltip = {tt} ' if tt else '') + 'hidden_effect = { ' + ' '.join(out) + ' }'
def SEAT(key, text, *ops): PTT[key] = text; return P(*ops, tt=key)
REL = lambda who, d: f'add_to_variable = {{ SOV_pres_{who}_relation = {d} }} clamp_variable = {{ var = SOV_pres_{who}_relation min = -100 max = 100 }}'
COUNT = 'SOV_succession_count_seats = yes custom_effect_tooltip = SOV_s49_count_tt'

# ---------------- one national spirit, and State of the Union entries ----------------
SPIRIT = rich.Spirit('SOV_s49_late_stalinism', 'Late Stalinism', 'socialist_utopia', [{'political_power_factor': 0.1, 'stability_factor': -0.03, 'drift_defence_factor': 0.15}],
                     'Every institution answers to one man, and he trusts none of them.')
SOTU_DEF = {
    'SOV_s49_standing_army': ("Stalin's Standing Army", 'generic_army_support', {'army_core_defence_factor': 0.1, 'mobilization_speed': 0.1, 'weekly_manpower': 500}),
    'SOV_s49_big_fleet': ('The Ten-Year Shipbuilding Plan', 'generic_navy_bonus', {'industrial_capacity_dockyard': 0.1}),
    'SOV_s49_unified_command': ("The People's Democracies Rearm", 'generic_comecon', {'experience_gain_army_unit': 0.1, 'send_volunteer_size': 2}),
    'SOV_s49_atomic_science': ("Kurchatov's Laboratories", 'generic_research_bonus', {'research_speed_factor': 0.04}),
    'SOV_s49_lysenko': ('Michurinist Biology', 'generic_pp_unity_bonus', {'political_power_factor': 0.05, 'production_speed_agri_industrial_complex_factor': -0.1}),
    'SOV_s49_seven_sisters': ('The Seven Sisters', 'generic_research_bonus', {'research_speed_factor': 0.03, 'production_speed_office_park_factor': 0.1}),
    'SOV_s49_great_projects': ('The Great Construction Projects of Communism', 'generic_production_bonus', {'production_speed_water_infrastructure_factor': 0.2, 'production_speed_buildings_factor': 0.05, 'stability_factor': -0.03}),
    'SOV_s49_mgb': ("Ignatiev's MGB", 'KGB', {'decryption_factor': 0.1, 'resistance_target': -0.05, 'stability_factor': -0.02}),
    'SOV_s49_price_cuts': ('The March Price Cuts', 'generic_pp_unity_bonus', {'stability_factor': 0.05, 'consumer_goods_factor': 0.02}),
}
KEYS = set(open('/tmp/sotu_keys.txt').read().split()) if os.path.exists('/tmp/sotu_keys.txt') else None
assert KEYS is None or all(k in KEYS for _, _, m in SOTU_DEF.values() for k in m), [k for _, _, m in SOTU_DEF.values() for k in m if k not in KEYS]
ADD = lambda n: f'SOV_sotu_add_{n} = yes'

# ---------------- located, system-wide rewards ----------------
def AT(state, btype, lvl=1, slots=0):
    return f'{state} = {{ ' + (f'add_extra_state_shared_building_slots = {slots} ' if slots else '') + f'add_building_construction = {{ type = {btype} level = {lvl} instant_build = yes }} }}'
REP = {'russian': 'rssr', 'ukrainian': 'ukssr', 'belarussian': 'bssr', 'lithuanian': 'lssr', 'latvian': 'latssr', 'estonian': 'essr', 'georgian': 'gssr', 'armenian': 'arssr',
       'azerbaijani': 'azssr', 'kazakhstani': 'kssr', 'uzbekistani': 'uzssr', 'turkmenistani': 'tussr', 'tajikistani': 'tajssr', 'kyrgyzstani': 'kyssr'}
OPN = lambda r, d: f'add_to_variable = {{ {r}_opinion = {d} tooltip = increase_{REP[r]}_opinion }}'
COST = lambda d: f'add_to_variable = {{ custom_expenses = {d} tooltip = custom_expenses_tt }}'
FARM = lambda d: f'add_to_variable = {{ Soviet_Agriculture_farmBonus = {d} tooltip = Soviet_Agriculture_farmBonus_tt }}'
TB = lambda cat, uses=1, bonus=0.5: f'add_tech_bonus = {{ name = SOV_s49_{cat} bonus = {bonus} uses = {uses} category = {cat} }}'
UNIT = lambda state, name, tmpl, xp=0.5: f'{state} = {{ create_unit = {{ division = "name = \\"{name}\\" division_template = \\"{tmpl}\\" start_experience_factor = {xp} start_equipment_factor = 1" owner = SOV }} }}'
OP = lambda tag, m: f'if = {{ limit = {{ country_exists = {tag} }} {tag} = {{ add_opinion_modifier = {{ target = SOV modifier = {m} }} }} }}'
LATER_TT = {}
def tt(key, text): LATER_TT[key] = text; return key
LATER = lambda i, days, key: f'custom_effect_tooltip = {key} hidden_effect = {{ country_event = {{ id = {NS}.{i} days = {days} }} }}'
GAMBLE = lambda good, bad, p, days, key: f'custom_effect_tooltip = {key} hidden_effect = {{ random_list = {{ {p} = {{ country_event = {{ id = {NS}.{good} days = {days} }} }} {100 - p} = {{ country_event = {{ id = {NS}.{bad} days = {days} }} }} }} }}'
def RULE(rule, mine, default_mine):
    """ai_will_do for a fork steered by a game rule, as the old tree did for Austria."""
    return (f'factor = 1 modifier = {{ factor = {1000 if default_mine else 0} is_historical_focus_on = yes has_game_rule = {{ rule = {rule} option = DEFAULT }} }} '
            f'modifier = {{ factor = 1000 has_game_rule = {{ rule = {rule} option = {mine} }} }} modifier = {{ factor = 0 NOT = {{ has_game_rule = {{ rule = {rule} option = {mine} }} }} NOT = {{ has_game_rule = {{ rule = {rule} option = DEFAULT }} }} }}')

# ---------------- events ----------------
EV = {}
def ev(i, title, desc, pic, opts): EV[i] = (title, desc, pic, opts); return f'country_event = {NS}.{i}'
PURGE, CONGRESS, PARADE, FACTORY, NUKE = ('GFX_report_event_soviet_purge_trial', 'GFX_report_event_generic_communist_congress', 'GFX_report_event_generic_military_parade',
                                          'GFX_report_event_generic_factory', 'GFX_news_event_first_soviet_nuke')

E_LENINGRAD = ev(1, 'The Leningrad Affair',
    "Malenkov and Beria have brought the Leader a file on the Leningrad men: Kuznetsov, Secretary of the Central Committee; Voznesensky, chairman of Gosplan; Popkov and Rodionov. "
    "A wholesale fair held without Moscow's permission, a plan to found a Russian Communist Party, figures 'deliberately understated'. Zhdanov is dead, and his men have no protector.",
    PURGE,
    [('The death penalty is restored. Shoot them.', 'SOV_succession_elevate_malenkov = yes ' + REL('malenkov', 20) + ' ' + REL('kosygin', -30) + ' add_stability = -0.03 add_political_power = 100 ' + OPN('russian', -5)),
     ('Strip them of their posts. The camps will do.', REL('malenkov', -15) + ' ' + REL('kosygin', 20) + ' add_political_power = -50')])
E_BIRTHDAY = ev(2, 'Mao in Moscow',
    "Mao Zedong has come to Moscow for the Leader's seventieth birthday and a treaty, and has been put in a dacha outside the city. He tells anyone who will listen that he came for more than eating and sleeping. "
    "Stalin has not received him for a week.",
    CONGRESS,
    [('Seat him at the Leader\'s right hand at the Bolshoi.', OP('PRC', 'large_increase') + ' set_country_flag = SOV_s49_mao_honoured'),
     ('Let him wait. China needs us more than we need China.', OP('PRC', 'medium_decrease') + ' add_political_power = 100')])
E_ATOM = ev(3, 'First Lightning',
    "At 7 a.m. on 29 August the RDS-1 device exploded on its tower at the Semipalatinsk range. Kurchatov embraced Beria; Beria telephoned the Leader. "
    "The American monopoly is over. Now someone must be credited with ending it.",
    NUKE,
    [("Lavrentiy Pavlovich's triumph.", REL('beria', 30) + ' ' + SEAT('SOV_s49_e3a_tt', "Pervukhin, Beria's deputy on the Special Committee, now votes with Beria: Malenkov's faction loses a seat, Beria's gains one.", ('side', 'pervukhin', 3))),
     ("Kurchatov's scientists. The Special Committee only paid them.", ADD('SOV_s49_atomic_science') + ' ' + REL('beria', -10))])
E_ABAKUMOV = ev(4, "Ryumin's Letter",
    "Lieutenant-Colonel Mikhail Ryumin, an investigator of the MGB, has written to the Leader: Minister Abakumov let the Jewish doctor Etinger die in his cell to bury a conspiracy against the leadership. "
    "Malenkov carried the letter in himself.",
    PURGE,
    [("Arrest Abakumov. Ignatiev takes the MGB.", SEAT('SOV_s49_e4a_tt', "Abakumov is arrested; Ignatiev, Malenkov's man from the Central Committee, takes the MGB for the old guard.", ('out', 'abakumov'), ('in', 'ignatiev', 'mgb')) + ' ' + REL('malenkov', 10) + ' ' + ADD('SOV_s49_mgb')),
     ('Ryumin is a careerist. Abakumov stays.', REL('abakumov', 20) + ' add_political_power = 50')])
E_AGRO = ev(5, 'The Agro-Towns',
    "Pravda has printed Khrushchev's speech: the collective farmers will leave their villages for agro-towns with apartment blocks, bath-houses and clubs, and the private plot will shrink to a kitchen garden. "
    "Malenkov and Beria call it 'leftist', and the Leader has not yet said what he thinks.",
    CONGRESS,
    [('Pravda will print a correction. Khrushchev went too far.', REL('khrushchev', -25) + ' ' + REL('malenkov', 10) + ' add_stability = 0.02'),
     ('Build the first agro-towns in Moscow oblast.', REL('khrushchev', 20) + ' ' + FARM(0.025) + ' ' + COST(1) + ' ' + AT(244, 'industrial_complex', 1, 1))])
E_POLINA = ev(6, 'Polina Zhemchuzhina',
    "Molotov's wife has been expelled from the Party for 'contacts with Jewish nationalists'; she met Golda Meir at a reception. Molotov abstained in the Politburo vote, then wrote to the Leader to say he had been wrong to abstain.",
    PURGE,
    [('Exile her to Kustanai. Molotov leaves the Foreign Ministry.', REL('molotov', -30) + ' ' + SEAT('SOV_s49_e6a_tt', "Vyshinsky keeps the Foreign Ministry; Molotov's own seat is now worth less to him than his wife.", ('in', 'vyshinsky', 'foreign')) + ' add_political_power = 50'),
     ('Leave her in Moscow. Molotov owes us.', REL('molotov', 25) + ' add_political_power = -50')])
E_PLENUM = ev(7, 'The October Plenum',
    "After the Congress the Leader spoke for an hour and a half to the new Central Committee. He accused Molotov of capitulating to the Americans and Mikoyan of Trotskyism, and asked to be relieved of his posts because he was old. "
    "Nobody dared to accept. Now he expects the Plenum to choose the Bureau of the Presidium without the two of them.",
    CONGRESS,
    [('Molotov and Mikoyan are left out of the Bureau.', SEAT('SOV_s49_e7a_tt', 'Molotov and Mikoyan lose their seats: the old guard and Malenkov\'s faction each lose one.', ('out', 'molotov'), ('out', 'mikoyan')) + ' add_stability = -0.03'),
     ('They stay, on probation.', REL('molotov', -20) + ' ' + REL('mikoyan', -20) + ' add_political_power = 50')])
E_DOCTORS = ev(8, "The Killer Doctors",
    "Pravda, 13 January: 'Vicious spies and murderers under the mask of academic physicians'. Vinogradov, Vovsi, Kogan, Yegorov: the Leader's own doctors confess, in Ryumin's cellars, to poisoning Zhdanov and Shcherbakov. "
    "The MGB is preparing a second list.",
    PURGE,
    [('Ryumin will have his second list.', 'add_political_power = 100 add_stability = -0.05 ' + REL('beria', -15) + ' set_country_flag = SOV_s49_doctors_on ' + OPN('ukrainian', -3) + ' ' + OPN('belarussian', -3)),
     ('Enough. Ryumin is dismissed.', 'add_stability = 0.03 ' + REL('beria', 10) + ' set_country_flag = SOV_s49_doctors_stopped')])
E_SUCCESSOR = ev(9, 'The Leader Names No One',
    "The Leader will not name an heir. But he can still decide whose men sit closest to the door when the time comes.",
    CONGRESS,
    [('Malenkov: the apparatus.', 'SOV_succession_elevate_malenkov = yes ' + REL('malenkov', 20)),
     ('Beria: the organs.', 'SOV_succession_lean_on_beria = yes ' + REL('beria', 20)),
     ('Khrushchev: the Party.', SEAT('SOV_s49_e9c_tt', "Bulganin and Shepilov's patron gains a seat: Shepilov enters on a new Second Secretary seat for Khrushchev's faction.", ('seat', 'second_secretary'), ('in', 'shepilov', 'second_secretary')) + ' ' + REL('khrushchev', 20))])
E_CANAL_OK = ev(10, 'Water in Kazandzhik',
    "The first section of the Main Turkmen Canal has carried Amu Darya water into the Kara Kum. Cotton will be sown where there was sand.",
    FACTORY, [('The desert will bloom.', AT(914, 'agri_industrial_complex', 2, 2) + ' ' + OPN('turkmenistani', 10))])
E_CANAL_BAD = ev(11, 'The Sands Take the Canal',
    "Dunes have buried forty kilometres of the Main Turkmen Canal. The engineers ask for twice the budget and twice the prisoners.",
    FACTORY, [('Dig it out again.', COST(3) + ' add_political_power = -50'), ('Stop at the Amu Darya. What is built stays.', 'add_political_power = 50 ' + OPN('turkmenistani', -5))])
E_LYS = ev(12, 'The August Session',
    "Trofim Lysenko has told the Academy of Agricultural Sciences that the Central Committee approves his report: genetics is a bourgeois pseudo-science. The geneticists are recanting one after another. "
    "The physicists expect to be next, and Kurchatov has warned Beria that without 'bourgeois' physics there will be no second bomb.",
    CONGRESS,
    [("Lysenko is right, and so is the Party.", ADD('SOV_s49_lysenko') + ' add_stability = 0.03'),
     ('Cancel the physics session. Leave Kurchatov alone.', ADD('SOV_s49_atomic_science') + ' ' + REL('beria', 10) + ' add_political_power = -50')])
E_SLANSKY = ev(13, 'The Slánský Trial',
    "In Prague, Rudolf Slánský, until last year General Secretary of the Czechoslovak party, and thirteen others, eleven of them Jews, have confessed to a 'Trotskyite-Titoist-Zionist' conspiracy. "
    "Gottwald asks Moscow what sentence it expects.",
    PURGE,
    [('Eleven death sentences. Let the camp learn.', OP('CZE', 'medium_decrease') + ' every_country = { limit = { check_variable = { Sphere_Leader = SOV.id } } add_stability = 0.02 } add_political_power = 50'),
     ('Prison terms will be enough.', OP('CZE', 'small_increase'))])
E_TITO = ev(14, 'The Grigulevich Plan',
    "Iosif Grigulevich, the MGB's man in Rome under a Costa Rican passport, has been accredited to Belgrade. The plan is ready: a jewel box that sprays plague bacteria, or a silent pistol at a reception.",
    PURGE,
    [('Proceed.', 'add_political_power = -50 ' + GAMBLE(15, 16, 40, 120, tt('SOV_s49_e14a_tt', 'In four months we will know whether Grigulevich succeeded.'))),
     ('Recall him. We do not need a martyr in Belgrade.', 'add_political_power = 50')])
E_TITO_DEAD = ev(15, 'Tito Is Dead',
    "Josip Broz Tito collapsed at a reception in Belgrade. Yugoslav radio speaks of a heart attack. The new leadership has already asked Moscow for talks.",
    PURGE, [('Welcome Yugoslavia back into the camp.', 'YUG = { kill_country_leader = yes } set_global_flag = SOV_s49_tito_dead set_temp_variable = { New_sphere_leader = SOV.id } YUG = { add_to_sphere = yes } ' + OP('YUG', 'large_increase'))])
E_TITO_FAIL = ev(16, 'Grigulevich Exposed',
    "Grigulevich has fled Belgrade one step ahead of the UDBA. Tito has told the British ambassador everything, and the Western press has the story.",
    PURGE, [('Deny everything.', OP('YUG', 'large_decrease') + ' add_stability = -0.03 add_named_threat = { threat = 2 name = SOV_s49_grigulevich }')])
E_TREATY = ev(17, "Mao's Price",
    "The treaty is ready, and Mao wants the Chinese Changchun Railway, Port Arthur and Dalian back, and an end to the joint-stock companies that mine Xinjiang's tungsten and oil for Soviet industry.",
    CONGRESS,
    [('Port Arthur and the Xinjiang companies stay ours until the Japanese peace.', OP('PRC', 'medium_decrease') + ' PRC = { give_military_access = SOV } set_country_flag = SOV_s49_xinjiang_companies ' + AT(589, 'synthetic_refinery', 1, 1)),
     ('Give them back in 1952. Friendship is worth more.', OP('PRC', 'large_increase') + ' add_political_power = 50')])
E_PRICES = ev(18, 'The First of March',
    "For the third year running the Council of Ministers announces price cuts on bread, meat and vodka on the morning of 1 March. Queues form before the shops open, and the shelves are empty by noon.",
    FACTORY,
    [('Glory to Comrade Stalin, who lowers prices.', ADD('SOV_s49_price_cuts') + ' ' + COST(2))])

# ---------------- the tree: (id, name, x, y, prerequisites, ...) ----------------
T = []
SHORT = set(); LONG = set()
def f(i, name, x, y, pre=(), ex=(), days=50, av=None, rew=(), d='', say='', ai=None):
    T.append(dict(id=i, n=name, x=x, y=y, pre=[g.split('|') for g in pre], ex=list(ex), c=days, av=av, rew=list(rew), d=d, say=say, ai=ai))
def keep(fid, x, y, pre=(), name=None, say='', days=None):
    """A focus carried over from the old tree, with its reward, conditions and AI as they were."""
    T.append(dict(id=fid, n=name or fid, x=x, y=y, pre=[g.split('|') for g in pre], ex=[], c=days, av=None, rew=[], d='', say=say, ai=None, keep=True))
GID = lambda i: i if i.startswith('SOV_') else f'SOV_s49_{i}'
# Reactions: what happened TO the Soviet Union on a date arrives as an event, and the event completes a milestone focus.
# The player's focuses are what he chooses to pursue. POLLS: (event to fire, date, extra trigger, focus completed by the poll itself or None)
POLLS = []
def AUTO(when, event_or_none, date, extra='', complete=None):
    POLLS.append((event_or_none, date, extra, complete))
    return (f'Happens {when}: completed by event', 'always = no')

KEEP_DESC = {'SOV_Turkish_NATO_Application': "Ankara has sent a brigade to Korea and asked to join NATO. The Leader's claim to Kars and Ardahan has driven Turkey to Washington.",
             'SOV_Stalin_Soviet_Intervention_in_the_Greek_Civil_War': "The British have broken the agreement in spirit; we will break it in fact, and arm the Democratic Army of Greece.",
             'SOV_Turkey_Fold': "Ankara has bent to Soviet pressure on the Straits.", 'SOV_Turkey_Defiance': "Ankara has refused every Soviet note and looks to the Americans.",
             'SOV_Demand_Turkish_Subordination': "One more note on the Straits and on Kars, before the Americans arrive.",
             'SOV_Soviet_Turkish_Friendship_Treaty': "Kars and Ardahan are not worth a war with America. A treaty of friendship instead."}
EMPTY_REWARD = {'SOV_Turkey_Fold': 'add_political_power = 50 add_threat = 2', 'SOV_Turkey_Defiance': 'add_war_support = 0.02'}

# the spine: the Leader, his court and his death
f('sp0', 'Late Stalinism', 39, 0, rew=[SPIRIT.add(), 'add_political_power = 50', COUNT],
  d="Four years after the victory the Leader rules alone. The Politburo meets when he calls it, at midnight, at the dacha, and every one of its members knows that his place depends on the old man's mood.",
  say="Spirit Late Stalinism (political power +10%, ideology drift defence +15%, stability -3%). The Presidium count is shown")
f('SOV_Stalin_Purge_the_Leningrad_Dissenters', 'The Leningrad Affair', 39, 1, ['sp0'], days=5, av=AUTO('on 13 August 1949, when Malenkov and Beria bring the file', 1, '1949.8.13'), rew=['add_political_power = 25'],
  d="Zhdanov's men ran Leningrad, Gosplan and the Central Committee's cadres. Zhdanov is dead, and Malenkov and Beria have been waiting.",
  say="Dated event (13 August 1949): shoot Kuznetsov and Voznesensky (Malenkov's faction gains Pervukhin's seat; Russian opinion -5) or send them to the camps")
f('sp2', "Stalin's Seventieth Birthday", 39, 2, ['SOV_Stalin_Purge_the_Leningrad_Dissenters'], days=5, av=AUTO('on 21 December 1949', 2, '1949.12.21'),
  rew=['add_stability = 0.05'],
  d="Gifts from every corner of the camp fill the Pushkin Museum. Mao Zedong has come in person, and is waiting.",
  say="Dated event (21 December 1949): stability +5%; honour Mao (Chinese opinion up) or make him wait (+100 political power)")
f('SOV_Stalin_19th_Congress_Of_The_Communist_Party', 'The XIX Congress', 39, 9, ['or6|co5'], days=5, av=AUTO('on 5 October 1952, when the Congress opens', 'sov_congress.1', '1952.10.5'),
  rew=[old_part('SOV_Stalin_19th_Congress_Of_The_Communist_Party', 'completion_reward'), E_PLENUM],
  d="The first congress in thirteen years renames the Party, doubles the Presidium to twenty-five, and hears the Leader speak for ten minutes.",
  say="Dated (5 October 1952): stability +5%; the Party becomes the CPSU. Event: the October Plenum (expel Molotov and Mikoyan, or keep them on probation)")
f('SOV_Stalin_Arrest_The_Treasonous_Doctors', "The Doctors' Plot", 36, 10, ['SOV_Stalin_19th_Congress_Of_The_Communist_Party'], days=5, av=AUTO('on 13 January 1953, when Pravda prints it', 8, '1953.1.13'),
  rew=['add_political_power = 25'], d="The Leader's own physician has been in chains since November.",
  say="Dated event (13 January 1953): Ryumin's second list (+100 political power, stability -5%, Beria weakened) or dismiss Ryumin")
f('sp5', 'Name the Heirs', 38, 10, ['SOV_Stalin_19th_Congress_Of_The_Communist_Party'], ex=['SOV_Stalin_Arrest_The_Beria_Clique_For_Treason'], rew=['set_country_flag = SOV_st_successor_named', E_SUCCESSOR, COUNT],
  d="Stalin is seventy-three. He will not name an heir, but he will decide whose men stand nearest him.",
  say="Event: strengthen Malenkov's, Beria's or Khrushchev's faction in the Presidium. When Stalin dies, the faction with the most seats decides: Beria takes power, or the Troika rules")
f('SOV_Stalin_Arrest_The_Beria_Clique_For_Treason', 'Arrest the Beria Clique for Treason', 40, 10, ['SOV_Stalin_19th_Congress_Of_The_Communist_Party'], ex=['sp5'],
  av=("The Mingrelian Affair has broken Beria's Georgian network", 'has_completed_focus = SOV_Stalin_Further_Investigate_The_Mingrelian_Affair'),
  rew=['add_stability = -0.02', SEAT('SOV_s49_arrest_tt', "Kruglov, Beria's man at the MVD, is removed. When Stalin falls ill in March 1953, he survives.", ('out', 'kruglov')), 'custom_effect_tooltip = SOV_s49_survives_tt'],
  d="The Mingrelian files lead to one office in the Kremlin. The Leader has decided that Lavrentiy Pavlovich knows too much.",
  say="Kruglov removed. Stalin survives his stroke in March 1953 and the Stalin Lives tree loads. Needs the Mingrelian Affair")

# the organs (left of the spine)
f('or0', 'Operation Priboi', 35, 3, ['sp2'], days=35,
  rew=[OPN('lithuanian', -10), OPN('latvian', -10), OPN('estonian', -10), '13 = { add_manpower = -20000 } 12 = { add_manpower = -42000 } 11 = { add_manpower = -30000 }', 'add_stability = 0.03'],
  d="In four days of March 1949, 90,000 'kulaks, bandits and nationalists' and their families were loaded onto trains in Tallinn, Riga and Kaunas for Siberia. The forest partisans have lost their villages.",
  say="Baltic opinions -10; Tallinn, Riga and Kaunas lose 92,000 people; stability +3%")
f('SOV_Stalin_Deport_Black_Sea_Greeks', 'Deport the Black Sea Greeks', 33, 4, ['or0'], days=35, rew=[old_part('SOV_Stalin_Deport_Black_Sea_Greeks', 'completion_reward')],
  d="Operation Volna: the Greeks of the Caucasus and Crimea, Turks and Dashnaks are loaded onto trains for Kazakhstan.",
  say="Kept from the old tree: the Black Sea Greeks deported from Georgia and the Kuban")
f('or2', 'The Forest Brothers and the UPA', 37, 4, ['or0'], rew=[UNIT(91, 'MVD Lvovskaya Diviziya', 'Strelkovaya Diviziya', 0.3), UNIT(12, 'MVD Pribaltiyskaya Diviziya', 'Strelkovaya Diviziya', 0.3),
  OPN('ukrainian', -5), 'add_stability = 0.03'],
  d="Roman Shukhevych, the UPA's commander, was killed at Bilohorshcha in March 1950. In the forests of Volhynia and Samogitia his men still fight.",
  say="MVD rifle divisions raised in Lvov and Riga; stability +3%; Ukrainian opinion -5")
f('or3', "Ryumin's Letter", 35, 5, ['SOV_Stalin_Deport_Black_Sea_Greeks|or2'], days=5, av=AUTO('on 2 July 1951, when the letter reaches the Leader', 4, '1951.7.2'), rew=['add_political_power = 25'],
  d="A lieutenant-colonel of the MGB has written to the Leader about his minister.",
  say="Dated event (2 July 1951): arrest Abakumov (Ignatiev takes the MGB; State of the Union: Ignatiev's MGB) or keep him")
f('SOV_Stalin_Further_Investigate_The_Mingrelian_Affair', 'The Mingrelian Affair', 34, 6, ['or3'], ex=['SOV_Stalin_Lean_on_Beria'], av=DATE('1951.11.9', 'It is after 9 November 1951'),
  rew=['SOV_succession_mingrelian = yes', OPN('georgian', -10), 'add_political_power = 75', 'country_event = Stalin_Purge.2'],
  d="The Leader himself dictated the resolution: a 'Mingrelian nationalist group' in the Georgian party, Beria's own people, conspiring with the émigrés in Paris.",
  say="Kruglov, Beria's man, loses his seat; Georgian opinion -10. Opens the arrest of the Beria clique")
f('SOV_Stalin_Lean_on_Beria', 'Lean on Beria', 36, 6, ['or3'], ex=['SOV_Stalin_Further_Investigate_The_Mingrelian_Affair'], rew=['SOV_succession_lean_on_beria = yes', REL('beria', 20)],
  d="Beria built the bomb. Beria runs the camps that build the canals. Better to have him inside the tent.",
  say="Abakumov's MGB passes to Beria, Shelepin takes a new security seat, Saburov loses Gosplan: Beria's faction gains two seats, Malenkov's loses one")
f('or6', 'The Reorganised Organs', 35, 8, ['SOV_Stalin_Further_Investigate_The_Mingrelian_Affair|SOV_Stalin_Lean_on_Beria'],
  rew=['add_political_power = 50', 'add_to_variable = { SOV_sotu_decryption_factor = 0.05 tooltip = SOV_BRZ_sotu_decryption_factor_tt } SOV_sotu_ensure = yes hidden_effect = { force_update_dynamic_modifier = yes }'],
  d="December 1952: the Leader himself draws up the new structure of the MGB, with a Chief Intelligence Directorate and a bureau for 'special tasks' abroad.",
  say="Decryption +5% (State of the Union); political power +50")

# the court (right of the spine)
f('co0', 'Recall Khrushchev to Moscow', 42, 3, ['sp2'], days=35, av=DATE('1949.12.16', 'It is after 16 December 1949'),
  rew=[SEAT('SOV_s49_co0_tt', "Khrushchev leaves Kiev to run the Moscow party; Popov, Malenkov's man, loses the Moscow seat.", ('in', 'khrushchev', 'moscow')), REL('khrushchev', 10)],
  d="The Leader wants a counterweight to Malenkov and Beria, and Khrushchev is the only man in the Politburo who has never plotted with either.",
  say="Khrushchev takes the Moscow seat from Popov (Malenkov's faction -1)")
f('SOV_Stalin_Elevate_Malenkov', 'Elevate Malenkov', 41, 4, ['co0'], rew=['SOV_succession_elevate_malenkov = yes', REL('malenkov', 15)],
  d="Malenkov writes the Leader's reports, keeps the cadres files and will give the main report to the next Congress.",
  say="Pervukhin enters on a new security seat: Malenkov's faction gains a seat")
f('co2', 'The Kolkhoz Amalgamation', 43, 4, ['co0'], rew=[FARM(0.025), REL('khrushchev', 10), OPN('ukrainian', -3)],
  d="Khrushchev's campaign merges 254,000 collective farms into 97,000, each with a Party cell and a machine-tractor station.",
  say="Farm bonus +2.5%; Ukrainian opinion -3")
f('co3', 'Molotov in Disgrace', 45, 3, days=5, av=AUTO('on 4 March 1949, when Molotov leaves the Foreign Ministry', 6, '1949.3.4'), rew=['add_political_power = 25'],
  d="Molotov signed the pact with Ribbentrop and stood beside the Leader for thirty years. His wife has been arrested.",
  say="Dated event (4 March 1949): exile Polina Zhemchuzhina (Molotov's standing -30) or spare her")
f('co4', 'The Agro-Towns', 43, 6, ['co2'], days=5, av=AUTO('in March 1951, if the kolkhozes were merged, when Pravda prints Khrushchev\'s speech', 5, '1951.3.4', 'has_completed_focus = SOV_s49_co2'), rew=['add_political_power = 25'],
  d="Khrushchev has published his plan to turn villages into towns.",
  say="Dated event (March 1951, after the amalgamation): Pravda corrects Khrushchev, or the first agro-towns are built in Moscow oblast (farm bonus, a civilian factory)")
f('co5', 'Vlasik and Poskrebyshev', 42, 8, ['SOV_Stalin_Elevate_Malenkov|co4'], av=DATE('1952.12.1', 'It is after 1 December 1952'),
  rew=['add_political_power = 100', 'add_stability = -0.02', REL('beria', -10), REL('malenkov', -10)],
  d="General Vlasik guarded the Leader for twenty-five years, Poskrebyshev kept his door for twenty. One is arrested, the other dismissed. Nobody now stands between the Leader and the MGB.",
  say="Political power +100; Beria and Malenkov lose their channels to Stalin")

# the armed forces (top left, clear of the Troika branch)
f('ar0', "Stalin's Army", 27, 0, rew=[ADD('SOV_s49_standing_army'), 'army_experience = 25'],
  d="Five million men under arms, the Group of Soviet Forces in Germany at full strength, and no demobilisation while the Americans sit in Frankfurt.",
  say="State of the Union: Stalin's Standing Army")
f('ar1', 'First Lightning', 25, 1, ['ar0'], days=35, av=DATE('1949.8.29', 'It is after 29 August 1949'),
  rew=['add_nuclear_bombs = 1', TB('nuclear_weapons'), AT(2087, 'infrastructure', 1), E_ATOM],
  d="RDS-1, the 'article', is on its tower at the Semipalatinsk range.",
  say="A nuclear bomb; nuclear weapons research bonus. Event: credit Beria (Pervukhin's vote moves to Beria) or Kurchatov's scientists (research +4%)")
f('ar2', 'The AK-47 at Izhevsk', 29, 1, ['ar0'], rew=[TB('infantry_weapons', 2), AT(399, 'arms_factory', 2, 2)],
  d="Sergeant Kalashnikov's rifle goes into production at the Izhevsk Machine-Building Plant.",
  say="Infantry weapons research bonus x2; two military factories in Udmurtia")
f('ar3', 'The Tu-4 at Kazan', 24, 2, ['ar1'], rew=[TB('bomber_strategic'), AT(249, 'arms_factory', 1, 1), 'air_experience = 25'],
  d="Tupolev's copy of the B-29, rivet for rivet, rolls out of Kazan Aircraft Plant No. 22 to carry the bomb.",
  say="Strategic bomber research bonus; a military factory in Kazan")
f('ar4', 'The MiG-15 at Gorky', 26, 2, ['ar1|ar2'], rew=[TB('air_single_engine', 2), AT(252, 'arms_factory', 1, 1)],
  d="Mikoyan and Gurevich's fighter, with a copy of the Rolls-Royce Nene the British sold us, comes off the line at Gorky Plant No. 21.",
  say="Single-engine air research bonus x2; a military factory in Gorky")
f('ar5', 'The T-54 at Nizhny Tagil', 28, 2, ['ar2'], rew=[TB('armor_medium', 2), AT(653, 'arms_factory', 2, 2), UNIT(219, '4-ya Gvardeyskaya Kantemirovskaya Tankovaya Diviziya', 'Gvardeyskaya Tankovaya Diviziya', 0.4)],
  d="Uralvagonzavod turns out the T-54 by the thousand. The Kantemirovka division gets the first of them.",
  say="Medium tank research bonus x2; two military factories in Sverdlovsk; the Kantemirovka Guards tank division")
f('ar6', 'The Ten-Year Shipbuilding Plan', 30, 2, ['ar2'], rew=[ADD('SOV_s49_big_fleet'), AT(195, 'dockyard', 2, 2), AT(197, 'dockyard', 2, 2), TB('screen_hull_heavy'), 'navy_experience = 50'],
  d="Admiral Kuznetsov asked for carriers; the Leader gave him cruisers. Fourteen Sverdlovs are building at Leningrad and Nikolayev.",
  say="State of the Union: The Ten-Year Shipbuilding Plan; two dockyards each in Leningrad and Nikolayev; heavy cruiser research bonus")
f('ar7', 'RDS-2 and RDS-3', 24, 3, ['ar3'], av=DATE('1951.9.24', 'It is after 24 September 1951'), rew=['add_nuclear_bombs = 3', TB('nuclear_weapons')],
  d="The second Soviet bomb is a Soviet design, not a copy, and the third is dropped from a Tu-4.",
  say="Three nuclear bombs; nuclear weapons research bonus")
f('ar8', 'Kapustin Yar', 26, 3, ['ar4'], rew=[AT(236, 'rocket_site', 2, 2), TB('rocketry_missile', 2)],
  d="Korolev's R-1 and R-2, built from the German V-2, fly from the Astrakhan steppe.",
  say="Two rocket sites in Astrakhan; missile research bonus x2")
f('ar9', 'The Mechanised Divisions', 28, 3, ['ar5'], days=75,
  rew=[UNIT(219, '1-ya Gvardeyskaya Mekhanizirovanaya Diviziya', 'Gvardeyskaya Mekhanizirovanaya Diviziya'), UNIT(219, '2-ya Gvardeyskaya Mekhanizirovanaya Diviziya', 'Gvardeyskaya Mekhanizirovanaya Diviziya'),
       TB('infantry_vehicles'), AT(221, 'arms_factory', 1, 1)],
  d="The rifle divisions of the war become mechanised divisions on BTR-152 carriers.",
  say="Two Guards mechanised divisions; infantry vehicle research bonus; a military factory in Kharkov")
f('ar10', 'Project 82: The Stalingrad Battlecruisers', 30, 3, ['ar6'], days=75, av=DATE('1951.12.31', 'It is after 31 December 1951'),
  rew=[AT(197, 'dockyard', 2, 2), AT(214, 'dockyard', 1, 1), TB('screen_hull_heavy', 2), TB('naval_weapon'), COST(3)],
  d="The Leader's own ships: 40,000 tonnes, 305 mm guns, 35 knots. Three are laid down at Nikolayev, Molotovsk and Leningrad.",
  say="Three dockyards (Nikolayev, Molotovsk); heavy hull research bonus x2, naval weapons bonus; monthly expenses +3")
f('ar11', 'The Berkut Decree', 25, 4, ['ar7|ar8'], days=75, av=DATE('1950.8.9', 'It is after 9 August 1950'),
  rew=[AT(219, 'anti_air_building', 3), AT(244, 'anti_air_building', 3), AT(244, 'radar_station', 2), TB('rocketry_sam', 2), COST(2), REL('beria', 10)],
  d="Beria's Third Main Directorate and his son Sergo's design bureau will ring Moscow with surface-to-air missiles.",
  say="Anti-air +3 in Moscow and Moscow oblast, radar +2; surface-to-air research bonus x2; monthly expenses +2")
f('ar12', 'The January Conference', 28, 5, ['ar9|ar10'], av=DATE('1951.1.9', 'It is after 9 January 1951'),
  rew=[ADD('SOV_s49_unified_command'), 'every_country = { limit = { check_variable = { Sphere_Leader = SOV.id } } army_experience = 15 add_war_support = 0.05 }'],
  d="The Leader has summoned the party leaders and defence ministers of the people's democracies: their armies must be ready to fight in Europe within three years.",
  say="State of the Union: The People's Democracies Rearm; every sphere member gains army experience and war support")

# the economy: the Great Construction Projects of Communism (top right)
f('ec0', 'The Transformation of Nature', 51, 0, rew=[FARM(0.025), AT(2088, 'agri_industrial_complex', 1, 1), AT(239, 'agri_industrial_complex', 1, 1)],
  d="Eight great shelterbelts, 5,300 km of trees from the Urals to the Caspian, will stop the dry winds that bring famine to the Volga.",
  say="Farm bonus +2.5%; agro-complexes in Stalingrad and Saratov oblasts")
f('ec1', 'The Volga-Don Canal', 49, 1, ['ec0'], days=75, rew=[AT(2088, 'water_infrastructure', 1, 1), AT(218, 'water_infrastructure', 1, 1), AT(218, 'infrastructure', 1), COST(1)],
  d="101 kilometres and thirteen locks join the Volga to the Don at Kalach, dug by 100,000 prisoners of Volgodonstroi.",
  say="Water works in Stalingrad and Rostov oblasts; infrastructure +1 in Rostov; monthly expenses +1")
f('ec2', 'The Great Construction Projects', 51, 1, ['ec0'], av=DATE('1950.8.21', 'It is after 21 August 1950'), rew=[ADD('SOV_s49_great_projects'), COST(2)],
  d="The decrees of August and September 1950: two hydroelectric stations on the Volga, a canal through the Kara Kum and another across the Ukrainian steppe.",
  say="State of the Union: The Great Construction Projects of Communism; monthly expenses +2")
f('ec3', 'Moscow State University', 53, 1, ['ec0'], days=75, rew=[ADD('SOV_s49_seven_sisters'), AT(219, 'office_park', 2, 2)],
  d="The tallest building in Europe rises on the Lenin Hills, the largest of the Leader's seven sisters.",
  say="State of the Union: The Seven Sisters; two office parks in Moscow")
f('ec4', 'The Tsimlyansk Reservoir', 49, 2, ['ec1'], rew=[AT(218, 'renewable_powerplant', 1, 1), AT(218, 'agri_industrial_complex', 1, 1)],
  d="The dam on the Don feeds the canal and waters 750,000 hectares of the Rostov steppe.",
  say="A power plant and an agro-complex in Rostov oblast")
f('ec5', 'The Kuibyshev Station', 51, 2, ['ec2'], days=75, rew=[AT(251, 'renewable_powerplant', 2, 3), AT(251, 'water_infrastructure', 1), 'add_manpower = -20000'],
  d="The largest power station in the world, across the Volga at Zhiguli, built by the prisoners of Kuneevlag.",
  say="Two power plants and a water works in Kuybyshev; manpower -20,000")
f('ec6', 'The Stalingrad Station', 53, 2, ['ec2'], rew=[AT(217, 'renewable_powerplant', 2, 2), OPN('russian', 3)],
  d="A second Volga dam, at the city that bears the Leader's name.",
  say="Two power plants in Stalingrad")
f('ec7', 'The Main Turkmen Canal', 49, 3, ['ec4|ec5'], days=75,
  rew=[AT(2094, 'water_infrastructure', 1, 1), AT(2098, 'water_infrastructure', 1, 1), AT(874, 'water_infrastructure', 1, 1), COST(3),
       GAMBLE(10, 11, 60, 365, tt('SOV_s49_ec7_tt', 'In a year we will know whether the canal holds against the Kara Kum.'))],
  d="1,100 km from the Amu Darya to Krasnovodsk across the Kara Kum desert.",
  say="Water works in Karakalpakia, Tashauz and Krasnovodsk; monthly expenses +3. A year later: water reaches Kazandzhik (2 agro-complexes in Mary) or the sands bury it")
f('ec8', 'The South Ukrainian Canal', 51, 3, ['ec5'], rew=[AT(196, 'renewable_powerplant', 1, 2), AT(196, 'water_infrastructure', 1), AT(137, 'agri_industrial_complex', 1, 1), OPN('ukrainian', 5)],
  d="The Kakhovka dam on the Dnieper and a canal to water the steppe down to Kerch.",
  say="A power plant and water works at Kherson; an agro-complex in Crimea; Ukrainian opinion +5")
f('ec9', 'Construction 501', 53, 3, ['ec6'], days=75, rew=[AT(579, 'infrastructure', 2), AT(568, 'infrastructure', 2), AT(568, 'steel_factory', 1, 1), COST(2), 'add_stability = -0.02'],
  d="1,300 km of railway from Salekhard to Igarka through the permafrost, to bring Norilsk's nickel to the sea.",
  say="Infrastructure +2 in Yamal and Krasnoyarsk; a Norilsk steelworks; monthly expenses +2; stability -2%")
f('ec10', 'The August Session', 50, 4, ['ec7|ec8'], days=35, rew=[E_LYS],
  d="Lysenko against the geneticists, and the physicists waiting their turn.",
  say="Event: Michurinist Biology (political power, agriculture slower) or protect the physicists (research +4%)")
f('SOV_Stalin_Hold_The_Pavlovian_Session', 'The Pavlovian Session', 52, 4, ['ec8|ec9'], av=DATE('1950.6.28', 'It is after 28 June 1950'),
  rew=[old_part('SOV_Stalin_Hold_The_Pavlovian_Session', 'completion_reward')],
  d="The Academies of Sciences and of Medicine meet to make Pavlov's reflexes the only Soviet psychology.",
  say="Kept from the old tree: the Pavlovian Session (timed idea, two years)")
f('ec12', 'The March Price Cuts', 51, 5, ['ec10|SOV_Stalin_Hold_The_Pavlovian_Session'], av=DATE('1950.3.1', 'It is after 1 March 1950'), rew=[E_PRICES],
  d="Every first of March, the Council of Ministers lowers prices.",
  say="Event: State of the Union: The March Price Cuts (stability +5%); monthly expenses +2")

# abroad (bottom, clear of the Troika branch). Rewritten 9 Dec 2026 after review: new content, the old structure dropped;
# only ids other files use are kept, with new names and rewards where nothing else depends on their effects.

# events for the diplomacy branches
E_BERLIN = ev(28, 'The Jessup-Malik Talks',
    "At the United Nations, Ambassador Malik has told the American Jessup that the blockade could end if the Western powers postpone their West German state. The Americans fly 8,000 tonnes a day into Tempelhof; the blockade is costing us more than it costs them.",
    CONGRESS,
    [('Lift it on 12 May, and call it a victory.', 'add_political_power = 50 add_threat = -3 ' + OP('USA', 'small_increase')),
     ('Hold on through another winter.', 'add_threat = 3 add_war_support = 0.03 ' + OP('USA', 'medium_decrease') + ' ' + OP('WGR', 'medium_decrease') + ' ' + COST(2))])
E_GDR = ev(23, 'Ulbricht or Grotewohl',
    "The new republic has a president, Pieck, a prime minister, Grotewohl of the old SPD, and a General Secretary, Walter Ulbricht, who spent the war in Moscow and answers to it. Karlshorst asks which of them should run the country.",
    CONGRESS,
    [("Ulbricht. He knows who saved him.", 'if = { limit = { country_exists = DDR } DDR = { increase_faction_influence_ULBRICHT_GRUPPE = yes increase_faction_influence_MOSCOW_FACTION = yes add_stability = -0.03 } }'),
     ("Grotewohl. The Germans need a German face.", 'if = { limit = { country_exists = DDR } DDR = { increase_faction_influence_SPD = yes add_stability = 0.05 } } ' + OP('DDR', 'small_increase'))])
E_KIM = ev(21, 'Kim Il Sung in Moscow',
    "Kim has come to Moscow in secret. He swears the South will rise the moment his tanks cross the 38th parallel, and that the Americans will not come. The Leader has read the Acheson speech: Korea is outside the American perimeter.",
    CONGRESS,
    [('Yes, if Mao agrees. He will send the infantry, we will send the tanks.', 'set_country_flag = SOV_s49_kim_greenlit KPA = { army_experience = 25 add_equipment_to_stockpile = { type = infantry_equipment amount = 10000 producer = SOV } } ' + OP('KPA', 'large_increase')),
     ('Not yet. Build the army first.', 'KPA = { add_stability = 0.05 } add_political_power = 25 ' + OP('KPA', 'small_decrease'))])
E_ZHOU = ev(20, 'Zhou Enlai at Sochi',
    "The Americans have landed at Inchon and are driving on the Yalu. Zhou Enlai has flown to the Leader's dacha at Sochi: China will send its volunteers only if Soviet aircraft cover them from the first day.",
    PARADE,
    [('The MiGs fly from the first day.', OP('PRC', 'large_increase') + ' add_threat = 2 set_country_flag = SOV_s49_air_cover'),
     ('In two months. Not before.', OP('PRC', 'large_decrease') + ' add_political_power = 50')])
E_HO = ev(22, "Ho Chi Minh's Long Walk",
    "Ho Chi Minh has walked through the jungle to China and taken the train to Moscow. The Leader receives him once, and asks why the Vietnamese have not yet carried out a land reform.",
    CONGRESS,
    [('Vietnam is Mao\'s business. Let China arm him.', OP('PRC', 'small_increase') + ' ' + OP('VIN', 'small_increase')),
     ('We will arm the Viet Minh ourselves.', 'if = { limit = { country_exists = VIN } VIN = { add_equipment_to_stockpile = { type = infantry_equipment amount = 5000 producer = SOV } } } ' + OP('VIN', 'large_increase') + ' ' + OP('FRA', 'medium_decrease'))])
E_DRAVA = ev(24, 'Shots on the Drava',
    "A Hungarian patrol has fired across the Drava; Yugoslav border guards answered with mortars. This year alone the border has seen more than two hundred incidents.",
    PARADE,
    [('Answer with artillery. Let Belgrade feel it.', OP('YUG', 'large_decrease') + ' add_war_support = 0.03 add_threat = 2 if = { limit = { country_exists = HUN } HUN = { army_experience = 10 } }'),
     ('Tell Rakosi to keep his men in their trenches.', 'add_threat = -1 ' + OP('YUG', 'small_increase'))])
E_ABADAN = ev(25, 'Tankers for Abadan',
    "Mossadegh has nationalised the Anglo-Iranian Oil Company and the Royal Navy is stopping every tanker that leaves Abadan. His ambassador asks whether Soviet tankers would sail.",
    CONGRESS,
    [('They will sail.', OP('PER', 'large_increase') + ' ' + OP('ENG', 'medium_decrease') + ' add_threat = 1'),
     ('The Caspian has no outlet to Abadan. Tell him so.', 'add_political_power = 25')])
E_TUDEH_OK = ev(26, 'The Tudeh Rising',
    "Tudeh crowds hold the centre of Tehran; officers of the party's secret military network have seized the radio station. The Shah has fled to Baghdad.",
    PARADE, [('Recognise the new government.', 'if = { limit = { country_exists = PER } PER = { add_popularity = { ideology = communism popularity = 0.25 } add_stability = -0.15 } } ' + OP('PER', 'large_increase'))])
E_TUDEH_BAD = ev(27, 'The Officers Are Caught',
    "General Zahedi's police have found a list of six hundred Tudeh officers. The party is broken, and the Shah is stronger than before.",
    PURGE, [('A pity.', 'if = { limit = { country_exists = PER } PER = { add_popularity = { ideology = communism popularity = -0.05 } } } ' + OP('PER', 'medium_decrease'))])
E_DOCKERS = ev(29, 'The Marseille Docks',
    "The CGT dockers of Marseille and Toulon refuse to load arms for Indochina. Maurice Thorez asks Moscow whether the party should call a general strike.",
    CONGRESS,
    [('A general strike.', 'if = { limit = { country_exists = FRA } FRA = { set_country_flag = SOV_DOCKER_STRIKES add_stability = -0.05 add_popularity = { ideology = communism popularity = 0.03 } } } ' + OP('FRA', 'medium_decrease')),
     ('Keep to the peace campaign. No strikes.', 'if = { limit = { country_exists = FRA } FRA = { add_popularity = { ideology = communism popularity = 0.02 } } }')])

E_KAESONG = ev(31, 'Talks at Kaesong',
    "Malik has proposed a ceasefire on the radio, and the delegations meet in a teahouse at Kaesong. The front has not moved in months. Mao wants peace; the Leader is in no hurry.",
    CONGRESS,
    [('Let the talks drag on. Every month bleeds the Americans.', ''), ('Push for an armistice.', '')])
E_ULBRICHT = ev(32, "Ulbricht's Request",
    "Walter Ulbricht asks the Politburo for leave to proclaim the 'planned construction of socialism' at his party conference: collective farms, heavy industry, higher norms, and a fight against the churches.",
    CONGRESS,
    [('Granted.', ''), ('Not yet. Germany may still be united on our terms.', 'if = { limit = { country_exists = DDR } DDR = { add_stability = 0.05 } }')])
# which milestone each option of a dated event completes (None: that answer completes nothing)
COMPLETES = {1: ['SOV_Stalin_Purge_the_Leningrad_Dissenters'] * 2, 2: ['sp2'] * 2, 4: ['or3'] * 2, 5: ['co4'] * 2, 6: ['co3'] * 2,
             8: ['SOV_Stalin_Arrest_The_Treasonous_Doctors'] * 2, 17: ['SOV_Stalin_The_Sino_Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance'] * 2,
             22: ['SOV_Recognize_NV_Sovereignty'] * 2, 21: ['SOV_Stalin_Prepare_For_the_Korean_War', None], 20: ['SOV_Stalin_Establish_the_64th_Fighter_Aviation_Corps', None],
             31: ['ab5', 'ab6'], 28: ['ab7'] * 2, 23: ['SOV_Stalin_The_German_Question'] * 2, 32: ['g5', None], 13: ['ab10'] * 2, 25: ['ab18'] * 2}

# decisions: the purge trials across the camp, and the war plan against Yugoslavia
TRIAL = lambda tag, i, name, desc: (f'SOV_s49_trial_{i}', name, desc, 50, f'country_exists = {tag}', f'{tag} = {{ check_variable = {{ Sphere_Leader = SOV.id }} }}',
    f'{tag} = {{ add_stability = 0.05 add_popularity = {{ ideology = communism popularity = 0.03 }} }} {OP(tag, "medium_decrease")} add_to_variable = {{ SOV_s49_trials = 1 tooltip = SOV_s49_trials_tt }}', 3)
DECISIONS = [
    ('SOV_s49_titoists_cat', 'Titoists in the People\'s Democracies', 'generic_operation', F('SOV_s49_cominform'), [
        TRIAL('HUN', 'rajk', 'The Rajk Trial', 'Laszlo Rajk, Hungary\'s foreign minister, confesses in Budapest to spying for Tito and the Americans.'),
        TRIAL('BUL', 'kostov', 'The Kostov Trial', 'Traicho Kostov, Bulgaria\'s deputy premier, retracts his confession in court. He is hanged anyway.'),
        TRIAL('ALB', 'xoxe', 'The Fall of Koci Xoxe', 'Hoxha\'s interior minister, the man of the Yugoslav connection, is shot in Tirana.'),
        TRIAL('POL', 'gomulka', 'Arrest Gomulka', 'Wladyslaw Gomulka, Poland\'s \'national\' communist, is arrested. Bierut will not put him on trial.'),
        TRIAL('ROM', 'patrascanu', 'The Patrascanu Case', 'Lucretiu Patrascanu, who led the Romanian party through the war, is held without trial as a Titoist.'),
    ]),
    ('SOV_s49_yugoslavia_cat', 'The Liberation of Yugoslavia', 'generic_operation', F('SOV_s49_yug_open'), [
        ('SOV_s49_yug_buildup', 'Build Up on the Yugoslav Border', 'Hungary doubles its army; Soviet divisions move into Hungary, Romania and Bulgaria.', 75, None, 'country_exists = YUG',
         ' '.join(f'if = {{ limit = {{ country_exists = {t} }} {t} = {{ army_experience = 10 capital_scope = {{ create_unit = {{ division = "division_template = \\"Strelkovaya Diviziya\\" start_experience_factor = 0.3" owner = SOV }} }} }} }}' for t in ('HUN', 'ROM', 'BUL'))
         + ' set_country_flag = SOV_s49_yug_buildup add_war_support = 0.05 ' + OP('YUG', 'large_decrease'), 2),
        ('SOV_s49_yug_war', 'Liberate Yugoslavia', 'The camp marches on Tito. Hungary, Romania and Bulgaria join the war.', 100, F('SOV_s49_yug_buildup'), 'country_exists = YUG NOT = { has_war_with = YUG }',
         'declare_war_on = { target = YUG type = topple_government } ' + ' '.join(f'if = {{ limit = {{ country_exists = {t} }} {t} = {{ add_to_war = {{ targeted_alliance = SOV enemy = YUG }} }} }}' for t in ('HUN', 'ROM', 'BUL')), 0),
    ]),
]

# Asia
f('ab0', 'The Chinese Revolution', 36, 13, days=5, av=AUTO('on 1 October 1949', None, '1949.10.1', complete='ab0'), rew=[OP('PRC', 'medium_increase'), 'add_political_power = 25'],
  d="Mao has proclaimed the People's Republic from the Gate of Heavenly Peace. Six hundred million Chinese have joined the camp, and Mao is not a man who takes orders.",
  say="Dated (1 October 1949): Chinese opinion up")
f('SOV_Stalin_The_Sino_Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance', "Mao's Price", 34, 14, ['ab0'], days=5, av=AUTO('on 14 February 1950, when the treaty is signed', 17, '1950.2.14'),
  rew=['news_event = { id = SOV_PRC_Treaty.1 days = 1 }'],
  d="Thirty years of friendship, alliance and mutual assistance, signed after two months of haggling over a railway, two ports and the tungsten of Xinjiang.",
  say="Dated event (14 February 1950): keep Port Arthur and the Xinjiang companies (military access, a refinery at Alma-Ata, Chinese opinion down) or hand them back")
f('a7', 'The 156 Projects', 34, 15, ['SOV_Stalin_The_Sino_Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance'],
  rew=['if = { limit = { country_exists = PRC } PRC = { random_owned_controlled_state = { add_extra_state_shared_building_slots = 2 add_building_construction = { type = industrial_complex level = 2 instant_build = yes } } '
       'random_owned_controlled_state = { add_extra_state_shared_building_slots = 1 add_building_construction = { type = arms_factory level = 1 instant_build = yes } } add_tech_bonus = { name = SOV_s49_specialists bonus = 0.5 uses = 2 category = industry } } } ',
       OP('PRC', 'large_increase'), COST(2)],
  d="Soviet engineers will build China's first heavy industry: steel at Anshan, tractors at Luoyang, aircraft at Shenyang. 10,000 specialists go east.",
  say="China gains two civilian factories, a military factory and an industry research bonus x2; Chinese opinion up; monthly expenses +2")
f('SOV_Recognize_NV_Sovereignty', "Ho Chi Minh's Long Walk", 36, 14, ['ab0'], days=5, av=AUTO('on 30 January 1950, when Ho asks for recognition', 22, '1950.1.30'),
  rew=[old_part('SOV_Recognize_NV_Sovereignty', 'completion_reward')],
  d="The Democratic Republic of Vietnam asks to be recognised. Its president has come to Moscow on foot and by train.",
  say="Dated event (30 January 1950): Vietnam is recognised; leave it to Mao, or arm the Viet Minh ourselves (5,000 rifles, French opinion down)")
f('SOV_Stalin_Prepare_For_the_Korean_War', "Kim's Forty-Eight Telegrams", 38, 14, ['ab0'], days=5, av=AUTO('in April 1950, when Kim comes to Moscow, if you say yes', 21, '1950.4.10'),
  rew=[old_part('SOV_Stalin_Prepare_For_the_Korean_War', 'completion_reward')],
  d="Kim Il Sung has asked forty-eight times. On 30 January the Leader cables Pyongyang: he is ready to help.",
  say="Dated event (April 1950): yes, if Mao agrees (completes this: money, buildings, 10,000 rifles for North Korea), or not yet (the arming decision stays open)")
f('SOV_Stalin_Establish_the_64th_Fighter_Aviation_Corps', 'Zhou Enlai at Sochi', 38, 15, ['SOV_Stalin_Prepare_For_the_Korean_War'], days=5,
  av=AUTO('in October 1950, once the war is on, if you promise air cover', 20, '1950.10.9', 'has_global_flag = korean_war'),
  rew=[old_part('SOV_Stalin_Establish_the_64th_Fighter_Aviation_Corps', 'completion_reward'), AT(408, 'air_base', 2)],
  d="China will fight in Korea, if we cover it from the air.",
  say="Dated event (October 1950, once the war is on): air cover from the first day completes this (the 64th Fighter Aviation Corps, volunteers, air bases at Vladivostok; China pleased, threat +2), or in two months (China furious)")
f('ab5', 'Bleed the Americans', 37, 16, ['SOV_Stalin_Establish_the_64th_Fighter_Aviation_Corps'], ex=['ab6'], days=5, av=AUTO('in July 1951, when the talks open at Kaesong', 31, '1951.7.10', 'has_global_flag = korean_war'),
  rew=['set_country_flag = SOV_st_prolong_korea', 'KPA = { add_equipment_to_stockpile = { type = infantry_equipment amount = 5000 producer = SOV } }', 'if = { limit = { country_exists = USA } USA = { add_stability = -0.03 add_war_support = -0.05 } }', OP('PRC', 'small_decrease')],
  d="Every month the Americans bleed in Korea is a month they are not in Europe. The prisoner question can be argued for years.",
  say="5,000 rifles for Korea; American stability -3% and war support -5%; Chinese opinion down")
f('ab6', 'The Panmunjom Talks', 39, 16, ['SOV_Stalin_Establish_the_64th_Fighter_Aviation_Corps'], ex=['ab5'], days=5, av=('Happens in July 1951, when the talks open at Kaesong: completed by event', 'always = no'),
  rew=['set_country_flag = SOV_st_korea_armistice', 'add_political_power = 75', 'add_threat = -2', OP('PRC', 'medium_increase')],
  d="The front has not moved in a year, and the Chinese want peace.", say="Political power +75, threat -2; Chinese opinion up")

# Germany
f('ab7', 'The Berlin Blockade', 43, 13, days=5, av=AUTO('in April 1949, when Malik answers Jessup', 28, '1949.4.20'), rew=['add_political_power = 25'],
  d="Eleven months of the airlift have broken nothing but our reputation.", say="Dated event (April 1949): lift it on 12 May (threat -3) or hold on through another winter (threat +3, war support, expenses)")
f('SOV_Stalin_The_German_Question', 'The German Democratic Republic', 42, 14, ['ab7'], days=5, av=AUTO('on 7 October 1949', 23, '1949.10.7'),
  rew=['add_faction_power_projection = 10'],
  d="Pieck and Grotewohl proclaim a German state in the Soviet zone.", say="Dated event (7 October 1949): back Ulbricht (the Moscow faction gains in the SED) or Grotewohl (East German stability)")
f('SOV_Stalin_Interfere_in_the_1949_West_German_Election', 'The West German Elections', 44, 14, ['ab7'], days=5, av=AUTO('in June 1949, as the campaign opens', None, '1949.6.15', complete='SOV_Stalin_Interfere_in_the_1949_West_German_Election'),
  rew=[old_part('SOV_Stalin_Interfere_in_the_1949_West_German_Election', 'completion_reward')],
  d="Adenauer's Christian Democrats or Schumacher's Social Democrats: either way, the MGB has money for the KPD.",
  say="Dated (June 1949, before the 14 August vote): the MGB report on the West German elections, interfere or stay out (game rule SOV_1949_german_election)")
f('g3', 'SAG Wismut', 41, 15, ['SOV_Stalin_The_German_Question'],
  rew=['add_nuclear_bombs = 1', TB('nuclear_weapons'), 'if = { limit = { country_exists = DDR } DDR = { add_stability = -0.05 } } ' + OP('DDR', 'medium_decrease')],
  d="200,000 Germans dig uranium in the Erzgebirge for the Soviet bomb, under armed guard, in mines with no ventilation.",
  say="A nuclear bomb; nuclear weapons research bonus; East German stability -5%, opinion down")
f('ab9', "The Barracked People's Police", 43, 15, ['SOV_Stalin_The_German_Question'], av=DATE('1952.7.1', 'It is after 1 July 1952'),
  rew=['set_country_flag = SOV_st_kvp_founded', 'if = { limit = { country_exists = DDR } DDR = { army_experience = 25 add_equipment_to_stockpile = { type = infantry_equipment amount = 5000 producer = SOV } } }'],
  d="An East German army in all but name: 50,000 men in barracks, in Soviet-pattern uniforms.", say="The GDR gains 5,000 rifles and army experience")
f('g5', 'Build Socialism in the GDR', 45, 15, ['SOV_Stalin_The_German_Question|SOV_Stalin_Interfere_in_the_1949_West_German_Election'], days=5, av=AUTO('in July 1952, if you grant Ulbricht his request', 32, '1952.7.1'),
  rew=['set_country_flag = SOV_s49_gdr_hardline', 'if = { limit = { country_exists = DDR } DDR = { add_popularity = { ideology = communism popularity = 0.05 } add_stability = -0.10 increase_faction_influence_ULBRICHT_GRUPPE = yes } }', 'add_faction_power_projection = 10'],
  d="Ulbricht's Second Party Conference: collective farms, heavy industry, higher work norms, and the churches' youth groups banned.",
  say="Dated event (July 1952): Ulbricht asks leave to build socialism. Granting it completes this: East German communist popularity +5%, stability -10%; the Ulbricht group gains")

# the camp: Cominform discipline
f('c0', 'The Cominform Resolution', 47, 13, av=DATE('1949.11.29', 'It is after 29 November 1949'),
  rew=['set_country_flag = SOV_s49_cominform', 'add_political_power = 50', OP('YUG', 'medium_decrease')],
  d="'The Yugoslav Communist Party in the power of murderers and spies.' Every party in the camp must now find its own Titoists.",
  say="Opens the decisions Titoists in the People's Democracies: show trials in Hungary, Bulgaria, Albania, Poland and Romania")
f('c1', 'The Sovroms', 46, 14, ['c0'],
  rew=[COST(-3), 'if = { limit = { country_exists = ROM } ROM = { add_stability = -0.03 } } ' + OP('ROM', 'medium_decrease'), 'if = { limit = { country_exists = HUN } HUN = { add_stability = -0.02 } } ' + OP('HUN', 'small_decrease')],
  d="Sovrompetrol, Sovromtransport, Sovromlemn: half-Soviet companies that take Romanian oil and Hungarian bauxite as reparations in all but name.",
  say="Monthly expenses -3; Romanian and Hungarian stability and opinion down")
f('ab10', 'The Slansky Trial', 48, 14, ['c0'], days=5, av=AUTO('on 20 November 1952, when Gottwald asks for a verdict', 13, '1952.11.20'), rew=['add_to_variable = { SOV_s49_trials = 1 tooltip = SOV_s49_trials_tt }'],
  d="Prague prepares the largest show trial in the camp.", say="Dated event (20 November 1952): eleven death sentences (camp stability) or prison terms. Counts as a trial")
f('c3', 'The Camp Purged', 47, 15, ['c1|ab10'], av=('Three Titoists have been tried', 'check_variable = { SOV_s49_trials > 2 }'),
  rew=['every_country = { limit = { check_variable = { Sphere_Leader = SOV.id } } add_stability = 0.05 add_popularity = { ideology = communism popularity = 0.05 } }', 'add_political_power = 100'],
  d="From Tirana to Warsaw, every party has been cleansed of its 'national' communists. No one in the camp will follow Tito.",
  say="Every sphere member: stability +5%, communist popularity +5%. Needs three trials")
f('c4', 'The Stockholm Appeal', 49, 15, ['c0'], av=DATE('1950.3.19', 'It is after 19 March 1950'),
  rew=[' '.join(f'if = {{ limit = {{ country_exists = {t} }} {t} = {{ add_popularity = {{ ideology = communism popularity = 0.02 }} }} }}' for t in ('FRA', 'ITA', 'BEL', 'HOL', 'ENG', 'WGR')), 'add_threat = -2', E_DOCKERS],
  d="'We demand the outlawing of atomic weapons.' 500 million signatures, collected by the Partisans of Peace from Paris to Shanghai.",
  say="Communist popularity +2% in six Western countries; threat -2. Event: the Marseille dockers (a general strike in France or the peace campaign)")

# the Balkans: Greece (event-completed outcomes, kept) and Tito
f('SOV_Stalin_The_Percentage_Agreement', 'The Greek Question', 51, 13, days=5, av=AUTO('in August 1949, as the Democratic Army makes its last stand on Grammos', None, '1949.8.1', complete='SOV_Stalin_The_Percentage_Agreement'),
  rew=[old_part('SOV_Stalin_The_Percentage_Agreement', 'completion_reward')],
  d="Ninety per cent for Britain in Greece, as the Leader wrote on Churchill's napkin. The Democratic Army is retreating into Albania.",
  say="Dated (August 1949): the Greek Civil War choice, keep to the agreement or intervene (game rule SOV_greek_civil_war)")
f('SOV_yugoslavian_split', 'The Cominform Embargo', 55, 13, rew=[old_part('SOV_yugoslavian_split', 'completion_reward')],
  d="'I will shake my little finger, and there will be no more Tito.' Tito is still there.", say="Trade with Yugoslavia stops across the camp")
f('SOV_demand_tito_obediance', 'The Hungarian Build-Up', 54, 14, ['SOV_yugoslavian_split'], ex=['SOV_lift_the_blockade'],
  rew=['set_country_flag = SOV_s49_yug_open', 'if = { limit = { country_exists = HUN } HUN = { army_experience = 25 add_equipment_to_stockpile = { type = infantry_equipment amount = 10000 producer = SOV } } }', OP('YUG', 'large_decrease')],
  d="Rakosi will raise Hungary's army to 200,000 men, and Soviet planners draw arrows to Belgrade.",
  say="Hungary gains 10,000 rifles and army experience. Opens the decisions The Liberation of Yugoslavia (a build-up, then war with Hungary, Romania and Bulgaria). From now on, incidents on the Yugoslav border arrive as events",
  ai=RULE('SOV_yugoslavia_question', 'SOV_YUG_OBEDIENCE', True))
f('SOV_lift_the_blockade', 'Make Peace with Belgrade', 56, 14, ['SOV_yugoslavian_split'], ex=['SOV_demand_tito_obediance'], rew=[old_part('SOV_lift_the_blockade', 'completion_reward')],
  d="The embargo has hurt Bulgaria and Hungary more than Yugoslavia.", say="The embargo ends and Yugoslavia is invited back", ai=RULE('SOV_yugoslavia_question', 'SOV_YUG_RECONCILIATION', False))
f('ab14', 'The Grigulevich Plan', 54, 15, ['SOV_demand_tito_obediance'], av=DATE('1952.6.1', 'It is after June 1952'), rew=[E_TITO],
  d="The MGB has a man in Belgrade.", say="Event: send the assassin (40%: Tito dies and Yugoslavia joins the sphere; 60%: exposed, threat +2) or recall him")

# Iran
f('ab18', 'The Abadan Crisis', 57, 16, ['SOV_lift_the_blockade|ab14'], days=5, av=AUTO('in May 1951, when Iran nationalises its oil', 25, '1951.5.1'), rew=['add_political_power = 25'],
  d="Mossadegh against the Anglo-Iranian Oil Company, and the Royal Navy in the Gulf.", say="Dated event (May 1951): send Soviet tankers (Iranian opinion up, British down) or not. Then choose whom to back")
f('ab19', 'Back Mossadegh', 56, 17, ['ab18'], ex=['ab20'], rew=[OP('PER', 'medium_increase'), 'add_political_power = 25', 'if = { limit = { country_exists = PER } PER = { add_stability = 0.05 } }'],
  d="A bourgeois nationalist, but he is fighting the British.", say="Iranian opinion and stability up")
f('ab20', 'The Tudeh Officers', 58, 17, ['ab18'], ex=['ab19'],
  rew=['set_country_flag = SOV_st_backs_tudeh', 'if = { limit = { country_exists = PER } PER = { add_popularity = { ideology = communism popularity = 0.05 } add_stability = -0.05 } }',
       GAMBLE(26, 27, 30, 240, tt('SOV_s49_ab20_tt', 'In eight months the Tudeh will rise, or be caught.'))],
  d="Six hundred officers of the Iranian army belong to the Tudeh's secret military organisation. They are waiting for a signal.",
  say="Communist popularity +5% in Iran. Eight months later: the Tudeh rising (30%: communists +25%, the Shah flees) or the network is caught")

# outcomes completed by events in SovietUnion_Focus_Events.txt (sov_percentage_agreement.1, sov_turkey_in_nato.*): kept block for block
keep('SOV_Stalin_Follow_the_Percentage_Agreements', 50, 14, ['SOV_Stalin_The_Percentage_Agreement'], name='Work within the Agreements', say='Completed by the Greek event')
keep('SOV_Stalin_Soviet_Intervention_in_the_Greek_Civil_War', 52, 14, ['SOV_Stalin_The_Percentage_Agreement'], name='Throw away the Agreements', say='Completed by the Greek event')
keep('SOV_Turkish_NATO_Application', 59, 13, name="Turkey's NATO Application", say='The Turkish crisis: completed by its events, with the four below')
keep('SOV_Turkey_Fold', 58, 14, ['SOV_Turkish_NATO_Application'], name='Turkey Folds', say='Completed by event')
keep('SOV_Turkey_Defiance', 60, 14, ['SOV_Turkish_NATO_Application'], name='Turkish Defiance', say='Completed by event')
keep('SOV_Demand_Turkish_Subordination', 58, 15, ['SOV_Turkey_Fold'], name='Demand Turkish Subordination', say='Game rule SOV_turkey_question')
keep('SOV_Soviet_Turkish_Friendship_Treaty', 60, 15, ['SOV_Turkey_Defiance'], name='Soviet-Turkish Treaty of Friendship', say='The claims on Kars and Ardahan dropped')

# after Stalin: the Troika route's focuses in this tree, carried over block for block (they need stalin_dead)
keep('SOV_krushchev_visit_china', 33, 18, ['SOV_Stalin_The_Sino_Soviet_Treaty_of_Friendship_Alliance_and_Mutual_Assistance'], name='[SOV.GetLeader] Visits China', say='After Stalin: kept from the old tree')
keep('SOV_india_burma_afghanistan_visit', 35, 18, ['SOV_Recognize_NV_Sovereignty'], name='India, Burma, Afghanistan visit', say='After Stalin: kept from the old tree')
keep('SOV_establish_the_warsaw_pact', 43, 18, ['ab9'], name='Establish the Warsaw Pact', say='After Stalin: kept from the old tree')
keep('SOV_Stalin_Propose_a_neutral_unified_Austria', 45, 18, ['g5'], name='Propose a Neutral Unified Austria', say='After 1954: kept from the old tree (game rule SOV_austria_question)')
keep('SOV_Stalin_Delay_Austrian_Independence', 47, 18, ['g5'], name='Establish a Socialist Austria', say='After 1954: kept from the old tree (game rule SOV_austria_question)')

BY = {x['id']: x for x in T}
for x in T:
    if x['c'] is None: x['c'] = round(float(re.search(r'cost = ([\d.]+)', OLD[x['id']]).group(1)) * 5) if re.search(r'cost = ([\d.]+)', OLD[x['id']]) else 35
assert all(p in BY for x in T for g in x['pre'] for p in g), [p for x in T for g in x['pre'] for p in g if p not in BY]
assert len({(x['x'], x['y']) for x in T}) == len(T), sorted([(x['x'], x['y']) for x in T])
assert all(BY[p]['y'] < x['y'] for x in T for g in x['pre'] for p in g), [(x['id'], p) for x in T for g in x['pre'] for p in g if BY[p]['y'] >= x['y']]
assert not [x['id'] for x in T if 11 <= x['x'] <= 21 and x['y'] <= 3], 'under the Presidium panel'
assert not [x['id'] for x in T if x['x'] <= 30 and x['y'] >= 8], 'inside the Troika area'
assert not [x['id'] for x in T if x['x'] <= 9 and 5 <= x['y'] <= 9], 'inside the shared Five-Year Plans'
assert all(abs(a['x'] - b['x']) >= 2 for a in T for b in T if a is not b and a['y'] == b['y']), [(a['id'], b['id']) for a in T for b in T if a is not b and a['y'] == b['y'] and abs(a['x'] - b['x']) < 2]
assert all(r.strip() for x in T if not x.get('keep') for r in x['rew']), [x['id'] for x in T if not x.get('keep') and not all(r.strip() for r in x['rew'])]

FIX = {'sp0': 'GFX_generic_focus_ussr_stalin', 'sp2': 'GFX_SOV_return_stalin_stat',
       'SOV_Stalin_19th_Congress_Of_The_Communist_Party': 'GFX_SOV_rev_pol_bureau', 'SOV_Stalin_Arrest_The_Treasonous_Doctors': 'GFX_Arrest_Treasonous_Doctors',
       'sp5': 'GFX_SOV_elect_new_presidium_members', 'SOV_Stalin_Arrest_The_Beria_Clique_For_Treason': 'GFX_SOV_beria_goes_to_hell',
       'or0': 'GFX_Deport_to_the_USSR', 'SOV_Stalin_Deport_Black_Sea_Greeks': 'GFX_Deport_Black_sea_Greeks', 'or2': 'GFX_Counter_Insurgency', 'or3': 'GFX_Empower_the_State_Security_Apparatus',
       'SOV_Stalin_Further_Investigate_The_Mingrelian_Affair': 'GFX_Stalin_Further_Investigate_The_Mingrelian_Affair', 'SOV_Stalin_Lean_on_Beria': 'GFX_Establish_the_Malenkov_Khrushchev_and_Beria_Troika',
       'or6': 'GFX_SOV_reorg_kgb', 'co0': 'GFX_generic_focus_ussr_moscow_line', 'SOV_Stalin_Elevate_Malenkov': 'GFX_SOV_malenkov_premier', 'co2': 'GFX_SOV_development_of_virgin_and_fallow_lands',
       'co3': 'GFX_Replace_Molotov_With_Kosygin', 'co4': 'GFX_SOV_return_stalin_agroculture_methods', 'co5': 'GFX_Reshuffle_the_politburo',
       'ar0': 'GFX_Generic_Stalin', 'ar1': 'GFX_Nuclear_war', 'ar3': 'GFX_Tu_16', 'ar4': 'GFX_focus_soviet_mig_15', 'ar5': 'GFX_T_55', 'ar6': 'GFX_BluewaterNavy',
       'ar7': 'GFX_hydrogen_bomb', 'ar9': 'GFX_Purchase_BTR_60s', 'ar10': 'GFX_Battleship', 'ar11': 'GFX_SOV_Improve_Ground_Based_Air_Defence_Network', 'ar12': 'GFX_goal_ussr_comecon',
       'ec1': 'GFX_Irrigation_Canals', 'ec2': 'GFX_SOV_Continue_Stalins_Central_Asian_Canals', 'ec5': 'GFX_SOV_finish_the_volzhskaya_hydroelectric_power_station',
       'ec6': 'GFX_SOV_commission_more_hydroelectric_power_plants', 'ec7': 'GFX_karakum_canal', 'ec8': 'GFX_Hydroelectric_Dam_Development', 'ec9': 'GFX_Build_New_Railways',
       'ec12': 'GFX_SOV_Analyse_the_results_of_stalin_five_years_plan', 'ab0': 'GFX_Sino_Korean_Deal',
       'SOV_Stalin_Establish_the_64th_Fighter_Aviation_Corps': 'GFX_SOV_adopt_the_mig_15', 'ab5': 'GFX_focus_korean_war', 'ab6': 'GFX_KoreanDMZCrisis', 'ab14': 'GFX_kill_tito',
       'SOV_demand_tito_obediance': 'GFX_Crush_Yugoslavia', 'SOV_lift_the_blockade': 'GFX_Develop_Yugoslavia', 'a7': 'GFX_PRC_50s_Guaranteeing_the_leadership_of_the_USSR_in_the_socialist_camp',
       'g3': 'GFX_Stalin_Catch_Up_with_Western_Atomic_Research', 'c0': 'GFX_SOV_dissolve_the_cominform', 'c3': 'GFX_Purge_Disloyal_Officers_1', 'c1': 'GFX_SOV_Overhual_Oil_Refineries_in_the_Caucasus',
       'ab7': 'GFX_Accept_Free_City_of_Berlin', 't3': 'GFX_Yugoslav_Soldiers', 'ab20': 'GFX_TheIranianCrisis'}
used = set(FIX.values())
for x in T:
    oi = re.search(r'\n\t\ticon = (\w+)', OLD[x['id']]).group(1) if x['id'] in OLD else None
    if x.get('keep') or (oi and x['id'] not in FIX and oi not in used):
        x['icon'] = oi   # carried-over focuses keep their icons
    else:
        x['icon'] = rich.pick_icon(x['n'], x['say'] + ' ' + x['d'], used, override=FIX.get(x['id']))
    used.add(x['icon'])

def block(x):
    if x.get('keep'):
        b = OLD[x['id']]
        b = re.sub(r'\n\t\trelative_position_id = \w+', '', b)
        b = re.sub(r'\n\t\tx = -?\d+', f'\n\t\tx = {x["x"]}', b, count=1); b = re.sub(r'\n\t\ty = -?\d+', f'\n\t\ty = {x["y"]}', b, count=1)
        b = re.sub(r'\n\t\tprerequisite = \{[^}]*\}', '', b)
        if x['id'] in EMPTY_REWARD: b = re.sub(r'completion_reward = \{\s*\}', 'completion_reward = { ' + EMPTY_REWARD[x['id']] + ' }', b)
        b = b.replace(f'id = {x["id"]}', f'id = {x["id"]}\n\t\t' + '\n\t\t'.join('prerequisite = { ' + ' '.join(f'focus = {GID(p)}' for p in g) + ' }' for g in x['pre']), 1)
        return b
    pre = x['pre'][0][0] if x['pre'] else None
    rx, ry = (x['x'] - BY[pre]['x'], x['y'] - BY[pre]['y']) if pre else (x['x'], x['y'])
    L = ['\tfocus = {', f'\t\tid = {GID(x["id"])}', f'\t\ticon = {x["icon"]}', '\t\ttext_icon = Soviet_focus_style', '\t\tsearch_filters = { IC_FILTER }', f'\t\tcost = {round(x["c"] / 5)}']
    if pre: L.append(f'\t\trelative_position_id = {GID(pre)}')
    L += [f'\t\tx = {rx}', f'\t\ty = {ry}']
    L += ['\t\tprerequisite = { ' + ' '.join(f'focus = {GID(p)}' for p in g) + ' }' for g in x['pre']]
    if x['ex']: L.append('\t\tmutually_exclusive = { ' + ' '.join(f'focus = {GID(e)}' for e in x['ex']) + ' }')
    if x['av']: L.append(f'\t\tavailable = {{ custom_trigger_tooltip = {{ tooltip = {GID(x["id"])}_av_tt {x["av"][1]} }} }}')
    L.append(f'\t\tai_will_do = {{ {x["ai"] or ("base = 0" if x["av"] and x["av"][1] == "always = no" else "base = 10" if not x["ex"] else "base = 5")} }}')
    L.append('\t\tcompletion_reward = { ' + ' '.join(x['rew']) + ' }')
    return '\n'.join(L + ['\t}'])

def polls():
    """Hidden events that fire the dated reactions while Stalin lives."""
    L = []
    for k, (e, date, extra, complete) in enumerate(POLLS):
        imm = (f'country_event = {{ id = {e} }} ' if e and '.' in str(e) else f'country_event = {{ id = {NS}.{e} }} ' if e else '') + (f'complete_national_focus = {GID(complete)}' if complete else '')
        L += ['country_event = {', f'\tid = {NS}.{300 + k}', '\thidden = yes', f'\ttrigger = {{ original_tag = SOV has_focus_tree = SOV_Stalin NOT = {{ has_global_flag = stalin_dead }} date > {date} {extra} }}',
              '\tmean_time_to_happen = { days = 1 }', '\tfire_only_once = yes', f'\timmediate = {{ {imm} }}', '}', '']
    L += ['country_event = {', f'\tid = {NS}.299', '\thidden = yes',
          '\ttrigger = { original_tag = SOV has_completed_focus = SOV_demand_tito_obediance country_exists = YUG NOT = { has_war_with = YUG } NOT = { has_global_flag = stalin_dead } NOT = { has_country_flag = SOV_s49_drava_recent } }',
          '\tmean_time_to_happen = { days = 90 }', f'\timmediate = {{ set_country_flag = {{ flag = SOV_s49_drava_recent days = 180 value = 1 }} country_event = {{ id = {NS}.24 }} }}', '}', '']   # border incidents recur
    return '\n'.join(L)

def events():
    L, loc = [f'add_namespace = {NS}', ''], []
    for i, (t, d, pic, opts) in EV.items():
        L += ['country_event = {', f'\tid = {NS}.{i}', f'\ttitle = {NS}.{i}.t', f'\tdesc = {NS}.{i}.d', f'\tpicture = {pic}', '\tis_triggered_only = yes']
        for j, o in enumerate(opts):
            txt, eff, trig = (tuple(o) + (None,))[:3]
            if i in COMPLETES and COMPLETES[i][j]: eff = (eff + f' complete_national_focus = {GID(COMPLETES[i][j])}').strip()
            L += [f'\toption = {{ name = {NS}.{i}.o{j}' + (f' trigger = {{ {trig} }}' if trig else '') + f' {eff} ai_chance = {{ base = {10 if j == 0 else 5} }} }}']
            loc.append(f' {NS}.{i}.o{j}:0 "{txt}"')
        L += ['}', '']; loc += [f' {NS}.{i}.t:0 "{t}"', f' {NS}.{i}.d:0 "{d}"']
    return '\n'.join(L), loc

def sotu_effects():
    E = ['# The Stalin tree (1949-1953): State of the Union entries. Generated by stalin/v6.py, same pattern as SOV_spirit_slots.txt.']
    for n, (_, _, m) in SOTU_DEF.items():
        for kind, sign, test in (('sub', -1, f'has_country_flag = SOV_sotu_{n}'), ('add', 1, f'NOT = {{ has_country_flag = SOV_sotu_{n} }}')):
            E += [f'SOV_sotu_{kind}_{n} = {{', '\tif = {', f'\t\tlimit = {{ {test} }}', f'\t\tcustom_effect_tooltip = SOV_sotu_{kind}_tt', f'\t\tshow_ideas_tooltip = {n}', '\t\thidden_effect = {',
                  f'\t\t\t{"set" if sign > 0 else "clr"}_country_flag = SOV_sotu_{n}'] + (['\t\t\tSOV_sotu_ensure = yes'] if sign > 0 else []) + [
                  f'\t\t\tadd_to_variable = {{ SOV_sotu_{k} = {sign * v:g} }}' for k, v in m.items()] + ['\t\t\tforce_update_dynamic_modifier = yes', '\t\t}', '\t}', '}']
    return '\n'.join(E) + '\n'

def ideas_text():
    I = ['# The Stalin tree (1949-1953): the national spirit, and the State of the Union entries (shown in tooltips only). Generated by stalin/v6.py.', 'ideas = {', '\tcountry = {']
    for t_, mods in enumerate(SPIRIT.tiers):
        I += [f'\t\t{SPIRIT.key(t_)} = {{', f'\t\t\tpicture = {SPIRIT.picture}', '\t\t\tallowed = { always = no }', '\t\t\tmodifier = {'] + [f'\t\t\t\t{k} = {v:g}' for k, v in mods.items()] + ['\t\t\t}', '\t\t}']
    for n, (_, pic, m) in SOTU_DEF.items():
        I += [f'\t\t{n} = {{', f'\t\t\tpicture = {pic}', '\t\t\tallowed = { always = no }', '\t\t\tmodifier = {'] + [f'\t\t\t\t{k} = {v:g}' for k, v in m.items()] + ['\t\t\t}', '\t\t}']
    return '\n'.join(I + ['\t}', '}']) + '\n'

def draft_html(path):
    X, Y, W, H = 92, 118, 168, 96
    x0 = 0; mx, my = max(x['x'] for x in T), max(x['y'] for x in T)
    col = lambda x: '#555' if x.get('keep') else '#1f4a5a' if x['y'] >= 12 and x['x'] != 39 else {'sp': '#7a1f1f', 'or': '#3a3a5c', 'co': '#6b4e16', 'ar': '#2f4f2f', 'ec': '#4b3a22', 'ab': '#1f4a5a'}.get(x['id'][:2], None) or {
        'SOV_Stalin_P': '#7a1f1f', 'SOV_Stalin_1': '#7a1f1f', 'SOV_Stalin_A': '#7a1f1f'}.get(x['id'][:12], '#1f4a5a' if x['y'] >= 12 else '#3a3a5c' if x['x'] < 39 else '#6b4e16' if x['x'] < 47 else '#4b3a22')
    px = lambda v: (v - x0) * X + 20
    svg = []
    for x in T:
        for g in x['pre']:
            for p in g:
                q = BY[p]; dash = '' if len(g) == 1 else ' stroke-dasharray="6 4"'
                svg.append(f'<line x1="{px(q["x"])+W/2}" y1="{q["y"]*Y+H+20}" x2="{px(x["x"])+W/2}" y2="{x["y"]*Y+20}" stroke="#b9a77a" stroke-width="2"{dash}/>')
        for e in x['ex']:
            if GID(e) > GID(x['id']):
                q = BY[e]; svg.append(f'<line x1="{px(min(x["x"], q["x"]))+W}" y1="{x["y"]*Y+H/2+20}" x2="{px(max(x["x"], q["x"]))}" y2="{q["y"]*Y+H/2+20}" stroke="#d04040" stroke-width="3"/>')
    zones = [(11, 21, 0, 3, 'Presidium panel'), (1, 9, 5, 9, 'shared: Fourth and Fifth Five-Year Plans'), (-1, 30, 8, 20, 'after Stalin dies: the Troika (or Advisory) branch')]
    boxes = [f'<div class="panel" style="left:{px(max(a, 0))}px;top:{c*Y+20}px;width:{(b-max(a, 0))*X+W}px;height:{(d-c)*Y+H}px">{t_}</div>' for a, b, c, d, t_ in zones]
    for x in T:
        ev_ = ' auto' if x['av'] and x['av'][1] == 'always = no' else ' ev' if any(f'country_event = {NS}.' in r for r in x['rew']) else ''
        av = f'<div class="av">Needs: {html.escape(x["av"][0])}</div>' if x['av'] else ''
        boxes.append(f'<div class="f{ev_}" style="left:{px(x["x"])}px;top:{x["y"]*Y+20}px;background:{col(x)}"><b>{html.escape(x["n"])}</b>'
                     f'<span class="c">{x["c"]} d</span>{av}<div class="s">{html.escape(x["say"])}</div></div>')
    n_ev = sum(1 for x in T if any(f'country_event = {NS}.' in r for r in x['rew']))
    legend = ('<p>The Leader and his court down the middle (red): Organs to the left, Court to the right, both merging into the XIX Congress. Armed forces top left, the Great Construction Projects top right, '
              'abroad along the bottom (Asia, Germany, the Balkans and Turkey). Grey: post-1953 focuses of the Troika route, kept as they were. Dashed boxes: space this tree leaves to the panel and the shared branches. '
              f'Dashed gold border: a milestone that a dated event completes (history happens to you; you choose how to answer). Gold border: the focus fires an event. Dashed line: either prerequisite. Red bar: mutually exclusive. {len(T)} focuses, {n_ev} fire an event, {sum(1 for x in T if x["av"])} have a condition.</p>')
    W_ = px(mx) + W + 20; H_ = my * Y + H + 40
    page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Stalin Tree 1949-1953 Draft</title><style>
body{{background:#1b1a17;color:#eee;font:13px system-ui,sans-serif;margin:0;padding:12px}} h1{{font-size:18px;margin:4px 0}} p{{max-width:1200px;color:#cfc6b0}}
#t{{position:relative;width:{W_}px;height:{H_}px}} svg{{position:absolute;left:0;top:0}}
.f{{position:absolute;width:{W}px;height:{H}px;box-sizing:border-box;border:2px solid #555;border-radius:4px;padding:4px 5px;overflow:hidden}}
.f.ev{{border-color:#e0b040}} .f.auto{{border:2px dashed #e0b040;opacity:.92}} .panel{{position:absolute;border:2px dashed #666;color:#888;text-align:center;padding-top:30px;box-sizing:border-box;font-size:15px}}
.f b{{display:block;font-size:12px;line-height:1.2;padding-right:30px}} .c{{position:absolute;right:4px;top:4px;font-size:10px;color:#ccc}}
.s{{font-size:10.5px;line-height:1.25;color:#e8e2d0;margin-top:2px}} .av{{font-size:10px;color:#ffb0a0;margin-top:2px}}
.f:hover{{height:auto;min-height:{H}px;z-index:5;box-shadow:0 0 0 2px #fff}}
</style></head><body><h1>The Stalin tree, 1949-1953 (draft 6)</h1>{legend}
<div id="t"><svg width="{W_}" height="{H_}">{"".join(svg)}</svg>{"".join(boxes)}</div></body></html>'''
    open(path, 'w', encoding='utf-8').write(page)

if __name__ == '__main__':
    draft_html(os.path.join(HERE, 'stalin_v6_draft.html'))
    head = open(TREE, encoding='utf-8-sig').read().split('\n\tfocus = {', 1)[0]
    head = head.replace('# The Stalin tree, 1949-1953: rebuilt from _tools/focus_rework/drafts/stalin by stalin/to_game.py.', '# The Stalin tree, 1949-1953: generated by _tools/focus_rework/drafts/stalin/v6.py.')
    head = re.sub(r'\n\t# the Arsenal of Socialism \(SOV_Stalin_Arsenal.txt\)\n\tshared_focus = SOV_st_m0', '', head)   # replaced by the armed forces branch
    if 'inlay_window' not in head: head = head.rstrip() + '\n\tinlay_window = { id = SOV_Stalin_presidium_inlay position = { x = 1180 y = 20 } }\n'
    if 'initial_show_position' not in head: head = head.rstrip() + '\n\tinitial_show_position = { focus = SOV_s49_sp0 }\n'
    congress = OLD['SOV_Stalin_20th_Congress_of_the_Communist_Party']   # sits under the Advisory branch, relative to it; unchanged
    ordered = sorted(T, key=lambda x: (x['y'], x['x']))
    tree = head.rstrip() + '\n\n' + '\n'.join(gg.pretty(block(x)) if not x.get('keep') else block(x) for x in ordered) + '\n' + congress + '\n}\n'
    gg.w('common/national_focus/SOV_Stalin_tree.txt', tree)
    gg.w('common/ideas/SOV_Stalin_1949_ideas.txt', ideas_text())
    gg.w('common/scripted_effects/SOV_Stalin_1949_Effects.txt', sotu_effects())
    cats, decs, dloc = [], [], []
    for cat, title, ic, vis, items in DECISIONS:
        c_, d_, l_ = rich.decisions_text(cat, title, ic, vis, items); cats.append(c_); decs.append(d_); dloc += l_
    gg.w('common/decisions/categories/SOV_Stalin_1949_categories.txt', '# Generated by stalin/v6.py.\n' + '\n'.join(cats))
    gg.w('common/decisions/SOV_Stalin_1949_decisions.txt', '# Generated by stalin/v6.py.\n' + '\n'.join(decs))
    evt, eloc = events()
    evt += '\n# dated reactions\n' + polls()
    eloc += dloc
    gg.w('events/SOV_Stalin_1949_Tree.txt', evt)
    q = lambda s: s.replace('"', "'")
    loc = ['﻿l_english:', ' # The Stalin tree, 1949-1953. Generated by stalin/v6.py.']
    import glob
    other = set()
    for fn in glob.glob(os.path.join(MOD, 'localisation/english/*.yml')):
        if os.path.basename(fn) in ('SOV_Stalin_1949_l_english.yml', 'SOV_Stalin_rebuild_l_english.yml'): continue
        for l in open(fn, encoding='utf-8-sig', errors='ignore'):
            m = re.match(r'\s*([\w.\-]+):', l)
            if m: other.add(m.group(1))
    loc += [f' {k}_desc:0 "{q(v)}"' for k, v in KEEP_DESC.items() if k + '_desc' not in other]
    for x in T:
        if x.get('keep'): continue
        if not x['id'].startswith('SOV_') or x['id'] not in OLD or True:
            loc += [l for l in (f' {GID(x["id"])}:0 "{q(x["n"])}"', f' {GID(x["id"])}_desc:0 "{q(x["d"])}"') if l.split(':')[0].strip() not in other]
        if x['av']: loc.append(f' {GID(x["id"])}_av_tt:0 "{q(x["av"][0])}"')
    loc += eloc + SPIRIT.loc()
    for n, (name, _, _) in SOTU_DEF.items(): loc += [f' {n}:0 "{q(name)}"', f' {n}_desc:0 ""']
    loc += [f' {k}:0 "{q(v)}"' for k, v in list(PTT.items()) + list(LATER_TT.items())] + [
        ' SOV_s49_count_tt:0 "§YPresidium seats§!: Malenkov\'s [?SOV_succ_seats_2], Beria\'s [?SOV_succ_seats_3], Khrushchev\'s [?SOV_succ_seats_4]. If Beria\'s faction holds the most when the Leader dies, Beria takes power."',
        ' SOV_s49_trials_tt:0 "Titoists tried in the camp: $RIGHT|+=0$ (now [?SOV_s49_trials])."',
        ' SOV_s49_survives_tt:0 "§GWhen the Leader falls ill in March 1953, he survives.§!"']
    gg.w('localisation/english/SOV_Stalin_1949_l_english.yml', '\n'.join(loc) + '\n', bom=True)
    dup = [i for i in set(x['icon'] for x in T) if sum(1 for y in T if y['icon'] == i) > 1]; print('repeated icons:', dup, [y['id'] for y in T if y['icon'] in dup])
    print(len(T), 'focuses;', len(EV), 'events;', sum(1 for x in T if x['av']), 'conditions;', len(set(x['icon'] for x in T)), 'icons;',
          'cost of all', sum(x['c'] for x in T), 'days')
