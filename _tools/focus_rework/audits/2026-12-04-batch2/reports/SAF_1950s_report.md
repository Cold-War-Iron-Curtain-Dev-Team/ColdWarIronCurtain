# SAF_1950s report (Tier 2)

Status: **done**. No focus added, removed or moved; no ids changed. Full finding list: `SAF_1950s_audit.csv` (45 rows).

## Changes by branch
- **Economy:** free factories, office parks and farm complexes replaced by development progress in named states (Gauteng, Western Cape, Free State, North West, Mpumalanga) or queued buildings with slot checks; Vaal-Harts irrigation raises the Northern Cape water tier; SASOL gives oil in the Free State plus a step to public ownership; Ore Market adds a 3-year export spirit. Uranium deal is now a USA accept/decline event.
- **Diplomacy:** Korea gated on the global war flag (it was human-only), sends rifles from our own stock; America relations become the 1951 Mutual Defence Assistance Agreement event; PP payouts replaced; Commonwealth trade and Simonstown are two-ended events.
- **Apartheid laws (Malan chain, NP 1953/1958):** no longer raise `apartheidValue` (which gave stability and war support). Effects go through the minorities and workers social laws, policing steps, education/service spending, and two timed costs (Forced Removals, Pass Laws). Immorality Act no longer uses the women's-rights law. Strengthen Apartheid became the 1955 Senate Act.
- **Elections/succession:** fallbacks so the 1953 and 1958 branches and Malan's succession cannot softlock if their event does not fire; cw_saf.2 completes Malan's Resignation; cw_saf.20 sets its flags.
- **UP path:** repeals step the minorities law up (2, then 3) and lower `apartheidValue` as before; research slot and manpower windfalls replaced with education spending and the SAF immigration variables.
- **Military:** arms purchases go through one British and one American sale event, with smaller historical amounts and a spending step on delivery.
- **Namibia:** still gated by `cwic_wip_content_enabled` (left in place); its six events restored so the calls resolve.

## Counts
| | Before | After |
|---|---|---|
| Focuses | 94 | 94 |
| Total days (all focuses) | 4,700 | 3,065 |
| Empty rewards | 1 | 0 |
| Missing loc | 94 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 1 | 49 |
| Distinct modifiers in family spirits (new SAF spirits) | 0 | 13 |
| Permanent spirits start | 2 | 2 |
| Permanent spirits end, NP path | 5-6 | 3-4 |
| Permanent spirits end, UP path | 2-3 | 1-3 |
| Two-ended diplomacy focuses | 0 | 10 |
| Forks with AI weighting | 0/12 | 12/12 |
| Lint FAIL | 138 | 0 |

## Mandatory checks
1. Removed paths: `police_state`, `banned_strikes` adds (no SAF reader); `policy_*_temp_*` (removed ids); `apartheidValue` increments (readers test `> 0`; start value 0.025 kept); direct `transfer_state = 1319` (now in SAF_event.15); `Korean_War` flag check (flag still set by Korean_War.txt for other readers). `Mining_Bonus_Modifier` kept. `Bantu_Education_Act` still added (SAF_1960s removes it). OK.
2. Tags: SAF, ENG, USA, KOR, SOV, RAJ, CAN, NZL, AST, ZIM, NMB all in country_tags. OK.
3. No `has_building`. OK.
4. `free_building_slots` only on agri_industrial_complex, fossil_fuel_powerplant, arms_factory. OK.
5. No `$PARAM$`; temp variables then `= yes`. OK.
6. No `relative_position_id`. OK.
7. No `for_each_scope_loop`. OK.
8. Scopes: state effects in state scopes; `transfer_state` in SAF scope inside the ENG event; opinion targets checked. OK.
9. Transitions: SAF blocks read only tag, tree id, `focus_tree_60_reset` and date; nothing I changed. SAF_1960s reads no SAF_1950s focus or flag. OK.
10. No pulse logic added. OK.

Lint: 0 FAIL, 0 WARN on all six owned files (baseline 138 FAIL, 19 WARN). `check_generated_content.py` crashes on import (`ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py`), outside my files.

## Cuts and merges
None. Amounts reduced: Mustangs 150→50, Vampires 50→40, helicopters 100→10, rifles 25,000→10,000, Centurions 250→200, manganese steel 25→10.

## Focuses needing art
None new. Reused icons are rough fits for Cut Ties with the USSR (`GFX_Cut_filtration_standards`) and Bantu Investment Act (`GFX_Invest_in_The_Empire_of_Vietnam`).

## Not verifiable without the game
- `send_equipment`, `transfer_state` inside FROM scope, and `complete_national_focus` running the Strijdom/Havenga rewards after `SAF_succession_done` is set.
- That `bypass` fires on event-only markers (Elections, Malan's Resignation) whose prerequisites are unmet.
- Whether `current_minorities_policy` / `current_workers_policy` are initialised for SAF at start.
- Historical doubts: the 1956 Sabre purchase was Canadair-built; the Vrystaat was transferred in 1956, after the other two W-class ships.

## Suggestions (not built)
- Ungate the Namibia branch and have Bring the Problem to the UN queue a real resolution.
- Rework `apartheid_dynamic_modifier` so `apartheidValue` is a cost, then let SAF_1960s keep using it.
- SAF_1960s readers for `SAF_senate_act_1955`, `SAF_coloured_vote_removed`, `SAF_republic_movement`, `SAF_bantustan_policy`.
- A Defiance Campaign (1952) and Freedom Charter (1955) event chain to give the African opposition a voice in this tree.
- Give SAF a third starting spirit in history.

## Files changed / created
Changed: `common/national_focus/SAF_1950s.txt`, `localisation/english/SAF_focus_l_english.yml`, `events/south_africa.txt`, `common/ideas/saf_ideas.txt`, `common/scripted_effects/SAF_scripted_effects.txt`. Unchanged: `common/decisions/SAF.txt`. No new mod files.
