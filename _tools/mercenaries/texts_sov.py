"""The Soviet versions of the papers, in the form texts.adopt() reads.

OFFICES   scripted texts that change on given days: name -> (rows of (last day, text), source)
TITLES, TEXTS, OPTIONS, SOURCES   by the number of the paper; a text is one version for all
          three periods, or versions named sov_a, sov_b, sov_c and sov
NOTES     what could not be confirmed
Staff with the source 'https://invented.invalid' are invented; texts.adopt() lists them in INVENTED.
The rules of writing are in README.md, "Writing". Check a change with test_mercenaries.py.
"""
FAMILY = "sov"

BUK = "https://bukovsky-archive.com/wp-content/uploads/"
INV = "https://invented.invalid invented staff"

W_DEFENCE = ("Ministry of Defence of the USSR, Wikipedia in Russian (W). "
             "https://ru.wikipedia.org/wiki/\u041c\u0438\u043d\u0438\u0441\u0442\u0435\u0440\u0441\u0442\u0432\u043e_\u043e\u0431\u043e\u0440\u043e\u043d\u044b_\u0421\u0421\u0421\u0420 "
             "Supports: the Ministry of the Armed Forces divided into the War Ministry and the Navy Ministry in February 1950, "
             "the Ministry of Defence from 15 March 1953")
W_TRADE = ("Ministry of Foreign Trade (Soviet Union), Wikipedia (W). "
           "https://en.wikipedia.org/wiki/Ministry_of_Foreign_Trade_(Soviet_Union) Supports: the merger with the Ministry of "
           "Internal Trade on 15 March 1953 and Konstantin Katushev as Minister of Foreign Economic Relations from 16 January 1988")
OPK = ("'Military-technical cooperation with foreign states, 1953-1968', chapter 5 of 'VTS Rossii' (2013), journal OPK RF. "
       "http://www.opkrf.ru/nomer-304.php Supports: the Main Engineering Directorate (GIU) and its place in the new State "
       "Committee for Foreign Economic Relations (GKES) from 1 July 1957; the 10th Directorate of the General Staff working beside it")
ROE = ("Rosoboronexport, history of the company. http://roe.ru/ Supports: the Main Engineering Directorate created on 8 May 1953")
W_TENTH = ("Main Directorate for International Military Cooperation, Wikipedia in Russian (W). "
           "https://ru.wikipedia.org/wiki/\u0413\u043b\u0430\u0432\u043d\u043e\u0435_\u0443\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u0438\u0435_"
           "\u043c\u0435\u0436\u0434\u0443\u043d\u0430\u0440\u043e\u0434\u043d\u043e\u0433\u043e_\u0432\u043e\u0435\u043d\u043d\u043e\u0433\u043e_\u0441\u043e\u0442\u0440\u0443\u0434\u043d\u0438\u0447\u0435\u0441\u0442\u0432\u0430 "
           "Supports: the 10th Directorate of the General Staff from 15 March 1951, the 10th Main Directorate from 1960")
W_KGB = ("Committee for State Security of the USSR, Wikipedia in Russian (W). "
         "https://ru.wikipedia.org/wiki/\u041a\u043e\u043c\u0438\u0442\u0435\u0442_\u0433\u043e\u0441\u0443\u0434\u0430\u0440\u0441\u0442\u0432\u0435\u043d\u043d\u043e\u0439_\u0431\u0435\u0437\u043e\u043f\u0430\u0441\u043d\u043e\u0441\u0442\u0438_\u0421\u0421\u0421\u0420 "
         "Supports: the KGB from 13 March 1954, taken out of the Ministry of Internal Affairs")
W_MGB = ("Ministry of State Security of the USSR, Wikipedia in Russian (W). "
         "https://ru.wikipedia.org/wiki/\u041c\u0438\u043d\u0438\u0441\u0442\u0435\u0440\u0441\u0442\u0432\u043e_\u0433\u043e\u0441\u0443\u0434\u0430\u0440\u0441\u0442\u0432\u0435\u043d\u043d\u043e\u0439_\u0431\u0435\u0437\u043e\u043f\u0430\u0441\u043d\u043e\u0441\u0442\u0438_\u0421\u0421\u0421\u0420 "
         "Supports: the ministry to March 1953 and its merger into the Ministry of Internal Affairs")
W_PARTY = ("19th Congress of the CPSU, Wikipedia in Russian (W). "
           "https://ru.wikipedia.org/wiki/XIX_\u0441\u044a\u0435\u0437\u0434_\u041a\u041f\u0421\u0421 Supports: the party renamed from "
           "VKP(b) to CPSU by the congress of 5 to 14 October 1952")

OFFICES = {
    "sov_cc": ([("1952.10.14", "CC VKP(b)"), (None, "CC CPSU")], W_PARTY),
    "sov_minister": ([("1950.2.24", "Minister of the Armed Forces"), ("1953.3.14", "War Minister"),
                      (None, "Minister of Defence")], W_DEFENCE),
    "sov_mod": ([("1950.2.24", "Ministry of the Armed Forces"), ("1953.3.14", "War Ministry"),
                 (None, "Ministry of Defence")], W_DEFENCE),
    # The body that answers for paid military work abroad, as its chief would be addressed.
    "sov_econ_post": ([("1953.3.14", "Minister of Foreign Trade"), ("1953.5.7", "Minister of Internal and Foreign Trade"),
                       ("1957.6.30", "Head of the Main Engineering Directorate"),
                       ("1988.1.15", "Chairman of GKES"), (None, "Minister of Foreign Economic Relations")],
                      W_TRADE + " | " + ROE + " | " + OPK),
    "sov_tenth": ([("1951.3.14", "the General Staff"), ("1959.12.31", "the 10th Directorate of the General Staff"),
                   (None, "the 10th Main Directorate of the General Staff")], W_TENTH),
    "sov_kgb": ([("1953.3.14", "MGB"), ("1954.3.12", "Ministry of Internal Affairs"), (None, "KGB")], W_KGB + " | " + W_MGB),
    "sov_kgb_post": ([("1953.3.14", "Minister of State Security"), ("1954.3.12", "Minister of Internal Affairs"),
                      (None, "Chairman of the KGB")], W_KGB + " | " + W_MGB),
    # Invented staff, a new name in each period.
    "sov_name_mod": ([("1959.12.31", "A. ZHURBIN"), ("1979.12.31", "N. KALYAGIN"), (None, "S. RYABTSEV")], INV),
    "sov_name_econ": ([("1959.12.31", "P. TERNOVOI"), ("1979.12.31", "G. LAZUTIN"), (None, "V. VETOSHKIN")], INV),
    "sov_name_kgb": ([("1959.12.31", "T. LUKASHIN"), ("1979.12.31", "L. PROTASOV"), (None, "B. MALYUTIN")], INV),
    "sov_name_amb": ([("1959.12.31", "SAZHIN"), ("1979.12.31", "GREMIN"), (None, "TOLCHIN")], INV),
    "sov_name_ops": ([("1959.12.31", "M. GOLUBKIN"), ("1979.12.31", "I. STEPNOV"), (None, "E. KARPUSHIN")], INV),
    "sov_name_shop": ([("1959.12.31", "F. ZUBAREV"), ("1979.12.31", "K. CHERNYKH"), (None, "O. NECHAEV")], INV),
}

TITLES = {
    1: "On the Completion of a Contract",
    2: "On the Payment of Wages",
    3: "On the Appeal of the Staff",
    4: "On the Loss of the Headquarters",
    5: "On the Absence of Staff",
    6: "On the Revised Establishment",
    7: "On the Term of the Contract Formation",
    8: "On a Passenger Not on the Lists",
    9: "On the Results of a Field Trial",
    10: "Ciphered Telegram",
    20: "On the Choice of a Contractor",
    21: "On the Strength of the Formation",
    22: "On a Company for Military Services Abroad",
    23: "On the Plan for a Tender",
    24: "On an Invitation to Tender",
    25: "On the Return of a Tender",
    26: "On an Inquiry by a Foreign Correspondent",
    30: "On the Engagement of Staff",
    31: "On the Promotion of Staff",
    32: "On a New Site for the Headquarters",
    33: "On the Legal Form of the Organisation",
    34: "On the Appointment of a Director",
    35: "On the Trades of the Squads",
}

TEXTS = {}

TEXTS[1] = """
Secret. Copy No. 1
To the [CM_sov_minister]
On the completion of the contract: [CM_logjob], [?cm_log_country^cm_log.GetNameDef]

I report. The contract closed today. Contractor: [CM_log_author]. In charge: [CM_log_officer], with [CM_log_team].
[CM_log_exec]
Result: [CM_log_done]. Losses in personnel: [CM_log_cas]. Equipment: [CM_log_kit].[CM_log_bn]
Received under the contract: $[?cm_log_paid^cm_log|0]M.[CM_log_outlay_gen]
Assessment. [CM_log_view]
Proposal. [CM_log_rec]
The expense vouchers go to the Ministry of Finance within ten days.

[CM_log_signer]
[DATE]
"""

TEXTS[2] = """
Top Secret. Copy No. 1
[CM_sov_cc]
On the payment of wages in the organisation [CM_company]

The organisation has not paid its specialists for the month just ended. The debt is $[?cm_payroll|1]M in hard currency. The bank returned the payment order at 16.30 yesterday because the account was empty.
[CM_director] came to us this morning. He asks for $10M within the week, to be repaid from future contracts.
At noon a collective letter was handed in at [?cm_base.GetName]. It bears 38 signatures, the first that of [CM_doc_person]. The signatories will finish the work in hand and accept no new work until they are paid. Seven have asked for their documents. According to the [CM_sov_kgb], [CM_rival] has approached two of the seven.
The Ministry of Finance objects to an advance. It expects a second request within the quarter. We do not share this view. To select and clear such a staff again would take a year and cost more than $10M.
We would consider it advisable to instruct the Ministry of Finance to release $10M. We request your instructions by Thursday.

For the [CM_sov_econ_post]
[CM_sov_name_econ]
[DATE]
"""

TEXTS[3] = """
Top Secret. Copy No. 1
[CM_sov_cc]
On the appeal of the staff of the organisation [CM_company]

On Monday [CM_doc_person] and two other heads of groups handed [CM_director] a collective appeal. It bears 34 signatures.
The appeal lists nine claims which the organisation has not settled. Four are grants due to the families of the dead, the oldest fourteen months old. Five are pensions for wounds. The signatories also ask that the field allowance cut last year be restored. They expect an answer within eight weeks and do not say what will follow if there is none.
The [CM_sov_kgb] reports that three of the signatories registered a company of their own abroad last week.
[CM_director] asks the State to guarantee all nine claims at once. He expects otherwise to lose his best groups. The Ministry of Finance refuses to guarantee claims it has not examined and proposes a commission, to report in three months. In our opinion the staff will take a commission for a refusal.
We would consider it possible to accept the nine claims at the expense of the State. The draft resolution is attached.
We request consideration.

For the [CM_sov_econ_post]
[CM_sov_name_econ]
[DATE]
"""

TEXTS[4] = """
Top Secret. Copy No. 1
To the [CM_sov_minister]
On the loss of the headquarters of [CM_company] at [?cm_base.GetName]

I report. The headquarters was abandoned at 5.40 today. The road to the east was cut during the night, and the duty officer ordered the move at first light.
Brought out: the ciphers, the personnel files, the pay records and eleven light vehicles. All staff on the strength are accounted for.
Left behind: the workshops, the fuel store and the heavy spares. The machine tools had not yet been bolted down and could not be lifted in the time.
Work on new equipment has stopped. No group can be sent abroad until the organisation again has an office and a communications room.
I request permission to open in the capital at once, on credit.
[CM_hq_stores]
The commander of the military district objects to a move. He reports that the sector will be retaken within the season and proposes that the organisation wait where it is. His telegram of 9.15 today is attached.
I request your decision.

Director
[CM_director]
[DATE]
"""

TEXTS[5] = """
Top Secret. Copy No. 1
To the [CM_sov_minister]
On the absence of staff of the organisation [CM_company]

I report. At the morning roll-call today several senior specialists did not answer. Their rooms had been cleared during the night. Their contracts lay on the duty officer's table.
The lock of the small-arms store had been forced. The storekeeper is checking the racks against the ledger.
By noon a broker abroad was offering their services to two of our clients, as a new company under their own direction. Each of them had a claim outstanding against the organisation.
At 14.00 I assembled the remaining staff and gave my word that the arrears will be paid from the next receipts. They heard me out. No one else has given notice.
The news has spread. By evening eleven applicants stood at the gate, most of them discharged by other organisations this year. I request permission to open the recruiting office to them.
The [CM_sov_kgb] objects to any engagement before clearance. It asks that each applicant be examined before he is shown anything, and has sent two officers for this purpose.

Director
[CM_director]
[DATE]
"""

TEXTS[6] = """
Secret. Copy No. 1
To the [CM_sov_minister]
On the revised establishment of the organisation [CM_company]

Last quarter the organisation applied for a larger establishment. The application has been examined. We consider it advisable to grant it.
The auditors found [?cm_wins|0] contracts completed, the accounts in order and the instructors qualified as stated.
The new table provides for [?cm_squad_cap|0] squads and a staff of [?cm_staff_cap|0]. It places the organisation in class [?cm_level|0].
The Ministry of Finance gave its consent on Tuesday, on condition that the guarantee of the State is not raised together with the establishment.
The General Staff objected until last week. It considered that the organisation would draw trained sergeants out of the army, and named two regiments from which such requests had already come. The objection was withdrawn after [CM_director] undertook in writing to engage no one still in service.
The draft order is attached. We request your signature.

For the [CM_sov_econ_post]
[CM_sov_name_econ]
[DATE]
"""

TEXTS[7] = """
Top Secret. Copy No. 1
[CM_sov_cc]
On the term of the contract formation

In thirty days the contract with [CM_contractor] for the [CM_package] formation expires. Its commander asks for written instructions this week, because his own agreements with his officers expire on the same day.
A further term of [?cm_term|0] days costs $[?cm_quote|0]M, a quarter of it payable on signature.
The front command requests that the formation be kept. It holds a sector of the line with it and has no unit to put there before the next draft is trained.
The Ministry of Finance is against. The money was allotted for one term, and in its opinion a second will be taken at home and abroad for a standing arrangement.
The commander adds that three of his company commanders hold other offers and will not wait beyond this week.
If no instruction is given, the formation marches out on the last day and the sector passes to our own units.
The [CM_sov_mod] requests permission to renew the contract. The draft resolution is attached.

For the [CM_sov_minister] of the USSR
[CM_sov_name_mod]
[DATE]
"""

TEXTS[8] = """
Secret. Copy No. 1
[CM_company], Operations Section
To the Director
INFORMATION NOTE on a passenger not on the lists

The last aircraft landed with one passenger more than the client's lists allow. He boarded during the loading at the strip and was found when the lists were called on arrival.
He states that he is a diesel fitter, with nineteen years in a railway workshop and four in an army transport company. During the last two nights he kept the generator at the strip running. The loadmaster confirms this.
He has no passport. He carries a workshop pass and a letter from a mission school.
He asks for work and does not ask for passage. Our workshop is short of a fitter.
The security officer objects to his engagement. Nothing in the statement can be checked here, and the client's police may be looking for this person. He proposes to pay the fare and send him on.
We would consider it advisable to hold a security interview first and to decide after it. Until then he is lodged at the airfield under the duty officer.
I request your instructions.

Head of the Operations Section
[CM_sov_name_ops]
[DATE]
"""

TEXTS[9] = """
Secret. Copy No. 1
[CM_company], Workshops
To the Director
On the results of the field trial: [CM_project]

I report. The trial set went out with the last contract and returned with the group. It was in use every working day.
The set did the work required of it. The head of the group recorded 41 faults in his notebook. Six of them stopped work for a day or more and are marked in red.
He proposes to adopt the set when the six have been put right. He writes that he would not take the old model out again.
The workshop foreman does not agree. Two of the six faults lie in the design itself, and in his opinion a changed design requires a second trial.
The chief accountant draws attention to the following. A second trial means a second contract carried out at a client's risk. The first client was never informed.
The design commission met on Thursday. It sees three courses: to keep the model for our own groups; to hand the documentation to the State's plants, without payment; or to sell the rights abroad for $50M. Handed over or sold, the model is no longer ours to use.
I request your instructions.

Head of the Workshops
[CM_sov_name_shop]
[DATE]
"""

TEXTS[10] = """
CIPHERED TELEGRAM. URGENT
Top Secret. Copying prohibited. Copy No. 1
From: the Embassy of the USSR in [?cm_leak_client.GetNameDef]
To: the Ministry of Foreign Affairs of the USSR
[DATE]. Sent 19.20. Received 22.05.

Today a Reuters correspondent called at the Embassy. He has a list of the staff of [CM_company] working in this country and a copy of one payment order of our [CM_sov_mod].
He asked who employs these people and who pays them. I answered that I had no instructions. He will send his report tomorrow evening in any case.
In the afternoon I was invited to the Foreign Ministry here. I was asked to say nothing. Their own statement will name a commercial organisation and no government.
The military attache proposes to admit the contract and to call it commercial. He considers that the payment order cannot be explained in any other way.
I do not agree with him. An admission will bring questions about our other contracts, and the correspondent has already asked about two of them. I consider it advisable to keep silent.
I ask your instructions by noon tomorrow.

Ambassador of the USSR
[CM_sov_name_amb]
"""

TEXTS[20] = """
Top Secret. Copy No. 1
[CM_sov_cc]
On the choice of a contractor: [CM_job]

We request a decision on who is to receive this order.
Terms: [CM_job] ([CM_privacy]), [?cm_term|0] days, $[?cm_quote|0]M in hard currency, a quarter payable on signature. Risk to the contractor's staff: [?cm_threat|0] in 100.[CM_order_grade]
Contractors able to begin at once:[CM_src1][CM_src2][CM_src3]
The Ministry of Finance insists on an open tender of thirty days. We object. [CM_urgency]
The whole sum will be set aside on the day of the decision.

For the [CM_sov_minister] of the USSR
[CM_sov_name_mod]
[DATE]
"""

TEXTS[21] = """
Top Secret. Copy No. 1
[CM_sov_cc]
On the strength of the contract formation: [CM_job]

The General Staff requests a formation on contract for [?cm_term|0] days. The risk to it is estimated at [?cm_threat|0] in 100.
Four strengths are proposed. A quarter of the fee is paid on signature and the rest in three parts.
a. Militia. Three battalions. $[?cm_fg1|0]M.
b. Light. Four battalions. $[?cm_fg2|0]M.
c. Mobile. Five battalions in lorries. $[?cm_fg3|0]M.
d. Professional. Six battalions of long-service soldiers. $[?cm_fg4|0]M.
The front command asks for (c) at the least. Twice this year it has lost ground to an attack that came by road faster than infantry on foot could meet it.
The Ministry of Finance can find the money for (a) or (b) this year. For anything larger it demands a supplementary allocation.
The formation serves under our command and counts against the establishment of the army. It leaves if a payment is missed or the capital falls.
We request consideration.

For the [CM_sov_minister] of the USSR
[CM_sov_name_mod]
[DATE]
"""

TEXTS[22] = """
Top Secret. Special File
[CM_sov_cc]
On a company for military services to other states

In accordance with the decision in principle, we request that its form be chosen. In every case the State provides $20M of capital and $5M for formation. The seat will be [Root.Capital.GetCapitalVictoryPointName]. The forms are:
a. a state all-union association under the [CM_sov_mod]. Reliable, and known to all as ours;
b. a joint-stock company, as Intourist was founded in 1929, its shares held by our trading organisations. Cheap to run. Staff leave when pay is late;
c. a volunteer corps, which may serve only friendly governments;
d. an association of war veterans. Experienced, cheap to recruit and to pay;
e. a trading company registered abroad under the [CM_sov_kgb], with no link to the State on paper.
The General Staff is for (a), the [CM_sov_kgb] for (e). The Ministry of Foreign Affairs objects to (e): if the link is proved in a foreign court, our ambassador will have no answer.
[CM_director] agrees to be director.

For the [CM_sov_minister] of the USSR
[CM_sov_name_mod]
[DATE]
"""

TEXTS[23] = """
Secret. Copy No. 2
[CM_company], Operations Section. To the Director
PLAN for the tender of [?cm_employer.GetNameDef]: [CM_brief]

Task. [CM_plan_mission] Term: [?cm_period|0] days. Fee: $[?cm_fee|0]M. Risk: [?cm_risk|0] in 100.
In command: [CM_person]. Equipment: [CM_load].
Variants:
a. Squad [CM_pk1_call] ([CM_pk1_role]) as it stands. Success [?cm_pk1_odds|0], wounded [?cm_pk1_injury|0], exposure [?cm_pk1_leak|0]. Cost $[?cm_pk1_cost|0]M.
b. The same squad with more transport, a doctor and a reserve. Success [?cm_pk2_odds|0], wounded [?cm_pk2_injury|0], exposure [?cm_pk2_leak|0]. Cost $[?cm_pk2_cost|0]M.[CM_pk3_line]
I report the following. [CM_plan_note] [CM_person] asks for (b). The chief accountant objects and proposes (a) as the cheaper.
The organisation bears the cost whatever the result. The client pays a quarter on signature and the rest on completion.[CM_pk_note]

Head of the Operations Section
[CM_sov_name_ops]
[DATE]
"""

TEXTS[24] = """
Top Secret. Copy No. 1
[CM_sov_cc]
On the invitation to [CM_company] from [From.GetNameDef]

This morning a telegram was received from the Ministry of Defence of [From.GetNameDef]. It invites [CM_company], by name, to tender for the following work: [From.CM_job], [?From.cm_term|0] days, fee $[?From.cm_quote|0]M in hard currency.
The tender has [?From.cm_days|0] days to run and is closed to every other contractor for that time. If it is not taken up, it lapses.
[CM_director] wishes to answer. His operations section can have a plan ready within the week.
The Ministry of Foreign Affairs states that the other side did not consult it. It objects to any reply that it has not seen and asks for the text before dispatch.
There is no objection from [CM_sov_tenth], provided that no serving officer is lent to the organisation for this work.
Nothing binds the organisation until a plan is signed.
We would consider it possible to instruct [CM_company] to examine the tender. The draft resolution is attached.

For the [CM_sov_econ_post]
[CM_sov_name_econ]
[DATE]
"""

TEXTS[25] = """
Secret. Copy No. 1
[CM_company], Operations Section
To the Director
On the return of our tender

I report. The plan signed for the client was returned today without a signature.
The client's contracts office gives no reason beyond the printed form. Either another contractor signed before us, or the thirty days had run, or part of the group named in the plan was no longer free on the day.
The squad was stood down at 16.00. No advance had been drawn and no stores had been issued. The heavy baggage of the head of the group, already at the airfield, has been brought back.
The Operations Section proposes that the next tender be answered within its first week.
The chief accountant does not agree. He considers that a plan costed in a week is costed badly, and that one bad contract loses more than three missed ones. He asks for ten days for every estimate.
There are no debts on either side. The file is closed. Reported for information.

Head of the Operations Section
[CM_sov_name_ops]
[DATE]
"""

TEXTS[26] = """
Top Secret. Copy No. 1
[CM_sov_cc]
On an inquiry about the organisation [CM_company]

I report that at 11.00 today a foreign correspondent accredited in Moscow telephoned the Ministry of Foreign Affairs. He has the contract of [CM_company] with the [CM_sov_mod] and the names of eleven of its staff.
He asked whether the Ministry pays the organisation, from which budget, and whether the Supreme Soviet was informed. His newspaper prints on Sunday.
The Ministry of Foreign Affairs proposes that TASS confirm the contract in two sentences and give no figures. It expects the correspondents to drop the matter within the week.
The [CM_sov_kgb] objects. The names came from inside the organisation. A statement would show the source that his papers are genuine. Measures are being taken to establish who had access to the staff list.
The correspondent was told to telephone again. A decision is needed before 18.00 tomorrow.
We request your instructions.

For the [CM_sov_kgb_post]
[CM_sov_name_kgb]
[DATE]
"""

TEXTS[30] = """
Secret. Copy No. 1
[CM_company], Personnel Section
To the Director

I report. The selection commission sat on Tuesday. The staff numbers [?cm_staff|0] against an establishment of [?cm_staff_cap|0]. After the interviews three candidates remain.[CM_c1_line][CM_c2_line][CM_c3_line]
From the minutes of the commission. [CM_board_note]
Each engagement costs $[?cm_tuition|0]M from the account of the organisation: the passage, the kit and a quarter's pay in advance. A candidate marked for examination is admitted to no work and no papers for two months.
In thirty days the files go back to the registry. The commission will hear no new candidates before then.
I request your instructions.

Head of the Personnel Section
[DATE]
"""

TEXTS[31] = """
Secret. Copy No. 1
[CM_company], Personnel Section
To the Director

I report. The commission has examined the reports on the last contracts and puts forward the staff named below. Each has completed a tour since his last promotion and is at the compound today.[CM_pr1_line][CM_pr2_line][CM_pr3_line][CM_pr4_line]
A promotion raises the specialist one grade in the department he serves. It costs the organisation $2M, the difference in pay to the end of his contract. Under the staff regulations the sum is due at once.
The chief accountant asks that no more than one promotion be made in a quarter.
The head of the Operations Section objects. The last instructor to be passed over took his certificate to a competitor within the month, and the client he had trained followed him there.
I request your decision.

Head of the Personnel Section
[DATE]
"""

TEXTS[32] = """
Secret. Copy No. 1
[CM_company], Operations Section. To the Director

I report. The headquarters is at [?cm_base.GetName]. On your instruction the quartermaster and the works foreman have inspected the sites which the State would lease to us.[CM_sv1_line][CM_sv2_line][CM_sv3_line][CM_sv4_line]
A site on the coast saves $1M on every contract. Factories nearby take $1M off each repair and shorten the work of the shops. An airfield lowers the risk of wounds by one point. Poor roads add $1M to each contract and to each month's wages, and lower the risk of exposure by one point.
A move costs $5M. For thirty days the organisation will have no office. It will be able to build nothing, buy nothing and sign no contract. Squads already out on contract are not affected.
The works foreman objects to any move. The quartermaster states for the record that his opinion was not asked when the present site was chosen.
I request your decision.

Head of the Operations Section
[CM_sov_name_ops]
[DATE]
"""

TEXTS[33] = """
Top Secret. Copy No. 1
[CM_sov_mod], Legal Department
To the [CM_sov_minister]

You asked what a change in the form of [CM_company] would involve. I report. It is at present [CM_form_now]. Last month's audit established that it pays tax as one kind of body and draws stores as another.
The possible forms are:
a. a state association under this Ministry;
b. a joint-stock company with one quiet shareholder;
c. a volunteer corps;
d. an association of war veterans;
e. a trading company registered abroad.
A change costs the organisation $8M in fees and state duty, and every member of staff signs a new contract. The staff take it badly. After the last two reorganisations under this Ministry one in ten had left by the end of the quarter.
The Ministry of Finance asks that the form not be changed again for twelve months. In any case a second application within the year will not be registered.
[CM_director] has been informed. He asks to be told the decision before his staff.

Head of the Legal Department
[DATE]
"""

TEXTS[34] = """
Top Secret. Copy No. 1
[CM_sov_mod], Organisation Department
To the [CM_sov_minister]
On the post of director of the organisation [CM_company]

I report. [CM_director] has directed the organisation since its last reorganisation. You asked for names in case it is considered advisable to replace him.
Three officers on the retired list have given their consent:
a. [CM_dc1], lately of [CM_dc1_arm];
b. [CM_dc2], lately of [CM_dc2_arm];
c. [CM_dc3], lately of [CM_dc3_arm].
A director favours the arm he came from. The corresponding department of the organisation will gain by his appointment. The department favoured by the present director will lose by his departure.
The change will cost the organisation $3M: the balance of the present director's contract, and the passage and housing of his successor. The staff have as a rule received a new director well.
The General Staff asks that no serving officer be approached. None of the three is serving. The General Staff has nevertheless asked to be shown this list before it is reported to you.
I request your decision.

Head of the Organisation Department
[DATE]
"""

TEXTS[35] = """
Secret. Copy No. 1
[CM_company], Operations Section
To the Director

I report. [CM_sq_case]
[CM_sq_trades]
[CM_sq_terms]
The quartermaster requests that no trade be chosen for which the stores hold nothing. He refers to the reconnaissance squad that drilled for a quarter with borrowed field glasses.
I do not agree with him. The trade is decided by the tenders now on the board, and the stores follow the trade.
I request your instructions.

Head of the Operations Section
[CM_sov_name_ops]
[DATE]
"""

OPTIONS = {
    1: {1: "Agree. Open the register.", 2: "To the file."},
    2: {1: "Instruct the Ministry of Finance to pay.", 2: "Decline."},
    3: {1: "Agree. Guarantee the nine claims.", 2: "Appoint a commission.", 3: "Return the appeal without an answer."},
    4: {1: "Permit. Open in the capital at once.", 2: "First bring in the heavy weapons.",
        3: "Wait until the sector is retaken."},
    5: {1: "Permit. Open the recruiting office."},
    6: {1: "Sign the order."},
    7: {1: "Agree. Renew for a further term.", 2: "Decline. Let the contract expire."},
    8: {1: "Hold the security interview.", 2: "Pay the fare and send him on."},
    9: {1: "Keep the model for our groups.", 2: "Hand it to the State's plants.",
        3: "Sell the rights abroad: $50M.", 4: "To the file."},
    10: {1: "Admit the contract.", 2: "Say nothing."},
    20: {1: "Announce an open tender.", 2: "Engage [CM_short1].", 3: "Engage [CM_short2].", 4: "Engage [CM_short3].",
         5: "Instruct [CM_company]."},
    21: {1: "Agree to (a), militia: $[?cm_fg1|0]M.", 2: "Agree to (b), light: $[?cm_fg2|0]M.",
         3: "Agree to (c), mobile: $[?cm_fg3|0]M.", 4: "Agree to (d), professional: $[?cm_fg4|0]M.",
         5: "Withdraw the question."},
    22: {1: "A state association.", 2: "A joint-stock company.", 3: "A volunteer corps.",
         4: "An association of war veterans.", 5: "A trading company abroad."},
    23: {1: "Approve (a).", 2: "Approve (b).", 3: "Approve (c).", 4: "Decline the tender."},
    24: {1: "Agree. Pass it to the organisation."},
    25: {1: "Noted."},
    26: {1: "Instruct TASS to confirm the contract.", 2: "Give no answer."},
    30: {1: "Engage [CM_c1_person].", 2: "Engage [CM_c2_person].", 3: "Engage [CM_c3_person].",
         4: "Engage no one this month."},
    31: {1: "Promote [CM_pr1_person].", 2: "Promote [CM_pr2_person].", 3: "Promote [CM_pr3_person].",
         4: "Promote [CM_pr4_person].", 5: "Promote no one."},
    32: {1: "Move to [?cm_sv1.GetName].", 2: "Move to [?cm_sv2.GetName].", 3: "Move to [?cm_sv3.GetName].",
         4: "Move to [?cm_sv4.GetName].", 5: "Remain at the present site."},
    33: {1: "A state association.", 2: "A joint-stock company.", 3: "A volunteer corps.",
         4: "An association of war veterans.", 5: "A trading company abroad.",
         6: "Leave the form as it is."},
    34: {1: "Appoint [CM_dc1].", 2: "Appoint [CM_dc2].", 3: "Appoint [CM_dc3].",
         4: "Keep the present director."},
    35: {1: "Light infantry.", 2: "Professional infantry.", 3: "Mobile infantry.",
         4: "An armoured detachment.", 5: "Reconnaissance.", 6: "Military advisers.",
         7: "Combat engineers.", 8: "An aviation detachment.", 9: "A medical detachment.",
         10: "Special operations.", 11: "Leave the squads as they are."},
}
# texts.py has a sixth option for these two papers, which check_draft.py does not count.
EXTRA_OPTIONS = {20: {6: "Withdraw the order."}, 22: {6: "Leave the question open."}}

# --- Sources ----------------------------------------------------------------------------------
NOTE = "(The paper is invented. Its form and its offices are from the sources above.)"
MEMO_1950 = ("Gromyko to Stalin, memoranda of 25 December 1951 and 5 March 1952, translated by Kathryn Weathersby, Cold War "
             "International History Project Bulletin 6-7. "
             "https://www.wilsoncenter.org/sites/default/files/media/documents/publication/ACF1A6.pdf Supports: the memorandum to "
             "the leadership in the first years of the game, without numbered points, closing 'A draft resolution is attached. I ask "
             "you to review.'")
WAR_1952 = ("USSR War Ministry, report to Stalin on the 64th Fighter Aviation Corps, May 1952, translated by Gary Goldberg (NKIDP "
            "Document Reader 'New Evidence on the Korean War', document 90). "
            "https://diplomacy21-adelphi.wilsoncenter.org/sites/default/files/media/documents/publication/NKIDP_Document_Reader__New_Evidence_on_the_Korean_War.pdf "
            "Supports: the War Ministry's 'We report', 'We are submitting a draft Decree' and 'Please examine and approve'")
KGB_1957 = ("KGB to the CC CPSU, No. 1379-S, 17 July 1957. " + BUK + "2015/07/25-oct-57-5-pp.pdf Supports: 'Top Secret', 'Copy "
            "No. 1', the heading CC CPSU and the opening 'I report that' in the 1950s")
INT_1958 = ("International Department and Propaganda Department to the Central Committee of the CPSU, February 1958. " + BUK +
            "2015/07/24-feb-58-7-pp.pdf Supports: 'We would consider it possible' with a request for hard currency, the attached "
            "draft, posts above the names and the date at the foot")
CUL_1959 = ("USSR Ministry of Culture to the CC CPSU on money for the Anglo-Soviet Friendship Society, 1959. " + BUK +
            "2015/07/14-aug-59-3-pp.pdf Supports: a ministry's plain unnumbered memorandum about a sum of money and its close, 'We "
            "request your instructions'")
MAL_1962 = ("R. Malinovsky to the CC CPSU, 5 October 1962 (National Security Archive). "
            "https://nsarchive.gwu.edu/document/25854-14-zapiska-malinovskogo-o-specboepripasakh-dlya-operacii Supports: the "
            "Defence Minister's 'I report' and 'I request permission'")
INT_1977 = ("International Department of the CC CPSU, memorandum of 28 March 1977 with information note. " + BUK +
            "2015/07/4-apr-77-9-pp-st-50-131.pdf Supports: the heading, the title beginning 'On', 'We would consider it possible to "
            "instruct', 'The draft resolution is attached' and the information note (spravka)")
MOD_1981 = ("USSR Ministry of Defence to the CC CPSU on sending specialists to Cuba, and Secretariat resolution of 4 February "
            "1981. " + BUK + "2015/07/4-feb-81-21-pp-st-249-12.pdf Supports: the ministry's request for permission, the "
            "resolution's 'Agree to the proposal' and the 10th Main Directorate of the General Staff")
INT_1985 = ("CC CPSU memorandum of 19 August 1985 and Secretariat resolution. " + BUK +
            "2015/07/28-aug-85-24-pp-st-203-31.pdf Supports: 'Special File' and 'We would consider it advisable to instruct'")
SEC_1988 = ("CC CPSU Secretariat, resolution of 6 May 1988 on the request of SWAPO. " + BUK +
            "2015/07/6-may-88-2-pp-st-84-14.pdf Supports: the Ministry of Defence, the Ministry of Foreign Economic Relations and "
            "the Ministry of Finance instructed together on a foreign military request; the same form in the last years")
GS_1989 = ("General Staff of the Armed Forces of the USSR to the CC CPSU, 31 July 1989, translated by George Sklyar (Bukovsky "
           "Archives). https://bukovsky-archive.com/2016/07/06/31-july-1989-no-31210297/ Supports: a General Staff report of the "
           "late period, 'I have this to report', 'Awaiting your decision'")
KGB_1976 = ("KGB, memorandum No. 360-A, 12 February 1976 (National Security Archive). "
            "https://nsarchive.gwu.edu/document/25985-20-zapiska-no-360-predsedatelya-kgb-pri-sm-sssr-yuv-andropo Supports: the "
            "KGB's memorandum and the close 'Reported for information'")
POL_1979 = ("Politburo documents on Afghanistan, January 1979 to January 1980 (CWIHP e-Dossier 4). "
            "https://www.wilsoncenter.org/sites/default/files/media/documents/publication/e-dossier_4.pdf Supports: 'We request "
            "consideration', and the wording of papers on the cost of Soviet specialists abroad")
TEL_1950 = ("Soviet ciphered telegrams from Pyongyang and Beijing, 1950-1951, translated by Kathryn Weathersby, Cold War "
            "International History Project Bulletin 6-7. "
            "https://www.wilsoncenter.org/sites/default/files/media/documents/publication/ACF1A6.pdf Supports: 'Ciphered telegram', "
            "'Copying prohibited', the times sent and received, 'I ask your instructions' and the surname at the foot")
TEL_1962 = ("Soviet ciphered telegrams, 1962 (CWIHP Bulletin 8-9). "
            "https://www.wilsoncenter.org/sites/default/files/media/documents/publication/CWIHPBulletin8-9_p5.pdf Supports: "
            "'Top Secret', 'No copying is allowed' and 'Copy no. 1' on the telegram of the 1960s")
TASS = ("TASS, Wikipedia (W). https://en.wikipedia.org/wiki/TASS Supports: the agency under that name from 10 July 1925")
INTOURIST = ("Intourist, Wikipedia in Russian (W). "
             "https://ru.wikipedia.org/wiki/\u0418\u043d\u0442\u0443\u0440\u0438\u0441\u0442 Supports: Intourist founded on 12 April "
             "1929 as a state joint-stock company")
MEMO = [MEMO_1950, WAR_1952, INT_1958, CUL_1959, INT_1977, MOD_1981, INT_1985, SEC_1988, POL_1979]
REPORT = [WAR_1952, KGB_1957, MAL_1962, GS_1989]
ECON = [W_TRADE, ROE, OPK]
SECURITY = [W_KGB, W_MGB]

SOURCES = {
    1: REPORT + [W_DEFENCE, NOTE],
    2: MEMO + ECON + SECURITY + [W_PARTY, NOTE],
    3: MEMO + ECON + SECURITY + [W_PARTY, NOTE],
    4: REPORT + [W_DEFENCE, NOTE],
    5: REPORT + SECURITY + [W_DEFENCE, NOTE],
    6: REPORT + [INT_1977] + ECON + [W_DEFENCE, NOTE],
    7: MEMO + [W_DEFENCE, W_PARTY, NOTE],
    8: [INT_1977, CUL_1959, KGB_1976, NOTE],
    9: REPORT + [NOTE],
    10: [TEL_1950, TEL_1962, W_DEFENCE, NOTE],
    20: MEMO + [W_DEFENCE, W_PARTY,
                "(The firms listed in the paper and what is said of each: catalogue.FIRM_TABLE, with a source for every row.)", NOTE],
    21: MEMO + [W_DEFENCE, W_PARTY, NOTE],
    22: MEMO + SECURITY + [INTOURIST, W_DEFENCE, W_PARTY, NOTE],
    23: REPORT + [INT_1977, NOTE],
    24: MEMO + ECON + [W_TENTH, W_PARTY, NOTE],
    25: REPORT + [KGB_1976, NOTE],
    26: [KGB_1957, KGB_1976, TASS] + SECURITY + [W_DEFENCE, W_PARTY, NOTE],
    30: REPORT + [NOTE],
    31: REPORT + [NOTE],
    32: REPORT + [NOTE],
    33: MEMO + [W_DEFENCE, NOTE],
    34: MEMO + [W_DEFENCE, NOTE],
    35: REPORT + [NOTE],
}

NOTES = """
Period versions: none. The unnumbered memorandum with 'the draft resolution is attached' was found for 1951-52 (Gromyko), 1958,
1959, 1977, 1981 and 1985, a resolution of the same kind for 1988 and a General Staff report for 1989, so one version serves all
periods and only the offices and the staff change. The telegram is dated 1950-51 and 1962 in the sources.
Projected: 1949, and everything after 1989 (and the whole of the 1990s, since the state is counterfactual), keep the nearest form.
No Soviet paper from a company's own staff to its director (4, 5, 8, 9, 23, 25) was found: these use the report and the
information note of the ministries. Real papers of the memorandum kind were signed by ministers or their deputies.
Invented staff: A. Zhurbin, N. Kalyagin, S. Ryabtsev; P. Ternovoi, G. Lazutin, V. Vetoshkin; T. Lukashin, L. Protasov, B. Malyutin;
Sazhin, Gremin, Tolchin; M. Golubkin, I. Stepnov, E. Karpushin; F. Zubarev, K. Chernykh, O. Nechaev. They sign 'For the Minister'
so that no real minister is given an invented paper.
Day of change: the War Ministry is dated 25 February 1950 (the day its minister took office; the Russian page gives only the
month); the 10th Main Directorate is dated 1 January 1960 (the source gives only the year); GKES gives way to the Ministry of
Foreign Economic Relations on 16 January 1988 (the day its minister took office).
The Main Engineering Directorate's date of 8 May 1953 rests on roe.ru as read by the earlier research; the site refused this session.
Before 8 May 1953 the paid military work abroad is put under the Ministry of Foreign Trade: a cautious choice, not a sourced one.
Papers 30 to 35 (the organisation's own business): no new form. The organisation's Personnel Section and its commissions, and the
Legal Department and Organisation Department of the ministry (33, 34), are generic wordings and not sourced office names. 33 and 34
are addressed to the minister and signed with the post only, so that no invented name signs 'For the Minister' to the minister.
The lines these papers share with the general version (candidates, sites, squads) keep its wording; the organisation's present form
and a candidate director's arm have a Soviet reading in texts.py.
"""

# The sixth option of the order and of the founding paper (only five are shown at once).
for _n, _label in EXTRA_OPTIONS.items():
    OPTIONS[_n][6] = _label[6] if isinstance(_label, dict) else _label
