# 50s_TUR report (Tier 2)

Status: **done**. 1 focus added (Korean Brigade), 0 removed, no restructure (well under a quarter).

## Changes by branch
- **Elections/politics:** 1950 election softlock fixed (focus unlocks on `DP_victory_1950`/`CHP_victory_1950` or 1950.6.1, fires TUR_1950_ELECTIONS.1/.2, removes `TUR_peker_legacy`). Result effects moved from the events into the 9 marker focuses (events now only `complete_national_focus`). `TUR_remove_dp_spirits` / `TUR_remove_chp_spirits` stop opposing spirits stacking. `TUR_election_anger` removed by Political Polarisation. Media changes use `swap_media_ideas`.
- **Economy:** free factories become development progress plus a building only if a slot is free; Garzan 6 oil in Batman; private mines give chromium; research slot to education step; economic model, tax and inflation via CWIC effects; TPAO and Planning Board spirits timed.
- **Military:** spending steps and experience on the roots; War College slot to XP + spending; forts cut to level 3; US equipment gated on `TUR_us_arms_ready` (NATO or US alignment) and bypassed without a USA.
- **Diplomacy:** NATO via `NATO_motion_to_join`; new TUR_Korean_Brigade (UNCOM flags/counter); Baghdad Pact proposal TUR_FOR.18; US alignment TUR_FOR.19 (adds US sphere); US bases TUR_FOR.20; Arab advisors TUR_FOR.22; replies .21/.23; TUR_FOR.11 scope bug fixed; Seize Northern Syria now claims and declares war.
- **Cyprus:** gated on `cyprus_emergency`; TMT aid written to ENG scope.
- **Loc:** descriptions for all 123 focuses, titles fixed, 29 tooltips, event loc for TUR_FOR.18-23, TUR_MKE.

## Counts
| Metric | Before | After |
|---|---|---|
| Focuses | 122 | 123 |
| Total days | 6,100 | 3,640 |
| Empty rewards | 9 (+116 empty stubs) | 0 |
| Missing descriptions | 122 | 0 |
| Flat money / influence | 0 / 0 | 0 / 0 |
| Forks with AI weighting | 0/16 | 16/16 |
| Diplomacy focuses (two-ended) | ~14 (2) | 15 (7) |
| Free states/cores | 5 states | 0 |
| Research slots granted | 3 | 1 (Treaties of Cooperation) |
| Permanent spirits at end, CHP path | ~8 | ~5-6 (shared ladders) |
| Permanent spirits at end, DP path | ~6 | ~4 |
| Lint FAIL / WARN | 44 / 126 | 0 / 0 |

## Mandatory checks
1. Removed paths: event-side idea/inflation effects moved into marker focuses (same outcomes); `Free_Market_Economy1` was undefined; free state transfers in Seize Northern Syria replaced by claims + war; no flags, focus ids or events removed; external readers of TUR focus ids (TUR_decision_categories, 0_dynamic_modifiers) still resolve (no ids renamed).
2. Tags: TUR USA ENG FRA GRE PDG ISR EGY SAU IRQ SYR PAK PER OMA KOR, all defined.
3. No `has_building`. 4. `free_building_slots` only on state buildings (refinery, steel, agri, power plant, arms, dockyard, air_base). 5. No `$PARAM$`. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: development in state scope; `add_to_sphere` in TUR scope; TMT variable in ENG; TUR_FOR.11 fixed. 9. Transitions file has no TUR entry; unaffected. 10. No pulse logic.
- `check_generated_content.py`: PASS (11 generated files, 680 effects). It needs `PYTHONPATH="_tools/companies;_tools"` here; without it, it fails on `import check_unset` (tool issue, not this family).
- Layout: Korean Brigade at (31,7), no overlaps.

## Hooks
See ledger: TUR_Elections.1 could complete the 1950 focus; Greek Cyprus flags are set in GRE scope; USA_50s_Invite_Turkey could read `TUR_applied_to_NATO` / `TUR_Korean_Brigade_Sent`; new readable flags listed.

## Cuts and merges
None. 116 empty reward stubs deleted.

## Focuses needing art
TUR_Korean_Brigade uses GFX_Gre_send_support_Korea (placeholder; a Turkish one would be better).

## Unverifiable without the game
- That UNCOM flags and `UNCOM_ground_count` match the decision's expectations at runtime.
- AI acceptance rates for TUR_FOR.18/19/20/22.
- Air base `free_building_slots` behaviour.

## New files
- `common/scripted_triggers/TUR_scripted_triggers.txt`
- Outputs: `50s_TUR_audit.csv`, `reports/50s_TUR_report.md`, `reports/50s_TUR_commit.txt`, `ledger/50s_TUR.md`

## Suggestions
- Move the Turkish ladders out of New_Ideologies_Ideas.txt into cold_war_turkey.txt, so the CHP spirits can be timed.
- Remove the orphan events TUR_1950_ELECTIONS.0 and TUR_CYPRUS.3.
- Give Expand the Army War College a real doctrine reward.
