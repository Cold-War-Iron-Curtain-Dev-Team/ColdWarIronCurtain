# BRA_50s report (Brazil 1950s, tier 2)

**Status: done, with one decision for the coordinator.** The tree is still switched off: `add = 0` since commit 0680a001f4 ("unfinished trees disabled", July 2026). Brazil currently plays `empty_focus` until `brazil.16` loads `BRA_60s` around 1 January 1960. I reworked the tree but left the switch alone. To enable it, change `add = 0` to `add = 10` at `BRA_50s.txt:6`. A `date < 1959.12.1` gate is already in place, so the 1980 start will not pick it.

## Pass 1 summary

- **Lifespan:** 23 May 1949 to about 1 January 1960 (`brazil.16`, day 3875), which is about 775 focus points.
- **Branches:** Dutra opening (5 focuses). Then the 1950 election (event `brazil.1`) chooses Vargas (17), Gomes (16) or Machado (16). The 1955 election (`brazil.4`) chooses Kubitschek (22, with a roads-or-rail fork) or Távora (17). Shared Air (12), Army (10) and Navy (11) branches. 132 focuses.
- **Holes:** 36 empty rewards. Rewards were mostly free factories and lump PP/stability. Foreign policy was one-sided opinion. A broken sphere join. A Brasília move that is lost at the 1960 swap. Exodus mitigation in one state only. No AI weights. The Adhemar 1955 path has no branch.
- **Scores before (0-3):** tradeoffs 0 (almost nothing costs anything); CWIC mechanics 0 (5 focuses touched one); modifier range 1 (consumer_goods_factor everywhere); clarity 1 (no tooltips, 4 missing descs); diplomacy 0 (opinion only); integration 1 (election events wired, nothing else); AI 0; loc/icons 1; layout 2; off-history 1 (Korea softlock, unguarded foreign tags).

## Changes by branch

- **Opening (Dutra):**
  - Plan SALTE raises development policy and healthcare.
  - Free buildings became development progress.
  - The Italy deal is a two-ended event (brazil.20).
  - The OAS Charter gives a small one-way opinion boost and sets a flag.
- **Elections:**
  - All 7 election focuses are event-only, with tooltips and AI weights.
  - The Gomes and Vargas wins end the Estado Novo legacy.
- **Vargas:**
  - Wage, union, Arinos Law and Goulart now use the workers and minorities law swaps, wage/demand spirits and inflation −2.
  - Petrobras is upgraded by National Oil through `swap_ideas`.
  - BNDE raises the development policy.
  - The US Joint Commission is a loan through brazil.21.
  - Tonelero and the suicide have rewards; the suicide sets `BRA_Vargas_Martyr`.
  - Rural exodus is eased across the Northeast.
- **Gomes:**
  - US arms (brazil.22) and the sphere join (brazil.23) are now requests the USA answers.
  - Korea support sends 2,000 rifles from our own stock and can be bypassed.
  - Military, navy and education policy steps.
  - Moves toward the market and private ownership.
  - Research slot removed.
- **Machado:**
  - Corporate tax step, corruption, development policy (BNDE) and Petrobras.
  - South American NAP invitations (brazil.24) replace the forced pacts and guarantees.
  - Economic bloc spirit.
- **Kubitschek:**
  - The Target Plan raises development policy (+3 inflation; the Downsides focus pulls inflation back down by 1 and adds corporate tax).
  - Development progress in 12 named states.
  - Dams build water infrastructure.
  - GEIA and consumer goods use `cwic_add_consumer_industry`.
  - SUDENE ends the exodus.
  - Roads or rail removes Underdeveloped Infrastructure.
  - Brasília is moved by a scripted effect, with a 21 April 1960 fallback event (brazil.19).
- **Távora:**
  - Service and military policy steps, a move toward private ownership, workers law −1, corruption and development progress.
  - US sphere request, US loan request, US arms request.
  - SADI invitations.
- **Military:** 14 empty focuses get tech bonuses or navy policy. Free building slots are removed. Shared spirits are timed.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 132 | 132 |
| Total days (cost×5) | 6425 | 3630 |
| Empty rewards | 36 | 0 |
| Missing loc | 4 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 5 | 60 |
| Distinct modifiers in family spirits | 30 | 46 |
| Permanent spirits at start | 10 (history, not owned) | 10 |
| Permanent spirits at end: Vargas→Kubitschek | 10 + 4 = 14 | 10 − 2 + 2 (National Oil, BNDE) = 10 |
| Permanent spirits at end: Gomes→Távora | 10 + ~6 | 10 − 2 + 1 (Standard Oil) = 9 (Banned Communism replaces Agitation) |
| Two-ended diplomacy focuses | 0 | 10 |
| Forks with AI weights | 0/9 | 9/9 |
| Lint FAIL | 49 (baseline) | 0 |

## Mandatory checks

1. **Removed paths.**
   - `Close_NATO_Ally`, `korean_war_volunteers` and `literacy_campaign` are no longer given to Brazil. Their readers (WW3 effects, faction icon GUI, IC_scripted_effects cleanup, other trees) are generic and do not need Brazil.
   - `policy_minorities_temp_*` is replaced by `swap_minorities_ideas`.
   - `BRA_Tavora_Trade` moved from Build Docks to Trade With America.
   - `BRA_Tax_Cut` is no longer added and has no other reader.
   - `news.1647` is now fired by the scripted effect.
   - No flag, focus id or event was removed.
2. **Tags:** USA, ITA, KOR, KPA, ENG and CAN exist (lint clean).
3. **No `has_building`:** none.
4. **No `free_building_slots` on province buildings:** only on synthetic_refinery and renewable_powerplant.
5. **No `$PARAM$`:** all new effects use temp variables.
6. **`relative_position_id`:** none used.
7. **No `for_each_scope_loop`:** none used.
8. **Scopes:**
   - `add_resource` was moved to country scope.
   - `add_to_sphere` runs in Brazil's scope.
   - The NAP is set in the invitee's scope with FROM.
   - The loan runs in FROM with the lender target saved in ROOT.
9. **Transitions file:** it has no Brazil block. The swap is `brazil.16` (mine), which still loads `BRA_60s`.
10. **On-actions:** no new pulse logic.

## Lint and tools

- Lint: 0 FAIL, 0 WARN on all touched files (baseline 49 FAIL).
- `check_generated_content.py` crashes with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py:31`. This is outside my files.

## Cuts and merges

- Removed research slots (INPA, US Tech Share).
- Removed free buildings, free resources and lump PP.
- Removed the duplicate Korean volunteer spirit and Close_NATO_Ally.
- No focuses were cut. The commented Adhemar blocks are left as they were.

## Focuses needing art

- BRA_Vargas_Suicide uses the Estado Novo icon; a Carta-Testamento icon is wanted.
- These still use borrowed placeholders: BRA_Kubitschek_Oil, BRA_Kubitschek_Heterodox, BRA_Tavora_Placate_Army, BRA_50s_Army_Elite, BRA_50s_Navy_* (battleship placeholder) and BRA_Vargas_Conspiration.

## Unverifiable without the game

- Whether `send_equipment` with archetype names sends a partial amount when the US stockpile is short.
- The size of a loan with `purchase_amount_temp = 1` relative to Brazil's budget.
- The effect of +3 inflation on the economy.
- The NAP invite AI acceptance rates.
- Historical doubt: Gomes sending rifles to Korea is alt-history; Vargas refused troops in 1951.

## Suggestions (not built)

- Build an Adhemar de Barros 1955 branch ("rouba mas faz").
- Trim the starting spirits in history (Vale and Amazon Frontier have empty modifiers).
- Have BRA_60s read the hooks in the ledger.
- Add a 1958 World Cup event that removes the Mongrel Complex spirit.
- Turn the Gloster Meteor (cotton barter) and the Minas Gerais purchase into consent events with ENG.
