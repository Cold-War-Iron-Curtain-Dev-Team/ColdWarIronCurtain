# USA_1990s report (Tier 1)

Status: **done**. Full table: `USA_1990s_audit.csv` (62 rows). Ledger: `ledger/USA_1990s.md`.

## What the family is
Four administration trees (USA_1992_DEMOCRATIC/REPUBLICAN, USA_1996_DEMOCRATIC/REPUBLICAN, loaded by the 1992/1996 election events in `events/USA.txt`) over shared FP93/MIL93/INT93 (1993-97) and FP97/MIL97/INT97 (1997-2001) modules. Lifespan ~4 years each. Candidate agendas are exclusive by elected president. No focuses added or removed; no restructuring.

## Changes by branch
- **Administrations:** costs cut (roots 3, agendas 5, cabinets 3, bills 8, events/legacies 5). Each president's agenda now moves one or two budget levers. Bill focuses only open Congress votes and are bypassed if the bill was already introduced or the matching historical event already passed it (crime, welfare, telecom). NAFTA focuses now ask Canada and Mexico (existing NAFTA.3/.6) and sign or fail 30 days later. Double spirit grants removed. Budget surplus -> credit rating progress.
- **FP93:** flat money removed everywhere. Russia aid is a real loan Russia may refuse; contain raises army spending and cools relations. PfP/alliance focuses raise NATO cooperation; arms control/containment move strategic-forces spending. UN resolutions queued for Bosnia (embargo lift, peacekeepers), Rwanda, Haiti, Palestine mediation, Iraq sanctions/disarmament, North Korea disarmament. Agreed Framework is two-ended (KPA decides). Dayton and Desert Fox no longer duplicate the historical events.
- **MIL93/97:** peace-dividend cuts and air-spending steps replace PP/XP piles; force-posture spirits no longer stack.
- **INT93/97:** CT spirits timed; no intelligence modifiers left.
- **FP97:** NATO enlargement invites POL/CZE/HUN (accept = NATO_join); Manage Yeltsin's Russia forgives half the aid loan; Kosovo no longer duplicates Allied Force.
- **Events/decisions:** all flat money converted; event PP cut; CT/legislative spirits timed.
- **on_actions:** global on_monthly split into on_monthly_FIN/USA/SOV/RUS (behaviour unchanged; FIN/RUS/SOV pulse kept).

## Counts

| | Before | After |
|---|---|---|
| Focuses | 126 | 126 |
| Total focus days (both files) | 6,020 | 3,820 |
| Empty rewards | 0 | 0 |
| Missing loc | 0 (126 boilerplate descs) | 0 (all rewritten) |
| Flat-money calls (family) | 26 (lint FAIL) | 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic | 17 | 63 |
| Distinct modifiers in family spirits (USA90) | 13 | 20 |
| Permanent family spirits possible at tree end | up to ~14 | max 4 (digital economy, financial modernization or safeguards, RMA, peacekeeping or two-front) |
| Diplomacy focuses | 6 (opinion only) | 20 (4 two-ended: Russia aid, NATO invites, Agreed Framework, NAFTA) |
| Forks with AI weighting | 0/25 | 25/25 |
| Lint FAIL | 26 | 2 (false positive) |

## Mandatory checks
1. Removed paths: direct `add_ideas` of digital economy / financial modernization / deficit reduction removed from focuses; still reached via `USA90_apply_congress_result` (on passage), USA_HIST90.12, USA90.20. `USA90D.21` still fired (from KPA option b). `USA90_nk_framework_holding` set by USA90D.24.a or USA90D.21.a; read by FP97 NK diplomacy. All `currentMoney` gates removed. Nothing outside the family read the touched flags (grep: only my files + USA.txt/congress effects for election and vote flags, unchanged).
2. Tags: RUS SOV BOS RWA HAI PAL ISR IRQ KPA PRC POL CZE HUN CAN MEX USA all exist.
3. No `has_building`. 4. No `free_building_slots`. 5. No `$PARAM$`; helpers are parameterless (`USA90_raise_*`, temp vars for loans/UN/debt).
6. No `relative_position_id` used. 7. No `for_each_scope_loop`.
8. Scopes: loan in RUS scope with USA as `cwic_loan_lender`; debt relief in RUS scope; `NATO_join` in candidate scope; UN queue from USA; development progress inside state 1646.
9. Transitions file does not load these trees (election events in USA.txt do); no tree/focus id changed.
10. Pulse uses tag-specific on_actions now.

## Lint
2 FAIL left, both baseline false positives (`USA90R96_balance_the_budget` matches `*_budget`), blocked. 27 WARN, all overlap warnings between different focus_tree blocks or shared modules that never coexist. `check_generated_content.py` crashes with `ModuleNotFoundError: check_unset` (tooling outside this family).

## Cuts and merges
None. Icons unchanged (all defined); art wanted for the many `GFX_RethinkingOurForeignPolicy` placeholders in FP93 (Bosnia, Iraq, Somalia/Rwanda branches) and the reused foreign icons (`GFX_Second_Great_Purge`, `GFX_Intensify_Slavic_Nationalism`, `GFX_emblem_of_the_ethiopian_defense_force`).

## New/changed identifiers
New events USA90.40 (hidden NAFTA count), USA90D.24 (KPA), USA90D.30 (RUS), USA90D.31 (USA), USA90D.40 (POL/CZE/HUN). New idea USA90_kedo_fuel_oil. New effects USA90_raise_*/cut_*, USA90_nato_cooperation_up, USA90_nafta_push; trigger USA90_nafta_closed. No new files.

## Not verifiable without the game / doubts
- `NAT.NATO_military_cooperation` written from USA scope via the tag alias (same as POR_1950s).
- UN action 15 (lift arms embargo) on Bosnia is skipped silently if no embargo is in force.
- `cwic_forgive_debt` compares `debtOwnerArray` to `USA.id`.
- Robertson/Duke agendas use budget steps rather than social laws (absolute social-law swap risked moving the wrong way).
- `cwic_wip_content_enabled`: not used in this family.

## Suggestions (not built)
- Kosovo event chain with SER/RUS answers; Rwanda follow-up for RWA.
- KPA, RUS, POL/CZE/HUN, ISR/PAL, PRC families should read the hooks in the ledger.
- Make the Desk events (USA90D.1-.23) offer real options or fold them into focus tooltips.
