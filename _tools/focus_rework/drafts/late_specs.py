"""Writes drafts/<key>/data.py for the late trees from compact specs. Run once: python late_specs.py (from drafts/).
Each spec: key, prefix, tree, ns, title, plans, start, end, intro, meter (label, var, start or None, text, word), hero, three or four
domestic branches and one foreign branch of ten (name, card text[, date]) items, optional choices / succession / extra."""
import os, pprint

L = lambda *a: a
SPECS = []
def spec(**k): SPECS.append(k)

# ---------------- Kaganovich line ----------------
spec(key='egorychev', prefix='SOV_eg_', tree='SOV_Egorychev', ns='sov_egorychev', title='Egorychev', plans=[11, 12], start='1981.02.23', end='1991.12.25',
     intro=('Egorychev Elected', 'sov_shelepin.20 after the 1981 Congress: Shelepin\'s ally from Moscow', 'sov_shelepin.20'),
     meter=('Self-management', 'SOV_eg_self', 30, 'how far workers\' councils and local soviets run their own affairs.', 'Self-management'),
     hero='Egorychev\'s Union, 1981 to 1991: self-management and a reformed constitution', fp_line='Escalation',
     goals='expand self-management, reform the constitution',
     branches=[
      ('Expand Self-Management', [L('Expand Self-Management', 'The plan\'s first goal: Self-management +5, people content'), L('Councils Elect the Directors', 'Self-management +10, Party irritated'),
        L('Self-Managing Kolkhozes', 'Food up, Self-management +5'), L('Workers\' Shares in Profit', 'Productivity up'), L('Councils Above the Ministries', 'Self-management +10, planning speed down'),
        L('Councils Beside the Ministries', 'Planning speed up'), L('Self-Managed Housing Cooperatives', 'People content'), L('A Congress of Labour Collectives', 'Self-management +5, stability up', '1985.06.01'),
        L('Socialist Enterprise Law', 'Productivity up', '1987.06.30'), L('A Self-Managing Union', 'Stability up, Self-management +10')]),
      ('Reform the Constitution', [L('Reform the Constitution', 'The plan\'s second goal: stability up'), L('The Constitutional Commission', 'Party content'),
        L('Elected Soviets with Choice', 'People content, Party irritated'), L('A Constitutional Court', 'Stability up'), L('The Party Article Rewritten', 'Party irritated, people content'),
        L('The Party Article Kept', 'Party content'), L('Republic Rights Expanded', 'Republic opinions up'), L('The XXVII Congress', 'Stability up', '1986.02.25'),
        L('A Referendum on the Constitution', 'People content', '1988.10.01'), L('The Egorychev Constitution', 'Stability up, Self-management +5')]),
      ('The Moscow Party', [L('The Moscow Party', 'Egorychev\'s old city organisation: Party content'), L('Komsomol Cadres to the Ministries', 'Political power up'),
        L('Against Corruption', 'Stability up'), L('The KGB under the Party', 'KGB efficiency up'), L('Purge the Old Guard', 'Party irritated, political power up'),
        L('Pension the Old Guard', 'Party content'), L('Moscow Housing Programme', 'People content'), L('A Younger Politburo', 'Political power up'),
        L('Open Party Meetings', 'People content'), L('The Party Renewed', 'Stability up')])],
     fp=('Escalation', [L('Escalation', 'The plan\'s foreign line: war support up'), L('Arms for the Sandinistas', 'NIC opinion up'), L('Advisers for Angola', 'ANG opinion up'),
        L('The SS-20 Forward', 'Military production up'), L('Hold Afghanistan', 'Army experience, war support up'), L('A Political Settlement in Kabul', 'Stability up'),
        L('Missile Parity', 'War support up'), L('The Third World Front', 'War support up'), L('No INF Treaty', 'War support up'), L('A Socialist Camp United', 'Stability up')]))

spec(key='gorbachev_st', skip=True)

# ---------------- Khrushchev line ----------------
spec(key='semichastny', prefix='SOV_se_', tree='SOV_Semichastny', ns='sov_semichastny', title='Semichastny', plans=[11, 12], start='1984.03.01', end='1991.12.25',
     intro=('Semichastny Elected', 'sov_shelepin.21 (1984): Shelepin\'s heir, once his deputy at the KGB', 'sov_shelepin.21'),
     meter=('Union cohesion', 'SOV_se_coh', 50, 'how firmly the republics, the Party and the economy hold together.', 'Cohesion'),
     hero='Semichastny\'s Union, 1984 to 1991: fix the Union', fp_line='Unenthusiastic Détente', goals='fix the Union',
     branches=[
      ('Fix the Union', [L('Fix the Union', 'The plan\'s goal: Cohesion +5'), L('A Union Treaty Commission', 'Republic opinions up'), L('Republic Budgets Audited', 'Stability up'),
        L('Russian Interests Heard', 'russian_opinion up'), L('A Renewed Federation', 'Cohesion +10, republic opinions up'), L('A Firm Centre', 'Cohesion +5, republic opinions down'),
        L('Against Nationalist Fronts', 'Stability up'), L('The Union Treaty Signed', 'Cohesion +10', '1990.03.01'), L('Economic Union of Republics', 'Trade up'), L('The Union Renewed', 'Stability up, Cohesion +5')]),
      ('Discipline and Order', [L('Discipline and Order', 'Productivity up'), L('Raids on Idlers', 'Productivity up, people irritated'), L('The Anti-Alcohol Decree', 'Manpower up, people irritated', '1985.05.16'),
        L('Against the Cotton Mafia', 'Stability up, uzbekistani_opinion down'), L('The KGB in the Economy', 'KGB efficiency up, Cohesion +5'), L('The Procuracy in the Economy', 'Stability up'),
        L('Labour Collectives', 'Productivity up'), L('Order in the Republics', 'Cohesion +5'), L('Self-Financing Firms', 'Productivity up', '1988.01.01'), L('A Disciplined Economy', 'Stability up')]),
      ('The Komsomol Generation', [L('The Komsomol Generation', 'Shelepin\'s heirs in power: Party content'), L('Young Ministers', 'Political power up'), L('Television Reformed', 'People content'),
        L('Youth Cooperatives', 'Consumer goods up'), L('Limited Glasnost', 'People content, Party irritated'), L('No Glasnost', 'Party content'), L('Afghan Veterans Heard', 'Stability up'),
        L('The XXVII Congress', 'Stability up', '1986.02.25'), L('A Party Conference', 'Party content', '1988.06.28'), L('A New Generation in Power', 'Stability up')])],
     fp=('Unenthusiastic Détente', [L('Unenthusiastic Détente', 'Talk, trust nothing: stability up'), L('Geneva Talks', 'USA opinion up'), L('China Normalised', 'PRC opinion up'),
        L('Arms for Allies', 'Military production up'), L('Leave Afghanistan Slowly', 'Stability up'), L('Stay in Kabul', 'War support up'), L('Japan and the Kurils', 'JAP opinion up'),
        L('Trade with Europe', 'Trade up'), L('A Bloc Kept Together', 'Stability up'), L('Peace on Our Terms', 'Stability up')]))

spec(key='shelest2', prefix='SOV_s2_', tree='SOV_Shelest_Second', ns='sov_shelest2', title='Shelest, Chapter 2', plans=[11, 12], start='1981.03.15', end='1991.12.25',
     intro=('The Republics at the Congress', 'sov_shelest.1 (1981): the second chapter loads', 'sov_shelest.1'),
     meter=('Republican autonomy', 'SOV_ss_rep', None, 'how far the republics govern themselves.', 'Autonomy'), meter_shared=True, tmp='ss_d',
     hero='Shelest\'s Union, chapter 2 (1981 to 1991): a Union of nations', fp_line='Confrontation', goals='support nationalism, halt reforms',
     branches=[
      ('A Union of Nations', [L('A Union of Nations', 'Autonomy +5, republic opinions up'), L('Republic Citizenship', 'Autonomy +10'), L('National Academies', 'Research up'),
        L('Republic Armies Studied', 'Army content'), L('Sovereign Republics', 'Autonomy +10, stability down'), L('Autonomous Republics', 'Stability up'), L('The Baltic Question', 'Republic opinions up'),
        L('Russia as a Republic', 'russian_opinion up'), L('A New Union Treaty', 'Autonomy +5', '1989.06.01'), L('The Commonwealth Debate', 'Stability up')]),
      ('No More Reforms', [L('No More Reforms', 'Party content'), L('Fixed Prices Kept', 'People content'), L('Gosplan by Republic', 'Planning speed up'), L('Oil Pays the Bills', 'Trade up'),
        L('No Cooperatives', 'Party content'), L('Small Cooperatives', 'Consumer goods up'), L('Coal and Steel', 'Military production up'), L('The Food Programme', 'Food up', '1982.05.24'),
        L('The Twelfth Plan', 'Planning speed up', '1986.01.01'), L('Stability First', 'Stability up')]),
      ('Kyiv in Moscow', [L('Kyiv in Moscow', 'Party content'), L('Ukrainian Cadres', 'ukrainian_opinion up'), L('Chernobyl Answered', 'ukrainian_opinion up', '1986.04.27'),
        L('The KGB Reined In', 'People content'), L('A Ukrainian Premier', 'Autonomy +5'), L('A Russian Premier', 'russian_opinion up'), L('The Dnipro Industry', 'Productivity up'),
        L('The XXVII Congress', 'Stability up'), L('Rukh Tolerated', 'Autonomy +5, people content', '1989.09.08'), L('A Ukrainian Union', 'Stability up')])],
     fp=('Confrontation', [L('Confrontation', 'War support up'), L('No Geneva', 'War support up'), L('Arms for Nicaragua', 'NIC opinion up'), L('Missiles in Europe', 'Military production up'),
        L('Hold Afghanistan', 'War support up'), L('Leave Afghanistan', 'Stability up'), L('Angola Defended', 'ANG opinion up'), L('The Bloc Disciplined', 'Stability up'),
        L('No INF', 'War support up'), L('The Camp Holds', 'Stability up')]))

spec(key='baibakov', prefix='SOV_bb_', tree='SOV_Baibakov', ns='sov_baibakov', title='Baibakov', plans=[11, 12], start='1981.03.15', end='1991.12.25',
     intro=('Baibakov\'s Second Mandate', 'After the XXVI Congress in the Mikoyan tree (sov_baibakov.10)', 'SOV_Mikoyan: XXVIth Congress'),
     meter=('Integration with the West', 'SOV_bb_int', 20, 'how far the Soviet economy trades and works with the West.', 'Integration'),
     hero='Baibakov\'s Union, 1981 to 1991: the workshop of the world', fp_line='Western Integration', goals='democratisation, workshop of the world, a man on Mars',
     branches=[
      ('Workshop of the World', [L('Workshop of the World', 'The plan\'s goal: Integration +5, productivity up'), L('Joint Ventures', 'Integration +10, trade up'),
        L('Export Zones', 'Integration +5, trade up'), L('Gosplan Slimmed', 'Planning speed up'), L('A Convertible Rouble', 'Integration +10, stability down'), L('A Trade Rouble', 'Trade up'),
        L('GATT Observer', 'Integration +5', '1986.08.15'), L('Western Banks in Moscow', 'Integration +5'), L('Soviet Goods Abroad', 'Trade up'), L('The Workshop of the World', 'Stability up, Integration +5')]),
      ('Democratisation', [L('Democratisation', 'The plan\'s goal: people content'), L('Contested Elections', 'People content, Party irritated'), L('A Free Press', 'People content'),
        L('Civic Associations', 'Stability up'), L('A Parliament', 'People content, Party irritated', '1989.05.25'), L('A Stronger Supreme Soviet', 'Stability up'), L('Courts Independent', 'Stability up'),
        L('A President', 'Political power up', '1990.03.15'), L('Parties Allowed', 'Party irritated, people content'), L('A Democratic Union', 'Stability up')]),
      ('A Man on Mars', [L('A Man on Mars', 'The plan\'s goal: research up'), L('Energia', 'Research up', '1987.05.15'), L('Mir', 'Research up', '1986.02.20'),
        L('Phobos Probes', 'Research up', '1988.07.07'), L('A Joint Mission with NASA', 'USA opinion up, Integration +5'), L('A Soviet Mission Alone', 'War support up'), L('Buran', 'Research up', '1988.11.15'),
        L('The Mars Ship', 'Research up'), L('Cosmonauts to Mars', 'Stability up'), L('Red Planet', 'Stability up, people content')])],
     fp=('Western Integration', [L('Western Integration', 'Trade up'), L('Summits with Reagan', 'USA opinion up'), L('The European Community', 'Trade up'), L('Japan\'s Investment', 'JAP opinion up'),
        L('Leave Afghanistan', 'Stability up'), L('Stay in Afghanistan', 'War support up'), L('The INF Treaty', 'USA opinion up'), L('Credits from Bonn', 'WGR opinion up'),
        L('A Common European Home', 'Integration +5'), L('Partners, Not Rivals', 'Stability up')]))

# ---------------- Beria line ----------------
spec(key='braun2', prefix='SOV_b2_', tree='SOV_Braun_Second', ns='sov_braun2', title='Braun, Chapter 2', plans=[11, 12], start='1981.03.15', end='1991.12.25',
     intro=('Fifteen Years of Braun', 'sov_braun.1 (1981): the second chapter loads', 'sov_braun.1'),
     meter=('Decentralisation', 'SOV_bn_dec', None, 'how much the republics and enterprises decide for themselves.', 'Decentralisation'), meter_shared=True, tmp='bn_d',
     hero='Braun\'s Union, chapter 2 (1981 to 1991): a commonwealth or a union', fp_line='Confrontation', goals='indigenization, economic reform, decentralisation',
     branches=[
      ('The Commonwealth Question', [L('The Commonwealth Question', 'Decentralisation +5'), L('Republic Currencies Studied', 'Decentralisation +5'), L('A Council of Heads of Republics', 'Stability up'),
        L('Common Defence', 'Army content'), L('A Commonwealth', 'Decentralisation +15, stability down'), L('A Federation', 'Stability up, Decentralisation -5'), L('Common Foreign Policy', 'Stability up'),
        L('The Treaty Signed', 'Stability up', '1988.11.07'), L('Republic Seats at the UN', 'Republic opinions up'), L('A Union Settled', 'Stability up')]),
      ('A Market Economy', [L('A Market Economy', 'Productivity up'), L('Free Prices', 'Productivity up, people irritated'), L('Private Farms', 'Food up'), L('A Stock Exchange', 'Trade up'),
        L('Shock Therapy', 'Productivity up, stability down'), L('A Gradual Market', 'Stability up'), L('Foreign Investment', 'Trade up'), L('Republic Banks Freed', 'Decentralisation +5'),
        L('Privatisation Vouchers', 'Productivity up', '1989.01.01'), L('A Socialist Market Achieved', 'Stability up')]),
      ('The Peoples', [L('The Peoples', 'Republic opinions up'), L('The Volga Germans\' Republic', 'People content'), L('The Crimean Tatars Home', 'Stability up'),
        L('Karabakh Settled', 'armenian_opinion up, azerbaijani_opinion up', '1988.02.20'), L('Native Languages First', 'Republic opinions up, russian_opinion down'), L('Two State Languages', 'Stability up'),
        L('The Baltic Fronts', 'Decentralisation +5'), L('Peoples\' Congress', 'Stability up'), L('Russians in the Republics', 'russian_opinion up'), L('A Family of Nations', 'Stability up')])],
     fp=('Confrontation', [L('Confrontation', 'War support up'), L('No Geneva', 'War support up'), L('Arms for Allies', 'Military production up'), L('The SS-20', 'War support up'),
        L('Hold Afghanistan', 'War support up'), L('Leave Afghanistan', 'Stability up'), L('Nicaragua', 'NIC opinion up'), L('The Bloc', 'Stability up'), L('No INF', 'War support up'), L('The Camp', 'Stability up')]))

spec(key='razlatsky', prefix='SOV_rz_', tree='SOV_Razlatsky', ns='sov_razlatsky', title='Razlatsky', plans=[10, 11, 12], start='1977.11.01', end='1991.12.25',
     intro=('Razlatsky Takes Power', 'sov_quad.2 (1977): the Quadrumvirate\'s balance broke', 'sov_quad.2'),
     meter=('Socialisation', 'SOV_rz_soc', 20, 'how much of the economy is back under the workers\' state.', 'Socialisation'),
     hero='Razlatsky\'s Union, 1977 to 1991: Beria\'s market undone', fp_line='Confrontation', goals='purge Beria\'s economic policies, expel foreign companies, socialise industry',
     branches=[
      ('Purge Beria\'s Economics', [L('Purge Beria\'s Economics', 'Socialisation +5, Party content'), L('Close the Special Zones', 'Socialisation +5, trade down'), L('Ban the Cooperatives', 'Socialisation +10, people irritated'),
        L('Gosplan Restored', 'Planning speed up'), L('Trial of the Market Economists', 'Socialisation +10, stability down'), L('Retire the Market Economists', 'Stability up'),
        L('Fixed Prices Restored', 'People content'), L('The XXVI Congress', 'Stability up', '1981.02.23'), L('The Twelfth Plan', 'Planning speed up', '1986.01.01'), L('A Planned Economy Again', 'Stability up')]),
      ('Expel the Foreign Companies', [L('Expel the Foreign Companies', 'Socialisation +5, trade down'), L('Nationalise the Joint Ventures', 'Socialisation +10'), L('Cancel the Western Loans', 'Stability down'),
        L('Comecon First', 'Trade up'), L('Seize the Assets', 'Socialisation +5, USA opinion down'), L('Buy Them Out', 'Stability up'), L('Soviet Licences', 'Research up'),
        L('Import Substitution', 'Productivity up'), L('Autarky', 'Socialisation +5'), L('A Self-Sufficient Union', 'Stability up')]),
      ('Socialise Industry', [L('Socialise Industry', 'Socialisation +5'), L('Workers\' Control', 'Productivity up, Socialisation +5'), L('Shock Brigades', 'Military production up'),
        L('Housing for Workers', 'People content'), L('Factory Soviets', 'Socialisation +10, Party irritated'), L('Party Committees in Factories', 'Party content'), L('The Steel Cities Rebuilt', 'Productivity up'),
        L('A Workers\' Constitution', 'Stability up', '1984.11.07'), L('The 70th Anniversary', 'Stability up', '1987.11.07'), L('The Workers\' State Restored', 'Stability up, Socialisation +5')]),
      ('The Purge of the Four', [L('The Purge of the Four', 'Political power up'), L('Ryasnoy\'s Men Arrested', 'KGB efficiency up'), L('Meshyk\'s Republics Reined In', 'Republic opinions down, stability up'),
        L('Merkulov Pensioned', 'Party content'), L('Show Trials', 'Political power up, stability down'), L('Quiet Retirements', 'Stability up'), L('A New Politburo', 'Political power up'),
        L('The KGB Purged', 'KGB efficiency up'), L('Razlatsky\'s Cadres', 'Party content'), L('One Line, One Leader', 'Stability up')])],
     fp=('Confrontation', [L('Confrontation', 'War support up'), L('Leave the Treaty of Coordinated Sovereignty', 'Stability up'), L('Arms for Hanoi', 'VIN opinion up'), L('The SS-20', 'War support up'),
        L('Intervene in Afghanistan', 'War support up, stability down', '1979.12.12'), L('Advisers Only', 'Stability up', '1979.12.12'), L('Arms for Nicaragua', 'NIC opinion up'),
        L('Missile Parity', 'War support up'), L('No Détente', 'War support up'), L('The Camp Holds', 'Stability up')]))

spec(key='bakatin', prefix='SOV_bk_', tree='SOV_Bakatin', ns='sov_bakatin', title='Bakatin', plans=[12], start='1987.11.07', end='1991.12.25',
     intro=('Bakatin Elected President', 'sov_quad.3 (1987 Union Congress): SOV_BER.4', 'sov_quad.3'),
     meter=('Pan-European community', 'SOV_bk_pan', 20, 'how far the Union has joined a common European home.', 'Community'),
     hero='Bakatin\'s Union, 1987 to 1991: a pan-European community', fp_line='Cooperation', goals='formalise a pan-European community',
     branches=[
      ('A Common European Home', [L('A Common European Home', 'The plan\'s goal: Community +5'), L('Talks with the EC', 'Trade up, Community +5'), L('Visas Eased', 'People content'),
        L('The Council of Europe', 'Community +5'), L('Associate the Union to the EC', 'Community +15, stability down'), L('A Free-Trade Area', 'Trade up'), L('European Credits', 'Productivity up'),
        L('The Paris Summit', 'Community +5', '1990.11.19'), L('Joint Institutions', 'Stability up'), L('The Pan-European Community', 'Stability up, Community +10')]),
      ('The Presidency', [L('The Presidency', 'Political power up'), L('A Presidential Council', 'Stability up'), L('The MVD Reformed', 'People content'), L('Elections in the Republics', 'People content'),
        L('The Andreyeva Letter', 'Answer the hardliners (sov_bakatin.1)', '1988.03.13'), L('Ignore the Letter', 'Party irritated', '1988.03.13'),
        L('A Law on Parties', 'People content'), L('A Federal Union', 'Stability up'), L('The Union Treaty', 'Stability up', '1990.06.12'), L('A Democratic Union', 'Stability up')])],
     fp=('Cooperation', [L('Cooperation', 'Trade up'), L('Summits', 'USA opinion up'), L('Leave Afghanistan', 'Stability up'), L('Bonn and Moscow', 'WGR opinion up'),
        L('German Unity Accepted', 'WGR opinion up, stability down'), L('Two Germanys Kept', 'DDR opinion up'), L('The CFE Talks', 'Stability up'), L('Arms Cuts', 'Stability up'),
        L('The Warsaw Pact Dissolved', 'Stability down'), L('Peace in Europe', 'Stability up')]),
     choices={1: ('I Cannot Forsake Principles', 'Sovetskaya Rossiya prints a letter from Nina Andreyeva, a Leningrad chemistry teacher, defending Stalin. The hardliners in the Party rally around it.',
                  [('Answer it in Pravda.', 'add_political_power = 50 add_stability = 0.02'),
                   ('The hardliners take power.', 'retire_country_leader = yes create_country_leader = { name = "Nina Andreyeva" picture = "Nina_Andreyeva_80s.dds" ideology = SOV_stalinism } SOV_ad_init = yes load_focus_tree = { tree = SOV_Andreyeva keep_completed = no }',
                    'check_variable = { SOV_bk_pan < 30 }')])},
     extra={'B4': ['country_event = { id = sov_bakatin.1 days = 1 }']})

spec(key='andreyeva', prefix='SOV_ad_', tree='SOV_Andreyeva', ns='sov_andreyeva', title='Andreyeva', plans=[12], start='1988.03.20', end='1991.12.25',
     intro=('The Hardliners Take Power', 'sov_bakatin.1 (Mar 1988): Bakatin\'s community stalled', 'sov_bakatin.1'),
     meter=('Restoration', 'SOV_ad_res', 20, 'how far Stalin\'s name and central planning are restored.', 'Restoration'),
     hero='Andreyeva\'s Union, 1988 to 1991: Stalin rehabilitated', fp_line='Confrontation', goals='rehabilitate Stalin, bring back central planning',
     branches=[
      ('Rehabilitate Stalin', [L('Rehabilitate Stalin', 'The plan\'s goal: Restoration +5'), L('Stalin\'s Name Restored', 'Restoration +5, people irritated'), L('The Short Course', 'Party content'),
        L('Memorial Banned', 'Stability up'), L('Stalin\'s Body Returned', 'Restoration +10, stability down'), L('A Quiet Rehabilitation', 'Stability up'), L('Hardliners in the Press', 'Party content'),
        L('The Centenary of Lenin\'s Party', 'Stability up'), L('The Republics Warned', 'Republic opinions down'), L('Stalin\'s Heirs', 'Stability up, Restoration +5')]),
      ('Central Planning', [L('Bring Back Central Planning', 'The plan\'s goal: planning speed up'), L('Close the Cooperatives', 'Restoration +5, people irritated'), L('Gosplan Restored', 'Planning speed up'),
        L('Fixed Prices', 'People content'), L('A Mobilisation Plan', 'Military production up, Restoration +10'), L('A Normal Plan', 'Stability up'), L('Rationing', 'Food up, people irritated'),
        L('The Thirteenth Plan Drafted', 'Planning speed up', '1990.06.01'), L('Heavy Industry First', 'Military production up'), L('The Plan Restored', 'Stability up')])],
     fp=('Confrontation', [L('Confrontation', 'War support up'), L('No INF', 'War support up'), L('Arms for Allies', 'Military production up'), L('Back the GDR', 'DDR opinion up'),
        L('Hold the Bloc', 'War support up'), L('Let the Bloc Go', 'Stability up'), L('Cuba Supported', 'CUB opinion up'), L('China Courted', 'PRC opinion up'), L('The Gulf: Veto', 'War support up'), L('The Camp', 'Stability up')]))

# ---------------- Brezhnev / Podgorny line ----------------
spec(key='gromyko', prefix='SOV_gm_', tree='SOV_Gromyko', ns='sov_gromyko', title='Gromyko', plans=[11, 12], start='1983.06.16', end='1989.07.02',
     intro=('Gromyko Elected', 'sov_podgorny.20 (1983): the foreign minister of twenty-six years', 'sov_podgorny.20'),
     meter=('Stability of cadres', 'SOV_gm_cad', 60, 'how settled the Party\'s cadres are; Gromyko\'s heir needs it above 50.', 'Cadres'),
     hero='Gromyko\'s Union, 1983 to 1989: the status quo kept', fp_line='Gromyko Diplomacy', goals='keep the status quo, prepare the next generation',
     branches=[
      ('Keep the Status Quo', [L('Keep the Status Quo', 'Stability up'), L('No Reorganisations', 'Cadres +5'), L('The Plan as It Is', 'Planning speed up'), L('The Food Programme Kept', 'Food up'),
        L('Small Corrections', 'Productivity up'), L('No Corrections', 'Cadres +5, productivity down'), L('Anti-Alcohol Measures', 'Manpower up'), L('The XXVII Congress', 'Stability up', '1986.02.25'),
        L('The Twelfth Plan', 'Planning speed up', '1986.01.01'), L('A Steady Union', 'Stability up')]),
      ('Prepare the Next Generation', [L('Prepare the Next Generation', 'The plan\'s goal: Cadres +5'), L('Grinevskiy at the Ministry', 'The diplomat heir rises'), L('Ryzhkov at the Council', 'Productivity up'),
        L('Young Obkom Secretaries', 'Party content'), L('Grinevskiy as Heir', 'Cadres +10'), L('A Collective Succession', 'Stability up'), L('The Diplomats\' School', 'Research up'),
        L('A Party Conference', 'Party content', '1988.06.28'), L('Elections with Choice', 'People content'), L('The Next Generation Ready', 'Stability up')])],
     fp=('Gromyko Diplomacy', [L('Gromyko Diplomacy', 'Mr Nyet abroad: stability up'), L('Back to Geneva', 'USA opinion up', '1985.03.12'), L('Talks with Beijing', 'PRC opinion up'),
        L('Europe Courted', 'WGR opinion up'), L('Leave Afghanistan', 'Stability up'), L('Stay in Afghanistan', 'War support up'), L('India and the Third World', 'RAJ opinion up'),
        L('Arms Control', 'USA opinion up'), L('The Middle East', 'SYR opinion up'), L('A Diplomat\'s Peace', 'Stability up')]),
     succession=('1989.07.01', 20),
     choices={20: ('Gromyko Dies', 'Andrei Gromyko has died, as he did in July 1989. His heir is a diplomat: Oleg Grinevskiy, the arms-control negotiator.',
                   [('Grinevskiy takes over.', 'retire_country_leader = yes create_country_leader = { name = "Oleg Grinevskiy" picture = "Oleg_Grinevskiy_80s.dds" ideology = SOV_marxism_lenninism } SOV_gv_init = yes load_focus_tree = { tree = SOV_Grinevskiy keep_completed = no }')])})

spec(key='grinevskiy', prefix='SOV_gv_', tree='SOV_Grinevskiy', ns='sov_grinevskiy', title='Grinevskiy', plans=[12], start='1989.07.02', end='1991.12.25',
     intro=('Grinevskiy Elected', 'sov_gromyko.20 (Jul 1989)', 'sov_gromyko.20'),
     meter=('Reform', 'SOV_gv_ref', 20, 'how far the economy and politics have been reformed.', 'Reform'),
     hero='Grinevskiy\'s Union, 1989 to 1991: reforms if needed', fp_line='Gromyko Diplomacy', goals='economic reforms if needed, political reforms',
     branches=[
      ('Economic Reforms if Needed', [L('Economic Reforms if Needed', 'Reform +5'), L('Leasing', 'Productivity up'), L('Cooperatives', 'Consumer goods up'), L('Price Reform Studied', 'Reform +5'),
        L('The 500 Days', 'Reform +15, stability down'), L('The Ryzhkov Plan', 'Stability up'), L('Western Credits', 'Trade up'), L('A Banking Law', 'Reform +5', '1990.12.01'),
        L('Private Farms', 'Food up'), L('An Economy Reformed', 'Stability up')]),
      ('Political Reforms', [L('Political Reforms', 'Reform +5, people content'), L('The Congress of People\'s Deputies', 'People content', '1989.07.10'), L('Article 6 Debated', 'Party irritated'),
        L('A Press Law', 'People content', '1990.06.12'), L('Article 6 Repealed', 'Reform +10, Party irritated'), L('Article 6 Kept', 'Party content'), L('A President', 'Political power up', '1990.03.15'),
        L('A Union Treaty', 'Stability up'), L('Republic Elections', 'People content'), L('A Reformed Union', 'Stability up')])],
     fp=('Gromyko Diplomacy', [L('Gromyko Diplomacy', 'Stability up'), L('Malta', 'USA opinion up', '1989.12.02'), L('The CFE Treaty', 'Stability up'), L('Two Plus Four', 'WGR opinion up'),
        L('Accept German Unity', 'Stability down, WGR opinion up'), L('Refuse German Unity', 'DDR opinion up'), L('START', 'USA opinion up'), L('The Gulf: with the UN', 'USA opinion up'),
        L('Japan and the Kurils', 'JAP opinion up'), L('A Diplomat\'s Peace', 'Stability up')]))

spec(key='gorbachev_r', prefix='SOV_gr_', tree='SOV_Gorbachev_Reform', ns='sov_gorb_r', title='Gorbachev', plans=[11, 12], start='1985.03.11', end='1991.12.25',
     intro=('Chernenko Dies: Gorbachev Elected', 'soviet_leader_change.7, first option (Mar 1985)', 'soviet_leader_change.7'),
     meter=('Perestroika', 'SOV_gr_per', 10, 'how far the Union has been restructured; too fast and the republics pull away.', 'Perestroika'),
     hero='Gorbachev\'s Union, 1985 to 1991: reform the Union', fp_line='Cooperation', goals='reform the Union',
     branches=[
      ('Perestroika', [L('Perestroika', 'Perestroika +5'), L('Acceleration', 'Productivity up', '1985.04.23'), L('The Law on State Enterprise', 'Perestroika +5', '1987.06.30'),
        L('The Cooperatives Law', 'Consumer goods up', '1988.05.26'), L('The 500 Days', 'Perestroika +15, stability down'), L('The Ryzhkov Programme', 'Stability up'), L('Leasing', 'Productivity up'),
        L('Joint Ventures', 'Trade up'), L('A Regulated Market', 'Perestroika +5'), L('An Economy Restructured', 'Stability up')]),
      ('Glasnost', [L('Glasnost', 'People content'), L('Chernobyl Admitted', 'People content'), L('Sakharov Freed', 'People content', '1986.12.19'), L('History Rewritten', 'Party irritated'),
        L('Full Glasnost', 'Perestroika +10, stability down'), L('Limited Glasnost', 'Stability up'), L('Television Live', 'People content'), L('The 19th Party Conference', 'Party content', '1988.06.28'),
        L('Contested Elections', 'People content', '1989.03.26'), L('A Free Society', 'Stability up')]),
      ('The New Union', [L('The New Union', 'Stability up'), L('Alma-Ata', 'kazakhstani_opinion down', '1986.12.16'), L('Karabakh', 'armenian_opinion up', '1988.02.20'),
        L('The Baltic Way', 'Republic opinions up', '1989.08.23'), L('A Union of Sovereign States', 'Perestroika +5, republic opinions up'), L('Force in Vilnius', 'Stability down'),
        L('The March Referendum', 'Stability up', '1991.03.17'), L('The Novo-Ogaryovo Process', 'Stability up'), L('The Union Treaty', 'Stability up', '1991.08.20'), L('The Union Saved', 'Stability up')])],
     fp=('New Thinking', [L('New Thinking', 'Trade up'), L('Geneva', 'USA opinion up', '1985.11.19'), L('Leave Afghanistan', 'Stability up'), L('China Normalised', 'PRC opinion up', '1989.05.15'),
        L('The Sinatra Doctrine', 'Stability down, USA opinion up'), L('The Brezhnev Doctrine Kept', 'War support up'), L('German Unity', 'WGR opinion up'), L('Malta', 'USA opinion up', '1989.12.02'),
        L('The CFE Treaty', 'Stability up'), L('The End of the Cold War', 'Stability up')]))

spec(key='shcherbitsky', prefix='SOV_sc_', tree='SOV_Shcherbitsky', ns='sov_shcherbitsky', title='Shcherbitsky', plans=[11, 12], start='1982.11.10', end='1991.12.25',
     intro=('Brezhnev Dies: Shcherbitsky Elected', 'soviet_leader_change.4, new option (Nov 1982)', 'soviet_leader_change.4'),
     meter=('Order in the republics', 'SOV_sc_ord', 40, 'how firmly Moscow holds the republics against nationalism.', 'Order'),
     hero='Shcherbitsky\'s Union, 1982 to 1991: the Brezhnev doctrine at home', fp_line='Brezhnev Doctrine', goals='fight nationalisms',
     branches=[
      ('Fight Nationalisms', [L('Fight Nationalisms', 'The plan\'s goal: Order +5'), L('Russian in Every School', 'Order +5, republic opinions down'), L('Purge the Republic Cadres', 'Order +10, stability down'),
        L('The Helsinki Groups Closed', 'Order +5'), L('Martial Law in Karabakh', 'Order +10, armenian_opinion down', '1988.02.25'), L('Talks in Karabakh', 'armenian_opinion up', '1988.02.25'),
        L('The Baltic Fronts Banned', 'Order +5, stability down'), L('Alma-Ata Answered', 'Order +5'), L('Tbilisi', 'Order +5, georgian_opinion down', '1989.04.09'), L('One Soviet People', 'Stability up')]),
      ('Developed Socialism', [L('Developed Socialism', 'Stability up'), L('The Food Programme', 'Food up'), L('The Brigade Method', 'Productivity up'), L('The Twelfth Plan', 'Planning speed up', '1986.01.01'),
        L('Machine Building First', 'Productivity up'), L('Consumer Goods First', 'Consumer goods up'), L('Chernobyl Contained', 'Stability up', '1986.04.27'), L('The XXVII Congress', 'Stability up', '1986.02.25'),
        L('Self-Financing', 'Productivity up'), L('Socialism Developed', 'Stability up')]),
      ('The Dnipropetrovsk Clan', [L('The Dnipropetrovsk Clan', 'Party content'), L('Tikhonov Kept', 'Stability up'), L('Chernenko Kept', 'Party content'), L('The KGB Loyal', 'KGB efficiency up'),
        L('Clan Rule', 'Political power up, people irritated'), L('Younger Men', 'Productivity up'), L('Ukrainians in Moscow', 'ukrainian_opinion up'), L('The 70th Anniversary', 'Stability up', '1987.11.07'),
        L('A Party Conference', 'Party content', '1988.06.28'), L('The Clan\'s Union', 'Stability up')])],
     fp=('The Brezhnev Doctrine', [L('The Brezhnev Doctrine', 'War support up'), L('Stay in Afghanistan', 'War support up'), L('Poland Held', 'POL opinion up'), L('The SS-20', 'Military production up'),
        L('Hold the Bloc', 'War support up'), L('Reform the Bloc', 'Stability up'), L('Geneva', 'USA opinion up'), L('Cuba', 'CUB opinion up'), L('Nicaragua', 'NIC opinion up'), L('The Doctrine Kept', 'Stability up')]))

spec(key='romanov', prefix='SOV_rm_', tree='SOV_Romanov', ns='sov_romanov', title='Romanov', plans=[11, 12], start='1985.03.11', end='1991.12.25',
     intro=('Romanov Elected', 'soviet_leader_change.7, second option (1985); or sov_masherov.20 (1981)', 'soviet_leader_change.7'),
     meter=('Union cohesion', 'SOV_rm_coh', 50, 'how firmly the Union holds together.', 'Cohesion'),
     hero='Romanov\'s Union, 1985 to 1991: save the Union, turn to China', fp_line='Détente', goals='save the Union, seek a closer relationship with China',
     branches=[
      ('Save the Union', [L('Save the Union', 'The plan\'s goal: Cohesion +5'), L('Leningrad Methods', 'Productivity up'), L('Discipline', 'Productivity up, people irritated'), L('Against Corruption', 'Stability up'),
        L('A Strong Centre', 'Cohesion +10, republic opinions down'), L('A Federal Compromise', 'Cohesion +5, republic opinions up'), L('Military Industry for Consumers', 'Consumer goods up'),
        L('The XXVII Congress', 'Stability up', '1986.02.25'), L('The Union Treaty', 'Cohesion +5', '1990.06.12'), L('The Union Saved', 'Stability up')]),
      ('The Leningrad Economy', [L('The Leningrad Economy', 'Productivity up'), L('Intensification', 'Productivity up'), L('Science-Production Associations', 'Research up'), L('Defence Conversion', 'Consumer goods up'),
        L('Chinese-Style Reform', 'Productivity up, Cohesion -5'), L('Planned Reform', 'Stability up'), L('Special Zones', 'Trade up'), L('The Twelfth Plan', 'Planning speed up', '1986.01.01'),
        L('Leasing', 'Productivity up'), L('A Modern Plan', 'Stability up')])],
     fp=('Détente and China', [L('Détente', 'Stability up'), L('Talks with Beijing', 'PRC opinion up'), L('Geneva', 'USA opinion up'), L('Leave Afghanistan', 'Stability up'),
        L('An Alliance with China', 'PRC opinion up, USA opinion down'), L('Normal Relations', 'PRC opinion up'), L('Trade with China', 'Trade up'), L('The INF Treaty', 'USA opinion up'),
        L('Deng in Moscow', 'PRC opinion up', '1989.05.15'), L('Two Socialist Giants', 'Stability up')]))

# ---------------- Zhukov line ----------------
spec(key='ivashutin', prefix='SOV_iv_', tree='SOV_Ivashutin', ns='sov_ivashutin', title='Ivashutin', plans=[11, 12], start='1984.12.20', end='1991.12.25',
     intro=('Ustinov Dies: Ivashutin Elected', 'SOV_ZKH.4 (Dec 1984): the GRU chief', 'SOV_ZKH.4'),
     meter=('Modernisation', 'SOV_iv_mod', 20, 'how far the armed forces have been modernised.', 'Modernisation'),
     hero='Ivashutin\'s Union, 1984 to 1991: a modern army', fp_line='Confrontation', goals='modernise the Soviet army, win any war the Union is in',
     branches=[
      ('Modernise the Army', [L('Modernise the Army', 'The plan\'s goal: Modernisation +5'), L('The T-80U', 'Modernisation +5, army experience'), L('Precision Weapons', 'Research up, Modernisation +5'),
        L('Spetsnaz Expanded', 'Army content'), L('A Professional Army', 'Modernisation +15, manpower down'), L('Conscription Kept', 'Manpower up'), L('Airmobile Brigades', 'Modernisation +5'),
        L('The Su-27 and MiG-29', 'Air experience'), L('Satellite Reconnaissance', 'Research up'), L('A Modern Army', 'Army experience, Modernisation +5')]),
      ('The GRU State', [L('The GRU State', 'KGB efficiency up'), L('Military Intelligence First', 'KGB efficiency up'), L('Technology Theft', 'Research up'), L('The KGB Subordinated', 'Political power up'),
        L('Generals in the Politburo', 'Army content, Party irritated'), L('A Civilian Facade', 'Stability up'), L('The Defence Council Rules', 'Military production up'),
        L('The XXVII Congress', 'Stability up', '1986.02.25'), L('The Twelfth Plan for Defence', 'Military production up', '1986.01.01'), L('The Garrison State', 'Stability up')])],
     fp=('Win Any War', [L('Win Any War', 'War support up'), L('Victory in Afghanistan', 'Army experience'), L('Arms for Allies', 'Military production up'), L('Bases Abroad', 'Navy experience'),
        L('Escalate in Afghanistan', 'Army experience, stability down'), L('Withdraw from Afghanistan', 'Stability up'), L('The Ocean Navy', 'Navy experience'), L('Missile Superiority', 'War support up'),
        L('No INF', 'War support up'), L('Ready for Any War', 'War support up')]))

spec(key='chebrikov', prefix='SOV_cb_', tree='SOV_Chebrikov', ns='sov_chebrikov', title='Chebrikov', plans=[11, 12], start='1984.02.09', end='1991.12.25',
     intro=('Andropov Dies: Chebrikov Elected', 'SOV_ZKH.5 (Feb 1984): the KGB chairman', 'SOV_ZKH.5'),
     meter=('The new generation', 'SOV_cb_gen', 20, 'how many young cadres Chebrikov has prepared for power.', 'Generation'),
     hero='Chebrikov\'s Union, 1984 to 1991: the next generation', fp_line='Confrontation', goals='win any war the Union is in, prepare the next generation of leaders',
     branches=[
      ('Prepare the Next Generation', [L('Prepare the Next Generation', 'The plan\'s goal: Generation +5'), L('The Academy of Social Sciences', 'Generation +5'), L('Young KGB Officers', 'KGB efficiency up'),
        L('Regional Leaders Promoted', 'Generation +5'), L('A Generation Purge', 'Generation +15, stability down'), L('A Gradual Change', 'Generation +5, stability up'), L('The Komsomol Reformed', 'People content'),
        L('The XXVII Congress', 'Stability up', '1986.02.25'), L('A Party Conference', 'Party content', '1988.06.28'), L('The Generation Ready', 'Stability up')]),
      ('The Chekist State', [L('The Chekist State', 'KGB efficiency up'), L('Against Corruption', 'Stability up'), L('Labour Discipline', 'Productivity up'), L('Economic Crimes Department', 'Stability up'),
        L('Dissent Crushed', 'KGB efficiency up, people irritated'), L('Dissent Managed', 'Stability up'), L('Computers for the KGB', 'Research up'), L('The Twelfth Plan', 'Planning speed up', '1986.01.01'),
        L('Order in the Republics', 'Stability up'), L('The Chekists\' Union', 'Stability up')])],
     fp=('Confrontation', [L('Confrontation', 'War support up'), L('Operation RYaN', 'KGB efficiency up'), L('Arms for Allies', 'Military production up'), L('Active Measures', 'KGB efficiency up'),
        L('Hold Afghanistan', 'War support up'), L('Leave Afghanistan', 'Stability up'), L('Nicaragua', 'NIC opinion up'), L('Missile Parity', 'War support up'), L('No INF', 'War support up'),
        L('Win Any War', 'War support up')]))

spec(key='mazurov', prefix='SOV_mz_', tree='SOV_Mazurov', ns='sov_mazurov', title='Mazurov', plans=[11, 12], start='1981.02.23', end='1991.12.25',
     intro=('Mazurov Elected', 'sov_masherov.20 (1981): Masherov\'s reform carried on', 'sov_masherov.20'),
     meter=('Opening', 'SOV_mz_open', 20, 'how far the Union has opened to the West and to China.', 'Opening'),
     hero='Mazurov\'s Union, 1981 to 1991: opening to the West and to China', fp_line='Détente', goals='re-establish relations with the West, open to the Chinese market',
     branches=[
      ('Re-establish Relations with the West', [L('Relations with the West', 'Opening +5'), L('Trade Credits', 'Trade up'), L('Cultural Exchanges', 'People content'), L('The Helsinki Process', 'Stability up'),
        L('A Joint Ventures Law', 'Opening +10, trade up'), L('Licences Only', 'Research up'), L('Western Managers Invited', 'Productivity up'), L('The XXVII Congress', 'Stability up', '1986.02.25'),
        L('A European Policy', 'Opening +5'), L('Partners in Europe', 'Stability up')]),
      ('Open to the Chinese Market', [L('The Chinese Market', 'Opening +5'), L('Border Trade', 'Trade up'), L('Beijing Talks', 'PRC opinion up'), L('Siberian Timber for China', 'Trade up'),
        L('A Free-Trade Zone on the Amur', 'Opening +10, trade up'), L('State Trade Only', 'Stability up'), L('Learning from Deng', 'Productivity up'), L('Railways to China', 'Trade up'),
        L('Deng in Moscow', 'PRC opinion up', '1989.05.15'), L('Partners in Asia', 'Stability up')]),
      ('The Belarusian Way', [L('The Belarusian Way', 'Productivity up'), L('Minsk Electronics', 'Research up'), L('Agro-Towns', 'Food up'), L('Chernobyl Relief', 'Stability up', '1986.04.27'),
        L('Market Experiments', 'Productivity up'), L('Plan Experiments', 'Planning speed up'), L('The Twelfth Plan', 'Planning speed up'), L('Housing', 'People content'),
        L('Cooperatives', 'Consumer goods up'), L('A Working Model', 'Stability up')])],
     fp=('Détente', [L('Détente', 'Stability up'), L('Geneva', 'USA opinion up'), L('Leave Afghanistan', 'Stability up'), L('Japan', 'JAP opinion up'), L('The INF Treaty', 'USA opinion up'),
        L('No Treaty', 'War support up'), L('Bonn', 'WGR opinion up'), L('The CFE Talks', 'Stability up'), L('Arms Cuts', 'Stability up'), L('Peace', 'Stability up')]))

# ---------------- Khrushchev line, via Bulganin and Molotov ----------------
spec(key='kaganovich85', prefix='SOV_k5_', tree='SOV_Kaganovich_Late', ns='sov_kag85', title='Kaganovich (1985)', plans=[11, 12], start='1985.03.01', end='1991.12.25',
     intro=('Molotov Retires: Kaganovich Elected', 'sov_molotov2.20 (1985)', 'sov_molotov2.20'),
     meter=('The Soviet image', 'SOV_k5_img', 20, 'how the Union is seen abroad; pseudo-reforms raise it without changing much.', 'Image'),
     hero='Kaganovich\'s last Union, 1985 to 1991: a better image, pseudo-reforms', fp_line='Détente', goals='improve the Soviet image, conduct economic pseudo-reforms',
     branches=[
      ('Improve the Soviet Image', [L('Improve the Soviet Image', 'Image +5'), L('Western Journalists Invited', 'Image +5'), L('Tourism Opened', 'Trade up'), L('Sakharov Freed', 'Image +10, Party irritated'),
        L('A Showcase Moscow', 'Image +10'), L('Real Openness', 'People content, Image +5'), L('The Goodwill Games', 'Image +5', '1986.07.05'), L('Seventy Years of October', 'Stability up', '1987.11.07'),
        L('Television Bridges', 'Image +5'), L('A Friendly Union', 'Stability up')]),
      ('Economic Pseudo-Reforms', [L('Economic Pseudo-Reforms', 'Productivity up'), L('Renamed Ministries', 'Planning speed up'), L('Experiments in Three Republics', 'Productivity up'),
        L('Brigade Contracts', 'Productivity up'), L('Reform on Paper', 'Stability up, Image +5'), L('A Real Reform', 'Productivity up, Party irritated'), L('Joint Ventures', 'Trade up'),
        L('The Twelfth Plan', 'Planning speed up', '1986.01.01'), L('Cooperatives Licensed', 'Consumer goods up'), L('Reform Reports', 'Stability up')])],
     fp=('Détente', [L('Détente', 'Stability up'), L('Geneva', 'USA opinion up', '1985.11.19'), L('Leave Afghanistan', 'Stability up'), L('Talks with Beijing', 'PRC opinion up'),
        L('The INF Treaty', 'USA opinion up'), L('No Treaty', 'War support up'), L('Europe', 'WGR opinion up'), L('Arms Cuts', 'Stability up'), L('Trade', 'Trade up'), L('Peaceful Coexistence', 'Stability up')]))

spec(key='shepilov', prefix='SOV_sh_', tree='SOV_Shepilov', ns='sov_shepilov', title='Shepilov', plans=[11, 12], start='1985.03.01', end='1991.12.25',
     intro=('Molotov Retires: Shepilov Elected', 'sov_molotov2.20 (1985): the line hardened', 'sov_molotov2.20'),
     meter=('World revolution', 'SOV_sh_rev', 20, 'how far communism has spread under Moscow\'s banner.', 'Revolution'),
     hero='Shepilov\'s Union, 1985 to 1991: spread communism', fp_line='Confrontation', goals='spread communism; if the situation needs it, fix the Union',
     branches=[
      ('Spread Communism', [L('Spread Communism', 'The plan\'s goal: Revolution +5'), L('The International Department', 'Revolution +5'), L('Arms for Liberation Movements', 'Revolution +5'),
        L('Party Schools for Africa', 'Revolution +5'), L('Revolution Exported', 'Revolution +10, war support up'), L('Revolution Supported', 'Revolution +5, stability up'), L('Cuba as a Base', 'CUB opinion up'),
        L('The Komintern Congress', 'Revolution +5', '1987.11.07'), L('Southern Africa', 'ANG opinion up'), L('The World Camp', 'Stability up')]),
      ('Fix the Union if Needed', [L('Fix the Union if Needed', 'Stability up'), L('Discipline', 'Productivity up'), L('The Republics Watched', 'Stability up'), L('The Economy Audited', 'Planning speed up'),
        L('A Firm Hand', 'Stability up, republic opinions down'), L('A Light Hand', 'Republic opinions up'), L('The Twelfth Plan', 'Planning speed up', '1986.01.01'), L('Against Corruption', 'Stability up'),
        L('The Union Treaty', 'Stability up'), L('The Union Fixed', 'Stability up')])],
     fp=('Confrontation', [L('Confrontation', 'War support up'), L('Hold Afghanistan', 'War support up'), L('Nicaragua', 'NIC opinion up'), L('Ethiopia', 'ETH opinion up'),
        L('Missiles in Europe', 'War support up'), L('Talks for Time', 'Stability up'), L('Vietnam', 'VIN opinion up'), L('The Ocean Navy', 'Navy experience'), L('No INF', 'War support up'), L('The Camp', 'Stability up')]))

if __name__ == '__main__':
    for s in SPECS:
        if s.get('skip'): continue
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), s['key']); os.makedirs(d, exist_ok=True)
        s['branches'] = list(s['branches'])
        S = dict(s); S['fp'] = s['fp']
        S.setdefault('end_label', '1991'); S['sub'] = f'{s["title"]} · {s["start"][:4]} to {s["end"][:4]} · draft 1'
        S['hero_h'] = s['hero']; S['hero_p'] = f'The leaders plan gives {s["title"].split(",")[0]} {s["fp_line"]} abroad and these goals: {s["goals"]}. {s["meter"][0]} is the meter. Every late tree also has the shared branch The World in the Eighties.'
        slip = 900 if s['key'] in ('bakatin', 'andreyeva', 'grinevskiy') else 240  # floors, not deadlines: short reigns carry more content than time
        body = '# Generated by late_specs.py: edit the spec there, not here.\nfrom late import tree\nSPEC = ' + pprint.pformat(S, width=160, sort_dicts=False) + f'\nN, START, END, ORDER, META, TABLES = tree(SPEC)\nSLIP = {slip}\n'
        open(os.path.join(d, 'data.py'), 'w', encoding='utf-8').write(body)
        print('wrote', s['key'])
