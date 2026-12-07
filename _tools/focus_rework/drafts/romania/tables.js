const EV=[['1949.05.25','Works begin on the Danube-Black Sea Canal','Event; The Canal Labour Camps opens its objective','None'],
['1950.10.01','The ten-year electrification plan','Event; opens The Electrification Plan objective','Electrical Equipment Production (in part)'],
['1951.01.01','The First Five-Year Plan begins','Event; the plan\'s objectives count from here','The First Five Year Plan'],
['1952.08.01','Jewish emigration halted','Event, unless Close the Gates was taken earlier','None'],
['1953.02.18','Ana Pauker arrested','Event after Purge the Muscovite Faction','The Fall of Ana Pauker (Romania_Purge.4, in part)'],
['1953.03.05','Stalin dies','Event; the succession window opens','None']];
const MV=[['1954','Execute Pătrășcanu (the execution itself)','1950s_ROM'],['1954 to 1956','End the SOVROMS','1950s_ROM'],['1956','The Twentieth Congress of the CPSU (empty reward)','1950s_ROM'],['1956','Silence the Opposition, Embrace Destalinization','1950s_ROM'],['1956','Crackdown on Student Protests','1950s_ROM'],['1956 to 1960','The Second Five Year Plan (two copies)','1950s_ROM'],['1958','An End to the Soviet Occupation','1950s_ROM'],['1962','Complete the Collectivization of Agriculture','1950s_ROM'],['1960s','Accept or Reject COMECON Planning, Expand Trading With the West','1950s_ROM'],['1964','Assert Geopolitical Independence, Release Political Prisoners, Offer Amnesty','1950s_ROM'],['1960s','Dismantle the Personality Cult, Reduce Censorship, Begin Liberalization, Consumer Goods Emphasis, Attract East Bloc Tourists','1950s_ROM']];
const DF=[['Two trees tie for Romania','1950s_ROM and ROM_50s_Gheorghe_Georghiu_Dejs: both country = { add = 10 tag = ROM }','One tree; the collectivisation tree becomes the Countryside branch'],
['One tree for 13 years','1950s_ROM: 96 focuses, all cost 10, 4,800 days','1949 to 1953 tree; later content moved to a later tree'],
['No AI weighting','0 of 122 focuses have ai_will_do','Every fork weighted, historical choice marked'],
['All rewards empty','ROM_50s_Gheorghe_Georghiu_Dejs: 26 of 26 focuses','Rewards written in the Countryside branch'],
['Warsaw Pact in 1949','history ROM - Romania.txt: add_ideas Warsaw_Treaty_Organization_member','Remove at 1949 start; the Warsaw Pact is 1955'],
['Borrowed GDR ideas','1950s_ROM: DDR_idea_first_five_year_plan / DDR_idea_second_five_year_plan, 9 uses','The First Five-Year Plan becomes an objective plan'],
['Removed policy ideas','1950s_ROM Reduce Censorship: remove_ideas = policy_media_temp_*','swap_media_ideas with policy_target_temp'],
['Raw manpower transfer','1950s_ROM Facilitate Jewish Emigration: add_manpower -100000 / ISR +100000','Smaller manpower cost and ISR opinion; emigration as a choice'],
['Autonomy instead of spheres','1950s_ROM An End to the Soviet Occupation: SOV set_autonomy free','Sphere effects (and moved to the 1958 tree)']];
const INB=[['SOV (draft): Advisers for the People\'s Democracies','new event to members','Soviet Advisers in the Ministries'],
['SOV (draft): The Joint-Stock Companies','new event to members','Serve the Sovroms / Haggle over the Sovroms'],
['SOV (draft): Credits for the Bloc','new event to members','Haggle over the Sovroms'],
['SOV (draft): Tighten the Cominform Blockade','TUR_SOV.13 and a new member event','The Cominform Line on Tito'],
['SOV (draft): Plan an Intervention','new event to Romania and Hungary','Border Provocations / A Quiet Frontier'],
['SOV (draft): Throw Away the Agreements','new event to members','Shelter the Greek Partisans'],
['SOV (draft): Early Atomic Research objective','reads Romanian uranium','Uranium for Moscow'],
['ROM asks SOV: Purge the Muscovite Faction','new event to SOV','the Soviet Court branch\'s current faction']];
const FLG=[['korean_war','KPA_50s_Korean_War','Aid for Korea, Korean War Orphans'],['Greek Provisional Government at war','Greek civil war content','Shelter the Greek Partisans (bypass when over)'],['hungarian_seperatism','Romania\'s starting idea','The 1952 Constitution, The Hungarian Question'],['SOVROMS','Romania\'s starting idea','Serve the Sovroms, Haggle over the Sovroms'],['Soviet Let Tito Be flag','Soviet draft','Normalise with Belgrade'],['A Soviet-Model Army flag','this draft','Soviet Arsenal: The Armies of the People\'s Democracies']];
