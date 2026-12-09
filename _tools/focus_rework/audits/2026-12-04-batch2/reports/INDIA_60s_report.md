# INDIA_60s report (RAJ, India 1960s)

## Changes by branch
- **Whole tree:** costs cut from 10 to 5 (27 big reforms cost 8). All 230 missing descriptions written. Titles tidied. Every fork has ai_will_do.
- **Foreign policy (Pro-Soviet / NAM / Pro-American):** now `mutually_exclusive`, with AI weights from the RAJ_foreign_policy_1960 game rule (NAM is historical). Partner focuses check that the partner exists and is not at war with India, with bypasses.
- **Indo-Soviet Treaty:** asks SOV through the new event CPI_FP.4. If accepted: non-aggression pact, Soviet advisors for 5 years, 25 jets, 3000 infantry equipment, 1000 artillery. If declined: CPI_FP.5, −25 PP.
- **Economy/industry:** free factories and slots replaced by development progress in named states, plus planned/market, public/private, tax, inflation and corruption steps. Research slot replaced by education spending.
- **Laws:** the old law steps now use swap_womens/workers/media_ideas targets (women ≥5, workers ≥7 or ≤4, media ≤2 or ≥4).
- **Kashmir/Pakistan:** dead kashmir_* variables replaced by stability, policing and PP. Treaty of Lahore gives Days of Rage for 730 days. Pakistan ties last 1825 days.
- **Bangladesh 1971:** Refugee Crisis in Bengal gives a welfare step instead of the permanent Bengali_Refugees2. Bengali Discontent lasts 730 days. The dead Mukti_Bahini_On_Map flag is gone.
- **Defence:** Civil Oversight lasts 1825 days. Transfer Air Technology gives a jet_multirole5 tech bonus.
- **Repression:** now actually applies india_political_repression.
- **Events:**
  - USA_INDIA60s.2/.3 can now fire, and their missing pictures were replaced.
  - The .3.b tech bonus was reduced.
  - If the 1957 election stalls, the tree still loads after 1960-12-31.

## Counts
| | Before | After |
|---|---|---|
| Focuses | 231 | 231 |
| Days (all focuses) | 11550 | 6180 |
| Forks with AI | 3/19 | 19/19 |
| Empty rewards | 20 | 0 |
| Missing loc | 230 | 0 |
| Lint FAIL / WARN | 257 / 23 | 0 / 0 |

## Mandatory checks
1. **Removed paths:** no focuses removed.
   - Anglo_Dominated_Military: no adder anywhere, so removing the remove_ideas is harmless.
   - kashmir_*, Mukti_Bahini_On_Map, bonus_fpp_modifier, price_adjust_food: no readers in the 60s scope.
   - office_park_penalty: only read inside INDIA_70s's own block (hook).
   - Bengali_Refugees2: still removed by India.txt events 823/909.
   - soviet_repression: replaced by india_political_repression.
   - **Result: PASS.**
2. **Country tags:** ENG, SOV, USA, FRA, PAK, NEP, SRL, PRC, BAN and RAJ exist. PASS.
3. **No has_building:** PASS.
4. **free_building_slots:** used only in a state-scope limit for renewable_powerplant, which is a state building, not a province building. PASS.
5. **No $PARAM$ or parameter blocks:** PASS.
6. **relative_position_id:** not used. PASS.
7. **No limit inside for_each_scope_loop:** none used. PASS.
8. **Scopes:** development progress runs inside state scopes, with an ownership check and capital fallback. The CPI_FP.4 effects are scoped to SOV/RAJ. PASS.
9. **Transitions file:** RAJ lines 27–28 and 398–425 are unchanged, and the INDIA_70s load in 1973 still works. PASS.
10. **Tag-specific on_actions:** India_Elections.3–5 are untouched; no new on_actions were added. PASS.

## Lint and tools
- **focus_lint on the 7 owned files:** 0 FAIL, 0 WARN (baseline 257 / 23).
- **check_generated_content.py:** a plain run crashes with `ModuleNotFoundError: check_unset`, imported by `_tools/companies/build_companies.py`. This is an environment issue, not caused by this change. With `_tools/companies` on sys.path it passes: 11 generated files reproduce, and 680 effects each have one definition.

## Cuts and merges
- None. No focuses were added, removed or moved.

## Art needs
- Optional: 4 dedicated pictures for USA_INDIA60s.1–4 (generic ones are used for now).

## Unverifiable without the game
- Development state IDs were checked against history state names only.
- CPI_FP.4 AI acceptance in practice.

## Open issues and suggestions
1. Approach UN for Ceasefire queues no UN resolution. Action 11 would clash with the India_Pak_War_65 chain.
2. Events add permanent ideas: Kashmiri_Autonomy, Peasant_Unrest2/3, Operation_Nursat, Indira_Sheikh_Accord, and the Sino-Indian War ideas.
3. INDIA_70s hooks (kashmir_* sign, office_park_penalty, gulag variables); see the ledger.
4. extra_spies (hidden intel idea) kept.
5. Layout unchanged. Some diplomacy is still opinion-only. No sphere moves (India leads its own sphere).
