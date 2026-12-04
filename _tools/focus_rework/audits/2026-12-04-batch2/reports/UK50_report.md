# UK50 report: United Kingdom 1950s (UK_50.txt, ENG)

Status: **done**. No focuses added or removed, no restructure. Layout unchanged.

## Changes by branch

**Politics (Attlee / Bevan / Tories)**
- Election markers (Second Atlee Ministry, Aneurin Bevan Victory, The Right Road for Britain, United for Peace and Progress) now cost 3 and have small real rewards instead of empty ones. Call Snap Elections' TODO stub is now a real reward.
- Acts of Parliament (Adoption, Legal Aid, Clean Air, Telephone Access, Comprehensive Schools, Pupils Registration) give welfare, service, healthcare and education spending steps instead of PP.
- The workers' law focuses use `swap_workers_ideas` (level 6 or 7) instead of the removed `policy_union_temp` ladders.
- Redraw the Electoral Districts now has a tooltip for its election gate. Political swings are halved where they were 10-15%. MacMillan's Housing Pledge stability goes from 12% to 4%.

**Economy**
- The inflation and BoP ladders now run through 5 helpers (`ENG_inflation_up/down`, `ENG_bop_up/up_2/down`).
- Tax focuses use the bracket steps. Radcliffe Commission gives credit rating instead of 250 PP.
- The nationalise/privatise focuses also step the economic axis.
- Instant factories and free slots are replaced by 10-20% development progress on named states, with a fallback to a random core state. Consumer-goods focuses (ITV, Leyland, Dunlop) use `cwic_add_consumer_industry`.
- Resource grants are halved, and every state effect is owner-checked.

**Military**
- Costs drop from 10 to 7, and the roots to 5.
- Fission tests are available from June 1952 and Grapple from May 1957.
- The Nuclear Program, Blue Streak, the atomic decisions and Tackle Nasser raise the strategic-forces or navy spending level.
- Expand Centurion Production is now timed (3 years).

**Foreign policy**
- Four forced grants are now invitation events with accept and decline: the Baghdad Pact (eng.50), Dominion ties (eng.52, with an optional sphere join), Commonwealth nuclear (eng.53) and EFTA (EFTA.1).
- The USA now gets real answers to its requests: ENG_nuclear.2 (MDA) and eng.51 (missile help, which completes the Blue Streak mission).
- The German debt, Japan treaty, Council of Europe, ECSC (now on the global flag), BP Iran and Central African Federation focuses got world gates and bypasses.
- The London Debt event eng.9 got a decline option.

**Other owned files**
- Decisions: all 9 flat-money calls were removed. Special Areas give development progress instead of instant factories.
- ENG.txt: 6 flat-money calls removed and 18 broken pictures fixed. ENG_nuclear.1 now has an effect.
- Ideas: invalid modifier tokens fixed (Privatisation, carrier force). BBC and Permissive Society spirits retuned.
- Fixed a CWelect.1 softlock: no option was valid when the Bevan flag was set and Cap NHS was completed.

## Counts (UK_50.txt unless noted)

| Metric | Before | After |
|---|---|---|
| Focuses | 143 | 143 |
| Focus days (cost x 5) | 5325 | 3945 |
| Empty rewards | 5 | 0 |
| Missing loc | 5 | 0 |
| Flat-money calls (tree / decisions / events) | 1 / 9 / 6 | 0 / 0 / 0 |
| Influence calls | 0 | 0 |
| Forks with AI weighting | 0/6 | 6/6 |
| Diplomacy focuses with two-sided events | 1 | 7 |
| Lint FAIL (owned files) | 110 | 0 |
| Lint WARN | 6 | 0 |

## Mandatory checks
1. **Removed paths: pass.**
   - `EFTA_Formed` and `consultation_econ` are only read on FRA, which never got them.
   - `tax_cut_for_the_rich_UK` and `increased_tax_revenue` are still defined. Only FIN uses `increased_tax_revenue`.
   - The removed tooltips are only unused loc now.
   - No focus ids were removed. Every external `UK50_` reference still resolves.
2. **Tags: pass.** Every tag used exists: IRQ, TUR, PER, PAK, CAN, AST, NZL, SAF, AUS, DEN, NOR, POR, SWE, SWI, USA, WGR, JAP, EGY, TZN.
3. **No `has_building`: pass.**
4. **No `free_building_slots`: pass.**
5. **No `$PARAM$` or parameter blocks: pass.**
6. **`relative_position_id`: pass.** 0 bad references.
7. **No `for_each_scope_loop`: pass.**
8. **Scopes: pass on review.**
   - Development effects run in state scope.
   - `add_to_sphere` runs in the member's scope with `FROM` = ENG.
   - Spending steps run in country scope.
9. **Transitions: pass.** The `CWIC_focus_tree_transitions` block keys on `has_focus_tree = UK50`, which is unchanged. The Geneva effect still completes `UK50_Participate_Geneva_Conference`, which still exists.
10. **Pulses: none added.**

`check_generated_content.py`: **PASS.** It needs `PYTHONPATH=_tools/companies`; without it, it fails with `ModuleNotFoundError: check_unset`, which is a tool issue.

## Hooks
See `ledger/UK50.md`: ENG_EFTA_Proposed, ENG_AIOC_Embargo, Baghdad_Pact_Founded, ENG_SF_Treaty_Signed, ENG_Polaris_Deal_*, ENG_US_Mutual_Defence_*.

## Cuts and merges
None.

## Art needs
None new. The new events use existing pictures. The 1960s Chieftain events now share a generic tank-factory picture and would benefit from their own art.

## Unverifiable
- Whether `local_resources_factor` in a country idea applies country-wide (the lint accepts it).
- The behaviour of the ENG_1960s EFTA array: EFTA.1 adds the sender id to the receiver's array, which looks inverted.
- The AI's answer rates for the new invitation events.

## Open issues and suggestions
1. Too many permanent start spirits (history file, not owned).
2. Unify the UK inflation and BoP ladders with the CWIC inflation and credit systems.
3. Missing option loc for 1960s+ events in owned files (CWelect.9-20, ENG_event.19/24-29).
4. Ledger: the ENG_60s EFTA bypass.
5. `cwic_wip_content_enabled` does not appear in any owned file.

Process note: the scratchpad is shared between workers. Another worker's `spec.py` overwrote mine once; nothing was applied, and I moved my scripts to a private subfolder.
