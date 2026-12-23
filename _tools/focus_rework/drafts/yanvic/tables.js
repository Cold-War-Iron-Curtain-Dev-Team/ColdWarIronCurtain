const EV=[
['1951.08.01','Earliest Victory in Yunnan','Strike Yunnan\'s result event in the YANSA draft','YAN_Victory_In_Yunnan (focus) / KMT_BURMA.2'],
['1953.07.27','Korean armistice: the PLA is free','Proposed event The PLA Returns; Hold the Salween Line','None'],
['1959 to 1960','The drought, beside the Great Leap famine','Event; the drought branch','YAN_The_Yunnan_Drought (focus)'],
['1961 to 1965','Taipei\'s Project National Glory','Project National Glory','YAN_Begin_Operations_for_Project_National_Glory']];
const MV=[['after 1962','A KMT Yunnan into the 1960s','no tree']];
const DF=[
['Undefined events','59 calls to YANSAb, YANSAc, YANSAm, YANSA_OPIUM events that do not exist; only 5 events in YANSA_Events.txt','Each kept event written; the rest cut'],
['No localisation','69 of 69 focuses','Every focus written'],
['Uniform cost','69 focuses at 50 days, 3,450 days','Bands of 35 and 50 days; 56 clicked'],
['Stub call','YAN_50s_Victory.txt:726 reduce_famine_modifier (zz_unimplemented_placeholder_effects)','Remove or reduce famine_dynamic_modifier directly'],
['Undefined idea','YAN_50s_Victory.txt:1343 Aggressive_Campaign','Defined idea or cut'],
['Empty reward','YAN_Increase_Military_Deployment_in_Yunnan','Hold the Salween Line'],
['Disconnected roots','Four roots (Lost Army, Opium, Victory, Drought) with nothing joining them','One root; army and opium as objectives; the drought as an event'],
['Afghan dealers','YAN_Contact_Afghani_Dealers: no partner, no history','Hong Kong buyers objective']];
const INB=[
['ROC: Supply YANSA (KMT_Taiwan50s.50)','ROC_50s.txt','Arms from Taipei objective'],
['SIA: Airdrop Supplies to YANSA, Intensify Support','SIA_50s.txt','Phao\'s Police objective, Relations with Bangkok'],
['YAN draft: Strike Yunnan','KMT_Burma_50s','loads this tree'],
['Outbound kept: YANSAb.3 (SIA), YANSAb.6 (LOS), YANSAb.34 (USA, ENG, FRA), YANSAb.37, YANSAc.3/.7/.14 (CHI)','to write','the focuses that send them']];
const FLG=[
['YAN_Victory_In_Yunnan','KMT_Burma_50s / KMT_BURMA.2','loads the tree'],
['famine_dynamic_modifier','The Yunnan Drought event','The drought branch'],
['opium_economy_dynamic_modifier','The Opium Economy objectives','tiers'],
['YAN_provisional_republic (new)','Declare the Provisional Republic','CHI, PRC, BRM answers']];
