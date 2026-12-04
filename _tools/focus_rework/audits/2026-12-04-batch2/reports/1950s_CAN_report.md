# 1950s_CAN report (tier 2)

Status: **done**. Full audit in `../1950s_CAN_audit.csv` (65 rows; row 65 is the loan fix).

## What the tree is
Single Canada tree (`1950s_CAN`, loaded by country weight, no transition). Politics: root BNA Act 1949, four election focuses (1949, 1953, 1957, 1958) completed by `Canada_Elections.1-4`, each opening a CCF, Liberal or PC branch (12 branches; 11/11/4/9 focuses per period). Plus an economy branch (9), armed forces (army, RCAF, RCN; 16), and now an External Affairs column (6). No mutually exclusive forks: the election event picks the branch.

## Changes by branch
- **All focuses**: removed the empty duplicate `completion_reward` blocks; wrote a description for every focus; election-locked focuses explain themselves.
- **Party victory focuses**: hand the winner a party programme spirit (Regina Manifesto / Liberal Ascendancy / National Policy Renewed), replacing the previous party's; each period's capstone upgrades it (Co-operative Commonwealth / Liberal Consensus / Northern Vision).
- **CCF**: healthcare, welfare, education and tax steps; economic axis steps toward public/planned (Mixed Economy steps back to market); worker and minority laws; development spending; Development Bank raising development spending; Saskatchewan dam with water works and irrigation; UN condemnation of South Africa.
- **Liberal**: wartime debt repaid with credit-rating progress; family allowances, pensions, hospital insurance, unemployment as spending steps; equal pay law; Equalization as Atlantic development; Commonwealth and US trade offers answered by the other country; Columbia River Treaty answered by the USA; Avro Arrow funding raises air spending.
- **PC**: tax cuts as bracket steps; oil as real oil deposits (Edmonton, Calgary); corruption cuts; media law level 3 replaces removed ideas; deficit spending as a public-services step with inflation; British trade offers; Avro Arrow cancellation lowers air spending.
- **Economy**: root, Atlantic provinces develop instead of free slots/factories; libraries an education step; TV a consumer electronics industry.
- **Military**: unchanged except a timed staff spirit.
- **External Affairs (new, 6 focuses)**: A Middle Power, Korea Special Force (event to South Korea), Brigade for Germany (NATO members), St. Lawrence Seaway (event to USA, or build alone by raising development spending), Pearson's Peacekeepers (UN peacekeepers for Egypt in the Suez Crisis), NORAD (event to USA, or Mid-Canada Line).

## Counts

| | before | after |
|---|---|---|
| Focuses | 159 | 165 |
| Days (cost x5) | 7,950 | 8,135 |
| Empty rewards | 17 | 0 |
| Missing loc | 158 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 0 | 100 |
| Distinct modifiers in family spirits (CAN_ideas.txt) | 0 (no file) | 19 |
| Permanent spirits at start | 2 | 2 (+1 programme at 1949 election) |
| Permanent spirits at end: Liberal / CCF / PC path | ~12 / ~12 / ~9 | 3 / 3 / 4 |
| Diplomacy focuses (two-ended or UN) | 9 (opinion only) | 20 |
| Forks with AI weighting | 0 of 0 | 0 of 0 |
| Lint FAIL | 181 | 0 |

## Mandatory checks
1. Removed paths: no focus ids, flags or events removed. Removed effects: `create_operative_leader` (Delta Team), hand-added `Inflation_Crisis`/`Inflation_Crisis2`, `policy_media_temp_*`, `add_offsite_building`, unilateral `trade_treaty_*`; none read elsewhere for CAN. Flags `aviation_effort_AB`, `naval_effort_built`, `Avro_Arrow_Funded` still set. All events previously fired still fire.
2. Tags: KOR, KPA, USA, EGY, ENG, FRA, WGR, SAF, AST, NZL, RAJ, PAK, SRL, MEX all in `common/country_tags/`.
3. No `has_building`.
4. `free_building_slots` only on state buildings (agri complex, power plants, industrial complex, office park, rocket site, dockyard).
5. No `$PARAM$`; all scripted effects take temp variables.
6. No `relative_position_id`.
7. No `for_each_scope_loop`.
8. Scopes: development and terraforming in state scope; UN queue and spending steps in country scope; `canada.*` answers apply Canada's effects inside `FROM`.
9. `CWIC_focus_tree_transitions.txt` has no Canada block; nothing changed.
10. No pulse logic added.

Lint: 0 FAIL, 0 WARN on all touched files (baseline 181 FAIL, 142 WARN). `check_generated_content.py` could not run: `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py` (tool import path, outside my files).

## Cuts and merges
None. Two research slots removed (Open More Libraries, Expand Provincial Education Funding) in favour of education spending steps.

## Focuses needing art
New focuses reuse sprites: A Middle Power (`GFX_British_UN_Flag`), Brigade for Germany (`GFX_NATO_Canada`, also used by Strengthen American Canadian Relations), NORAD (`GFX_goal_generic_radar`, also Expand Radar Systems), Seaway (`GFX_Generic_Maritime_Trade`). Own art wanted for all four.

## Not verifiable without the game
- 1957 to 1958 snap election firing (`election_frequency = 48`).
- Radar station placement in Churchill/NWT/Nunavut states; rocket site in Sudbury.
- Whether the AI USA accepts as weighted.
- Historical doubts: OAS membership (1990 in reality); Liberal/PC 1958 branches carry Pearson/Diefenbaker-era 1960s events (Avro Arrow, Bomarc, Common Market).

## Suggestions (not built)
- Colombo Plan aid focus linking to RAJ, PAK, SRL.
- Pipeline Debate (1956) event that weakens the Liberals before the 1957 election.
- USA-side reads of `CAN_USA_seaway_partner`, `CAN_USA_NORAD`, `CAN_USA_columbia_treaty`.
- A 1960s Canada tree reading the programme spirits and story flags.
