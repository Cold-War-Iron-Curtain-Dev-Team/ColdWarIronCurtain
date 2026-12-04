# INO_50s_cabinets ledger

## Shared-file edits

### 1. `Cold War Iron Curtain/common/decisions/Indonesia.txt` (7 occurrences: lines ~163, 225, 303, 365, 436, 498, 2414)
- old text: `Increase_credit_rating_progress = yes`
- new text: `increase_credit_rating_progress = yes`
- reason: the scripted effect is `increase_credit_rating_progress` (lowercase, `IC_Financial_Scripted_Effects_for_Content.txt:47`). The capitalised call is undefined, so these Indonesian decisions never add credit rating progress. Same fix already made in the owned focus files.

### 2. `Cold War Iron Curtain/localisation/english/CWIC_progression_tooltips_l_english.yml` (optional)
- `INO_The_Fallout_trigger_tt` is no longer used (the focus now uses `INO_Fallout_Neutral_trigger_tt` in `INO_focus_l_english.yml`). Its text says the Neutrality path never completes, which is now false. Delete the line or leave it unused. No functional effect.

No other shared-file edits.

## Hooks (created)

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `ino_malaya.1` (MLA country event) | `INO_Recognize_Chin_Peng` | MLA (answers) | Indonesia offers recognition; accept signs a NAP |
| `INO_MLA_Recognition_Accepted` (INO flag) | `ino_malaya.1` option a | `INO_Trade_Treaty_With_Communists` | Kuala Lumpur accepted Indonesian recognition |
| `INO_MLA_Recognition_Refused` (INO flag) | `ino_malaya.1` option b | `INO_Trade_Treaty_With_Communists` bypass | Kuala Lumpur refused |
| `INO_Malayan_Trade_Accord` (timed idea, both INO and MLA) | `INO_Trade_Treaty_With_Communists` | none | 730-day trade accord |
| `INO_Malaya_Has_Fallen` | `INO_The_Fall_of_Malaya` | none yet | Indonesia has reacted to the fall of Kuala Lumpur |
| `INO_Backs_British_Singapore` | `INO_Support_British_Singapore` | none yet | Indonesia backs British Singapore |
| `INO_Azahari_Contacted` | `INO_Contact_With_Azahari` | none yet | Indonesia is in contact with the Brunei People's Party |
| `INO_Supports_North_Kalimantan` | `INO_Support_United_North_Kalimantan_Ideas` | none yet | Indonesia claims British Borneo |
| `INO_Papua_Taken_To_UN` | `INO_Press_on_the_Papua_Issue` | none yet | West Irian put to a UN vote |

## Hooks (wanted)
- MLA, BRU, SWK, NBO trees: read `INO_Supports_North_Kalimantan` / `INO_Azahari_Contacted` (Konfrontasi prelude), and `INO_MLA_Recognition_Accepted` for MLA foreign policy.
- HOL 1950s tree: read `INO_Papua_Taken_To_UN`.
