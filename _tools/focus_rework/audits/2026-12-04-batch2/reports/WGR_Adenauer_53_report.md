# WGR_Adenauer_53 report (Tier 1)

Status: **done**. Full audit table: `../WGR_Adenauer_53_audit.csv` (74 rows). Commit body: `WGR_Adenauer_53_commit.txt`. Ledger: `../ledger/WGR_Adenauer_53.md` (no shared edits).

## Pass 1 summary
- Loaded by `WGRElection.2` (CDU win, 1953) on Adenauer_49/Schumacher_49; replaced by `WGRElection.3` (1957) -> Adenauer_57 / Ollenhauer_57 / Franke_57; 1960 transition -> WGR_60s (unchanged, no conditions on this tree).
- 64 focuses, 1,785 days vs ~1,460-day lifespan. Branches: domestic column (coalition fork, economy, denazification, security, FDP fork, 1957 reforms) and foreign (EDC fork, Moscow/Hallstein, Saar, Suez, Italy, Rome).
- Holes: Saar softlock (FRA opinion > 130), EDC_Fate locked if EDC ballot failed without WEU, 1957 election only from the end of a 30-focus chain (stranded tree), Moscow/Saar/Italy one-sided, coalition gates hidden, BoP never activated.
- Scores 0-3 before -> after: tradeoffs 1->2, CWIC mechanics 1->2, modifier range 1->2, clarity 0->2 (all descs empty), diplomacy 1->2, integration 1->2, AI 0->2, loc/icons 1->3, layout 2->2, off-history 0->2.
- Plan stayed under a quarter of the tree: no focuses added or removed, no restructure.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 64 | 64 |
| Total cost (days) | 1,785 | 1,315 (one path played ~1,100) |
| Empty rewards | 1 | 0 |
| Missing loc / empty descs | 1 / 63 | 0 / 0 |
| Flat money (active+commented) | 1+2 | 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic (budget, tax, development, consumer industry, inflation, credit, market axis, social law, BoP, Wirtschaftswunder) | ~8 | ~28 |
| Permanent spirits start -> end (historical path) | ~6 -> 5 | ~6 -> 4 (EDC fails) / 5 (EDC passes, swap) |
| Diplomacy focuses (two-ended) | 15 (1) | 15 (5: EDC aid, UK rearm, Moscow, Saar, Italy) |
| Forks with AI weighting | 0/12 | 12/12 |
| Lint FAIL (own files) | 37 | 14 (all other families' content or lint FP) |

## Mandatory checks
1. Removed paths: `clr_country_flag WGR_1953_*` moved to `WGRElection.3` immediate (still cleared; only reader `Zuckerbrot_for_the_SPD` expects them cleared). `reduce_saga_rights`/`decrease_Religous_Upheaval` replaced by `swap_lgbt_ideas` (WGR has no Religous_Upheaval idea). `increase_Free_Market_Economy` -> `step_towards_market`. SOV no longer gets `Adenauer53.6` directly; it gets `.131`, which fires `.6` on WGR. No focus ids, ideas or events removed. Prereqs removed from Atomic/Section 175/POWs: no outside readers.
2. Tags: FRA ENG USA SOV DDR ITA ISR EGY SAR YUG BEL HOL LUX WGR all in `common/country_tags`.
3. No `has_building`. 4. `free_building_slots` only for `arms_factory`. 5. No `$PARAM$`; temp vars then `effect = yes`. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: opinion/annex/send_equipment run in the deciding country; `capital_scope` in ITA event is Italy's. 9. `CWIC_focus_tree_transitions.txt` swaps any WGR to WGR_60s in 1960 with no condition on this tree: unaffected. 10. 1957 fallback uses `on_daily_WGR` in own `WGR_election_on_actions.txt`.

`check_generated_content.py`: fails with `ModuleNotFoundError: check_unset` when run plainly (tool path issue, outside my files); with `PYTHONPATH=_tools/companies` it PASSES.

## Hooks
See ledger: BoP `WGR_Government_Confidence` now active from 1953 (later WGR trees should move it), `WGR_1955_Moscow_*`, `WGR_1956_Saar_Treaty_*`, `WGR_1953_EDC_Aid_*`, `WGR_1957_Election_*`.

## Cuts and merges
None. Prerequisites dropped: Atomic Affairs (Airport, Backlash, Petition, School), Section 175 (Ban KPD), POWs (Otto John, Two-State -> Moscow visit). Backlash now follows Petition.

## Art
None needed. Fixed icons/pictures: BND agency logo, SPD talks picture (also Adenauer49.1411), Gehlen.301, Hellwege58.1/.3. Still undefined: `GFX_HUAC_Hearings` (Ollenhauer53.5, other family).

## New content
Events Adenauer53.130 (FRA: EDC arms), .131 (SOV: Moscow visit), .132 (FRA: Saar treaty); decline option on .121. No new files.

## Not verifiable without the game / doubts
- `activate_targeted_decision` on the 1953 coalition decisions with `allowed = { always = no }` (unchanged; same pattern as 1949).
- `send_equipment`/`has_equipment` with archetypes (`infantry_equipment`, `light_artillery_equipment`).
- BoP starting at 0 sits in the mid range (-1% political power) until the coalition forms.
- `Adenauer53.100` (Bundeswehr founding) still adds 500 infantry, 100 support equipment, 50 army XP alongside `load_oob` (proposed, not changed).
- Lübeck judgement and Frankfurt-Egelsbach are loose historically; kept.

## Open issues (14 lint FAILs left)
- 9 flat-money calls and 1 undefined picture in Schumacher/Ollenhauer/Reimann/Gehlen/Speidel/Adenauer58 events (blocked: other families).
- `MONTHLY_POPULATION` x3 (lint false positive), `experience_gain_artillery_combat_factor` (proposed).

## Suggestions (not built)
- Soviet trees read `WGR_1955_Moscow_Agreement`; French tree reads the Saar flags.
- A Saar referendum event chain driven by the Saar tag instead of a date floor.
- ECSC GUI vote for the Treaty of Rome instead of a dated focus.
