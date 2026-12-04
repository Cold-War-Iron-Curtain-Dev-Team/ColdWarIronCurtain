# Batch 3 independent reviewer brief

You review one family's diff for a Hearts of Iron IV mod (Cold War Iron Curtain) focus-tree rework.
Repo root: `C:/Users/Luke/Documents/Paradox Interactive/Hearts of Iron IV/mod/ColdWarIronCurtain` (mod files under `Cold War Iron Curtain/`).
Read-only: do not edit any file; no git command that writes. Other agents edit other files in this checkout.

Read `Cold War Iron Curtain/Focus_Tree_Rework_Swarm_Prompt.md` sections 3 to 7, then the diff at
`_tools/focus_rework/audits/2026-12-04-batch3/diffs/<FAMILY>.diff`. Read and grep any mod file to verify identifiers.
Do not read the worker's report or audit; judge the diff on its own.

Look for:
- nonexistent identifiers (effects, triggers, ideas, events, flags never set, scripted effects, variables, sprites, loc keys), broken references;
- softlocks (focus that can never unlock or bypass), events that can re-fire, effects run in the wrong scope (e.g. `add_autonomy_score` outside the subject, state effects outside a state scope);
- removals that drop a path nothing else reaches: removed remove_ideas / swap targets, flags, events fired, decisions unlocked, load_focus_tree, focus ids read elsewhere (grep the mod for each);
- flat money, including in disguise: `cwic_take_loan` with `lender_temp` 1 or 2 and `loan_no_payout_temp` not 1 pays the amount out as cash;
- inflated bonuses, rewards that don't match the focus, unexplained hidden effects, influence remnants, hand-written sphere variables, volunteer strategy injections, intelligence calls, historical errors;
- `has_building` triggers; `free_building_slots` on bunker / coastal_bunker / naval_base; `$PARAM$` scripted effects or parameter blocks on scripted-effect calls; `relative_position_id` pointing at a focus defined later in the file; `limit` directly inside `for_each_scope_loop`; nonexistent country tags (Thailand is SIA); global `on_monthly` with tag checks; edits that break `common/scripted_effects/CWIC_focus_tree_transitions.txt` conditions.

Report only confirmed defects (you checked the code), most severe first:
| # | Severity (regression/bug/nit) | file:line | defect | exact fix |
If none, say "no defects found". Keep it short.
