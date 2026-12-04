# IRAN_1960s report (Tier 2)

Tree `IRAN_1960s` (`IRAN_1960s.txt`), loaded for PER on 1 Jan 1960 by the PER block of `CWIC_focus_tree_transitions.txt`; no later tree (the 1975 revolution runs on events). 145 focuses, no focus added, removed or renamed, no structural change. Full findings: `IRAN_1960s_audit.csv` (55 rows).

## Pass 1 summary

- Branches: economy (x0-24: industrialisation, urbanisation, foreign investment, Road to Modernization); White Revolution spine (x37-43: White Revolution, 15 June 1963, 3-way fork, Exile Khomeini); three election rounds completed by `Iranian_Elections.1/2/3` (fired from `IC_scripted_effects.txt` in Sep-Oct 1963/67/71): National Front (x23-34), People's Party (x36-46), New Iran Party (x46-58), and in 1971 Pan-Iranist (x24-42) or NIP-PP coalition (x45-55); military (x47-65: air, ground, navy).
- Scores before (0-3): tradeoffs 0, CWIC mechanics 0, modifier range 1, clarity 0 (no descriptions, misleading inflation tooltip), diplomacy 0 (opinion and free equipment only), integration 1 (election events wired), AI 0, localisation/icons 1, layout 2, off-history 0 (Afghan conquest softlock, no existence checks).

## Changes by branch

- **Economy**: free factories, slots and the research slot replaced by development progress in named states, consumer industry (Paykan cars, light goods, electronics, management), tax, education, health, services and welfare steps, economic-axis steps, credit progress and inflation changes. Spirits timed (1,095-1,460 days).
- **White Revolution spine**: date floors (1962, June 1963, Oct 1964); White Revolution turns the 1950s permanent land reform into a 2,250-day spirit and adds an education step and literacy; 15 Khordad adds a 365-day unrest spirit that Exile Khomeini removes; fork weighted to Martial Law on historical.
- **Elections**: markers have rewards (party flag, small popularity), event descriptions written, AI weights historical.
- **National Front**: nationalisation and planning through economic-axis steps; Soviet normalisation, arms and alignment are two-ended SOV events; Kurdish state guarded; End Soviet Support leaves the Soviet sphere.
- **People's Party**: social laws through the swap system; Discourage Monopolies retires Royal Socialism; welfare cut is a step.
- **New Iran Party / coalition**: women's and workers' laws (guarded so they never lower a level), Dez Dam water infrastructure, oil boom spirit with inflation, Persepolis spirit, corruption costs.
- **Pan-Iranist**: wargoal focuses existence-checked with bypasses, AI never takes them on historical, conquest focuses unlock on holding an enemy core, Pakistan cores removed.
- **Military**: spending steps replace experience and factories; US/Soviet purchases are events; two new spirits (foreign arms contracts, Military Industries Organization); 2 arms factories and 2 dockyards remain.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 145 | 145 |
| Total days (cost x5) | 7,250 | 6,310 |
| Empty rewards | 11 | 0 |
| Missing loc (desc) | 145 | 0 |
| Flat money / influence calls | 4 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 7 | 81 |
| Distinct modifiers in family spirits (`iran.txt`) | 1 | 14 |
| Permanent `add_ideas` in tree | 23 | 0 |
| Permanent spirits at start (Pahlavi, from 1950s_IRAN) | 5 (Close NATO Ally, Land Reform, Royal Socialism, Imperial Army, SAVAK) | 5 |
| End, New Iran path (historical) | ~13 | 4 (Close NATO Ally, Royal Socialism, Imperial Army, SAVAK) |
| End, People's Party path | ~14 | 3 (Royal Socialism retired) |
| End, National Front path | ~11 | 3 if Moscow accepts alignment (Close NATO Ally removed), else 4 |
| Diplomacy focuses with a two-ended event | 0 | 5 |
| Forks with AI weighting | 0/3 (+0/3 election events) | 3/3 (+3/3) |
| Free factories (civ/arms/dockyard) | ~30 | 4 |
| Lint FAIL (owned files) | 181 | 0 |

## Mandatory checks

1. Removed paths: no focus id, flag, event or loaded tree removed. Ideas no longer added (national_bank, activate_capitalism, gen_openist_2, gen_globalist_2, activate_communism, communism_intensifies, capitalism_intensifies, edict_*, peoples_communes, womens_rights, safety_net, GRE_nationalizations, low_cost_housing, local_health_care, Modernized_Postal_Service, tax_increase, idea_KEN_Kenyan_Middle_Class, workers_culture, agriculture, capitalism, economic_growth): only readers are CZE, HUN and 60sgeneric trees for their own countries. `Khomenei_Exiled` and `aviation_effort_AB` still set. PASS.
2. Tags: USA, SOV, IRQ, AFG, PAK, PRC, KUR, FRA in `common/country_tags`. PASS.
3. No `has_building`. PASS.
4. `free_building_slots` only on arms_factory and air_base. PASS.
5. No `$PARAM$`; all scripted effects take temp variables. PASS.
6. One `relative_position_id` (Begin the Naval Armament Campaign -> Inspect the Imperial Navy, defined earlier). PASS.
7. No `for_each_scope_loop`. PASS.
8. Scopes: `add_to_sphere` runs in FROM (PER) inside the SOV event; development progress in state scopes; `remove_from_sphere` in PER. PASS.
9. Transitions: PER block loads `IRAN_1960s` on date alone; nothing it reads changed. PASS.
10. No pulse logic added. PASS.

Lint on all six owned files: 0 FAIL, 0 WARN (baseline 181 FAIL, 137 WARN). The lint cache predates the new spirits, so `iran.txt` must be linted together with the tree.
`check_generated_content.py`: crashes with `ModuleNotFoundError: No module named 'check_unset'` in `_tools/companies/build_companies.py`, outside these files.
`cwic_wip_content_enabled`: not used in these files.

## Hooks

See `ledger/IRAN_1960s.md`: 14 created, 3 wanted. No shared-file edits.

## Cuts and merges

None cut. Replaced generosity, not intent: about 30 free factories, a research slot (University Funding; Scientific Investments keeps one), 150-plane gifts (now 50 or 30 by agreement), nationwide infrastructure and slots, instant cores on all of Pakistan.

## New files

None. New content in owned files: events `Iran60.20-.23`, `Iran60.30-.34`; five spirits in `iran.txt`.

## Focuses needing art

- Karim Sanjabi portrait (`Sanjabi.dds` missing; leader shows a blank picture).
- Icons borrowed from other countries: The Celebration of the Persian Empire (`GFX_Condemn_the_ottoman_empire`), The Royal Prerogative (`GFX_royal_yemeni_airforce`), Embrace Civic Nationalism (`GFX_Intensify_Slavic_Nationalism`), Purchase American Naval Aircraft (`GFX_F_15_Eagle`, anachronistic).
- New spirits reuse existing pictures (GreatMonarch, Religious_Propaganda, Royal_Ordinance_Factory, National_Firearms_Act, PER_anglo_iranian_oil_company).

## Not verifiable without the game / historical doubts

- `current_*_policy` guards assume the variables are initialised at game start (they are set by the swap effects).
- Whether `send_equipment` of the `fighter_equipment` archetype picks modern variants.
- Release Mossadegh is still offered if 1950s_IRAN executed him (no flag set by `iran_political.500`).
- 1963 election: the New Iran Party was founded in December 1963 from Mansur's Progressive Centre; the option name is kept. The National Front and Pan-Iranist paths are counterfactual by design.
- Liberate the Crown Jewel was renamed Liberate Mesopotamia (it declares war on Iraq).

## Suggestions (not built)

- Shatt al-Arab crisis (1969) as a two-ended IRQ event chain and the Algiers line.
- Bahrain renunciation through a UN resolution (1970) and the Tunbs/Abu Musa seizure with an ENG event (1971).
- CENTO and the 1964 Status of Forces law as a USA event; Khomeini's exile already follows it in text.
- Oil revenue as a tax/income lever tied to the 1973 price shock instead of the Oil Boom spirit.
- 1960s trees (or at least a gate) for Tudeh and clerical Iran.
