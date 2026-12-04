# FRE_50s_Indochina report (French Far East Expeditionary Corps, tag FRE, Tier 1)

Status: **done** (Pass 1 plan touched no focus count and no structure; Pass 2 applied; Pass 3 lint clean).

## What the tree is
- **Loader:** not dead. No `load_focus_tree`; the engine picks it at game start through its `country` weight (factor 0, +10 for tag FRE, `default = no`). FRE exists in the 1950 start owning Hanoi. FRE does not appear in `CWIC_focus_tree_transitions.txt`; the tree ends with the corps' dissolution (`fre_dissolution_cleanup`).
- 80 focuses, 1,654 days at 5 days per point; four branches: Metropole (6), operations/battles (26, date- and campaign-gated), Brothers in Arms (9), Economy (39). Exclusive paths: Victory / Geneva / Fall of Saigon finale; Castor vs Hedgehog Network; Arm the National Army vs Associated State Armies; New Currency vs Keep Piastre; Bourgoin vs Resource Exploitation; Tonkin Railway Company vs Vientiane Railway; Postwar Reforms vs War Loot.
- Scores (0-3): tradeoffs 2 (eco forks move the FRE_ECO meters both ways), CWIC mechanics 2 after (was 1), modifier range 2, clarity 2, diplomacy 1 (one-way opinion and aid notices), integration 3 (struggle, VIN campaigns, Geneva), AI 3 after (was 1), loc 3, layout 2, off-history 2.

## Changes by branch
- **Operations / finale:** struggle scores now go through `indochina_struggle_grant_pro_france` / `_escalate` / `_deescalate` (same numbers); root PP 100 -> 50; Victory stability/war support 20% -> 10%; AI weights on all three finale outcomes (Geneva x5 historical).
- **Metropole:** A Telegram to Paris PP 100 -> 50; struggle wiring.
- **Brothers in Arms:** struggle wiring; Montagnard Loyalty uses `fre_gcma_expand_network` (Trinquier event can fire) and gets a bypass when no highland state exists; Arm the National Army gets AI weight; Associated State Armies requirements get tooltips.
- **Economy:** all 13 flat-money calls removed: hospital -> healthcare spending step; land sales -> one step toward private economy + 40 War Credits; asset confiscation -> +30 War Credits; construction costs -> War Credits (10/15/30/40) with a matching requirement waived after the war; two trivial ones dropped. Old social-law steps replaced by `swap_workers_ideas` (to 4) and `swap_minorities_ideas` (to 3). Two permanent spirits now timed 730 days. Three empty rewards filled. Resource and bunker rewards check ownership. AI weights on all eco forks (historical: Keep Piastre, Resource Exploitation, Tonkin Railway Company, War Loot).
- **Spirits:** `FRE_Under_Metropole_Command` merged into `FRE_Expeditionary_Command` (start count 5 -> 4).
- **Events:** FRE_Metropole.1/.2/.3/.6/.8 lose the France-to-corps money transfer; .9 Supplementary Cash Vote pays +80/+40 War Credits; AI gates on `currentMoney` -> `CWIC_is_fiscal_crisis`.

## Counts

| Metric | Before | After |
|---|---|---|
| Focuses | 80 | 80 |
| Days (x5) | 1,654 | 1,654 |
| Empty rewards | 3 | 0 |
| Missing loc | 0 | 0 |
| Flat-money calls (tree / events) | 13 / 21 FAIL lines | 0 / 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic (budget, law swap, development, struggle API) | 1 budget + 0 struggle API | 7 budget/law/development + 11 struggle API |
| Distinct modifiers in family spirits | unchanged (merge keeps all tokens) | unchanged |
| Permanent spirits at start | 5 | 4 |
| Permanent spirits at tree end (eco path, both forks) | up to 7 | 4 |
| Diplomacy focuses | 6 | 6 |
| Forks with AI weighting | 3 / 15 | 15 / 15 |
| Lint FAIL / WARN | 34 / 14 | 0 / 0 |

## Mandatory checks
1. Removed paths: `add_ideas FRE_Under_Metropole_Command` (only other reader: `remove_ideas` in dissolution cleanup, harmless; modifiers moved to Expeditionary Command, init removes the old idea from saves); manual `FRE_GCMA_Network` add (same variable via `fre_gcma_expand_network`); permanent `add_ideas` of Infant Illness Prevention / Pay Raise (no other readers); money calls. No flags, events or focus ids removed. Pass.
2. Tags used: FRA, VIE, USA, LOS, CAM, TAI, TAM, NUN, THO, CCC, VIN, all existing; no new tags. Pass.
3. No `has_building`. Pass.
4. No `free_building_slots`. Pass.
5. No `$PARAM$`; all effects use temp variables. Pass.
6. `relative_position_id` unchanged. Pass.
7. No `for_each_scope_loop`. Pass.
8. Scopes: development progress inside `every_owned_state`; law swaps on ROOT; struggle grants switch to FRA internally. Pass.
9. FRE is not in `CWIC_focus_tree_transitions.txt`. Pass.
10. No new pulse logic. Pass.

`check_generated_content.py`: crashes with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py` (tool import path; outside my files).

## Shared-file changes
See `ledger/FRE_50s_Indochina.md` (one loc line in FRE_events_l_english.yml).

## Cuts and merges
- Merged `FRE_Under_Metropole_Command` into `FRE_Expeditionary_Command`.
- Dropped the tiny money cost on Maintain Stable Rice Paddy Production and the money gain on Expand SFCT's Campha and Hon Gai Coal Mines.

## Focuses needing art
None new. Reused icons (Operation Bretagne uses Brochet's, Adolphe and Hedgehog use Na San's, Camargue uses Mouette's, Chanson Pacification uses Coordinate with Saigon's) could get their own art.

## Not verifiable without the game
- Spending/law step tooltips on FRE (spending variables assumed initialised for all tags).
- Whether 4,075 -> 1,464 railway and DBP provinces still match the map (unchanged).
- Historical doubt: AI historical weights on Keep Piastre and Tonkin Railway Company are judgment calls.

## Suggestions (not built)
- Convert the 62 hand-written struggle writes in FRE_Events.txt and FRE_Indochina_Effects.txt to the struggle API.
- Lower `FRE_Indochina_War_Credits` political power gain (+60%).
- Replace remaining instant buildings and free slots in the economy branch with development progress on named states.
- Court the American Mission: a USA accept/decline aid event; a VIE handover event using `FRE_ECO_Postwar_Reforms_Drafted`.

## New files
None.
