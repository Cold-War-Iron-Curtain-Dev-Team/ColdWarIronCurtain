# Burmese Communist Party draft (BCP, `BCP_50s`)

Partner to the Burma pilot. Open `bcp_tree_draft.html`. No game files are changed. Rebuild from `drafts/`: `python sched.py bcp && python shape.py bcp && python build.py bcp`.

## Sources

`common/national_focus/BCP_50s.txt` (122 focuses), `BCP_60s.txt` (loaded 1 Jan 1960 by `CWIC_focus_tree_transitions`), `common/scripted_effects/Burma_Effects.txt` (the `BUR_bcp_action_*` levers and `BUR_front_recruit`), `common/decisions/Burma_Conflicts.txt` (`BCP_Seize_Rangoon`, `BUR_front_group_N`), `events/Burma_1950s_Focus.txt`, and `sea/hooks.md`.

## The design

- **Central mechanic: group 1 of the Burma struggle.** The party already has five levers in the struggle GUI (recruit, front, agitate, raid, aid) and front decisions with every group. Focuses change what those levers do or raise front levels; no new system.
- **Objectives:** the People's Army (recruits, arms, base areas, fronts, cells) and the Liberated Areas (land, rice levy, courts, schools, clinics). They replace the three military columns and the land-reform column.
- **The Line:** the retreat to the Pegu Yoma, the Red Flag question, a three-way fork on the revolution (peace and unity, protracted war, war of liberation), the answer to the Secret Speech, and the answer to Arms for Democracy.
- **Above ground:** the NUF, the BWPP, students and unions, the peace movement, the 1956 campaign, the peace letter, and propping up U Nu in June 1958 (the BRM draft reads it).
- **The fronts:** the Karen, Mon, PVO and Karenni, ending in the NDUF (1959).
- **Abroad:** comrades who mostly say no. Beijing trains cadres and then picks Rangoon, Moscow preaches the parliamentary road, and the CPI, Viet Minh and Malayan party give example and couriers.
- **Off-history:** People's Burma (the NUF win) and a War of Liberation that opens `BCP_Seize_Rangoon` early.

## Checks

`sched.py bcp`: 31 focuses on the historical path, every dated focus on time, ending 57 days before BCP_60s loads. `shape.py bcp`: all six clicked branches pass.

## Open

- The historical path has long gaps (1951 to 1953, 1956 to 1958). They are meant to be filled by the struggle levers and decisions; check that they are enough in play.
- BCP_60s is not drafted.

## Build report (BCP_50s built from this draft)

| # | Issue | Location | Fix | Status |
|---|---|---|---|---|
| 1 | 52 old focus ids deleted (7 merged into kept ids, 45 dropped); 24 new ids | `idmap.md` | Kept id is the first `was` id still free; loc keys of deleted ids removed in every language (BOM kept) | done |
| 2 | Draft placed children above their prerequisites (U1/U9 under P4, FL1/FL2 under P5c, WM2 under P6) | `data.py`, `BCP_50s.txt` | Pushed the Above Ground branch, the Liberation War branch and WM2 down until every prerequisite sits above; `rows=10`. U4b also gets the 1956.02.01 floor so the vote choice lands before the March 1956 election | done |
| 3 | New events `BCP_FP.1`–`.24`: eight initiatives (FK1 KAY, FM1 MNL, FP2 KNN, WB1/WB2 PRC, WM1 SOV, WR3 MLA, U5 BRM), each with a receiver and accept/refuse results; BCP.4 and BCP.5 deleted | `events/CommunistBurma.txt`, `BCP_events_l_english.yml` | If the receiver is missing or at war with the BCP, the fallback result applies directly | done |
| 4 | New decisions: Redistribute Land, Try the Landlords, Collect the Rice Levy | `common/decisions/Burma_Conflicts.txt` | They feed the Liberated Areas objectives through `BCP_land_redistributed`, `BCP_landlords_tried`, `BCP_levies_collected` | done |
| 5 | The struggle now runs to 1976 | `CWIC_Struggle_on_actions.txt` | Never-ending conflict at 1976-01-01; monthly log to 1976-06-01 | done |
| 6 | Skeleton events for the AI-only struggle after 1962 | `BUR_historical_skeleton`, `burma_struggle.27`–`.31`, `BUR_skeleton_allowed` | Hidden; fire only while BRM is AI, the route is historical and no struggle tag is human | done; `mechanic_test` returns unresolved, so untested |
| 7 | Going legal moves a human BCP to Burma | `BCP_go_legal` (Lay Down Arms) | `BRM = { change_tag_from = BCP }`, then group 1 integrated; BRM gets +10% socialist popularity (the mod's BRM uses `socialist`, as in `MYR_Back_the_Uneducated_Socialists`) | done |
| 8 | Base Areas upkeep | `BUR_sync_dead_groups` | +5 group-1 strength a month while `BCP_base_areas_held` (set by the Base Areas objective) | done |
| 9 | Action bonuses from objectives | `BUR_bcp_action_*` | Flags `BCP_recruit_bonus`, `_raid_bonus`, `_agitate_bonus`, `_front_bonus`, `_aid_bonus`. The struggle window still requires 10 command power for the Front action; the cheaper cost only changes what is spent | done |
| 10 | Draft fx without an existing lever (supply, attrition, doctrine bonuses, leader traits, objective double pay) | AB, AB1, AC1, LL2, LS2, P5b and others | Replaced with political power, army experience, policy steps or equipment, as the build rules allow. "Friendliness up" for groups other than 1 is built as a front-level rise: struggle friendliness measures goodwill toward Rangoon, so raising it would work against the party | done |
| 11 | `focus_inspect` verdict is `revise` on fill ratio only (S4 0.17): the two objective boards and the half-column draft grid need 108 columns | `BCP_50s.txt` | No prerequisite below its child; no overlaps. Left as drafted | open |
| 12 | `focus_lint` flags `change_state_after_war = no` | FL1 (`BCP_50s_Attempt_to_Take_Bago`) | Valid `start_border_war` field carried over from the old focus | wontfix |
| 13 | New focuses reuse icons of deleted focuses and need art | `BCP_50s_Peasant_Volunteers`, `BCP_50s_Japanese_Caches`, `BCP_50s_Land_to_the_Tillers`, `BCP_50s_Taxing_the_Traders`, `BCP_50s_Courts_of_the_Village`, `BCP_50s_Literacy_Teams`, `BCP_50s_Hold_Pyay`, `BCP_50s_Into_the_Pegu_Yoma`, `BCP_50s_Protracted_Peoples_War`, `BCP_50s_Refuse_Arms_for_Democracy`, `BCP_50s_Lay_Down_Arms`, `BCP_50s_Students_and_Unions`, `BCP_50s_The_Peace_Movement`, `BCP_50s_Prop_Up_U_Nu`, `BCP_50s_The_Democratic_Front`, `BCP_50s_Karen_Rights_in_a_Peoples_Burma`, `BCP_50s_The_White_Band_PVO`, `BCP_50s_The_Karenni_Hills`, `BCP_50s_Fight_the_KMT_First`, `BCP_50s_Comrades_Abroad`, `BCP_50s_Orthodox_Marxism_Leninism`, `BCP_50s_The_Calcutta_Comrades`, `BCP_50s_Malayan_Comrades`, `BCP_50s_The_Asian_Revolution` | Art pass | open |
| 14 | User layout pass: NDUF (FZ) now needs the Bago Supply Line (FS), which was off-history, so the historical AI never reached the NDUF | `BCP_50s.txt`, `ai_focuses/BCP.txt` | FS made historical and added to `ai_historical_focus_list_BCP` before the NDUF; FZ pre is FS only | done |
| 15 | The NUF election win had two branches, one on BRM and one on BCP | `BCP_50s.txt`, `NUF_1958.0`, `Burma_Elect.2` | BCP branch (EVN, N1–N7) deleted with its loc; `NUF_1958.0` option b deleted; a human BCP becomes BRM on the NUF win (`change_tag_from`); the branch is now `MYR_` focuses on BRM | done |
| 16 | A BCP victory had no tree of its own | `BCP_DRB.txt`, `BCP_open_drb` | The People's Republic focuses moved out of `BCP_60s` into the shared focus file `BCP_DRB.txt`, revealed by Land to the Tillers, by a monthly check once BRM is gone, and by `MYR_Found_the_Democratic_Republic` | done |
| 17 | Date gates that stood for nothing | `BCP_50s.txt` | Five deleted; Rehabilitate Party Reputation and Voter Intimidation check that the 1956 vote is not held yet; Prop Up U Nu checks the AFPFL split. Two gates left (Pegu Yoma, Soviet diplomacy). Draft floors mirrored (U4a/U4b as a deadline 1956-04-01, U6 floor 1958-04-01); the historical path now ends 1958-12-12, slack 385 days | done |
| 18 | Playtest: BCP won by 1950. Objectives bypassed on day one (3 starting divisions met "3 divisions"; one action, decision or policy step met the rest; each capstone needed 2 of 10) and free units stacked | `BCP_50s.txt`, `Burma_Effects.txt`, `Burma_Conflicts.txt` | Objective targets raised (strength 400, 7 divisions, 1,200 rifles, 60 support, Karen front 25, Mon front 50, 3 raids, 3 agitations, policy levels 2 and 4, land 3 and 5, levy 3); capstones need 6 of 10. Japanese Caches no longer spawns brigades; the strength-700 brigade milestone is removed. Recruit +30 strength and 1,000 manpower (was +50 and 1,500); Aid +60 strength (was +100). Courting a front group costs 5 friendliness (was 3) and starts a shared 30-day cooldown on every front decision | done |
