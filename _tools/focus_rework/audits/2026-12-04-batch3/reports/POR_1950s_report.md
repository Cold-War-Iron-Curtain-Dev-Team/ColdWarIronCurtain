# POR_1950s report (Tier 2)

Status: **done**. 0 focuses added or removed, no restructure. One new exclusive pair (Crackdown on African Local Elites / Increase African Local Autonomy). Full row-by-row list in `POR_1950s_audit.csv` (103 rows).

## What the tree is
`Portugal_1950s`, loaded for POR by country factor; never replaced (no POR entry in `CWIC_focus_tree_transitions.txt`, the 1960 `load_focus_tree = POR_1960s` in history is commented out). Branches: armed forces (x 0-16), PIDE/politics (19-26), economic policy and colonial policy (28-34), Planos/emigration (36-48), Africa (49-64), Asia (66-72), and the 1958 election split (Salazar path x 17-23, Delgado path x 24-38, itself split Left/Right).

## Changes by branch
- **Military:** XP cut, spending steps on the roots; Sabres via USA consent event (POR_MIL.10-12); Azores air base + NATO cooperation; FAL import existence-checked and cut to 10k; Iberian Redoubt timed; command power removed; junk VTC block removed.
- **PIDE/politics:** policing steps, Tarrafal reduces repression, censorship no longer pays 100 PP at the floor (timed Blue Pencil), patriotic schools timed, PP rewards removed, Colonial Act event PP removed.
- **Economic/colonial policy:** autarky fork tooltipped and AI-weighted, autarky timed, oil events now pay out (Cabinda), plantations/investment/diamonds become cash-crop slots, development and credit; Rhodesia labour deal two-ended; Civilizing Mission/Lusotropicalism both real timed spirits; forced-labour fork has real stakes (Forced_Colonial_Labor modifiers); colonial autonomy pair made exclusive and timed.
- **Planos/emigration:** 14 stub effects implemented (`POR_scripted_effects.txt`); flat money (2) gone; free factories become development progress with slot checks; development spending raised by both Planos.
- **Africa/Asia:** wrong-state bugs fixed (Bissau event built in Cabinda; Mozambique focus built in Benguela); ownership available/bypass on Luanda, Benguela, Goa, Macau, Timor; Macau rubber removed.
- **1958 election:** markers locked to POR_Delgado.1 with tooltips; President Delgado now changes government; event AI-weighted and picture fixed; Salazar path: constitution amendment ends elections, SA trade two-ended; Delgado path: coalitions add popularity, opinion spam reduced, NATO integration and Eastern Bloc trade-off.
- **Loc:** all 123 descriptions written; 3 titles fixed; 23 tooltips; 18 new event loc keys; 5 new idea names and 21 idea descriptions.

## Counts
| Metric | Before | After |
|---|---|---|
| Focuses | 123 | 123 |
| Total days | 6,150 | 3,680 |
| Empty rewards | 2 | 0 |
| Missing loc (missing / empty desc) | 1 / 122 | 0 / 0 |
| Flat money / influence calls | 2 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 38 (14 of them only stub calls) | 78 |
| Distinct modifiers in family spirits | 26 | 35 |
| Permanent spirits at start (history) | 7 | 7 (history not owned) |
| Permanent spirits at end, Salazar historical path | ~13 | 5 |
| Permanent spirits at end, Delgado Right / Left | ~11 / ~10 | 5 / 4 |
| Diplomacy focuses (two-ended) | 9 (0) | 9 (3: USA, ZIM, SAF) |
| Forks with AI weighting | 0/16 | 18/18 |
| Lint FAIL / WARN | 7 / 17 | 0 / 0 |

## Mandatory checks
1. Removed paths: `POR_civilizing_mission` moved from event POR_Colonial_Policy.1 into the focus (only caller). `literacy_campaign_underway` flag: no readers. `MutualAssistanceProgramFunding`: never read anywhere. `Encouraging_Urban_Migration` (empty shared idea) no longer added by POR; still used by nothing else. `Salazar58.4` now fired from SAF's accept option instead of directly. ZIM's spirit and SAF's `infrastructure_boost_general` now come from their accept options (timed). No focus ids, flags (`choseautarky`, `Cabindan_Protectorate_Preserved`) or events removed. External readers of POR focus ids: `portugal.txt` (POR_President_Delgado, kept), `events/Portugal.txt` (commented only).
2. Tags: POR USA BEL ZIM SAF SPR ENG FRA WGR SOV POL CZE BRA RAJ MCA TIM ANG GNB MZB CAN all in `common/country_tags`; NAT is the NATO scripted alias.
3. No `has_building`. 4. No `free_building_slots` on province buildings (only fossil_fuel_powerplant, steel_factory, agri_industrial_complex). 5. No `$PARAM$`; all temp variables set before calls. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: development, resources, buildings and water tier in state scope; ZIM/SAF ideas and opinions in their own event scope; TIM stability in TIM scope. 9. Transitions file has no POR entry; nothing to break. 10. No pulse logic.
- `check_generated_content.py` (with `PYTHONPATH="_tools/companies;_tools"`): PASS (11 generated files, 680 effects).
- No `cwic_wip_content_enabled` in owned files.

## Hooks
See ledger: `por.2` should read `POR_1958_Elections` so two 1958 election events cannot disagree; USA/ZIM/SAF answer events; outcome flags for Sabres, Rhodesia, South Africa; `POR_PIDE_in_the_colonies`, `POR_rejected_forced_labour_convention`, `POR_rejected_decolonisation`, `POR_Delgado_exiled` wanted by colonial-war, Goa and Santa Maria content.

## Colonial-war decisions
The tree never linked to `Portugese_Colonial_Wars.txt`; those Guinea decisions start when GNB exists (insurgency.1256, 1963+) and take Bissora and Gabu from Portugal. All Guinea focuses scope by ownership, so they still work after that. The tree's new flags are available for a future Angola 1961 start event.

## Cuts and merges
None. Removed only: hidden VTC variant block, duplicate hidden remittances call, dead `MutualAssistanceProgramFunding` and literacy flag writes.

## Focuses needing art
POR_Asian_Possessionsa (GFX_generic_focus_economics_seized_wealth), POR_Restrain_African_Colonization_Initiatives (generic audit), POR_Introduce_a_Quota_System (generic cash crops), POR_Legalize_Unions (generic ruined investor), POR_Right_Wing_Coalition (generic cabinet), POR_Condemn_Portuguese_Royalists (Vatican icon), POR_Encourage_Industrial_Development (IZHMASH truck icon), POR_Crackdown_on_Colonial_Separatists (reuses Increase Colonial Infrastructure), POR_Establish_Radar_Installations_in_Portugal (reuses airbase icon).

## Unverifiable without the game
- `create_ship` with CAN's "River-class" variant for POR (pre-existing).
- `complete_national_focus` from POR_Delgado.1 runs the new marker rewards (standard engine behaviour, not tested here).
- Whether POR has Social Democratic/conservative leaders for the coalitions (pre-existing).
- AI acceptance rates for POR_MIL.10, POR_POL50s.10, Salazar58.5.

## Historical doubts
- Portugal received F-84Gs (1953) before F-86Fs (1958); 50 Sabres matches the later delivery.
- Cuanza basin oil was found in 1955 and Cabinda in 1966; the event keeps the original design (Cabinda pays, Cuanza is a dud) while Exploit Cuanza Oil still pays.
- "Commit to Raising 10 Divisions" reflects the 1952 Lisbon force goals; Portugal actually fielded one NATO division.

## New files
None in the mod. Outputs: `POR_1950s_audit.csv`, `reports/POR_1950s_report.md`, `reports/POR_1950s_commit.txt`, `ledger/POR_1950s.md`.

## Suggestions (not built)
- Angola 1961 uprising (Baixa de Cassanje, 4 February, 15 March) as the start of the Portuguese Colonial War, reading the new colonial flags.
- Santa Maria hijacking (Galvão, January 1961) and the Beja revolt (1962) after Exile Delgado.
- A Goa defence beat reading `POR_rejected_decolonisation` before goa.1.
- EFTA founding (1960) once a European trade-bloc mechanic exists.
- Fold `gulag_politic` and `repression` into `por_repression` at game start to bring the starting spirit count to 5.
- A POR 1960s tree (Salazar to Caetano), since this tree is never replaced.
