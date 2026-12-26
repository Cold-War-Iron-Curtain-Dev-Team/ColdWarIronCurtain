---
name: cwic-prc-reform-era
description: Extend CWIC's historical PRC reform path from the 1978 Third Plenum through the 1992 Southern Tour. Use for Deng, party succession, the Four Modernisations, opening to trade, social policy or links between those systems in PRC_80s.
---

# Extend the historical Deng path

Use this guide with Claude, Grok or another contributor working on CWIC. For historical milestones, design choices and evidence, read the [national roadmap](references/roadmap.md). For checks, use [reform validation](../cwic-prc-reform-validation/SKILL.md).

## Locate the implementation

The shared skills live on `development-branch`. The tree arrived on `cwic-game-test` in merge `b4c8aa12f9`. The four empty hooks followed on that branch. Check the actual revision before editing. A checkout containing this guide may lack the game changes.

Use `git worktree list` to find the game checkout. From the repo root, inspect another local revision without switching branches, for example with `git show "cwic-game-test:Cold War Iron Curtain/common/national_focus/PRC_80s.txt"`. If the target lacks the tree, locate the branch containing it before proposing changes. Keep the user's branch selection and preserve work already there.

Paths below start at `Cold War Iron Curtain/`. The design notes at repo root in `_tools/focus_rework/drafts/prc80/README.md` distinguish the draft from the built tree. Use the “Built” section and confirm details in the live scripts.

| Question | Where to look |
| --- | --- |
| What triggers the handover and dated events? | `common/scripted_effects/CWIC_focus_tree_transitions.txt`, `common/on_actions/PRC_80s_on_actions.txt` and `PRC_post_mao_calendar` in `common/scripted_effects/PRC_80s_scripted_effects.txt` |
| What does a player choose or earn? | `events/PRC_post_mao.txt`, `common/national_focus/PRC_80s.txt` and `common/ideas/PRC_80s.txt` |
| What has already happened in January 1980? | `history/countries/PRC - ComChina.txt` and `PRC_80s_complete_seventies` |
| Which route should historical AI follow? | `PRC_80s_historical_plan` in `common/ai_strategy_plans/PRC_historical_strategy_plan.txt` |
| What will players read? | Search the relevant IDs in `localisation/english/PRC_focus_l_english.yml`, `PRC_events_l_english.yml` and `PRC_ideas_l_english.yml` under the same directory. |

## Choose the right entry point

All four hooks run in the affected country's scope. Their original definitions in `common/scripted_effects/PRC_80s_scripted_effects.txt` are empty. Inspect current callers and bodies before adding behavior. Preserve any work a previous author has added.

| Hook | When it runs | What the caller establishes |
| --- | --- | --- |
| `PRC_80s_on_deng_plenum` | Deng's option `PRC_post_mao.4.a`, inside its hidden effect | The Plenum chose Deng. Hua can still hold office. The paramount leader spirit comes later. |
| `PRC_80s_on_1980_ready` | At the end of `PRC_80s_complete_seventies` | Earlier focuses have been completed and `PRC_80s_setup` cleared. The same routine can repair older 1980 saves. |
| `PRC_80s_on_party_leader_change` | After the historical Hu, Zhao and Jiang focus rewards | Inspect the new ruling character. This hook can run three times in one campaign. Other routes can share individual focuses. |
| `PRC_80s_on_southern_tour` | After the Southern Tour reward | The market steps and existing rewards have run. The competing Soviet Lesson and the shared congress do not signal a tour. |

For a new feature, identify the earlier choice it depends on, the game state it changes and the later decision that reveals the consequence. Use the narrowest existing event, focus or objective that owns that outcome. Use a milestone hook for work shared at that milestone. Keep new dated events with the existing calendar.

When both starts need the same state, separate persistent setup from one-time rewards. A 1980 player needs the consequences of past decisions without replaying diplomacy, war or political payouts. Check the actual country flags before treating a later return of Deng as a Plenum victory. Test `Deng_Purged` separately because the 1960s execution is recorded as a global flag.

Keep formal office and political influence distinct. `PRC_80s_Emancipate_the_Mind` grants `PRC_80s_paramount_leader`. On the historical path, `PRC_80s_Deng_Gives_Up_the_Gun` exchanges it for `PRC_80s_the_elder`. Preserve the existing retirement logic and the alternative routes. A change of party leader alone does not end Deng's influence.

The roadmap fixes the historical scope and explains existing mechanics. Authors choose individual focuses, decisions, events, prose and balance. Specify which part of the proposal is new, which existing choice it respects and how to observe the result from both campaign starts.
