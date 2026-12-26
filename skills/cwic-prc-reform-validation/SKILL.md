---
name: cwic-prc-reform-validation
description: Verify CWIC's PRC_80s reform hooks, the 1949 and 1980 starts, Deng's political influence, succession and Southern Tour outcomes. Use for post-Mao script reviews, regression checks and playtests.
---

# Validate the PRC reform era

Start with the target branch and commit, the outcome under review and any existing edits. The skills live on `development-branch`. The game hooks were added on `cwic-game-test` after merge `b4c8aa12f9`. Run checks against the checkout containing the actual game changes. The [companion guide](../cwic-prc-reform-era/SKILL.md) maps the source files and hook names.

## Check the script structure

From the checkout containing this skill, pass the root of the trusted CWIC game checkout, the directory containing both `Cold War Iron Curtain` and `_tools`. The checker uses Python 3 and imports the game's existing `_tools/bug_crawl/xref_check.py` parser. No game launch or third-party Python packages are needed.

```sh
python -B skills/cwic-prc-reform-validation/scripts/check_hooks.py "/path/to/CWIC Dev"
```

- **Original hook delivery.** Add `--baseline b4c8aa12f9` to compare the three parsed files to the revision immediately before the hooks. Use that comparison only for this isolated change. Any later script edits in those files will also appear as differences.
- **Empty hooks on a newer revision.** Use the command as shown. Expect one empty definition per hook and six calls across the four hooks. The checker also scans `common`, `events` and `history` for unexpected calls in text scripts.
- **Intentional gameplay work.** Use `--allow-content` once effects have been added. It retains the placement checks. Review the new effects, tooltips and state changes separately. Update the checker if a reviewed change deliberately alters the calling convention.

For the hook delivery, compare the diff with the agreed split. Only the four definitions and six calls belong on the game branch. The two skill folders belong on the development branch. Run `git diff --check` for unstaged changes or `git diff --cached --check` for staged changes in each worktree.

From the game repo root, run CWIC's linter on all three files together so new definitions are visible to the callers.

```sh
python -B _tools/focus_rework/focus_lint.py events/PRC_post_mao.txt common/scripted_effects/PRC_80s_scripted_effects.txt common/national_focus/PRC_80s.txt
```

If the index predates the tree or reports missing keys that exist in the current files, check the vanilla path in `_tools/bug_crawl/xref_check.py`. Rebuild the local linter index with `--build-cache` when appropriate. Use the same index for the before and after runs. An empty hook must leave earlier effects, options, costs, text and AI priorities intact.

## Walk the campaign cases

For playtests, record the game version, mod revision, campaign start, game rules, AI setting and save date. Use the closest available saves before each milestone. Observe the same choices on the comparison build. Empty calls have no visible reward. The script checker establishes placement. Playtests establish whether the route is reachable and existing results still work.

| Case | What to check |
| --- | --- |
| Continue from 1949 | Reach the Plenum with Deng restored. Choose `PRC_post_mao.4.a`. Hua remains in office. Check for the paramount leader spirit after `Emancipate_the_Mind`. Choosing Hua must skip the Deng option's hook. |
| Start in January 1980 | Confirm `PRC_80s` is loaded, the setup flag has cleared and the earlier focuses are complete. Check the existing influence spirit. No extra Plenum, Vietnam war, recognition request or payout should occur. |
| Load an older 1980 save | Check the repair in `CWIC_focus_tree_transitions.txt`. Save again and reload. Verify that lasting effects persist without repeat rewards or replayed events. |
| Change party leadership | On the historical route, verify Hu in 1981, Zhao in 1987 and Jiang in 1989 after their focuses. One shared hook runs after each promotion. Check the later change to the elder spirit separately. |
| Take alternate routes | Check Hua, the Gang, a later Deng restoration, retaining Hu and the dialogue outcome. Completing a shared focus can still reach a later hook. Do not credit a historical Plenum victory from a later restoration. Compare a prior `Deng_Purged` save with the baseline and report any existing contradiction separately. |
| Cross the 1989 threshold | Compare a player below 3 pressure with one at 3 or above. Check the quiet spring bypass and the path after the crackdown. Repeat with historical AI, whose pressure is clamped. A bypass should not pay the historical Jiang completion reward. |
| Reach 1992 | Compare the Southern Tour with the Soviet Lesson. Only the tour calls the final hook. Both can reach the Fourteenth Congress and must retain their distinct economic settlements. |

## Check later additions

Trace each new consequence from its source to its next visible use. Do a second pass after a reload. A one-time political reward should not recur on all three leadership changes. If a reform depends on inflation, repeat with the economy simulation disabled. For science, education or PLA objectives, compare progress just below and just above the threshold and check the actual bypass effect. For foreign events, try a refusal as well as the historical response.

Report the exact check, expected and observed result, and any affected file or event ID. Separate script results from in-game observations. Name any missing saves or untested branches so another author can resume the review.
