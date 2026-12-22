"""Position is the save id, starting at one. Only append to published tables."""
CHARTERS = [
    "State Defense Corporation", "Private Military Company", "International Volunteer Corps",
    "Veterans' Association", "Intelligence Front",
]
NAMES = ["Intercontinental Defense", "Sovereign Field Services", "Overseas Security Group",
         "Vanguard Advisory Corps", "International Rifle Corps", "Aegis Air & Logistics", "Kahle Brigade"]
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
FIRMS = ["Balfour Security Group", "Trident Defense Associates", "Tropic Air Charter", "Les Affreux",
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
