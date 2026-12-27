# The American Technology Base | People and Washington

Stages 5 and 7 of the board: twenty people, six decisions of the firms, nineteen bills and the president. They are part of the mod. `build_board.py` in the parent folder calls [build.py](build.py) here and writes every file with `_ext_` in its name; `build_screen.py` reads `build.bindings()` for The People, the bills on The Docket and the favor buttons on The Firms.

```powershell
python -B _tools/silicon_valley/build_board.py --check
python -B -m unittest discover -s _tools/silicon_valley/extensions -p "test_*.py"
```

### Lines in hand-kept files

The generated scripts are called from five files that are kept by hand. `build_board.py` stops and names a line that is lost, and so does a test.

| File | Lines |
| --- | --- |
| `common/scripted_effects/USA_Silicon_Valley_Board_effects.txt` | `USA_sv_extensions_init`, `USA_sv_extensions_monthly`, `USA_sv_president_attention`, and `USA_sv_ext_target_<meter>` in each of the seven targets |
| `events/USA_Silicon_Valley_Board_events.txt` | Each page's `desc`, and the `ai_chance` of the antitrust pages |
| `common/decisions/US_HOUSE.txt` | `USA_sv_bill_pressure` and `USA_sv_record_bill_result` in nineteen bills; the two new bills whole |
| `common/scripted_effects/USA_congress_bill_queue.txt` | The two new bills |
| `common/synchronized_dynamic_tokens/CWIC_US_Congress.txt` | Three names for each new bill |

To add a bill, put both calls into it by hand and add it to `bills.json`. The dated blocks of `USA_sv_init` hold what the record's course reaches with these modules counted; `board_model.py --tiers` prints both.

## People and companies

[people.json](people.json) contains the historical references, agenda, bloc, influence window and affected meter for 20 people. Windows are inclusive at the start and exclusive at the end. A window describes influence on the board, not a biography or an exact employment record. Where the source gives a year or month, the boundary is a scheduling choice. The agendas are editorial summaries. No quotations are attributed to the people.

Each active person contributes one point to a target. Switching employer or leaving a role removes the old contribution on the next pulse. Jobs follows the existing PC flags. Thacker moves from PARC to DEC and later Microsoft. Low Capital constrains the Intel team. A defeated ARPA bill blocks Licklider's federal role. Bell divestiture changes deButts's availability.

Status values run from 0 through 8 for future, active, past, at another firm, funding constrained, NeXT, DEC, Microsoft and office unavailable. All 20 portraits are outstanding. Each null portrait resolves to the existing `GFX_Comecon_leader_unknown` sprite. Set a person's portrait to a registered sprite key when art is available.

[forks.json](forks.json) holds the six dated commercial questions and their sources. The event ids are permanent. Each `USA_sv_fork_<key>` is 0 before the decision, -1 while pending, 1 for the historical choice or 2 for the alternative. The first option is the default. Only a human with an allied bloc sees a new country event. Other firms resolve their choice by market conditions and hostility. Historical AI always takes the first outcome. The existing Fairchild reports, IBM PC contract, Microsoft releases and PC timeline flags remain authoritative.

The historical choice gives 3 Standing and 1 strength. The alternative costs 3 Standing and gives 3 strength. Both add 2 points to the selected target. The alternative adds 2 forecast points; the historical choice adds none, because what happened anyway does not say where a different country is heading. For a site, strength follows Momentum through the existing target. IBM uses `USA_sv_boff_ibm`. The original bloc calculation normalizes Share. The combined contribution to any one target is capped at six points either way. These weights and all counterfactual outcomes are design choices.

### The people's stories

[arcs.json](arcs.json) holds 21 pages (`USA_SVH.1` to `.21`), and [arcs.py](arcs.py) turns them into script. The ids are permanent. Each entry has a date, a text, two answers, a source and a note that says what is a design choice.

- `USA_sv_arc_<id>` is 0 before the page, -1 while it waits, 1 for the record's answer, 2 for the other, 3 if the page's moment did not come (`needs` failed on its day).
- The record's answer (`record`) may hold only a text and a line for the card; the build refuses anything else. An AI country takes it without a page, so the historical course does not move.
- The other answer (`other`) must change the person: `gift` 2 adds a second point, `gift` 0 moves the point to the meter in `instead`, `gift` 1 undoes either, `until` keeps the person longer, `next` counts Jobs while he is at NeXT, `secure` frees people from a shortage of Capital. It may also take `attention`, move `standing`, and always leans one `path` by 2.
- A late bookmark or an older save takes the pages behind it as the record's.
- A page must not tell again what the mod's news already tells (`cwic_early_tech`, `cwic_museum`, `cwic_tech_alt`, `USA_TECH`, `usa_flavor`).

### Companies of the Finance tab

[companies.py](companies.py) lets the board touch the companies in `_tools/companies/companies.csv`. It works one way, and only while the rule `CWIC_economy` is on. The amounts are design choices.

| On the board | In the company system |
| --- | --- |
| A company's founding day | Presence 1 in the United States (3 if the campaign begins ten years later or more), unless it already has one |
| A suit against IBM, AT&T or Microsoft | That company invests half as much for 24 months, once |
| The Bell System is broken up | AT&T loses half its cash, once |
| Each January after a campaign's first year | A bloc's Share, divided by 100, in billions of cash to each of its companies |

Suits and a breakup that a late bookmark begins with change nothing.

## Congress and the White House

[bills.json](bills.json) lists 17 existing votes under their exact US_HOUSE tokens, including Bayh–Dole. The National Cooperative Research Act and Semiconductor Chip Protection Act are the two new votes. The sources for both are in their law records. Their historical enactment dates open eligibility on the first monthly pulse on or after that date. The actual vote waits for the usual queue and runs for 50 days. The separate 1996 passage flag comes from `USA_HIST90.12`.

Each interested allied bloc adds 0.02 to House support before rounding. Each hostile bloc takes away 0.02. Senate rules stay with Congress. A human can spend 15 Standing once per eligible bloc per bill for up to 22 more House votes while support is short. A bill that passes raises one target and one path by 1. Defeat lowers the target by 1 and adds 1 to Rust and Sand. A resolved vote cannot pay twice. An old vote without surviving evidence is shown as unknown. The 1980 bookmark records the seven earlier laws as historical when no actual vote is recorded. It grants no duplicate rewards.

[presidents.json](presidents.json) gives the incumbent aliases, sources and context text for 13 showdowns and eight crises. The named version takes priority, then the governing party, then the outsider text. Nonhistorical AI weighs the government and relevant alliance in antitrust cases. The 1980 campaign rule controls that bookmark. The other bookmark follows the historical focus setting.

| Caller in USA scope | Contract |
| --- | --- |
| `USA_sv_extensions_init` | After the board seeds its showdowns, breakthroughs, blocs and crises. Each module initializes once. An older save catches up on its first pulse. |
| `USA_sv_extensions_monthly` | Before meter updates. Rebuilds active bonuses, opens decisions and consumes newly resolved board outcomes. |
| `USA_sv_president_attention` | After the annual base grant. Set `USA_sv_apollo_active` to 1 while Apollo runs. Kennedy or Johnson during Apollo and Clinton receive +1. War costs 1. The delta is available without an Attention balance. The hook applies once per year, not in a campaign's first year, and keeps Attention between 0 and 6. |
| `USA_sv_bill_pressure` | In each of the 19 setups after the base value and before `bipartisan_house_calc`. Clears spent favours for the next technology vote. |
| `USA_sv_record_bill_result` | Immediately after `USA_record_congress_vote`, before cleanup. Reads `usa_last_bill` and result 1 or 2. The native 1990s mandate change remains in Congress. |
| `USA_sv_call_in_favour` | Use the generated `USA_sv_call_<bloc>` wrappers. Each sets a temporary caller id, then rechecks the current vote and alliance before charging it. |

Blocs use the parent ids bell, ibm, r128, valley, ms and japan. State 4 is allied and 0 is hostile. Missing states are neutral. A captured bloc cannot use an ally's privileges.

For the crises, set `USA_sv_ext_crisis_<key>` to 1 on success or 2 on failure. Use the eight keys in the bindings. For current showdowns the bridge reads `USA_sv_ans_<n>`. Once `USA90_initialized` is set, new outcomes in the 1990s onward move the public mandate by +1 for a success or first answer and -1 otherwise, followed by the native clamp and idea refresh. No outcomes are replayed on startup. Space funding and SDI affect Demand, and immigration affects Talent. Their source variables are read only.

The Forecast reads the cumulative `USA_sv_ext_path_<key>` values. The keys are open, utility, blue, eastern, rising, redmond, bills, arsenal and rust in roadmap order.

## Verification and playtest

The extensions run the actual generated scripts and proposed edits through the board interpreter. The vote fixture uses the real House setup, queue, thresholds, vote record and cleanup. It records unrelated policy rewards and outcome popups without simulating the surrounding economy. The historical board simulation does not invent focus completions or run the entire congressional calendar. The vote tests explicitly exercise it. The assumptions in the parent README about monthly pulses, dates, event timing and foreign scopes also apply here.

- After changing a formula, compare the starting tiers with `board_model.py --tiers` and copy the new values into `USA_sv_init`.
- In game, start each bookmark as the USA. Check the 1980 career and bill states, advance through a change of president, and compare Attention before and after a January grant.
- At each fork compare an allied choice with an unaligned result. Save while a choice is open and reload. Confirm one result and inspect the next Share calculation.
- Queue both 1984 bills behind another vote. Pass one, defeat one, and see the next eligible bill begin. Spend a favour, try to repeat it, then verify it becomes available on a later eligible bill.
- Check the historical observer route, an alternate PC timeline and a game with the board disabled. Inspect error.log for missing text, sprites, invalid effects and duplicate events.

The Congress audit in this checkout originally stops at its existing timed crime-bill assertion. It models permanent ideas but skips the timed idea in the 1990s result script. Compare the same audit before and after integration. The separate vote fixtures handle timed ideas.
