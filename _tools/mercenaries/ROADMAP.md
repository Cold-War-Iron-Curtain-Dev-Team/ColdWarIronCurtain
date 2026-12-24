# Private Military Affairs roadmap

**Current state, 2026-12-21** · The implementation at `fe25ab8d95` on `mercenaries-dev` has offline coverage. Native acceptance is open for both 1949 and 1980. The first actionable code task is **M1.1, prototype rewards**. The first in-game task is **M2.1, opening the office** once an isolated playtest is authorized.

**Later the same day** · An authorized isolated playtest ran on the working tree after that revision. It found and fixed four engine faults, and the core loop was rebuilt as decisions and events with a read-only register (see [Decisions first](README.md#decisions-first)). The results are under [Results, 2026-12-21](#results-2026-12-21). The old desk named in M2.1 is being retired, so its ten tabs are no longer an acceptance target. The rest of the company's business (buildings, recruitment, squads, stores, programmes) moves into decisions next.

**2026-12-22** · That move is made (Stage 1b). The company is run from four decision categories and six papers, the register has six pages, and the old desk with its 95 click actions is out of the build and out of the tools (it stays in git history). M1.1 is fixed. A fault of the engine's own was found on the way: a flag set for a number of days without a value is never set, which had left ten timers in the mercenary scripts dead. The record is under [Results, 2026-12-22, Stage 1b](#results-2026-12-22-stage-1b). Next by the plan: the Congo, 1960 to 1967.

**2026-12-22, night** · The decisions tab is rewritten to the lead's ruling (orders in plain words, firms and towns by name, prices on the line, only what can be ordered) and seen in the game. The first long-form scene, "The Green Ledger" (Katanga, June to August 1961), is in, on two pages. Two faults that kept the Simba rising from starting are repaired in the Congo scripts, not yet seen in play. The record is under [Results, 2026-12-22, the tab and the first scene](#results-2026-12-22-the-tab-and-the-first-scene).

**2026-12-23** · The campaigns are a table (`CAMPAIGNS` in the catalogue) and the script is generated from it; Malaya, the Congo of 1964 and Saudi Arabia are picked exactly as before (M1.2, offline). Katanga is told in eight scenes, February 1961 to November 1962, with its foreign officers as characters and Captain Schramme's battalion as a formation under its own name. The engine under them was proved in the game the same night, and scenes 45 to 47 were read on the screen; scenes 41 to 44 have not been opened in the game. The records are under [Results, 2026-12-23, the campaign table and Katanga](#results-2026-12-23-the-campaign-table-and-katanga) and [Results, 2026-12-23, Katanga in the game](#results-2026-12-23-katanga-in-the-game).

[Maintainer guide and commands](README.md) · [Player guide and content API](../../docs/mercenaries.md) · [Native test checklist](../../docs/mercenaries.md#native-acceptance-still-required)

The goal is to let a country hire, sponsor and export military services in the same campaign. A player should be able to follow a named specialist and squad through recruitment, assignments, recovery and promotion while the national campaign continues. Protect the distinction between the employer's treasury and the company's accounts, the separate Black Operations roster and the consequences of losing control of a company.

## Baseline

These checks describe the source revision above. Repeat the relevant checks on later revisions and record the new results below.

| Evidence | Result | What remains unverified |
|---|---|---|
| Code-only copy without game assets | 27 tests passed | Texture paths, generated asset bytes and rendering |
| Full mercenary suite | 28 tests passed, including the 27 above | Native scripting behavior, engine clocks and serialization |
| Generator comparison | 1,098 English strings, 95 actions and 125 sprites matched | Actual game localization and interaction |
| Intelligence regression suite | 25 checks passed | Live network access and sponsor exposure during play |
| Offline GUI review | 11 sample pages, zero missing sprites, 778 texts checked in 212 boxes with no fit failures | In-game scaling, click targets and changing live values |

The current scope includes one employer order, one to four sponsor slots, one formation per field order, a lead officer with an optional aide and aggregate independent firms. Injuries and equipment damage use company estimates. Battalion counts use dedicated unit types. Prices, AI budgets and progression thresholds are initial balance choices.

## M1 · Correctness work that can run offline

- [x] **M1.1 — Separate prototype rewards.** Fixed 2026-12-22: only a kept design (status 1) changes a job's cost, odds or risks; a licence gives one research bonus and a sale pays $50M once (`test_only_a_kept_design_serves_the_company`, `test_design_board_three_courses`, and in the game the design board's first course by `fixture_company.py`). The task as first written: Reproduce the issue below. Extend the tests for programs 6–11 across all four statuses. Apply internal bonuses only to retained designs. Verify that a license grants one research bonus and a sale pays $50M once. Repeat each action after settlement to test duplicate rewards. Update the warning in the [development guide](../../docs/mercenaries.md#stores-and-workshops) after the fix (done: the warning is gone and the three courses are a table there).
- [x] **M1.2 — Exercise each regional sequence.** Done offline 2026-12-23 (class `Campaigns` and class `Katanga` in the tests): stage progression only on success, the 180-day wait, no fourth stage, a field formation that ends with the war and a garrison that does not. Katanga's three-stage hook with its peace fallback is replaced by two dated stages asked by scenes. Still for the engine: the characters and their command, a unit under its own name, a scene's arrival on its day, `add_resource` with a negative amount. The task as first written: Cover the four [campaign hooks](../../docs/mercenaries.md#independent-firms-and-campaign-hooks) in the offline fixtures. Verify stage progression only on success, the 180-day offer interval, Katanga's peace fallback, termination when a conflict ends and the absence of a fourth stage. Record which event options still require the engine.
- [ ] **M1.3 — Check continuity across state changes.** Exercise outstanding invitations, two simultaneous sponsor slots and domestic service across a change in employer eligibility. Confirm one refund, one return of each stored asset, no stale board entry and no duplicate report. Include a check for a company becoming dormant and returning.

### Reproducing M1.1

This describes the tree before the fix of 2026-12-22 and is kept as the record of the fault.

The interface stores program status as 0 available, 1 retained, 2 licensed or 3 commercialized. In [the market script](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_market.txt), several checks accept every positive status. The deployment cost calculation subtracts the numeric status of program 8. [The results script](../../Cold%20War%20Iron%20Curtain/common/scripted_effects/CWIC_Mercenaries_results.txt) also checks program 10 during fatigue recovery. The existing license test counts research awards. It does not check whether internal benefits leak into the other outcomes.

Run the following in Python from the repository root. It uses an in-memory company, a convoy protection offer and full contingency support. Vary one program at a time.

```python
import sys
sys.path.insert(0, "_tools/mercenaries")
from simulate import Game

for program in (6, 8):
    for status in range(4):
        game = Game()
        game.run(1, "establish_company")
        game.run(2, "setup")
        game.db[2]["cm_job"] = 3
        game.run(2, "offer_contract")
        company = game.db[1]
        company["cm_tech"][program] = status
        company["cm_protection"] = 3
        game.run(1, "read_offer")
        print(program, status, company["cm_cost"], company["cm_odds"])
```

| Status | Program 6 convoy odds observed | Program 8 cost observed | Expected internal effect |
|---|---:|---:|---|
| Available | 65.5% | $6M | Baseline |
| Retained | 77.5% | $5M | Keep the respective company benefit |
| Licensed | 77.5% | $4M | Same odds and cost as baseline |
| Commercialized | 77.5% | $3M | Same odds and cost as baseline |

Use comparisons against the baseline in regression tests so future price changes do not invalidate the test. Keep the stored status codes stable for existing saves.

## M2 · First native sessions and persistence

Use an authorized isolated profile and disposable saves. Confirm the loaded mod directory, revision, game version and bookmark before collecting results. Keep the two starts separate in the evidence record.

- [ ] **M2.1 — Open the office in 1949 and 1980.** The ten tabs are gone with the old desk; the target is now the four decision categories and the register's six pages, seen at 1600 by 900 in the 1949 start (results of 2026-12-22, Stage 1b). The task as first written: Check the startup log, decisions, all ten tabs, founding, closing and reopening at 1366×768 and 1920×1080. Test hiring without a company. Verify the default, historical and disabled rules, plus economy-off and espionage-off behavior. Capture any failing button and its trigger.
- [ ] **M2.2 — Follow one contract from each side.** Use the [worked training example](../../docs/mercenaries.md#a-first-assignment-without-a-foreign-bidder) and a foreign employer. Compare treasury, company balance, escrow, personnel, lot and report before posting, after signing and after closure. Ensure domestic work cannot farm foreign wins or standing.
- [ ] **M2.3 — Save and reload.** Cover an open invitation, an active deployment, two sponsor slots, construction, screening, wound recovery and a field trial. Compare identifiers, amounts, remaining days, locks and reports before and after reload. Check that loading an older save initializes data once without duplicating start-up funds.

## M3 · Field deployments and exceptional endings

- [ ] **M3.1 — Validate all four packages.** At a controlled employer capital, verify one client-controlled formation with 3, 4, 5 or 6 dedicated battalions respectively. Check template locks, equipment draw, replacement manpower, division caps and two countries using the same package at once. Capture the actual counts.
- [ ] **M3.2 — End service safely.** Exercise normal expiry, final-month renewal, recall, destruction, peace, new enemy relationships, civil war, capitulation and annexation. Verify a single settlement, release of reservations, no windfall from removal and no deletion of unrelated units. Repeat a contract of the same grade after cleanup.
- [ ] **M3.3 — Preserve CWIC content.** Check the Indochina wartime cap and existing Malayan, Simba and Dominican formations. Verify the East German focus still fires its civilian event and the separate Kahle decision respects the selected rule.

## M4 · Campaign integration and balance

- [ ] **M4.1 — Play the regional briefs.** In the 1949 campaign follow eligible Malayan, Katangese and Simba sequences as events develop. In 1980 check Saudi training, Vinnell eligibility and the absence of obsolete conflict offers. Verify one early end and one completed three-stage chain, including local choices, for each region.
- [ ] **M4.2 — Test growth and failure.** Occupy and recover an HQ, relocate, recruit a rescued specialist, promote a veteran, lock an assignment, repair a vehicle, complete a trial and exercise every disposition. Drive payroll into arrears. Compare intervention during the warning period with a split. A deployed officer must remain assigned until return.
- [ ] **M4.3 — Check intelligence and exposure.** Compare ordinary public work without intelligence, discreet work around 20 standing and covert work around 30 standing and 40% network strength. Verify sponsor exposure, diplomatic consequences and unchanged Black Operations personnel.
- [ ] **M4.4 — Measure the AI before tuning.** Run comparable observer periods with the feature enabled and disabled. Record elapsed time, save size, sponsor count, active postings, completed jobs, defaults and insolvencies. Check the 24-founder limit, the AI posting check when the board reaches 32 and the per-order budget. Player postings can take the board above that threshold.
- [ ] **M4.5 — Check multiplayer settlement.** Have two sponsors bid on one posted serial, then save and reload. Verify one winning sponsor, one charge and matching host and client ledgers. Record desync evidence or explicitly leave multiplayer unverified.

## M5 · Release review and future options

- [ ] Repeat the full offline checks on the candidate revision. Link results for both bookmarks and identify outstanding defects, uncovered configurations and any save compatibility limits. Update the player guide and API for changes in prices, IDs, outcomes or entry points.
- [ ] Review in-game English text and tooltips against the tested behavior. Check an early company with an empty register as well as a large company with multiple tours, casualties and a long archive.

Possible follow-ups after the first release include translated localization, more regional story chains, richer independent-firm histories and additional recruitment pools. These are proposals. Expanding employer capacity would require changing the current one-order model, escrow ownership and formation cleanup together.

## Results, 2026-12-21

```text
Date and revision      2026-12-21, working tree on fe25ab8d95 (uncommitted)
Evidence type          native, HOI4 1.20.1, isolated profile, full CWIC, bookmark 1949, default rules,
                       economy on

Faults found and fixed, each with a source check in test_mercenaries.py (NativeFaults):
  manpower > 0 is no trigger (has_manpower); scripted effects called from on_startup had no scope;
  num_battalions_with_type@cm_detachment_N needed common/synchronized_dynamic_tokens; a single dollar
  sign in text opened a key reference ($$ is written now). A fifth check guards a known trap: the game
  reads NOT = { a b } as "neither", simulate.py as "not both", so each NOT holds one condition.

M2.2 partial           fixture.py, played as USA. Foreign tender (MEX, military training): escrow 8, signed,
                       ticked to the last day, settled, 8 paid, report filed. Invitation (CAN): signed,
                       recalled at 45 days, 2 paid, 5 refunded. Independent firm (CAN): hired, settled,
                       busy flag released. Domestic work by the country's own company, by decision: 2 paid
                       on signing, recalled, one report.
                       Missing: the 1980 bookmark; the farming check for domestic wins and standing.
M3.1 partial           Light package: MEX 6 to 7 divisions, 4 battalions of cm_detachment_2 counted; GUA
                       held the same package at the same time, counts separate. By decision as PRC:
                       439 to 440 divisions, fee 48 with 12 paid and 36 held.
                       Missing: the other three packages, template locks, equipment draw, caps.
M3.2 partial           Recall of a field formation by decision: formation removed (440 to 439), 36
                       refunded, firm free again, one report. Missing: every other ending.
M2.1 superseded        The decision layer was checked instead, in two click runs (USA, PRC): both
                       categories and their headers, the order decisions (training and foreign combat
                       service taken), the grade event, the order event (own company and a named firm
                       taken; open tender offered, not taken), chartering (five forms offered, two
                       taken), the staff's proposal with three packages and its refusal, answer and
                       recall as targeted decisions, subsidy, dividend and pay settlement, the register's
                       two pages opened from the header, from an event and from the Black Operations tab.
                       error.log held no line naming a mercenary file in either run.
                       Found in these runs and fixed: a sixth event option below the frame; a 500 by 250
                       picture used as a decision icon.
                       Not seen in the game: the decision icons after that last fix, the invitation
                       decision, the security review, renewal, events 24 and 25, the rules other than
                       default, economy off, espionage off, other screen sizes, save and reload.
Offline on the same tree: 59 tests; generator comparison 1,459 strings, 95 actions, 130 sprites;
                       25 intelligence checks; 302 and 778 texts fit their boxes.
```

## Results, 2026-12-22

```text
Date and revision      2026-12-22, working tree on d687685715 (uncommitted)
Evidence type          native, HOI4 1.20.1, isolated profile, full CWIC, bookmark 1949, window 1600 by 900;
                       fixture_papers.py --tag=USA --date=1976.3.3, played as USA and (console) as Britain

The papers (events 1, 2, 10, 20, 22, 23, 26 as documents; see README, "Writing"). Two runs.
First run, found:      [GetDateText] prints the hour; the frame already prints the title and a CONFIDENTIAL
                       stamp; a paper of 24 to 25 lines with five options ran below a 900-high window;
                       the report of a hired firm named a squad and an outlay; an option of 50 characters
                       broke into two lines; an invented paymaster bore the drawn director's name; a
                       client's formal name stood where an embassy's place belongs.
Fixed and seen again   Date line by cwic_merc_today ("24 May 1949" on 24 May, global.num_days 711528);
in the second run:     classification lines and repeated subject lines removed; the order paper with
                       three sources and five options (21 lines, USA; 22, Britain), the founding paper
                       with five options and the staff plan with four all stand inside the 900-high
                       window; the firm's report names "the contractor's own staff" and no outlay;
                       "AmEmbassy Mexico" and "FROM Mexico TO FOREIGN AND COMMONWEALTH OFFICE" by
                       GetNonIdeologyName; real firms by date (Vinnell Corporation and KMS Limited as
                       own companies of 1976, Airwork Services Limited and COFRAS on the training order).
Measured               Triggered title and desc blocks work. Page: about 80 characters a line, 18 px a
                       line, 41 px an option, 381 px of frame with five options, top 310 px above the
                       middle of the screen. A capital city cannot be reached from a variable
                       ("invalid scope for var" in error.log, from the fixture's test line only).
Not seen in the game   Periods a and c after the header change; any paper on a 1080 screen; the papers of
                       a country of the general form; the day of the month on any other day (the month
                       table is tested offline for all 365).
error.log              No line naming a mercenary file from the mod itself in either run.
Offline on the same tree: 74 tests; generator comparison 2,110 strings, 95 actions, 146 sprites;
                       25 intelligence checks; bibliography rebuilt (622 events, 1,360 source entries).
```

## Results, 2026-12-22, closing runs of the writing

```text
Date and revision      2026-12-22, working tree on d687685715 (uncommitted)
Evidence type          native, HOI4 1.20.1, isolated profile, full CWIC, window 1600 by 900, three games:
                       1949 start as on 1949.5.23 (USA, then Malaya by the console command tag);
                       1949 start as on 1976.3.3 (USSR, France); 1980 start as on 1980.1.1 (Britain,
                       France, the Congo). fixture_papers.py; papers opened from the console.

All 23 events as papers, 116 pages photographed and closed.
Seen                   The 17 papers any country can receive in the American form of 1949, the general
                       form (Malaya, 1949), the Soviet form (offices of 1976), the British form of 1980
                       and the French form of 1980 (and its press telegram in the form before 1980).
                       The four cases: every brief (three stages, Katanga's second in both readings),
                       every incident paper at its three stages, the four closing papers. Malaya's were
                       read as Malaya, the Congo's as the Congo (Kinshasa in the heading), Katanga's and
                       Saudi Arabia's as France.
                       The two decision categories with their texts and headers (France, 1980).
Proved                 A scripted text as an event title (the case brief). The case papers keep their
                       heading after the contract's end (cm_doc_case). A country's own company by date:
                       Transocean Air Lines (USA 1949), COFRAS (France 1980). -start_tag begins in 1980
                       when the 1949 bookmark is empty.
Fit                    Every page stands inside the 900-high window except the five-option pages of 24
                       lines or more (the American founding paper of 1949, the Soviet and French order
                       and founding papers, the British formation paper of 1980): their fifth option
                       lies half below the window. The page is placed from the middle of the screen, so
                       a screen 1080 high has about 75 px more; none of these was seen on one.
Found and fixed        British, general, French and Soviet papers printed the American spelling
                       "Emergency Defense" (now [CM_job_gb]; fixed after the runs, not seen again).
Found, not changed     The Soviet order paper of 1976 offers Airwork and Vinnell: no firm is limited to
                       a bloc. The brief of a case shows one option when no order of the case is open
                       (fixture state). A founding paper opened without the charter decision names no
                       director.
Not seen in the game   The general form after 1959; the British and American forms of 1960 to 1979 for
                       the papers written since the first runs; any paper on a 1080 screen; tooltips of
                       the new decision texts; the register.
error.log              No line naming a mercenary file in any of the three games. Real profile and
                       install unchanged after each.
Offline on the same tree: 80 tests; generator comparison 2,517 strings, 95 actions, 146 sprites;
                       25 intelligence checks; bibliography current (638 events, 1,360 source entries);
                       512 and 1,202 texts fit their boxes.
```

## Results, 2026-12-22, Stage 1b

```text
Date and revision      2026-12-22, working tree on d687685715 (uncommitted)
Evidence type          native, HOI4 1.20.1, isolated profile, full CWIC, bookmark 1949, window 1600 by 900.
                       One click run (fixture_papers.py; USA, then France and the USSR by the console
                       command tag) and two runs with no hand on the game (fixture_company.py; the
                       player is Canada; USA, Mexico, France, the USSR and Britain each run a company).

Built                  Categories CM_company, CM_compound and CM_stores beside CM_affairs, each with a
                       header. Papers 30 to 35: the recruiting board, the promotion board, the survey of
                       sites, the change of form, the choice of a director, the squads; each in the
                       American, French, Soviet and general forms (Britain reads the general one). The
                       register's six pages: staff, squads, stores, compound, reports, memorial.
                       Out of the build: the ten-tab desk, its scripted window and its two pictures.

Click run, seen        Papers 30 to 35 and 9 in the American, French and Soviet forms. The four
                       categories and their headers (company: name, form, class, bars, funds, payroll,
                       contracts 0 of 3, ready 7 of 7, register button; compound: site, class, works in
                       hand, squads 3 of 8, staff 7 of 48; stores: funds, vehicles, programme). Tooltips
                       with the price and one line for each condition. By click: Works: Barracks (funds
                       68 to 62, "Barracks (2 mo), second crew free"), Stores: Infantry Small Arms (62
                       to 61), Programme: Field Recovery Winches (61 to 55, "work left 36", the other
                       programmes leave the list). The register's six pages.

Hands-off run          Every effect of the three categories, one log line after each, for five countries.
                       USA: funds 120, hire 118, promotion 116, new squad 111 (3 squads), drill 109,
                       barracks 103, small arms 102, repair 101 (no lot damaged after), programme 95
                       (work 36), design kept, director 92 (loyalty +4), change of form 84 (loyalty -10),
                       move 79 (Philadelphia). The other four countries print the same figures.
                       Papers 30 to 35 and 9 printed whole into game.log with live values for all five
                       (a log line naming a defined_text whose key is the event's desc), 35 papers read.

Found and fixed        1. A flag set with days and no value is never set. Log, on the day it was set and
                          the day after: days=0, days_value=1, plain=1; the same for a global flag.
                          In play this showed as every decision still open after a headquarters move.
                          Ten settings of eight flags in the mercenary scripts were dead (the move, the
                          wait between regional briefs, the grace before a split, procurement contacts,
                          the AI's pause between tenders, the year between changes of form, the board's
                          thirty days, demobilization after a war). All carry value = 1 now.
                          Same run before the fix: moving=0, based=1, board_sat=0, reformed=0, and a
                          building could be ordered during the move. After: moving=1, based=0,
                          board_sat=1, reformed=1, the building refused; the same on the second day.
                       2. The stores category named a 110 by 100 picture as its icon; it covered the
                          heading. Changed to generic_industry; the test measures category pictures now.
                          Not seen in the game since the change.
Found, not changed     On a five-option paper of 24 lines or more the fifth option lies below a 900-high
                       window (American papers 32 and 33, French 33, Soviet 31 to 33). Known since the
                       closing runs of the writing; a 1080 screen has about 75 px more.
                       A decision just taken stays in its category, hatched, until the daily refresh.
Not seen in the game   Papers 30 to 35 on a 1080 screen; the British (general) form as a page, only as
                       printed text; ransom, discharge, the design board's licence and sale, rifles from
                       the army, the four standing orders on postings (all covered offline); save and
                       reload; the 1980 start.
error.log              No line naming a mercenary item in any of the three games. Real profile and
                       install unchanged after each.
Offline on the same tree: 100 tests; generator comparison 2,758 strings, 82 decisions, 144 sprites;
                       25 intelligence checks; 1,277 register texts fit their boxes.
```

## Results, 2026-12-22, the tab and the first scene

```text
Date and revision      2026-12-22, working tree on 56b5d0bf82 (uncommitted)
Evidence type          native, HOI4 1.20.1, isolated profile, full CWIC, bookmark 1949, window 1600 by 900.
                       One click run (fixture_ui.py --tag USA --firms; USA, then Britain by the console).

Seen                   The four categories for the USA (Transocean Air Lines, class 3): names from live
                       values, headings in sentences, every title on one line, the treasury's prices in
                       green and the firm's in yellow, prices that follow the level of a building (12M for
                       the operations room, 6M for the barracks, 3M for the airstrip). The same for
                       Britain in the general wording (Airwork: Stores and Workshops; Buy Six Lorries).
                       With cm_funds set to 2 the dearer lines turn red and their ticks grey; 2M and 1M
                       stay open. The stores icon no longer covers its heading.
                       Event 40 on two pages: the button opens the second at once while paused, quotation
                       marks print, the tooltip shows the two effects.
Changed after the run  "Answer the Tender of The Dominion of Canada" (the country's formal name) became
                       "Answer the Canadian Tender"; the three targeted lines use the adjective now. The
                       first answer of event 40 was shortened. An idle order's bar says "nothing running".
                       None of the three has been seen in the game.
Known                  In a 900-high window the second answer of event 40 lies below the edge.
Not seen in the game   The list while a crew builds or a headquarters moves (covered offline); event 40
                       fired by its month rather than the console; the two repairs in the Congo scripts.
error.log              No line naming a mercenary item. Real profile and install unchanged.
```

## Results, 2026-12-23, the campaign table and Katanga

```text
Date and revision      2026-12-23, working tree on d2a4d721c7 (uncommitted)
Evidence type          offline only: test_mercenaries.py (131 tests), build.py --check, check_merge.py,
                       lint_fit.py on the register, sources_index.py --check. Nothing was run in the game.

Built                  CAMPAIGNS, COMMANDERS and UNITS in catalogue.py; tables.py writes the campaign
                       effects, triggers and characters from them. A plain campaign is generated in the
                       old form; campaigns_before.txt is the hand-kept effect, and the branches of MAL,
                       DOC and SAU are compared with it. New: stages with dates asked once by a scene, a
                       formation under its own name, a commander who comes and goes with it, a garrison
                       that stays at peace. Paper 14 is out of the build.
                       Scenes 41 to 47 (Katanga): the first volunteers after Teheran (February 1961),
                       Trinquier or Faulques (March 1961), the round-up (28 August 1961), Jadotville
                       (17 September 1961, only where the officers went to ground), the list of 89
                       (February 1962; Bataillon Leopard under Schramme), the mined works (28 November
                       1962) and the train for Dilolo (the day after).
Found on the way       The game's script ends Katanga at the month's check of 1 December 1962 (the
                       engine compares hours, so "date > 1962.12.01" is true that day), not in January
                       1963 as the history has it. Scenes 46 and 47 are read in the three days before,
                       and a test fails if that script's day changes. The annexation hands Katanga's
                       divisions to the Congo: scene 47 ends any contract first.
Planted faults         10 of 10 caught (window opened, the script's day misread, too much ore taken, a
                       command kept after Kolwezi, the return without Tshombe, the border scene too late,
                       the list of February read in June, an overflowing paragraph, the ledger's cost on
                       the wrong answer, a commander promised and not given).
Design values          Mine, for the lead's word: the commanders' skills; grade 3 for the battalion; half
                       of Lualaba's three ores lost if the dams go; 2,000 men and 10 army experience when
                       Tshombe comes back with the men from Angola; the weights and small effects of the
                       answers.
Not seen in the game   (Most of this was proved the same night: see the next record.)
                       All of it: the characters file and the recruits in Katanga's history file,
                       add_corps_commander_role and remove_unit_leader_role, the named unit, a scene's
                       arrival on its day, the seven scenes on the screen, a tooltip with a value in it,
                       add_resource with a negative amount. Also still unseen from 2026-12-22: the two
                       repairs in the Congo scripts.
Limits                 The last two scenes need a historical game at war; elsewhere Katanga's end has no
                       scene. The return from Angola is an effect without a scene of its own until the
                       rebellion of 1964 is written.
```

## Results, 2026-12-23, Katanga in the game

```text
Date and revision      2026-12-23, working tree on d2a4d721c7 (uncommitted)
Game and start         1.20.1 isolated copy with CWIC; new game from the 1949 bookmark (it begins on
                       23 May 1949) as the USA, speed 5; mods CWIC_Merc_Base + CWIC_Merc_Katanga
                       ("Active Mod Count: 2"). fixture_katanga.py; the mercenary scripts believed it
                       was 15 November 1962.
Evidence type          the fixture's lines in game.log (first day, Katanga's scope, the answers' own
                       effects taken from the generated events), then clicks as Katanga (console
                       "tag KAG") on scenes 45, 46 and 47, eight captures. Logs kept in
                       G:\cwic-hoi4-probe\runs\katanga-2026-12-23.
Machine                2.6 GiB of memory free at the start: 254 s to the first day's checks, 49 to
                       65 s a game day afterwards. Stopped after 10 minutes; real profile and install
                       unchanged against the copies taken before.

Officers               has_character is true for KAG_cm_trinquier, _faulques and _schramme before
                       Katanga exists on the map (recruited in the history file). No line of
                       error.log names the characters file, the history file or any mercenary script.
Commands               cwic_merc_lead_* gives a corps command (is_corps_commander, any_army_leader and
                       army_leaders^num agree: 0, then 2 for Trinquier and Faulques, then 0 after
                       cwic_merc_unlead_*). A character without a portrait (Faulques) takes one too.
Scene 45, first answer phase 0 to 2, firm 4, 180 days, $54M taken from 5000.000 (4999.946), one
                       division where there was none, template "CWIC - Contract Mobile", Schramme in
                       command and his flag set. The same by hand on the screen as Katanga.
Scene 46, second answer state 1430: chromium 233 to 117, aluminium 53 to 27, steel 42 to 21
                       (add_resource with a negative amount), flag cm_kolwezi_blown.
Scene 47, first answer phase 0, no division, template gone, firm 4 free, no command left, flag
                       cm_kat_angola. The player then gets the report on the closed contract (paper 1,
                       "ended by recall"), still in the paperwork voice.
Pages                  45, 46 and 47 printed for Katanga with every figure filled in and the paragraph
                       of scene 47 in both readings (dams blown, works standing); no bracket, key or
                       stray dollar sign left. On the screen in a 939-high window: second pages end at
                       863 (45), 917 (46) and 881 (47) of 931, both answers inside. The tooltip of 45
                       reads "...Bataillon Leopard is engaged for 180 days at $54M from the treasury."
An AI country          Katanga under the AI received scene 47 one game day after the answer on scene 46
                       (24:00 on 23 May to 24:00 on 24 May), read both pages in that hour and took
                       the first answer of each.

Not seen               Scenes 41 to 44 on the screen. A scene sent by the month's call arriving on its
                       day (the first call of a 1949 game is on 1 June; the delay itself is the one
                       proved above). Schramme's and Trinquier's portraits. The battalion in a fight.
                       The two repairs in the Congo scripts (2026-12-22).
For the lead           After scene 47 the old report on a closed contract still follows: suppress it
                       for a contract a scene ends, or leave it until the 29 papers are rewritten.
```

## Recording results

Check an item only when its stated outcome is supported. Keep a partial result under the item with the missing case named. For a fix, record the failing case and the same case after the change. Use revision-relative links to shareable evidence where available. Keep private saves and local machine paths out of this file.

```text
Date and revision
Item and status (open / partial / verified / blocked)
Evidence type (source / offline test / offline render / native / multiplayer)
Command or game build, bookmark, countries, rules and dates
Steps, expected outcome and observed outcome
Before and after counts, relevant log lines or evidence link
Remaining cases and next action
```
