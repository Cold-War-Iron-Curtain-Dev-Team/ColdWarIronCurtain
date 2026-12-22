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
         [("1950.8.22", "General Chennault's and Mr. Willauer's airline, formed on a relief contract in China in "
           "1946. Flies supply and evacuation for the Nationalists."),
          ("1954.3.2", "General Chennault's airline, American-owned since August 1950. Freight, supply drops and "
           "evacuation across the Far East."),
          (None, "General Chennault's airline. In 1954 it put twenty-four pilots into French transports over "
           "Dien Bien Phu, and kept them on the ground until a contract was signed.")],
         ["CIA, 'CIA Acquires CAT'. https://www.cia.gov/stories/story/cia-acquires-cat Supports: the contract of "
          "25 October 1946, Chennault and Willauer, the purchase of 23 August 1950",
          "FRUS 1952-54 vol. XIII part 1, doc. 579. https://history.state.gov/historicaldocuments/frus1952-54v13p1/d579 "
          "Supports: CAT crews withheld until a contract was signed, February 1954",
          "Civil Air Transport, Wikipedia (W). https://en.wikipedia.org/wiki/Civil_Air_Transport Supports: the "
          "contract of 3 March 1954 for 24 pilots; the change to Air America on 26 March 1959"]),
    firm([("1956.12.31", "Airwork Limited"), (None, "Airwork Services Limited")], "ENG", None, "1993.10.31", 24,
         (1, 4, 7, 8), (1, 4),
         [("1959.2.28", "Runs flying schools for the Royal Air Force and a fleet requirements unit at Hurn. Kept a "
           "training mission at Taif for the Saudi government from 1947 to 1949."),
          ("1965.12.20", "Runs flying schools for the Royal Air Force. Has serviced the Sultan of Oman's aircraft "
           "since March 1959."),
          (None, "Flying schools for the Royal Air Force, the Sultan of Oman's aircraft since 1959, and the "
           "training side of the Saudi air defence scheme agreed in December 1965.")],
         ["Airwork Services, Wikipedia (W). https://en.wikipedia.org/wiki/Airwork_Services Supports: the company "
          "dates of 1928, 1936, January 1957 and November 1993; the Taif mission of 1947-49; Hurn 1952; Oman from "
          "March 1959; Saudi training 1966-73",
          "RAF Museum, 'The formation of the Omani Air Force'. "
          "https://www.rafmuseum.org.uk/research/online-exhibitions/an-enduring-relationship-a-history/the-formation-of-the-omani-air-force/ "
          "Supports: Airwork's part in Oman",
          "Hansard, House of Commons, 21 December 1965, 'Saudi Arabia (Order for Air Defence System)'. "
          "https://api.parliament.uk/historic-hansard/commons/1965/dec/21/saudi-arabia-order-for-air-defence-system "
          "Supports: Airwork named in the Saudi air defence consortium"]),
    firm("Transocean Air Lines", "USA", None, "1960.1.6", 18, (1, 5, 9), (5,),
         [("1953.1.1", "Mr. Orvis Nelson's line at Oakland, called the biggest contract carrier in the world. "
           "Trains Pakistani crews and overhauled aircraft of the Berlin airlift."),
          (None, "Mr. Orvis Nelson's line at Oakland. Seven of its DC-4s flew the Korean airlift. It holds a share "
           "of Air Jordan and manages Iranian Airways.")],
         ["'Aviation: The Daring Young Men', Time, 22 November 1948. "
          "https://content.time.com/time/subscriber/article/0,33009,853525,00.html Supports: 'biggest contract carrier "
          "in the world', Pakistani crews, Berlin airlift overhauls",
          "Transocean Air Lines, Wikipedia (W). https://en.wikipedia.org/wiki/Transocean_Air_Lines Supports: the "
          "dates of 1946 and 6 January 1960, the Korean airlift, Air Jordan and Iranian Airways, the missed payrolls "
          "of 1959"]),
    firm("Les Affreux", None, "1960.1.1", None, 18, (1, 5, 7, 8, 10, 11), (), "Foreign officers of the Katangese "
         "Gendarmerie, engaged man by man in Brussels, Paris and Johannesburg.",
         ["'World: Who Are the Mercenaries?', Time. https://time.com/archive/6623294/world-who-are-the-mercenaries "
          "Supports: the name given to the foreign soldiers of Katanga, 1960-61"],
         extra="country_exists = KAG has_global_flag = katanga_seceded NOT = { has_global_flag = katanga_reintegrated }",
         only="KAG"),
    firm("5 Commando", None, "1964.1.1", None, 40, (4, 5, 8, 10, 11), (), "A unit of the Congolese National Army "
         "raised from foreign volunteers under Major Hoare from July 1964.",
         ["5 Commando (Democratic Republic of the Congo), Wikipedia (W). "
          "https://en.wikipedia.org/wiki/5_Commando_(Democratic_Republic_of_the_Congo) Supports: recruiting from "
          "July 1964 under Mike Hoare, John Peters from December 1965, disbandment in April 1967"],
         extra="DOC = { has_war_with = COG }", only="DOC"),
    firm("WatchGuard International", "ENG", "1967.1.1", "1972.12.31", 18, (1, 2, 7), (7,),
         "Colonel David Stirling's company, registered in Jersey, with Colonel John Woodhouse. Has trained "
         "the forces of Zambia and Sierra Leone.",
         ["Watchguard International, Powerbase. https://powerbase.info/index.php/Watchguard_International Supports: "
          "Jersey registration (1965 in one account, 1967 in another), Stirling and Woodhouse, Zambia, Sierra "
          "Leone and Yemen, Stirling's withdrawal in 1972"]),
    firm("Vinnell Corporation", "USA", "1975.1.1", None, 18, (1, 2, 7), (1,),
         "Builders since 1931. Since January 1975 it has trained three battalions and an artillery battery of "
         "the Saudi Arabian National Guard under a United States Army contract.",
         ["'Private U.S. Firm to Train Saudi Arabia's National Guard', JTA, February 1975. "
          "https://www.jta.org/archive/private-u-s-firm-to-train-saudi-arabias-national-guard-under-u-s-defense-dept-contract "
          "Supports: the $77 million contract, the units trained, 'We are not creating a mercenary force'",
          "'Vinnell Corporation and the Saudi Arabian National Guard', US Army War College essay, 1975. "
          "https://archive.org/details/DTIC_ADA019369 Supports: contract DAAG99-75-C-0007 awarded 7 January 1975 "
          "and its tasks"]),
    firm("Executive Outcomes", "SAF", "1989.1.1", "1998.12.31", 50, (1, 2, 4, 8, 10, 11), (8, 10),
         [("1993.2.28", "Formed in 1989 by Mr. Eeben Barlow, a former officer of the South African Defence "
           "Force."),
          ("1995.4.30", "Mr. Eeben Barlow's company. In 1993 it retook the oil installations at Soyo for the "
           "Angolan government."),
          (None, "Mr. Eeben Barlow's company. Soyo in 1993, the Angolan army since, and Sierra Leone from 1995.")],
         ["Executive Outcomes, Wikipedia (W). https://en.wikipedia.org/wiki/Executive_Outcomes Supports: founded "
          "1989 by Eeben Barlow, Soyo 1993, Angola, Sierra Leone 1995, dissolved 31 December 1998"]),
    firm("Aigle Azur", "FRA", None, "1955.4.30", 20, (5, 9), (5,),
         "M. Sylvain Floirat's airline in Indochina. Parachutes supplies to the French posts and has cleared "
         "the upland garrisons by air.",
         ["'Aigle Azur', Les Ailes, 13 February 1954, in Entreprises coloniales francaises. "
          "https://www.entreprises-coloniales.fr/inde-indochine/Aigle-Azur-IC.pdf Supports: supply drops and "
          "evacuations for the army, the Na San and Plain of Jars air bridges",
          "Aigle Azur, Wikipedia (W). https://fr.wikipedia.org/wiki/Aigle_Azur Supports: founded 1946 by Sylvain "
          "Floirat, fleet and crews passed to UAT on 1 May 1955"]),
    firm([("1960.12.31", "California Eastern Airways"), ("1986.12.31", "Dynalectron Corporation"), (None, "DynCorp")],
         "USA", None, None, 18, (4, 9), (4,),
         [("1960.12.31", "Flew the Korean airlift. Its Land-Air division, bought in 1951, sends contract field "
           "teams to repair military aircraft where they stand."),
          (None, "Contract field teams have repaired military aircraft on their own stations since 1951.")],
         ["DynCorp history, FundingUniverse. https://www.fundinguniverse.com/company-histories/dyncorp-history/ "
          "Supports: California Eastern 1946, Land-Air 1951 and the contract field teams, Dynalectron 1961, "
          "DynCorp 1987"]),
    firm("Flying Tiger Line", "USA", None, "1989.8.6", 18, (5, 9), (9,),
         "Mr. Robert Prescott's freight line, founded in 1945 with pilots of the American Volunteer Group. "
         "Carries troops and stores under military charter.",
         ["Flying Tiger Line, Wikipedia (W). https://en.wikipedia.org/wiki/Flying_Tiger_Line Supports: founded "
          "June 1945 by Robert Prescott, Korean War and radar line contracts, merger of 7 August 1989"]),
    firm("Southern Air Transport", "USA", None, "1998.9.30", 18, (5, 9), (),
         "A Miami cargo line, flying since 1947 under Mr. F. C. Moor. Charter freight, some of it military.",
         ["Southern Air Transport, Wikipedia (W). https://en.wikipedia.org/wiki/Southern_Air_Transport Supports: "
          "flying from February 1947, F. C. 'Doc' Moor, the purchase of 5 August 1960, the sale of 31 December "
          "1973, bankruptcy on 1 October 1998",
          "US Senate, Final Report of the Select Committee on Intelligence Activities (Church Committee), 1976. "
          "https://archive.org/details/finalreportofsel01unit Supports: the agency's ownership and sale of the line"]),
    firm("Air America", "USA", "1959.3.26", "1976.6.30", 30, (5, 6, 9), (5, 9),
         "Supplies the hill posts of Laos, brings out the wounded and moves refugees. Its crews fly anything, "
         "anywhere.",
         ["CIA, 'Air America: Anything, Anytime, Anywhere, Professionally'. "
          "https://www.cia.gov/stories/story/air-america-anything-anytime-anywhere-professionally Supports: the "
          "work in Laos and Vietnam and the end of operations on 30 June 1976",
          "CIA memorandum, 'Station Funding for Air America in Saigon', 23 April 1975. "
          "https://archive.org/details/cia-readingroom-document-5200379f993294098d517112 Supports: Mr. Paul Velte "
          "and the courier payment from Hong Kong"]),
    firm("Intermountain Aviation", "USA", "1961.9.25", "1975.2.28", 22, (5, 6), (6,),
         "Mr. Gar Thorsrud's company at Marana, Arizona. Parachute delivery, air survey and pick-up of men "
         "from the ground.",
         ["Intermountain Aviation, Wikipedia (W). https://en.wikipedia.org/wiki/Intermountain_Aviation Supports: "
          "founded 25 September 1961 at Marana under Gar Thorsrud",
          "US Senate, Final Report of the Select Committee on Intelligence Activities (Church Committee), 1976. "
          "https://archive.org/details/finalreportofsel01unit Supports: the sale of 28 February 1975"]),
    firm("COFRAS", "FRA", "1972.1.1", None, 22, (1, 7), (1,),
         "Formed in 1972 at the wish of the French Ministry of Defence, to train the armies that buy French "
         "army equipment.",
         ["F. Soriano, lecture to the Academie des sciences d'outre-mer, 2024. "
          "https://www.academieoutremer.fr/wp-content/uploads/2024/10/MC-2024-F.-Soriano-11.pdf Supports: COFRAS "
          "created in 1972 at the ministry's initiative; grouped into DCI later"]),
    firm("KMS Limited", "ENG", "1975.1.1", "1988.12.31", 30, (1, 2, 7, 8), (8,),
         [("1983.12.31", "Formed in 1975 by Brigadier Mike Wingate Gray, Colonel Jim Johnson and Major David "
           "Walker, all late of the Special Air Service. Guards British diplomats abroad."),
          (None, "Major David Walker's company, formed in 1975 by officers late of the Special Air Service. "
           "Since 1984 it has trained the Special Task Force of the Sri Lanka police.")],
         ["P. Miller, 'Keenie Meenie', Declassified UK. https://www.declassifieduk.org/?p=749 Supports: the "
          "company's work and its end in 1988",
          "Keenie Meenie Services, Wikipedia (W). https://en.wikipedia.org/wiki/Keenie_Meenie_Services Supports: "
          "founded 1975; Wingate Gray, Johnson, Walker and Nightingale; diplomats in Argentina; Sri Lanka from 1984"]),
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
          "'Declassified: Apartheid Profits - The sanctions busters' toolkit', Daily Maverick, 16 August 2017. "
          "https://www.dailymaverick.co.za/article/2017-08-16-declassified-apartheid-profits-the-sanctions-busters-toolkit/ "
          "Supports: freight carried for the South African military"]),
    firm("Defence Systems Limited", "ENG", "1981.1.1", None, 26, (2, 3, 5), (2, 3),
         [("1986.12.31", "Formed in 1981 by Major Alastair Morrison and others late of the Special Air Service. "
           "Guards embassies, oil fields and mines."),
          (None, "Major Alastair Morrison's company. Guards embassies, oil fields and mines, and from 1986 the "
           "Lonrho estates and their convoys in Mozambique.")],
         ["Armor Holdings, Form 8-K, 1997, US Securities and Exchange Commission. "
          "https://www.sec.gov/Archives/edgar/data/0000845752/000095013698000575/0000950136-98-000575.txt "
          "Supports: the company and its purchase on 16 April 1997",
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
         "Military Professional Resources Incorporated, formed in 1987 by eight retired senior officers of the "
         "United States Army. Teaches armies and their staffs.",
         ["'Generals for Hire', Time, 15 January 1996. https://time.com/archive/6728407/bosnia-generals-for-hire "
          "Supports: the company, its retired generals, Croatia and Bosnia",
          "Military Professional Resources Inc., Wikipedia (W). "
          "https://en.wikipedia.org/wiki/Military_Professional_Resources_Inc. Supports: founded 1987"]),
    firm("Sandline International", "ENG", "1996.1.1", None, 34, (1, 4, 8, 10), (10,),
         "Lieutenant-Colonel Tim Spicer's company. Offers training, equipment and the conduct of operations to "
         "recognised governments.",
         ["Sandline International, Wikipedia (W). https://en.wikipedia.org/wiki/Sandline_International Supports: "
          "Tim Spicer, Papua New Guinea 1997, Sierra Leone 1998, closure on 16 April 2004. The year of founding "
          "is not confirmed; 1996 is taken from the first known contract"]),
    firm("Saladin Security", "ENG", "1978.1.1", None, 18, (1, 2), (2,),
         "A London security company formed in 1978. Guards persons and premises abroad.",
         ["Saladin Security, Powerbase. https://powerbase.info/index.php/Saladin_Security Supports: founded 1978; "
          "shared an office with KMS from 1983"]),
    firm("Levdan", "ISR", "1993.1.1", None, 22, (1, 2, 7), (1,),
         "An Israeli company of reserve officers under General Ze'ev Zacharin, working with the leave of the "
         "Israeli Ministry of Defence.",
         ["'Making a Killing: The Field Marshal', International Consortium of Investigative Journalists. "
          "https://www.icij.org/investigations/makingkilling/field-marshal/ Supports: the Congo-Brazzaville "
          "contract reported in February 1994, about sixty reservists under General Ze'ev Zacharin"]),
    firm("Spearhead Limited", "ISR", "1988.1.1", "1989.12.31", 14, (1,), (),
         "Hod Hahanit, an Israeli company of reserve officers under Lieutenant-Colonel Yair Klein. Runs "
         "courses in Latin America.",
         ["'Senate Report Charges Israeli Firm Gave Deadly Advice to Drug Cartel', JTA. "
          "https://www.jta.org/archive/senate-report-charges-israeli-firm-gave-deadly-advice-to-drug-cartel "
          "Supports: the company, Yair Klein, the courses of 1988-89. The year of founding is not confirmed"]),
    firm("SECRETS", "FRA", "1984.1.1", None, 20, (2, 7), (7,),
         "Captain Paul Barril's company in Paris, formed after he left the gendarmerie's intervention group. "
         "Protects heads of state.",
         ["Paul Barril, Wikipedia (W). https://fr.wikipedia.org/wiki/Paul_Barril Supports: the company formed "
          "after 1983. The year of founding is not confirmed; 1984 is assumed"]),
    firm("Security Advisory Services", "ENG", "1975.1.1", "1976.12.31", 12, (10,), (10,),
         "Mr. John Banks's office at Camberley. Enlists former soldiers for service overseas.",
         ["Security Advisory Services, Wikipedia (W). https://en.wikipedia.org/wiki/Security_Advisory_Services "
          "Supports: formed 1975 by John Banks and others, recruiting for Angola in 1976"]),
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
    ("USA", "1976.7.1", "1998.9.30", (5,), 12),
    ("USA", "1960.1.7", "1986.12.31", None, 7),
    ("USA", "1987.1.1", None, None, 21),
    ("ENG", None, "1964.12.31", None, 2),
    ("ENG", "1965.1.1", "1972.12.31", None, 6),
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
