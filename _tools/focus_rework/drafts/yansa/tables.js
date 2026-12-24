const EV=[
['1949.12.09','Lu Han goes over in Kunming','Event; the remnants head south','None'],
['1950.01.15','The 93rd Division crosses into Kengtung','BUR_kmt_pulse spawns group 11','MYR_The_Kuomintang_Invasion'],
['1951.05.01','First incursion into Yunnan fails','Result event of Strike Yunnan; small chance of Victory in Yunnan','YAN_Victory_In_Yunnan / YAN_Failure_in_Yunnan (focuses)'],
['1952.08.01','Second incursion fails','Result event of The Second Incursion','None'],
['1953.04.23','UNGA resolution 707','BRM F2; Washington Disowns Us answers it','CHI_reaction_to_burmese_un_complaint'],
['1953.11.07','First evacuation begins','The Evacuation Flights','KMT_BURMA.10 (fake evacuations)'],
['1954.05.30','Li Mi declares the army dissolved','Dissolve in Name','None'],
['1961.01.26','Operation Mekong takes Mong Pa Liao','BRM F7; the second evacuation fork','None'],
['1961.03.17','Second evacuation to Taiwan','The Second Evacuation','None']];
const MV=[['1951 onwards (off-history)','Victory in Yunnan: YANSA_50s_Victory (69 focuses)','redraft after this pilot: 59 undefined events, no localisation'],
['1961 onwards','The 3rd and 5th Armies at Mae Salong; the Golden Triangle','SIA and LOS 1960s content'],
['1962 onwards','Shan State Army and Khun Sa','not in any tree']];
const DF=[
['No localisation','KMT_Burma_50s: 99 of 99 focuses without a title or description','Every focus written'],
['Undefined events','YAN_50s_Victory: 59 calls to YANSAb, YANSAc, YANSAm, YANSA_OPIUM events that do not exist','Redraft the victory tree'],
['Flat money','KMT_Burma_50s: 7 cwic_change_money calls; YAN_50s_Victory: 1','The Opium Economy objectives'],
['Removed identifiers','KMT_Burma_50s: 12 (corruption_idea_calc and old policy ideas)','Opium spirit with a stability price'],
['Undefined icons','KMT_Burma_50s.txt:236 GFX_goal_generic_army_artillery2; :1086 GFX_focus_generic_military_mission','Defined generic sprites'],
['Empty rewards','YAN_The_Outbreak_of_the_Korean_War; YAN_Increase_Military_Deployment_in_Yunnan','Cut; Korea read by Operation Paper'],
['Stub call','YAN_50s_Victory.txt:726 reduce_famine_modifier','Existing famine modifier'],
['Undefined idea','YAN_50s_Victory.txt:1343 Aggressive_Campaign','Defined idea or cut'],
['Three roots, no order','Restoration Army, YANSA and Korean War roots, all cost 7, no dates','One root, dated focuses on the historical path'],
['No AI weighting','0 of 4 forks','Every fork weighted']];
const INB=[
['ROC: Supply YANSA (KMT_Taiwan50s.50)','ROC_50s.txt','Supply from Taipei'],
['ROC: Reaction to the Burmese UN Complaint','ROC_50s.txt','Answer the Four Nations'],
['USA: Korean_War_Yan.1 / .5','America_1950s_Expansion.txt','Operation Paper'],
['SIA: Airdrop Supplies, Intensify Support, Fund Opium Operations','SIA_50s.txt','Phao\'s Police, Thai Military Access'],
['SIA: Complete Collapse of YANSA','SIA_50s.txt','Across the Mekong'],
['TIB: Approach the Kuomintang (GHW_TIB.3)','TIB_1950s.txt','Friends of Free China (answer event)'],
['IND: Support / Aid the KMT in Burma (off-history)','INDIA_50s.txt','Friends of Free China'],
['BRM (draft): Complain to the UN, Operation Bayinnaung, Operation Mekong','BRM foreign policy','Answer the Four Nations, Arms for the KNDO, the evacuation fork']];
const FLG=[
['korean_war','KPA_50s_Korean_War','Operation Paper, A Second Front for Korea'],
['SEATO_Founded','America_1950s_Expansion','Washington Disowns Us'],
['BUR_kmt_spawned, BUR_kmt_war','Burma_Effects','tree start; BUR_kmt_war has no reader today'],
['ROC_Victory','PRC_scripted_effects','the tree is not loaded'],
['YAN_dissolved_in_name (new)','Dissolve in Name','BRM D16, SIA content'],
['YAN_evacuated / YAN_across_mekong (new)','the evacuation fork','SIA and LOS 1960s content']];
