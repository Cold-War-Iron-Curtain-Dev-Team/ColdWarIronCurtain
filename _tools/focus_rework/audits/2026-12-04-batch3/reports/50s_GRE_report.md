# 50s_GRE report (tier 2)

Tree `GRE_50` (`common/national_focus/50s_GRE.txt`), loaded by `country` factor for GRE; no transition loads or replaces it (Greece has no later tree; `CWIC_focus_tree_transitions.txt` only sends PDG to `COM_GREECE_60s`). Shared focuses `GRE_Cyprus_Question` and `GRE_establishing_ministry_of_defence` live in unowned files and were not touched. Election markers are completed by `events/Greek_Elections.txt` (unowned), fired from `IC_scripted_effects.txt`.

Status: **done**. Full findings table: `50s_GRE_audit.csv` (80 rows).

## Changes by branch

- **Marshall Plan / common economy**: flat money and free factories replaced by development progress in named states (Attiki, Makedonia), irrigation (`water_infrastructure`, water tier) in Thessalia, a healthcare spending step, consumer-industry points for Hellenic Cables. Reconstruction decisions now actually wait for Rebuild Greek Infrastructure.
- **Elections 1950-1958**: 15 empty markers given rewards; election and leader markers gain an off-history fallback (window passed + ruling party) so a missed election no longer softlocks the rest of the tree; all 10 forks AI-weighted with history and game rules.
- **1950-1951 politics**: repression and Law 511 swaps guarded; Crusade Against Communism retired once PDG is gone; PP/stability payouts cut to 25-50 / 0.03.
- **1951 common**: US loan is a real 0.5bn debt; IKY raises education spending; Tavropos dam moved to Thessalia with irrigation; NATO focus files a real NATO motion; Korea focus sends a battalion through a KOR accept/refuse event.
- **1952 Papagos / Plastiras**: both death markers completable (date fallback); US alignment and bases are now USA-answered events (sphere join, access + docking + aid); Balkan Pact focus reads Yugoslav treaty flags; banks merger is credit rating; bureaucracy reform cuts corruption.
- **1952 common**: devastation, hyperinflation and inflation handled through guarded swaps and inflation-rate steps; infrastructure focuses no longer grant phantom slots; power plants placed in the right states (Ptolemaida in Western Macedonia) with slot checks.
- **1956 / 1958**: living standards, equality and welfare focuses use welfare spending and lower-bracket tax; filler permanent spirits made timed; General Directorate replaces the repression spirit; EEC association is a request answered by an EEC member, and the no-tariff agreement depends on it; resource focuses fixed (no crude oil in Attiki; lignite in Western Macedonia; bauxite in Sterea Ellada).

## Counts

| Measure | Before | After |
|---|---|---|
| Focuses | 130 | 130 |
| Total cost (days) | 6120 | 3685 |
| Empty rewards | 15 | 0 |
| Missing loc keys (title/desc) | 23 | 0 |
| Empty descriptions | 107 | 0 |
| Flat-money calls | 3 | 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic | 1 | 63 |
| Distinct modifiers in `greece.txt` country spirits | 30 | 33 |
| Permanent GRE national spirits at start | 10 (+European_Development) | 10 (history file, unowned) |
| Permanent at tree end, historical path (Venizelos-Plastiras-Papagos-Karamanlis) | ~13 | 8 |
| Permanent at tree end, centre path (Papandreou 1956/58) | ~11 | 6 |
| Diplomacy focuses (two-ended) | 9 (0) | 9 (7) |
| Forks with AI weighting | 0/10 | 10/10 |
| Lint FAIL | 44 | 0 |

## Mandatory checks

1. **Removed paths still reached**: removed `remove_ideas = GRE_imported_food` (no file adds it), `remove_ideas = gulag_politic` in Close the Exile Camps (Greece never gets it), permanent adds of `centralise_banks`, `increased_living_standards`, `egalitarian_beliefs`, `GRE_automobile_industry` (no reader outside this tree), research slot, flat money, free slots, the `bypass = has_global_flag greek_elections_*` blocks (flags still read in `available`), direct `give_military_access`/docking (now in `greece.23`). No flag, event caller, focus id or decision unlock removed; `greece.10` keeps its caller. Idea `KEA` renamed `GRE_KEA`: no reference anywhere outside `greece.txt` and its loc (both updated).
2. **Tags**: KOR, USA, YUG, SOV, PDG, GRE all in `common/country_tags/00_countries.txt`.
3. **has_building**: none.
4. **free_building_slots on province buildings**: none (industrial_complex, steel_factory, synthetic_refinery, dockyard, fossil/renewable powerplant, office_park, agri_industrial_complex only).
5. **$PARAM$ / parameter blocks**: none; temp variables then `= yes`.
6. **relative_position_id**: unchanged; all point at earlier focuses.
7. **limit in for_each_scope_loop**: none used.
8. **Scopes**: development progress and water tier in state scope; `add_to_sphere` in GRE (FROM) scope with its temp variable; `send_equipment` from the sender's scope; loan in country scope.
9. **Transitions**: `GRE_50` is not loaded or replaced in `CWIC_focus_tree_transitions.txt`; nothing to break.
10. **Pulses**: none added.

Lint on all 7 owned files: 0 FAIL, 0 WARN (baseline 44 FAIL, 16 WARN). `check_generated_content.py` crashes on `ModuleNotFoundError: check_unset` (tool import path, not these files); with `PYTHONPATH=_tools/companies` it passes (11 files reproduce, 680 effects unique).

## Hooks

See `ledger/50s_GRE.md`. New readable flags: `GRE_applied_to_NATO`, `GRE_US_alignment_*`, `GRE_US_bases_*`, `GRE_Sparta_Battalion_sent`, `GRE_balkan_pact_backed`, `GRE_EEC_association*`, `GRE_hosts_us_missiles`. Reads: YUG `YUG_ANKARA_GRE_DECLINED` / `YUG_BLED_GRE_DECLINED`, global `balkan_pact_formed`, `UNCOM_*`, `EEC_Formed`, `Sphere_Leader`.

## New events (events/Greece.txt, namespace `greece`)

`greece.20`/`21` (US sphere request/reply), `greece.23`/`24` (bases offer/reply), `greece.26` (Korea reply), `greece.28`/`29` (EEC request/reply); `greece.10` rewritten as the KOR side. Each request has accept and decline with a result on both sides. No new files.

## Cuts and merges

None. No focus added or removed. `GRE_2nd_energy` tooltip dropped (it promised decisions that do not exist).

## Focuses needing art

None required; all icons are defined. Reused generic icons that would benefit from Greek art: `GRE_closer_ties_USA` (Chinese mission icon), `GRE_fix_relations_USA` (same), `GRE_dimotikes_1954` (Yugoslav proclamation), `GRE_DOW` (oil profits), `GRE_Statefunded_rubber` / `GRE_Neotex` (rubber).

## Not verifiable without the game / historical doubts

- Leader-marker fallbacks assume the government is Right (`conservative` / `Liberal_Conservatism`) or not; a monarchist or junta government would get the centre branch.
- `cwic_take_loan` with lender USA: whether the USA's own treasury is charged.
- AI acceptance of NATO council vote for Greece in 1951-52.
- US MRBM: Greece agreed to NATO nuclear stockpiles in 1959 but never hosted MRBMs; the focus also sits before the 1957 electoral reform in the tree.
- Identities of Kalpinis Metal, Rokas, RAM and the 20 Industrial Areas programme unverified.

## Suggestions (not built)

- A 1961-1967 branch: 1961 election and Karamanlis' resignation (1963), Centre Union government, the 1965 Apostasia, Constantine II, the road to the 21 April 1967 coup (events `greece_coup_1967.*` already exist without a focus caller).
- A two-ended Istanbul pogrom (September 1955) pair with 50s_TUR.
- Merge Law 509, Law 511 and the repression spirits into one emergency-laws spirit in history and tree to reach 3-4 permanent spirits.
- Delete or rebuild the dead `GRE_Kill_Communists` decision.
