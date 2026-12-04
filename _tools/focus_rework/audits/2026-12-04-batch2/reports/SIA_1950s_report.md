# SIA_1950s (Thailand 1950s) — Pass 3 report

Tier 2. Status: **done**. Every finding is a row in `../SIA_1950s_audit.csv` (47 rows: 40 done, 6 proposed, 1 blocked).

## What the tree is

`SIA_1950s` (`common/national_focus/SIA_50s.txt`) is the start tree for SIA (country factor on `original_tag = SIA`). No transition in `CWIC_focus_tree_transitions.txt` loads or replaces it, and nothing loads a 1960s Thai tree. It has 251 focuses and 6,766 days of focus time (FOCUS_POINT_DAYS = 5), so the tree is far longer than the decade. The branches are:
- the Phibun opening;
- the Manhattan Rebellion, which an event sets off in 1951;
- the Radio Coup three-way split (Phibun, Phao or Sarit), chosen by event;
- "The Continent Erupts" foreign policy: China, Indochina, YANSA/Burma, Malaya, SEATO, Korea and the Griffin Mission;
- the armed forces;
- the economy, with the Isan famine fork;
- the 1957 elections and coup;
- four post-1957 regime branches.

The story's holes, now closed:
- Four sub-branches could never open: China, Vietnam, YANSA and Phibun's Neutrality/CIA.
- The February 1957 election marker was never completed, so every post-1957 branch stayed hidden.
- The December election could not reach the historical Sarit or Phao outcomes.

## Changes by branch

- **Phibun opening:**
  - Army budget focus is now an army spending step.
  - CIA economic aid gives credit rating and Bangkok development progress. It is bypassed if the USA is gone.
  - Historical AI pick: the Sakdina clique.
- **Manhattan Rebellion:**
  - Navy reorganisation is a navy spending step and builds 1 dockyard instead of 2.
  - Demolishing the naval budgets is a navy spending cut, and it is the historical pick.
- **Radio Coup:**
  - The three outcomes show their timed spirit and can only be completed by the event.
  - The Isan exclusive-pair softlock is fixed.
  - Neutrality now leaves the US sphere.
  - CIA advisers give a policing step and credit rating.
  - The State Department contacts give credit rating and US opinion.
  - The 1932 Constitution gives 50 political power instead of 150.
- **China:** the branch opens when the civil war ends (`CCW_Over`). White Sun or Red Star depends on who holds Beijing. Red Star gives a policing step. Anti-Chinese measures move the economy a step toward public ownership.
- **Indochina:**
  - Recognising Bao Dai feeds pro-independence diplomatic points.
  - Pote Sarasin's line de-escalates the war.
  - The collapse or survival of Bao Dai's regime is now gated on Saigon (state 286) after the war.
  - Anti-Vietnamese measures give a policing step.
- **YANSA/Burma:** Thai funding moves the Burma struggle meters (YAN index 11, KOK index 8) and raises corruption, replacing the free arms factories. The Fate of YANSA follows the 1953 UN resolution. Intensify Support sends 2,000 rifles from our own stockpile.
- **Malaya:** Ignore the Conflict now has a cost and a benefit. Advisers are timed. The markers explain themselves.
- **SEATO:** Thailand joins the way `MYR_50s` does: `SEATO_member` once `SEATO_Founded`, alongside the US `Establish_SEATO.2` offer. Reject removes membership. The advisers in Laos and Cambodia feed pro-France military points, and Indochina neutrality de-escalates. The Borneo and Singapore invitations are now accept/decline events.
- **Korea:**
  - The Korean War focus now fires its event.
  - Sending the regiment moves 4,000 manpower to KOR.
  - Reunification needs a South Korean victory.
  - Each recognition option needs the matching country to exist and has an effect.
- **Griffin/America:**
  - The London visit gives credit rating.
  - **Special Friendship with America sends a new event, SIA_DIP.6, to the USA. If Washington accepts, Thailand joins the US sphere.**
- **Military:** the Domestic Weapons Programs focus is unlocked and has a reward. Vietnam-Era Reforms is an army step plus an army upgrade. Historical AI picks: US surplus, upgraded vehicles and the M24.
- **Economy:**
  - World Bank loans 1 and 2 and the Yanhee dam are real World Bank debt.
  - Public works are domestic-bond debt.
  - Bangkok development raises the development policy to 2 and gives 25 progress in Bangkok.
  - Radio, rationing and opium are service, welfare and policing steps.
  - Trat oil adds 4 oil to Trat.
  - Nationalised exports move the economy toward public ownership and add corruption.
  - The 1959 World Bank report gives credit rating and a step toward the market.
  - Chonburi-Rayong is trimmed to 2 factories and 2 slots.
- **Elections:**
  - The February marker is completed by event `.8`.
  - Event `.8` always has a valid option.
  - Event `.11` gains "Phibun holds on" and AI weights.
  - Event `.13` options are gated by the route taken.
  - The Party Act, Republic, Monarchy, Welfare State and Human Rights focuses and the eight Assign-PM focuses all have effects now.
  - Yellow Book teachings is a step toward planned economy; it used to be an LGBT law.
  - Foreign monopolies is a corporate tax step.
  - Golden Triangle adds corruption.
- **Decisions:** all 37 flat-money calls are converted. "Financial aid" lowers corruption by 0.01. Bribes raise it by 0.01 to 0.025. Development projects take domestic-bond debt of one tenth of the old charge. Freedom of Speech sets media level 3.
- **Spirits:** the economic modernisation ladder is rebuilt and no longer gives stability. The neutrality, Rama IX and Luang Phibunsongkram spirits get modifiers that fit their policy. `siamese_advisors` loses its wrong MLA cancel trigger.
- **Text:** 251 descriptions written (250 were `""`). The Griffin key is fixed. 20 new tooltip and event keys added.

## Counts

| | Before | After |
|---|---|---|
| Focuses | 251 | 251 |
| Days (cost × 5) | 6,766 | 6,766 |
| Empty rewards | 38 | 0 |
| Missing loc keys | 2 | 0 |
| Empty `_desc` strings | 250 | 0 |
| Flat-money calls (focus / decisions) | 28 / 37 | 0 / 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic (regex count; "before" includes flat money) | 32 | 51 |
| Diplomacy focuses (event, SEATO, sphere, market access, opinion, equipment) | 41 | 54 |
| Distinct modifiers in `siam.txt` | 76 | 82 |
| Forks with `ai_will_do` / with historical weighting | 73 / 0 | 73 / 49 focuses in 24 groups |
| Lint FAIL (current lint; old lint baseline was 123) | 75 | 0 |
| Permanent spirits at start | 2 (legacy, feudal politics), plus the corruption and inflation system ideas | same |
| Permanent spirits at end | Phibun: 3–4. Sarit: 3–4 (Rama IX, modernisation). Phao: up to 5 (Luang, repression). Democratic: 2–4 (feudal politics removed, Rama IX optional) | |

## Mandatory checks

1. **Removed paths:**
   - The offsite factories, `policy_saga_temp_*`, `policy_media_temp_1` and `add_loans_effect` have no readers.
   - The `siamese_advisors` grants are kept but now timed; no other file reads the idea.
   - The Korean War focus bypass became `available`.
   - No flags, events, focus ids or tree loads were removed.
   - Election `.13` option f was disabled; its target focus (Seri Manangkhasila victory) is still completed by `.8` option a.
2. **Tags:** all 20 tags used are in `common/country_tags` (SIA, USA, PRC, CHI, VIE, VIN, YAN, KOK, BRM, MAL, SWK, NBO, SGP, KOR, KPA, ENG, LOS, CAM, MLA, SRM).
3. **`has_building`:** none.
4. **`free_building_slots` on province buildings:** none (the dockyard check is state-level).
5. **`$PARAM$` effects and parameter blocks:** none; temp variables only.
6. **`relative_position_id`:** unchanged.
7. **`for_each_scope_loop`:** none added.
8. **Scopes:**
   - `cwic_add_development_progress` and `add_resource` run in state scope.
   - `add_to_sphere` runs in the member's scope (FROM = SIA in SIA_DIP.6).
   - `BUR_apply_group_delta` runs in the group's scope.
9. **Transitions:** `CWIC_focus_tree_transitions.txt` does not mention SIA.
10. **Pulses:** no pulse logic added.

## Hooks

- **SIA_DIP.6** (new, events/SIA.txt). Setter: SIA's Cultivate a Special Friendship with America. Reader: the USA, which answers. Accept puts SIA in the US sphere through `add_to_sphere` and gives both sides small positive opinion. Decline gives SIA a small negative opinion of the USA.
- **SEATO_member** on SIA. Set by Support Expansion of SEATO or SIA_DIP.3/4/5 accept; removed by Reject the Manila Pact. Read by `UN_Voting.txt` and `USA_scripted_effects` (SEATO dissolution).
- **Hook wanted:** a `KOR` block in `common/ai_strategy/Volunteer.txt` (shared file), so the Korea regiment can use `CWIC_volunteers_to_KOR`. Not ledgered as an edit because the tree works without it.

## Cuts and merges

None. Every focus id is kept. Two rewards were trimmed: Chonburi-Rayong (4 factories to 2, 5 slots to 2) and Reorganize Naval High Command (2 dockyards to 1).

## Art

No new icons. Duplicated generic icons (for example a wind-turbine icon on Eradicate Pridi Supporters) would benefit from bespoke art: Eradicate Pridi Supporters, Support Asian Anti-Communist Countries, Support Expansion of SEATO.

## Unverifiable without the game

- **Event-completed markers:** that the reward tooltips read sensibly when an event completes them.
- **`PRC controls_state = 608`:** that this is the right test for the civil war's result in every Chinese Civil War outcome.
- **Debt sizes:** domestic-bond debt of 0.5–4 bn is meant to be 1–10% of GDP against SIA's 1949 target GDP of 40.
- **Event `.11` option c:** threshold Phibun support > 39 is a guess.
- **Historical doubt:** "Assign Chai Wirotsiri" is not a known historical figure; treated as a loyal police officer.

## Suggestions (not built)

- Route the military branch's free US and UK equipment through accept/decline events.
- Add a republic cosmetic tag.
- Convert the remaining instant office parks and bunkers to development progress.
- Merge repression into Luang Phibunsongkram to cap permanent spirits at 4.
- Write a 1960s Thai tree (Sarit and Thanom) that reads `SEATO_member`, the sphere and the post-1957 regime flags.

## Other

`check_generated_content.py` fails before checking anything: `ModuleNotFoundError: check_unset` in `_tools/companies/build_companies.py`. This is outside SIA files.

## Files changed

- common/national_focus/SIA_50s.txt
- localisation/english/SIA_focus_l_english.yml
- events/SIA.txt
- common/ideas/siam.txt
- common/decisions/SIA.txt
- common/dynamic_modifiers/SIA_special_dynamic_modifiers.txt

No new files.
