# KPA_60s report (Tier 1, North Korea 1960s)

Status: **done**. Full finding/change table: `KPA_60s_audit.csv` (67 rows). Commit body: `KPA_60s_commit.txt`. Ledger: `ledger/KPA_60s.md` (no shared edits, hooks only).

## Pass 1 summary
- Loaded by `cwic_update_scheduled_focus_tree` in Jan-Feb 1960 (`keep_completed = yes`); no later KPA tree, so it runs to the end of the game.
- 124 focuses, all cost 10 (6,175 days), all descriptions empty, 14 forks with no AI weights, 1 empty reward.
- Branches: self-reliant army (army/people's war/special forces/navy/air) XOR Soviet-backed army; economy (Five-Year -> Seven-Year Plan); Vietnam; politics (cult, Cuba, Sino-Soviet neutrality -> Juche -> Kapsan purge [historical] XOR anti-Juche coup -> Soviets XOR Mao).
- Scores before (0-3): tradeoffs 1, CWIC mechanics 0, modifier range 1, clarity 0, diplomacy 0 (opinion only), integration 1 (DMZ, Blue House), AI 0, loc/icons 1, layout 2, off-history 0 (Park by name, unconditional foreign scopes).
- Holes: free factories/equipment everywhere, ~20 permanent shared spirits, 1961 treaties, Soviet aid suspension 1962-65 and Kosygin thaw missing, Unit 124 not linked to the Blue House raid.
- Plan stayed inside the brief: no focus added or removed, no prerequisite or layout change.

## Pass 2 changes by branch
See commit text (one line per change). In short: equipment gifts -> request event `KPA_60s.1` to SOV/PRC (packages cut ~10x); sphere/faction/COMECON via `KPA_60s.2`, `generic.8`, `COMECON_member_join`; treaties/thaw/Cuba/DDR/ROM/Japan/Vietnam via `KPA_60s.3`-`.9`; factories -> development progress, policy steps, consumer industry, tax and inflation; permanent shared ideas -> 15 timed KPA dynamic modifiers; cult and party focuses drive the 1950s `KPA_personality_cult_strength` / `KPA_kwp_party_strength` variables.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 124 | 124 |
| Days (cost x 5) | 6,175 | 2,875 |
| Empty rewards | 1 | 0 |
| Missing loc (title/desc) | 0 / 124 empty desc | 0 / 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic or two-ended event | 1 | 66 |
| Distinct modifiers in family spirits added by the tree | ~20 (shared ideas) | 26 (KPA dynamic modifiers) |
| Permanent spirits added by tree end, historical path | ~14 | 1 (Juche; cultural fragmentation steps down one tier) |
| Permanent spirits added, coup path | ~12 | 2 (Juche, Collective Leadership) |
| Diplomacy focuses with two ends | 0 | 22 |
| Forks with AI weighting | 0 / 14 | 14 / 14 |
| Lint FAIL (owned files) | 62 | 0 |

Permanent spirits at 1960 start: north_korean_foriegn_policy_idea, asian_illiteracy_N, cultural_fragmentationN (3; +Collective Leadership on the 1956 resign path). At tree end: 3-4 on every path.

## Mandatory checks
1. Removed paths: shared ideas no longer added (PRC_peoples_army, paramilitarism_focus, rural_vanguard, TUR_mobilization_of_the_masses, total_loyalty add, Excessive_Military_Expenditures, access_to_health_care, gulag_politic(_expanded), repression, militarized_schools, militarism_focus, for_the_people, soviet_military_desgins, economic_inbalance) - nothing reads them for KPA. Flags `naval_effort_built`, `aviation_effort_AB`, `aviation_effort_2_AB` no longer set: their readers are other trees' own copies of the same block (local use only). Events KPA_Coup.2, dmz_conflict.1, KOR_RAID.1/.2 still fired. No focus ids removed; no outside readers of KPA_60s ids exist. `comecon_member` still added by `COMECON_member_join`.
2. Tags used (SOV PRC VIN JAP CUB ALB ROM DDR MON POL CZE HUN KOR) all exist.
3. No `has_building`. 4. `free_building_slots` only on state buildings (air_base, anti_air_building, renewable_powerplant, steel_factory). 5. No `$PARAM$`; temp variables then `effect = yes`. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: `add_to_sphere` runs in KPA (FROM) scope; state effects inside state scopes; donor deliveries use `FROM = {...}` with `producer = ROOT`. 9. Transitions file: KPA block loads KPA_60s on date only; nothing changed reads flags. 10. No pulse logic.
- 50s -> 60s handover: KPA_50s_Political untouched; `KPA_1956_kim_resigned` / `kim_korea_solidified` gates unchanged; shared support files only had event pictures fixed and content appended. Juche news only fires if `KPA_50s_establishing_juche` was not completed.
- `check_generated_content.py`: crashes with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py` (outside owned files).
- `cwic_wip_content_enabled`: not present in owned files.

## Off-history walk
- No USSR: Soviet Backed Military unavailable (take Strengthen); every Soviet request, Rapprochement, Brezhnev, Warsaw Pact, COMECON bypassed. Side with the Soviets is unavailable, Side with Mao remains.
- No PRC: Chinese Weapons and Chinese Advisors bypassed; opinion effects existence-checked.
- No South Korea: DMZ, mutiny, leftists, failure, Blue House, guerrillas, Second Korean War bypassed.
- No North Vietnam: Vietnam War bypassed; Stay out remains takeable.

## New files
None. New content appended to owned files: namespace `KPA_60s` (events .1-.9) in `events/North_Korea.txt`; 15 `KPA_60s_*` dynamic modifiers; loc in `KPA_focus_l_english.yml`.

## Focuses needing art
All 124 use generic or borrowed icons (e.g. Fighters to North Vietnam uses `GFX_goal_VIE_Crush`, Stay Out uses `GFX_goal_VIN_Crush`). Priority: Emphasize Juche, Chongsan-ri Method, Seven-Year Plan, Blue House Raid, Worker-Peasant Red Guard.

## Not verifiable without the game
- Equipment type names in request packages (copied from the old rewards) and NSB variant creation by `cwic_supply_*` in donor scope.
- `add_manpower` in state scope for repatriated Zainichi.
- AI acceptance rates of the new events.
- Historical doubt: Kim Chang-bong as coup leader is invented (he was purged in 1969); KPA never joined the Warsaw Pact or COMECON (observer only).

## Suggestions (not built)
- Pueblo incident (Jan 1968) focus with a USA answer event.
- Character `KPA_kim_changbong` in `common/characters/KPA.txt` to replace `create_country_leader`.
- Albania / Eastern Bloc answer events with trade results.
- A 1970s KPA tree (none exists; this one runs to the end of the game).
