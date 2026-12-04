# 60s_NGA report (tier 2)

**Status: done.** Pass 1 audit, Pass 2 rework and Pass 3 lint/walk are finished. No focus was added, removed or renamed; no tree restructure. Every finding is a row in `../60s_NGA_audit.csv` (150 rows).

## What the tree is

- Tree `NGA_1960s` (`common/national_focus/60s_NGA.txt`), loaded for NGA in the Jan–Feb 1960 window by `cwic_update_scheduled_focus_tree` (`CWIC_focus_tree_transitions.txt:145`). No later NGA tree exists. Not changed; the load still works (tree id and `focus_tree_60_reset` untouched).
- 189 focuses. Branches: Federation core, Western Region crisis (Awolowo/Akintola fork), Balewa diplomacy (Congo, South Africa, Cameroons), oil and mining, armed forces, then the January 1966 coup chain (forced by nga60.7) and the July counter-coup fork (nga60.9). Counter-coup failed: Ironsi junta or civilian transition (NCNC/Azikiwe or Dynamic Party/Chike Obi, Hausaland war). Counter-coup succeeded: Gowon or Moscow-aligned junta, both into the Biafran war (BFR secedes via nga60.28/29 from 1967).
- Biafra tag is **BFR** (own tree `BFR_60s.txt`, not owned). Hausaland HAS, Delta DLT.

## Changes by branch

See `60s_NGA_commit.txt` for the line-by-line player changelog. Summary:

- **Structure:** 189 empty duplicate `completion_reward` blocks removed; 59 missing descriptions and one empty description written; 8 title typos fixed.
- **Broken:** Biafran and Hausaland war flags now clear on victory (Reconstruction, Retribution, Rebuild the North were permanently locked); wrong state 1302 (Jordan) fixed to Enugu; Katanga event had no effects; Congo Crisis, British Cameroon, Czech L-29, Ambazonia, West African Federation got bypasses; `Promote_leader` case fixed; nga60.2 and nga60.27 descriptions added.
- **Budget:** 6 flat-money calls replaced (two World Bank loans, credit rating, aid shipment, inflation relief, step toward public ownership). About 25 instant-factory/office-park stacks replaced by development progress in named states with ownership checks, or cut to 1–2 buildings. Budget steps added: services, welfare, military, education, development policy, corporate tax.
- **Social laws:** all removed `policy_*_temp_*` ideas and old step effects replaced with `swap_workers/womens/religious/media/minorities_ideas`.
- **Spirits:** 9 permanent spirits made timed (martial law, British/French/Soviet advisors, militias, army boost, land reform x2, rural development); capitalism and art_and_liberalization replaced by economic-axis steps; centralization and Kemalism now replace a starting negative instead of stacking.
- **Diplomacy (two-ended):** Katanga talks, Turkey treaty, India front, African socialist bloc (3 partners), Soviet sphere, Warsaw Pact, Mauritania ultimatum (now refusable), Biafra raids notice, Biafra relief corridor. Nine new events nga60.77–85 (two are generic accepted/declined replies).
- **AI:** 22/22 forks weighted (`is_historical_focus_on` ×5 / ×0.1; result-gated forks even).
- **Tooltips:** 10 bare flag/focus checks wrapped; 14 new effect tooltips.
- **Costs:** Western crisis chain and Balewa Diplomacy 10→5, Founding of the Republic 10→5, Address South Africa 6→3, Moscow Aligned Junta 16→10.

## Counts

| Metric | Before | After |
|---|---|---|
| Focuses | 189 | 189 |
| Total days (cost × 5) | 8,225 | 7,830 |
| Empty/duplicate empty rewards | 189 duplicate empty blocks | 0 |
| Missing loc (lint) | 59 | 0 |
| Flat-money calls | 6 | 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic | 11 | 44 |
| Diplomacy focuses (event sent abroad) | 3 | 10 |
| Forks with AI weighting | 0/22 | 22/22 |
| Distinct modifiers in family spirits | unchanged (ideas live in shared `New_Ideologies_Ideas.txt`; no idea edits) | unchanged |
| Permanent spirits at start | 4 (tribalism, illiteracy, ethnic divide, Shell-BP) + colonial constitution removed by first focus | same |
| Permanent spirits at end, NCNC path | 5 (+capitalism) | 3 (+OPEC if taken = 4) |
| Permanent spirits at end, Dynamic Party path | 4–5 | 3–4 (Kemalism replaces tribalism; +OPEC) |
| Permanent spirits at end, Ironsi junta path | 8–9 (+centralization, advisors, militias, martial law, liberalization) | 4 (+OPEC = 5) |
| Permanent spirits at end, Gowon path | 6 (+land reform, rural development) | 4 (+OPEC = 5) |
| Permanent spirits at end, Moscow junta path | 6–7 (+advisors, land reform, one-party state) | 4 (+OPEC = 5) |
| Lint FAIL | 88 | 0 |

## The 10 mandatory checks

1. **Removed paths still reached:** removed `add_ideas` of art_and_liberalization, capitalism, comecon_member (now via `COMECON_member_join`), martial_law/advisors/militia/land_reform/military_boost/rural_development (now timed, `nga60.56` `remove_ideas = martial_law` still works on a timed idea); removed `remove_ideas = NGA_shell_bp_PDCNL_2` (now a swap to the national oil corporation); hidden `give_guarantee`, `add_to_sphere`, `SOV add_to_faction` now via accept options of nga60.78–82; `country_event = nga60.27/.37` still fired (wrapped in existence checks); `set_rule can_send_volunteers` dropped per section 5. Grep: none of these ideas/flags is read for NGA elsewhere except `has_idea = rural_development_spirit` patterns in generic decisions (unaffected). No flag setters or focus ids removed; flags read elsewhere (`biafran_war`, `hausaland_war`, `embargoed_civil_war`, `west_african_federation`, `NGA_the_dynamic_party`) keep their setters.
2. **Tags:** every tag in the owned files exists in `common/country_tags/` (checked by script; BFR, HAS, DLT, KAG, MRT, RCG, MZB, ANG, RAJ, TUR, GNA all present).
3. **No `has_building`:** none.
4. **No `free_building_slots` on province buildings:** none (bunkers are placed by province, no slot checks).
5. **No `$PARAM$` / parameter blocks:** none; all scripted effects take temp variables.
6. **`relative_position_id`:** not used in the tree.
7. **`limit` in `for_each_scope_loop`:** none.
8. **Scopes:** `add_to_sphere` runs in NGA scope inside the SOV answer (`FROM = { ... }`); `give_guarantee`/`add_to_faction` run in the answering country with `FROM`; development progress and buildings run in state scope; partner capitals via `capital_scope` in the partner's scope; `COMECON_member_join` in NGA scope.
9. **Tree switch:** `CWIC_focus_tree_transitions.txt:145` loads `NGA_1960s` for `tag = NGA` in the 1960 window; it reads no NGA flag or focus. Nothing changed there.
10. **Pulse logic:** none added.

Lint: `python _tools/focus_rework/focus_lint.py` on the four touched files: **0 FAIL, 0 WARN** (baseline 88 FAIL, 219 WARN).
`python _tools/check_generated_content.py`: **crashes** with `ModuleNotFoundError: No module named 'check_unset'` from `_tools/companies/build_companies.py:31` (tool import path; outside my files).

## Player walk (Pass 3)

- Each exclusive path walked to its end: railway pair, Western crisis (both forks), Congo pair, South Africa pair, Ironsi/new junta, maintain/transition, NCNC/Dynamic, Gowon/Moscow, African Marxists/Moscow, reconstruction/retribution. Each end is reachable once its event flag is set; the two post-war ends were previously unreachable.
- **Main ally/enemy gone:** Biafra gone → Biafran-war subtree stays locked (no war to fight; noted as proposed bypass). SOV gone → Moscow request skipped, Comecon/Warsaw end-branch locked (end of branch). GHA gone → federation focus bypassed, rest of Dynamic Party branch continues. CMR, KAG, CZE, FRA gone → bypassed. Foreign state builds check ownership.

## Hooks

See `../ledger/60s_NGA.md` (13 hooks; wanted readers in `BFR_60s.txt`, Soviet and Turkish 60s trees, a future 1970s NGA tree).

## Cuts and merges

None. No focus removed or merged.

## Focuses needing art

None new. Reused existing sprites only. (Generic icons still used by several focuses: `NGA_1960_rise_of_the_nigerian_federation` and `NGA_nnamdi_akizikwe` share `GFX_Generic_Government`; `NGA_seize_biafran_assets`/`NGA_retribution` share `GFX_RootoutFunding`; `NGA_allow_igbo_militias`/`NGA_continue_army_expansion` share `GFX_black_military`.)

## Not verifiable without the game / historical doubts

- Whether the leading empty `immediate = { }` present in every nga60 event (mod-wide pattern) overrides the real `immediate`; left as is.
- `promote_leader` lowercase assumed to be the engine key (lint accepts it; the capitalised form did not lint).
- AI answer rates of the new events (60/40, 70/30, 80/20) untested.
- The development-progress amounts (10–15 per focus) against the monthly funded rate.
- Historical: Nigeria bought Dornier Do 27 liaison aircraft, not Do 17 bombers; South Africa left the Commonwealth in 1961, before the lobbying focus can fire; the naira came in 1973; Nigeria joined OPEC in 1971. Left as alt-history except Operation Tiger Claw (date fixed to October 1967).

## Suggestions (not built)

- OPEC membership as a swap from the Shell-BP/NNOC line, so the oil spirit count stays at one.
- A bypass for the Biafran-war subtree once the BFR tree and missions are reviewed together.
- Seller-side events for the remaining free equipment (Italian artillery, Dutch ships, French and British arms).
- Biafra tree reading `NGA_relief_corridor_*` and `nigera_is_blockading_biafra` (international recognition, airlift).
- A UN resolution for Send in UN Peacekeepers once a Congo action id exists.
- The Monroe Doctrine event should not set `west_african_federation` when the federation failed (needs the WAF decisions owner).
