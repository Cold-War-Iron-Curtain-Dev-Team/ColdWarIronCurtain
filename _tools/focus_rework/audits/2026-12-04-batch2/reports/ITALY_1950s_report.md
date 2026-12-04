# ITALY_1950s report (tier 2)

Status: **done** (one loc-dup FAIL clears when the ledger is applied). Full finding list: `ITALY_1950s_audit.csv` (146 rows).

## Pass 1 summary
- Tree `ITALY_1950s` (tag ITA, start 1950), 153 focuses, every one cost 10 (7650 days) against a ~3650-day life. Swapped to `ITA_1960s` on 1960.1 by `CWIC_focus_tree_transitions.txt` (unconditional for ITA, no keep_completed; 60s tree reads no 50s flags).
- Branches: military (navy/army/air, x0-18 y0-4), De Gasperi politics (x20-30 y0-6), economy (x33-39 y0-4); 1953 election event `ita.200` opens Popular Front (communist, x7-21 y9-19) or Centrist (Pella, x27-33 y9-14) -> exclusive Pella Center-Right (x32-42 y15-21) vs Scelba (x18-28 y15-21) -> Segni chain (y22-26) -> 1958 election `ita.250` opens Fanfani / Right Wing / Socialist branches.
- Holes: Segni chain softlocked (always = no, nothing completed it); Trieste never settled on a 1950 start; no two-ended diplomacy; ECSC/EEC only via a WGR idea.
- Scores before (0-3): tradeoffs 0 (no costs anywhere); CWIC mechanics 0 (4 focuses); modifier range 1 (borrowed generic spirits); clarity 0 (no descriptions); diplomacy 0 (opinion spam only); integration 1 (election events wired, nothing else); AI 0 (fork unweighted); loc/icons 1 (titles ok, 0 descriptions, broken pictures); layout 2 (coherent, kept); off-history 1 (USA/TRS/YUG softlocks).
- Defects: 153 duplicate empty reward blocks, 3 empty rewards, 12 removed `policy_media_temp_*` refs, stub `cpi_expenditure`, ~40 permanent spirit adds incl. 14 other-country ideas, ~25 instant factories, broken Scelba portrait, 2 undefined event pictures, `SPA` tag, undefined idea sprite.

## Changes by branch
- **Military:** roots raise navy/army/air spending levels; Beretta, Fiat, Mediterranean become development/consumer-industry/tech rewards; OR prerequisites remove USA softlocks; date floors on naval-treaty repeal (1951.12.20) and G.91 (1955).
- **De Gasperi:** Cassa del Mezzogiorno raises the development policy to 2 and develops four southern states; Po flood builds water infrastructure in Veneto; Stralcio law irrigates Calabria/Apulia; Vanoni law raises the top tax rate and cuts corruption; housing raises welfare; Treaty of Paris casts Italy's ECSC vote (or joins if already formed).
- **Economy:** timed reconstruction and American aid; market step; consumer industry; urbanisation development; final focus upgrades the Economic Miracle spirit.
- **Centrist/Pella:** credit rating, inflation, corruption levers; American sphere request (ita_diplo.1); London Memorandum offer to Yugoslavia (ita_diplo.7) with a force option that unlocks the existing `sieze_trieste` decision; fork AI-weighted to Pella's resignation.
- **Scelba:** media law swap, timed anti-communist spirits, Washington aid request (ita_diplo.4), Messina Conference EEC vote, policing/welfare steps.
- **Segni chain:** unlocked with date floors; Segni and Zoli become leaders; Rome Protocols cast the EEC vote or accede; state holdings ministry steps toward public; ENI oil; tourism spirit.
- **Popular Front:** social-law swaps (women 5, workers 7, religion 6, media 2), planned/public steps, Italian five-year plan, Red Belt development, Soviet credit + sphere request (ita_diplo.10), mafia crackdown removes the organised-crime spirit, Hungary date floor, PSI break leaves the Soviet sphere, Western Rapprochement tables a NATO motion.
- **1958 branches:** EEC common-market consumer goods, healthcare/welfare/service steps, women's law 4, tourism upgrade; right wing: tax cuts, development, EEC vote reversal, NATO motion; socialist: leave Soviet sphere, neutrality leaves NATO and spheres, development and education.

## Counts
| | before | after |
|---|---|---|
| focuses | 153 | 153 |
| days (cost x5) | 7650 | 4055 |
| empty rewards | 3 | 0 |
| missing loc | 153 | 0 |
| flat money / influence | 0 / 0 | 0 / 0 |
| focuses using a CWIC mechanic | 4 | 82 |
| distinct modifiers in family spirits (italy_cw.txt) | 22 | 29 |
| permanent spirits at start | 3 (Naval_Restrictions, organized_crime_problem, European_Development) | 3 |
| permanent at end, centrist/Fanfani path | ~15+ | 4 (organized crime, European Development, Economic Miracle II, tourism/Mass Tourism) |
| permanent at end, right-wing path | ~15+ | 3 |
| permanent at end, Popular Front path | ~14 | 3 (European Development, Economic Miracle, Unite the Left) |
| diplomacy focuses (any foreign effect) | 22 | 30 |
| two-ended diplomacy focuses | 0 | 11 |
| forks with AI weighting | 0/2 | 2/2 |
| lint FAIL (family files) | 181 baseline (173 at start of session) | 1 (loc dup, ledger) |

ECSC membership (`cwic_ECSC_member`) is counted as an organisation idea, not a spirit.

## Mandatory checks
1. Removed paths: only idea adds were removed (land_reform, urban_planning, Member_of_EEC, etc.); grep shows no reader depends on ITA holding them (`FRA_1970s.txt` accepts `EEC_Formed`, which we now set). No flags, events, focus ids or tree loads removed. `remove_ideas = Member_of_EEC` dropped with its add.
2. Tags: USA YUG TRS SOV FRA WGR BEL HOL LUX VTC SPR PRC all defined; `SPA` fixed to `SPR`.
3. No `has_building`.
4. No `free_building_slots` anywhere in the tree now.
5. No `$PARAM$`; all scripted effects use temp variables.
6. No `relative_position_id` used.
7. No `for_each_scope_loop`.
8. Scopes: `add_to_sphere` runs in ITA scope; development in state scope; `transfer_state` in the receiver; loan lender target saved in SOV scope, `cwic_take_loan` in ITA scope.
9. Transition block for ITA unconditional, unaffected.
10. No pulse logic added.

## Hooks
See ledger. New: ita_diplo.1-12; `ITA_YUG_war` now reachable from play.

## Cuts and merges
None. Titles changed: Gorizia Gap, Fiat G.91, Messina Conference (was "Join the EEC"), Create the Corte Costituzionale, Aid the Fishermen, Victory of the Centrist Coalition.

## Art
No new icons needed; all existing icons kept. Ideas reuse `ITA_republic2`, `Industrial_Reconstruction`, `generic_production_bonus`; new events use generic report pictures.

## Not verifiable without the game / doubts
- `swap_*_ideas` levels assume the mod's ordering (media 3 = partial freedom, religion 6 = tolerance).
- `cwic_add_development_progress` has no built-in tooltip; custom tooltips added.
- `tourism` and `ITA_italian_economic_miracle` are also used by `50s_GRE.txt`, `Lebanon_1950s.txt`, `Spain_1950s.txt`; tourism's modifiers changed (office income/trade opinion), economic miracle left unchanged.
- ECSC/EEC votes depend on France starting the ballot; if no vote is ongoing and nothing is formed, the focuses give opinion only.
- Communist Italy still receives DC-only options in `ita.250` (proposed fix in CSV).
- `check_generated_content.py` crashes with `ModuleNotFoundError: check_unset` from `_tools/companies/build_companies.py` — outside this family.

## Suggestions (not built)
- PCI option in the 1958 election event; fallback completion of the 1953 election if elections are suspended.
- PRC recognition event pair; YUG tree reading `ita_annexed_trieste`.
- Jupiter missile basing (1959) as a USA two-ended event on the right/centre paths.
- Remove or wire the uncalled `itacw.1-6` events.
