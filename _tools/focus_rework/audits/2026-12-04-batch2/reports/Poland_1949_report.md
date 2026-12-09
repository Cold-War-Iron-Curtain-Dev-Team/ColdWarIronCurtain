# Poland_1949: Pass 3 report

Tier 2. Status: **done**. Full findings are in `Poland_1949_audit.csv` (53 rows). Player-facing changes are in `Poland_1949_commit.txt`.

## Pass 1 summary
- **Tree:** `Poland_1949` (POL), 1949 to the 1960 swap (`load_focus_tree = 60s_POL`, unconditional, by date). 104 focuses, all cost 10 (5,200 days against a ~4,015-day lifespan).
- **Branches:** politics (Sovietisation, purges, church, constitution), economy (3- and 6-year plans, heavy industry), military (navy, army, air), and 1953-56 (de-Stalinisation, Poznań, Polish October). It ends in an exclusive pair of 14-focus paths: Gomułka or Zawadzki.
- **Holes:** all seven event markers had empty rewards. Death of Bierut had no caller. The 1956 chain locked if SOV was gone. Diplomacy was opinion-only. Spirits were borrowed from France, Cuba's file and the PRC.
- **Scores before (0-3):** tradeoffs 1 (only two minor forks); CWIC mechanics 0 (none from section 5); modifier range 1 (borrowed generics); clarity 1 (hidden famine, bare flags); diplomacy 0 (opinion swaps); integration 1 (the Poznań and October events existed, Bierut had none); AI 0 (no ai_will_do, and the AI focus list is unreferenced); loc and icons 2 (one desc missing, poor quality, all icons defined); layout 2 (coherent); off-history 0 (SOV gone locked about 35 focuses).
- **Plan:** fix in place, no focuses added or removed, no restructure (well under the quarter limit).

## Counts

| | Before | After |
|---|---|---|
| Focuses | 104 | 104 |
| Days (all / one path) | 5,200 / ~4,400 | 2,955 / ~2,530 |
| Empty rewards | 7 | 0 |
| Missing loc | 1 | 0 |
| Flat-money calls | 1 | 0 |
| Influence calls | 0 | 0 |
| Focuses using a section-5 CWIC mechanic | 0 | 18 |
| Distinct modifiers in the family's own spirits | 0 (no POL idea file) | 6 (new `POL_ideas.txt`) |
| Permanent spirits at start | 3 | 3 |
| Permanent spirits at end, Gomułka path | 5 | 3 |
| Permanent spirits at end, Zawadzki path | 7 | 4 |
| Diplomacy focuses with a real outcome | 0 (6 opinion-only) | 9 (2 two-ended events) |
| Forks with AI weighting | 0/6 | 6/6 |
| Lint | 15 FAIL, 8 WARN | 0 FAIL, 0 WARN |

## Mandatory checks
1. **Removed paths:**
   - The hidden `add_ideas = famine` is gone. Readers are Ration Stamps, Import Food and the 60s tree, which all still remove it with a guard.
   - `fra_rationing`, `FRA_state_security_court` and `soviet_technical_advisors_PRC` are no longer added to POL. No POL reader exists; other countries' uses are untouched.
   - Death of Stalin's `bypass` is gone; nothing read it.
   - The `policy_media_temp_*` calls now go through `swap_media_ideas`.
   - No flags, events, focus ids or `load_focus_tree` calls were removed. `POL_Radical`, `COMECON_Poland_1956_Crisis`, `secretary_ochab`, `gomulka_in_power` and `Zawadzki_in_power` are unchanged.
2. **Tags:** POL, SOV, USA, ENG and FRA all exist.
3. **`has_building`:** none.
4. **`free_building_slots`:** none.
5. **`$PARAM$` effects:** none. Temp variables are set before every call.
6. **`relative_position_id`:** none added.
7. **`for_each_scope_loop`:** none.
8. **Scopes:**
   - Development progress runs in state scope.
   - COMECON variables are changed in POL scope (FROM in the SOV event).
   - `create_production_license` runs in SOV scope with `target = ROOT`.
   - `cwic_take_loan` runs in POL scope with the lender saved as `cwic_loan_lender`.
9. **Transitions:** the POL block in `CWIC_focus_tree_transitions.txt` is date-only. Nothing I changed affects it. `POL_Radical` still carries into `60s_POL`.
10. **Pulse logic:** none added.

`check_generated_content.py` crashes with `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py:31`. The cause is outside this family.

## Walks
- **Historical (SOV alive):**
  - Stalin dies, then Wyszyński and the Second Congress.
  - Bierut's death event completes Death of Bierut and Ochab.
  - cwu.4 completes Poznań, then Polish_October.10 (SOV) and .1 (POL) complete October and Thaw or Zawadzki.
  - Each path ends at The Little Stabilization or Increase Trade.
- **SOV gone:**
  - AK-47, T-55 and MiG-15 are bypassed.
  - Repatriation, opinions and COMECON effects are skipped (guards).
  - Polish October, Thaw and Zawadzki open by hand. The focus creates the leader.
  - The Request Aid event does not fire.
  - No softlock.
- **USA, ENG or FRA gone:** Expand Western Ties gives only what exists.

## Wired mechanics
- **Welfare:** step (Ochab).
- **Lower-tax bracket:** step (Poznań).
- **Media and workers laws:** `swap_media_ideas` (Reduce Press Censorship, Gomułka Thaw); `swap_workers_ideas` (Gomułka Thaw).
- **Inflation:** Currency Reform.
- **Consumer industry:** Increase Civilian Production.
- **Development progress:** Nowa Huta, Dockyards in Gdańsk.
- **Water infrastructure:** Vistula Dam.
- **COMECON satisfaction and dependency, plus `COMECON_member_join`:** 9 focuses or events.
- **Country loans:** SOV and USA, two-ended.

## New files
- `common/ideas/POL_ideas.txt`: `POL_idea_peoples_courts`, `POL_idea_meat_shortages`, `POL_idea_rationing`, `POL_idea_private_peasant_farming`. All pictures are existing sprites.
- **New events:** `POL_1950s.1` to `.4`, in the owned `events/Poland_1950s_Events.txt` (new namespace `POL_1950s`).

## Cuts and merges
None. No focus was removed. Dockyards in Gdańsk was de-duplicated from Invest in Gdańsk Shipyards by changing its reward.

## Focuses needing art
None (all icons are defined). Weak fits: The Gomułka Thaw uses `GFX_Combat_alchoholism`; Invest in Gdańsk Shipyards uses `GFX_Generic_Arab_Industry`.

## Unverifiable without the game
- Whether `complete_national_focus` on Polish October inside `Polish_October.1` shows both rewards cleanly.
- Loan amounts (0.5 and 0.3 billion) against Poland's simulated GDP.
- That `create_production_license` accepts `infantry_equipment_1` and `jet_multirole_equipment_2` in this mod.
- That `water_infrastructure` fits in the capital with 3 added shared slots.

## Historical doubts
- The T-55 import predates Polish service (T-54 licence 1956).
- "Stalin's Mill" is uncertain as a name.
- The Zawadzki path is alt-history by design.

## Suggestions (not built)
- **Rapacki Plan (1957):** a focus that queues a UN resolution once a disarmament action exists in the UN API.
- **Moscow's ruling:** a two-ended event where Moscow rules on the 1952 constitution draft (Seek Soviet Approval), with the 60s tree reading the result.
- **60s tree:** `60s_POL` should read `POL_us_credit_granted` and `POL_soviet_credit_granted`, and the 1960 swap could use `keep_completed`.
- **History file:** replace `FRA_Reconstruction_Budget_Reorganized` with a Polish idea.
- **DDR idea file:** move `POL_idea_first_*_year_plan` out of it.
- **AI:** delete or wire the unreferenced `common/ai_focuses/POL.txt` list.
- `cwic_wip_content_enabled` is not used in this family.
