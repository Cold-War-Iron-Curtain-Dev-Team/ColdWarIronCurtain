# SOV_Molotov report (Tier 1)

**Status: done.** Pass 1 found an unfinished tree: 79 of 100 focuses had placeholder rewards. Pass 2 filled them all with no focuses added, removed, renamed or moved, so the structure is unchanged. The full row-by-row list is in `../SOV_Molotov_audit.csv`.

## What the tree is
- Loaded by `soviet_leader_change.8`, fired by the Bulganin tree's `Bulg.9`, with `keep_completed`. It starts around 1958-59 and has no successor tree.
- 100 focuses. Opening purge and Presidium chain (19), then Foreign, Party, Security and Economy branches into the XXIInd Congress, then Philosophy, Culture/Science, Cultural Revolution and Planned Economy into the Youth Congress, the XXIIIrd Congress, Sideline Malenkov and the Suslov Scandal. No exclusive focuses.
- Scores (before, 0-3): tradeoffs 0, CWIC mechanics 1, modifier range 1, clarity 1, diplomacy 0, integration 1, AI 0, loc/icons 2, layout 2, off-history 1.

## Changes by branch
- **Opening:** fixed the Mass Reshuffles bug (it gave +10% PP instead of -10%), and Suslov now ends that malus. The Council reshuffle lasts 180 days, not 2. The write-only "party strength" counters are replaced by the real `cpsu_party_strength` modifier variables. Flat PP and meaningless manpower costs are removed.
- **Foreign:** Cuba offer, aid and arms (two-ended through SOV_Molotov.19/.20, with sphere join and a fallback if Cuba is not socialist or does not exist). Eastern bloc confrontation (SOV_Molotov.21). Yugoslavia (SOV_Molotov.22). Komintern revival, sharing the Kaganovich flag and news event. Insurgency support through the Indochina struggle and volunteer intent.
- **Party / Security:** corruption cuts, CPSU strength, a timed self-criticism spirit, education and policing spending steps, a timed NKVD spirit, and a Shelepin loyalty choice (SOV_Molotov.23).
- **Economy:** a Five-Year Plan SOTU entry, planned/public axis steps, the media law moved to strict censorship, a development spending step, a welfare step, and date floors on both congresses.
- **Philosophy / Culture / Cultural Revolution / Planned Economy / Science:** timed spirits, existing SOTU entries (Stalinist Cult, Pavlovian Session, Updated Curricula, Komsomol reform, State Atheism, Joint Planning Commission, Cybernetics), education levels, development progress, consumer industry, religious and workers' laws, tech bonuses, a space breakthrough, inflation relief, and the China/Albania exchange (SOV_Molotov.11).
- **Finale:** Sideline Malenkov removes his SOTU entry. The Suslov Scandal is a real choice (SOV_Molotov.12).
- **soviet.txt:** 12 new timed `SOV_MOL_*` spirits. Four `MONTHLY_POPULATION` tokens are lowercased, and `GFX_idea_Hospital` is replaced by `slot_health_advisor`. No other existing idea was changed.

## Counts
| Metric | Before | After |
|---|---|---|
| Focuses | 100 | 100 |
| Days (cost x 5) | 3960 | 2515 |
| Empty rewards | 79 | 0 |
| Missing focus loc | 0 | 0 |
| Fired events without loc | 1 (.18) | 0 |
| Flat-money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 10 | 64 |
| Distinct modifiers in family spirits | 7 | 16 |
| Permanent spirits added by tree | 1 (Shock Brigade) | 1 (all new spirits timed) |
| Diplomacy focuses with an effect | 0 | 12 |
| Choice events with ai_chance | 0 | 6 |
| Lint FAIL (owned files) | 99 | 12 |

## Mandatory checks
1. **Removed paths:** the `party_strength`, `kaganovich_support` and `ideology_strength` writes have no readers (only SOV_Bulganin.txt also writes them). The hidden `set_country_flag SOV_sotu_SOV_Mass_reshuffles...` is replaced by the add effect, which sets the same flag. `add_manpower` and flat PP are removed. No focus id, event or idea was removed. OK.
2. **Tags:** CUB, YUG, PRC, ALB, USA, POL, HUN, DDR, CZE, ROM, BUL, VIN and COG all exist. OK.
3. No `has_building`. OK.
4. No `free_building_slots`. OK.
5. No `$PARAM$`; all temp variables are set before their calls. OK.
6. Every `relative_position_id` points at an earlier focus (checked by script). OK.
7. No `for_each_scope_loop` added. OK.
8. **Scopes:** development progress runs in state scope (`capital_scope`, `random_owned_controlled_state`); `add_to_sphere` runs in the member's scope (CUB, YUG event); consumer industry runs in the CUB country scope; `send_equipment` runs from SOV. OK.
9. **Transitions:** SOV_Molotov is not in `CWIC_focus_tree_transitions.txt`. Its loader (`soviet_leader_change.8`) completes `SOV_molotov_union`, which still exists. OK.
10. No new pulse logic. OK.

**Lint:** 12 FAIL, all baseline and none new: `industrial_concern_cost_factor` and 11 `production_cost_max_*` tokens, both in other eras' ideas. 0 WARN.

**check_generated_content.py:** it crashes on import (`ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py`). This is a tool/environment problem outside my files.

## Hooks
See `../ledger/SOV_Molotov.md`. Wanted: the Cuban Missile Crisis reading `SOV_MOL_cuba_fortified`, and the YUG, PRC and bloc 60s trees reading their answer flags.

## Cuts and merges
None.

## Focuses needing art
These reuse other-country or ill-fitting icons:
- SOV_support_castros_revolution (GFX_NicaraguanRevolution)
- SOV_combat_idealism_in_natural_sciences and SOV_sideline_malenkov (GFX_Combat_alchoholism)
- SOV_propagandize_soviet_scientists (GFX_bedouin_education_programs)
- SOV_lessons_from_the_past (GFX_Expand_Chemical_Production_Past_the_Urals)
- SOV_critical_study_of_idealism (GFX_conduct_extensive_military_drills)
- SOV_reinforce_central_planning (GFX_SOVw_Reinforce_the_German_Fronts)
- SOV_invest_epigenetics (GFX_Invest_in_the_National_Front_Initiative)
- the four arrest/Suslov focuses sharing GFX_SOV_kaga_chairman
- the five KGB focuses sharing GFX_SOV_reorg_kgb

## Not verifiable without the game
- The `$RIGHT|...$` format in the CPSU tooltips.
- The `current_*_policy` variables being set on SOV before the law gates are checked: if one is unset, the media gate skips and the religion/workers gates apply.
- The start-of-tree permanent spirit count.
- Whether `send_equipment` finds stock in the Soviet stockpile.

## Suggestions (not built)
- A succession event after the Suslov Scandal (no successor tree today).
- Flavour effects on events SOV_Molotov.1-17.
- Delete or write the unfired events .4, .13, .14 and .24.
- A Molotov answer to the Sino-Soviet split that reads `SOV_MOL_cultural_exchange`.
