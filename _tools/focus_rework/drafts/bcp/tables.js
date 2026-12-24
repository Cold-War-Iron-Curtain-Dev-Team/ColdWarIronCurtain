const EV=[
['1949.05.23','Bookmark: the party in revolt since March 1948','Opens the tree','history BCP'],
['1950.05.19','The Tatmadaw retakes Pyay','Event; Into the Pegu Yoma answers it','BCP_50s_Fortify_Payay (no date)'],
['1956.04.27','The 1956 election (the NUF takes a third)','Burma_Elect.2 on the BRM side; A Clean Campaign weights it','BCP_50s_The_1956_General_Elections (focus)'],
['1958.06.09','U Nu survives the no-confidence vote','BRM A10a reads Prop Up U Nu','None'],
['1958.08.01','Arms for Democracy','BRM D8 sends the offer; Refuse or Lay Down Arms','None'],
['1958.10.28','The caretaker government','BRM A11a; Combat Militarist Influence answers it','BCP_50s_Combat_Growing_Military_Influence'],
['1960.01.01','BCP_60s loads','CWIC_focus_tree_transitions','BCP_60s']];
const MV=[['1962 to 1963','The Ne Win coup and the Revolutionary Council\'s peace talks','BCP_60s'],
['1967 to 1968','The Cultural Revolution in the Yoma and Than Tun\'s assassination','BCP_60s (BCP.9)'],
['1968','The Northeast Command from China','not in any tree']];
const DF=[
['One cost for everything','BCP_50s: 122 focuses at cost 5 (25 days), 3,050 days','Bands of 35 and 50 days; 59 clicked, 31 on the historical path'],
['No AI weighting','0 of 2 forks with ai_will_do; no BCP AI plan','Every fork weighted'],
['Removed identifiers','BCP_50s.txt:1380-1384 policy_media_temp_*; 2761-2765 policy_minorities_temp_*','swap_*_ideas with the target variable'],
['Old social step','BCP_50s.txt:1316 increase_women_policy','policy_target_temp + swap'],
['Undefined character','BCP_50s.txt:1161 mao_zedong_thought','The leader trait from the PRC files'],
['Missing title','BCP_50s_Re-Establish_Relations_with_the_KNLA (hyphen breaks the key)','Rename the key; id kept'],
['Duplicate position','BCP_50s_U_Nu_s_Fall_From_Grace and BCP_50s_Start_The_Liberation_War both at x30 y18','One focus'],
['No central mechanic in the tree','BCP_50s touches the struggle meters in 4 focuses','Every front focus moves group meters or front levels'],
['Election focuses','The 1956 General Elections, The 1958 Elections as clicked focuses','Events on the BRM side; BCP chooses how to campaign'],
['Copied branch','HUK_50s copies BCP_50s_Construct_the_Burmese_Partisan_Web and Utilize Agricultural Planes','Report to the Philippines family'],
['Tier 3 military columns','Air force, ground force and partisan columns (15 focuses)','The People\'s Army objectives']];
const INB=[
['BRM (draft): Arms for Democracy','new event to BCP','Refuse Arms for Democracy / Lay Down Arms'],
['BRM (draft): Govern with the NUF\'s Votes','reads BCP flag','Prop Up U Nu'],
['PRC_SOV 60s: Aid Moderates in the White Flag Faction','PRC_SOV_60s.txt','A Party of Cadres (read by BCP_60s)'],
['SOV Stalin: Integrate Asia into the Eastern Bloc','SOV_Stalin_tree.txt','Moscow\'s Line'],
['MLA: Establish New White Flag Faction Cells','Shared_MLA_MQJ.txt','Malayan Comrades'],
['IND 60s: Hold Discussion with Burmese Groups','INDIA_60s.txt','The Calcutta Comrades'],
['YAN (draft): Ally with the Karen','competes for group 2','Talks with the KNDO']];
const FLG=[
['BUR_kmt_spawned','Burma_Effects','Fight the KMT First'],
['BRM_five_principles, BRM_PRC_border_treaty (BRM draft)','BRM foreign policy','Request PLA Help, Beijing Chooses Rangoon'],
['Indochina_War_Over','Indochina content','The Viet Minh\'s Example'],
['BCP_nuf_backed_nu (new)','Prop Up U Nu','BRM A10a'],
['BCP_arms_refused (new)','Refuse Arms for Democracy','BRM D8 result, BCP_60s']];
