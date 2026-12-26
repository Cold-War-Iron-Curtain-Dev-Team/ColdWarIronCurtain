---
name: cwic-validate
description: Choose and run the offline checks that fit a CWIC change - focus lint, cross-references, filename case, generated files and feature tests. Use after editing mod files, before a commit or push, or when asked to check, test or validate the mod.
---

# Validate a CWIC change

Run everything from the repository root. The playable mod is in `Cold War Iron Curtain/`.

## 1. List what changed

Use `git status --short` and `git diff --name-only HEAD`. For pushed work, diff against the merge base with `origin/development-branch`. Do not scan binary assets.

## 2. Pick the checks

| Changed | Check |
|---|---|
| Any file added or renamed, or any texture, sound or `.gfx` reference | `python _tools/case_check/case_check.py` |
| `common/national_focus/` and the events, ideas, decisions or text a focus uses | `python _tools/focus_rework/focus_lint.py <paths relative to the mod folder>` |
| Script that defines or calls ids used in other files | `python _tools/bug_crawl/xref_check.py --vanilla "<game>" --out "<temp>/xref.md"` |
| A `major = yes` news event, or `_tools/news_tiers/news_tiers.csv` | `python _tools/news_tiers/build_news_tiers.py --check` |
| Companies, cultures, religions, super events or their generators | `python _tools/check_generated_content.py` |
| 1980 campaign events, rules or schedule | `python _tools/observer_1980/check_scripts.py` and `python _tools/observer_1980/check_choices.py` |
| Military industrial organisations | `python _tools/mio/validate_mios.py --game-dir "<game>"` |
| Trade windows | `python _tools/check_native_trade_gui.py --game-dir "<game>"` |
| US Congress windows or map | `python _tools/check_us_congress_gui.py --game-dir "<game>"` (needs the Pillow package) |
| Scripted GUI layout or text | Use the `cwic-gui-preview` skill |
| Banking, stock market, venture capital, economy, mercenaries, WW3 | The commands in that feature's README (below) |

Feature READMEs, which list each feature's `--check` builds and tests:

- `_tools/banking/README.md`
- `_tools/stock_market/README.md`
- `_tools/venture_capital/README.md`
- `_tools/economy_check/README.md`
- `_tools/mercenaries/README.md`
- `_tools/ww3/README.md` (the scripts sit beside it in `_tools/ww3/`, whatever path its examples show)

## 3. Run them

- `<game>` is the Hearts of Iron IV install folder. Ask if you cannot find it. The GUI tools read it from the `HOI4_DIR` environment variable; the others take a flag. Their built-in defaults differ, so always pass it.
- READMEs often say `py -3.9`. If that version is missing (`py -0p` lists them), use `python` and say which version ran.
- Set `PYTHONDONTWRITEBYTECODE=1`, or pass `-B`.
- Run independent checks in parallel in one call. Do not run a generator while a check reads its output.
- `xref_check.py` takes several minutes. Run it in the background. Always pass `--out`, because the default overwrites the tracked `_tools/bug_crawl/xref_report.md`.
- `focus_lint.py` is quick once its cache exists. The cache, `_tools/focus_rework/.lint_cache.pkl`, is a large tracked file and can be out of date: a FAIL about an undefined id may only mean the id is newer than the cache, so grep for it first. Rebuild with `--build-cache` only when needed, in the background, and tell the user the file changed. Do not include it in a commit unless asked.

## 4. Separate new failures from old ones

The mod has existing failures, and some checks fail before any edit. A non-zero exit does not by itself mean the change is wrong.

- Best: save the output before editing, then compare afterwards.
- Otherwise: keep the failures that name a changed line, or an id the diff added, removed or renamed.
- If a check crashes, say it did not run. Do not count it as a pass, and do not repair the tool unless asked.
- Never use `git stash`, `checkout` or `reset` to get a baseline. Other people's uncommitted work may be in the checkout.

## 5. Generated files

`.cwicformatignore` lists them under its "Generated" headings. Change the source data or template and run that feature's build. Never hand-edit the output. `_tools/build_all.py` rewrites many files, so run a single feature's build where you can.

## 6. Report

State, in this order:

1. New failures, each with `file:line` and the fix.
2. Checks that passed.
3. Checks that crashed, were skipped or could not run, and why.
4. Existing failures, as a count.
5. What still needs a playtest. These checks do not start the game, so never describe them as in-game testing.
