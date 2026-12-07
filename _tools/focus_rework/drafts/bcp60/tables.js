const EV=[
['1960.01.01','BCP_60s loads','CWIC_focus_tree_transitions','BCP_60s'],
['1960.02.06','U Nu wins the election','Event; Against the Pyidaungsu Government','None'],
['1962.03.02','Ne Win\'s coup','burma.1; Denounce or Endorse the Burmese Way','BCP_60s_The_Ne_Win_Military_Dictatorship (root, no date)'],
['1962.07.07','The students\' union building blown up','The Students\' Union','None'],
['1963.07.01 to 11.14','The peace parley','The Peace Parley; Demand Our Terms or Accept','None'],
['1966 to 1967','The Cultural Revolution in the Yoma','The Cultural Revolution in the Yoma (BCP.8)','BCP_60s_The_Burmese_Cultural_Revolution'],
['1967.06.26','Anti-Chinese riots in Rangoon','Beijing\'s Voice answers a new PRC event','None'],
['1968.01.01','The Northeast Command crosses from Yunnan','The Northeast Command','None'],
['1968.09.24','Than Tun killed','Event BCP.9, read from the purge fork','BCP_60s_The_Assassination_of_Thakin_Than_Tun (focus)'],
['1970.11.08','Thakin Soe captured','Leave Thakin Soe to His Fate','BCP_60s_Purge_Thakin_Soe (after victory)'],
['1975.03.15','Thakin Zin and Thakin Chit killed; the Yoma lost','The Yoma Falls / Hold the Pegu Yoma','None']];
const MV=[['1976 to 1989','The KIA alliance, Panghsang years, the 1989 mutiny','no tree'],
['after victory','The People\'s Republic (off-history)','kept here, shortened from 53 to 13 focuses']];
const DF=[
['One cost for everything','BCP_60s: 122 focuses at cost 7 (35 days), 4,270 days','Bands of 35 and 50 days; 74 clicked, 42 on the historical path'],
['No AI weighting','0 of 8 forks with ai_will_do','Every fork weighted'],
['History as focuses','Than Tun\'s assassination is a clicked focus (BCP.9)','An event read from the purge fork'],
['Exclusive halves','The Cultural Revolution and the southern consolidation exclude each other','Both run; the war of liberation is its own off-history branch'],
['Root with no date','BCP_60s_The_Ne_Win_Military_Dictatorship can be done before the coup','Denounce the Burmese Way dated after burma.1'],
['Removed identifiers','6 (policy temp ideas)','swap_*_ideas'],
['Old social steps','increase_women_policy, increase_minority_rights','policy_target_temp + swap'],
['Empty reward','BCP_60s_Ensure_Burmese_National_Security','Cut'],
['Military columns','Ground force, air force and navy (15 focuses) for a guerrilla party','The People\'s Army objectives'],
['Long People\'s Republic half','53 focuses after BRM is gone, the economy alone 28','13 focuses; the objectives carry over']];
const INB=[
['PRC_SOV 60s: Aid Moderates in the White Flag Faction','PRC_SOV_60s.txt:3209','Choose Beijing'],
['TTM 70s: Capture Stray Burmese Weapons Caches','TTM_70s.txt:326','The Thai Comrades'],
['MLA: White Flag cells','Shared_MLA_MQJ.txt','Malayan Couriers'],
['IND 60s: Export the Revolution','INDIA_60s.txt:3772','The Naxalite Example'],
['BRM: Ne Win\'s coup (burma.1)','IC_scripted_effects.txt','Denounce the Burmese Way'],
['PRC: anti-Chinese riots (new)','new event','Beijing\'s Voice']];
const FLG=[
['BUR_COM_electoral_win','Burma election content','The People\'s Republic bypass'],
['global.BUR_ending_taken = 4','BUR_end_struggle_common','The People\'s Republic bypass'],
['BCP_legal_party (new)','Accept the Council\'s Terms','BRM content after 1962 (none yet)'],
['BCP_northeast_command (new)','The Northeast Command','PRC 1960s content']];
