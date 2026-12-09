# FRA_1970s report (Tier 1)

Status: **done**. Full findings table: `FRA_1970s_audit.csv` (87 rows).

## Pass 1 summary
- Tree `FRA_1970s`, the last French tree (no later swap). Loaded by FRA_1960s `Announce Our Social Plan` / `Rehabilitate Gramsci` (keep_completed) and by history on the 1974.4.2 (and 1980) bookmark. Lifespan ~1970 to open-ended (1981+).
- Branches: economy (x1-13), early domestic politics + EEC (x17-23, y0-8), 1974 election and three exclusive results (Giscard / Mitterrand / Marchais, y10-18), air / army / navy (x26-44).
- Largest defect: Election of 1974 and its three results were `always = no` and nothing completed them, so ~35 focuses were unreachable. The 1974 bookmark never fired french_elections.1 at all.
- Scores before (0-3): tradeoffs 0, CWIC mechanics 0, modifier range 1, clarity 0, diplomacy 1, integration 1, AI 0, loc/icons 1, layout 2, off-history 0.

## Handover from FRA_1960s
- 1960s 1969 election sets pompidou_1969 / alain_poher_1969 / mitterand_1969 / jacque_duclot_1969 and schedules french_elections.1 (+1800 days). The 70s tree now reads pompidou_1969 (Death of Pompidou), french_elections_1974 and the four 1974 winner flags, gaulist_media (Dissolve ORTF) and NATO membership (`is_nato_member`, set or cleared by the 1960s NATO chain). Nothing in the 1960s files was changed; FRA_1950s/1960s lint unchanged (30 FAIL, all theirs).

## Counts
| | Before | After |
|---|---|---|
| Focuses | 86 | 86 |
| Days (cost x5) | 4300 | 2600 |
| Empty rewards | 5 | 0 |
| Missing loc | 86 | 0 |
| Flat-money / influence calls in tree | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 1 | 45 |
| Distinct modifier tokens in new FRA_70s spirits | 0 | 8 |
| Permanent spirits added by tree (Giscard path / Mitterrand / Marchais) | ~6 / ~7 / ~8 | 0-1 / 0-1 / 1-2 (EEC Currency if EMS; Denuclearisation) |
| Diplomacy focuses (two-ended or foreign effect) | 6 | 11 |
| Forks with AI weighting | 0/3 | 3/3 |
| Lint FAIL (owned files) | 155 | 43 |

Remaining 43 FAIL: 39 undefined 1950s event pictures in events/France.txt and 4 flat-money lines in the definitions of `add_money_with_tooltip_effect` / `d_add_money` (blocked, see CSV). No new FAIL vs baseline.

## Mandatory checks
1. Removed paths: no focus, event, flag or tree load removed. Removed rewards (volunteer_only, FRA_contraception_legalization, centralise_banks, activate_communism, wealth_tax, revolutionary_fervor, tax_increase, financial_regulations, military_boost_general, Rights_for_the_Disabled, Reduced_Working_Hours, british_austerity_idea, encourage_expetriate_immigration, combat_inflation, fight_unemployment, centralization, repression, policy_*_temp): grepped; none is read for France anywhere (readers are other countries' own trees). The ideas themselves are kept.
2. Tags: WGR BEL ITA SPR SWI POR DEN HOL LUX ENG IRE NOR NZL AST ISR PAL SAU IRQ EGY SOV all exist.
3. No has_building. 4. free_building_slots only on state buildings (infrastructure, air_base, office_park, arms_factory, industrial_complex, nuclear_powerplant).
5. No $PARAM$; temp variables then effect. 6. No relative_position_id. 7. No for_each_scope_loop.
8. Scopes: development effects in state scope; opinion in country scopes; remove_from_sphere in France's scope.
9. CWIC_focus_tree_transitions.txt has no FRA_1970s block; FRA_1960s loaders untouched.
10. No pulse logic added.

## Hooks, cuts, art
- Hooks: see ledger. No cuts or merges. No focus needs new art (Leclerc icon swapped to an existing tank sprite).
- New spirits (france.txt): FRA_70s_Arms_and_Reactor_Exports, FRA_70s_Immigration_Suspended, FRA_70s_Debre_Service_Law, FRA_70s_Champagne_Manoeuvres (all timed).
- `cwic_wip_content_enabled`: not present.

## Unverifiable / doubts
- `check_generated_content.py` crashes on import (`ModuleNotFoundError: check_unset` in _tools/companies/build_companies.py): tooling issue outside these files.
- current_media/womens/workers_policy may be unset for France (ideas set in history); the swap then sets the target level directly, which matches France's history levels.
- 1980 bookmark loads this tree with no 1974 flags (ruling-ideology fallback covers it) and nothing fires the 1981 election there.
- The 1974 election can still give Marchais only if Duclos won in 1969 (existing event rule).

## Suggestions (not built)
- Francafrique branch: Kolwezi 1978 (ZAI), Barracuda 1979 (CAF), Chad (CHA), using two-ended events.
- Giscard-Schmidt axis and G6/G7 summit (Rambouillet 1975) as a WGR two-ended chain.
- A 1981 result marker or FRA 1980s tree reading VGE_1981 / mitterand_1981 and FRA_70s_Larzac_* flags.
- Give ENG/IRE/DEN/NOR trees readers for FRA_70s_joined_EEC / declined_EEC.
