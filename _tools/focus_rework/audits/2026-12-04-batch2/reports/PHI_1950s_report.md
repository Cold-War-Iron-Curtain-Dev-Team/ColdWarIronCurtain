# PHI_1950s report (Tier 2)

**Status: done.** Lint on all touched files: 0 FAIL, 0 WARN (baseline 275 FAIL, 7 WARN).

## What the tree is
It is loaded by country factor for PHI and has no successor in `CWIC_focus_tree_transitions.txt`. It runs 1949 onward.

- Armed forces: air, army, navy and Constabulary.
- Politics: the 1949, 1953 and 1957 elections, completed by `Philipines_Elections.1-3` from on_startup. They branch into Quirino, Laurel or Avelino (1949), Magsaysay or Quirino (1953), and Garcia, Yulo or Manahan (1957).
- Economic recovery, with an exclusive Romulo-Snyder or Quezonian-communism fork.
- Land reform, infrastructure and rail.
- Foreign policy and the Huk war.

201 focuses, 4,815 days in total. There are 8 forks.

Pass 1 scores before the rework (0 to 3): tradeoffs 1, CWIC mechanics 0, modifier range 1, clarity 0 (no descriptions), diplomacy 1 (opinion only), integration 1, AI 1, loc/icons 1, layout 2, off-history 1.

## Changes by branch
See the commit text (`PHI_1950s_commit.txt`) and audit CSV rows 1-57. In brief:
- 20 empty rewards were filled.
- 33 flat-money calls and 21 removed policy-id references were converted. Decision cash and the Ambuklao dam charge became spending-level steps. The only loan left is the World Bank aid loan in Request International Economic Aid, which pays out on purpose as aid.
- 24 generic permanent spirits were replaced with spending, tax, social-law, economic-axis or development levers.
- Land reform was unified on a new `PHI_step_land_reform` effect (in `common/scripted_effects/PHI.txt`).
- 8 diplomacy focuses became two-ended through 5 new USA/JAP events (`PHI_Diplo.1-5`, notices `.11`/`.12`) and Japan options on `PHI_Laurel.2`.
- The SEATO softlock and duplicate invite were fixed.
- Volunteer permission grants were removed.
- Settling Cha-Va Refugees is now bypassed if we no longer hold Bataan.

## Counts
| | Before | After |
|---|---|---|
| Focuses | 201 | 201 |
| Total days | 4815 | 4815 |
| Empty rewards | 20 | 0 |
| Missing loc | 201 | 0 |
| Flat-money calls (family) | 33 | 0 |
| Influence calls | 0 | 0 |
| Removed identifiers | 21 | 0 |
| Focuses using a CWIC mechanic or two-ended event (keyword count) | 18 | 82 |
| Distinct modifiers in family spirits | unchanged (ideas file not edited) | unchanged |
| Permanent spirits at start | 6 (history) | 6 |
| Permanent spirits added by tree, worst path (Quirino 49 -> Magsaysay -> Yulo) | ~12 | ~4 (american_advisors, trade treaty, communism_banned, embrace_free_trade) |
| Two-ended diplomacy focuses | 0 | 8 |
| Forks with AI weighting | 2/8 | 8/8 |

## The 10 checks
1. **Removed paths.**
   - Removed generic `add_ideas` (safety_net, minimum_wages, centralise_banks, etc.): these were only additions, and nothing removes or reads them for PHI.
   - `nato_additional`: no reader anywhere in the mod.
   - `set_rule can_send_volunteers`: replaced with the AI volunteer flag.
   - The PHI-side `PHI_Laurel.2` call: nothing reads it.
   - No focus ids, flags read elsewhere, or `load_focus_tree` calls were removed. `PHI_Defeat_of_The_Huklabahap` (completed by `huks_surrender`) and `PHI_The_Fall_of_the_Manila` (`HUK_insurgency.2`) are kept.
2. **Tags.** All tags used exist. ROC does not exist and was removed; it is replaced by CHI.
3. **`has_building`.** None used.
4. **Province buildings.** No `free_building_slots` checks on province buildings. Only renewable_powerplant, office_park, dockyard and agri complexes are checked.
5. **Parameterised effects.** No `$PARAM$`. Every effect sets temp variables first.
6. **`relative_position_id`.** No positions or ids were changed.
7. **`for_each_scope_loop`.** None used.
8. **Scopes.**
   - Development progress runs in state scope.
   - `give_guarantee` runs in USA scope.
   - `diplomatic_relation` runs in USA scope, as in the original.
   - `send_equipment` runs in PHI scope.
   - `remove_from_sphere` runs in the member's scope.
9. **Transitions file.** PHI is not in it, so nothing is affected.
10. **Pulses.** No pulse logic was added.

`check_generated_content.py` crashes: `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py`. This is outside PHI files.

## Hooks / shared changes
- Ledger: no shared-file edits.
- Hooks are listed in `ledger/PHI_1950s.md`. Wanted: Japan's tree reads `JAP_Pays_PHI_Reparations`, the USA tree reads `PHI_US_Bases_Confirmed`, and an on_startup caller is added for `PHI_Timed.1-5`.

## Cuts and merges
- None cut.
- Establish the Central Bank was renamed "Strengthen the Central Bank" to separate it from Inaugurate the Central Bank.

## Focuses needing art
These share generic icons with other focuses:
- Resume Sugar Exports to Japan
- Reclaim Huk-Occupied Haciendas
- The Huklabahap Rebellion
- The Indochina War
- Defeat of the Huklabahap

## Not verifiable without the game / historical doubts
- The direction of `diplomatic_relation` (docking rights) in USA scope is kept from the original.
- Water-tier flags on states 872 and 1952 are assumed to be set.
- `renewable_powerplant` slots in the Cordillera are unknown; the reward falls back to development.
- The Laurel, Avelino, Yulo and Manahan paths are counterfactual by design.
- Laurel–Langley (1955) appears in both the Magsaysay and economic branches.

## Suggestions (not built)
- A PHI 1960s tree (Macapagal / Marcos). The tree currently never swaps.
- Call `PHI_Hacienda_Init` so the hacienda-control modifier is used.
- Cut the starting spirits from 6 to 4 in the history file.
- A Sabah claim chain (1962) and Maphilindo diplomacy with MAL and INO.
