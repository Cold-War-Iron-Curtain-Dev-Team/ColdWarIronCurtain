const EV=[
['1949.06.16','Ngo Dinh Diem\'s manifesto','React to Ngo Dinh Diem\'s Manifesto (dated)','VIN_Ngo_Dinh_Diem_Manifesto (undated, row 3 of a chain)'],
['1949.09.08','Death of Nhuong Tong','Event behind Assassinate Nhuong Tong','None'],
['1949.09 to 10','Tran Ngoc Danh\'s letters','Tran Ngoc Danh\'s Letters; event VIN_Danh.1','VIN_Danh.1 (no focus)'],
['1950.01.01','First Trade Union Conference','The First Trade Union Conference','None'],
['1950.01.30','Ho leaves for Beijing and Moscow','The Beijing-Moscow Journey (VIN_FORPOL, under A Red Sun Over China)','VIN_1950_Trip_Beijing_Moscow (root child)'],
['1950.05','Tang Tuyet Minh\'s letter','Event chain started by Take the People as Our Foundation','Drawio focus Fate of Tang Tuyet Minh'],
['1950.09.05','The Tran Du Chau affair','Tran Du Chau Corruption Allegations, Execute Chau','None'],
['1951.02.11','Second Party Congress; the ICP split into three parties','The Second Party Congress, The Fate of the Indochinese Union','VIN_Dai_Hoi_II'],
['1956.10','Truong Chinh resigns over land reform; Ho Chi Minh holds the post until 1960','The Succession Question opens after land reform and Nhan Van','VIN_The_Successor_Question (about 1959)'],
['1960.09.10','Third Congress elects Le Duan First Secretary','Empower Le Duan, The Third Party Congress','VIN_Dai_Hoi_III'],
['1951.03.03','Viet Minh and Lien Viet merge','Found the Lien Viet Front','VIN_Merge_Viet_Minh_Lien_Viet'],
['1953.03.05','Stalin dies','The Fate of Stalin, The Death of Stalin','VIN_Reign_of_Stalin / VIN_The_Death_of_Stalin'],
['1953.12.04','Land reform law','Land Reform Decree No. 197-HL','VIN_Land_Reform_Du_Luat_197_HL'],
['1956.09.20','First issue of Nhan Van','The Nhan Van-Giai Pham Affair','VIN_Nhan_Van_Giai_Pham_Affair'],
['1960.09.05','Third Party Congress','The Third Party Congress','VIN_Dai_Hoi_III']];
const MV=[
['1949 onwards','Bamboo Diplomacy','VIN_50s.txt political chain; under Eyes Upon the World in VIN_FORPOL'],
['1950 onwards','Establish International Ties','VIN_50s.txt; needs Bamboo Diplomacy and Our Socialist Brothers in VIN_FORPOL'],
['1950 onwards','Support the Lao Issara and Khmer Issarak','VIN_50s.txt; between A New Order in Indochina and the Laos and Cambodia branches in VIN_FORPOL'],
['1950 onwards','Beijing-Moscow and Nanking-Moscow Journeys','VIN_50s.txt; under A Red Sun / A White Sun Over China, which own the China fork (the drawio\'s Fate of Mainland China folds into The Giant in the North)'],
['1950 onwards','Found the General Political Department; Learn from the Kuomintang Party-State Model','under the two journeys in VIN_FORPOL'],
['1950 onwards','Status of Vietnamese-American "Friendship", Deer Team or Wary, Truman or the Socialist Bloc','drawio political tree; under Eyes Upon the World in VIN_FORPOL. Truman still makes Accept Multi-Partyism available']];
const DF=[
['Drawio: impossible focus','"Re-founding" the Party needed Maintain the Lien Viet Front and was exclusive with it','Both need Lien Viet or Multi-Partyism and exclude each other'],
['Drawio: orphan','Enpowering Le Duan had no parent (arrow ends on a loose point)','Under Chinh Huan, exclusive with Keep Truong Chinh\'s Powers'],
['Drawio: two General Secretaries','National Patriotic Struggle and Chinh Huan were not exclusive','All three lines exclude each other'],
['Drawio: one-option fork','The class line had only Hoang Quoc Viet','Second option: Empower the Trade Union Cadres'],
['Drawio: no parents','Second Party Conference, Fate of Stalin, Trade Union Conference, Land Reform, Indochinese Union, Nhan Van, Third Party Conference','Each linked and dated (see the timeline)'],
['Drawio: unclear AND/OR','HCM Youth (6 parents) and Intelligentsia (5 parents); a no-arrow line between them','Each needs one of each pair plus Take the People as Our Foundation'],
['Drawio: date order','Stalin\'s death (1953) gated the 1951 party re-founding','Stalin fork stands beside the 1951 chain and gates land reform'],
['Drawio: spelling','Enpowering, Assasinate, Implimenting, Strenght, Couper','Fixed in the names'],
['Current: anachronism','VIN_Learning_Hundred_Flowers_Campaign (1956 campaign) gates the 1951 Congress','Replaced by the Kuomintang Party-State Model'],
['Current: five-way succession','VIN_The_Successor_Question 5-way exclusive','The Succession Question: three lines, two leaders each, after land reform and Nhan Van'],
['Draft 2: Congress and Stalin split apart','Stalin fork hung off the side; the Union sat after the succession','Congress and Stalin mirrored under the Trade Union, both feeding Maintain / Re-found (as in the drawio); the Union under the 1951 Congress'],
['Current: corridors','Destroy Reactionary Thoughts chain 8 deep; Cultural Liberalization 4 deep; Under Political Discipline / Unity chains 3 deep','2x2 forks that merge'],
['Current: foreign policy in politics','Bamboo Diplomacy, International Ties, Lao Issara and Khmer Issarak, the two journeys','Moved to VIN_FORPOL'],
['Draft 1: long prerequisite lines','Dashed lines across the tree into the Second Congress, Stalin, land reform, the Union, Nhan Van, the Third Congress and the VCP','Availability checks on completed focuses (shown in the tooltip)'],
['Draft 1: lone focus','Fate of Tang Tuyet Minh stood alone beside the Trade Union fork','Folded into an event chain from Take the People as Our Foundation']];
const INB=[
['SOV: permission for the Danh coup (SOV_Permit_Danh_Coup)','VIN_Danh events','Support the Anti-Ho Stalinist Coup'],
['USA: Re-establish the Deer Team (USA_50s_Reestablish_Deer_Team)','USA_FP_50s.txt','Host the New Deer Team'],
['USA: backing for VIE or FRE','USA trees','Wary of the American Imperialist Agenda'],
['VIN to USA: Ho\'s telegram to Truman (new)','new event','Pursue Closer Ties with Truman']];
const FLG=[
['CHI / PRC existence','Chinese civil war','Fate of Mainland China (bypass), the two journeys'],
['SOV leader alive','world state','The Fate of Stalin'],
['VIN_Backs_Danh / VIN_Backs_Ho','VIN_Danh.1 / the coup fork','Stalinist path, power-struggle minigame'],
['VIN_Danh_Coup_Succeeded','VIN_STL_Pull_The_Trigger','hides the Second Party Congress; opens General Secretary Tran Ngoc Danh'],
['Pursue Closer Ties with Truman (VIN_FORPOL)','VIN_FORPOL','Accept Multi-Partyism (availability)']];
