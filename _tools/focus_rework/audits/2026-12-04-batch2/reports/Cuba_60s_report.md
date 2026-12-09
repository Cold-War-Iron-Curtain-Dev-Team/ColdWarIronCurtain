# Cuba_60s report (Tier 1)

Status: **done**. Audit table: `Cuba_60s_audit.csv` (162 rows). Ledger: `ledger/Cuba_60s.md`.

## What the tree is
Loaded by the Cuba_50s endings (Aguero, Sterling), the Cuban_Revolution event, the Bay of Pigs event and the scheduled swap; no successor tree. Four route markers (counter-revolution, Bay of Pigs exile government, revolution, Posadist) plus a Missile Crisis side branch. Shared generic 60s roots (industrial, naval, alignment) are included from `60s_Generic.txt` (not edited).

## Changes by branch
- **Route markers**: all four now set a route flag with a tooltip; Posadist takeover installs Juan Posadas; Missile Crisis gives a 365-day alert spirit and stays reachable after the SOV flag clears (with ledger flag), bypassed after 1964 / Khrushchev / no SOV.
- **Counter-revolution**: PP stacks replaced by policing, corruption, media-law, education/literacy, economic-axis steps and development in Havana, Camaguey, Matanzas, Las Villas, Pinar del Rio. Deal with the USA and Meeting in Washington are now USA request events (sphere; Alliance for Progress aid). Joint Commission gives credit-rating progress. Spain annex wargoal removed.
- **Revolution**: Literacy Campaign (education + literacy), CDRs (policing), media and women's policy, corruption; Agrarian/Urban Reform laws; Fidel's Soviet alignment, Che's China ties, sugar-for-oil and Comecon are SOV/PRC request events; Comecon uses `COMECON_member_join`. Non-Aligned Movement no longer asks to join Yugoslavia's faction.
- **Democratic sub-paths**: social laws (workers, minorities), welfare/healthcare/tax steps, public/market steps, development, irrigation via `terraforming_or_something_idk`.
- **World revolution / Africa / Americas**: existence, peace and bypass on every foreign focus; civil-war sizes cut; Six-Day War dated to 1967.
- **Posadist**: kept intact, broken pieces fixed (USA annex -> Guantanamo state wargoal, research slots and Soviet-corruption removals replaced).
- **Missile branch**: Soviet guarantee is a request event; air base/AA in named states; claims instead of cores on DOM/HAI.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 142 | 142 |
| Days (cost x 5) | 7100 | 6675 |
| Empty rewards | 5 | 0 |
| Missing loc | 49 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Focuses using a CWIC mechanic | 2 | 66 |
| Distinct modifiers in new family spirits | 0 | 10 |
| Permanent spirits added by the tree | 38 ideas (53 adds) | 1 (`communism_banned`, a party-ban law) |
| Permanent spirits at start / tree end (main paths) | inherited from Cuba_50s, unverified (3-4 expected) / +5 to +10 | inherited / unchanged (revolution paths remove `organized_crime_problem`) |
| Two-ended diplomacy focuses | 3 (Guantanamo, generic.2, generic.8) | 10 (7 new events + Guantanamo + Sino-Cuban pact; NAM made one-ended) |
| Forks with AI weighting | 0/26 | 26/26 |
| Lint FAIL (family baseline) | 60 | 0 |

## The 10 checks
1. Removed paths: `remove_ideas SOV_government_corruption` x3 (Cuba never receives it; only PAR/NGR/COG/PHI add it) -> corruption effect. `generic.8` to YUG removed (NAM is not a faction). Direct `add_to_sphere SOV` in Prime Minister Castro moved to cuba.4102/4103. `comecon_member` now via `COMECON_member_join`. `naval_effort_built` (only read inside the same removed block; CAN uses its own) dropped. `aviation_effort_2_AB` still set. No focus id, tree id, load_focus_tree or route flag removed.
2. Tags: all exist (DOM HAI SPR MEX VEN BRA CHL COL ARG BOL PRU ANG EGY JOR SYR ALG COG SAF DDR WGR FRA YUG PRC SOV USA).
3. No `has_building`. 4. No `free_building_slots` (dockyard ones removed). 5. No `$PARAM$`, temp vars then `= yes`. 6. No `relative_position_id`. 7. No `for_each_scope_loop`. 8. Scopes: sphere and Comecon effects run in FROM (Cuba); development in state scope; WGR development inside WGR capital; claims in DOM/HAI states. Also fixed a broken `has_government = ROOT` (trigger takes no target). 9. Transitions: Cuba_60s block reads `CUB_1958_*` flags and Cuba_50s focus ids only; nothing changed there; `CUB_consolidation_of_power` gate unchanged. 10. No pulses added.

Lint: 0 FAIL, 0 WARN on all four owned files. `check_generated_content.py` fails with `ModuleNotFoundError: check_unset` inside `_tools/companies/build_companies.py` (tool environment, outside owned files).

## Shared-file edits
One (ledger): set `CUB_accepted_soviet_missiles` in cubamc.27 option a.

## Cuts and merges
No focuses cut. Removed rewards: Spain annex wargoal, annex-USA wargoal (now Guantanamo only), cores on DOM/HAI (now claims), three research slots, intelligence idea `increased_encryption`, all instant factories and building slots, 50k manpower/200 PP gift to Congo, `generic.8` faction request.

## Art
Swapped to existing Cuban sprites: Victorious Blaze (GFX_Castro_2), Missile Crisis (GFX_Cuban_Missle_Crisis), Prime Minister Castro (GFX_CUB_fidel_castro), Comecon Support (GFX_Cuba_COMECON), Crackdown on Infamous Corruption (GFX_Cuban_Mafia). Still on foreign/generic art: The Final Revolution (GFX_BreaktheGermans), Bay of Pigs Victory, Workers of East Germany, Agrarian Land Reform (PRC icon), most Posadist focuses.

## Not verifiable without the game / doubts
- Whether `add_to_sphere` with `ROOT.id` temp vars resolves correctly inside FROM scope (pattern copied from section 5).
- Bay of Pigs victory (15%) completes the counter-revolution marker while the revolution branch stays open.
- Posadist and "Intergalactic" content kept as authored (meme route).
- Six-Day War advisors and Angola civil war are anachronistic for Cuba's real role (Angola 1975); kept with gates.

## Suggestions (not built)
- Close revolution-branch focuses on `CUB_60s_route_exile_government`.
- Drop the generic alignment roots from Cuba_60s (duplicate the Cuban alignment events).
- Camarioca/Freedom Flights exodus event chain with the USA; Escambray rebellion as a struggle meter; a Cuba 1970s tree reading the route flags.
- Delete or wire the unused ideas in cuba.txt.
