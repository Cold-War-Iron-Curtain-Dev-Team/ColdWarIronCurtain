# Ledger: ITALY_1950s

## Shared-file edits

### 1. `Cold War Iron Curtain/localisation/english/focus_l_english.yml`
- old text (line 2205):
```
 ISA_Esercito_Italiano:0 "L'Esercito Italiano"
```
- new text: (delete the line)
- reason: key moved to `ITA_focus_l_english.yml` (same text). Until deleted, lint reports a duplicate loc key.

No other shared files changed.

## Hooks

| Flag / event | Setter | Reader | Meaning |
|---|---|---|---|
| `ita_diplo.1` (USA) | `ITA_Strengthen_American_Relations` | USA answers; accept puts ITA in USA sphere | Italy asks to join the American sphere |
| `ita_diplo.4` (USA) | `ITA_State_Visit_to_Washington` | USA answers; accept gives ITA `american_aid` 365 days | Scelba aid request |
| `ita_diplo.7` (YUG) | `ITA_Call_for_Negotiations` | YUG answers; accept: 756 to ITA, 1673 to YUG | London Memorandum partition of TRS |
| `ITA_YUG_war` (country flag, ITA) | `ita_diplo.9` option a (YUG refused) | `common/decisions/trieste_crisis.txt` `sieze_trieste` / `sieze_capodistria` | Italy may take Trieste by force (previously only set by test event ITA_trieste.5) |
| `ita_annexed_trieste` (global) | `ita_diplo.7` accept | nobody (already set by YUG_trieste.2) | Trieste is Italian |
| `ita_diplo.10` (SOV) | `ITA_Soviet_Economic_Aid` | SOV answers; accept: 1bn loan from SOV + SOV sphere | Popular Front asks Moscow for credits |
| `ITA_VOTE_YES` / `ITA_VOTE_NO` (global) | Treaty of Paris, Messina Conference, Rome Protocols, Euroscepticism | `common/decisions/ECSC.txt` mission timeout | Italy's vote in the FRA-launched ECSC/EEC ballots |
| `EEC_Formed`, `consultation_econ` (country, ITA) | Rome Protocols / Messina (late accession) | `FRA_1970s.txt`, `IC_FRA_localisation.txt` | Italy is in the EEC |
| `founded_eni` | Establish ENI, Empower ENI | `IC_Manufactorers.txt` `Eni` available | unchanged meaning |

## Wanted (not built)
- PRC end for `ITA_Recognize_the_PRC` (recognition event + flag the PRC tree could read).
- YUG_50sR could read `ita_annexed_trieste` to bypass `YUG_reaffirm_our_claim_on_trieste`.
