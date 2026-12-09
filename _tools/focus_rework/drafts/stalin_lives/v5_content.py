SOTU_DEF = {
    'SOV_sl_standing_army': ("Stalin's Standing Army", 'generic_army_support', {'army_core_defence_factor': 0.1, 'mobilization_speed': 0.1, 'weekly_manpower': 500}),
    'SOV_sl_general_staff': ("Vasilevsky's General Staff", 'generic_army_support', {'planning_speed': 0.15, 'land_reinforce_rate': 0.02}),
    'SOV_sl_zhukov_army': ("Zhukov's Army", 'generic_army_support', {'army_org_regain': 0.1, 'army_speed_factor': 0.05, 'stability_factor': -0.02}),
    'SOV_sl_party_army': ('The Party Commands the Army', 'generic_pp_unity_bonus', {'war_support_factor': 0.05, 'stability_factor': 0.03}),
    'SOV_sl_unified_command': ('Unified Command of the Camp', 'generic_comecon', {'experience_gain_army_unit': 0.1, 'send_volunteer_size': 2}),
    'SOV_sl_big_fleet': ("Stalin's Big Fleet", 'generic_navy_bonus', {'industrial_capacity_dockyard': 0.1}),
    'SOV_sl_mvd': ("Ignatiev's MVD", 'KGB', {'decryption_factor': 0.1, 'resistance_target': -0.05, 'stability_factor': -0.02}),
    'SOV_sl_terror': ("The Doctors' Case", 'KGB', {'political_power_factor': 0.1, 'drift_defence_factor': 0.15, 'stability_factor': -0.05}),
    'SOV_sl_legality': ('Socialist Legality', 'generic_pp_unity_bonus', {'stability_factor': 0.05, 'party_popularity_stability_factor': 0.05}),
    'SOV_sl_kgb': ('The Committee for State Security', 'KGB', {'decryption_factor': 0.15, 'drift_defence_factor': 0.1, 'resistance_decay': 0.1}),
    'SOV_sl_economic_problems': ("'Economic Problems of Socialism'", 'generic_pp_unity_bonus', {'political_power_factor': 0.05, 'research_speed_factor': 0.03}),
    'SOV_sl_new_course': ("Malenkov's New Course", 'generic_production_bonus', {'consumer_goods_factor': -0.03, 'stability_factor': 0.03}),
    'SOV_sl_camps_build': ('The Camps Build', 'generic_production_bonus', {'production_speed_buildings_factor': 0.1, 'production_speed_water_infrastructure_factor': 0.1, 'stability_factor': -0.05}),
    'SOV_sl_camp': ('The Socialist Camp', 'generic_comecon', {'opinion_gain_monthly_factor': 0.15, 'trade_opinion_factor': 0.1, 'subjects_autonomy_gain': -0.1}),
}
KEYS = set(open('/tmp/sotu_keys.txt').read().split()) if os.path.exists('/tmp/sotu_keys.txt') else None
assert KEYS is None or all(k in KEYS for _, _, m in SOTU_DEF.values() for k in m), [k for _, _, m in SOTU_DEF.values() for k in m if k not in KEYS]

# ---------------- helpers for located, system-wide rewards ----------------
def AT(state, btype, lvl=1, slots=0):
    """A building in a real state, with extra shared slots like the Khrushchev tree."""
    return f'{state} = {{ ' + (f'add_extra_state_shared_building_slots = {slots} ' if slots else '') + f'add_building_construction = {{ type = {btype} level = {lvl} instant_build = yes }} }}'
REP = {'russian': 'rssr', 'ukrainian': 'ukssr', 'belarussian': 'bssr', 'lithuanian': 'lssr', 'latvian': 'latssr', 'estonian': 'essr', 'georgian': 'gssr', 'armenian': 'arssr',
       'azerbaijani': 'azssr', 'kazakhstani': 'kssr', 'uzbekistani': 'uzssr', 'turkmenistani': 'tussr', 'tajikistani': 'tajssr', 'kyrgyzstani': 'kyssr'}
OPN = lambda r, d: f'add_to_variable = {{ {r}_opinion = {d} tooltip = increase_{REP[r]}_opinion }}'
COST = lambda d: f'add_to_variable = {{ custom_expenses = {d} tooltip = custom_expenses_tt }}'   # monthly budget, house economy system
TB = lambda cat, uses=1, bonus=0.5, name=None: f'add_tech_bonus = {{ name = {name or "SOV_sl_" + cat} bonus = {bonus} uses = {uses} category = {cat} }}'
UNIT = lambda state, name, tmpl, xp=0.5: f'{state} = {{ create_unit = {{ division = "name = \\"{name}\\" division_template = \\"{tmpl}\\" start_experience_factor = {xp} start_equipment_factor = 1" owner = SOV }} }}'
LATER = lambda i, days, tt: f'custom_effect_tooltip = {tt} hidden_effect = {{ country_event = {{ id = {NS}.{i} days = {days} }} }}'
GAMBLE = lambda good, bad, p, days, tt: f'custom_effect_tooltip = {tt} hidden_effect = {{ random_list = {{ {p} = {{ country_event = {{ id = {NS}.{good} days = {days} }} }} {100 - p} = {{ country_event = {{ id = {NS}.{bad} days = {days} }} }} }} }}'
LATER_TT = {}
def tt(key, text): LATER_TT[key] = text; return key

# ---------------- events fired by focuses ----------------
EV = {}   # i: (title, desc, picture, [(text, effect, trigger or None)])
def ev(i, title, desc, pic, opts): EV[i] = (title, desc, pic, opts); return f'country_event = {NS}.{i}'
SEAT = lambda key, text, *ops: PT(key, text, *ops)
PURGE = 'GFX_report_event_soviet_purge_trial'
CONGRESS = 'GFX_report_event_generic_communist_congress'
PARADE = 'GFX_report_event_generic_military_parade'
BUILDING = 'GFX_report_event_generic_factory'

# the spine: Beria, the doctors, the list
E_BERIA = ev(30, 'The Arrest of Beria',
    "On 26 June, at a Presidium meeting in the Kremlin, Marshal Moskalenko's officers took Lavrentiy Beria into custody. The Leader, risen from his sickbed, watched without a word. "
    "Beria's men still hold the MVD, the atomic project and half of Georgia. Stalin asks one question: does the Presidium want a body, or a confession?",
    PURGE,
    [('A bullet in the Lubyanka basement. Tonight.', 'add_political_power = 75 add_stability = -0.03 ' + SEAT('SOV_sl_e30a_tt', "Kruglov, Beria's man at the MVD, is removed: Beria's faction is gone from the Presidium.", ('out', 'kruglov')) + ' set_country_flag = SOV_sl_beria_shot'),
     ('A trial. Let him talk first.', 'set_country_flag = SOV_sl_trial14_open set_country_flag = SOV_sl_beria_trial ' + LATER(44, 180, tt('SOV_sl_e30b_tt', 'In six months the court will sit, and Beria will speak.')))])
E_BERIA_TRIAL = ev(44, 'The Trial of Beria',
    "The Special Judicial Presence of the Supreme Court sits behind closed doors. Beria has spent six months in a bunker under the Moscow Military District, and he has talked. "
    "His interrogators bring Stalin a file of what he said about the others: Malenkov's orders in the Leningrad Affair, Khrushchev's quotas in Ukraine in 1937.",
    PURGE,
    [('Shoot him. Burn the file.', 'add_stability = 0.03 add_war_support = 0.02 ' + SEAT('SOV_sl_e44a_tt', "Kruglov, Beria's man at the MVD, is removed.", ('out', 'kruglov'))),
     ("Read out what he said about Malenkov.", REL('malenkov', -40) + ' ' + SEAT('SOV_sl_e44b_tt', "Popov, Malenkov's man in Moscow, falls with him: Malenkov's faction loses a seat.", ('out', 'popov'), ('out', 'kruglov'))),
     ("Read out what he said about Khrushchev.", REL('khrushchev', -40) + ' ' + SEAT('SOV_sl_e44c_tt', "Bulganin distances himself from Khrushchev and votes with the old guard.", ('side', 'bulganin', 1), ('out', 'kruglov')))])
E_DOCTORS = ev(31, "The Doctors' Plot",
    "Investigator Ryumin swears that Professors Vovsi, Vinogradov and Kogan murdered Zhdanov and Shcherbakov and meant to kill the Marshals. Vinogradov, Stalin's own physician, has been in chains since November. "
    "Half the Presidium does not believe a word of it, and all of them know who will be named next.",
    PURGE,
    [('Carry the case to the end.', 'set_country_flag = SOV_sl_doctors_on add_stability = -0.05 ' + REL('molotov', -30) + ' ' + REL('mikoyan', -30) + ' ' + REL('kaganovich', 10) + ' ' + LATER(45, 60, tt('SOV_sl_e31a_tt', "Ryumin will bring a new list in two months."))),
     ('Pravda will print that the confessions were beaten out of them.', 'set_country_flag = SOV_sl_doctors_freed add_stability = 0.05 ' + REL('molotov', 20) + ' ' + REL('khrushchev', 10) + ' ' + OPN('ukrainian', 3) + ' ' + OPN('belarussian', 3))])
E_RYUMIN = ev(45, "Ryumin's New List",
    "Ryumin has gone further. His new list names the MGB officers who 'protected' the doctors, Minister Ignatiev's own deputies among them, and asks for the arrest of Polina Zhemchuzhina's circle again.",
    PURGE,
    [("Give Ryumin what he asks.", 'add_political_power = 100 add_stability = -0.03 ' + REL('ignatiev', -30) + ' ' + REL('molotov', -20)),
     ('Ryumin has outlived his use. Arrest him.', 'add_stability = 0.02 ' + REL('ignatiev', 20))])
E_LIST = ev(43, "Poskrebyshev's List",
    "Stalin has asked his secretary for a list of the Presidium, man by man, with the faction each one serves and the men each one has promoted. He reads it in silence and keeps it in his desk.",
    CONGRESS, [('He will choose from this list.', COUNT)])

# the court
E_DINNERS = ev(32, 'The Kuntsevo Dinners',
    "At the Near Dacha the heirs drink Georgian wine until dawn while Stalin watches. Khrushchev is made to dance the gopak; Malenkov sweats; Kaganovich tells stories about the railways. "
    "Whom the Leader seats at his right hand, the Presidium will follow.",
    CONGRESS,
    [('Kaganovich, the Iron Commissar.', f'set_variable = {{ {FAVOURED} = 1 }} ' + SEAT('SOV_sl_e32a_tt', "Bulganin goes over to the old guard: Khrushchev's faction loses a seat, the old guard gains one.", ('side', 'bulganin', 1)) + ' ' + REL('kaganovich', 25)),
     ('Malenkov, who runs the apparatus.', f'set_variable = {{ {FAVOURED} = 2 }} ' + SEAT('SOV_sl_e32b_tt', "Gromyko enters as First Deputy Premier (a new seat): Malenkov's faction gains a seat.", ('seat', 'first_deputy'), ('in', 'gromyko', 'first_deputy')) + ' ' + REL('malenkov', 25)),
     ('Khrushchev, who makes him laugh.', f'set_variable = {{ {FAVOURED} = 4 }} ' + SEAT('SOV_sl_e32c_tt', "Mikoyan changes sides: Malenkov's faction loses a seat, Khrushchev's gains one.", ('side', 'mikoyan', 4)) + ' ' + REL('khrushchev', 25))])
E_GOLUB = ev(33, 'The Golubtsova File',
    "Valeria Golubtsova, Malenkov's wife, runs the Moscow Power Engineering Institute. The MGB has a file on her colleagues, two of them already arrested as 'cosmopolitans'. "
    "The file has reached Stalin's desk, and Malenkov knows it.",
    PURGE,
    [('Open the case.', REL('malenkov', -30) + ' ' + SEAT('SOV_sl_e33a_tt', "Popov, Malenkov's man in Moscow, is removed: Malenkov's faction loses a seat.", ('out', 'popov')) + ' add_political_power = 50'),
     ('Keep the file in the drawer. Malenkov will remember who kept it there.', REL('malenkov', 15) + ' add_political_power = 100')])

# the organs
E_MINGREL = ev(37, 'The Mingrelian Affair',
    "Since 1951 the Georgian MGB has been arresting Mingrelians, Beria's own people, for a 'nationalist conspiracy' Stalin dictated himself. Beria is gone; his Georgians are still in their posts, "
    "and Sergei Kruglov offers the MVD's files on all of them in return for his life and his seat.",
    PURGE,
    [('Finish the purge of Georgia. Then arrest Kruglov.', OPN('georgian', -10) + ' add_political_power = 75 ' + SEAT('SOV_sl_e37a_tt', 'Kruglov is removed: the MVD seat stands empty.', ('out', 'kruglov')) + ' set_country_flag = SOV_sl_germany_open'),
     ('Rehabilitate the Mingrelians. Kruglov keeps his seat, and votes as Stalin wishes.', OPN('georgian', 10) + f' set_variable = {{ SOV_pres_kruglov_faction = {FAVOURED} }} custom_effect_tooltip = SOV_sl_e37b_tt set_country_flag = SOV_sl_germany_open',
      'NOT = { has_country_flag = SOV_sl_beria_shot }')])

# the army
E_ZHUKOV = ev(34, 'Zhukov Returns from Sverdlovsk',
    "Marshal Zhukov, exiled to the Urals Military District since 1948 for 'claiming the victory as his own', has been called back to Moscow. He asks for the War Ministry and a free hand with the generals.",
    PARADE,
    [('Give him the Ministry and his own men.', SEAT('SOV_sl_e34a_tt', 'Zhukov takes a new War Ministry seat for the military faction.', ('seat', 'war'), ('in', 'zhukov', 'war')) + ' set_country_flag = SOV_sl_zhukov_in army_experience = 75 ' + REL('zhukov', 30)),
     ("Give him the Ministry, on Khrushchev's leash.", SEAT('SOV_sl_e34b_tt', "Zhukov takes a new War Ministry seat and votes with Khrushchev's faction.", ('seat', 'war'), ('in', 'zhukov', 'war'), ('side', 'zhukov', 4)) + ' set_country_flag = SOV_sl_zhukov_in army_experience = 40'),
     ('Leave him in Sverdlovsk.', 'add_political_power = 50 ' + REL('zhukov', -20))])
E_TOTSK = ev(35, 'The Totskoye Exercise',
    "Marshal Zhukov proposes to drop a real RDS-3 bomb on the Totskoye range in Chkalov oblast and march 45,000 men through the blast zone, to learn how an army fights on an atomic battlefield. The villages nearby will be evacuated for a day.",
    'GFX_news_event_first_soviet_nuke',
    [('Drop the bomb. The army must learn.', 'army_experience = 100 add_stability = -0.02 add_doctrine_cost_reduction = { name = SOV_sl_totskoye cost_reduction = 0.5 uses = 1 category = land_doctrine } 652 = { add_building_construction = { type = land_facility level = 1 instant_build = yes } }'),
     ('Too dangerous. A paper exercise will do.', 'army_experience = 25')])
E_ZPARTY = ev(36, 'Zhukov and the Political Officers',
    "Zhukov wants the political officers out of the units: commanders should command, and commissars should hold meetings in their own time. The Main Political Directorate calls it Bonapartism, and Suslov agrees.",
    PARADE,
    [('Let the commanders command.', ADD('SOV_sl_zhukov_army') + ' ' + REL('zhukov', 20) + ' ' + REL('suslov', -20)),
     ('The Party commands the army. Zhukov goes; Konev takes the Ministry.', ADD('SOV_sl_party_army') + ' ' + SEAT('SOV_sl_e36b_tt', 'Zhukov is dismissed; Konev takes the War Ministry for the military faction.', ('in', 'konev', 'war')) + ' set_country_flag = SOV_sl_zhukov_out')])

# the economy
E_COURSE = ev(38, 'Sugar or Steel',
    "Malenkov has brought figures to the Presidium: the average family eats less meat than in 1928, and the shops in Gorky have had no shoes since spring. He wants the Fifth Plan to put light industry first. "
    "Kaganovich answers that the war is not over, only paused.",
    CONGRESS,
    [('Malenkov is right: the people have waited enough.', ADD('SOV_sl_new_course') + ' ' + REL('malenkov', 20) + ' set_country_flag = SOV_sl_lenient_econ ' + AT(252, 'industrial_complex', 1) + ' ' + AT(195, 'industrial_complex', 1)),
     ('Group A before group B, as always.', AT(653, 'arms_factory', 1, 1) + ' ' + AT(572, 'arms_factory', 1, 1) + ' ' + REL('kaganovich', 15) + ' ' + REL('malenkov', -15) + ' add_stability = -0.02')])
E_STEPPE = ev(39, 'The Kazakh Steppe',
    "Two plans for the steppe lie on the table. Khrushchev wants to plough thirteen million hectares of virgin land in Akmolinsk, Kokchetav and Pavlodar with Komsomol volunteers and see what grows. "
    "Kaganovich wants canals from the Irtysh first, then farms on land that will not blow away.",
    CONGRESS,
    [("Khrushchev's Virgin Lands. Plough it all.", AT(590, 'agri_industrial_complex', 1, 1) + ' ' + AT(2081, 'agri_industrial_complex', 1, 1) + ' ' + AT(573, 'agri_industrial_complex', 1, 1) + ' set_country_flag = SOV_sl_virgin custom_effect_tooltip = SOV_sl_carry_virgin_tt ' + REL('khrushchev', 20) + ' '
      + GAMBLE(50, 51, 60, 365, tt('SOV_sl_e39a_tt', 'In a year we will know whether the steppe holds the soil or loses it to the wind.'))),
     ("Kaganovich's irrigated campaign. Water first.", AT(573, 'water_infrastructure', 1, 1) + ' ' + AT(590, 'agri_industrial_complex', 1, 1) + ' ' + COST(2) + ' set_country_flag = SOV_sl_kazcamp custom_effect_tooltip = SOV_sl_carry_kazcamp_tt ' + REL('kaganovich', 20))])
E_HARVEST = ev(50, 'The First Virgin Harvest',
    "The Kazakh fields have given 27 million tonnes. Trains of grain run west from Akmolinsk faster than the elevators can be built.",
    BUILDING, [('Khrushchev was right.', AT(2081, 'agri_industrial_complex', 1, 1) + ' ' + REL('khrushchev', 15) + ' ' + OPN('kazakhstani', 5))])
E_DUST = ev(51, 'Black Storms over Pavlodar',
    "The wind has lifted the ploughed topsoil off the Pavlodar steppe and carried it to the Altai. Whole sovkhozes stand in drifts of dust, and the harvest is half what was promised.",
    BUILDING, [('Kaganovich warned us.', 'add_stability = -0.03 ' + REL('khrushchev', -25) + ' ' + REL('kaganovich', 10) + ' ' + OPN('kazakhstani', -5))])
E_CANAL_OK = ev(52, 'Water in Kazandzhik',
    "The Main Turkmen Canal has carried Amu Darya water 400 km into the Kara Kum. Cotton is being sown where there was sand.",
    BUILDING, [('Stalin has turned the desert green.', AT(914, 'agri_industrial_complex', 2, 2) + ' ' + OPN('turkmenistani', 10))])
E_CANAL_BAD = ev(53, 'The Sands Take the Canal',
    "Dunes have buried forty kilometres of the Main Turkmen Canal. The engineers ask for twice the budget and twice the prisoners.",
    BUILDING, [('Dig it out again.', COST(3) + ' add_political_power = -50'), ('Stop at the Amu Darya. What is built stays.', 'add_political_power = 50 ' + OPN('turkmenistani', -5))])
E_PLAN = ev(54, 'Who Answers for the Plan?',
    "Gosplan's report is on the table: the Fifth Plan has fallen short. Someone in the Presidium must answer for it, and everyone knows the answer will be read at the Congress.",
    CONGRESS,
    [("Saburov's Gosplan cooked the figures.", SEAT('SOV_sl_e54a_tt', "Saburov and Pervukhin are removed: Malenkov's faction loses up to two seats.", ('out', 'saburov'), ('out', 'pervukhin'))),
     ("Kaganovich's ministries failed to deliver.", SEAT('SOV_sl_e54b_tt', 'Kaganovich gives up his deputy premiership: the old guard loses a seat (he stays a candidate).', ('drop', 'dep_industry')) + ' ' + REL('kaganovich', -20)),
     ("Khrushchev's Ukraine missed every target.", REL('khrushchev', -30) + ' ' + OPN('ukrainian', -5) + ' ' + SEAT('SOV_sl_e54c_tt', "Shepilov is dropped from the Ideology seat: Khrushchev's faction loses a seat.", ('out', 'shepilov')))])

# the nationalities
E_SECR = ev(40, 'The Republican First Secretaries',
    "Stalin has sacked Candide Charkviani in Georgia and Snieckus is under suspicion in Lithuania. He wants the first secretaries of every republic rotated, so that none of them grows roots.",
    CONGRESS,
    [('Russians to every republic.', OPN('russian', 10) + ' add_stability = 0.03 ' + ' '.join(OPN(r, -5) for r in ('ukrainian', 'georgian', 'kazakhstani', 'uzbekistani', 'lithuanian', 'latvian', 'estonian'))),
     ('Local men, loyal men.', 'add_political_power = -50 ' + ' '.join(OPN(r, 5) for r in ('ukrainian', 'georgian', 'kazakhstani', 'uzbekistani', 'lithuanian', 'latvian', 'estonian')))])

# abroad
E_LUSHUN = ev(41, "Zhou Enlai's Request",
    "Zhou Enlai asks, politely, when the Soviet garrison will leave Lushun and Dalian, as the 1950 treaty promised. The Pacific Fleet answers that Port Arthur is the only ice-free base it has south of Vladivostok.",
    CONGRESS,
    [('The garrison stays.', 'PRC = { give_military_access = SOV } set_country_flag = SOV_sl_lushun navy_experience = 25 ' + OP('PRC', 'large_decrease')),
     ('Hand Port Arthur back to our Chinese comrades.', OP('PRC', 'large_increase') + ' add_political_power = 50')])
E_TITO = ev(55, 'The Grigulevich Plan',
    "Iosif Grigulevich, the MGB's man in Rome under a Costa Rican passport, has been accredited to Belgrade. The plan is ready: a jewel box that sprays plague bacteria, or a silent pistol at a reception. Tito will be dead before his guards understand.",
    PURGE,
    [('Proceed.', 'add_political_power = -50 ' + GAMBLE(56, 57, 40, 120, tt('SOV_sl_e55a_tt', 'In four months we will know whether Grigulevich succeeded.'))),
     ('Recall him. We do not need a martyr in Belgrade.', 'add_political_power = 50')])
E_TITO_DEAD = ev(56, 'Tito Is Dead',
    "Josip Broz Tito collapsed at a reception in Belgrade. Yugoslav radio speaks of a heart attack. The new leadership in Belgrade has already asked Moscow for talks.",
    PURGE,
    [('Welcome Yugoslavia back into the camp.', 'YUG = { kill_country_leader = yes } set_global_flag = SOV_sl_tito_dead set_temp_variable = { New_sphere_leader = SOV.id } YUG = { add_to_sphere = yes } ' + OP('YUG', 'large_increase'))])
E_TITO_FAIL = ev(57, 'Grigulevich Exposed',
    "Grigulevich has fled Belgrade one step ahead of the UDBA. Tito has told the British ambassador everything, and the Western press has the story.",
    PURGE,
    [('Deny everything.', OP('YUG', 'large_decrease') + ' add_stability = -0.03 add_named_threat = { threat = 2 name = SOV_sl_grigulevich }')])
E_GAO = ev(58, 'The Gao Gang Affair',
    "Gao Gang, master of Manchuria and the most pro-Soviet man in Beijing, has been accused by Mao of building an 'independent kingdom'. He has asked the Soviet consul in Mukden for help.",
    CONGRESS,
    [('Abandon Gao. Mao is the man who matters.', OP('PRC', 'large_increase') + ' set_country_flag = SOV_sl_gao_dropped'),
     ('Protect Gao. Manchuria must stay our friend.', OP('PRC', 'large_decrease') + ' set_country_flag = SOV_sl_gao_backed add_political_power = 50')])
E_WARSAW = ev(42, 'The Warsaw Treaty',
    "The people's democracies are ready to sign a treaty of friendship, cooperation and mutual assistance in Warsaw, with one command for all their armies under a Soviet marshal.",
    PARADE,
    [('Sign it: one command for the camp.', 'set_global_flag = SOV_warsaw_pact_founded add_war_support = 0.03 every_country = { limit = { check_variable = { Sphere_Leader = SOV.id } } give_military_access = SOV }'),
     ('Bilateral treaties are enough.', 'add_political_power = 75')])

# ---------------- the Fifth Plan, measured like the Khrushchev plans ----------------
PLAN_SET = ('SOV_sotu_add_five_year_plan = yes set_variable = { SOV_sotu_end_five_year_plan = global.num_days } add_to_variable = { SOV_sotu_end_five_year_plan = 1000 } country_event = { id = SOV_sotu.14 days = 1000 } '
            'set_variable = { SOV_sl_goal_1 = industrial_complex_quantity } set_variable = { SOV_sl_goal_2 = synthetic_refinery_quantity } set_variable = { SOV_sl_goal_3 = agri_industrial_complex_quantity } '
            'multiply_variable = { var = SOV_sl_goal_1 value = 1.15 } multiply_variable = { var = SOV_sl_goal_2 value = 1.2 } multiply_variable = { var = SOV_sl_goal_3 value = 1.1 } '
            'round_variable = SOV_sl_goal_1 round_variable = SOV_sl_goal_2 round_variable = SOV_sl_goal_3 custom_effect_tooltip = SOV_sl_plan_targets_tt')
PLAN_REVIEW = ('set_variable = { SOV_sl_plan_met = 0 } '
               'if = { limit = { NOT = { check_variable = { industrial_complex_quantity < SOV_sl_goal_1 } } } add_to_variable = { SOV_sl_plan_met = 1 } } '
               'if = { limit = { NOT = { check_variable = { synthetic_refinery_quantity < SOV_sl_goal_2 } } } add_to_variable = { SOV_sl_plan_met = 1 } } '
               'if = { limit = { NOT = { check_variable = { agri_industrial_complex_quantity < SOV_sl_goal_3 } } } add_to_variable = { SOV_sl_plan_met = 1 } } '
               'custom_effect_tooltip = SOV_sl_plan_review_tt '
               'if = { limit = { check_variable = { SOV_sl_plan_met > 1 } } add_stability = 0.05 set_country_flag = SOV_sl_plan6 custom_effect_tooltip = SOV_sl_carry_plan_tt '
               f'set_variable = {{ SOV_pres_saburov_faction = {FAVOURED} }} custom_effect_tooltip = SOV_sl_plan_ok_tt }} '
               f'else = {{ country_event = {NS}.54 }}')

# ---------------- the tree ----------------
T = []
SHORT = {'sp1', 'sp4', 'sp5', 'or0', 'co1', 'ec2', 'nt5', 'ab1', 'ab2', 'ab5'}               # quick reactions to something that just happened
LONG = {'sp2', 'co5', 'ar4', 'ar8', 'ar11', 'ec1', 'ec6', 'ec10', 'nt6', 'ab7'}              # long undertakings
def f(i, name, pre=(), ex=(), days=50, av=None, rew=(), d='', say=''):
    T.append(dict(id=i, n=name, x=0, y=0, pre=[], ex=list(ex), c=35 if i in SHORT else 75 if i in LONG else days, av=av, rew=list(rew), d=d, say=say))
DATE = lambda dt, txt: (txt, f'date > {dt}')

# spine: the succession
f('sp0', 'The Leader Recovers', rew=[LAST.add(), 'if = { limit = { NOT = { has_country_flag = SOV_pres_initialized } } SOV_pres_init = yes }', E_BERIA],
  d="The stroke of 1 March did not kill him. By June Comrade Stalin is back at his desk in the Kremlin, and the men who divided his offices at his bedside have a great deal to explain.",
  say="Spirit Stalin's Last Years. Event: Beria shot tonight, or tried in six months (the trial lets you read his testimony against Malenkov or Khrushchev)")
f('sp1', "The Doctors' Plot", rew=[E_DOCTORS],
  d="The case of the 'killer doctors' opened in January. The Leader still believes it. The Presidium must decide whether to believe it with him.",
  say="Event: carry the case on (Ryumin brings a new list in 60 days) or free the doctors; decides which Organs focus you can take")
f('sp2', "Poskrebyshev's List", rew=['add_political_power = 75', E_LIST],
  d="For twenty years Alexander Poskrebyshev kept the Leader's door. Now Stalin asks him for something new: the name of every man who would sit in his chair.",
  say='Opens the Court and Organs. Event: the Presidium count, faction by faction')
f('sp3', "Stalin's Testament", av=DATE('1955.6.1', 'It is after June 1955'),
  rew=['custom_effect_tooltip = SOV_sl_a8_tt', f'set_variable = {{ SOV_pres_voroshilov_faction = {FAVOURED} }}', 'add_stability = 0.05'],
  d="A sealed letter, in the Leader's own hand, to be opened before the Congress. Marshal Voroshilov has been told what it says.",
  say="Voroshilov's vote goes to the man Stalin favours. Stability +5%")
f('sp4', "Announce Stalin's Retirement", av=DATE('1955.12.21', "It is Stalin's 76th birthday (21 December 1955)"),
  rew=[f'remove_ideas = {LAST.key(0)}', COUNT, 'news_event = { id = Stalin.1 days = 1 }'],
  d="On his seventy-sixth birthday the Leader tells the Presidium that he will lay down the post of General Secretary at the Twentieth Congress.",
  say="Stalin's Last Years ends. News event; the seat count is shown")
f('sp5', 'The XX Congress', av=DATE('1956.2.14', 'The XX Congress has opened (14 February 1956)'),
  rew=[COUNT, f'country_event = {{ id = {NS}.20 days = 1 }}'],
  d="1,349 delegates in the Great Kremlin Palace elect the new General Secretary. Comrade Stalin will sit in the presidium, and watch.",
  say='Event: the faction with the most Presidium seats takes the Union; the old guard wins ties. Carry-overs apply')

# the court
f('co0', "Stalin's Court", rew=['set_country_flag = SOV_sl_court_open', E_DINNERS],
  d="The heirs compete for a seat at his table, and at his table they are watched.",
  say="Opens the decisions Stalin's Court. Event: Stalin's favourite (Kaganovich, Malenkov or Khrushchev) moves a Presidium vote")
f('co1', 'The Golubtsova File', rew=[SEAT('SOV_sl_co1_tt', "Saburov, Malenkov's man at Gosplan, is removed: Malenkov's faction loses a seat.", ('out', 'saburov')), E_GOLUB],
  d="Who gave the orders while the Leader lay on the floor at Kuntsevo for twelve hours? Malenkov did. And there is a file on his wife.",
  say="Saburov removed (Malenkov -1 seat). Event: open the case on Malenkov's wife (Popov removed) or keep it in the drawer (+100 political power)")
f('co2', "'Economic Problems of Socialism'", rew=[SEAT('SOV_sl_co2_tt', "Suslov becomes Second Secretary (a new seat); Shepilov, Khrushchev's man, takes Ideology: Khrushchev's faction gains a seat.",
  ('seat', 'second_secretary'), ('in', 'suslov', 'second_secretary'), ('in', 'shepilov', 'ideology')), ADD('SOV_sl_economic_problems')],
  d="The Leader's last book is to be studied in every Party cell from Brest to Sakhalin. Suslov will make sure that it is, and Shepilov will write the textbook.",
  say="Suslov to a new Second Secretary seat, Shepilov to Ideology (Khrushchev +1 seat). State of the Union: 'Economic Problems of Socialism'")
f('co3', 'Kosygin Returns to the Government', av=('Sugar or Steel has been settled', 'has_completed_focus = SOV_sl_ec2'),
  rew=[SEAT('SOV_sl_co3_tt', "Kosygin becomes Deputy Premier (a new seat); Pervukhin takes Light Industry: Malenkov's faction gains a seat.",
  ('seat', 'deputy_premier'), ('in', 'kosygin', 'deputy_premier'), ('in', 'pervukhin', 'light_industry')), SOTU('production_factory_efficiency_gain_factor', 0.05)],
  d="Alexei Kosygin survived the Leningrad Affair by a miracle. Malenkov wants him back where the consumer goods are made.",
  say="Kosygin to a new Deputy Premier seat, Pervukhin to Light Industry (Malenkov +1). Needs Sugar or Steel")
f('co4', 'Shelepin into the Presidium', av=("The Mingrelian Affair is settled", 'has_completed_focus = SOV_sl_or0'),
  rew=[SEAT('SOV_sl_co4_tt', "Shelepin enters on a new security seat as Khrushchev's man: Khrushchev's faction gains a seat.", ('seat', 'dep_security'), ('in', 'shelepin', 'dep_security'), ('side', 'shelepin', 4)),
       SOTU('political_power_factor', 0.05)],
  d="Alexander Shelepin, 'Iron Shurik' of the Komsomol, is young, hard and owes Khrushchev everything.",
  say="Shelepin to a new security seat (Khrushchev +1). Needs the Mingrelian Affair settled")
f('co5', 'The Bureau of the Presidium', rew=[SEAT('SOV_sl_co5_tt', 'The Bureau replaces the full Presidium: Andreyev and the Kolkhoz seat go (the old guard loses a seat).', ('out', 'andreyev'), ('drop', 'kolkhoz')), 'add_political_power = 75'],
  d="The Presidium of twenty-five elected in 1952 is too large to meet, and too large to purge. A Bureau of nine, chosen by the Leader, will decide.",
  say='Andreyev and the Kolkhoz seat dropped (old guard -1). Political power +75')

# the organs
f('or0', 'The Mingrelian Affair', rew=[E_MINGREL],
  d="Beria's Georgian network sits in Tbilisi and Kutaisi, waiting to learn whether it survived him.",
  say="Event: finish the purge of Georgia and arrest Kruglov, or rehabilitate the Mingrelians and keep Kruglov voting for Stalin's favourite (Georgian opinion either way)")
f('or1', "Ignatiev's Ministry", rew=[SEAT('SOV_sl_or1_tt', 'Abakumov goes and the MGB seat is abolished; Ignatiev takes the merged MVD for the old guard.', ('out', 'abakumov'), ('drop', 'mgb'), ('in', 'ignatiev', 'mvd')), ADD('SOV_sl_mvd')],
  d="One ministry for the police, the camps and state security, under Semyon Ignatiev, who answers to the Leader and to nobody else.",
  say="Abakumov out, MGB seat abolished, Ignatiev to the merged MVD. State of the Union: Ignatiev's MVD")
f('or2', 'The Forest Brothers and the UPA', rew=[UNIT(91, 'MVD Lvovskaya Diviziya', 'Strelkovaya Diviziya', 0.3), UNIT(12, 'MVD Pribaltiyskaya Diviziya', 'Strelkovaya Diviziya', 0.3),
  OPN('ukrainian', -5), OPN('lithuanian', -5), OPN('latvian', -5), OPN('estonian', -5), 'add_stability = 0.03'],
  d="In the forests of Volhynia and Samogitia the last partisans still fight. The MVD will finish them before the Congress.",
  say='MVD rifle divisions raised in Lvov and Riga; the insurgencies end: stability +3%, Ukrainian and Baltic opinion -5')
f('or3', 'Expand the Case', ex=['or4'], av=("The Doctors' Plot was carried on", F('SOV_sl_doctors_on')),
  rew=[SEAT('SOV_sl_or3_tt', "Molotov and Mikoyan are expelled, as the Leader demanded at the October Plenum: the old guard and Mikoyan's faction each lose a seat.", ('out', 'molotov'), ('out', 'mikoyan')), ADD('SOV_sl_terror')],
  d="The doctors named names, and Stalin told the October Plenum whose names they were: Molotov and Mikoyan.",
  say="Molotov and Mikoyan expelled. State of the Union: The Doctors' Case. Needs the case carried on")
f('or4', 'Socialist Legality', ex=['or3'], av=('The doctors were freed', F('SOV_sl_doctors_freed')),
  rew=[ADD('SOV_sl_legality'), REL('molotov', 20), REL('mikoyan', 20), OPN('ukrainian', 3), OPN('georgian', 3)],
  d="The organs will answer to the procurator, the procurator to the Party, and the Party to the Leader. More or less.",
  say='State of the Union: Socialist Legality. Needs the doctors freed')
f('or5', 'The Committee for State Security', av=DATE('1954.3.13', 'It is after 13 March 1954'),
  rew=[SUB('SOV_sl_mvd'), ADD('SOV_sl_kgb'), SEAT('SOV_sl_or5_tt', 'A KGB seat is created and Ignatiev moves there; he votes with the man Stalin favours.', ('seat', 'kgb'), ('in', 'ignatiev', 'kgb')),
       f'set_variable = {{ SOV_pres_ignatiev_faction = {FAVOURED} }}'],
  d="State security leaves the MVD to become a committee of the Council of Ministers, with its own chairman and its own seat.",
  say="Ignatiev's MVD becomes the KGB (State of the Union); a KGB seat, and Ignatiev votes with Stalin's favourite")

# the armed forces
f('ar0', "Stalin's Army", rew=[ADD('SOV_sl_standing_army'), 'army_experience = 25'],
  d="Five million men under arms, as in 1945, and the Leader will not hear of demobilisation while the Americans sit in Germany and Korea.",
  say="State of the Union: Stalin's Standing Army")
f('ar1', 'Recall Zhukov', rew=[E_ZHUKOV, UNIT(653, '1-ya Gvardeyskaya Strelkovaya Diviziya', 'Gvardeyskaya Strelkovaya Diviziya'), UNIT(653, '2-ya Gvardeyskaya Strelkovaya Diviziya', 'Gvardeyskaya Strelkovaya Diviziya')],
  d="The Marshal of Victory has spent five years commanding the Urals Military District from Sverdlovsk.",
  say="Two Guards rifle divisions in Sverdlovsk. Event: Zhukov takes the War Ministry (his own man, Khrushchev's, or not at all)")
f('ar2', "Vasilevsky's General Staff", rew=[ADD('SOV_sl_general_staff'), 'add_doctrine_cost_reduction = { name = SOV_sl_general_staff cost_reduction = 0.5 uses = 1 category = land_doctrine }'],
  d="Marshal Vasilevsky plans for a war fought with atomic weapons, from the Elbe to the Channel in two weeks.",
  say="State of the Union: Vasilevsky's General Staff. Land doctrine -50% cost")
f('ar3', 'The T-54 at Nizhny Tagil', av=('At least 30 military factories', 'num_of_military_factories > 29'),
  rew=[TB('armor_medium', 2), AT(653, 'arms_factory', 2, 2), UNIT(219, '4-ya Gvardeyskaya Kantemirovskaya Tankovaya Diviziya', 'Tankovaya Diviziya', 0.4)],
  d="Uralvagonzavod at Nizhny Tagil turns out the T-54 by the thousand. The Kantemirovka division gets the first of them.",
  say='Medium tank research bonus x2; two military factories at Nizhny Tagil (Sverdlovsk); the Kantemirovka Guards tank division')
f('ar4', 'The Mechanised Divisions',
  rew=[UNIT(219, '1-ya Gvardeyskaya Mekhanizirovanaya Diviziya', 'Gvardeyskaya Mekhanizirovanaya Diviziya'), UNIT(219, '2-ya Gvardeyskaya Mekhanizirovanaya Diviziya', 'Gvardeyskaya Mekhanizirovanaya Diviziya'),
       UNIT(219, '3-ya Gvardeyskaya Mekhanizirovanaya Diviziya', 'Gvardeyskaya Mekhanizirovanaya Diviziya'), TB('infantry_vehicles', 1), AT(221, 'arms_factory', 1, 1)],
  d="The rifle divisions of the war become mechanised divisions on BTR-152 carriers from the Moscow ZIS works.",
  say='Three Guards mechanised divisions; infantry vehicle research bonus; a military factory in Kharkov')
f('ar5', "Stalin's Big Fleet", rew=[ADD('SOV_sl_big_fleet'), AT(195, 'dockyard', 2, 2), AT(197, 'dockyard', 2, 2), TB('screen_hull_heavy', 1), 'navy_experience = 50'],
  d="Admiral Kuznetsov's ten-year programme: Sverdlov cruisers from the Baltic Yard in Leningrad and the Marti yard in Nikolayev.",
  say="State of the Union: Stalin's Big Fleet; two dockyards in Leningrad and two in Nikolayev; heavy cruiser research bonus")
f('ar6', 'The Totskoye Exercise', av=DATE('1954.9.14', 'It is after 14 September 1954'), rew=[E_TOTSK],
  d="An army that has never seen an atomic blast cannot fight through one.",
  say='Event: drop a real bomb on the range in Chkalov oblast (army experience +100, land doctrine -50% cost, a land research facility; stability -2%) or not')
f('ar7', 'The RDS-6s and the Tu-16', rew=['add_nuclear_bombs = 5', TB('nuclear_weapons', 1), TB('bomber_strategic', 1), AT(249, 'arms_factory', 1, 1)],
  d="Sakharov's 'layer cake' was tested at Semipalatinsk on 12 August 1953. Kazan's aircraft plant No. 22 builds the bomber to carry it.",
  say='Five nuclear bombs; nuclear weapons and strategic bomber research bonuses; a military factory in Kazan')
f('ar8', 'Project 82: The Stalingrad Battlecruisers', rew=[AT(197, 'dockyard', 2, 2), AT(195, 'dockyard', 1, 1), TB('screen_hull_heavy', 2), TB('naval_weapon', 1), COST(3)],
  d="The Leader's own ships: 40,000 tonnes, 305 mm guns, 35 knots. Three are building at Nikolayev, Molotovsk and Leningrad. Without him they would be scrap.",
  say='Three more dockyards (Nikolayev, Leningrad); heavy hull research bonus x2 and naval weapons bonus; monthly expenses +3')
f('ar9', 'The Unified Command', av=('The Warsaw Treaty has been signed', 'has_global_flag = SOV_warsaw_pact_founded'),
  rew=[ADD('SOV_sl_unified_command'), 'every_country = { limit = { check_variable = { Sphere_Leader = SOV.id } } army_experience = 15 }'],
  d="Marshal Konev commands the armies of the camp from Moscow; every Polish, Czech and Hungarian division answers to him.",
  say='State of the Union: Unified Command of the Camp; every sphere member gains army experience. Needs the Warsaw Treaty')
f('ar10', 'Zhukov and the Party', av=('Zhukov sits in the Presidium', F('SOV_sl_zhukov_in')), rew=[E_ZPARTY],
  d="The Marshal wants the commissars out of his army.",
  say="Event: Zhukov's Army (organisation, speed) or The Party Commands the Army (Zhukov out, Konev in). Needs Zhukov in the Presidium")
f('ar11', 'The Berkut Ring', rew=[AT(219, 'anti_air_building', 3), AT(244, 'anti_air_building', 3), AT(244, 'radar_station', 2), TB('rocketry_sam', 2), COST(2)],
  d="Fifty-six S-25 missile sites in two rings around Moscow, so that no American bomber reaches the Kremlin.",
  say='Anti-air +3 in Moscow and Moscow oblast, radar +2; surface-to-air missile research bonus x2; monthly expenses +2')

# the economy: the Great Construction Projects of Communism
f('ec0', 'The Fifth Five-Year Plan', rew=[PLAN_SET, 'set_country_flag = SOV_sl_projects_open'],
  d="The plan for 1951-1955 promises 70% more industrial output. Gosplan has set targets for every factory in the Union, and it will count them.",
  say='State of the Union: Five-Year Plan. Sets targets: +15% civilian factories, +20% refineries, +10% agro-industrial complexes by the review. Opens the decisions The Great Projects')
f('ec1', 'The Kuibyshev Hydroelectric Station', rew=[AT(251, 'renewable_powerplant', 2, 3), AT(251, 'water_infrastructure', 1), COST(2), 'add_manpower = -20000'],
  d="The largest power station in the world, rising across the Volga at Zhiguli, built by the prisoners of Kuneevlag.",
  say='Two power plants and a water works in Kuybyshev (3 building slots); monthly expenses +2; manpower -20,000')
f('ec2', 'Sugar or Steel', rew=[E_COURSE],
  d="Malenkov speaks of shoes and sugar. Kaganovich speaks of tanks.",
  say="Event: Malenkov's New Course (State of the Union; civilian factories in Gorky and Leningrad) or military factories in Sverdlovsk and Chelyabinsk")
f('ec3', 'The Stalingrad Hydroelectric Station', rew=[AT(217, 'renewable_powerplant', 2, 2), AT(2088, 'water_infrastructure', 1, 1), OPN('russian', 3)],
  d="A second Volga dam, at the city that bears the Leader's name.",
  say='Two power plants in Stalingrad, a water works in Stalingrad oblast')
f('ec4', 'The Camps Keep Building', ex=['ec5'], rew=[ADD('SOV_sl_camps_build'), AT(397, 'synthetic_refinery', 1, 1), AT(397, 'steel_factory', 1, 1)],
  d="Two and a half million prisoners dig the canals, lay the railways and mine the coal of Vorkuta.",
  say="State of the Union: The Camps Build; a refinery and a steelworks at Vorkuta (Komi). Keeps the Main Turkmen Canal and the Polar Railway open")
f('ec5', 'The Amnesty', ex=['ec4'], rew=['add_manpower = 150000', 'add_stability = 0.05', 'set_country_flag = SOV_sl_amnesty', 'custom_effect_tooltip = SOV_sl_carry_amnesty_tt', COST(-2)],
  d="Short sentences, mothers, the old and the sick go home: a million people walk out of the camps.",
  say='Manpower +150,000, stability +5%, monthly expenses -2. The Main Turkmen Canal closes; the Polar Railway is built at half the pace. Carries over: Khrushchev starts with the camps closed')
f('ec6', 'The Main Turkmen Canal', av=('The camps still build', 'has_country_flag = SOV_sotu_SOV_sl_camps_build'),
  rew=[AT(2094, 'water_infrastructure', 1, 1), AT(2098, 'water_infrastructure', 1, 1), AT(874, 'water_infrastructure', 1, 1), COST(3),
       GAMBLE(52, 53, 60, 365, tt('SOV_sl_ec6_tt', 'In a year we will know whether the canal holds against the Kara Kum.'))],
  d="1,100 km from the Amu Darya to Krasnovodsk across the Kara Kum desert. Khrushchev would cancel it. The Leader will not.",
  say='Water works in Karakalpakia, Tashauz and Krasnovodsk; monthly expenses +3. A year later: water reaches Kazandzhik (2 agro-complexes in Mary) or the sands bury it. Needs the camps')
f('ec7', 'The Kakhovka Reservoir', rew=[AT(196, 'renewable_powerplant', 1, 2), AT(196, 'water_infrastructure', 1), AT(137, 'agri_industrial_complex', 1, 1), OPN('ukrainian', 5)],
  d="A dam across the Dnieper at Kakhovka, and the South Ukrainian and North Crimean canals to water the steppe down to Kerch.",
  say='Power plant and water works at Kherson; an agro-complex in Crimea; Ukrainian opinion +5')
f('ec8', 'The Kazakh Steppe', rew=[E_STEPPE],
  d="Virgin land, or canals first?",
  say="Event: Khrushchev's Virgin Lands (3 agro-complexes; a year later a record harvest or black storms) or Kaganovich's irrigation. Carries over to that man's tree")
f('ec9', 'The Obninsk Reactor', av=DATE('1954.6.27', 'It is after 27 June 1954'), rew=[AT(205, 'nuclear_powerplant', 1, 1), TB('nuclear_reactor', 1)],
  d="AM-1 at Obninsk, Kaluga oblast: five megawatts, the first atomic power station in the world.",
  say='A nuclear power plant at Obninsk (Kaluga); nuclear reactor research bonus')
f('ec10', 'Construction 501: The Polar Railway',
  rew=['if = { limit = { has_country_flag = SOV_sotu_SOV_sl_camps_build } ' + AT(579, 'infrastructure', 2) + ' ' + AT(568, 'infrastructure', 2) + ' ' + AT(568, 'steel_factory', 1, 1) + ' } '
       'else = { ' + AT(579, 'infrastructure', 1) + ' ' + AT(568, 'infrastructure', 1) + ' add_political_power = -50 }', COST(2), 'custom_effect_tooltip = SOV_sl_ec10_tt'],
  d="1,300 km of railway from Salekhard to Igarka through the permafrost, built by the prisoners of Construction 501 and 503 to bring Norilsk's nickel to the sea.",
  say='With the camps: infrastructure +2 in Yamal and Krasnoyarsk and a Norilsk steelworks; without: infrastructure +1 and -50 political power. Monthly expenses +2')
f('ec11', 'Review the Fifth Plan', av=DATE('1955.12.1', 'It is after 1 December 1955'), rew=[PLAN_REVIEW],
  d="Gosplan counts what was built against what was promised. The figures will be read to the Congress.",
  say="Two targets of three met: stability +5%, Saburov votes with Stalin's favourite, the next plan carries over. Otherwise event: who answers for the Plan (a faction loses seats)")

# the nationalities
f('nt0', 'The Nationalities Question', rew=['set_country_flag = SOV_sl_transfers_open', 'add_political_power = 50'],
  d="Comrade Stalin was People's Commissar of Nationalities before anyone else in the Presidium had a post. He has not changed his mind about any of them.",
  say='Opens the decisions Population Transfers (they move cores and people)')
f('nt3', 'The Caucasus Commissions', rew=['set_country_flag = SOV_sl_caucasus_open', 'add_political_power = 75', OPN('armenian', 3), OPN('azerbaijani', -3)],
  d="Karabakh, Nakhichevan, Abkhazia: every border in the Caucasus is a grievance, and every grievance is a lever.",
  say='Opens the Caucasus decisions; political power +75')
f('nt4', 'Restructure Kazakhstan', rew=['set_country_flag = SOV_sl_kazakh_open', AT(404, 'steel_factory', 1, 1), OPN('kazakhstani', -3)],
  d="New oblast borders on the steppe, and Karaganda's coal and steel for the Union.",
  say='Opens the Kazakh decisions; a steelworks at Karaganda')
f('nt5', 'Rotate the First Secretaries', rew=[E_SECR],
  d="No first secretary may grow roots.",
  say='Event: Russians to every republic (stability, Russian opinion) or local men (republic opinions)')
f('nt1', 'Punish the Disloyal Peoples', ex=['nt2'], rew=['set_country_flag = SOV_sl_harsh', 'add_stability = -0.03', OPN('russian', 5)],
  d="The Chechens, the Crimean Tatars and the Volga Germans stay where they were sent in 1944, and others may join them.",
  say='Opens the deportation decisions. Stability -3%, Russian opinion +5')
f('nt2', 'Reward the Loyal Peoples', ex=['nt1'], rew=['set_country_flag = SOV_sl_lenient'] + [OPN(r, 5) for r in ('ukrainian', 'kazakhstani', 'armenian', 'georgian')],
  d="New republics for the Koreans and the Germans, and a road home for some of the exiles.",
  say='Opens the resettlement decisions; republic opinions +5')
f('nt6', "Stalin's Map", av=('Three population transfers done', 'check_variable = { SOV_sl_transfers > 2 }'),
  rew=['add_stability = 0.1', 'add_political_power = 100'],
  d="The map of the Union is drawn as he wants it, and no successor will dare to redraw it.",
  say='Stability +10%, political power +100. Needs three transfer decisions')

# abroad
f('ab0', 'The Molotov Doctrine', rew=['set_country_flag = SOV_sl_abroad_open', 'set_country_flag = SOV_sl_egypt_open', 'add_war_support = 0.03'],
  d="No retreat from the Elbe, from Korea or from Port Arthur. What the Red Army took, the camp keeps.",
  say='Opens the decisions The Molotov Doctrine Abroad (Korea, Viet Minh, Egypt)')
f('ab2', 'Hold the Line in Korea', av=('The Korean War goes on', 'has_global_flag = korean_war'),
  rew=['KPA = { add_equipment_to_stockpile = { type = infantry_equipment amount = 5000 producer = SOV } }', 'set_variable = { Volunteer_Allowance^KPA = 5 }', 'air_experience = 25',
       AT(408, 'air_base', 2)],
  d="MiG-15s of the 64th Fighter Corps fly over the Yalu from Andong, and Vladivostok's airfields are filled to cover them.",
  say='5,000 rifles for the Korean army, volunteers allowed, air experience +25, air base +2 at Vladivostok. Needs the war going on')
f('ab1', 'Port Arthur', rew=[E_LUSHUN],
  d="The Soviet base at the tip of the Liaodong peninsula, held since 1945.",
  say="Event: keep the garrison (Chinese access, Chinese opinion down) or hand it back")
f('ab3', 'The Grigulevich Plan', rew=[E_TITO, 'set_country_flag = SOV_sl_yug_open'],
  d="Tito has defied the Leader for five years. The MGB has a man in Belgrade.",
  say='Event: send the assassin (40%: Tito dies and Yugoslavia joins the sphere; 60%: exposed, threat +2) or recall him. Opens the Yugoslav border decisions')
f('ab4', 'No State Treaty for Austria', rew=['set_global_flag = SOV_sl_austria_kept', 'set_country_flag = SOV_sl_austria_open', AT(152, 'air_base', 1)],
  d="The Soviet zone of Austria, from the Enns to the Hungarian border, stays Soviet.",
  say='Opens the decision Proclaim a Socialist Austria; an air base in eastern Vienna')
f('ab5', 'The Gao Gang Affair', rew=[E_GAO],
  d="Manchuria's master is in trouble in Beijing.",
  say="Event: drop Gao (Chinese opinion up) or protect him (Chinese opinion down)")
f('ab6', 'The Warsaw Treaty', av=DATE('1955.5.14', 'It is after 14 May 1955'), rew=[E_WARSAW],
  d="One treaty, one command, from the Elbe to the Black Sea.",
  say='Event: sign the Warsaw Treaty (the sphere grants military access; unlocks the Unified Command)')
f('ab7', 'The Socialist Camp', av=('China thinks well of us (opinion above 20)', 'PRC = { has_opinion = { target = SOV value > 20 } }'),
  rew=[ADD('SOV_sl_camp'), 'custom_effect_tooltip = SOV_sl_f5_tt', 'hidden_effect = { set_temp_variable = { New_sphere_leader = SOV.id } '
       + ' '.join(f'if = {{ limit = {{ country_exists = {t} has_government = communism }} {t} = {{ add_to_sphere = yes }} }}' for t in ('PRC', 'VIN')) + ' }'],
  d="From the Elbe to the Yalu, eight hundred million people under one red banner and one leader.",
  say='State of the Union: The Socialist Camp; China and the Viet Minh join the Soviet sphere. Needs Chinese opinion above 20')
