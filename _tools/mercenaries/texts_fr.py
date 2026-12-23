"""The French versions of the papers, in the form texts.adopt() reads.

OFFICES   scripted texts that change on given days: name -> (rows of (last day, text), source)
TITLES, TEXTS, OPTIONS, SOURCES   by the number of the paper; a text is one version for all
          three periods, or versions named fr_a, fr_b, fr_c and fr
NOTES     what could not be confirmed
Staff with the source 'https://invented.invalid' are invented; texts.adopt() lists them in INVENTED.
The rules of writing are in README.md, "Writing". Check a change with test_mercenaries.py.
"""
FAMILY = "fr"

W_MIN = ("https://en.wikipedia.org/wiki/Minister_of_the_Armed_Forces_(France) (W): Minister of National Defence to "
         "31 May 1958; Minister of the Armies from 1 June 1958 (Guillaumat, Messmer); Minister of National Defence from "
         "22 June 1969 (Debre); Armies again from 5 April 1973 (Galley); Minister of Defence from 28 May 1974 (Soufflet). "
         "https://fr.wikipedia.org/wiki/Liste_des_ministres_fran%C3%A7ais_de_la_D%C3%A9fense (W): Debre's style, "
         "ministre d'Etat charge de la Defense nationale")
INVENTED = "https://invented.invalid invented staff"


def ministry(first, armies, state, last):
    return [("1958.5.31", first), ("1969.6.21", armies), ("1973.4.4", state), ("1974.5.27", armies), (None, last)]


OFFICES = {
    "fr_head": (ministry("MINISTERE DE LA DEFENSE NATIONALE", "MINISTERE DES ARMEES",
                         "MINISTERE D'ETAT CHARGE DE LA DEFENSE NATIONALE", "MINISTERE DE LA DEFENSE"), W_MIN),
    "fr_to": (ministry("Monsieur le Ministre de la Defense nationale", "Monsieur le Ministre des Armees",
                       "Monsieur le Ministre d'Etat charge de la Defense nationale",
                       "Monsieur le Ministre de la Defense"), W_MIN),
    "fr_ministry": (ministry("Ministry of National Defence", "Ministry of the Armies", "Ministry of National Defence",
                             "Ministry of Defence"), W_MIN),
    "fr_staff": ([("1962.7.15", "THE GENERAL STAFF"), (None, "ETAT-MAJOR DES ARMEES")],
                 "https://fr.wikipedia.org/wiki/Chef_d%27%C3%89tat-Major_des_arm%C3%A9es_(France) (W): chef d'etat-major "
                 "des armees from 16 July 1962 (Ailleret); the title changed five times between 1948 and that day, so the "
                 "earlier row is a neutral wording"),
    "fr_legal": ([("1961.4.4", "LEGAL SERVICE"),
                  ("1977.12.5", "DIRECTION DES AFFAIRES ADMINISTRATIVES, JURIDIQUES ET CONTENTIEUSES"),
                  ("1983.12.27", "DIRECTION DES AFFAIRES JURIDIQUES"),
                  ("1986.5.28", "DIRECTION DE LA FONCTION MILITAIRE ET DES AFFAIRES JURIDIQUES"),
                  ("1999.3.7", "LEGAL SERVICE"), (None, "DIRECTION DES AFFAIRES JURIDIQUES")],
                 "https://prod-site-internet-minarm-admin.cloud.defense.gouv.fr/sites/default/files/sga/frise_expo_60ans.pdf : "
                 "DAAJC from 5 April 1961, first DAJ 6 December 1977, DFMAJ 28 December 1983, DFMRS 29 May 1986, DAJ "
                 "re-established 8 March 1999. Neutral wording before 1961 and between 1986 and 1999"),
    "fr_press": ([("1969.12.31", "PRESS AND INFORMATION SERVICE"),
                  ("1998.7.26", "SERVICE D'INFORMATION ET DE RELATIONS PUBLIQUES DES ARMEES"),
                  (None, "DELEGATION A L'INFORMATION ET A LA COMMUNICATION DE LA DEFENSE")],
                 "https://catalogue.bnf.fr/ark:/12148/cb13329396c : DICOD created by decree 98-641 of 27 July 1998, SIRPA "
                 "before that day. https://www.symboles-et-traditions.fr/wp-content/uploads/2023/08/Le-cinema-aux-armees.pdf : "
                 "SIRPA in being in 1969. Neutral wording to the end of 1969"),
    "fr_secret": ([("1982.4.1", "SDECE"), (None, "DGSE")],
                  "https://fr.wikipedia.org/wiki/Direction_g%C3%A9n%C3%A9rale_de_la_S%C3%A9curit%C3%A9_ext%C3%A9rieure (W): "
                  "decree 82-306 of 2 April 1982 turned the SDECE into the DGSE"),
    "fr_quai": ([("1981.5.21", "Ministry of Foreign Affairs"), ("1986.3.19", "Ministry of External Relations"),
                 (None, "Ministry of Foreign Affairs")],
                "https://fr.wikipedia.org/wiki/Liste_des_ministres_fran%C3%A7ais_des_Affaires_%C3%A9trang%C3%A8res (W): "
                "ministre des Relations exterieures from 22 May 1981 to 20 March 1986 (Cheysson, Dumas)"),
    "fr_control": ([("1956.1.22", "Controller of Committed Expenditure"), (None, "Financial Controller")],
                   "https://books.openedition.org/igpde/13602 : the financial controller replaced the controller of "
                   "committed expenditure by the decree of 23 January 1956"),
    # Invented staff, a new name in each period.
    "fr_cabinet": ([("1959.12.31", "Colonel A. TESSONNIERE"), ("1979.12.31", "Colonel P. LAUBRIERE"),
                    (None, "Colonel H. CASTAGNOL")], INVENTED),
    "fr_officer": ([("1959.12.31", "Colonel Y. KERVADEC"), ("1979.12.31", "Colonel F. MONTALBERT"),
                    (None, "Colonel E. DAUZATS")], INVENTED),
    "fr_clerk": ([("1959.12.31", "J. PEYRONNAUD"), ("1979.12.31", "G. MAZEROLLE"), (None, "B. LESCURIEUX")], INVENTED),
    "fr_ops": ([("1959.12.31", "R. GARRIGOUX"), ("1979.12.31", "S. BOUTEVILLE"), (None, "D. PLESSARD")], INVENTED),
    "fr_shop": ([("1959.12.31", "M. TRINQUART"), ("1979.12.31", "L. AUBRESPY"), (None, "C. VANDERMEERSCH")], INVENTED),
    "fr_envoy": ([("1959.12.31", "MARSILLAC"), (None, "COURTHEZE")], INVENTED),
}

TITLES = {
    1: "Report at the End of a Contract",
    2: "Pay Not Met",
    3: "Petition from the Staff",
    4: "Loss of Headquarters",
    5: "Staff Absent Without Notice",
    6: "Revised Establishment",
    7: "Thirty Days to Run",
    8: "Passenger Not on the Lists",
    9: "Account of a Field Trial",
    10: {"fr": "Inquiry from the Press", "fr_c": "Inquiry from the Press"},
    20: "Choice of Contractor",
    21: "Strength of the Formation",
    22: "Proposed Company for Military Services",
    23: "Plan for a Tender",
    24: "Invitation to Tender",
    25: "Tender Returned",
    26: "Inquiry from the Press",
    30: "Candidates for Engagement",
    31: "Proposals for Promotion",
    32: "Transfer of the Headquarters",
    33: "Change of Legal Form",
    34: "Appointment of a Director",
    35: "Composition of the Squads",
}

TEXTS = {
    1: """
[CM_log_author]
[DATE]
to [CM_fr_to]
OBJET: [CM_logjob], [?cm_log_country^cm_log.GetNameDef]

I have the honour to submit to you the final report on this contract, which closed today.
1. Direction. [CM_log_officer], with [CM_log_team].
2. Course of the work. [CM_log_exec]
3. Result: [CM_log_done]. Casualties: [CM_log_cas]. Equipment: [CM_log_kit].[CM_log_bn]
4. Accounts. Received: $[?cm_log_paid^cm_log|0]M.[CM_log_outlay_gen]
5. Observations. [CM_log_view]
6. Proposal. [CM_log_rec]

[CM_log_signer]
COPIES: General Staff; [CM_fr_control]; Archives""",

    2: """
[CM_company]
[DATE]
No. 87/DIR
to [CM_fr_to]
OBJET: Pay for the month just ended

I have the honour to report to you that the pay of our staff could not be met.
1. The sum owed is $[?cm_payroll|1]M. Our account at the bank is empty.
2. I called at the Ministry this morning. I ask for $10M within the week, to be repaid from future contracts.
3. At noon the staff at [?cm_base.GetName] handed in a letter bearing 38 signatures. The first is that of [CM_doc_person]. They will finish the work in hand and will take no new work until they are paid.
4. Seven of the signatories have asked for their papers. Two of them have been approached by [CM_rival].
5. The [CM_fr_control] tells me that he will refuse his visa. He expects a second request from us within the quarter.
6. The General Staff supports the advance. By its reckoning, to raise such a staff again would cost more than $10M and take a year.
7. I must give the staff an answer on Friday. I should be obliged to have your decision by Thursday.

[CM_director]
Director
COPY: [CM_fr_control]""",

    3: """
[CM_fr_head]
Cabinet du Ministre
Paris, [DATE]
No. 214/CAB
NOTE for the Minister
OBJET: [CM_company]. Petition from the staff

1. On Monday [CM_doc_person] and two other team leaders handed [CM_director] a petition signed by 34 members of the staff.
2. It sets out nine claims which the company has not settled. Four are death grants owed to families, the oldest fourteen months old. Five are pensions for wounds. It asks also that the field allowance cut last year be restored.
3. An answer is requested within eight weeks. The petition does not say what will follow if there is none.
4. The Security Service reports that three of the signatories registered a company of their own abroad last week.
5. [CM_director] asks that the State guarantee all nine claims at once. He expects otherwise to lose his best teams.
6. The [CM_fr_control] refuses his visa for claims that no one has examined. He proposes a commission of inquiry, to report in three months.
7. The Cabinet considers that the staff will take a commission for a refusal.

P.O. [CM_fr_cabinet]""",

    4: """
NOTE EXPRESS No. 31/DIR
URGENCY: Immediate
FROM: [CM_company]. [DATE]
TO: [CM_fr_to]
OBJET: Loss of the headquarters at [?cm_base.GetName]

1. Headquarters given up at 0540 today. The road to the east was cut during the night. The duty officer ordered the move at first light.
2. Brought out: the cipher material, the personnel files, the pay records and eleven light vehicles. All staff on the strength are accounted for.
3. Left behind: the workshops, the fuel store and the heavy spares. The machine tools were not yet bolted down and could not be lifted in the time.
4. Work on new equipment has stopped. No team can leave for abroad until the company again has an office and a signals room.
5. I request authority tonight to open in the capital at once, on credit.
6. [CM_hq_stores]
7. The district commander is of another opinion. He expects to retake the sector within the season and advises the company to wait where it is.

[CM_director]
Director""",

    5: """
[CM_company]
[DATE]
No. 102/DIR
to [CM_fr_to]
OBJET: Staff absent without notice

I have the honour to report to you the following facts.
1. At roll-call this morning several of the senior staff did not answer. Their rooms had been cleared during the night. Their contracts were left on the orderly room table.
2. The lock of the small-arms store had been forced. The storeman is checking the racks against the ledger.
3. By noon a broker abroad was offering their services to two of our clients, as a new company under their own direction.
4. Each of them had a claim outstanding against this company.
5. I assembled the remaining staff at 1400 and gave my word that arrears will be met from the next receipts. They heard me out. No one else has given notice.
6. The news has travelled. By evening eleven applicants were at the gate, most of them discharged by other companies this year. I request authority to open the recruiting office to them.
7. Our security officer asks that no one be shown anything until he has been examined. The orderly room wants them at work on Monday.

[CM_director]
Director""",

    6: """
[CM_fr_head]
Cabinet du Ministre
Paris, [DATE]
No. 233/CAB
NOTE for the Minister
OBJET: [CM_company]. Revised establishment

1. The company applied last quarter for a larger establishment. The file has been examined and the Cabinet gives a favourable opinion.
2. The auditors find [?cm_wins|0] contracts completed, the accounts in order and the instructors qualified as stated.
3. The revised table allows [?cm_squad_cap|0] squads and a staff of [?cm_staff_cap|0]. It places the company in class [?cm_level|0].
4. The [CM_fr_control] gave his visa on Tuesday, on condition that the guarantee of the State does not rise with the establishment.
5. The General Staff was opposed until last week. It feared that the company would draw trained sergeants out of the regiments. It withdrew its objection on the written undertaking of [CM_director] to engage no one still with the colours.
6. The General Staff asks that this undertaking be attached to the decision. The company would prefer that it be left out.
7. The decision is enclosed for your signature.

P.O. [CM_fr_cabinet]
P.J.: 1 draft decision, 1 letter""",

    7: """
[CM_fr_staff]
Paris, [DATE]
No. 418/3
NOTE for the Minister
OBJET: Contract formation. Thirty days to run

1. The contract with [CM_contractor] for the [CM_package] formation ends in thirty days. Its commander asks for written instructions this week, since his own agreements with his officers end on the same day.
2. A further term of [?cm_term|0] days costs $[?cm_quote|0]M, a quarter of it payable on signature.
3. The command at the front asks that the formation be kept. It holds a sector of the line, and there is no unit to put there before the next draft is trained.
4. The [CM_fr_control] is opposed. The credits were opened for one term, and he holds that a second will be taken in the Assembly and abroad for a standing arrangement.
5. The commander adds that three of his company commanders hold other offers and will not wait beyond the week.
6. Without instructions, the formation marches out on the last day and the sector passes to our own units.

P.O. [CM_fr_officer]""",

    8: """
[CM_company], Operations
[DATE]
No. 56/OPS
NOTE for the Director
OBJET: Passenger not on the lists

1. The last aircraft landed with one passenger more than the client's lists allow. He boarded during loading at the strip and was found when the lists were called on arrival.
2. He gives his trade as diesel fitter: nineteen years in a railway workshop, then four in an army transport company. He kept the generator at the strip running through the last two nights. The loadmaster confirms it.
3. He has no passport. He carries a workshop pass and a letter from a mission school.
4. He asks for work, not for passage. Our workshop is short of a fitter, and the foreman would take him on Monday.
5. The security officer is opposed. Nothing the man says can be checked, and the client's police may be looking for him. He asks that his fare be paid and that he be sent on.
6. Operations proposes a security interview first and a decision after it. The passenger is in the crew room until this evening.

[CM_fr_ops]
Head of Operations""",

    9: """
[CM_company], Workshops
[DATE]
No. 19/AT
to the Director
OBJET: [CM_project]. Trial in the field

I have the honour to give you an account of the trial.
1. Conditions. The trial set went out with the last contract and came back with the team. It was in use every working day.
2. Results. It did what was asked of it. The team leader's notebook records 41 faults. Six stopped work for a day or more and are marked in red.
3. Opinion of the team leader. He asks for adoption once the six are put right. He writes that he would not take the old pattern out again.
4. Opinion of the foreman. He is opposed. Two of the six are faults of design, and a changed design in his view needs a second trial.
5. Observation of the accountant. A second trial means a second contract carried out at a client's risk. The first client was never told.
6. Opinion of the technical commission, which sat on Thursday. Three courses are open: to keep the pattern for our own squads; to cede the licence to the State's arsenals, without payment; or to sell the rights abroad for $50M. Ceded or sold, the pattern is no longer ours to use.

[CM_fr_shop]
Head of Workshops""",

    10: {
        "fr": """
AFFAIRES ETRANGERES. TELEGRAM RECEIVED
Deciphered
From [?cm_leak_client.GetNameDef], [DATE], 20 h. 30
Received 21 h. 00. Nos. 412 to 415. Reserved. Urgent

1. The correspondent of Le Monde called at the Embassy today. He has a list of the staff of [CM_company] working in this country and a copy of a payment order from our [CM_fr_ministry].
2. He asked who employs them and who pays them. I answered that I had no instructions. He will send his article tomorrow evening.
3. The Foreign Ministry here asked me this afternoon to say nothing. Its own statement will name a private company and no government.
4. The military attache advises that we admit the contract and call it commercial. In his opinion the payment order cannot be explained away.
5. I do not share this view. An admission will bring questions about the other contracts, and I advise silence.
6. I should be obliged to receive the instructions of the Department by noon tomorrow./.

[CM_fr_envoy]
DISTRIBUTION: Minister; Secretary-General; [CM_fr_ministry]""",
        "fr_c": """
TD [?cm_leak_client.GetNonIdeologyName] 412
[DATE], 20H30
IMMEDIAT. CHIFFRE
AD DIPLOMATIE 412
AD MINDEFENSE PARIS 31
TXT
OBJET: Staff of [CM_company]. Inquiry from the press

1. The correspondent of Le Monde called at the Embassy today. He has a list of the staff of [CM_company] working in this country and a copy of a payment order from our [CM_fr_ministry].
2. He asked who employs them and who pays them. I answered that I had no instructions. He will send his article tomorrow evening.
3. The Foreign Ministry here asked me this afternoon to say nothing. Its own statement will name a private company and no government.
4. The defence attache advises that we admit the contract and call it commercial. In his opinion the payment order cannot be explained away.
5. I do not share this view. An admission will bring questions about the other contracts, and I advise silence.
6. I should be obliged to receive the instructions of the Department by noon tomorrow./.

[CM_fr_envoy]""",
    },

    20: """
[CM_fr_head], Contracts Bureau
Paris, [DATE]. No. 340/M
NOTE for the Minister
OBJET: [CM_job]

1. Your decision is requested on the firm to be retained.
2. Terms: [CM_job] ([CM_privacy]). [?cm_term|0] days. $[?cm_quote|0]M, one quarter on signature. Risk to the contractor's staff: [?cm_threat|0] in 100.[CM_order_grade]
3. Firms able to begin at once:[CM_src1][CM_src2][CM_src3]
4. The [CM_fr_control] asks for a call for tenders, open for thirty days. [CM_urgency]
5. The whole fee will be set aside on the day of your decision.

[CM_fr_clerk], Head of the Bureau""",

    21: """
[CM_fr_staff]
Paris, [DATE]. No. 431/1
NOTE for the Minister
OBJET: [CM_job]. Strength of the formation

1. The General Staff asks for a formation on contract for [?cm_term|0] days. It puts the risk to the formation at [?cm_threat|0] in 100. You are asked to fix the strength.
2. Four strengths are offered. A quarter of the fee is paid on signature and the rest in three parts.
a. Militia. Three battalions. $[?cm_fg1|0]M.
b. Light. Four battalions. $[?cm_fg2|0]M.
c. Mobile. Five battalions in lorries. $[?cm_fg3|0]M.
d. Professional. Six battalions of long-service soldiers. $[?cm_fg4|0]M.
3. The command at the front asks for (c) at the least. Twice this year it has lost ground to an attack that came by road faster than infantry on foot could meet it.
4. The [CM_fr_control] can give his visa for (a) or (b) on this year's credits. Anything more needs a supplementary budget.
5. The formation serves under our command and counts against the establishment of the army. It leaves if a payment is missed or if the capital falls.

P.O. [CM_fr_officer]""",

    22: """
[CM_fr_head]
[CM_fr_legal]
Paris, [DATE]. Copy No. 3/12
NOTE for the Minister

1. The Government has decided in principle to form a company that will sell military services to other states. You are asked to choose its form.
2. In every case the State provides $20M of capital and $5M for the costs of formation. The seat will be [Root.Capital.GetCapitalVictoryPointName].
3. The forms are:
a. a state company under this Ministry. Loyal, and known to all as ours;
b. a societe anonyme with one quiet shareholder. Cheap to run. Its staff leave when pay is late;
c. a corps of volunteers, which may serve only governments friendly to ours;
d. an association of former soldiers under the law of 1 July 1901. Experienced, and cheap to recruit and to pay;
e. a trading company registered abroad, with no link to the State on paper.
4. The General Staff prefers (a). The [CM_fr_secret] prefers (e).
5. This service advises against (e). An examining magistrate would need one bank statement to establish the link.
6. [CM_director] accepts the post of director and asks for an answer this month.

The Head of Service""",

    23: """
[CM_company], Operations
[DATE]. No. 63/OPS
to the Director
OBJET: Tender of [?cm_employer.GetNameDef]. [CM_brief]

1. Mission. [CM_plan_mission] Term: [?cm_period|0] days. Fee: $[?cm_fee|0]M. Risk: [?cm_risk|0] in 100.
2. Command: [CM_person]. Equipment: [CM_load].
3. Solutions:
a. Squad [CM_pk1_call] ([CM_pk1_role]) as it stands. Success [?cm_pk1_odds|0], wounded [?cm_pk1_injury|0], exposure [?cm_pk1_leak|0]. Cost $[?cm_pk1_cost|0]M.
b. The same squad with more transport, a doctor and a reserve. Success [?cm_pk2_odds|0], wounded [?cm_pk2_injury|0], exposure [?cm_pk2_leak|0]. Cost $[?cm_pk2_cost|0]M.[CM_pk3_line]
4. Observations. [CM_plan_note] [CM_person] asks for (b). The accountant prefers (a) as the cheaper.
5. The company bears the cost whatever the result. The client pays a quarter on signature and the rest on completion.[CM_pk_note]

[CM_fr_ops]
Head of Operations""",

    24: """
[CM_fr_head]
Cabinet du Ministre
Paris, [DATE]
No. 257/CAB
NOTE for the Minister
OBJET: [CM_company]. Invitation from [From.GetNameDef]

1. The Ministry of Defence of [From.GetNameDef] telegraphed this morning. It invites [CM_company], by name, to tender for the following work: [From.CM_job], [?From.cm_term|0] days, fee $[?From.cm_quote|0]M.
2. The tender has [?From.cm_days|0] days to run and is closed to every other contractor for that time. If it is not taken up, it lapses.
3. [CM_director] wishes to answer. His operations staff can have a plan ready within the week.
4. The [CM_fr_quai] was not consulted by the other side and complains of it. It asks to see any reply before it leaves.
5. The General Staff has no objection, provided that no serving officer is placed at the disposal of the company for this work.
6. The Cabinet proposes to send the invitation on today and to answer the [CM_fr_quai] separately. Nothing binds the company until a plan is signed.

P.O. [CM_fr_cabinet]
P.J.: 1 telegram""",

    25: """
[CM_company], Operations
[DATE]
No. 71/OPS
NOTE for the Director
OBJET: Our tender returned

1. The plan signed for the client came back today without his signature.
2. The client's contracts office gives no reason beyond the printed form. Either another contractor signed before us, or the thirty days had run, or part of the team named in the plan was no longer free on the day.
3. The squad was stood down at 1600. No advance had been drawn and no stores issued. The team leader's heavy baggage, already at the airfield, has been brought back.
4. Operations asks that the next tender be answered within its first week.
5. The accountant is opposed. A plan costed in a week is costed badly, and one bad contract loses more than three missed ones.
6. Nothing is owed on either side. The file is closed.

[CM_fr_ops]
Head of Operations
COPIES: Accounts; Archives""",

    26: """
[CM_fr_head]
[CM_fr_press]
Paris, [DATE]
No. 128/P
NOTE for the Minister
OBJET: [CM_company]

1. A journalist telephoned this service at 1100. He has the contract between the company and this Ministry and the names of eleven of its staff.
2. He asked whether the Ministry pays the company, on which chapter of the budget, and whether the Assembly was told. His article appears on Sunday.
3. This service proposes to confirm the contract in two sentences and to give no figures. It expects the matter to be dropped within the week.
4. The Security Service is opposed. The names came from inside, and a statement would tell the source that his papers were genuine. It asks for the list of everyone who has signed for the file.
5. Your decision is needed before 1800 tomorrow. Until then the duty officer will take the calls and give no answer.

The Head of Service""",

    30: """
[CM_company], Personnel Office
[DATE]
No. 48/PERS
NOTE for the Director
OBJET: Candidates for engagement

1. The engagement board sat on Tuesday. Strength on that day: [?cm_staff|0], for an establishment of [?cm_staff_cap|0]. After the interviews it retains three candidates.[CM_c1_line][CM_c2_line][CM_c3_line]
2. [CM_board_note]
3. Each engagement is a charge of $[?cm_tuition|0]M on the company's account, for the passage, the kit and a quarter's pay in advance. A candidate marked for examination is kept from all work and all papers for two months.
4. The files go back to the registry in thirty days. Until then the board will hear no one else.

Head of Personnel""",

    31: """
[CM_company], Personnel Office
[DATE]. No. 53/PERS
NOTE for the Director
OBJET: Proposals for promotion

1. The board has examined the reports on the last contracts and submits the names below to your decision. Each has completed a tour since he was last promoted, and each is present at headquarters today.[CM_pr1_line][CM_pr2_line][CM_pr3_line][CM_pr4_line]
2. A promotion is of one grade, in the department where the member of staff serves. The charge to the company is $2M: the difference in pay to the end of his engagement, which the staff regulations make payable at once.
3. The accountant asks that promotions be limited to one in a quarter.
4. The Head of Operations is opposed to this limit. The last instructor passed over had taken his certificate to a competitor before the month was out. The client he had trained followed him.

Head of Personnel""",

    32: """
[CM_company], Operations
[DATE]. No. 77/OPS
NOTE for the Director
OBJET: Transfer of the headquarters

1. Present site: [?cm_base.GetName]. In accordance with your instructions, the quartermaster and the foreman of works have visited the sites which the State would lease to us.[CM_sv1_line][CM_sv2_line][CM_sv3_line][CM_sv4_line]
2. Observations. The coast saves $1M on every contract. Factories near take $1M off each repair and shorten workshop tasks. An airfield takes a point off the risk of wounds. Poor roads add $1M to each contract and to each month's wages, and take a point off the risk of exposure.
3. Cost of a move: $5M. The company is without an office for thirty days and can build nothing, buy nothing and sign no contract. Squads already out are not affected.
4. The foreman of works is opposed to any move. The quartermaster replies that he was not consulted on the choice of the present site.

[CM_fr_ops]
Head of Operations""",

    33: """
[CM_fr_head]
[CM_fr_legal]
Paris, [DATE]. No. 176/J
NOTE for the Minister
OBJET: [CM_company]. Change of legal form

1. The company is at present [CM_form_now]. The audit of last month found that it pays tax as one kind of body and draws stores as another. You asked what a change of form would entail.
2. The forms open to it are:
a. a state company under this Ministry;
b. a societe anonyme with one quiet shareholder;
c. a corps of volunteers;
d. an association of former soldiers;
e. a trading company registered abroad.
3. The company would bear $8M in fees and stamp duty, and all its staff would sign new contracts. The staff take it badly. After the last two reorganisations under this Ministry, one in ten had left by the end of the quarter.
4. The [CM_fr_control] asks that the form then be left alone for twelve months. The registrar in any case refuses a second application within the year.
5. [CM_director] has been informed. He asks to be told of your decision before his staff.

The Head of Service""",

    34: """
[CM_fr_head]
Cabinet du Ministre
Paris, [DATE]
No. 268/CAB
NOTE for the Minister
OBJET: [CM_company]. Appointment of a director

1. [CM_director] has been at the head of the company since its last reorganisation. You asked for names in case you should wish to replace him.
2. Three officers on the retired list have let it be known that they would accept:
a. [CM_dc1], lately of [CM_dc1_arm];
b. [CM_dc2], lately of [CM_dc2_arm];
c. [CM_dc3], lately of [CM_dc3_arm].
3. A director favours the arm he comes from. The corresponding department of the company would gain by the appointment. The department favoured by the present director would lose by his departure.
4. The charge to the company would be $3M: the balance of the present contract, and the passage and house of the successor. The staff have in general welcomed a new director.
5. The General Staff asks that no serving officer be approached. None of the three is serving. It has asked all the same to see this list before it is put to you.

P.O. [CM_fr_cabinet]""",

    35: """
[CM_company], Operations
[DATE]. No. 82/OPS
NOTE for the Director
OBJET: Composition of the squads

1. [CM_sq_case]
2. [CM_sq_trades]
3. [CM_sq_terms]
4. Opinion of the quartermaster. He asks that no trade be chosen for which the stores hold nothing, and recalls the reconnaissance squad that drilled for a quarter with borrowed field glasses.
5. I do not share this view. The trade is to be decided by the tenders on the board, and it is for the stores to follow.

[CM_fr_ops]
Head of Operations""",
}

OPTIONS = {
    1: {1: "Enter it in the register.", 2: "Seen. File it."},
    2: {1: "Agreed. Advance the $10M.", 2: "No advance."},
    3: {1: "Guarantee the nine claims.", 2: "Set up a commission of inquiry.", 3: "Return it without a reply."},
    4: {1: "Open in the capital at once.", 2: "Bring in the heavy weapons first.",
        3: "Wait for the sector to be retaken."},
    5: {1: "Agreed. Open the recruiting office."},
    6: {1: "Seen and signed."},
    7: {1: "Renew for a further term.", 2: "Let the contract run out."},
    8: {1: "Security interview first.", 2: "Pay his fare and send him on."},
    9: {1: "Keep the pattern for our squads.", 2: "Cede the licence to the State.",
        3: "Sell the rights abroad: $50M.", 4: "Seen. File it."},
    10: {1: "Admit the contract.", 2: "Say nothing."},
    20: {1: "Call for tenders.", 2: "Retain [CM_short1].", 3: "Retain [CM_short2].", 4: "Retain [CM_short3].",
         5: "Give it to [CM_company]."},
    21: {1: "Militia: $[?cm_fg1|0]M.", 2: "Light: $[?cm_fg2|0]M.", 3: "Mobile: $[?cm_fg3|0]M.",
         4: "Professional: $[?cm_fg4|0]M.", 5: "Request withdrawn."},
    22: {1: "(a) A state company.", 2: "(b) A societe anonyme.", 3: "(c) A corps of volunteers.",
         4: "(d) An association of former soldiers.", 5: "(e) A trading company abroad."},
    23: {1: "Agreed: (a).", 2: "Agreed: (b).", 3: "Agreed: (c).", 4: "Decline the tender."},
    24: {1: "Forward it to the company."},
    25: {1: "Seen."},
    26: {1: "Confirm the contract.", 2: "Say nothing."},
    30: {1: "Engage [CM_c1_person].", 2: "Engage [CM_c2_person].", 3: "Engage [CM_c3_person].",
         4: "Engage no one this month."},
    31: {1: "Promote [CM_pr1_person].", 2: "Promote [CM_pr2_person].", 3: "Promote [CM_pr3_person].",
         4: "Promote [CM_pr4_person].", 5: "Promote no one."},
    32: {1: "Move to [?cm_sv1.GetName].", 2: "Move to [?cm_sv2.GetName].", 3: "Move to [?cm_sv3.GetName].",
         4: "Move to [?cm_sv4.GetName].", 5: "Keep the present site."},
    33: {1: "(a) A state company.", 2: "(b) A societe anonyme.", 3: "(c) A corps of volunteers.",
         4: "(d) An association of former soldiers.", 5: "(e) A trading company abroad.",
         6: "Leave the form as it is."},
    34: {1: "Appoint [CM_dc1].", 2: "Appoint [CM_dc2].", 3: "Appoint [CM_dc3].",
         4: "Keep the present director."},
    35: {1: "Light infantry.", 2: "Professional infantry.", 3: "Mobile infantry.",
         4: "An armoured detachment.", 5: "Reconnaissance.", 6: "Military advisers.",
         7: "Combat engineers.", 8: "An aviation detachment.", 9: "A medical detachment.",
         10: "Special operations.", 11: "Leave the squads as they are."},
}
# Papers 20 and 22 have a sixth option in texts.py; the checker accepts labels 1 to 5 only.
OPTIONS_SIXTH = {20: "Withdraw the order.", 22: "Leave the paper unsigned."}

LETTER = ("Commandement interarmees des armes speciales, letter No. 214/3/CIAS/TS with report, 11 April 1963. "
          "https://commons.wikimedia.org/wiki/File:Doc_2-154_Rapport_tir_Am%C3%A9thyste_1963.pdf Supports: ministry in "
          "capitals, serial number and office, OBJET, 'J'ai l'honneur de vous', P.O., the list of copies, no closing courtesy")
REPORT61 = ("Section technique de l'Armee, technical report No. 99 I on Gerboise verte, August 1961. "
            "https://commons.wikimedia.org/wiki/File:Doc_30-154_S%C3%A9curit%C3%A9_radiologique_Gerboise_verte.pdf Supports: "
            "issuing unit, copy number over total and numbered headings in a French army report before 1962")
EXPRESS = ("Centre d'experimentations du Pacifique, Note express, 14 February 1968. "
           "https://commons.wikimedia.org/wiki/File:Doc_n%C2%B08_58_Contamination_du_b%C3%A9nitier_en_1967_%C3%A0_Tureia.pdf "
           "Supports: the Note express with its boxes for urgency, origin and addressee, and a text that goes straight to the facts")
NOTE93 = ("Delegation aux affaires strategiques, Note No. 171 DEF/DAS/SDQR/PC, 10 April 1993 (transcription). "
          "https://francegenocidetutsi.org/NoteDAS10avril1993.pdf Supports: NOTE, OBJET, 'Paris, le', serial number and "
          "office, numbered sections in a Defence Ministry note of the late period")
NOTE91 = ("Chef de l'etat-major particulier, Note a l'attention de Monsieur le President de la Republique, 22 April 1991 "
          "(National Security Archive). https://nsarchive2.gwu.edu/NSAEBB/NSAEBB461/docs/DOCUMENT%2029%20-%20French.pdf "
          "Supports: NOTE addressed by name of office, OBJET, signature by the head of the office")
TEL50 = ("French Ambassador in London, telegram Nos. 2335 to 2336, 27 June 1950 (CVCE). "
         "https://www.cvce.eu/content/publication/1999/1/1/bed730ca-d42e-479a-8175-00839b1e61a3/publishable_fr.pdf Supports: "
         "'Affaires Etrangeres - Telegramme a l'arrivee', the hours of sending and receipt, 'Reserve', the end sign ./., "
         "the surname and the distribution")
TEL90 = ("French Ambassador at Kigali, telegram TD Kigali 660, 16 October 1990 (scan). "
         "https://francegenocidetutsi.org/Martres16octobre1990.pdf Supports: TD and number, IMMEDIAT, CHIFFRE, AD DIPLOMATIE, "
         "AD MINDEFENSE PARIS, TXT, OBJET, the defence attache, the end sign and surname")
AID75 = ("Accord particulier d'assistance militaire, France and Rwanda, 18 July 1975. "
         "https://francegenocidetutsi.org/AccordParticulierAssistanceMilitaire18juillet1975.pdf Supports: the wording "
         "'placed at the disposal of' for military personnel lent abroad")
CONTROL = ("Institut de la gestion publique et du developpement economique, 'Les controleurs des depenses engagees - "
           "controleurs financiers et la direction du Budget'. https://books.openedition.org/igpde/13602 Supports: the "
           "Finance Ministry's controller seated in each ministry, his visa, and his change of title on 23 January 1956")
MINISTRY = ("'Minister of the Armed Forces (France)', Wikipedia (W). "
            "https://en.wikipedia.org/wiki/Minister_of_the_Armed_Forces_(France) Supports: the names of the ministry and "
            "their dates, 1948 to 1974")
MINISTRY_FR = ("'Liste des ministres francais de la Defense', Wikipedia (W). "
               "https://fr.wikipedia.org/wiki/Liste_des_ministres_fran%C3%A7ais_de_la_D%C3%A9fense Supports: Michel Debre's "
               "title, ministre d'Etat charge de la Defense nationale, June 1969 to 1973")
STAFF = ("'Chef d'etat-major des armees (France)', Wikipedia (W). "
         "https://fr.wikipedia.org/wiki/Chef_d%27%C3%89tat-Major_des_arm%C3%A9es_(France) Supports: the Etat-major des armees "
         "under that name from July 1962")
SGA = ("Secretariat general pour l'administration, '60 ans d'engagement' (chronology). "
       "https://prod-site-internet-minarm-admin.cloud.defense.gouv.fr/sites/default/files/sga/frise_expo_60ans.pdf Supports: "
       "the names and dates of the ministry's legal directorate from 5 April 1961")
SECRET = ("'Direction generale de la Securite exterieure', Wikipedia (W). "
          "https://fr.wikipedia.org/wiki/Direction_g%C3%A9n%C3%A9rale_de_la_S%C3%A9curit%C3%A9_ext%C3%A9rieure Supports: SDECE "
          "until the decree of 2 April 1982, DGSE after it")
QUAI = ("'Liste des ministres francais des Affaires etrangeres', Wikipedia (W). "
        "https://fr.wikipedia.org/wiki/Liste_des_ministres_fran%C3%A7ais_des_Affaires_%C3%A9trang%C3%A8res Supports: the "
        "Ministry of External Relations, 22 May 1981 to 20 March 1986")
LAW1901 = ("'Association loi de 1901', Wikipedia (W). https://fr.wikipedia.org/wiki/Loi_de_1901_sur_les_associations "
           "Supports: associations under the law of 1 July 1901")
PRESS = ("Bibliotheque nationale de France, authority record for the Delegation a l'information et a la communication de la "
         "defense. https://catalogue.bnf.fr/ark:/12148/cb13329396c Supports: SIRPA until, and DICOD from, 27 July 1998")
PRESS69 = ("Symboles et Traditions, 'Le cinema aux armees'. "
           "https://www.symboles-et-traditions.fr/wp-content/uploads/2023/08/Le-cinema-aux-armees.pdf Supports: SIRPA in being "
           "in 1969")
LEMONDE = ("'Le Monde', Wikipedia (W). https://fr.wikipedia.org/wiki/Le_Monde Supports: the newspaper, published since "
           "19 December 1944")
END = "(The paper is invented. Its form and its offices are from the sources above.)"

_COMPANY = [LETTER, REPORT61, MINISTRY, MINISTRY_FR]
_NOTE = [LETTER, NOTE91, NOTE93, MINISTRY, MINISTRY_FR, CONTROL]
SOURCES = {
    1: _COMPANY + [CONTROL, END],
    2: _COMPANY + [CONTROL, END],
    3: _NOTE + [END],
    4: [EXPRESS, MINISTRY, MINISTRY_FR, END],
    5: _COMPANY + [END],
    6: _NOTE + [END],
    7: [LETTER, NOTE91, NOTE93, STAFF, CONTROL, END],
    8: [LETTER, NOTE91, NOTE93, END],
    9: [LETTER, REPORT61, END],
    10: [TEL50, TEL90, MINISTRY, LEMONDE, END],
    20: _NOTE + ["(The firms listed in the paper and what is said of each: catalogue.FIRM_TABLE, with a source for every row.)",
                 END],
    21: [LETTER, NOTE91, NOTE93, STAFF, CONTROL, END],
    22: [LETTER, REPORT61, NOTE93, MINISTRY, MINISTRY_FR, SGA, SECRET, LAW1901, END],
    23: [LETTER, REPORT61, END],
    24: _NOTE[:-1] + [QUAI, AID75, END],
    25: [LETTER, NOTE91, NOTE93, END],
    26: [LETTER, NOTE91, NOTE93, MINISTRY, MINISTRY_FR, PRESS, PRESS69, END],
    30: _COMPANY + [END],
    31: _COMPANY + [END],
    32: [LETTER, REPORT61, END],
    33: [LETTER, REPORT61, NOTE93, MINISTRY, MINISTRY_FR, SGA, CONTROL, END],
    34: [LETTER, NOTE91, NOTE93, MINISTRY, MINISTRY_FR, END],
    35: [LETTER, REPORT61, END],
}

NOTES = """
FORM. Page images or transcriptions of French papers were found for 1961 (army report), 1990 (diplomatic telegram), 1991
(Elysee note) and 1993 (Defence Ministry note), besides the 1963-74 scans of the first report. No military or ministry
paper of 1949 to 1960 was found as an image: the 1961-63 form is projected back. The 1950 telegram is a printed
transcription. No contractor's paper was found for any year: the company's letters use the service letter of 1963. The
Note express is attested for 1968 only and is used for all three periods in paper 4. The reference numbers are invented on
the pattern serial/office; the office letters (CAB, M, P, DIR, OPS, AT, PERS, J) are invented too.

PERIOD VERSIONS. Paper 10 only. The telegram of 1950 is headed 'Affaires Etrangeres - Telegramme a l'arrivee'; that of 1990
is headed TD, place and number, with telex addresses (AD DIPLOMATIE). The day of the change is not known; 1980 is the
mod's own period line. The 1990 original is in capitals throughout; the body here is in ordinary letters for reading.

OFFICES. Ministry dates and Foreign Ministry dates rest on Wikipedia. Robert Galley was Minister of Defence and Cooperation
from December 1980 to May 1981; the two Wikipedia pages differ on the first day, so the paper keeps 'Ministere de la
Defense'. The General Staff is worded neutrally before 16 July 1962 and in the body of every paper. The legal office is
neutral before 5 April 1961 and from 29 May 1986 to 7 March 1999 (the chronology does not say who held legal affairs then).
SIRPA: search extracts of a Gendarmerie page give an order of 7 October 1969, but the page refused access; the opened source
gives the year only, so the name starts on 1 January 1970. 'Contracts Bureau', 'Security Service', 'Cabinet' and
'technical commission' are generic wordings. The Cooperation Ministry and the SGDN are not named. All ministry papers are
dated from Paris even if the capital has moved.

FACTS. The general version's Reuters correspondent is Le Monde's here, as the American and British versions use their own
papers. Its Ministry of Finance is the controller whom that ministry seats in each department. In paper 2 the director
himself writes, so the Ministry department that favoured the advance is the General Staff.

INVENTED NAMES. A. Tessonniere, P. Laubriere, H. Castagnol (Cabinet); Y. Kervadec, F. Montalbert, E. Dauzats (General
Staff); J. Peyronnaud, G. Mazerolle, B. Lescurieux (Contracts Bureau); R. Garrigoux, S. Bouteville, D. Plessard (company
operations); M. Trinquart, L. Aubrespy, C. Vandermeersch (workshops); Marsillac, Courtheze (ambassadors).

PAPERS 30 TO 35 (the company's own business). No new form and no new office. The company's 'Personnel Office' and
its 'engagement board' are generic wordings, signed with the post only. Paper 33 comes from the legal office, as paper
22 does; paper 34 from the Cabinet, as papers 6 and 24 do. The general version's Ministry of Finance is the controller
in paper 33 (see FACTS). The lines these papers share with the general version (candidates, sites, squads) keep its
wording; the company's present form and a candidate director's arm have a French reading in texts.py.

OPTIONS. Papers 20 and 22 have six options in texts.py; check_draft.py accepts five. The sixth labels are in OPTIONS_SIXTH.
"""

# The sixth option of the order and of the founding paper (only five are shown at once).
for _n, _label in OPTIONS_SIXTH.items():
    OPTIONS[_n][6] = _label[6] if isinstance(_label, dict) else _label
