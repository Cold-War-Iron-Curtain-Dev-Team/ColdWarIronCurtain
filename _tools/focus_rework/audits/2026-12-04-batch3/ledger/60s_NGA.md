# 60s_NGA ledger

## Shared-file edits

None required. Everything the rework needs is in the owned files.

### Optional cleanup (proposed, not required)

1. **File:** `Cold War Iron Curtain/localisation/english/NGA_misc_l_english.yml`
   - **Old text** (delete these lines; nothing references them after the rework):
```
 nga.60.tt.1:0 "Will gain §G+$30 billion§!"
 NGA.60.tt.20:0 "We will milk the west of §G+10 Million§!"
 NGA.60.tt.23:0 "§YAll African Marxist-Leninist nations will guarantee each other§!"
 NGA.60.tt.24:0 "The §YDemocratic People's Republic of Nigeria§! joins §YWarsaw Pact§!"
 NGA.60.tt.25:0 "Through cunning diplomacy we will assure ourselves §G25 Million§! in development funding"
 NGA.60.tt.34:0 "We will gain §G$500 Million§!"
 NGA.60.tt.43:0 "We will seize §G$100§! Million"
```
   - **New text:** (none)
   - **Reason:** the flat-money and hidden-guarantee rewards these described were replaced; the new rewards use `NGA_*_tt` keys in `NGA_focus_l_english.yml`. Grep before deleting (only `60s_NGA.txt` used them on HEAD).

2. **File:** `Cold War Iron Curtain/localisation/english/events_l_english.yml`
   - **Old text:** ` nga60.27.a2:0 "wip"` (and ` nga60.27.a: "wip"` if present)
   - **New text:** (none)
   - **Reason:** nga60.27 now uses `nga60.27.accept` / `nga60.27.refuse` (in `NGA_events_l_english.yml`).

## Hooks

| Flag / event | Set by | Read by | Meaning |
|---|---|---|---|
| `NGA_tshombe_talks_accepted` / `_refused` (NGA) | nga60.2 (KAG answer to Negotiate with Tshombe) | nothing yet | Katanga's answer to Balewa's mediation |
| `NGA_african_socialist_bloc` (ANG/MZB/RCG) | nga60.80 accept | `NGA_economic_ties_with_african_marxists` | partner joined the Nigerian-led socialist bloc |
| `NGA_moscow_accepted` / `_refused` (NGA) | nga60.81 (SOV) | nothing yet (wanted: Soviet 60s trees) | Moscow took Nigeria into its sphere |
| `NGA_warsaw_pact_accepted` / `_refused` (NGA) | nga60.82 (SOV) | nothing yet | Soviet faction answer |
| `NGA_turkey_treaty_signed` / `_refused` (NGA) | nga60.78 (TUR) | nothing yet (wanted: TUR 60s tree) | Turkish-Nigerian treaty |
| `NGA_india_front_signed` / `_refused` (NGA) | nga60.79 (RAJ) | nothing yet | Indian-Nigerian front against apartheid |
| `NGA_relief_corridor_accepted` / `_refused` (NGA) | nga60.85 (BFR) | nothing yet (wanted: `BFR_60s.txt`) | Biafra's answer to the relief corridor |
| `NGA_mauritania_refused_ultimatum` (NGA) | nga60.27 refuse (MRT) | nothing yet | Mauritania rejected the ultimatum; NGA holds a war goal |
| `NGA_biafra_reintegrated` (NGA) | nga60.43 (Biafra capitulates) | nothing yet (wanted: a 1970s NGA tree) | federal victory over Biafra |
| `biafran_war` cleared (NGA) | nga60.43 | `NGA_reconstruction`, `NGA_retribution`, Angola_Decisions Biafra missions, wars_on_actions | the Biafran war is over |
| `hausaland_war` cleared (NGA) | nga60.44 | `NGA_rebuild_the_north`, Angola_Decisions Hausaland mission | the Hausaland war is over |
| `CWIC_volunteers_to_DOC` (NGA) | `NGA_send_in_un_peacekeepers` | `common/ai_strategy/Volunteer.txt` DOC block | AI volunteer intent for the Congo |
| nga60.77, nga60.85 (BFR events) | `NGA_bomb_civilian_centers_in_enugu`, `NGA_foreign_aid_for_famine_relief` | Biafra (player or AI) | Biafra's side of the raids and the relief corridor |
