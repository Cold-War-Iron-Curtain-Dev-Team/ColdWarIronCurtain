# Ledger: PRC_70s

## Shared-file edits

### 1. `localisation/english/focus_l_english.yml` lines 2671-2676: delete
Reason: these six PRC_70s focus keys now live (with real titles and descriptions) in `localisation/english/PRC_focus_l_english.yml`; leaving them causes duplicate-key errors.

old text:
```
 establishment_of_the_Central_Organizational_and_Propaganda_goup:0 "Establishment of the Central Organizational and Propaganda goup" # AUTO name from id
 reconstruction_of_tangshan:0 "Reconstruction of tangshan" # AUTO name from id
 reconstruction_of_the_beijing_shanhaiguan_rairoad:0 "Reconstruction of the beijing shanhaiguan rairoad" # AUTO name from id
 request_for_international_aid:0 "Request for international aid" # AUTO name from id
 send_PLA_troops_for_earthquake_relief:0 "Send PLA troops for earthquake relief" # AUTO name from id
 send_relief_to_the_victims_ourselves:0 "Send relief to the victims ourselves" # AUTO name from id
```
new text: (delete the six lines)

No other shared-file edits. The `shared_focus = tangshan_earthquake` line was removed from the owned focus file; no shared_focus definition exists anywhere, so there is no shared file to edit. `CWIC_focus_tree_transitions.txt` is unchanged and still loads PRC_70s.

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| PRC_70s_US_visit_accepted / _declined (global) | prc.230 (USA) | PRC_70s Nixons_ice_breaking_visit_to_china available/bypass | USA accepted/declined the envoy invitation |
| PRC_70s_sino_us_rapprochement (country flag on PRC and USA) | Nixons_ice_breaking_visit_to_china | none yet; suggested: USA_70s_Diplomacy.txt USA_70s_Recognize_the_PRC | The President visited China |
| PRC_JAP_normalized / PRC_JAP_normalization_refused | prc.232 (JAP) | none (record for other trees; PRC reply shown via prc.231) | Japan normalised relations |
| PRC_KPA_aid_70s / PRC_KPA_aid_refused_70s | prc.234 (KPA) | none (record for other trees; PRC reply shown via prc.231) | DPRK accepted Chinese aid |
| PRC_PAK_arms_70s / PRC_PAK_arms_refused_70s | prc.236 (PAK) | none (record for other trees; PRC reply shown via prc.231) | Pakistan accepted arms |
| PRC_TZN_tazara / PRC_TZN_tazara_refused | prc.238 (TZN) | none (record for other trees; PRC reply shown via prc.231) | TAZARA railway built |
| PRC_AFG_advisors_70s / PRC_AFG_advisors_refused_70s | prc.240 (AFG) | none (record for other trees; PRC reply shown via prc.231) | Afghanistan accepted advisers |
| PRC_tangshan_earthquake | prc.203 | tangshan_earthquake available | The earthquake struck |
| CWIC_volunteers_to_VIN | Vietnam-support focuses | existing AI volunteer logic | AI intent to send volunteers to VIN |
