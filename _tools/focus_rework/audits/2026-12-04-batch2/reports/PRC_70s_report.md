# PRC_70s rework report

Status: done (one shared-file deletion ledgered). No focuses added or removed; no restructure.

## Changes by branch
- **Whole tree**: dangling `shared_focus = tangshan_earthquake` removed (no definition exists). 115 empty rewards filled. Costs normalised. All 45 forks have ai_will_do with historical weights. 207 titles rewritten with descriptions.
- **Military (Prepare for War, 35 focuses)**: was hidden by `allow_branch = { always = no }`; opened. -190 flat money replaced with a military spending step. H-6 production (nonexistent equipment) now a strategic bomber tech bonus. Ye Jianying focus fixed to the real character id (+20 command power). Anti-missile system needs DF-5 and Project 640.
- **Domestic Affairs (10 focuses)**: was hidden; opened. Tangshan Earthquake now unlocked by event prc.203 (fires 27 Jul 1976 if PRC owns Tangshan, damages the area). Family-planning focus gives "Later, Longer, Fewer".
- **Politics (Lin Biao / Gang of Four / Deng / Hua)**: dead variables replaced with ideology popularity. Lin Biao's plot idea softened and timed (180 days); Deng advisor idea now 10% PP + factory efficiency for 3 years, removed by Counter the Right-Deviationist Wind. prc.217 coup choice rebalanced; ai_chance on prc.206-217. Date floors on plenary, Mao's tour, 10th Congress, Hua.
- **Diplomacy (Return to Diplomacy, 55 focuses)**: root was `always = no`; opened. US envoy, Japan communique, DPRK aid, Pakistan arms, TAZARA and Afghan advisers now send events to the other country (prc.230-240) with replies. Embargo and Bangladesh focuses queue UN resolutions. Softlock in South Asia fixed (prereq on a mutually exclusive Nepal focus). Cambodia/Vietnam prereqs repaired. Dalian state grab, set_rule war ban and AFG set_autonomy removed.
- **Economy**: free factories/office parks replaced with development progress in named owned states; hardcoded states guarded; Four-Three Plan and Sino-American Trade ideas added.
- **Ideas/effects**: MONTHLY_POPULATION fixed (7), Backyard Furnaces collapsed to local_resources_factor 0.10, Third Line rail 0.5 -> 0.25, rubber modifier replaced. Uncalled scripted effects stripped of flat money.

## Before / after
| | Before | After |
|---|---|---|
| Focuses | 213 | 213 |
| Empty rewards | 115 | 0 |
| Missing loc | 212 | 0 |
| Flat money | 1 | 0 |
| Forks with AI | 0/45 | 45/45 |
| Cost days | 2089 | 3500 |
| Lint FAIL / WARN | 374 / 45 (363 with current lint) | 6 / 0 |

Remaining 6 FAILs are `loc_dup` against focus_l_english.yml, resolved by ledger entry 1.

## Mandatory checks
1. Removed paths: prc_4_FYP, Pie_popularity, Linbiao_influence, cpc_bar_e have no readers in common/events/interface/history. PRC_Lin_Liguo still exists as a character (only retire removed). strategic_bomber3 remains a tech, no longer used as equipment. Every focus id still exists (no cuts); all prereq/mutex targets resolve; no self-mutex.
2. Tags: USA JAP KPA PAK TZN AFG SOV VIN CAM NEP RAJ BAN etc. all existing tags; no THA.
3. No has_building.
4. free_building_slots only on renewable_powerplant / steel_factory (state buildings).
5. No $PARAM$.
6. No relative_position_id.
7. No limit directly in for_each_scope_loop (none used).
8. Scopes: state effects in state scope with owner/controller guards; events sent from PRC to target tags; replies use FROM.
9. CWIC_focus_tree_transitions.txt unchanged; still loads PRC_70s from PRC_60s / LIU_60s / PRC_SOV_60s after 1969.12.31. PRC_70s has no successor tree.
10. No new pulses; prc.203 is a mtth event restricted to PRC, has_focus_tree PRC_70s and a 1976 window.

check_generated_content.py: PASS (11 generated files reproduce; 680 effects one definition each). Note: the script fails with `ModuleNotFoundError: check_unset` unless run with `PYTHONPATH=_tools/companies` (tool bug, not touched).

## Hooks
See ledger: PRC_70s_sino_us_rapprochement (PRC+USA), PRC_JAP_normalized, PRC_KPA_aid_70s, PRC_PAK_arms_70s, PRC_TZN_tazara, PRC_AFG_advisors_70s, PRC_tangshan_earthquake.

## Cuts / merges
None.

## Focuses needing art
All 213 use generic icons (e.g. GFX_goal_generic_cavalry).

## Unverifiable without the game
- Balance of the 3500-day total (tree runs 1970-1980, ~3650 days).
- Event pictures GFX_report_event_chinese_officers / _chinese_soldiers render correctly.
- UN_QUEUE_SCRIPTED_RESOLUTION actions 14/17 fire as expected from a focus.

## Suggestions
- Lin Biao Seizes Power has no follow-up branch.
- Mao's death / Hua succession is not event-driven in 1970 starts (prc.200 never fires); prc.201/202 unfired.
- PRC_70s scripted effects are never called.
- Activate PRC_Sino_Soviet_relations_bop for 1970 starts if intended.
- USA_70s_Recognize_the_PRC could read PRC_70s_sino_us_rapprochement.
