"""Position is the save id, starting at one. Only append to published tables."""
CHARTERS = [
    "State military corporation", "Private military company", "International volunteers",
    "Veterans association", "Intelligence front",
]
NAMES = ["Atlas International", "Meridian Services", "Northstar Group", "Redoubt Overseas",
         "Union Expeditionary Corps", "Frontier Technical Mission", "Kahle Brigade"]
# Directors of a company whose sponsor has no name list of its own. The others: directors() below.
DIRECTORS = ["M. Fournier", "A. Mensah", "L. Navarro", "I. Petrov", "W. Shah", "G. Bennett"]
FACILITIES = [
    ("Command", "More concurrent deployments and a second construction team at level III"),
    ("Barracks", "More room for personnel and stronger replacement drafts"),
    ("Training grounds", "Veteran instructors improve training and retraining"),
    ("Workshop", "Accelerates engineering and repair work"),
    ("Intelligence", "Improves reconnaissance and limits exposure"),
    ("Field hospital", "Speeds recovery and reduces casualty risk"),
    ("Depot", "Reduces operating costs and improves logistics"),
    ("Motor pool", "Improves repairs and unlocks armored vehicles"),
    ("Air operations", "Unlocks aviation and improves evacuation"),
    ("Security office", "Screens recruits and reduces political exposure"),
    ("Mess hall", "Restores morale and reduces fatigue"),
    ("Development lab", "Enables experimental programs at enterprise level"),
]
DEPTS = ["Combat", "Engineering", "Intelligence", "Medical", "Logistics", "Administration"]
TRAITS = ["Field instructor", "Improviser", "Interpreter", "Trauma specialist", "Quartermaster", "Organizer"]
# Stable zero-based slots, shared by the squad register, deployment file and reports.
CALLSIGNS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot", "Golf", "Hotel",
             "India", "Juliett", "Kilo", "Lima", "Mike", "November", "Oscar", "Papa"]
SQUADS = ["Light infantry", "Professional infantry", "Mobile infantry", "Armored detachment",
          "Reconnaissance", "Military advisers", "Engineering", "Aviation", "Medical", "Special operations"]
# Commodity or serviceable asset lot, in millions. A returned damaged lot needs repairs.
KIT = [("Rifle sets", 1), ("Support kits", 2), ("Cargo trucks", 3), ("Utility vehicles", 3),
       ("Armored cars", 5), ("Infantry carriers", 7), ("Tank section", 12),
       ("Utility helicopter", 10), ("Transport aircraft", 14), ("Observation aircraft", 9),
       ("Field radios", 2)]
# Title, days, millions, threat, preferred squad, recommended kit, brief
JOBS = [
    ("Military training", 60, 8, 15, 6, 1, "Train a cadre of instructors. The employer gains army experience."),
    ("Infrastructure security", 45, 7, 24, 1, 4, "Protect work crews and improve repairs in the contract state."),
    ("Convoy protection", 45, 8, 32, 3, 3, "Guard the supply route. The employer receives temporary supply relief."),
    ("Equipment recovery", 30, 9, 38, 7, 5, "Recover abandoned vehicles. The contractor keeps a salvage lot."),
    ("Personnel evacuation", 21, 8, 40, 9, 8, "Bring out stranded personnel. A survivor may volunteer for service."),
    ("Reconnaissance", 14, 6, 32, 5, 10, "Survey the area. A successful report improves the next assignment."),
    ("Military advisers", 90, 14, 25, 6, 11, "Advise the general staff. The client receives temporary planning support."),
    ("Counterinsurgency", 60, 15, 52, 2, 6, "Support an existing campaign. A local success helps the employer."),
    ("Humanitarian logistics", 28, 6, 16, 9, 9, "Move relief supplies. Successful deliveries improve civilian confidence."),
    ("Foreign combat service", 180, 36, 60, 2, 1, "Provide a temporary formation under the employer’s command."),
    ("Emergency defense", 90, 24, 55, 4, 7, "Reinforce an army at war until the defense contract expires."),
    ("Covert sponsorship", 42, 20, 68, 10, 11, "Support a confidential assignment. A leak can implicate the sponsor."),
]
# Program, technology gate, national category, test mission, company capability
PROGRAMS = [
    ("Field equipment", "tech_support", "", 0, "Improved combat readiness"),
    ("Recovery gear", "tech_logistics_company", "", 0, "Lower equipment losses"),
    ("Portable radios", "ww_pc", "", 0, "Reduced exposure"),
    ("Field medicine", "tech_support", "", 0, "Lower casualty risk"),
    ("Air logistics", "early_helicopter", "", 0, "Reduced deployment costs"),
    ("Modular armored vehicle", "tech_logistics_company3", "motorized_equipment", 3, "Better armored escorts"),
    ("Air-mobile hospital", "utility_helicopter_1", "helicopter_utility", 5, "Improved evacuation"),
    ("Expeditionary support truck", "tech_logistics_company2", "support_logistics", 9, "Cheaper deployments"),
    ("Field communications", "ww_pc", "electronics", 6, "Improved intelligence"),
    ("Tropical field package", "tech_support", "support_tech", 8, "Improved field endurance"),
    ("Light reconnaissance platform", "tech_logistics_company3", "armor_light", 4, "Improved salvage"),
]
# Independent registry. Slots 1–3 have no historical identity.
FIRMS = ["Harbor Guard", "Continental Field Services", "Equator Transport", "Les Affreux",
         "5 Commando", "WatchGuard International", "Vinnell Corporation", "Executive Outcomes"]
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
