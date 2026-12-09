# Batch 2 worker brief (2026-12-04)

You are one of 30 workers reworking one CWIC focus-tree family each, at the same time, in one checkout.
Repo root: `C:/Users/Luke/Documents/Paradox Interactive/Hearts of Iron IV/mod/ColdWarIronCurtain` (mod in `Cold War Iron Curtain/`).
`B` below means `_tools/focus_rework/audits/2026-12-04-batch2`.

## Read first

1. `Cold War Iron Curtain/Focus_Tree_Rework_Swarm_Prompt.md`, sections 2 to 6 and section 8 (section 8 is your brief; follow it exactly: Pass 1 audit, Pass 2 rework, Pass 3 verify and report).
2. Your family's owned files (in your prompt, and in `B/ownership.json`).
3. Last round's plain-English changelog for the house style and the regressions that slipped through: `_tools/focus_rework/audits/2026-12-03-priority-trees/CHANGELOG.md` (read the top and the "Follow-up fixes" section).

## Hard rules

- **Edit only your owned files.** Read anything. Every other file (shared ideas files such as `soviet.txt`, `_economic.txt`, `IC_Laws_Country.txt`, `zzz_generic.txt`; `focus_l_english.yml`; `common/on_actions/00_on_actions.txt`; `common/scripted_effects/CWIC_focus_tree_transitions.txt`; `common/ai_strategy*`; other countries' files; `_tools/news_tiers/news_tiers.csv`) goes in your ledger as an exact edit. The coordinator applies ledgers.
- **Git is read-only for you.** Allowed: `git show HEAD:<path>`, `git diff -- <your files>`, `git log`. Forbidden: commit, add, stash, checkout, restore, reset, fetch, pull, worktree, branch, anything that writes. Other workers' uncommitted edits are in this checkout; never revert or touch them.
- No sub-agents. Do not run `_tools/build_all.py`.
- New files are allowed only if tag-prefixed for your family (e.g. a new `<TAG>_..._l_english.yml` loc file or `<TAG>_...` events file). List every new file in your report.
- If your Pass 1 plan adds or removes more than a quarter of the tree's focuses, or restructures it, do **not** start Pass 2: finish the audit CSV and report, set status `blocked: needs approval`, and stop.
- **Do not use `cwic_wip_content_enabled`** and do not remove it where it exists (report it).

## Mandatory checks on your own diff (all of these slipped through last round)

Check each before you finish and state the result per check in your report:

1. Every path your diff removes (`remove_ideas`, `load_focus_tree`, `swap_ideas` targets, `set_country_flag`/`clr_country_flag`, events fired, `unlock_decision_tooltip`, focus ids) is still reached some other way. Grep the whole mod for each removed flag/idea/event/focus and list who reads it.
2. Every country tag you use exists in `common/country_tags/` (Thailand is `SIA`, not `THA`).
3. No `has_building` trigger: use `check_variable = { building_level@X > 0 }` (state scope; see existing uses).
4. No `free_building_slots` on province buildings (`bunker`, `coastal_bunker`, `naval_base`).
5. No `$PARAM$` scripted effects and no parameter blocks on scripted-effect calls: set temp variables, then `effect = yes`.
6. `relative_position_id` only points at a focus defined **earlier** in the same file.
7. No `limit` directly inside `for_each_scope_loop` (put an `if = { limit = {...} }` inside it).
8. Every scoped effect runs in the right scope (e.g. `add_autonomy_score` inside the subject's scope; state effects inside a state scope; `add_to_sphere` in the member's scope).
9. The tree-switch file `common/scripted_effects/CWIC_focus_tree_transitions.txt` (shared: ledger only) still sends every country to its next tree. If your family's tree is loaded or replaced there, re-read the block and confirm nothing you changed (flags, focus ids) breaks its conditions.
10. New pulse logic uses tag-specific on_actions (`on_monthly_TAG` in your own tag on_actions file, or ledger a new one), never global `on_monthly` with a tag check.

## Lint

The cache is built. Run on every file you touched (including new ones):

    python _tools/focus_rework/focus_lint.py <paths relative to "Cold War Iron Curtain/">

Your baseline is `B/baseline/<FAMILY>.txt`. Finish with **no FAIL that is new versus baseline**, and fewer FAILs overall. Any baseline FAIL you leave must be a row in your audit table with status `blocked: <reason>` or `proposed`. Also run `python _tools/check_generated_content.py` once at the end and report its result (others' edits may make it fail; say so if the failure is outside your files).

## Outputs (write these; the coordinator commits)

- `B/<TREE>_audit.csv`: UTF-8 with BOM, columns `#,Issue,Location,Fix,Status` exactly as section 8 describes (one atomic row per finding/change/open issue/suggestion). `<TREE>` = your family name from your prompt.
- `B/reports/<TREE>_report.md`: the Pass 3 report (changes by branch, the counts table before/after, results of the 10 checks above, hooks, cuts and merges, focuses needing art, unverifiable items, suggestions).
- `B/ledger/<TREE>.md`: every shared-file edit as `file`, exact `old text`, exact `new text`, reason; plus hooks (flag or event, setter, reader, meaning). Write "none" if empty.
- `B/reports/<TREE>_commit.txt`: the commit body (no subject line). Plain English for modders and players: a one- or two-sentence summary, then `### Section` headings with `- ` bullets that name focuses by their **in-game names** (the loc title), with real numbers (days, percentages, amounts, dates). One line per real change; nothing grouped away ("various fixes" is not allowed); no audit IDs, no focus-ID lists, no file paths unless unavoidable. Match the style of `2026-12-03-priority-trees/CHANGELOG.md`.

## Final message to the coordinator

Keep it short: family; focuses before/after; days before/after; FAIL count baseline -> now; open issues (count + the top three in a few words); any regression you know of; status (`done` or `blocked: ...`); list of files you changed or created.
