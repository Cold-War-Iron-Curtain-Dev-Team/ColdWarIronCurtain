# 50s_PAK report (Tier 2)

Status: **done**. Pass 1 plan stayed under a quarter of the tree (0 focuses added or removed, no restructure).

## Pass 1 summary
- Tree `50s_PAK`, loaded by `country` weight for PAK at start (1949.5.23), replaced on 1960.1-3 by `60s_PAK_Ayub_Start` (non-communist only). 111 focuses, 5,345 days before vs about 3,870-day lifespan.
- Branches: economy (left), political chain Liaquat -> Nazimuddin -> Bogra -> 1955 Assembly (3 exclusive constitutional paths: Triple Alliance / United Front / Jamaat-i-Islami) -> 1958 martial law -> Ayub; armed forces (army/air/navy); foreign policy (west, India, America); communist path opened by the Rawalpindi coup event.
- Scores before (0-3): tradeoffs 1 (economic East/West choices), CWIC mechanics 0, modifier range 1 (shared spirits), clarity 0 (no descriptions, hidden secession), diplomacy 1 (opinion only), integration 1 (events wired, no foreign hooks), AI 2 (historical plan in ai_focuses/PAK.txt; no event weights on 4 of 5 econ events), loc/icons 1 (titles only, icons all defined), layout 2, off-history 1 (softlocks if USA/SOV gone).

## Changes by branch
- **Political:** 5 marker focuses get autocomplete tooltips; the three 1955 outcomes are mutually exclusive with a tooltip on the Assembly; Shaheed-e-Millat bypasses after 1952 so the chain cannot softlock; Quaid-e-Millat gives a public-services step; Ayub Khan focus explains the East Pakistan outcome; Restrict Non-Muslim Rights uses `swap_minorities_ideas` (level 2); Triple Alliance constitution removes Language Debate; Embrace Provincial Autonomy swaps 50 PP for Social Liberal popularity; Land Development Act gives development progress instead of slots everywhere.
- **Economy:** Economy of Pakistan gives development progress in Karachi and Dacca instead of free factories; econ events get AI weights and tooltips for the hidden `balanced_development` flag; ECON.3 steel now goes to the right cities (Dacca/Lahore) at 10 instead of 20.
- **Military:** budget steps on American Training (air) and MAAG (army); USA-dependent focuses bypass if the USA is gone.
- **Foreign policy:** Gwadar is bought through an accept/decline Oman event (no flat money); Most Allied Ally asks the USA for a guarantee and US sphere membership; Zafrulla Khan queues a UN observer resolution on Kashmir; CENTO/SEATO copy TUR/MYR (add missing ideas only, bypass when both held; SEATO after 8 Sep 1954, CENTO only from 23 Sep 1955 via hidden re-check event PAK_50s.7); opinions use small/medium steps with existence checks; Engage India reads India's Delhi Pact flag.
- **Communist:** Break Ties leaves the US sphere and Western pacts; Invite Soviet Advisors asks the USSR through an accept/decline event (PAK_50s.5, reply PAK_50s.6); acceptance brings the advisors and Soviet sphere membership; Consolidating Power raises policing; Seize Absentee Lands moves the economy toward planned/public and gives development progress.
- **Pacing:** 34 narrative and header focuses cut from 10 to 5.

## Counts
| Metric | Before | After |
|---|---|---|
| Focuses | 111 | 111 |
| Total days | 5,345 | 4,495 |
| Empty rewards | 5 | 0 |
| Missing loc (desc) | 111 | 0 |
| Flat-money calls | 2 | 0 |
| Influence calls | 0 | 0 |
| Focuses using a CWIC mechanic | 0 | 14 |
| Distinct modifiers in family spirits | unchanged (spirits in shared idea files) | unchanged |
| Permanent spirits at start | 6 | 6 (history, shared) |
| Permanent spirits at end, Triple Alliance path | ~6 + CENTO/SEATO | ~5 + CENTO/SEATO |
| Diplomacy focuses (two-ended) | 13 (0) | 13 (4) |
| Forks with AI weighting | 0/0 | 3/3 |
| Lint FAIL | 124 | 0 |

## Mandatory checks
1. Removed paths: `add_money_with_tooltip_effect` (no reader); Gwadar `transfer_state`/`remove_core_of OMA` moved into `PAK_50s.1`; USA `give_guarantee PAK` moved into `PAK_50s.2`; `Bangladesh_Independence.1` removed from `Ayub_Khan.1` but still fired by `PAK_East_Pakistan_Explodes` (only caller now, completed by the same event); `policy_minorities_temp_*` replaced by `swap_minorities_ideas`. No flags, focus ids, `load_focus_tree` or decisions removed. No external `has_completed_focus` readers of 50s_PAK ids exist (only `ai_focuses/PAK.txt`, `PAR.txt`; all ids kept).
2. Tags used: PAK RAJ USA OMA PER JOR INO SAU EGY SOV ENG BAN, all in `common/country_tags`.
3. No `has_building`. 4. No `free_building_slots`. 5. No `$PARAM$`; temp vars then `= yes`. 6. No `relative_position_id` in the file. 7. No `for_each_scope_loop`. 8. Scopes: development progress in state scope; `add_to_sphere` in PAK scope (inside FROM in PAK_50s.2 and PAK_50s.5); credit progress in OMA scope; `give_guarantee` in USA scope.
9. Transitions: PAK block reads `tag = PAK` and `NOT has_government = communism` only; nothing changed affects it. Communist PAK stays on 50s_PAK after 1960 (pre-existing).
10. No pulse logic added.
- Lint: 0 FAIL, 0 WARN on all touched files (baseline 124 FAIL).
- `check_generated_content.py`: crashes on `import check_unset` (tool path issue, not our files); with `PYTHONPATH=_tools/companies` it PASSes (11 files, 680 effects).
- `cwic_wip_content_enabled`: not used in this family.

## Events / 60s-70s safety
Edited events (Ayub_Khan.1, PAK_ECON.1-5, Bengal_Question.1) are fired only by 50s_PAK. New namespace `PAK_50s` (.1-.7) added to `Pakistani_Events.txt`; loc in `PAK_focus_l_english.yml`. `PAK_Fatima_Jinnah_Events.txt` untouched.

## Cuts and merges
None. Rewards cut: 2 free factories (Economy), slots in every state (Land Development Act, Seize Absentee Lands), 100 PP on 5 focuses reduced to 50/25.

## Focuses needing art
None required (all icons defined). `PAK_Solidiy_Civil_Military_Alliance` and `PAK_Bogra_Formula` use generic icons.

## Unverifiable without the game
- That `complete_national_focus` runs the marker reward so `Bangladesh_Independence.1` still fires after `Ayub_Khan.1` (existing Civil-Military Alliance path already relies on this).
- UN action 10 generic resolution text on India reads well for Kashmir observers.
- Historical doubts: `PAK_Leftist_Coup_Succeeds` and the Janbaz Force are alt-history; Gwadar is bought in-tree whenever reached (historically Sept 1958).

## Suggestions (not built)
- Communist 1960s PAK tree or fallback in transitions.
- Convert remaining free equipment (WWII surplus, Soviet arms, transports, Sabres) to `send_equipment` request events.
- Convert remaining instant dockyards/arms/office parks to development progress.
- Iran treaty and Afghan Pashtunistan responses as two-ended events reading `1950s_Afghanistan.txt` focuses.
- Retire `british_advisors` into `Anglo_Dominated_Military` to reach 3-4 starting spirits; review spirit modifiers in `New_Ideologies_Ideas.txt` (shared).
