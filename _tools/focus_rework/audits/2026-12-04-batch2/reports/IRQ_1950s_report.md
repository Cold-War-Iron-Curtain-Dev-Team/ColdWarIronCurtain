# IRQ_1950s report (Tier 2)

Status: **done**. Audit table: `IRQ_1950s_audit.csv` (72 rows). Ledger: `ledger/IRQ_1950s.md`.

## What the tree is
`IRQ_1950s` (`50s_IRQ.txt`), Hashemite Iraq from 1949.5.23 until the 14 July 1958 revolution (`swfs.2` in `events/Iraq.txt`, fired by `IC_scripted_effects.txt`, loads `IRQ_Qasim`; option b keeps the monarchy only if `IRQ_social_stability` is done). Not in `CWIC_focus_tree_transitions.txt`. 113 focuses, branches: politics (CUP fork, Suwaidi), Jewish exodus, oil agreements/university, crown and foreign policy (Baghdad Pact, Arab Federation, Hejaz), development (reconstruction, oil, agriculture, infrastructure), Kurdish question (conciliation/repression fork), army/air/navy. External callers: JOR tree and on_startup fire IRQ.9994; on_startup fires IRQ.9996 (coronation, 2 May 1953) and IRQ.9994 (14 Feb 1958); UK50 fires CENTO.1 (unchanged).

Pass 1 scores before (0-3): tradeoffs 0 (free factories/PP), mechanics 0, modifier range 1, clarity 1, diplomacy 0 (opinion only, forced CENTO), integration 1 (social_stability hook only), AI 0, loc 2, layout 2, off-history 0 (Ezra branch softlock, bunkers in foreign states). Plan: fix-in-place, no focus added or removed, no restructure.

## Changes by branch
- **Broken**: Ezra branch root unlocked (date 1950.3.1); Arab Federation now a real proposal with decline; sphere code fixed; IRQ.9994 guarded; empty coronation reward filled; duplicate empty reward blocks removed; Palestine bunkers in British states replaced.
- **Diplomacy (two-ended)**: Baghdad Pact invitations to TUR/ENG/PAK/PER (IRQ.9971) instead of forced membership; Al-Ayoubi mission asks USA for aid (IRQ.9970); T-55 request to USSR (IRQ.9972), closed by CENTO membership or the 1955 break with Moscow; Abadan choice event; leaving the British sphere in Forcefully Remove British Influence.
- **Economy**: free factories/research slots/oil spam replaced by development policy (Development Board), development progress in named states, corporate tax steps (50/50 deal), public-sector step, consumer industry, inflation, credit rating, water infrastructure, single buildings with slot checks.
- **Politics/social**: police, welfare, healthcare, service and education spending steps; workers law step; corruption; Social Stability reachable from both Kurdish paths, removes Unpopular Rule.
- **Military**: army/air spending steps; Rustamiyah removes Incompetent Officer Corps; British jets from ENG (40 each) instead of 75 free US jets.
- **Spirits**: focus-added permanent spirits made timed; intelligence modifiers removed; empty spirit filled.
- **AI**: ai_will_do on both forks (Kurdish pair matches `IRQ_strategy_plan.txt` and game rule).
- **Costs**: 3-8 per focus; 3150 days vs ~3340-day lifespan.

## Counts
| Metric | Before | After |
|---|---|---|
| Focuses | 113 | 113 |
| Days (cost x5) | 5430 | 3150 |
| Empty rewards | 1 | 0 |
| Missing loc | 1 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 1 | 35 |
| Focuses with add_political_power | 13 | 4 |
| Research slots granted | 2 | 0 |
| Distinct modifier tokens in iraq_ideas.txt | 28 | 26 (intel tokens removed) |
| Permanent spirits added by focuses | 13 + CENTO | CENTO only |
| Permanent non-law spirits: start / end (Kurdish repression path) | 8 / ~12 | 8 / 3 (League, IPC, dinar) |
| Same, end (conciliation path) | - | 4 (+ Kurdish Conflict II) |
| Two-ended diplomacy focuses | 0 | 4 (Ayoubi, Baghdad Pact, Federation, T-55) |
| Forks with AI weighting | 0/4 | 4/4 |
| Lint FAIL (baseline -> now) | 11 | 4 (all false positives, see audit 66-67) |

## Mandatory checks
1. Removed paths: forced `CENTO_member` on ENG/TUR/PER/PAK -> now via IRQ.9971 accept, their own trees (TUR/PAK/SAU/AFG/USA) or UK50 `UK50_Foudn_Bagdad_Pact`; CENTO decisions still reachable. Removed `add_ideas` of idea_state_funded_programs, idea_AJJDC_gains (no other users), more_escuelas, national_bank, activate_capitalism, death_squads, urban_planning, rural_development_spirit (used elsewhere, definitions untouched). No flag, event, focus id or remove_ideas removed; `Baghdad_Pact_Founded`, `Hashemite_Arab_Federation`, `Hashemite_Survival`, `complete_national_focus` calls kept.
2. Tags: ENG TUR PAK PER SAU JOR ISR SOV USA EGY KUR all in country_tags.
3. No `has_building`. 4. `free_building_slots` only on state buildings. 5. No `$PARAM$`; temp vars set before every scripted effect. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: sphere joins in member scope; development progress in state scope; `cwic_supply_mbt_equipment_3` in SOV scope. 9. Transitions file does not touch IRQ; `IRQ_Qasim` loader (`swfs.2`) reads `IRQ_social_stability`, id unchanged and still reachable. 10. No new pulse logic.

`cwic_wip_content_enabled`: not used in family. `check_generated_content.py`: PASS (11 files, 680 effects) when run with `PYTHONPATH=_tools/companies`; without it the script crashes importing `check_unset` (tool path bug, not this family).

## Cuts and merges
None. All 113 ids kept.

## Art
No new icons. New events reuse GFX_IRQ.9995, GFX_CENTO.1, GFX_report_event_soviet_tanks, GFX_IRQ.9994.

## Not verifiable without the game
- `trigger` on is_triggered_only IRQ.9994 blocking the JOR-tree and on_startup calls.
- `send_equipment` with archetype `infantry_equipment` from USA stockpile.
- Historical doubts: Iraqi troops actually left Palestine in 1949; Arab Federation descriptions describe a sphere (IRQ leads) where history kept both kingdoms pro-British; Sub Efforts (Iraq had no submarines) left as is.

## Suggestions (not built)
- Hejaz revolt chain should fire the orphaned news events IRQ.9902/IRQ.9903.
- IRQ_Qasim should read `IRQ_broke_with_moscow`, `IRQ_soviet_tanks_bought`, `IRQ_US_military_aid_granted`.
- Starting spirits: merge dinar and Arab League mobilisation in history to reach 3-4.
- Lint: exempt focus ids from the `*_budget` removed-identifier rule and accept `<IdeaGroup>_cost_factor`.
