"""Position is the save id, starting at one. Only append to published tables."""
CHARTERS = [
    "State Defense Corporation", "Private Military Company", "International Volunteer Corps",
    "Veterans' Association", "Intelligence Front",
]
# The plain titles of a company with no real namesake (OWN_NAMES below adds the real ones).
NAMES = ["Overseas Services Corporation", "Technical Assistance Company", "Military Assistance Agency",
         "Veterans' Service Association", "International Services Bureau", "Air Transport Services Company",
         "Kahle Brigade"]
# Directors of a company whose sponsor has no name list of its own. The others: directors() below.
DIRECTORS = ["Col. M. Fournier", "Brig. A. Mensah", "Col. L. Navarro",
             "Col. I. Petrov", "Maj. W. Shah", "Col. G. Bennett"]
FACILITIES = [
    ("Command", "Expands concurrent contract slots; adds a second construction crew at Level III."),
    ("Barracks", "Raises personnel capacity and strengthens monthly squad replacements."),
    ("Training Grounds", "Veteran instructors accelerate squad training and cross-training."),
    ("Workshop", "Speeds up vehicle repairs and engineering development work."),
    ("Intelligence", "Improves reconnaissance planning and lowers operational exposure."),
    ("Field Hospital", "Accelerates casualty recovery and lowers mission injury risk."),
    ("Supply Depot", "Cuts deployment overhead and streamlines theater logistics."),
    ("Motor Pool", "Improves vehicle turnaround and unlocks armored inventory."),
    ("Air Operations", "Unlocks aviation assets and improves emergency extraction."),
    ("Security Office", "Vets incoming recruits and limits diplomatic exposure."),
    ("Mess Hall", "Improves compound morale and accelerates fatigue recovery."),
    ("Development Lab", "Unlocks experimental prototype programs at Company Level V."),
]
DEPTS = ["Combat", "Engineering", "Intelligence", "Medical", "Logistics", "Administration"]
TRAITS = ["Field Instructor", "Field Improviser", "Area Specialist", "Trauma Surgeon", "Quartermaster", "Operations Chief"]
# Stable zero-based slots, shared by the squad register, deployment file and reports.
CALLSIGNS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot", "Golf", "Hotel",
             "India", "Juliett", "Kilo", "Lima", "Mike", "November", "Oscar", "Papa"]
SQUADS = ["Light Infantry", "Professional Infantry", "Mobile Infantry", "Armored Detachment",
          "Reconnaissance", "Military Advisers", "Combat Engineers", "Aviation Detachment",
          "Medical Detachment", "Special Operations"]
# Commodity or serviceable asset lot, in millions. A returned damaged lot needs repairs.
KIT = [("Infantry Small Arms", 1), ("Heavy Weapons Kits", 2), ("Transport Trucks", 3), ("Utility Vehicles", 3),
       ("Armored Cars", 5), ("Armored Carriers", 7), ("Tank Section", 12),
       ("Utility Helicopter", 10), ("Transport Aircraft", 14), ("Recon Aircraft", 9),
       ("Field Radios", 2)]
# Title, days, millions, threat, preferred squad, recommended kit, brief
JOBS = [
    ("Military Training", 60, 8, 15, 6, 1, "Run an officer and NCO instruction cycle; the client gains army experience."),
    ("Infrastructure Security", 45, 7, 24, 1, 4, "Guard key sites and work crews to accelerate state infrastructure repairs."),
    ("Convoy Protection", 45, 8, 32, 3, 3, "Escort military and commercial columns to ease theater supply strain."),
    ("Equipment Recovery", 30, 9, 38, 7, 5, "Salvage abandoned military vehicles; the contractor retains recovered gear."),
    ("Personnel Evacuation", 21, 8, 40, 9, 8, "Extract stranded personnel from contested areas; survivors may enlist."),
    ("Reconnaissance", 14, 6, 32, 5, 10, "Conduct forward area reconnaissance to improve follow-on contract odds."),
    ("Military Advisers", 90, 14, 25, 6, 11, "Attach veteran staff officers to the client's headquarters for planning."),
    ("Counterinsurgency", 60, 15, 52, 2, 6, "Support an active internal security campaign against insurgent forces."),
    ("Humanitarian Logistics", 28, 6, 16, 9, 9, "Deliver emergency relief cargo to bolster public confidence and stability."),
    ("Foreign Combat Service", 180, 36, 60, 2, 1, "Field a contract combat formation under the client's operational command."),
    ("Emergency Defense", 90, 24, 55, 4, 7, "Deploy an armored rapid-reaction force to stabilize a threatened front."),
    ("Covert Sponsorship", 42, 20, 68, 10, 11, "Execute a deniable black contract; exposure implicates the sponsor state."),
]
# Program, technology gate, national category, test mission, company capability
PROGRAMS = [
    ("Standardized Field Kit", "tech_support", "", 0, "Raises baseline mission readiness"),
    ("Field Recovery Winches", "tech_logistics_company", "", 0, "Reduces equipment loss rates"),
    ("Encrypted Manpack Radios", "ww_pc", "", 0, "Lowers operational exposure risk"),
    ("Forward Trauma Kits", "tech_support", "", 0, "Reduces mission casualty risk"),
    ("Airmobile Supply Rigging", "early_helicopter", "", 0, "Lowers mission deployment costs"),
    ("Modular Armored Car", "tech_logistics_company3", "motorized_equipment", 3, "Improves convoy escort odds"),
    ("Air-Mobile Field Hospital", "utility_helicopter_1", "helicopter_utility", 5, "Cuts evacuation casualty risk"),
    ("Expeditionary Support Truck", "tech_logistics_company2", "support_logistics", 9, "Reduces operational overhead"),
    ("Tactical Comms Suite", "ww_pc", "electronics", 6, "Improves recon and intel odds"),
    ("Tropical Endurance Kit", "tech_support", "support_tech", 8, "Reduces post-mission fatigue"),
    ("Light Recon Vehicle", "tech_logistics_company3", "armor_light", 4, "Improves salvage mission odds"),
]
# Independent registry. Slots 1–3 have no historical identity.
GRADES = ["Militia", "Light", "Mobile", "Professional"]
FIRST = ["André", "Pierre", "Marcel", "Luc", "Jacques", "Henri", "Jean", "Georges",
         "Joseph", "Michel", "Louis", "Marc", "René", "Maurice", "Émile", "Paul"]
LAST = ["Lambert", "Delorme", "Benoît", "Laurent", "Vincent", "Martin", "Fournier", "Mercier",
        "Roux", "Renard", "Bertrand", "Dubois", "Blanc", "Girard", "Morel", "Perrin"]
# First and last names stay within their language pool.
POOLS = [
    ("FRA", FIRST, LAST),
    ("ENG", "Alan George Charles Peter David John James Arthur Hugh Ian Eric William Robert Thomas Philip Edward".split(),
     "Smith Bennett Taylor Carter Phillips Ward Grant Baker Miller Lewis Price Mills Turner Walker Hughes Reed".split()),
    ("MEX", "Luis Juan Felipe Antonio Manuel Raúl Roberto Carlos Ricardo José Fernando Pablo Miguel Pedro Diego Ángel".split(),
     "Pérez Rojas García López Ramos Gómez Ortega Alonso Vargas Molina Martín Ruiz Reyes Díaz Castro Torres".split()),
    ("RAJ", "Raj Vijay Ajay Arjun Ashok Sunil Anand Mohan Amar Vinay Ravi Sanjay Vikram Arun Anil Deepak".split(),
     "Singh Kapoor Sharma Patel Das Rao Bose Prasad Gupta Joshi Mehta Shah Kumar Verma Yadav Mishra".split()),
    ("SOV", "Ivan Alexei Igor Yuri Leonid Sergei Andrei Vladimir Kirill Pavel Anton Viktor Dmitri Piotr Roman Mikhail".split(),
     "Kuznetsov Volkov Smirnov Petrov Orlov Romanov Baranov Pavlov Sokolov Ivanov Fedorov Popov Kozlov Vasiliev Morozov Lebedev".split()),
    ("GHA", "Kofi Kwame Kwesi Yaw Kojo Kwaku John Emmanuel Kwabena Samuel Joseph Francis George Ebo Benjamin Isaac".split(),
     "Mensah Osei Boateng Addo Owusu Appiah Agyeman Arthur Asare Ofori Darko Badu Antwi Amoah Tetteh Sarpong".split()),
    ("KOR", "Jun Min Seong Chan Dae Ho Jin Yong Tae Hyeon Seok Dong Jae Woo Yeong Sang".split(),
     "Kim Park Lee Choi Jeong Kang Cho Yun Jang Lim Shin Kwon Han Oh Seo Bae".split()),
    ("USA", "Robert James William Richard Donald Harold Raymond Walter Frank Earl Leonard Howard Carl Ralph Warren Eugene".split(),
     "Hollis Kincaid Brandt Sutter Mackey Pruitt Lindqvist Novak Dwyer Rourke Tolliver Haskell Beckett Maddox Ferris Conley".split()),
    ("PRC", "Guoqiang Jianguo Weimin Zhiyuan Dehua Yongfu Shaoqing Baoshan Changlin Fusheng Hongwei Jingming Kaiyuan Liangcai Mingde Ruilin".split(),
     "Wang Li Zhang Liu Chen Yang Zhao Huang Zhou Wu Xu Sun Hu Zhu Gao Lin".split()),
]
# Pools whose family name is written first.
FAMILY_FIRST = ("KOR", "PRC")
# The pool a sponsor's founding staff and director come from. A country not listed draws from every pool.
HOME = {"FRA": 1, "ENG": 2, "MEX": 3, "RAJ": 4, "SOV": 5, "GHA": 6, "KOR": 7, "USA": 8, "PRC": 9}


def full_name(pool, given, family):
    """A name in its own order."""
    return f"{family} {given}" if POOLS[pool - 1][0] in FAMILY_FIRST else f"{given} {family}"


def director_names(pool):
    """Six directors for a pool, from the far end of its lists so few match the founding staff."""
    _, given, family = POOLS[pool - 1]
    return [full_name(pool, given[15 - i], family[8 + i]) for i in range(6)]


# --- Documents --------------------------------------------------------------------------------
# The paper a country's offices write on (texts.py). A country in no list reads the general form.
# A tag joins a list only when OFFICES in texts.py names its ministries: until then its papers
# would speak of another country's offices.
FAMILIES = {"us": ["USA"], "uk": ["ENG"], "fr": ["FRA"], "sov": ["SOV"]}
# The three ages of paperwork. Conditions as the game reads them.
PERIODS = {"a": "date < 1960.1.1", "b": "date > 1959.12.31 date < 1980.1.1", "c": "date > 1979.12.31"}


# --- Firms for hire ---------------------------------------------------------------------------
# Position is the save id. Slots 4 to 8 are named in hand-kept scripts (the Katanga, Congo and
# Saudi cases, cwic_merc_unlock_company): keep them where they are and only append.
#   name     one name, or [(last day of the name, name), ..., (None, last name)]
#   home     the country it answers to (never hired by that country's enemies), or None
#   opens    first day on the hire list (None: from the start of the game)
#   closes   last day (None: to the end)
#   extra    a further condition on the world, as the game reads it
#   only     the one client it serves, or None
#   power    what it adds to the odds of the work (a design value)
#   takes    the kinds of work it accepts (numbers of JOBS)
#   known    the kinds it is known for (better odds)
#   line     what the contracts branch says of it, or [(last day, line), ..., (None, line)]
#   source   where the dates and the work come from; (W) marks what rests on Wikipedia alone
def firm(name, home, opens, closes, power, takes, known, line, source, extra="", only=None):
    return dict(name=name, home=home, opens=opens, closes=closes, power=power, takes=takes, known=known,
                line=line, source=source, extra=extra, only=only)


FIRM_TABLE = [
    firm("Civil Air Transport", "USA", None, "1959.3.25", 26, (5, 6, 9), (9,),
         [("1950.8.22", "General Chennault's and Mr. Willauer's airline, formed in China in 1946 on a relief "
           "contract. Flies supplies for the Nationalists."),
          ("1954.3.12", "General Chennault's airline, American-owned since August 1950. Freight, supply drops and "
           "evacuation across the Far East."),
          ("1958.7.27", "General Chennault's airline. In 1954 its pilots flew French transports over Dien Bien Phu, "
           "but not before a contract was signed."),
          (None, "Founded by General Chennault. In 1954 its pilots flew French transports over Dien Bien Phu, but "
           "not before a contract was signed.")],
         ["CIA, 'CIA Acquires CAT', 24 August 2015. https://www.cia.gov/stories/story/cia-acquires-cat Supports: "
          "Chennault, 1946, the purchase of 23 August 1950",
          "W. M. Leary, 'CIA Air Operations in Laos, 1955-1974', Studies in Intelligence, Winter 1999-2000. "
          "https://www.cia.gov/resources/csi/static/CIA-Air-Ops-Laos.pdf Supports: 'Air America--the name changed on "
          "26 March 1959'",
          "FRUS 1952-54 vol. XIII part 1, doc. 579. https://history.state.gov/historicaldocuments/frus1952-54v13p1/d579 "
          "Supports: CAT crews withheld until a contract was signed, February 1954",
          "Civil Air Transport, Wikipedia (W). https://en.wikipedia.org/wiki/Civil_Air_Transport Supports: Willauer "
          "and the relief contract of 25 October 1946; the contract of 3 March 1954 for 24 pilots",
          "Claire Lee Chennault, Wikipedia (W). https://en.wikipedia.org/wiki/Claire_Lee_Chennault Supports: his death "
          "on 27 July 1958"]),
    firm([("1956.12.31", "Airwork Limited"), ("1979.12.31", "Airwork Services Limited"), (None, "Airwork Limited")],
         "ENG", None, "1993.10.31", 24,
         (1, 4, 7, 8), (1, 4),
         [("1959.2.28", "Runs flying schools for the Royal Air Force. Kept a training mission at Taif for the "
           "Saudi government from 1947 to 1949."),
          ("1965.12.20", "Runs flying schools for the Royal Air Force. Has serviced the Sultan of Oman's aircraft "
           "since March 1959."),
          ("1973.12.31", "Flying schools for the Royal Air Force, the Sultan of Oman's aircraft since 1959, and "
           "training for the Saudi air defence scheme of 1965."),
          (None, "Flying schools for the Royal Air Force and the Sultan of Oman's aircraft since 1959. Trained the "
           "Saudi air force from 1966 to 1973.")],
         ["Airwork Services, Wikipedia (W). https://en.wikipedia.org/wiki/Airwork_Services Supports: the company "
          "dates of 1928, 1936, January 1957, January 1980 (the old name again) and November 1993; the Taif mission "
          "of 1947-49; Hurn 1952; Oman from March 1959; Saudi training 1966-73",
          "RAF Museum, 'The Formation of the Omani Air Force' (archived copy). "
          "https://web.archive.org/web/2022/https://www.rafmuseum.org.uk/research/online-exhibitions/an-enduring-relationship-a-history/the-formation-of-the-omani-air-force/ "
          "Supports: the force formed on 1 March 1959, with Airwork to maintain its aircraft",
          "Hansard, House of Commons, 21 December 1965, 'Saudi Arabia (Order for Air Defence System)'. "
          "https://api.parliament.uk/historic-hansard/commons/1965/dec/21/saudi-arabia-order-for-air-defence-system "
          "Supports: Airwork named in the Saudi air defence consortium"]),
    firm("Transocean Air Lines", "USA", None, "1960.1.6", 18, (1, 5, 9), (5,),
         [("1953.1.1", "Mr. Orvis Nelson's line at Oakland, called the biggest contract carrier in the world. "
           "Started an airline for Pakistan in 1948."),
          (None, "Mr. Orvis Nelson's line at Oakland. Flew the Korean airlift. Holds a share of Air Jordan and helps "
           "to manage Iranian Airways.")],
         ["'Aviation: Flying Handyman', Time, 22 November 1948. "
          "https://content.time.com/time/subscriber/article/0,33009,853525,00.html Supports: 'biggest contract carrier "
          "in the world', the airline started for Pakistan, Berlin airlift overhauls",
          "Transocean Air Lines, Wikipedia (W). https://en.wikipedia.org/wiki/Transocean_Air_Lines Supports: the "
          "dates of 1946 and 6 January 1960, the Korean airlift, Air Jordan, the contract to help manage Iranian Airways",
          "'End of a Golden Age', Transocean Air Lines alumni (TALOA). https://www.taloa.org/end-of-a-golden-age "
          "Supports: the payrolls missed after August 1959",
          "'Pakistan', Transocean Air Lines alumni (TALOA). https://www.taloa.org/3b-pakistan Supports: the airline "
          "run from Karachi in 1948"]),
    firm("Les Affreux", None, "1960.1.1", None, 18, (1, 5, 7, 8, 10, 11), (), "Foreign soldiers of the Katangese "
         "Gendarmerie, engaged man by man: Belgians, former French army officers, South Africans.",
         ["'World: Who Are the Mercenaries?', Time, 22 December 1961. https://time.com/archive/6623294/world-who-are-the-mercenaries "
          "Supports: the name given to the foreign soldiers of Katanga, and who they were"],
         extra="country_exists = KAG has_global_flag = katanga_seceded NOT = { has_global_flag = katanga_reintegrated }",
         only="KAG"),
    firm("5 Commando", None, "1964.7.1", None, 40, (4, 5, 8, 10, 11), (), "A unit of the Congolese National Army "
         "raised from foreign volunteers by Mike Hoare from July 1964.",
         ["5 Commando (Democratic Republic of the Congo), Wikipedia (W). "
          "https://en.wikipedia.org/wiki/5_Commando_(Democratic_Republic_of_the_Congo) Supports: recruiting from "
          "July 1964 under Mike Hoare, John Peters from December 1965, disbandment in April 1967"],
         extra="DOC = { has_war_with = COG }", only="DOC"),
    firm("WatchGuard International", "ENG", "1967.1.1", "1972.12.31", 18, (1, 2, 7), (7,),
         "Lt-Col. David Stirling's and Lt-Col. John Woodhouse's company, registered in Jersey. Has trained the "
         "forces of Zambia and Sierra Leone.",
         ["Watchguard International, Powerbase. https://powerbase.info/index.php/Watchguard_International Supports: "
          "Jersey registration in 1965, Stirling and Woodhouse, Zambia, Sierra Leone and Yemen; 'Stirling himself "
          "ceased to take an active part in 1972' (from A. Kemp, The SAS: Savage Wars of Peace, 1994)",
          "Security Advisory Services, Wikipedia (W). https://en.wikipedia.org/wiki/Security_Advisory_Services "
          "Supports: 1967 as the year Stirling set up Watchguard International Ltd. The hire list uses the later "
          "year, and ends with Stirling's withdrawal; the day the company closed is not known"]),
    firm("Vinnell Corporation", "USA", "1975.1.1", None, 18, (1, 2, 7), (1,),
         "Builders since 1931. Holds, since January 1975, a United States Army contract to train battalions of "
         "the Saudi Arabian National Guard.",
         ["'Private U.S. Firm to Train Saudi Arabia's National Guard Under U.S. Defense Dep't. Contract', JTA, "
          "10 February 1975. "
          "https://www.jta.org/archive/private-u-s-firm-to-train-saudi-arabias-national-guard-under-u-s-defense-dept-contract "
          "Supports: the $77 million contract, 'We are not creating a mercenary force'",
          "Col. J. D. Smith, 'Saudi Arabian National Guard Modernization through U.S. Army Project Management', US Army "
          "War College essay, 25 August 1975. https://archive.org/details/DTIC_ADA019369 Supports: contract "
          "DAAG99-75-C-0007 awarded 7 January 1975; training of the first battalion from 7 July 1975",
          "Vinnell, Wikipedia (W). https://en.wikipedia.org/wiki/Vinnell Supports: founded 1931"]),
    firm("Executive Outcomes", "SAF", "1989.1.1", "1998.12.31", 50, (1, 2, 4, 8, 10, 11), (8, 10),
         [("1993.12.31", "Formed in 1989 by Mr. Eeben Barlow, a former officer of the South African Defence "
           "Force."),
          ("1995.4.30", "Mr. Eeben Barlow's company. In 1993 it retook the oil installations at Soyo for the "
           "Angolan government and the oil companies."),
          ("1996.1.31", "Mr. Eeben Barlow's company. Soyo in 1993, the Angolan army since, and Sierra Leone from 1995."),
          ("1997.6.30", "Mr. Eeben Barlow's company. Soyo in 1993, the Angolan army until 1996, and Sierra Leone "
           "from 1995."),
          (None, "Formed by Mr. Eeben Barlow, who left it in 1997. Soyo in 1993, the Angolan army until 1996, and "
           "Sierra Leone from 1995.")],
         ["Executive Outcomes, Wikipedia (W). https://en.wikipedia.org/wiki/Executive_Outcomes Supports: founded "
          "1989 by Eeben Barlow, Soyo 1993, Angola, Sierra Leone from March 1995, dissolved 31 December 1998",
          "Human Rights Watch, Angola report, 1999. https://hrw.org/reports/1999/angola/Angl998-04.htm Supports: 'the "
          "Angolan government finally told EO to withdraw in January 1996'",
          "B. Senekal, 'The Controversy Surrounding Private Military Companies (PMCs): Looking Back on Executive "
          "Outcomes', Journal for Contemporary History 35(1), June 2010. "
          "https://journals.ufs.ac.za/index.php/jch/article/download/67/61/122 Supports: Barlow's resignation, "
          "27 June 1997 (July 1997 in other accounts)",
          "ICIJ, 'Marketing the new Dogs of War'. https://www.icij.org/investigations/makingkilling/marketing-new-dogs-war/ "
          "Supports: Soyo taken on at the request of the Angolan government, through the oil companies"]),
    firm("Aigle Azur", "FRA", None, "1955.4.30", 20, (5, 9), (5,),
         [("1952.10.31", "M. Sylvain Floirat's airline in Indochina. Flies freight and military charters between "
           "Saigon and the northern airfields."),
          (None, "M. Sylvain Floirat's airline in Indochina. Parachutes supplies to the French posts and has "
           "cleared the upland garrisons by air.")],
         ["'Aigle Azur', Les Ailes, 13 February 1954, in Entreprises coloniales francaises. "
          "https://www.entreprises-coloniales.fr/inde-indochine/Aigle-Azur-IC.pdf Supports: supply drops and "
          "evacuations for the army, the Na San and Plain of Jars air bridges",
          "Aigle Azur, Wikipedia (W). https://fr.wikipedia.org/wiki/Aigle_Azur Supports: founded 1946 by Sylvain "
          "Floirat, fleet and crews passed to UAT on 1 May 1955"]),
    firm([("1960.12.31", "California Eastern Airways"), ("1986.12.31", "Dynalectron Corporation"), (None, "DynCorp")],
         "USA", None, None, 18, (4, 9), (4,),
         [("1950.12.31", "An Oakland freight line founded in 1946. Operates contract airlift and aircraft "
           "maintenance."),
          ("1960.12.31", "Flew the Korean airlift. Its Land-Air division sends contract field teams to repair "
           "military aircraft where they stand."),
          (None, "Contract field teams have repaired military aircraft on their own stations since 1951.")],
         ["DynCorp history, FundingUniverse. https://www.fundinguniverse.com/company-histories/dyncorp-history/ "
          "Supports: California Eastern 1946, Land-Air bought in the early 1950s, Dynalectron 1961, DynCorp 1987",
          "DynCorp, Wikipedia (W). https://en.wikipedia.org/wiki/DynCorp Supports: Land-Air, bought in 1951, and "
          "its contract field teams of that year"]),
    firm("Flying Tiger Line", "USA", None, "1989.8.6", 18, (5, 9), (9,),
         [("1978.3.3", "Mr. Robert Prescott's freight line, founded in 1945 by pilots of the American Volunteer "
           "Group. Flies military charters."),
          (None, "Founded in 1945 by Mr. Robert Prescott and other pilots of the American Volunteer Group. Flies "
           "military charters.")],
         ["Flying Tiger Line, Wikipedia (W). https://en.wikipedia.org/wiki/Flying_Tiger_Line Supports: founded "
          "June 1945 by Robert Prescott, Korean War and radar line contracts, merger of 7 August 1989",
          "Robert William Prescott, Wikipedia (W). https://en.wikipedia.org/wiki/Robert_William_Prescott Supports: "
          "his death on 3 March 1978"]),
    firm("Southern Air Transport", "USA", None, "1998.9.30", 18, (5, 9), (),
         [("1960.8.4", "Mr. F. C. Moor's cargo line at Miami, flying since 1947. Charter freight."),
          (None, "A Miami cargo line, flying since 1947. Charter freight, much of it under military contract.")],
         ["Southern Air Transport, Wikipedia (W). https://en.wikipedia.org/wiki/Southern_Air_Transport Supports: "
          "flying from February 1947, F. C. 'Doc' Moor as owner until 5 August 1960, little military work before "
          "that and most of the revenue from it after, the sale of 31 December 1973, bankruptcy filed 1 October 1998",
          "US Senate, Foreign and Military Intelligence, Book I, Final Report of the Select Committee on "
          "Intelligence Activities (Church Committee), 26 April 1976, p. 240. "
          "https://archive.org/details/finalreportofsel01unit Supports: 'purchased by the CIA on August 5, 1960' "
          "and held 'through December 31, 1973'"]),
    firm("Air America", "USA", "1959.3.26", "1976.6.30", 30, (5, 6, 9), (5, 9),
         [("1960.12.31", "Civil Air Transport renamed in March 1959. Flies charter freight, supply drops and "
           "evacuation across East Asia."),
          (None, "Supplies the hill posts of Laos, brings out the wounded and moves refugees. Its crews fly "
           "anything, anywhere.")],
         ["CIA, 'Air America: Anything, Anytime, Anywhere, Professionally'. "
          "https://www.cia.gov/stories/story/air-america-anything-anytime-anywhere-professionally Supports: the "
          "work in Laos and Vietnam and the end of operations on 30 June 1976",
          "CIA memorandum, 'Station Funding for Air America in Saigon', 23 April 1975. "
          "https://archive.org/details/cia-readingroom-document-5200379f993294098d517112 Supports: Mr. Paul Velte "
          "as Managing Director; advances from the Saigon station preferred to couriers from Hong Kong"]),
    firm("Intermountain Aviation", "USA", "1961.9.25", "1975.2.28", 22, (5, 6), (6,),
         [("1962.6.2", "Mr. Gar Thorsrud's company at Marana, Arizona. Parachute delivery and air survey."),
          (None, "Mr. Gar Thorsrud's company at Marana, Arizona. Parachute delivery, air survey and pick-up of men "
           "from the ground by aircraft in flight.")],
         ["Intermountain Aviation, Wikipedia (W). https://en.wikipedia.org/wiki/Intermountain_Aviation Supports: "
          "founded 25 September 1961 at Marana under Gar Thorsrud",
          "W. M. Leary, 'Robert Fulton's Skyhook and Operation Coldfeet', Studies in Intelligence, vol. 38 no. 5, 1995. "
          "https://www.cia.gov/resources/csi/static/Robert-Fulton-Operation-Coldfeet.pdf Supports: two men lifted "
          "off the ice by an Intermountain aircraft, 2 June 1962",
          "US Senate, Foreign and Military Intelligence, Book I, Final Report of the Select Committee on "
          "Intelligence Activities (Church Committee), 26 April 1976. "
          "https://archive.org/details/finalreportofsel01unit Supports: 'operations ceasing February 28, 1975'"]),
    firm("COFRAS", "FRA", "1972.1.1", None, 22, (1, 7), (1,),
         "Formed in 1972 at the wish of the French Ministry of Defence, to train the armies that buy French "
         "army equipment.",
         ["F. Soriano, 'DCI: un outil dedie a la cooperation et au rayonnement des armees a l'international', "
          "Academie des sciences d'outre-mer, session of 17 May 2024. "
          "https://www.academieoutremer.fr/wp-content/uploads/2024/10/MC-2024-F.-Soriano-11.pdf Supports: COFRAS "
          "created in 1972 at the ministry's initiative (the account of the company's own director)"]),
    firm("KMS Limited", "ENG", "1975.1.1", "1988.12.31", 30, (1, 2, 7, 8), (8,),
         [("1983.12.31", "Formed in 1975 by Brigadier Mike Wingate Gray, Colonel Jim Johnson and Major David "
           "Walker, late of the SAS. Guards British diplomats."),
          (None, "Formed in 1975 by Major David Walker and others late of the SAS. Has trained the Special Task "
           "Force of the Sri Lanka police since 1984.")],
         ["P. Miller, 'British security firm Saladin tries to distance itself from police war crimes investigation', "
          "Declassified UK, 18 September 2020. https://www.declassifieduk.org/?p=749 Supports: the company "
          "'dissolved in 1988'; the office shared with Saladin from 1983",
          "Keenie Meenie Services, Wikipedia (W). https://en.wikipedia.org/wiki/Keenie_Meenie_Services Supports: "
          "founded 1975 (1974 in another account); Wingate Gray, Johnson, Walker and Nightingale; diplomats in "
          "Argentina; Sri Lanka from 1984"]),
    firm("Control Risks", "ENG", "1975.1.1", None, 18, (5, 6), (6,),
         "Formed in 1975 inside the Hogg Robinson insurance group. Advises on kidnap and ransom and reports "
         "on the risks of a country.",
         ["Control Risks, 'Fifty years of looking forward'. "
          "https://www.controlrisks.com/campaigns/fifty-years-of-looking-forward Supports: founded 1975 as a Hogg "
          "Robinson subsidiary, kidnap response, the buy-out of 1982"]),
    firm("Safair Freighters", "SAF", "1970.3.18", None, 18, (9,), (9,),
         "A South African freight line of the Safmarine group, flying since March 1970.",
         ["Safair, Wikipedia (W). https://en.wikipedia.org/wiki/Safair Supports: operating from 18 March 1970 "
          "under Safmarine",
          "Open Secrets, 'Declassified: Apartheid Profits - The sanctions busters' toolkit', Daily Maverick, 17 August 2017. "
          "https://www.dailymaverick.co.za/article/2017-08-16-declassified-apartheid-profits-the-sanctions-busters-toolkit/ "
          "Supports: freight carried for the South African military"]),
    firm("Defence Systems Limited", "ENG", "1981.1.1", None, 26, (2, 3, 5), (2, 3),
         [("1986.12.31", "Formed in 1981 by Alastair Morrison and others late of the Special Air Service. "
           "Guards embassies, oil fields and mines."),
          ("1997.4.15", "Alastair Morrison's company. Guards embassies, oil fields and mines, and from 1986 the "
           "Lonrho estates and their convoys in Mozambique."),
          (None, "Guards embassies, oil fields and mines. Combined in April 1997 with Armor Holdings, an American "
           "company.")],
         ["Armor Holdings, Form 10-K for the year ended 27 December 1997, US Securities and Exchange Commission. "
          "https://www.sec.gov/Archives/edgar/data/0000845752/000095013698000575/0000950136-98-000575.txt "
          "Supports: the combination with DSL Group Limited on 16 April 1997",
          "Defence Systems Limited, Powerbase. https://powerbase.info/index.php/Defence_Systems_Limited Supports: "
          "formed in 1981 by former officers of the Special Air Service, Morrison among them",
          "A. Vines, 'Gurkhas and the private security business in Africa', in Peace, Profit or Plunder?, "
          "Institute for Security Studies, 1999. https://issafrica.s3.amazonaws.com/site/uploads/PEACECHAP7.PDF "
          "Supports: Lonrho estates and convoys in Mozambique 1986-89; Gurkha Security Guards"]),
    firm("Gurkha Security Guards", "ENG", "1990.1.1", None, 16, (1, 2), (2,),
         "Formed late in 1989 by Mr. Mike Borlace and Mr. Anthony Husher. Former Gurkha soldiers guard estates "
         "in Mozambique and clear mines.",
         ["A. Vines, 'Gurkhas and the private security business in Africa', in Peace, Profit or Plunder?, "
          "Institute for Security Studies, 1999. https://issafrica.s3.amazonaws.com/site/uploads/PEACECHAP7.PDF "
          "Supports: founded late 1989 by Borlace and Husher, Mozambique from 1990, Sierra Leone in January 1995"]),
    firm("MPRI", "USA", "1987.1.1", None, 30, (1, 7), (1, 7),
         "Military Professional Resources Incorporated, formed in 1987 by eight retired senior officers. "
         "Teaches armies and their staffs.",
         ["M. Thompson, 'Bosnia: Generals for Hire', Time, 15 January 1996. "
          "https://time.com/archive/6728407/bosnia-generals-for-hire Supports: the company, its retired generals, "
          "Croatia and Bosnia",
          "Military Professional Resources Inc., Wikipedia (W). "
          "https://en.wikipedia.org/wiki/Military_Professional_Resources_Inc. Supports: founded 1987 by eight "
          "former senior military leaders"]),
    firm("Sandline International", "ENG", "1996.1.1", None, 34, (1, 4, 8, 10), (10,),
         "Lt-Col. Tim Spicer's company. Offers training, equipment and the conduct of operations. Says it "
         "works only for recognised governments.",
         ["Sandline International, Wikipedia (W). https://en.wikipedia.org/wiki/Sandline_International Supports: "
          "Tim Spicer, Papua New Guinea 1997, Sierra Leone 1998, closure on 16 April 2004. The year of founding "
          "is not confirmed; 1996 is the year Spicer joined",
          "Sandline International, company page of 2001 (archived). "
          "https://web.archive.org/web/20010401000000/http://www.sandline.com/company/index.html Supports: the "
          "company's own statement that it works for 'internationally recognised governments'"]),
    firm("Saladin Security", "ENG", "1978.5.19", None, 18, (1, 2), (2,),
         "A London security company formed in 1978. Guards persons and premises abroad.",
         ["Companies House, company 01369559, Saladin Security Limited. "
          "https://find-and-update.company-information.service.gov.uk/company/01369559 Supports: incorporated "
          "19 May 1978",
          "Saladin Security, Powerbase. https://powerbase.info/index.php/Saladin_Security Supports: the company's work"]),
    firm("Levdan", "ISR", "1993.1.1", None, 22, (1, 2, 7), (1,),
         "An Israeli company of reserve officers under General Ze'ev Zacharin, working with the leave of the "
         "Israeli Ministry of Defence.",
         ["A. Lallemand, 'The field marshal', International Consortium of Investigative Journalists, 15 November 2002. "
          "https://www.icij.org/investigations/makingkilling/field-marshal/ Supports: the retired general Zeev "
          "Zachrin working for Levdan in Congo-Brazzaville",
          "'Jewish, Zionist and Israeli connections to the Republic of the Congo', Powerbase (a partisan wiki, citing "
          "Yedioth Ahronoth). "
          "https://powerbase.info/index.php/Jewish,_Zionist_and_Israeli_connections_to_the_Republic_of_the_Congo "
          "Supports: the contract reported in February 1994, sixty reserve officers, the ministry's approval. The "
          "year of founding is not confirmed"]),
    firm("Spearhead Limited", "ISR", "1988.1.1", "1989.12.31", 14, (1,), (),
         "Hod Hahanit, an Israeli company founded by Yair Klein, a lieutenant-colonel of the reserve. Runs "
         "courses in Latin America.",
         ["'Senate Report Charges Israeli Firm Gave Deadly Advice to Drug Cartel', JTA, 5 March 1991. "
          "https://www.jta.org/archive/senate-report-charges-israeli-firm-gave-deadly-advice-to-drug-cartel "
          "Supports: the company, Yair Klein, the courses of 1988 and 1989",
          "'Man Shown Training Drug Hit Squad Is Identified As Israeli Reservist', JTA, 25 August 1989. "
          "https://www.jta.org/archive/man-shown-training-drug-hit-squad-is-identifed-as-israeli-reservist Supports: "
          "Klein as 'founder and president'. The years the company opened and closed are not confirmed"]),
    firm("SECRETS", "FRA", "1988.1.1", None, 20, (2, 7), (7,),
         "Captain Paul Barril's company, formed after he left the gendarmerie. Has worked for African presidents.",
         ["Paul Barril, Wikipedia (W). https://fr.wikipedia.org/wiki/Paul_Barril Supports: a gendarme until 1984; "
          "work for President Houphouet-Boigny in 1988. The year of founding is not confirmed; the firm is listed "
          "from the first work the page dates"]),
    firm("Security Advisory Services", "ENG", "1975.1.1", "1976.12.31", 12, (10,), (10,),
         "An office at Sandhurst opened by Mr. John Banks, Mr. Leslie Aspin and Mr. Frank Perren. Enlists "
         "former soldiers for service overseas.",
         ["Security Advisory Services, Wikipedia (W). https://en.wikipedia.org/wiki/Security_Advisory_Services "
          "Supports: formed 1975 by Leslie Aspin, John Banks and Frank Perren, the office at Sandhurst, recruiting "
          "for Angola in 1976"]),
]


def firm_names(i, row):
    """What the firm is called in a text: its name, or the scripted text that picks the name by date."""
    return row["name"] if isinstance(row["name"], str) else f"[CM_firm_{i}]"


FIRMS = [firm_names(i, row) for i, row in enumerate(FIRM_TABLE, 1)]

# A country's own company takes the name of the real firm of its country and date, and that firm
# then leaves the hire list. Rows are read in order: tag, first day, last day, the forms of
# company (numbers of CHARTERS) it suits or None for all, the firm.
OWN_NAMES = [
    ("USA", None, "1959.3.25", (5,), 1),
    ("USA", None, "1960.1.6", None, 3),
    ("USA", "1959.3.26", "1976.6.30", (5,), 13),
    ("USA", "1960.1.7", "1974.12.31", None, 10),
    ("USA", "1975.1.1", "1986.12.31", None, 7),
    ("USA", "1987.1.1", None, None, 21),
    ("ENG", None, "1966.12.31", None, 2),
    ("ENG", "1967.1.1", "1972.12.31", None, 6),
    ("ENG", "1973.1.1", "1974.12.31", None, 2),
    ("ENG", "1975.1.1", "1980.12.31", None, 16),
    ("ENG", "1981.1.1", None, None, 19),
    ("FRA", None, "1955.4.30", None, 9),
    ("FRA", "1972.1.1", None, None, 15),
    ("SAF", "1970.3.18", "1988.12.31", None, 18),
    ("SAF", "1989.1.1", "1998.12.31", None, 8),
    ("ISR", "1993.1.1", None, None, 24),
]
OWN_FIRMS = list(dict.fromkeys(row[4] for row in OWN_NAMES))
# cm_name: 1 to 6 are the plain titles of a company with no real namesake, 7 is the Kahle Brigade,
# and from 8 on the real firms above in the order of OWN_FIRMS.
NAMES = NAMES + [FIRMS[i - 1] for i in OWN_FIRMS]


def own_name(firm_id):
    return 8 + OWN_FIRMS.index(firm_id)


# --- The campaigns of the record ----------------------------------------------------------------
# One country each (tables.campaigns writes the script). A stage is one contract: the kind of work,
# and, where the stage is gated, the days it can be asked for, what else must hold and the scene that
# asks (scenes.py). A stage without a gate follows the one before it and is asked by paper 11.

def stage(job, first=None, last=None, test="", scene=0, grade=0, unit=0, garrison=False):
    """unit: a formation with a name of its own (UNITS, from 1). garrison: it stays when peace comes."""
    return dict(job=job, first=first, last=last, test=test, scene=scene, grade=grade, unit=unit, garrison=garrison)


KATANGA = "has_global_flag = katanga_seceded NOT = { has_global_flag = katanga_reintegrated }"
# case: cm_case. live: when the country is asked. valid: what must hold while a contract of the case runs.
# firm: the formation the case names (0: none, the best on the list). after: the paper when a contract
# has been carried out, close: the paper when the last one has (0: none, the scenes tell it).
CAMPAIGNS = [
    dict(case=1, tag="MAL", live="MAL_emergency_contest_active = yes", valid="MAL_emergency_contest_active = yes",
         firm=0, after=13, close=12, stages=[stage(3), stage(6), stage(5)]),
    dict(case=2, tag="KAG", live=KATANGA, valid="country_exists = KAG " + KATANGA, firm=4, after=0, close=0,
         stages=[stage(7, "1961.2.1", "1961.3.31", scene=41),
                 stage(10, "1962.2.1", "1962.2.28", "has_war = yes", scene=45, grade=3, unit=1)]),
    dict(case=3, tag="DOC", live="date > 1963.12.31 has_war_with = COG", valid="has_war_with = COG",
         firm=5, after=15, close=12, stages=[stage(10), stage(5), stage(4)]),
    dict(case=4, tag="SAU", live="date > 1974.12.31", valid="", firm=7, after=16, close=12,
         stages=[stage(1), stage(1), stage(1)]),
]

# A foreign officer who commands for the country that engaged him. He is recruited in that country's
# history file (team practice: recruiting from an event floods error.log) and is given his command and
# loses it by effect. skill: over-all, attack, defence, planning, logistics.
COMMANDERS = {
    "trinquier": dict(tag="KAG", name="Roger Trinquier", picture="gfx/leaders/FRE/GENERALS/Roger_Trinquier.dds",
                      skill=(4, 3, 3, 4, 2)),
    "faulques": dict(tag="KAG", name="Roger Faulques", picture=None, skill=(3, 4, 3, 2, 1)),
    "schramme": dict(tag="KAG", name="Jean Schramme", picture="gfx/leaders/PMC/Schramme.dds", skill=(2, 2, 3, 2, 1)),
}
# A formation's own name, and who leads it while it serves.
UNITS = [("Bataillon Leopard", "schramme")]


def commander_id(key):
    return COMMANDERS[key]["tag"] + "_cm_" + key
