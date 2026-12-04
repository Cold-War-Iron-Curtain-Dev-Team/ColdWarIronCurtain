# POL_60s report (1960s Poland, Gomułka to Gierek)

Status: done. Lint 88 FAIL / 24 WARN -> 0 FAIL / 0 WARN.

## Counts
| Metric | Before | After |
|---|---|---|
| Focuses | 180 | 180 |
| Total days | 9000 | 4995 |
| Empty rewards | 5 | 0 |
| Missing loc keys | 0 | 0 |
| Empty descriptions | 180 | 0 |
| Flat money / influence calls | 0 / 0 | 0 / 0 |
| Forks with ai_will_do | 0/20 | 20/20 |
| Focuses using CWIC mechanics (laws, dev, budget, economy steps, loans, inflation, CI, COMECON) | 6 | 74 |
| Focuses adding spirits | 48 | 29 (permanent ones made timed) |
| Two-ended diplomacy events | 0 | 9 requests (POL.7, .25, .30, .32, .34, .36, .38, .40, plus answers) |

## Changes by branch
- Society/culture: all 20 removed `policy_*_temp` blocks replaced with law swaps (religion, media, LGBT, women, minorities). Secularize -> State Atheism; Embrace Catholicism -> Religious Education; Black Madonna -> media 2. Millennium needs 1966; Rolling Stones replaces the Beatles.
- Economy: building stacks replaced by development progress in named states (Warsaw, Poznań, Katowice, Lublin, Rzeszów, Białystok, Głogów, Kraków, Łódź, Wrocław, Radom), consumer industry, budget steps, economy-axis steps. New timed spirits for the Second/Third Five-Year Plans (1825d) and the Polish Great Leap (1150d). Stabilize the Złoty lowers inflation; Secure Loans takes a 1.0bn foreign bank loan; Import Grain takes a US loan if Poland_1949 got the US credit, else a bank loan. Collectivisation famine risk capped at stage 3.
- Sino-Soviet split / Maoist path: aid requests to SOV and PRC, Albanian treaties and PRC sphere entry are now asked, not imposed. Support China in the UN queues a UN admission resolution. Expel the Soviet Garrison and Embrace Maoist Thought send POL.25 to Moscow (invade or stand aside).
- March 1968 / Moczar: repressive spirits timed; Student Protests needs 1968; National Communism shows its fascism popularity shift.
- December 1970 / Gierek: Raise Food Prices cuts welfare and raises inflation; new December Crisis spirit (365d); Gierek sets a flag for the next tree.
- West Germany: End Disputes sends POL.40 to Bonn; Treaty of Warsaw / The Deal Falls Through follow the answer.
- Soviet occupation path: transfers guarded by country_exists with bypasses; Rebuild the PZPR only removes ideas it finds.
- Military: T-55 300 tanks + licence (was 6000), MiG-17 100 + licence (was 500), Lim-6 tech category fixed, Baltic bunkers, 30bis/613 naval rewards.

## Mandatory checks
1. Removed paths: no `DDR_idea_second_five_year_plan`, `prc_great_leap_forward`, `PDG_Mixed_Economy`, `educaton_investments`, `soviet_loans`, `economic_growth` added to POL. `POL_Radical` readers: Neutrality, Moczar, Sosnowiec; now cleared by Decrease Radicals.
2. Tags exist: SOV, PRC, ALB, BUL, CZE, HUN, DDR, ROM, ISR, VTC, WGR, USA, BLR (all guarded).
3. `has_building`: none.
4. `free_building_slots`: none.
5. `$PARAM$`: none.
6. `relative_position_id`: none.
7. `for_each_scope_loop`: none.
8. Scopes: dev progress in state scope; loans in POL scope with lender saved; add_to_sphere in member (FROM) scope.
9. Transitions: date-only POL load of `60s_POL`; ids unchanged; Molotov keep_completed load unaffected.
10. Pulse logic: none.

`check_generated_content.py`: crashes in `_tools/companies/build_companies.py` (`ModuleNotFoundError: check_unset`), outside this family (same as batch 2).

## Hooks
See ledger. New flags: POL_oder_neisse_recognised, POL_gierek_in_power, POL_western_credits (no outside readers yet). Reads POL_us_credit_granted, POL_Radical, POL_assassination_attempt; sets WGR_Warsaw_Accepted/Declined via POL.40.

## Cuts / merges
None.

## Art
None needed; all icons defined. Moczar portrait path renamed to ASCII `Mieczyslaw_Moczar.dds` (file exists in gfx/leaders/POL).

## Unverifiable
- In-game rendering of new tooltips and event chains (not tested in game).
- AI weights on 20 forks.

## Historical doubts
- The Jaroś assassination attempt was in Zabrze (Nov 1959), not Sosnowiec 1961; trigger window lives in shared IC_scripted_effects.
- Rokossowski died 1968; the Rokossowski coup path is fiction-tolerant.
- Project 641 retitled 613 (Poland received Whiskey-class boats).

## Suggestions
- Fiat 125p licence with ITA (1965-67).
- Rapacki Plan focus.
- Read POL_soviet_credit_granted from Poland_1949.
- Gate Moczar follow-ups behind NOT Warsaw_Pact_invasion_POL.
- Wire or delete common/ai_focuses/POL.txt; hook up or remove POL.27.
