# INO_50s_cabinets report (Tier 2)

Status: **done**. Every finding is a row in `INO_50s_cabinets_audit.csv` (64 rows).

## What the family is
Hatta (RIS, Dec 1949) → Natsir (indonesia.5) → Soekiman (indonesia.8) → Wilopo (soekiman.4) → end (no Ali tree). Each cabinet tree imports the shared `INO_Military_50s` (APRI: navy, army, air) and `INO_Malaya_Fall_50s` (only if MLA holds Kuala Lumpur). `INO_LIB_50s` is **dead**: its only loader `indonesia_lib.1` needs `Liberal_Indonesia`, whose only setter is commented out (`events/Indonesia.txt:616`). Not reworked (brief section 3).

## Changes by branch
- **Cabinet handovers:** Natsir, Soekiman and Wilopo trees now load with `keep_completed = yes`, so the shared Military/Malaya branches are no longer wiped (and their rewards re-earned) on each cabinet change. soekiman.4 completes The Fallout before swapping. The Seek Neutrality path now ends the Soekiman cabinet (was a softlock).
- **Scripted effect:** `INO_Armed_Forces_Capability_Change_Effect` zeroes each temp change after applying it; two calls in one block (e.g. Marine Corps) no longer double-apply.
- **Hatta:** credit-effect typo fixed (8 calls); party support bugs fixed; 5 flat-money calls removed; free factories → development progress and light consumer industry.
- **Natsir:** 8 flat-money calls converted (corruption, consumer industry, dev progress, development policy, army spending); tooltips on DPR-trust and cabinet flags; AI on 3 forks; Dutch guards; Review waits for the Dutch answer; inflated stability/PP trimmed.
- **Soekiman:** 9 flat-money calls converted; removed `policy_union_temp_5` → workers law swap; party support scale fixed; Seek Neutrality visible, AI-weighted, ends the cabinet.
- **Wilopo:** 5 empty rewards filled; Press on the Papua Issue queues a UN vote on West New Guinea (action 9); free office parks/slots → service step / dev progress; tourism moved from Phongsaly (Laos) to Bali; flag tooltips.
- **Malaya (shared):** 9 empty rewards filled; Recognize Chin Peng is two-ended (new events ino_malaya.1-3, NAP on accept); trade accord idea on both sides; free factories for MAL/SGP removed; Sabah guarantee fixed to North Borneo; existence checks everywhere.
- **Military (shared):** 13 flat-money calls → navy/air/army spending steps or removed; supplier existence checks on Soviet/American purchases; Death of Sudirman can no longer softlock both chief-of-staff paths; empty Swa Bhuwana Paksa filled; AI on all 5 forks; 44 descriptions.
- **Events/ideas:** 7 flat-money calls converted (inflation, credit, army step); Economic Boom on_add cash removed; New Economic Benefits PP 0.50→0.10; new timed idea `INO_Malayan_Trade_Accord`.

## Counts (live trees; LIB excluded, dead)

| | Before | After |
|---|---|---|
| Focuses | 167 | 167 |
| Days (cost × 5) | 2,560 | 2,560 |
| Empty rewards | 16 | 0 |
| Missing desc (lint) | 59 (+45 empty strings) | 0 |
| Flat-money calls (focus+event+idea) | 56 | 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic (spending/tax/dev/credit/corruption/inflation/CI/UN/social law) | ~22 | ~60 |
| Distinct modifiers in family spirits | 52 | 55 |
| Permanent spirits (start → Wilopo end, main path) | 4 (Independence or Death, Madiun, Federalism, Roem-Roijen*) → ~6 | unchanged (proposed fix in audit) |
| Diplomacy focuses (two-ended) | 4 | 7 |
| Forks with AI weighting | 3 / 22 | 22 / 22 |
| Lint FAIL (family) | 235 | 88 (all in dead LIB tree) |

\* approximate; spirits counted by reading the ideas file, not in game.

## Mandatory checks
1. Removed paths: no focus id, event fire, flag, `load_focus_tree` or idea removal. Removed only flat money, instant buildings/slots, `policy_union_temp_5` (replaced by `swap_workers_ideas`), one industry tech bonus, Pardon APRA's variable-sized PP/manpower. `INO_The_Fallout_trigger_tt` is now unused (ledger). OK.
2. Tags used: HOL, USA, SOV, ENG, MLA, MAL, SGP, SWK, BRU, NBO, SMK, DAR, WPA: all in `common/country_tags`. OK.
3. No `has_building`. OK. 4. No `free_building_slots`. OK.
5. No `$PARAM$`; all effects use temp variables. OK.
6. No `relative_position_id` in the family. OK. 7. No `for_each_scope_loop`. OK.
8. Scopes: dev progress inside state scopes; `add_opinion_modifier` and `diplomatic_relation` in the right country; `send_equipment` from ROOT. OK.
9. `CWIC_focus_tree_transitions.txt` has no INO entry; swaps are event-driven and were re-checked. OK.
10. No new pulse logic. OK.

Lint: 0 FAIL / 0 WARN on all touched files. `check_generated_content.py` crashes on `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py`: outside my files.

## Cuts and merges
None.

## Art needed
None new; all icons reused. Malaya/Military icons are borrowed from other countries (e.g. `GFX_usa80_*`, `GFX_PRC_50s_*`) and would benefit from INO art.

## Not verifiable without the game / historical doubts
- `has_variable` vs `check_variable` on temp vars in the armed-forces effect (now `check_variable`, which reads 0 for unset).
- AI historical picks: Strive for National Leadership, Simatupang, Pardon APRA, American ships, Soviet MiGs (MiGs arrived 1958+).
- UN action 9 expects `un_q_target` = beneficiary (read from UN_RESOLUTION.13 text).
- `cwic_add_development_progress` has no built-in tooltip; custom tooltips name the states.

## Suggestions (not built)
- An Ali Sastroamidjojo (1953-55) cabinet tree: Bandung Conference, first West Irian UN debate, 1955 election; Wilopo currently ends the chain.
- Time or merge the two permanent MIO spirits to keep 3-4 permanent spirits.
- Cut Military focus costs from 5 to 3 points.
- Konfrontasi hooks in the MLA/Borneo trees reading the new flags.
- Decide whether to revive or delete the dead LIB tree.
