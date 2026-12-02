# Bug crawl report (stopped early)

Status: **stopped at the user's request partway through Phase 2.** Nothing has been verified, and no mod file has been changed or committed.

## Phase 1: deterministic cross-reference (complete)
- The checker is `xref_check.py` and its output is `xref_report.md`, both committed in 9ea7a79240.
- Unbalanced braces: 0.

| Check | Count |
|---|---|
| Events fired but not defined | 419 |
| Events defined but never fired | 2549 |
| Missing namespaces | 52 |
| Unknown `key = yes/no` | 38 |
| Block-key typos | 4 |
| Country flags checked but never set | 631 |
| Country flags set but never checked | 1094 |
| Global flags checked but never set | 122 |
| Global flags set but never checked | 255 |
| State flags checked but never set | 22 |
| State flags set but never checked | 602 |
| Undefined focus refs | 46 |
| Undefined idea refs | 216 |
| Undefined decision refs | 30 |
| Missing sprites | 6948 |
| Missing explicit loc keys | about 37.5k |
| Undefined loc function calls | 259 |

- Folders skipped as not loaded:
  - national_focus: Need Fix, FOR HOTFIX, Trees for 0.35, Old, Coded, NEP To Fix, Need Finished, USA 1980s
  - decisions/New folder, bop/New folder, ai_focuses/WIP
- Checker gaps:
  - Events fired through `start_border_war` on_win/on_lose/on_cancel are not indexed, so some events show up falsely as "never fired".
  - Flag case-sensitivity is not handled.

## Phase 2: reader review (incomplete)
- Shards are listed in `shards/` and `shards/index.json`. There are 159, of about 400 KB each.
- Read: 001–122, 124, 126 and 127. Findings are in `findings/shard_NNN.json`.
- **Not reviewed:** 123, 125, and 128–159. The areas they cover:
  - ai_equipment, ai_faction_theaters, ai_focuses, ai_navy, the rest of ai_strategy_plans, ai_templates
  - autonomous_states, bookmarks, bop, buildings, part of characters
  - country_leader, country_tags, difficulty_settings, doctrines, dynamic_modifiers, equipment_groups, factions, focus_inlay_windows
  - game_rules, ideologies, intelligence agencies, map_modes, military_industrial_organization, modifiers, occupation_laws, operations, opinion_modifiers
  - peace_conference, raids, resistance, resources, scientist_traits, scorers, script_constants, scripted_diplomatic_actions
  - **scripted_localisation** (shards 135–154, the largest gap)
  - special_projects, state_category, technologies, terrain, timed_activities, unit_leader, unit_medals, units, wargoals
- **Partial reads:**
  - 124: only grep-checked ai_strategy_plans and the ai_navy goals and taskforces.
  - 126: only grep-swept the character files.
  - 127: stopped mid-run. Its JSON may be incomplete.
- **Script-checked rather than fully read** (generated, near-identical blocks): 008–013, 031, 063, 064, 066 (rgo_development_northamerica), and parts of 038, 045 and 057.

## Phase 3: verification (not run)
- Running `make_batches.py` merges and dedups the findings:
  - 1270 raw findings become 1264 unique candidates (`candidates.json`).
  - 4 are pre-refuted (`refuted_autonomy.json`). Vanilla accepts both `autonomy_state` and `autonomous_state`.
  - The rest form 96 batches of about 15 (`batches/`).
- The verifier prompt is in `verifier_instructions.md`. The plan is 2 refuters per batch, and a candidate is kept only if neither refutes it.
- **Every candidate is unverified.** Treat the findings as leads, not confirmed bugs.

## Phase 4: fixes (not run)
None.

## Open engine questions (need an in-game test or vanilla evidence)
- Are flag names case-sensitive? Examples: `*_Vote` vs `*_vote` in the US Congress bills, ROC_Taiwan vs ROC_taiwan, and RUS_ vs Rus_ variables.
- Are ideology names in `add_popularity` case-sensitive? Examples: `Fascism` and `Communism`.
- When a focus has two `available` or two `completion_reward` blocks, which one wins? This pattern is common in the Sov_Five_Year_Plan_* trees.
- Many events have an empty `immediate = { }` followed by a real one.
- Does `fire_only_once` apply per game?
- Does a mission with `available = { always = no }` ever run its complete_effect?

## To resume
1. Run readers for the unread and partial shards above, using `reader_instructions.md`.
2. Re-run `make_batches.py`, then two verifiers per batch.
3. Fix only CONFIRMED findings with `fix_clear: true`, one commit per bug or file.
