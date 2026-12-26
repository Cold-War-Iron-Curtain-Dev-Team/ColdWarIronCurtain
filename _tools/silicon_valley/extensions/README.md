# The American Technology Base | People and Washington

These are the Stage 5 and Stage 7 additions for `silicon-valley-bell-labs-dev`. Nothing under this directory runs in a campaign. The [combined build](staged/) includes the new mod files, [screen bindings](staged/bindings.json) and a [patch for the shared scripts](staged/integration.patch). It expects the six-bloc implementation in the parent directory.

## Check before integrating

Run from the repository root with Python 3.10 or later. Only the extension build writes output, and it writes inside this directory. The simulator imports the parent board interpreter.

```powershell
$ext = "_tools/silicon_valley/extensions"
python -B "$ext/build.py" --check
python -B -m unittest discover -s "$ext" -p "test_*.py"
python -B "$ext/simulation.py"
python -B "$ext/simulation.py" --tiers
git apply --check "$ext/staged/integration.patch"
```

If a shared file changes, rebuild with `python -B "$ext/build.py"` and review the diff. Missing anchors, conflicting definitions and stale outputs require review. The parent board and screen generators do not own the extension files.

| Build option | Folder | Contents |
| --- | --- | --- |
| Default | `staged` | Both modules and their common bridge |
| `--only people` | `preview-people` | Careers and six corporate decisions |
| `--only washington` | `preview-washington` | Legislative and presidential mechanics |

The two preview folders are local build products. Use one package at a time. The bridge and the engine patch differ by selection. Run the build with the same option and `--check` to verify a preview.

### Handoff to the board maintainer

1. On a clean integration copy with the current board, review the selected patch and the new files under its `Cold War Iron Curtain` directory. Apply that patch from the repo root and copy the contents of that directory into the mod, preserving paths. Keep `bindings.json` and the generators outside the mod. Do not add another monthly on-action.
2. Merge the selected build targets into the parent build when adopting the feature. Preserve the hooks at their current call sites. Use the sources in this directory for future changes. The standalone builder intentionally refuses to overwrite installed extension files. The supplied patch is for the pre-integration checkout.
3. For offline play after adoption, port the extra primitives and external trigger loading from [simulation.py](simulation.py) into the parent interpreter. Its current board-only loading path cannot resolve the Congress vote helpers, 1980 campaign rules, variables and token values in isolation. In the parent's generic option test, seat a pending fork and an eligible human ally before firing a USA_SVF event.
4. In the screen generator, read the selected bindings. The text values are English keys or bracketed scripted selectors. The click and enable fields are effect and trigger names to call with `= yes` in USA scope. Place People on its own page, legislative status on a second Docket page and the favour action on the appropriate Firms card. The eight crisis selectors append context to the corresponding opening pages when those pages exist.
5. Verify the patch against the latest queue, rerun the Congress audit and lint with a fresh index. Recheck rendered text widths once the controls are placed.

## People and companies

[people.json](people.json) contains the historical references, agenda, bloc, influence window and affected meter for 20 people. Windows are inclusive at the start and exclusive at the end. A window describes influence on the board, not a biography or an exact employment record. Where the source gives a year or month, the boundary is a scheduling choice. The agendas are editorial summaries. No quotations are attributed to the people.

Each active person contributes one point to a target. Switching employer or leaving a role removes the old contribution on the next pulse. Jobs follows the existing PC flags. Thacker moves from PARC to DEC and later Microsoft. Low Capital constrains the Intel team. A defeated ARPA bill blocks Licklider's federal role. Bell divestiture changes deButts's availability.

The People bindings expose status, employer, agenda, effect and portrait for every id. Status values run from 0 through 8 for future, active, past, at another firm, funding constrained, NeXT, DEC, Microsoft and office unavailable. All 20 portraits are outstanding. Each null portrait resolves to the existing `GFX_Comecon_leader_unknown` sprite. Set a person's portrait to a registered sprite key when art is available.

[forks.json](forks.json) holds the six dated commercial questions and their sources. The event ids are permanent. Each `USA_sv_fork_<key>` is 0 before the decision, -1 while pending, 1 for the historical choice or 2 for the alternative. The first option is the default. Only a human with an allied bloc sees a new country event. Other firms resolve their choice by market conditions and hostility. Historical AI always takes the first outcome. The existing Fairchild reports, IBM PC contract, Microsoft releases and PC timeline flags remain authoritative.

The historical choice gives 3 Standing and 1 strength. The alternative costs 3 Standing and gives 3 strength. Both add 2 points to the selected target and 2 forecast points. For a site, strength follows Momentum through the existing target. IBM uses `USA_sv_boff_ibm`. The original bloc calculation normalizes Share. The combined contribution to any one target is capped at six points either way. These weights and all counterfactual outcomes are design choices.

## Congress and the White House

[bills.json](bills.json) lists 17 existing votes under their exact US_HOUSE tokens, including Bayh–Dole. The National Cooperative Research Act and Semiconductor Chip Protection Act are the two new votes. The sources for both are in their law records. Their historical enactment dates open eligibility on the first monthly pulse on or after that date. The actual vote waits for the usual queue and runs for 50 days. The separate 1996 passage flag comes from `USA_HIST90.12`.

Each interested allied bloc adds 0.02 to House support before rounding. Each hostile bloc takes away 0.02. Senate rules stay with Congress. A human can spend 15 Standing once per eligible bloc per bill for up to 22 more House votes while support is short. A bill that passes raises one target and one path by 1. Defeat lowers the target by 1 and adds 1 to Rust and Sand. A resolved vote cannot pay twice. An old vote without surviving evidence is shown as unknown. The 1980 bookmark records the seven earlier laws as historical when no actual vote is recorded. It grants no duplicate rewards.

[presidents.json](presidents.json) gives the incumbent aliases, sources and context text for 13 showdowns and eight crises. The named version takes priority, then the governing party, then the outsider text. Nonhistorical AI weighs the government and relevant alliance in antitrust cases. The 1980 campaign rule controls that bookmark. The other bookmark follows the historical focus setting.

| Caller in USA scope | Contract |
| --- | --- |
| `USA_sv_extensions_init` | After the board seeds its showdowns, breakthroughs and blocs. Each module initializes once. An older save catches up on its first pulse. |
| `USA_sv_extensions_monthly` | Before meter updates. Rebuilds active bonuses, opens decisions and consumes newly resolved board outcomes. |
| `USA_sv_president_attention` | After the annual base grant. Set `USA_sv_apollo_active` to 1 while Apollo runs. Kennedy or Johnson during Apollo and Clinton receive +1. War costs 1. The delta is available without an Attention balance. With `USA_sv_attention` present the hook applies once per year, floored at zero. |
| `USA_sv_bill_pressure` | In each of the 19 setups after the base value and before `bipartisan_house_calc`. Clears spent favours for the next technology vote. |
| `USA_sv_record_bill_result` | Immediately after `USA_record_congress_vote`, before cleanup. Reads `usa_last_bill` and result 1 or 2. The native 1990s mandate change remains in Congress. |
| `USA_sv_call_in_favour` | Use the generated `USA_sv_call_<bloc>` wrappers. Each sets a temporary caller id, then rechecks the current vote and alliance before charging it. |

Blocs use the parent ids bell, ibm, r128, valley, ms and japan. State 4 is allied and 0 is hostile. Missing states are neutral. A captured bloc cannot use an ally's privileges.

For the crises, set `USA_sv_ext_crisis_<key>` to 1 on success or 2 on failure. Use the eight keys in the bindings. For current showdowns the bridge reads `USA_sv_ans_<n>`. Once `USA90_initialized` is set, new outcomes in the 1990s onward move the public mandate by +1 for a success or first answer and -1 otherwise, followed by the native clamp and idea refresh. No outcomes are replayed on startup. Space funding and SDI affect Demand, and immigration affects Talent. Their source variables are read only.

The Forecast tab can read cumulative `USA_sv_ext_path_<key>` values. The keys are open, utility, blue, eastern, rising, redmond, bills, arsenal and rust in roadmap order. Add these values when computing totals. Adding the running totals into a saved score each month would count outcomes repeatedly.

## Verification and playtest

The extensions run the actual generated scripts and proposed edits through the board interpreter. The vote fixture uses the real House setup, queue, thresholds, vote record and cleanup. It records unrelated policy rewards and outcome popups without simulating the surrounding economy. The historical board simulation does not invent focus completions or run the entire congressional calendar. The vote tests explicitly exercise it. The assumptions in the parent README about monthly pulses, dates, event timing and foreign scopes also apply here.

- Compare all five historical starting tiers with `simulation.py --tiers` after changing formulas. Update `industry.TIERS` from the historical run when needed. Confirm 29 breakthroughs from 1949 and 15 from 1980.
- In game, start each bookmark as the USA. Check the 1980 career and bill states, advance through a change of president, and compare Attention before and after a January grant.
- At each fork compare an allied choice with an unaligned result. Save while a choice is open and reload. Confirm one result and inspect the next Share calculation.
- Queue both 1984 bills behind another vote. Pass one, defeat one, and see the next eligible bill begin. Spend a favour, try to repeat it, then verify it becomes available on a later eligible bill.
- Check the historical observer route, an alternate PC timeline and a game with the board disabled. Inspect error.log for missing text, sprites, invalid effects and duplicate events.

The Congress audit in this checkout originally stops at its existing timed crime-bill assertion. It models permanent ideas but skips the timed idea in the 1990s result script. Compare the same audit before and after integration. The separate vote fixtures handle timed ideas.
