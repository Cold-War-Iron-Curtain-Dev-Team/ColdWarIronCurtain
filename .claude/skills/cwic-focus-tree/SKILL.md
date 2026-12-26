---
name: cwic-focus-tree
description: Draft, rework or audit a CWIC national focus tree, including pacing, choices, rewards and AI.
argument-hint: "[draft|rework|audit] [country, tree or file]"
---

# CWIC focus trees

Tree and task: $ARGUMENTS

If the target or task is unclear from the request and conversation, ask before editing.

The full standard is `Cold War Iron Curtain/Focus_Tree_Rework_Swarm_Prompt.md`. It is the authority; this skill says which parts to read and in what order. Do not work from memory of it.

## Choose the route

| Request | Route | Read in the standard |
|---|---|---|
| "Design a tree for..." | Draft | 2, 4, 5, 6 |
| "Improve / fix / expand this tree" | Rework | 2 to 6, 8, 9 |
| "What is wrong with this tree?" | Audit | 2 to 4, 6, and Pass 1 of 8 |
| Several families at once | Coordinate | All, especially 7 |

A small fix, such as one broken focus or a missing description, needs none of this. Make the fix, lint the file and stop.

## Before any edit

1. Confirm the tree is live. Only top-level `.txt` files in `common/national_focus/` count; its subfolders are parked. Find what loads the tree by grepping its id for `load_focus_tree` and in `common/scripted_effects/CWIC_focus_tree_transitions.txt`.
2. Read `FOCUS_POINT_DAYS` in `common/defines/IC_Defines.lua`. Days are cost times that value.
3. Find outside readers: grep the mod for each focus id you may touch, including `has_completed_focus` and AI strategy plans.
4. Find inbound requests: `grep -rnE "<TAG> = \{ country_event" common/national_focus events` from inside the mod folder.
5. Save a lint baseline to a temporary file.

## Draft

Follow "Making a draft" in `_tools/focus_rework/drafts/README.md`. Copy the closest existing draft, then:

```
cd _tools/focus_rework/drafts
python -B sched.py <draft>
python -B shape.py <draft>
python -B build.py <draft>
```

`<draft>` is a folder name, such as `prc80`. The scripts must run from this folder.

`sched.py` checks the historical path against its dates. `shape.py` rejects branches that are straight lines. A draft changes no game files. Get the design agreed before writing it into the mod.

## Rework

Do the three passes in section 8. Get the user's approval before Pass 2 if the plan adds or removes more than a quarter of the focuses, restructures the tree, deletes a tree, or changes a referenced id.

The rules most often broken:

- A focus is a choice, a push on the country's main mechanic, or an unlock. Otherwise it is filler.
- One initiative is one focus. The negotiation and result are an event chain, and the other country can refuse.
- Fixed-date history arrives by event, not by focus.
- No flat money. Use spending levels, taxes, development or debt from section 5.
- Every focus can unlock or bypass, even if a partner country is gone.
- Every fork has `ai_will_do` that follows history when historical focuses are on.
- Keep focus ids and tree ids.
- Do not invent a system. Suggest it in the report.

For the event half of a chain and all text, use the `cwic-events-loc` skill.

## Audit

Pass 1 only, with no edits to mod files. Give each finding one row: issue, `file:line`, exact fix, status. Lead with softlocks and broken references, then design.

## Several families

Give each `cwic-focus-worker` agent one family and an explicit list of owned files. Two workers never own the same file. Shared-file edits come back as ledger entries, and you apply them. After each worker, send the diff alone to `cwic-script-reviewer`. `_tools/focus_rework/review_family.py` helps compare a batch; it needs an `ownership.json` and baselines laid out like `_tools/focus_rework/audits/2026-12-04-batch3/`.

## Finish

1. Lint every touched file. There should be no FAIL that is new against the baseline.
2. For every flag, idea, event or focus the diff stops setting, grep who still reads it.
3. Walk the historical path and each exclusive path to its end.
4. Run the other checks from `cwic-validate`.
5. Report focuses and days before and after, what changed by branch, focuses that need art, and what only a playtest can confirm.
