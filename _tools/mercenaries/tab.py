"""The decisions tab: what its four categories are called and what every line of them says.

The lead's ruling (2026-12-22): orders in plain words. A title is an act, verb first, never a label
("Works: Barracks"). A firm is called by its name and a place by its town: no line of the tab says
"the company" or "the compound" (test_mercenaries.py, class Tab). A description is two or three
sentences in the narrator's voice, then the terms. How the game works stands in the tooltips.

Everything is written once, the British way, and read so by every country but the American family,
which gets the same line through us(): the spelling, the trades and the words of its own offices.
A line that needs more than that gives the American reading itself, as a pair (general, American).
"""
from catalogue import *
from common import *
import texts

TOWN = "[?cm_base.GetName]"

# What a firm is called in a sentence (the order of NAMES). A name with an article keeps it small:
# at the head of a sentence stands [CM_short_cap].
SHORT = ["Overseas Services", "Technical Assistance", "the Assistance Agency", "the Veterans' Association",
         "the Services Bureau", "Air Transport Services", "the Kahle Brigade", "CAT", "Transocean", "Air America",
         "Flying Tiger", "Vinnell", "MPRI", "Airwork", "WatchGuard", "KMS", "DSL", "Aigle Azur", "COFRAS", "Safair",
         "Executive Outcomes", "Levdan"]
assert len(SHORT) == len(NAMES)
choices("short", "cm_name", SHORT)
choices("short_cap", "cm_name", [name[0].upper() + name[1:] for name in SHORT])

# The tab's own swaps, on top of the spelling in texts.AMERICAN.
TRADES = [("quartermaster", "supply officer"), ("works foreman", "construction foreman"),
          ("staff officer", "personnel manager"), ("finance ministry", "Budget Bureau"),
          ("recruiting board", "hiring board"), ("pick-ups", "pickups"), ("wireless", "radio"),
          ("operating theatre", "operating room"), ("a theatre", "an operating room"), ("the theatre", "the operating room"),
          ("football", "baseball"), ("a quay", "a pier"), ("newspapermen", "reporters"), ("allowed", "authorized"),
          ("defence", "defense"), ("armour", "armor")]


def us(text):
    for old, new in TRADES:
        text = text.replace(old, new).replace(old[0].upper() + old[1:], new[0].upper() + new[1:])
    return texts.american(text)


def say(name, line):
    """A line of the tab: itself when both families read the same, otherwise a scripted text."""
    general, native = line if isinstance(line, tuple) else (line, us(line))
    return general if general == native else selector(name, [(call("fam_us"), native)], general)


def both(line, *more):
    """A line and what follows it, in both readings."""
    general, native = line if isinstance(line, tuple) else (line, us(line))
    for part in more:
        general, native = general + part, native + us(part)
    return general, native


def pick_line(name, rows, default):
    """A line chosen by the state of the firm: rows of (test, line), then the line that is left."""
    out = []
    for test, line in [*rows, ("", default)]:
        general, native = line if isinstance(line, tuple) else (line, us(line))
        if general != native:
            out.append(((call("fam_us") + " " + test).strip(), native))
        if test:
            out.append((test, general))
    general = default[0] if isinstance(default, tuple) else default
    return selector(name, out, general)


def nouns(name, var, table):
    """What a number stands for, as a sentence names it (words.py has the names the register prints)."""
    pick_line(name, [(check(f"{var} = {i}"), noun) for i, noun in seq(table)], "")


# The work of a contract (the order of JOBS).
WORK = ["an army course", "guards for the repair crews", "an escort for supply columns", "the recovery of vehicles",
        "an evacuation", "a reconnaissance", "officers for a planning term", "a detachment against insurgents",
        "relief transport", "a formation for the front", "a reserve for the front", "work that never happened"]
# What the engineers build (the order of PROGRAMS).
DESIGNS = ["standard field kit", "vehicle winch", "radio cipher", "kit for the wounded", "air delivery rig",
           "bolt-on armoured car", "flying hospital", "workshop on wheels", "single radio net", "kit for hot countries",
           "light scout car"]
DESIGN_TITLES = ["Standard Field Kit", "Vehicle Winch", "Radio Cipher", "Kit for the Wounded", "Air Delivery Rig",
                 "Bolt-On Armoured Car", "Flying Hospital", "Workshop on Wheels", "Single Radio Net",
                 "Kit for Hot Countries", "Light Scout Car"]
# The lots in store (the order of KIT).
LOTS = ["small arms", "mortars", "lorries", ("light cars", "jeeps"), "armoured cars", "armoured carriers", "tanks",
        "helicopter", "freighter", "survey aircraft", "radio sets"]
assert (len(WORK), len(DESIGNS), len(DESIGN_TITLES), len(LOTS)) == (len(JOBS), len(PROGRAMS), len(PROGRAMS), len(KIT))
nouns("tab_job", "cm_job", WORK)
nouns("tab_trial", "cm_trial", WORK)
nouns("tab_design", "cm_project", DESIGNS)
nouns("tab_design_title", "cm_project", DESIGN_TITLES)
nouns("tab_fix", "cm_fix_kit", LOTS)
nouns("tab_fix_title", "cm_fix_kit",
      [tuple(x.title() for x in lot) if isinstance(lot, tuple) else (lot.title(), us(lot).title()) for lot in LOTS])

# --- The categories -----------------------------------------------------------------------------

AFFAIRS = pick_line("tab_affairs", [
    (check("cm_phase = 1"),
     "An order is out to tender. The fee is already lying in the treasury with its name on it, and for thirty days "
     "anybody in the trade may read the terms and think of a reason to charge more."),
    (check("cm_phase = 2"),
     "Work is being done for this government by people who do not wear its uniform. That was the point of asking them."),
    ("has_country_flag = cm_quiet",
     "There is work an army would rather be asked about by nobody. We place ours through gentlemen abroad, who have an "
     "office, a telephone and no brass plate.")],
    "There is work an army cannot do, or would sooner not be seen doing. There are also people who do it for a fee and "
    "send in an invoice.")
FIRM = pick_line("tab_firm", [
    ("has_country_flag = cm_moving",
     "[CM_short_cap] is between addresses. The files are in crates, and the one anybody needs is at the bottom."),
    ("cwic_merc_based = no",
     f"{TOWN} is in other hands, and so is everything [CM_short] left there. [CM_director] is running the firm out of a "
     "suitcase."),
    (check("cm_arrears > 0"),
     "Wages are behind at [CM_short]. The staff have stopped asking the accountant when, and begun asking one another "
     "where."),
    (check("cm_exposure > 59"),
     "Too many people abroad know who pays for [CM_short]. At least two of them write for newspapers."),
    (check("cm_loyalty < 20"),
     "The staff of [CM_short] have given up volunteering for things, including work. No tender will be answered until "
     "somebody makes it up to them."),
    (check("cm_clients^num > 0"),
     "[CM_short_cap] has people out on contract. There is a map of the place on the office wall, and [CM_director] goes "
     "past it more often than he needs to.")],
    "Nobody is paying for the services of [CM_short] today. [CM_director] regards this as temporary and the wage bill as "
    "permanent.")
GROUND = pick_line("tab_ground", [
    ("has_country_flag = cm_moving",
     f"The lorries are still unloading in {TOWN}. Until they are done nothing there can be built, bought or signed for."),
    ("cwic_merc_based = no",
     "[CM_short_cap] has nowhere to put anything. It wants a new address before it wants anything else."),
    (check("cm_queue^0 > 0"),
     f"There is building going on in {TOWN}. It can be heard from the road."),
    (check("cm_level < 3"),
     f"[CM_short_cap] owns some huts, a gate and a flagpole in {TOWN}. The building crew has nothing to do and is doing it "
     "in the shade.")],
    f"[CM_short_cap] has spent real money on {TOWN}, and visitors are now shown round. The building crews have nothing in "
    "hand and are standing where they can be seen.")
SHELVES = pick_line("tab_shelves", [
    ("cwic_merc_based = no", "What [CM_short] owns is in crates, or in somebody else's hands. Nothing can be bought, "
                             "mended or drawn until it has an address."),
    (check("cm_result = 1"),
     f"The [CM_tab_design] has passed its trial. It stands in the yard in {TOWN} under a tarpaulin while people decide whose "
     "it is."),
    (check("cm_trial > 0"),
     f"The [CM_tab_design] works in the yard in {TOWN}. Whether it works anywhere else is a question for the next contract of "
     "its kind."),
    (check("cm_project > 0"),
     "The engineers have work on the bench and would rather not be asked when.")],
    "The shelves hold what was bought and what came back. The engineers have nothing on the bench, and have begun to "
    "improve things that were working.")

CATEGORIES = {
    "CM_affairs": ("Private Military Affairs", AFFAIRS),
    "CM_company": ("[CM_company]", FIRM),
    "CM_compound": (f"[CM_short_cap] in {TOWN}", GROUND),
    "CM_stores": (say("tab_stores_name", ("[CM_short_cap]: Stores and Workshops", "[CM_short_cap]: Supply and Engineering")),
                  SHELVES),
}

# --- The headings: the figures, in sentences ------------------------------------------------------

# The buildings as a sentence names them (the order of FACILITIES).
BUILDINGS = ["operations room", "barracks", "range", "workshop", "intelligence room", "operating theatre", "supply sheds",
             "motor pool", "airstrip", "security office", "mess hall", "laboratory"]


for _lane in (0, 1):
    selector(f"months_q{_lane}", [(check(f"cm_left^{_lane} < 2"), "a month")], f"[?cm_left^{_lane}|0] months")
    pick_line(f"tab_site{_lane}", [(check(f"cm_queue^{_lane} = {i}"), name) for i, name in seq(BUILDINGS)], "")

TWO = check("cm_building^1 > 2")
BUSY0, BUSY1 = check("cm_queue^0 > 0"), check("cm_queue^1 > 0")
HEAD = {
    "order": pick_line("hdr_order", [
        (check("cm_phase = 1") + " has_variable = cm_invite",
         "Offered to [?cm_invite.GetNameDef] and nobody else: §Y[CM_tab_job]§!."),
        (check("cm_phase = 1"), "Out to tender: §Y[CM_tab_job]§!."),
        (check("cm_phase = 2") + " " + check("cm_vendor > 0"), "At work for us: §Y[CM_hdr_firm]§!, [CM_tab_job]."),
        (check("cm_phase = 2") + " has_variable = cm_provider",
         "At work for us: the firm of [?cm_provider.GetNameDef], [CM_tab_job]."),
        (check("cm_phase = 2"), "At work for us: §Y[CM_tab_job]§!.")], "No order is out and no contract is running."),
    "days": selector("hdr_days", [(check("cm_phase = 1"), "[?cm_days|0] days left to sign"),
                                  (check("cm_phase = 2"), "[?cm_days|0] days of [?cm_term|0] to run")], "nothing running"),
    "money": pick_line("hdr_money", [
        (check("cm_phase > 0") + " " + check("cm_paid < 1"), "§Y$[?cm_escrow|0]M§! set aside for it, nothing paid yet."),
        (check("cm_phase > 0"), "§Y$[?cm_escrow|0]M§! set aside for it, §Y$[?cm_paid|0]M§! paid.")],
        "Nothing is set aside and nothing is owed."),
    "policy": pick_line("hdr_policy", [("has_country_flag = cm_quiet", "Our orders go out through agents.")],
                        "Our orders go out in our own name."),
    "firms": selector("hdr_firms", [(check("cm_firms_free < 1"), "No firm is free to hire"),
                                    (check("cm_firms_free < 2"), "§YOne§! firm is free to hire")],
                      "§Y[?cm_firms_free|0]§! firms are free to hire"),
    "board": selector("hdr_board", [(check("global.cm_board^num < 1"), "no tender is on the board."),
                                    (check("global.cm_board^num < 2"), "§Yone§! tender is on the board.")],
                      "§Y[?global.cm_board^num|0]§! tenders are on the board."),
    # A private corporation, class 3. President: Col. G. Bennett.
    "form": texts.either("hdr_form", [(check(f"cm_charter = {i}"), native, general) for i, (native, general) in seq([
        ("A Government corporation", "A state corporation"), ("A private corporation", "A private company"),
        ("A volunteer corps", "A corps of volunteers"), ("A veterans' association", "An association of old soldiers"),
        ("A proprietary", "A trading company, registered abroad")])], ("A company", "A company")),
    "head": selector("hdr_head", [(call("fam_us") + " OR = { " + check("cm_charter = 1") + " " + check("cm_charter = 2") +
                                   " " + check("cm_charter = 5") + " }", "President")], "Director"),
    "wages": pick_line("hdr_wages", [(check("cm_arrears > 1"), "§RWages are [?cm_arrears|0] months behind.§!"),
                                     (check("cm_arrears > 0"), "§RWages are a month behind.§!")],
                       ("Wages $[?cm_payroll|1]M a month.", "Payroll $[?cm_payroll|1]M a month.")),
    "work": selector("hdr_work", [(check("cm_clients^num < 1"), "No contract in hand."),
                                  (check("cm_clients^num < 2"), "§YOne§! contract in hand of the [?cm_slots|0] it can carry.")],
                     "§Y[?cm_clients^num|0]§! contracts in hand of the [?cm_slots|0] it can carry."),
    "crews": pick_line("hdr_crews", [
        (BUSY0 + " " + BUSY1, "At work on the §Y[CM_tab_site0]§! ([CM_months_q0]) and the §Y[CM_tab_site1]§! ([CM_months_q1])."),
        (BUSY0 + " " + TWO, "One crew is on the §Y[CM_tab_site0]§! ([CM_months_q0]). The other is idle."),
        (BUSY0, "The building crew is on the §Y[CM_tab_site0]§! ([CM_months_q0])."),
        (BUSY1, "One crew is on the §Y[CM_tab_site1]§! ([CM_months_q1]). The other is idle."),
        (TWO, "Both building crews are idle.")], "The building crew is idle."),
    "squads": pick_line("hdr_squads", [], "§Y[?cm_srole^num|0]§! squads raised of [?cm_squad_cap|0] allowed. Staff §Y[?cm_staff|0]§! of "
                                          "[?cm_staff_cap|0], §Y[?cm_ready_staff|0]§! fit for duty."),
    "vehicles": selector("hdr_vehicles", [(check("cm_machine^num < 1"), "No vehicles on the books."),
                                          (check("cm_machine^num < 2"), "§YOne§! vehicle on the books.")],
                         "§Y[?cm_machine^num|0]§! vehicles on the books."),
    "bench": pick_line("hdr_bench", [
        (check("cm_result = 1"), "The §Y[CM_tab_design]§! has passed its trial."),
        (check("cm_trial > 0"), "The §Y[CM_tab_design]§! is to be proved on §Y[CM_tab_trial]§!."),
        (check("cm_project > 0"), "On the bench: the §Y[CM_tab_design]§!, [?cm_work|0] points of work left.")],
        "Nothing is on the engineers' bench."),
}

# --- The orders a government places (the order of JOBS): title, then what the file says -------------

ORDERS = [
    ("Hire Instructors for an Army Course",
     "The army wants instructors for one course of sixty days. The last course lost eleven of its fourteen teachers "
     "to postings overseas and was finished by the cook. " + texts.BROCHURES),
    ("Hire Guards for the Repair Crews",
     "The engineers have work to do in one of our states and have been shot at twice while doing it. They will go back when "
     "somebody stands behind them with a rifle, and have said so in writing."),
    ("Hire an Escort for the Supply Columns",
     "Two columns were ambushed last month on the same road, at the same bend. The drivers have looked at the map and "
     "decline to make it three without company."),
    ("Hire a Party to Fetch Abandoned Vehicles",
     "There are guns and lorries of ours standing about in the fields, going to rust by day and to other people by night. A "
     "contractor will fetch them in for a fee and a share of whatever still runs."),
    ("Hire Aircraft to Bring People Out",
     "A list has come in of people we cannot reach. The air staff is very sorry and has no aircraft. There are firms that "
     "are not in the least sorry and have several."),
    ("Hire Scouts for Unmapped Ground",
     "The planning staff means to move across ground that its own maps leave white. The last survey is twenty years old, "
     "and since then the river has gone somewhere else."),
    ("Hire Staff Officers for a Planning Term",
     "The general staff asks for foreign planners on loan for ninety days. Its own best ones are away on courses, "
     "learning to do what is meanwhile going undone."),
    ("Hire a Detachment Against the Insurgents",
     "The district command wants sixty days of a detachment that has fought this kind of war before. Its own battalions are "
     "learning it as they go, which is the expensive way."),
    ("Hire Lorries and Aircraft for Relief",
     "The relief commissioner has eighteen days of stocks where they are needed and the rest of it on a quay. He asks for "
     "anything with wheels or wings and is no longer particular which."),
    ("Hire a Formation for the Front",
     "The front is short of infantry, and the next draft is five months from being any use to it. A hired formation would "
     "stand in the line for 180 days, under our own command, and would arrive knowing how."),
    ("Hire a Reserve for a Threatened Sector",
     "There is nobody behind one sector of the front, and the other side's patrols have begun to notice. A hired mobile "
     "formation could be there within the month and would stay for ninety days."),
    ("Commission Work That Never Happened",
     "One of the services wants something done abroad that must not lead back here. Its paper is one page long, names "
     "nobody, and asks to be burnt."),
]
assert len(ORDERS) == len(JOBS)

DECISIONS = {
    # The government's own business. The four that are aimed at another country are one line for all
    # readers: From is not certain to reach a scripted text.
    # By adjective: a country's own name can be a formal one ("The Dominion of Canada", seen 2026-12-22).
    "CM_invite": ("Offer the Tender to the [From.GetAdjective] Firm",
                  "Nobody has signed. The tender could come off the board and be offered by name to the "
                  "[From.GetAdjective] firm, which is looking for work. Its government would then know what we want done "
                  "and, by evening, so would everybody next door to it."),
    "CM_answer": ("Answer the [From.GetAdjective] Tender",
                  "The [From.GetAdjective] government has work going: [From.CM_tab_job], [?From.cm_term|0] days, "
                  "$[?From.cm_quote|0]M. Operations has already drawn the map and would now like permission to draw the map."),
    "CM_recall": ("Recall the Squad in [From.GetAdjective] Service",
                  "There are [?From.cm_days|0] days left on the [From.GetAdjective] contract. A recall brings the squad home "
                  "on the first aircraft and leaves the unpaid money behind. The report will say who broke the contract, and "
                  "it will say that we did."),
    "CM_withdraw": ("Withdraw the Tender",
                    "Thirty days is a long time for $[?cm_escrow|0]M to lie in a drawer. The finance ministry would like it "
                    "back before the accounts close, and nobody has signed."),
    "CM_terminate": ("End the Contract Early",
                     "The contract has [?cm_days|0] days to run. A letter of four lines would end it this afternoon: what "
                     "has been paid stays paid, the rest comes back, and the contractor goes home."),
    "CM_renew": ("Keep the Formation Another Term",
                 "The hired formation leaves within the month unless somebody signs. Another [?cm_term|0] days costs the "
                 "whole fee again, and its commander has let it be known that he is being asked elsewhere."),
    "CM_quiet_on": ("Place Orders Through Agents",
                    "There are people abroad who will place an order without saying whose it is. They take $3M each time, "
                    "deal only with contractors of standing, and make it a good deal worse if it ever comes out."),
    "CM_quiet_off": ("Place Orders in Our Own Name",
                     "An ambassador was asked at dinner about an agent of whom nobody had told him. He would like, he "
                     "writes, to be asked about something he can deny. Open orders are also $3M cheaper."),
    "CM_charter": ("Charter a Firm of Our Own",
                   "The legal branch has drafted a charter for a military firm that would belong to this government and "
                   "would not have to mention it: six staff, two squads and an office in "
                   "[Root.Capital.GetCapitalVictoryPointName]. It cites " + texts.PRECEDENT + " throughout, with some envy."),
    "CM_revive": ("Reopen [CM_company]",
                  "[CM_short_cap] was shut when it could no longer work. The charter stands and the stores are under seal. "
                  "[CM_director] writes that he could have the office open by Friday, having kept a key."),
    "CM_kahle": ("Raise the Kahle Brigade",
                 "The defence staff proposes a brigade of volunteers for service abroad, under the name of Hans Kahle, who "
                 "commanded one in Spain. The civilian solidarity committee carries on beside it, and has asked not to be "
                 "confused with it."),
    # The firm and its people.
    "CM_subsidy": ("Vote [CM_short] a Subsidy",
                   "[CM_director] asks the treasury for $10M. His letter is two lines long. The bank statement pinned to it "
                   "is longer, and argues better."),
    "CM_dividend": ("Take a Dividend from [CM_short]",
                    "The finance ministry has noticed that [CM_short] has money and wants $5M of it for this year's budget. "
                    "The staff had noticed too. They have been calling it the bonus fund."),
    "CM_settlement": ("Settle the Staff's Back Claims",
                      "The accountant has a drawer of claims: field bonuses, travel, family allowances, a suitcase lost in "
                      "transit. $3M would empty it. He has asked twice, and the second time he brought the drawer."),
    "CM_security": ("Order a Security Review",
                    "Two newspapermen have used the same phrase from the same closed file. Security would like to see "
                    "everybody who signed for it, one at a time, with the door shut."),
    "CM_open_register": ("Read the Register",
                         "Who is on the books of [CM_short], who is fit, which squad is where, and how every contract ended. "
                         "The last page is only names."),
    "CM_board": (("Convene the Recruiting Board", "Convene the Hiring Board"),
                 "[CM_short_cap] has [?cm_staff|0] on a staff of [?cm_staff_cap|0], and a tray of applications. The board sits "
                 "once in thirty days and puts up three names, of whom one has usually told the truth."),
    "CM_promotions": ("Convene the Promotion Board",
                      "[CM_pr1_person] has finished a tour and has asked, in writing, where he stands. Others have asked the "
                      "same thing out loud."),
    "CM_ransom": ("Buy Back [CM_lost_person]",
                  "[CM_lost_person] did not come home from his last contract. A lawyer in a third country writes that he can "
                  "be produced at a frontier post for $4M, and that his principals will not wait long for an answer."),
    "CM_discharge": ("Retire [CM_weak_person]",
                     f"There is no room left on the staff of [CM_short]. [CM_weak_person] ([CM_weak_trait]) is the weakest of "
                     f"those now in {TOWN}. He knows it, and has been very cheerful all week."),
    "CM_reform": (("Change the Form of [CM_short]", "Reorganize [CM_short]"),
                  "[CM_short_cap] pays its taxes as one kind of body and draws its stores as another. The auditors rather "
                  "admire it. They also want it to stop, and the legal branch has a paper on what a change would involve."),
    "CM_director": ("Replace [CM_director]",
                    "[CM_director] has run [CM_short] long enough to have begun calling it his. There is a list of retired "
                    "officers who would take the post, each from a different arm and each with views on the others."),
    "CM_move": (f"Move [CM_short] out of {TOWN}",
                "The quartermaster and the works foreman have been round every site the State would lease, in one car. "
                "About the car they agree. Their report is ready."),
    "CM_drill": ("Send Squad [CM_dr_call] to the Range",
                 f"Squad [CM_dr_call] ([CM_dr_role]) has done the least of anybody in {TOWN}. The chief instructor wants it "
                 "for two weeks, with ammunition, and asks that nobody tell it beforehand."),
    "CM_repair": ("Repair the Damaged [CM_tab_fix_title]",
                  "The [CM_tab_fix] came back damaged and may be had again for work and money. The foreman's estimate is "
                  "$[?cm_fix_cost|0]M. He will not be hurried on it, and he will not be beaten down."),
    "CM_rifles": ("Draw a Hundred Rifles from the Army",
                  "The ordnance branch will let [CM_short] have a hundred rifles from the reserve against a receipt. They are "
                  "older than the squad that will carry them and have been better looked after."),
    "CM_design_1": ("Keep the [CM_tab_design_title]",
                    "It has passed its trial. The head of Operations wants it for the squads of [CM_short] and for nobody "
                    "else, and has already had one painted."),
    "CM_design_2": (("License the [CM_tab_design_title] to the State", "License the [CM_tab_design_title] to the Army"),
                    "The arsenals want the drawings and the sole right to build from them. They offer no money. They offer a "
                    "start on the State's own work of the same kind, and their warmest regards."),
    "CM_design_3": ("Sell the [CM_tab_design_title] Abroad",
                    "A manufacturer abroad offers $50M for the drawings and the rights, on condition that [CM_short] never "
                    f"builds one. Nobody in {TOWN} has been offered so much for not doing something."),
}

# The standing orders on postings (the order of words.POLICY): title, how it reads as the present rule, what it means.
POSTINGS = [
    ("Post New Staff Where They Fit Best", "nobody has first call",
     "No department would have first call on anybody."),
    ("Give the Squads First Call on Staff", "the squads have first call",
     "Where somebody could serve as well in two departments, Combat would have him."),
    ("Give the Workshops First Call on Staff", "the workshops have first call",
     "Where somebody could serve as well in two departments, Engineering would have him."),
    ("Give the Office First Call on Staff", "the office has first call",
     "Where somebody could serve as well in two departments, Administration would have him."),
]
POSTING_NOW = pick_line("tab_postings", [(check(f"cm_policy = {i}"), now) for i, (_t, now, _m) in seq(POSTINGS)],
                        "nobody has first call")
POSTING_NOTE = (f"Half the staff of [CM_short] could do two jobs, and both departments have said so. The rule at present is "
                f"that {POSTING_NOW}. ")

# The three arms (the order of ARMS_OF_SQUADS): title for a new squad, title for a change of trade, the note.
RAISE = check("cm_srole^num < cm_squad_cap")
SQUADS_TAB = [
    ("Raise an Infantry Squad", "Retrain a Squad as Infantry",
     "Most of what comes over the board is guarding, escorting and standing in a line. Operations would like another squad "
     "that can do all three."),
    ("Raise an Armoured or Air Squad", "Retrain a Squad for Armour or Air",
     f"Armour and aircraft bring better contracts and larger repair bills. There is now somewhere in {TOWN} to keep them, and "
     "Operations has begun leaving brochures about."),
    ("Raise a Training or Service Squad", "Retrain a Squad for Service Work",
     "Courses, recovery and relief are the steadiest work in the trade and the least talked about. Operations proposes a "
     "squad that does not mind."),
]
SQUAD_TERMS = ("\\n\\n[?cm_srole^num|0] squads raised of [?cm_squad_cap|0] allowed. A new one costs $5M; when there is room for no "
               "more, a squad can change its trade for $3M.")

# --- What is built (the order of FACILITIES) -------------------------------------------------------
# Title and note while the building is small (levels 0 to 2, or 0 for one not yet built), title and
# note afterwards, and what a level is worth. A building nobody has at first turns on level 0.
WORKS = [
    ("Add an Operations Room", "Enlarge the Operations Room",
     f"The duty officer in {TOWN} sleeps beside the telephone, because there is one telephone. Operations asks for rooms, "
     "lines and a second map table.",
     "Operations has a room, a map table and four telephones, and can hear the wages being discussed through the wall. It "
     "asks for more room and a better wall.",
     "Each level lets [CM_short] carry one more contract at a time, up to four, and rise one class. Level 3 brings a second "
     "building crew."),
    ("Build More Barracks Huts", "Build a Barracks Block",
     f"Replacements for the squads are sleeping in the lecture hut in {TOWN}, which has done wonders for attendance at "
     "lectures. The staff officer would like four more huts before the next intake.",
     "The huts are full, and the last intake was shown to where the lecture hut used to be. The staff officer has stopped "
     "asking for huts and begun asking for brick.",
     "Squads at home come back to strength sooner."),
    ("Lay Out a Proper Range", "Extend the Range",
     "The range takes one section at a time and the assault course is a ditch. The chief instructor asks for a second ditch, "
     "and for several things more ambitious.",
     "The squads now know every target on the range by name. The chief instructor asks for more ground, and for targets they "
     "have not met.",
     "A squad sent to the range gains more from it."),
    ("Roof the Workshop", "Enlarge the Workshop",
     "The fitters work under a tarpaulin, which leaks, over a pit, which fills. The foreman asks for a roof, a pump and a "
     "lathe, in that order.",
     "The foreman has his roof and his lathe, and a queue that goes out of the door. He asks for a second bay before the "
     "queue starts mending things for itself.",
     "Engineering work is finished sooner."),
    ("Fit Out an Intelligence Room", "Enlarge the Intelligence Room",
     "The map room holds what the last client left behind. The intelligence officer wants a door that locks, and a clerk who "
     "reads the foreign press for something other than the football.",
     "The intelligence officer has a lock and a clerk, and finds that there is now more to know than there is shelf to put it "
     "on.",
     "Better odds on every contract."),
    (("Build an Operating Theatre", "Build an Operating Room"), "Add a Hospital Ward",
     f"The sick bay in {TOWN} has four beds and no operating table. The medical officer asks for a theatre before the next "
     "contract goes out. It was in the last report too.",
     "The theatre is in use. The beds are still the same four. The medical officer asks for a ward and for nurses to run it.",
     "Fewer wounded on every contract. From level 3 the wounded return to duty sooner."),
    ("Put Up Supply Sheds", "Extend the Supply Sheds",
     "What a contract needs is bought in the week it is signed, at whatever the dealer thinks the week is worth. The "
     "quartermaster asks for sheds, so that he can buy when nobody is looking.",
     "The sheds are full of things that were bought cheaply. The quartermaster has found some more things that are cheap.",
     "From level 2 every contract costs [CM_short] $1M less."),
    ("Pave a Motor Pool", "Extend the Motor Pool",
     "Vehicles stand where they stopped and are mended where they stand. The transport officer asks for hard ground, a ramp "
     "and a fuel point. He has given up asking for drivers who can park.",
     "The motor pool is full and the overflow is back on the grass. The transport officer asks for more concrete.",
     "Armoured vehicles can be bought and an armoured squad raised. Less equipment is lost on contract. From level 2 repairs "
     "cost $1M less."),
    ("Clear an Airstrip", "Lengthen the Airstrip",
     "Any aircraft [CM_short] bought would have to live on somebody else's airfield at somebody else's rates. The air staff "
     "asks for a strip, a hangar and a wireless room.",
     "The strip will take what flies from it now, in dry weather, with a good pilot. The air staff would like to stop "
     "depending on all three at once.",
     "Aircraft can be bought and an aviation squad raised."),
    ("Open a Security Office", "Enlarge the Security Office",
     f"Visitors to {TOWN} sign a book at the gate, and nobody reads it. Last month it was signed by a Mr. Smith four times, "
     "in four hands. The security officer asks for an office and a safe.",
     "The security officer now reads the book at the gate, the outgoing post and most of the incoming. He asks for an "
     "assistant, for the telephones.",
     "Less risk of exposure on every contract. From level 2 a recruit who fails his examination does no harm."),
    ("Build a Mess Hall", "Enlarge the Mess Hall",
     f"The cookhouse in {TOWN} feeds everybody in three sittings and pleases none of them. The bar across the road does "
     "better, and it is there, the staff officer reports, that the contracts are discussed.",
     "The mess has a floor, a piano and a waiting list. The staff officer asks for a second room, for people who dislike the "
     "piano.",
     "Morale rises faster. Squads at home lose fatigue faster."),
    ("Fit Out a Laboratory", "Enlarge the Laboratory",
     "The drawing office is a table in the workshop. The engineers will not put their names to a prototype until it has a "
     "room, a lock and chairs.",
     "The engineers have a laboratory and have filled it. What they now want to build does not go through the door.",
     "Prototypes can be put in hand at class 5. All engineering work is finished sooner."),
]
assert len(WORKS) == len(FACILITIES)
# A new firm has the first seven at level 1 and none of the rest (cwic_merc_setup).
FOUNDED = 7


def work_terms(i):
    wait = selector(f"wait{i}", [(check(f"cm_building^{i} < 1"), "a month")], f"[?cm_bnext^{i}|0] months")
    return (f"\\n\\nLevel [?cm_building^{i}|0] of 5. The next costs [CM_short] $[?cm_bcost^{i}|0]M and takes {wait}.")


# --- What is bought (the order of KIT): title, what the file says, who asks for it --------------------
STORES = [
    ("Buy Small Arms for One Squad",
     "Rifles, machine carbines and pistols for one squad, and enough ammunition to find out who has used one before.",
     "Clients ask for them on training courses and in the line."),
    ("Buy Mortars and Machine Guns",
     "Mortars, medium machine guns and a rocket launcher, in crates, with spares and a great deal of grease.",
     "No client asks for them. A squad that has them keeps ground it would otherwise describe as lost."),
    ("Buy Six Lorries",
     "Six three-ton lorries from a government sale, each with the last driver's opinion of it scratched inside the door.",
     "Clients ask for them to escort convoys."),
    (("Buy Light Cars and Pick-ups", "Buy Jeeps and Pickups"),
     ("Light cars and pick-ups for reliefs and patrols. They will go anywhere, and by the look of them have been.",
      "Jeeps and pickups for reliefs and patrols. They will go anywhere, and by the look of them have been."),
     "Clients with a site to guard ask for them."),
    ("Buy Armoured Cars",
     "Wheeled armoured cars, second-hand, from a dealer who asks no questions and would take it kindly if we asked none "
     "either.",
     "Recovery parties take them as escort."),
    ("Buy Armoured Carriers",
     "Carriers that take a section under armour at the speed of the slowest of them, which is always the same one.",
     "Clients with an insurgency on their hands ask for them."),
    ("Buy a Section of Tanks",
     "Three tanks and a recovery vehicle, from a government that is re-equipping. It is the recovery vehicle that shows "
     "wear.",
     "Clients with a front giving way ask for them."),
    ("Buy a Helicopter",
     f"One utility helicopter with its tools, a spare set of blades and a manual in a language nobody in {TOWN} reads.",
     "Clients with people to bring out ask for it."),
    ("Buy a Twin-Engined Freighter",
     "One twin-engined freighter on the civil register, where it is put down as carrying flowers.",
     "Relief commissioners ask for it."),
    ("Buy a Survey Aircraft",
     "One light aircraft with a hatch in the floor. The hatch is for a camera, and the papers say so twice.",
     "Clients who want ground looked at ask for it."),
    ("Buy Radio Sets",
     "Manpack and vehicle sets, with a charging engine that can be heard a good deal further off than the sets can.",
     "Clients who want staff advisers ask for them, and so does anybody whose work is not to be traced."),
]
assert len(STORES) == len(KIT)
STORE_TERMS = "\\n\\nIn store: [?cm_gear^{i}|0] fit for issue, [?cm_damage^{i}|0] damaged. A lot costs [CM_short] ${price}M."

# --- What the engineers propose (the order of PROGRAMS): title, note, what it is worth ------------------
BENCH = [
    (("Standardise the Field Kit", "Standardize the Field Kit"),
     "No two squads pack alike, and each is sure that the other is wrong. The engineers propose one list, one pack and one "
     "way of loading a vehicle, and expect to be disliked by everybody equally.",
     "Better odds on every contract."),
    ("Fit Winches to the Vehicles",
     "A vehicle that bogs is left where it stopped, and next week it belongs to somebody else. The engineers propose a winch "
     "on every third one and a drill for using it.",
     "Less equipment is lost on contract."),
    ("Put the Radios in Cipher",
     "The squads report in clear, over sets that anybody can buy and several people have. The engineers propose a cipher "
     "attachment and a rule about shouting instead.",
     "Less risk of exposure on every contract."),
    ("Design a Kit for the Wounded",
     "A casualty waits for the medical officer to reach him. The engineers and the medical officer propose a kit that "
     "whoever is nearest can use, with the instructions in pictures.",
     "Fewer wounded on every contract."),
    ("Rig Supplies for Air Delivery",
     "What a squad needs goes out by road and arrives when the road allows. The engineers propose nets, slings and pallets, "
     "and leaving the road to its own devices.",
     "Every contract costs [CM_short] $1M less."),
    ("Build a Bolt-On Armoured Car",
     "An armoured car on a commercial chassis, with plates that bolt on in the field. The laboratory wants it proved on a "
     "convoy before it is shown to anybody, and before anybody asks about the bolts.",
     "If it is kept: better odds on convoy protection."),
    ("Build a Hospital That Flies",
     "A field hospital that goes forward by helicopter in six loads. The medical officer wants it proved on an evacuation, "
     "and wants to know which load the surgeon is.",
     "If it is kept: fewer wounded on every contract."),
    ("Build a Workshop on Wheels",
     "A lorry that carries its own workshop and its own fuel, and can therefore mend the lorry in front. The quartermaster "
     "wants it proved on a relief contract.",
     "If it is kept: every contract costs [CM_short] less."),
    ("Build One Radio Net",
     "One set of radios from the squad to headquarters, all speaking to one another. The intelligence officer wants it "
     "proved on a reconnaissance, and mentions that this has been tried.",
     "If it is kept: better odds on every contract."),
    ("Make Up a Kit for Hot Countries",
     "Clothing, rations and medicines for hot, wet places, to replace the present issue, which was designed for Norway. The "
     "medical officer wants it proved against insurgents.",
     "If it is kept: squads come home less tired."),
    ("Build a Light Scout Car",
     "A scout car that two fitters can strip in a morning and, the laboratory is confident, put together again by night. It "
     "is to be proved on a recovery contract.",
     "If it is kept: better odds on equipment recovery."),
]
assert len(BENCH) == len(PROGRAMS)
BENCH_TERMS = [f"\\n\\nIt costs [CM_short] $6M and takes the engineers in {TOWN} some months.",
               "\\n\\nIt costs [CM_short] $35M and about a year. A contract of the kind named then proves it, and after that "
               "somebody has to decide who keeps it."]

# --- Tooltips: the effect and the condition, short and plain ------------------------------------------

PAID = "§R${n}M§!, paid by [CM_short]."
TIPS = {
    "CM_order_tt": "Opens the order. Nothing is paid until a contractor is chosen.",
    "CM_invite_tt": "Closes the tender to every firm but that of [From.GetNameDef]. Its government is told.",
    "CM_withdraw_tt": "Closes the tender. §G$[?cm_escrow|0]M§! returns to the treasury.",
    "CM_terminate_tt": "Ends the contract today. §G$[?cm_escrow|0]M§! returns to the treasury.",
    "CM_renew_days_tt": "The contract has 30 days or fewer to run.",
    "CM_renew_tt": "[?cm_term|0] more days for §R$[?cm_quote|0]M§!.",
    "CM_quiet_on_tt": "Later orders are §Ydiscreet§!: fee +$3M, contractor's standing 20 or more, risk of exposure +6.",
    "CM_quiet_off_tt": "Later orders are §Ypublic§!.",
    "CM_charter_pp_tt": "§Y25§! political power and more than $25M (§Y50§! political power where the national economy is "
                        "switched off), and the capital in our hands.",
    "CM_charter_tt": "Opens the founding papers. Political power and money are spent on signature.",
    "CM_revive_tt": "[CM_short_cap] works again.",
    "CM_answer_slot_tt": "[CM_short_cap] can carry another contract ([?cm_clients^num|0] of [?cm_slots|0] in hand).",
    "CM_answer_loyal_tt": "Loyalty is 20 or more.",
    "CM_answer_tt": "Operations draws up a plan for approval.",
    "CM_recall_tt": "Ends the contract with [From.GetNameDef] today. The unpaid §R$[?From.cm_escrow|0]M§! stays "
                    "with the client.",
    "CM_subsidy_tt": "§G$10M§! to [CM_short].",
    "CM_dividend_tt": "§G$5M§! to the treasury, paid by [CM_short]. Loyalty §R-6§!.",
    "CM_funds_tt": "[CM_short_cap] holds ${n}M or more.",
    "CM_settlement_tt": "§R$3M§!, paid by [CM_short]. Loyalty §G+10§!, morale §G+5§!.",
    "CM_exposure10_tt": "Exposure is 10 or more.",
    "CM_security_tt": "Exposure §G-10§!.",
    "CM_engage_tt": "The fee is set aside in full and a quarter is paid today. Work starts at once.",
    "CM_tender_tt": "The fee is set aside in full for 30 days. It returns if no contractor signs.",
    "CM_own_tt": "The order goes to [CM_short]. Its staff draws up a plan.",
    "CM_found_cost_tt": "§R$25M§! and §R25§! political power. The doors open in [?cm_site.GetName] with $20M, "
                        "six staff and two squads.",
    "CM_named_tt": "The reserved tender can be answered under the decisions of [CM_short].",
    "days_bar": "A tender stays on the board 30 days. A contract runs its full term. A formation in the field can "
                "be renewed in its last 30 days.",
    "rep_bar": "Standing with foreign governments. It rises with each contract completed and falls with each "
               "failure. Discreet orders need 20, covert work 30.",
    "loyalty_bar": "The staff's trust in the government. Below 20 no tender can be answered. An unpaid month "
                   "or a dividend lowers it.",
    "morale_bar": "The state of the staff. Casualties and failures lower it. Pay on time and good quarters raise it.",
    "exposure_bar": "How much is known abroad of the government's part. Each leak adds 15. From 60, a further leak "
                    "becomes a public affair.",
    "CM_based_tt": "[CM_short_cap] has its headquarters and is not on the move.",
    "CM_board_tt": "Opens the board's recommendations. Nothing is paid until somebody is taken on.",
    "CM_hire_tt": "§R$[?cm_tuition|0]M§!, paid by [CM_short]. He joins the staff.",
    "CM_hire_exam_tt": "A candidate marked for examination is ready for work in two months.",
    "CM_promotions_tt": "Opens the board's recommendations. Nothing is paid until a step is given.",
    "CM_promote_tt": PAID.format(n=2) + " One grade higher in the department he serves.",
    "CM_ransom_tt": PAID.format(n=4) + " He is fit for duty in two months.",
    "CM_discharge_tt": "He leaves the staff. His place is free.",
    "CM_postings_tt": "Every free member of staff is posted again under the new rule.",
    "CM_reform_tt": "Opens the legal branch's paper. Nothing is paid until a form is chosen.",
    "CM_reform_cost_tt": PAID.format(n=8) + " Loyalty §R-10§!. No further change for 365 days.",
    "CM_director_tt": "Opens the list of candidates. Nothing is paid until one is appointed.",
    "CM_appoint_tt": PAID.format(n=3) + " Loyalty §G+4§!. The department he comes from gains, the "
                     "present director's loses.",
    "CM_move_tt": "Opens the survey of sites. Nothing is paid until a site is chosen.",
    "CM_move_cost_tt": PAID.format(n=5) + " For 30 days nothing can be built, bought or signed.",
    "CM_build_tt": "§R$[?cm_bcost^{i}|0]M§!, paid by [CM_short]. Level [?cm_bnext^{i}|0] is ready in "
                   "[CM_wait{i}].",
    "CM_squad_plan_tt": "Opens the proposal of Operations. Nothing is paid until a trade is chosen.",
    "CM_squad_tt": "The squad is raised or changes its trade, as proposed.",
    "CM_drill_tt": PAID.format(n=2) + " Experience §G+[?cm_drill_gain|0]§!, fatigue §R+20§!.",
    "CM_buy_tt": "§R${price}M§!, paid by [CM_short]. One more lot fit for issue.",
    "CM_repair_tt": "§R$[?cm_fix_cost|0]M§!, paid by [CM_short]. The lot is fit for issue again.",
    "CM_rifles_tt": "§R100§! infantry equipment from the army's stocks. One more lot of small arms.",
    "CM_rifles_stock_tt": "The army holds 100 infantry equipment.",
    "CM_fund_tt": "§R${fee}M§!, paid by [CM_short]. The engineers begin work.",
    "CM_design_1_tt": "The squads of [CM_short] have the benefit of the design from today.",
    "CM_design_2_tt": "The State's research of this kind gains a bonus of 25%, once. [CM_short_cap] gives up the design.",
    "CM_design_3_tt": "§G$50M§! to [CM_short], which gives up the design.",
    "CM_board_later_tt": "The three courses stay open among the decisions of [CM_short].",
}
# What each form of company changes (the order of CHARTERS).
FORMS = [
    "Loyalty rises faster. Risk of exposure §R+10§! on every contract.",
    "Every contract costs the firm §G$1M§! less. An unpaid month costs more loyalty.",
    "Training costs half. Works only for governments of our own kind, our allies and ourselves.",
    "The founders are more experienced. Training costs half and the wage bill is 15% lower.",
    "Risk of exposure §G-10§! on every contract.",
]
